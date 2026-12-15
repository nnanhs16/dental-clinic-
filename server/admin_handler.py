"""Các tác vụ quản trị MOD-11 dành cho TCP Socket Server."""
import os
from datetime import date

from pymysql.err import IntegrityError, ProgrammingError

from server import admin_backup
from server.database import get_connection


ADMIN_ROLE = "SYSTEM_ADMIN"
PROTECTED_ROLES = (ADMIN_ROLE, "HR_STAFF", "CLINIC_MANAGER", "CLINIC_OWNER", "HR_ADMIN")
STAFF_ROLES = (
    ADMIN_ROLE, "DOCTOR", "DENTAL_ASSISTANT", "RECEPTIONIST", "NURSE",
    "CLINIC_OWNER", "CLINIC_MANAGER", "ADMIN_STAFF", "HR_STAFF", "HR_ADMIN",
)
SETTINGS = {
    "session_minutes": (480, 5, 1440),
    "catalog_page_size": (100, 10, 300),
    "password_min_length": (8, 8, 128),
    "login_attempt_limit": (5, 3, 20),
    "login_lock_minutes": (15, 1, 60),
    "backup_hour": (-1, -1, 23),
}
SECURITY_SETTINGS = ("session_minutes", "password_min_length", "login_attempt_limit", "login_lock_minutes")
PERMISSIONS = ("accounts", "settings", "catalog", "audit", "backups", "sessions", "health")
REQUIRED = {
    "accounts": "accounts", "save_account": "accounts", "role_matrix": "accounts",
    "settings": "settings", "save_setting": "settings",
    "catalog": "catalog", "save_catalog": "catalog",
    "audit": "audit",
    "backups": "backups", "create_backup": "backups", "restore_backup": "backups",
    "save_backup_hour": "backups",
    "sessions": "sessions", "revoke_sessions": "sessions",
    "security": "sessions", "save_security_setting": "sessions",
    "health": "health",
}


def policy(cursor, key):
    default, _, _ = SETTINGS[key]
    try:
        cursor.execute("SELECT setting_value FROM admin_settings WHERE setting_key=%s", (key,))
    except ProgrammingError as exc:
        if exc.args[0] != 1146:
            raise
        return default
    row = cursor.fetchone()
    return row["setting_value"] if row else default


def record_event(user_id, action, outcome, target=None):
    if not isinstance(target, int) and not (
        action in ("admin_create_backup", "admin_restore_backup", "admin_scheduled_backup")
        and isinstance(target, str) and admin_backup.BACKUP_ID.fullmatch(target)
    ):
        target = None
    try:
        with get_connection() as connection, connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO admin_audit(user_id, action, outcome, target) VALUES(%s,%s,%s,%s)",
                (user_id, action[:80], outcome, target),
            )
            connection.commit()
    except ProgrammingError as exc:
        if exc.args[0] != 1146:
            print("[AUDIT] Không thể ghi nhật ký.")
    except Exception:
        print("[AUDIT] Không thể ghi nhật ký.")


def string(data, key, limit, required=True):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > limit or (required and not value.strip()):
        raise ValueError(f"Giá trị {key} không hợp lệ.")
    return value.strip()


def integer(data, key, low=1, high=2**63 - 1):
    value = data.get(key)
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"Giá trị {key} không hợp lệ.")
    return value


def active_flag(data):
    value = data.get("is_active")
    if type(value) is not bool:
        raise ValueError("Chọn trạng thái hoạt động hợp lệ.")
    return value


def access(cursor, user_id):
    cursor.execute(
        "SELECT role, is_active, is_superuser FROM users WHERE id=%s", (user_id,),
    )
    row = cursor.fetchone()
    if not row or not row["is_active"] or row["role"] != ADMIN_ROLE:
        raise PermissionError("Chỉ quản trị viên hệ thống được thực hiện thao tác này.")
    if row["is_superuser"]:
        return True, list(PERMISSIONS)
    cursor.execute("SELECT permission_code FROM admin_permissions WHERE user_id=%s", (user_id,))
    return False, [grant["permission_code"] for grant in cursor.fetchall()]


def save_account(cursor, data, actor_id, root, hash_password):
    role = string(data, "role", 30)
    username = string(data, "username", 150)
    email = string(data, "email", 254)
    password = data.get("password", "")
    enabled = active_flag(data)
    if type(password) is not str or len(password) > 128:
        raise ValueError("Mật khẩu không hợp lệ.")
    if password and len(password) < policy(cursor, "password_min_length"):
        raise ValueError("Mật khẩu chưa đạt độ dài tối thiểu.")
    if "@" not in email or any(char.isspace() for char in email):
        raise ValueError("Vai trò hoặc email không hợp lệ.")

    account_id = data.get("id")
    if account_id is None:
        if role == "PATIENT" or not password:
            raise ValueError("Tạo tài khoản nhân viên cần mật khẩu. Bệnh nhân dùng chức năng đăng ký.")
        previous_role = None
    else:
        account_id = integer(data, "id")
        cursor.execute("SELECT role, is_superuser FROM users WHERE id=%s FOR UPDATE", (account_id,))
        previous = cursor.fetchone()
        if not previous:
            raise ValueError("Không tìm thấy tài khoản.")
        if previous["is_superuser"] or account_id == actor_id:
            raise PermissionError("Tài khoản quản trị gốc hoặc tài khoản đang dùng được bảo vệ.")
        previous_role = previous["role"]
        if (previous_role == "PATIENT") != (role == "PATIENT"):
            raise ValueError("Không chuyển đổi giữa tài khoản nội bộ và hồ sơ bệnh nhân.")

    if role not in (*STAFF_ROLES, "PATIENT", previous_role):
        raise ValueError("Vai trò không hợp lệ.")
    if not root and (role in PROTECTED_ROLES or previous_role in PROTECTED_ROLES):
        raise PermissionError("Chỉ quản trị gốc được sửa tài khoản quản trị, nhân sự hoặc quản lý.")
    grants = data.get("permissions", [])
    if not isinstance(grants, list) or any(item not in PERMISSIONS for item in grants):
        raise ValueError("Danh sách quyền không hợp lệ.")
    if role != ADMIN_ROLE and grants:
        raise ValueError("Quyền MOD-11 chỉ cấp cho quản trị viên.")

    cursor.execute(
        "SELECT id FROM users WHERE (username=%s OR email=%s) AND id<>%s",
        (username, email, account_id or 0),
    )
    if cursor.fetchone():
        raise ValueError("Tên đăng nhập hoặc email đã được sử dụng.")
    try:
        if account_id is None:
            cursor.execute(
                "INSERT INTO users(username,email,role,is_active,password,is_staff,is_superuser,"
                "first_name,last_name,date_joined,created_at,updated_at) "
                "VALUES(%s,%s,%s,%s,%s,0,0,'','',NOW(6),NOW(6),NOW(6))",
                (username, email, role, enabled, hash_password(password)),
            )
            account_id = cursor.lastrowid
        else:
            cursor.execute(
                "UPDATE users SET username=%s,email=%s,role=%s,is_active=%s,updated_at=NOW(6) WHERE id=%s",
                (username, email, role, enabled, account_id),
            )
            if password:
                cursor.execute("UPDATE users SET password=%s WHERE id=%s",
                               (hash_password(password), account_id))
                cursor.execute("DELETE FROM admin_login_guard WHERE user_id=%s", (account_id,))
        cursor.execute("DELETE FROM admin_permissions WHERE user_id=%s", (account_id,))
        if grants:
            cursor.executemany(
                "INSERT INTO admin_permissions(user_id,permission_code) VALUES(%s,%s)",
                [(account_id, grant) for grant in set(grants)],
            )
    except IntegrityError as exc:
        raise ValueError("Không thể lưu vì thông tin tài khoản bị trùng hoặc vi phạm ràng buộc.") from exc
    return {"id": account_id}


def save_catalog(cursor, data):
    category = string(data, "category", 40)
    label = string(data, "label", 100)
    enabled = active_flag(data)
    try:
        if data.get("id") is None:
            cursor.execute(
                "INSERT INTO admin_catalog(category,label,is_active) VALUES(%s,%s,%s)",
                (category, label, enabled),
            )
            return {"id": cursor.lastrowid}
        item_id = integer(data, "id")
        cursor.execute("SELECT id FROM admin_catalog WHERE id=%s FOR UPDATE", (item_id,))
        if not cursor.fetchone():
            raise ValueError("Mục danh mục không tồn tại.")
        cursor.execute(
            "UPDATE admin_catalog SET category=%s,label=%s,is_active=%s WHERE id=%s",
            (category, label, enabled, item_id),
        )
        return {"id": item_id}
    except IntegrityError as exc:
        raise ValueError("Giá trị này đã có trong danh mục.") from exc


def audit_rows(cursor, data):
    action = string(data, "action", 80, required=False)
    outcome = string(data, "outcome", 10, required=False)
    conditions, args = [], []
    if action:
        conditions.append("action=%s")
        args.append(action)
    if outcome:
        conditions.append("outcome=%s")
        args.append(outcome)
    if data.get("user_id") is not None:
        conditions.append("user_id=%s")
        args.append(integer(data, "user_id"))
    for field, operator in (("from", ">="), ("until", "<")):
        if data.get(field):
            conditions.append(f"occurred_at{operator}%s")
            args.append(date.fromisoformat(string(data, field, 10)))
    where = " WHERE " + " AND ".join(conditions) if conditions else ""
    cursor.execute(
        "SELECT id,occurred_at,user_id,action,outcome,target FROM admin_audit"
        + where + " ORDER BY id DESC LIMIT 300", args,
    )
    return cursor.fetchall()


def health(cursor):
    cursor.execute("SELECT VERSION() AS database_version, NOW() AS database_time")
    return {
        "socket": "online", "database": "online", **cursor.fetchone(),
        "backup_disk_free_bytes": admin_backup.disk_free_bytes(),
    }


def dispatch(cursor, handler, action, data, user_id, hash_password):
    root, grants = access(cursor, user_id)
    if action == "dashboard":
        summary = {"account_id": user_id, "root": root, "permissions": grants}
        if "health" in grants:
            summary.update(health(cursor))
        if "accounts" in grants:
            cursor.execute("SELECT COUNT(*) AS accounts, SUM(is_active) AS active_accounts FROM users")
            summary.update(cursor.fetchone())
        if "audit" in grants:
            cursor.execute("SELECT COUNT(*) AS recent_errors FROM admin_audit "
                           "WHERE outcome='ERROR' AND occurred_at >= NOW() - INTERVAL 1 DAY")
            summary.update(cursor.fetchone())
        if "sessions" in grants:
            summary["active_sessions"] = len(handler.session_rows())
        return summary

    if action not in REQUIRED or REQUIRED[action] not in grants:
        raise PermissionError("Tài khoản không có quyền thực hiện thao tác này.")
    if action == "accounts":
        keyword = string(data, "search", 100, required=False)
        cursor.execute(
            "SELECT id,username,email,role,is_active,is_superuser FROM users "
            "WHERE LOCATE(%s,username)>0 OR LOCATE(%s,email)>0 OR %s='' "
            "ORDER BY id DESC LIMIT 300", (keyword, keyword, keyword),
        )
        rows = cursor.fetchall()
        if rows:
            placeholders = ",".join(["%s"] * len(rows))
            cursor.execute(
                f"SELECT user_id,permission_code FROM admin_permissions WHERE user_id IN ({placeholders})",
                [row["id"] for row in rows],
            )
            by_user = {}
            for row in cursor.fetchall():
                by_user.setdefault(row["user_id"], []).append(row["permission_code"])
            for row in rows:
                row["permissions"] = by_user.get(row["id"], [])
        return {
            "rows": rows,
            "roles": [role for role in STAFF_ROLES if root or role not in PROTECTED_ROLES],
            "protected_roles": PROTECTED_ROLES,
            "permissions": PERMISSIONS,
        }
    if action == "role_matrix":
        cursor.execute(
            "SELECT u.username,u.is_superuser,u.is_active,p.permission_code FROM users u "
            "LEFT JOIN admin_permissions p ON p.user_id=u.id WHERE u.role=%s ORDER BY u.username",
            (ADMIN_ROLE,),
        )
        rows = {}
        for row in cursor.fetchall():
            item = rows.setdefault(row["username"], {
                "username": row["username"], "is_active": row["is_active"],
                "is_superuser": row["is_superuser"], "permissions": [],
            })
            if row["permission_code"] in PERMISSIONS:
                item["permissions"].append(row["permission_code"])
        for row in rows.values():
            if row["is_superuser"]:
                row["permissions"] = list(PERMISSIONS)
        return {"rows": list(rows.values()), "permissions": PERMISSIONS}
    if action == "save_account":
        return save_account(cursor, data, user_id, root, hash_password)
    if action == "settings":
        return {key: {"value": policy(cursor, key), "min": limits[1], "max": limits[2]}
                for key, limits in SETTINGS.items()
                if key == "catalog_page_size" or (key in SECURITY_SETTINGS and "sessions" in grants)}
    if action == "security":
        return {key: {"value": policy(cursor, key), "min": SETTINGS[key][1], "max": SETTINGS[key][2]}
                for key in SECURITY_SETTINGS}
    if action in ("save_setting", "save_security_setting", "save_backup_hour"):
        key = string(data, "key", 40)
        allowed_keys = {
            "save_setting": ("catalog_page_size",),
            "save_security_setting": SECURITY_SETTINGS,
            "save_backup_hour": ("backup_hour",),
        }
        if key not in allowed_keys[action]:
            raise ValueError("Tham số không được hỗ trợ.")
        _, low, high = SETTINGS[key]
        value = integer(data, "value", low, high)
        cursor.execute(
            "INSERT INTO admin_settings(setting_key,setting_value) VALUES(%s,%s) "
            "ON DUPLICATE KEY UPDATE setting_value=VALUES(setting_value)", (key, value),
        )
        return {"key": key, "value": value}
    if action == "catalog":
        cursor.execute("SELECT id,category,label,is_active FROM admin_catalog ORDER BY category,label LIMIT %s",
                       (policy(cursor, "catalog_page_size"),))
        return cursor.fetchall()
    if action == "save_catalog":
        return save_catalog(cursor, data)
    if action == "audit":
        return audit_rows(cursor, data)
    if action == "sessions":
        return handler.session_rows()
    if action == "revoke_sessions":
        target = integer(data, "user_id")
        if target == user_id:
            raise ValueError("Dùng nút Đăng xuất để kết thúc phiên hiện tại.")
        cursor.execute("SELECT role,is_superuser FROM users WHERE id=%s", (target,))
        row = cursor.fetchone()
        if not row:
            raise ValueError("Không tìm thấy tài khoản.")
        if row["is_superuser"] or (row["role"] in PROTECTED_ROLES and not root):
            raise PermissionError("Không được thu hồi phiên của tài khoản quản trị này.")
        return {"id": target}
    if action == "health":
        return health(cursor)
    if action == "backups":
        rows = admin_backup.list_backups()
        cursor.execute(
            "SELECT a.target,MAX(CASE WHEN a.action='admin_restore_backup' THEN a.occurred_at END) AS restored_at,"
            "MAX(CASE WHEN a.action IN ('admin_create_backup','admin_scheduled_backup') THEN a.occurred_at END) AS created_at "
            "FROM admin_audit a WHERE a.outcome='OK' "
            "AND a.action IN ('admin_create_backup','admin_scheduled_backup','admin_restore_backup') GROUP BY a.target"
        )
        timestamps = {row["target"]: row for row in cursor.fetchall()}
        for row in rows:
            row.update(timestamps.get(row["backup_id"], {}))
        cursor.execute(
            "SELECT occurred_at,outcome,target FROM admin_audit "
            "WHERE action='admin_scheduled_backup' ORDER BY id DESC LIMIT 1"
        )
        scheduled_run = cursor.fetchone()
        return {"rows": rows, "restore_database": os.getenv("DENTAL_RESTORE_DB", ""),
                "backup_hour": policy(cursor, "backup_hour"), "scheduled_run": scheduled_run}
    if action == "create_backup":
        return admin_backup.create_backup()
    if action == "restore_backup":
        return admin_backup.restore_backup(cursor, string(data, "backup_id", 60),
                                           string(data, "confirm_database", 64))
    raise ValueError("Thao tác quản trị không hợp lệ.")


def run_due_backup():
    with get_connection() as connection, connection.cursor() as cursor:
        hour = policy(cursor, "backup_hour")
        if hour < 0:
            return
        cursor.execute("SELECT HOUR(NOW()) AS hour")
        if cursor.fetchone()["hour"] < hour:
            return
        cursor.execute("SELECT GET_LOCK(CONCAT('dental-backup:',MD5(DATABASE())),0) AS acquired")
        if cursor.fetchone()["acquired"] != 1:
            return
        try:
            cursor.execute(
                "SELECT id FROM admin_audit WHERE action='admin_scheduled_backup' "
                "AND occurred_at >= CURRENT_DATE LIMIT 1"
            )
            if cursor.fetchone():
                return
            try:
                backup = admin_backup.create_backup()
                outcome, target = "OK", backup["backup_id"]
            except (OSError, RuntimeError, ValueError):
                outcome, target = "ERROR", None
            cursor.execute(
                "INSERT INTO admin_audit(action,outcome,target) VALUES('admin_scheduled_backup',%s,%s)",
                (outcome, target),
            )
            connection.commit()
        finally:
            cursor.execute("SELECT RELEASE_LOCK(CONCAT('dental-backup:',MD5(DATABASE())))")
