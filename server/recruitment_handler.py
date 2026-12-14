"""Recruitment actions for personnel staff and the management review queue."""
from datetime import datetime
import re

from pymysql.err import IntegrityError

from server.admin_handler import integer, string


HR_ROLE = "HR_STAFF"
REVIEW_ROLES = ("CLINIC_MANAGER", "CLINIC_OWNER")
REVIEW_STATUSES = ("SUBMITTED", "APPROVED", "REJECTED")
STATUSES = ("NEW", "SCHEDULED", "PASSED", "FAILED", *REVIEW_STATUSES)
HR_ACTIONS = {"list", "history", "create", "edit", "schedule", "result", "submit"}
REVIEW_ACTIONS = {"review_queue", "review", "history"}


def list_candidates(cursor, data, reviewing):
    status = string(data, "status", 20, required=False)
    query = string(data, "search", 120, required=False)
    allowed = REVIEW_STATUSES if reviewing else STATUSES
    if status and status not in allowed:
        raise ValueError("Trạng thái hồ sơ không hợp lệ.")
    before_id = data.get("before_id")
    if before_id is not None:
        before_id = integer(data, "before_id")
    statuses = (status,) if status else allowed
    placeholders = ", ".join(["%s"] * len(statuses))
    cursor.execute(
        "SELECT id,full_name,email,phone,position,status,interview_at,interview_location,"
        "interview_note,submitted_at,reviewed_at,review_note,version FROM recruitment_candidates "
        f"WHERE status IN ({placeholders}) AND (%s IS NULL OR id<%s) "
        "AND (%s='' OR LOCATE(%s,full_name)>0 OR LOCATE(%s,email)>0 "
        "OR LOCATE(%s,position)>0 OR CAST(id AS CHAR)=%s) ORDER BY id DESC LIMIT 101",
        (*statuses, before_id, before_id, query, query, query, query, query),
    )
    rows = cursor.fetchall()
    cursor.execute(
        f"SELECT status,COUNT(*) AS total FROM recruitment_candidates "
        f"WHERE status IN ({', '.join(['%s'] * len(allowed))}) GROUP BY status", allowed,
    )
    return {"rows": rows[:100], "next_before_id": rows[99]["id"] if len(rows) > 100 else None,
            "totals": {row["status"]: row["total"] for row in cursor.fetchall()}}


def identity(data):
    name = string(data, "full_name", 120)
    email = string(data, "email", 254)
    phone = string(data, "phone", 25, required=False)
    position = string(data, "position", 100)
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Email ứng viên không hợp lệ.")
    if phone and (not re.fullmatch(r"\+?[\d .()-]+", phone)
                  or not 7 <= sum(char.isdigit() for char in phone) <= 15):
        raise ValueError("Số điện thoại ứng viên không hợp lệ.")
    return name, email, phone, position


def transition(cursor, action, candidate, data, user_id):
    candidate_id = candidate["id"]
    status = candidate["status"]
    if action == "edit" and status not in REVIEW_STATUSES:
        cursor.execute(
            "UPDATE recruitment_candidates SET full_name=%s,email=%s,phone=%s,position=%s,"
            "version=version+1 WHERE id=%s", (*identity(data), candidate_id),
        )
        return
    if action == "schedule" and status in ("NEW", "SCHEDULED"):
        raw = string(data, "interview_at", 16)
        interview_at = datetime.strptime(raw, "%Y-%m-%d %H:%M")
        if interview_at <= datetime.now() or interview_at.minute not in (0, 30):
            raise ValueError("Chọn một khung 30 phút trong tương lai, bắt đầu lúc :00 hoặc :30.")
        location = string(data, "interview_location", 160)
        try:
            cursor.execute(
                "UPDATE recruitment_candidates SET status='SCHEDULED',interview_at=%s,"
                "interviewer_id=%s,interview_location=%s,version=version+1 WHERE id=%s",
                (interview_at, user_id, location, candidate_id),
            )
        except IntegrityError as exc:
            if exc.args[0] == 1062:
                raise ValueError("Bạn đã có lịch phỏng vấn vào khung giờ này.") from exc
            raise
        return
    if action == "result" and status == "SCHEDULED":
        if candidate["interview_at"] > datetime.now():
            raise ValueError("Chỉ ghi kết quả khi đã đến giờ phỏng vấn.")
        outcome = string(data, "outcome", 10)
        if outcome not in ("PASSED", "FAILED"):
            raise ValueError("Chọn kết quả phỏng vấn hợp lệ.")
        note = string(data, "note", 500, required=False)
        cursor.execute(
            "UPDATE recruitment_candidates SET status=%s,interview_note=%s,"
            "version=version+1 WHERE id=%s", (outcome, note, candidate_id),
        )
        return
    if action == "submit" and status == "PASSED":
        cursor.execute(
            "UPDATE recruitment_candidates SET status='SUBMITTED',submitted_at=NOW(6),"
            "version=version+1 WHERE id=%s", (candidate_id,),
        )
        return
    if action == "review" and status == "SUBMITTED":
        outcome = string(data, "outcome", 10)
        if outcome not in ("APPROVED", "REJECTED"):
            raise ValueError("Chọn quyết định phê duyệt hợp lệ.")
        note = string(data, "note", 500, required=outcome == "REJECTED")
        cursor.execute(
            "UPDATE recruitment_candidates SET status=%s, reviewed_by=%s,reviewed_at=NOW(6),"
            "review_note=%s,version=version+1 WHERE id=%s", (outcome, user_id, note, candidate_id),
        )
        return
    raise ValueError("Trạng thái hiện tại không cho phép thực hiện thao tác này.")


def can_review(cursor, role, user_id):
    if role == "CLINIC_OWNER":
        return True
    if role != "CLINIC_MANAGER":
        return False
    cursor.execute("SELECT can_review FROM recruitment_review_permissions WHERE user_id=%s", (user_id,))
    grant = cursor.fetchone()
    return grant is None or bool(grant["can_review"])


def manage_review_permissions(cursor, action, data, actor_id):
    if action == "review_permissions":
        cursor.execute(
            "SELECT u.id,u.username,COALESCE(p.can_review,1) AS can_review FROM users u "
            "LEFT JOIN recruitment_review_permissions p ON p.user_id=u.id "
            "WHERE u.role='CLINIC_MANAGER' AND u.is_active=1 ORDER BY u.username"
        )
        return cursor.fetchall()
    target = integer(data, "id")
    allowed = data.get("can_review")
    if type(allowed) is not bool:
        raise ValueError("Trạng thái cấp quyền không hợp lệ.")
    cursor.execute(
        "SELECT id FROM users WHERE id=%s AND role='CLINIC_MANAGER' AND is_active=1 FOR UPDATE",
        (target,),
    )
    if not cursor.fetchone():
        raise ValueError("Chỉ có thể cấp quyền duyệt cho tài khoản quản lý đang hoạt động.")
    cursor.execute(
        "INSERT INTO recruitment_review_permissions(user_id,can_review,changed_by) VALUES(%s,%s,%s) "
        "ON DUPLICATE KEY UPDATE can_review=VALUES(can_review),changed_by=VALUES(changed_by),changed_at=NOW(6)",
        (target, allowed, actor_id),
    )
    return {"id": target}


def dispatch(cursor, action, data, user_id):
    sql = "SELECT role,is_active FROM users WHERE id=%s"
    if action == "review":
        sql += " FOR UPDATE"
    cursor.execute(sql, (user_id,))
    account = cursor.fetchone()
    role = account["role"] if account and account["is_active"] else None
    if action == "review_access":
        return {"can_review": can_review(cursor, role, user_id)}
    if action in ("review_permissions", "set_review_permission") and role == "CLINIC_OWNER":
        return manage_review_permissions(cursor, action, data, user_id)
    if not ((role == HR_ROLE and action in HR_ACTIONS)
            or (action in REVIEW_ACTIONS and can_review(cursor, role, user_id))):
        raise PermissionError("Tài khoản không có quyền thực hiện thao tác tuyển dụng này.")

    if action in ("list", "review_queue"):
        return list_candidates(cursor, data, role in REVIEW_ROLES)
    if action == "create":
        cursor.execute(
            "INSERT INTO recruitment_candidates(full_name,email,phone,position) VALUES(%s,%s,%s,%s)",
            identity(data),
        )
        candidate_id = cursor.lastrowid
        record_event(cursor, candidate_id, user_id, action)
        return {"id": candidate_id}

    candidate_id = integer(data, "id")
    if action == "history":
        cursor.execute("SELECT status FROM recruitment_candidates WHERE id=%s", (candidate_id,))
        candidate = cursor.fetchone()
        if not candidate or (role in REVIEW_ROLES and candidate["status"] not in REVIEW_STATUSES):
            raise ValueError("Không tìm thấy hồ sơ phù hợp.")
        actions = ("submit", "review") if role in REVIEW_ROLES else (
            "create", "edit", "schedule", "result", "submit", "review",
        )
        placeholders = ", ".join(["%s"] * len(actions))
        cursor.execute(
            "SELECT e.occurred_at,e.action,e.status,u.username "
            "FROM recruitment_candidate_events e JOIN users u ON u.id=e.actor_id "
            f"WHERE e.candidate_id=%s AND e.action IN ({placeholders}) ORDER BY e.id DESC LIMIT 50",
            (candidate_id, *actions),
        )
        return cursor.fetchall()

    revision = integer(data, "version")
    cursor.execute(
        "SELECT id,status,version,interview_at FROM recruitment_candidates WHERE id=%s FOR UPDATE",
        (candidate_id,),
    )
    candidate = cursor.fetchone()
    if not candidate or (role in REVIEW_ROLES and candidate["status"] not in REVIEW_STATUSES):
        raise ValueError("Không tìm thấy hồ sơ phù hợp.")
    if candidate["version"] != revision:
        raise ValueError("Hồ sơ đã thay đổi. Tải lại trước khi lưu.")
    transition(cursor, action, candidate, data, user_id)
    record_event(cursor, candidate_id, user_id, action)
    return {"id": candidate_id}


def record_event(cursor, candidate_id, user_id, action):
    cursor.execute(
        "INSERT INTO recruitment_candidate_events(candidate_id,actor_id,action,status) "
        "SELECT id,%s,%s,status FROM recruitment_candidates WHERE id=%s",
        (user_id, action, candidate_id),
    )
