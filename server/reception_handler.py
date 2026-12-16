"""Xử lý các action `reception_*` dành cho Lễ tân (RECEPTIONIST).

Được gọi từ SocketRequestHandler._dispatch:

    if action.startswith("reception_"):
        return reception_handler.dispatch(cursor, action, data, user_id, _hash_password)

Mọi hàm nhận `cursor` PyMySQL (DictCursor) đang nằm trong một transaction;
việc commit/rollback do SocketRequestHandler.handle() đảm nhiệm.
"""
import re
import secrets
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")

# Luồng trạng thái cho phép (khớp với AppointmentController phía Client).
ALLOWED_TRANSITIONS = {
    "PENDING": {"CONFIRMED", "CANCELLED"},
    "WAITING": {"CONFIRMED", "CANCELLED"},
    "CONFIRMED": {"CHECKED_IN", "CANCELLED", "NO_SHOW"},
    "CHECKED_IN": set(),
    "COMPLETED": set(),
    "CANCELLED": set(),
    "NO_SHOW": set(),
}
PREPARATION_STATUSES = {"NOT_STARTED", "IN_PROGRESS", "COMPLETED", "PREPARED"}
PHONE_RE = re.compile(r"^\+?\d{8,14}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

_contact_table_ready = False


# ----------------------------------------------------------------------------
# Tiện ích
# ----------------------------------------------------------------------------
def _ok(data=None, message="Thao tác thành công."):
    return {"success": True, "data": data, "message": message}


def _fail(message, data=None):
    return {"success": False, "data": data, "message": message}


def _text(data, key, max_len=255):
    value = str(data.get(key) or "").strip()
    if len(value) > max_len:
        raise ValueError(f"Trường '{key}' không được vượt quá {max_len} ký tự.")
    return value


def _int(value, label):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} không hợp lệ.")
    if number <= 0:
        raise ValueError(f"{label} không hợp lệ.")
    return number


def _like(keyword):
    escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def _today():
    return datetime.now(VN_TZ).date()


def _parse_date(value, label="Ngày"):
    value = str(value or "").strip()
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(value[:10], fmt).date()
        except ValueError:
            continue
    raise ValueError(f"{label} không hợp lệ (định dạng yyyy-MM-dd).")


def _parse_datetime(value):
    value = str(value or "").strip().replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(value[:19], fmt)
        except ValueError:
            continue
    raise ValueError("Ngày giờ khám không hợp lệ (định dạng yyyy-MM-dd HH:mm:ss).")


def _require_receptionist(cursor, user_id):
    if not user_id:
        raise PermissionError("Vui lòng đăng nhập để thực hiện chức năng này.")
    cursor.execute("SELECT id, role, is_active FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    if not user or not user["is_active"]:
        raise PermissionError("Tài khoản không tồn tại hoặc đã bị khóa.")
    if user["role"] != "RECEPTIONIST":
        raise PermissionError("Chức năng này chỉ dành cho tài khoản lễ tân.")
    return user


def _log(cursor, actor_id, appointment_id, action, details):
    cursor.execute(
        "INSERT INTO reception_activity_log(actor_id, appointment_id, action, details, created_at) "
        "VALUES(%s,%s,%s,%s,NOW(6))",
        (actor_id, appointment_id, action[:50], details),
    )


def _notify(cursor, patient_id, key, title, content):
    cursor.execute(
        "INSERT IGNORE INTO patient_notifications(patient_id,notification_key,title,content,created_at) "
        "VALUES(%s,%s,%s,%s,NOW())",
        (patient_id, key, title, content),
    )


def _ensure_contact_table(cursor):
    """Bảng nhật ký chăm sóc khách hàng, tạo tự động nếu DB chưa có."""
    global _contact_table_ready
    if _contact_table_ready:
        return
    cursor.execute(
        "CREATE TABLE IF NOT EXISTS reception_contact_logs ("
        " id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,"
        " patient_id BIGINT NOT NULL,"
        " actor_id BIGINT NOT NULL,"
        " contact_type VARCHAR(30) NOT NULL,"
        " content TEXT NOT NULL,"
        " result VARCHAR(255) NOT NULL DEFAULT '',"
        " created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),"
        " KEY idx_contact_patient (patient_id),"
        " KEY idx_contact_created (created_at)"
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci"
    )
    _contact_table_ready = True


# ----------------------------------------------------------------------------
# Điều phối
# ----------------------------------------------------------------------------
def dispatch(cursor, action, data, user_id, hash_password):
    _require_receptionist(cursor, user_id)
    handlers = {
        "reception_dashboard": lambda: _dashboard(cursor, data),
        "reception_appointments": lambda: _appointments(cursor, data),
        "reception_update_appointment_status": lambda: _update_status(cursor, data, user_id),
        "reception_create_appointment": lambda: _create_appointment(cursor, data, user_id),
        "reception_check_in": lambda: _check_in(cursor, data, user_id),
        "reception_get_intake": lambda: _get_intake(cursor, data),
        "reception_update_intake": lambda: _update_intake(cursor, data, user_id),
        "reception_search_patients": lambda: _search_patients(cursor, data),
        "reception_check_patient_duplicate": lambda: _check_duplicate(cursor, data),
        "reception_create_patient": lambda: _create_patient(cursor, data, user_id, hash_password),
        "reception_update_patient": lambda: _update_patient(cursor, data, user_id),
        "reception_reviews": lambda: _reviews(cursor),
        "reception_contact_logs": lambda: _contact_logs(cursor, data),
        "reception_create_contact_log": lambda: _create_contact_log(cursor, data, user_id),
    }
    handler = handlers.get(action)
    if handler is None:
        return _fail(f"Chức năng chưa được hỗ trợ: {action}")
    return handler()


# ----------------------------------------------------------------------------
# Lịch hẹn
# ----------------------------------------------------------------------------
_APPT_SELECT = (
    "SELECT a.id, a.id AS appointment_id, a.patient_id, p.full_name AS patient_name, "
    "p.patient_code, u.phone_number AS patient_phone, a.doctor_id, "
    "COALESCE(NULLIF(TRIM(CONCAT_WS(' ', d.last_name, d.first_name)), ''), d.username) AS doctor_name, "
    "a.service_name, a.appointment_datetime, a.reason, UPPER(a.status) AS status "
    "FROM appointments a "
    "JOIN patients p ON p.id=a.patient_id "
    "LEFT JOIN users u ON u.id=p.user_id "
    "LEFT JOIN users d ON d.id=a.doctor_id "
)


def _appointments(cursor, data):
    conditions, params = [], []
    day = _parse_date(data.get("date"))
    if day:
        conditions.append("DATE(a.appointment_datetime)=%s")
        params.append(day)
    status = str(data.get("status") or "").strip().upper()
    if status:
        conditions.append("UPPER(a.status)=%s")
        params.append(status)
    if data.get("doctor_id"):
        conditions.append("a.doctor_id=%s")
        params.append(_int(data.get("doctor_id"), "Mã bác sĩ"))
    where = f"WHERE {' AND '.join(conditions)} " if conditions else ""
    cursor.execute(_APPT_SELECT + where + "ORDER BY a.appointment_datetime ASC LIMIT 500", params)
    rows = cursor.fetchall()
    return _ok(rows, f"Tìm thấy {len(rows)} lịch hẹn.")


def _dashboard(cursor, data):
    day = _parse_date(data.get("date")) or _today()
    cursor.execute(
        "SELECT COUNT(*) AS total, "
        "COALESCE(SUM(UPPER(status)='PENDING'),0) AS pending, "
        "COALESCE(SUM(UPPER(status)='CONFIRMED'),0) AS confirmed, "
        "COALESCE(SUM(UPPER(status)='WAITING'),0) AS waiting_status, "
        "COALESCE(SUM(UPPER(status)='CHECKED_IN'),0) AS checked_in, "
        "COALESCE(SUM(UPPER(status)='COMPLETED'),0) AS completed, "
        "COALESCE(SUM(UPPER(status)='CANCELLED'),0) AS cancelled, "
        "COALESCE(SUM(UPPER(status)='NO_SHOW'),0) AS no_show "
        "FROM appointments WHERE DATE(appointment_datetime)=%s",
        (day,),
    )
    row = cursor.fetchone() or {}
    to_int = lambda key: int(row.get(key) or 0)
    summary = {
        "date": day.isoformat(),
        "total": to_int("total"),
        "total_appointments": to_int("total"),
        "pending": to_int("pending"),
        "confirmed": to_int("confirmed"),
        "checked_in": to_int("checked_in"),
        # "Chờ được tiếp nhận": đã xác nhận nhưng bệnh nhân chưa được check-in.
        "waiting": to_int("confirmed") + to_int("waiting_status"),
        "completed": to_int("completed"),
        "cancelled": to_int("cancelled"),
        "no_show": to_int("no_show"),
    }
    return _ok(summary, "Đã tải thống kê lịch hẹn.")


def _update_status(cursor, data, user_id):
    appointment_id = _int(data.get("appointment_id"), "Mã lịch hẹn")
    new_status = str(data.get("status") or "").strip().upper()
    if new_status not in ALLOWED_TRANSITIONS:
        return _fail("Trạng thái không hợp lệ.")
    if new_status == "CHECKED_IN":
        return _fail("Hãy dùng chức năng tiếp nhận bệnh nhân để chuyển sang Đã tiếp nhận.")
    cursor.execute(
        "SELECT id, patient_id, service_name, UPPER(status) AS status "
        "FROM appointments WHERE id=%s FOR UPDATE",
        (appointment_id,),
    )
    appt = cursor.fetchone()
    if not appt:
        return _fail("Không tìm thấy lịch hẹn.")
    current = appt["status"]
    if new_status not in ALLOWED_TRANSITIONS.get(current, set()):
        return _fail(f"Không thể chuyển trạng thái từ {current} sang {new_status}.")
    cursor.execute(
        "UPDATE appointments SET status=%s, updated_at=NOW(6) WHERE id=%s",
        (new_status, appointment_id),
    )
    _log(cursor, user_id, appointment_id, "UPDATE_APPOINTMENT_STATUS", f"{current} -> {new_status}")
    if new_status in ("CONFIRMED", "CANCELLED"):
        label = "đã được xác nhận" if new_status == "CONFIRMED" else "đã bị hủy"
        _notify(
            cursor, appt["patient_id"], f"STATUS-{appointment_id}-{new_status}",
            "Cập nhật lịch khám", f"Lịch {appt['service_name']} của bạn {label}.",
        )
    return _ok({"id": appointment_id, "status": new_status}, "Đã cập nhật trạng thái lịch hẹn.")


def _create_appointment(cursor, data, user_id):
    from server.socket_handler import _validate_future_appointment  # tránh import vòng ở mức module

    patient_id = _int(data.get("patient_id"), "Mã bệnh nhân")
    doctor_id = _int(data.get("doctor_id"), "Mã bác sĩ")
    service_id = _int(data.get("service_id"), "Mã dịch vụ")
    reason = _text(data, "reason", 1000)
    if not reason:
        return _fail("Vui lòng nhập lý do khám.")
    appointment_dt = _validate_future_appointment(_parse_datetime(data.get("appointment_datetime")))

    cursor.execute("SELECT id FROM patients WHERE id=%s", (patient_id,))
    if not cursor.fetchone():
        return _fail("Không tìm thấy hồ sơ bệnh nhân.")
    # Khóa dòng bác sĩ để các yêu cầu đặt lịch đồng thời được kiểm tra tuần tự.
    cursor.execute(
        "SELECT id FROM users WHERE id=%s AND role='DOCTOR' AND is_active=1 FOR UPDATE",
        (doctor_id,),
    )
    if not cursor.fetchone():
        return _fail("Bác sĩ không tồn tại hoặc không hoạt động.")
    cursor.execute(
        "SELECT s.id, s.name, s.duration FROM services s "
        "JOIN doctor_services ds ON ds.service_id=s.id "
        "WHERE s.id=%s AND ds.doctor_id=%s AND s.is_active=1",
        (service_id, doctor_id),
    )
    service = cursor.fetchone()
    if not service:
        return _fail("Dịch vụ không hoạt động hoặc chưa được phân công cho bác sĩ này.")

    duration = max(int(service.get("duration") or 30), 1)
    end_dt = appointment_dt + timedelta(minutes=duration)
    cursor.execute(
        "SELECT a.id FROM appointments a "
        "LEFT JOIN services old_s ON old_s.name=a.service_name "
        "WHERE a.doctor_id=%s AND UPPER(a.status) IN ('PENDING','CONFIRMED','CHECKED_IN') "
        "AND a.appointment_datetime < %s "
        "AND DATE_ADD(a.appointment_datetime, INTERVAL COALESCE(old_s.duration, 30) MINUTE) > %s "
        "LIMIT 1",
        (doctor_id, end_dt, appointment_dt),
    )
    if cursor.fetchone():
        return _fail("Bác sĩ đang bận trong khung giờ này. Vui lòng chọn giờ khác.")

    cursor.execute(
        "INSERT INTO appointments(service_name,appointment_datetime,reason,status,created_at,updated_at,doctor_id,patient_id) "
        "VALUES(%s,%s,%s,'PENDING',NOW(6),NOW(6),%s,%s)",
        (service["name"], appointment_dt, reason, doctor_id, patient_id),
    )
    appointment_id = cursor.lastrowid
    _log(cursor, user_id, appointment_id, "APPOINTMENT_CREATE", service["name"])
    _notify(
        cursor, patient_id, f"BOOKING-{appointment_id}", "Đã tiếp nhận yêu cầu đặt lịch",
        f"Yêu cầu khám {service['name']} đã được lễ tân tạo và đang chờ xác nhận.",
    )
    return _ok({"id": appointment_id}, "Đã tạo lịch hẹn cho bệnh nhân.")


# ----------------------------------------------------------------------------
# Tiếp nhận (check-in) và phiếu chuẩn bị
# ----------------------------------------------------------------------------
def _upsert_intake(cursor, appointment_id, status, temperature, blood_pressure, note, user_id):
    cursor.execute(
        "INSERT INTO reception_intake(appointment_id, preparation_status, temperature, blood_pressure, "
        "initial_note, recorded_by) VALUES(%s,%s,%s,%s,%s,%s) "
        "ON DUPLICATE KEY UPDATE preparation_status=VALUES(preparation_status), "
        "temperature=VALUES(temperature), blood_pressure=VALUES(blood_pressure), "
        "initial_note=VALUES(initial_note), recorded_by=VALUES(recorded_by)",
        (appointment_id, status, temperature or None, blood_pressure or None, note, user_id),
    )


def _check_in(cursor, data, user_id):
    appointment_id = _int(data.get("appointment_id"), "Mã lịch hẹn")
    temperature = _text(data, "temperature", 20)
    blood_pressure = _text(data, "blood_pressure", 30)
    note = _text(data, "vital_note", 2000)
    cursor.execute(
        "SELECT id, patient_id, UPPER(status) AS status FROM appointments WHERE id=%s FOR UPDATE",
        (appointment_id,),
    )
    appt = cursor.fetchone()
    if not appt:
        return _fail("Không tìm thấy lịch hẹn.")
    if appt["status"] not in ("CONFIRMED", "CHECKED_IN"):
        return _fail("Chỉ tiếp nhận lịch đã xác nhận hoặc đã tiếp nhận.")
    cursor.execute(
        "SELECT preparation_status FROM reception_intake WHERE appointment_id=%s", (appointment_id,)
    )
    existing = cursor.fetchone()
    prep_status = existing["preparation_status"] if existing else "NOT_STARTED"
    _upsert_intake(cursor, appointment_id, prep_status, temperature, blood_pressure, note, user_id)
    if appt["status"] != "CHECKED_IN":
        cursor.execute(
            "UPDATE appointments SET status='CHECKED_IN', updated_at=NOW(6) WHERE id=%s", (appointment_id,)
        )
    _log(cursor, user_id, appointment_id, "CHECK_IN", "Lễ tân xác nhận bệnh nhân đã đến.")
    return _ok({"id": appointment_id, "status": "CHECKED_IN"}, "Đã xác nhận bệnh nhân đến phòng khám.")


def _get_intake(cursor, data):
    appointment_id = _int(data.get("appointment_id"), "Mã lịch hẹn")
    cursor.execute(
        "SELECT appointment_id, preparation_status, temperature, blood_pressure, "
        "initial_note, initial_note AS vital_note, recorded_by, created_at, updated_at "
        "FROM reception_intake WHERE appointment_id=%s",
        (appointment_id,),
    )
    return _ok(cursor.fetchone(), "Đã tải phiếu tiếp nhận.")


def _update_intake(cursor, data, user_id):
    appointment_id = _int(data.get("appointment_id"), "Mã lịch hẹn")
    prep_status = str(data.get("preparation_status") or "").strip().upper()
    if prep_status not in PREPARATION_STATUSES:
        return _fail("Trạng thái chuẩn bị không hợp lệ.")
    temperature = _text(data, "temperature", 20)
    blood_pressure = _text(data, "blood_pressure", 30)
    note = _text(data, "vital_note", 2000)
    cursor.execute("SELECT UPPER(status) AS status FROM appointments WHERE id=%s", (appointment_id,))
    appt = cursor.fetchone()
    if not appt:
        return _fail("Không tìm thấy lịch hẹn.")
    if appt["status"] != "CHECKED_IN":
        return _fail("Chỉ cập nhật phiếu chuẩn bị cho bệnh nhân đã được tiếp nhận.")
    _upsert_intake(cursor, appointment_id, prep_status, temperature, blood_pressure, note, user_id)
    _log(cursor, user_id, appointment_id, "UPDATE_INTAKE", f"preparation_status={prep_status}")
    return _ok(None, "Đã cập nhật phiếu chuẩn bị.")


# ----------------------------------------------------------------------------
# Hồ sơ bệnh nhân
# ----------------------------------------------------------------------------
def _search_patients(cursor, data):
    keyword = _text(data, "keyword", 100)
    exam_day = _parse_date(data.get("examination_date"), "Ngày khám")
    conditions, params = [], []
    if keyword:
        pattern = _like(keyword)
        conditions.append(
            "(p.full_name LIKE %s OR p.patient_code LIKE %s OR u.phone_number LIKE %s OR u.email LIKE %s)"
        )
        params += [pattern] * 4
    if exam_day:
        conditions.append(
            "EXISTS (SELECT 1 FROM appointments x WHERE x.patient_id=p.id AND DATE(x.appointment_datetime)=%s)"
        )
        params.append(exam_day)
    where = f"WHERE {' AND '.join(conditions)} " if conditions else ""
    cursor.execute(
        "SELECT p.id, p.id AS patient_id, p.patient_code, p.full_name, p.date_of_birth, p.gender, "
        "u.phone_number, u.email, p.address, p.occupation, "
        "(SELECT DATE_FORMAT(MAX(a.appointment_datetime), '%%Y-%%m-%%d') FROM appointments a "
        " WHERE a.patient_id=p.id AND UPPER(a.status)='COMPLETED') AS last_examination_date "
        "FROM patients p LEFT JOIN users u ON u.id=p.user_id "
        + where + "ORDER BY p.full_name ASC LIMIT 200",
        params,
    )
    rows = cursor.fetchall()
    return _ok(rows, f"Tìm thấy {len(rows)} hồ sơ bệnh nhân.")


def _find_matches(cursor, phone, email, patient_code, exclude_patient_id=None):
    clauses, params = [], []
    if phone:
        clauses.append("u.phone_number=%s")
        params.append(phone)
    if email:
        clauses.append("LOWER(u.email)=LOWER(%s)")
        params.append(email)
    if patient_code:
        clauses.append("p.patient_code=%s")
        params.append(patient_code)
    if not clauses:
        return []
    sql = (
        "SELECT p.id AS patient_id, p.patient_code, p.full_name, u.phone_number, u.email "
        "FROM patients p JOIN users u ON u.id=p.user_id "
        f"WHERE ({' OR '.join(clauses)})"
    )
    if exclude_patient_id:
        sql += " AND p.id<>%s"
        params.append(exclude_patient_id)
    cursor.execute(sql + " LIMIT 10", params)
    return cursor.fetchall()


def _check_duplicate(cursor, data):
    phone = _text(data, "phone_number", 15)
    email = _text(data, "email", 254)
    code = _text(data, "patient_code", 20)
    if not (phone or email or code):
        return _fail("Nhập mã bệnh nhân, số điện thoại hoặc email để kiểm tra.", {})
    matches = _find_matches(cursor, phone, email, code)
    message = "Đã tìm thấy hồ sơ trùng." if matches else "Không có hồ sơ trùng."
    return _ok({"duplicate": bool(matches), "matches": matches}, message)


def _clean_patient_fields(data):
    full_name = _text(data, "full_name", 100)
    if not full_name:
        raise ValueError("Vui lòng nhập họ tên.")
    phone = re.sub(r"[\s.\-]", "", _text(data, "phone_number", 20))
    if not phone:
        raise ValueError("Vui lòng nhập số điện thoại.")
    if not PHONE_RE.match(phone):
        raise ValueError("Số điện thoại không hợp lệ.")
    email = _text(data, "email", 254)
    if email and not EMAIL_RE.match(email):
        raise ValueError("Email không hợp lệ.")
    dob = _parse_date(data.get("date_of_birth"), "Ngày sinh")
    if dob and dob > _today():
        raise ValueError("Ngày sinh không được ở tương lai.")
    gender = _text(data, "gender", 10).upper()
    if gender not in ("", "MALE", "FEMALE", "OTHER"):
        raise ValueError("Giới tính không hợp lệ.")
    return {
        "full_name": full_name, "phone": phone, "email": email, "dob": dob, "gender": gender,
        "address": _text(data, "address", 500), "occupation": _text(data, "occupation", 100),
    }


def _create_patient(cursor, data, user_id, hash_password):
    f = _clean_patient_fields(data)
    dup = _find_matches(cursor, f["phone"], f["email"], "")
    if dup:
        first = dup[0]
        return _fail(
            f"Số điện thoại hoặc email đã thuộc hồ sơ {first['patient_code']} - {first['full_name']}.",
            {"duplicate": True, "matches": dup},
        )
    now = datetime.now(VN_TZ).replace(tzinfo=None).strftime("%Y-%m-%d %H:%M:%S.%f")
    patient_code = "BN" + secrets.token_hex(5).upper()
    # Tài khoản đăng nhập được tạo với mật khẩu ngẫu nhiên; bệnh nhân dùng "Quên mật khẩu" để đặt mật khẩu.
    cursor.execute(
        "INSERT INTO users(password,last_login,is_superuser,username,first_name,last_name,email,is_staff,"
        "is_active,date_joined,role,phone_number,created_at,updated_at) "
        "VALUES(%s,NULL,0,%s,'','',%s,0,1,%s,'PATIENT',%s,%s,%s)",
        (hash_password(secrets.token_urlsafe(18)), patient_code.lower(), f["email"], now, f["phone"], now, now),
    )
    new_user_id = cursor.lastrowid
    cursor.execute(
        "INSERT INTO patients(patient_code,full_name,date_of_birth,gender,address,occupation,created_at,updated_at,user_id) "
        "VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (patient_code, f["full_name"], f["dob"], f["gender"], f["address"], f["occupation"], now, now, new_user_id),
    )
    patient_id = cursor.lastrowid
    _log(cursor, user_id, None, "PATIENT_CREATE", f"patient_id={patient_id}; patient_code={patient_code}")
    return _ok(
        {"id": patient_id, "patient_id": patient_id, "patient_code": patient_code},
        "Đã tạo hồ sơ bệnh nhân.",
    )


def _update_patient(cursor, data, user_id):
    patient_id = _int(data.get("patient_id"), "Mã bệnh nhân")
    cursor.execute("SELECT id, user_id, patient_code FROM patients WHERE id=%s FOR UPDATE", (patient_id,))
    patient = cursor.fetchone()
    if not patient:
        return _fail("Không tìm thấy hồ sơ bệnh nhân.")
    f = _clean_patient_fields(data)
    dup = _find_matches(cursor, f["phone"], f["email"], "", exclude_patient_id=patient_id)
    if dup:
        first = dup[0]
        return _fail(
            f"Số điện thoại hoặc email đã thuộc hồ sơ {first['patient_code']} - {first['full_name']}.",
            {"duplicate": True, "matches": dup},
        )
    cursor.execute(
        "UPDATE patients SET full_name=%s, date_of_birth=%s, gender=%s, address=%s, occupation=%s, "
        "updated_at=NOW(6) WHERE id=%s",
        (f["full_name"], f["dob"], f["gender"], f["address"], f["occupation"], patient_id),
    )
    cursor.execute(
        "UPDATE users SET phone_number=%s, email=%s, updated_at=NOW(6) WHERE id=%s",
        (f["phone"], f["email"], patient["user_id"]),
    )
    _log(cursor, user_id, None, "PATIENT_UPDATE", f"patient_id={patient_id}; patient_code={patient['patient_code']}")
    return _ok({"patient_id": patient_id}, "Đã cập nhật hồ sơ bệnh nhân.")


# ----------------------------------------------------------------------------
# Chăm sóc khách hàng
# ----------------------------------------------------------------------------
def _reviews(cursor):
    cursor.execute(
        "SELECT r.id, r.rating, r.comment, r.created_at, r.appointment_id, "
        "p.full_name AS patient_name, s.name AS service_name "
        "FROM reviews r JOIN patients p ON p.id=r.patient_id "
        "LEFT JOIN services s ON s.id=r.service_id "
        "ORDER BY r.created_at DESC LIMIT 200"
    )
    return _ok(cursor.fetchall(), "Đã tải đánh giá của bệnh nhân.")


def _resolve_patient(cursor, raw):
    """Chấp nhận id số hoặc mã bệnh nhân (BNxxxx) do lễ tân nhập tay."""
    raw = str(raw or "").strip()
    if not raw:
        return None
    if raw.isdigit():
        cursor.execute("SELECT id FROM patients WHERE id=%s", (int(raw),))
    else:
        cursor.execute("SELECT id FROM patients WHERE patient_code=%s", (raw,))
    row = cursor.fetchone()
    return row["id"] if row else None


def _contact_logs(cursor, data):
    _ensure_contact_table(cursor)
    raw = data.get("patient_id")
    params, where = [], ""
    if str(raw or "").strip():
        patient_id = _resolve_patient(cursor, raw)
        if not patient_id:
            return _ok([], "Không tìm thấy bệnh nhân.")
        where, params = "WHERE c.patient_id=%s ", [patient_id]
    cursor.execute(
        "SELECT c.id, NULL AS appointment_id, c.patient_id, p.full_name AS patient_name, "
        "c.contact_type AS action, "
        "CONCAT(c.content, IF(c.result<>'', CONCAT(' | Kết quả: ', c.result), '')) AS details, "
        "c.content, c.result, c.created_at "
        "FROM reception_contact_logs c JOIN patients p ON p.id=c.patient_id "
        + where + "ORDER BY c.created_at DESC LIMIT 200",
        params,
    )
    return _ok(cursor.fetchall(), "Đã tải lịch sử chăm sóc.")


def _create_contact_log(cursor, data, user_id):
    _ensure_contact_table(cursor)
    patient_id = _resolve_patient(cursor, data.get("patient_id"))
    if not patient_id:
        return _fail("Không tìm thấy bệnh nhân. Nhập mã bệnh nhân (BN...) hoặc ID hợp lệ.")
    contact_type = _text(data, "contact_type", 30)
    content = _text(data, "content", 2000)
    result = _text(data, "result", 255)
    if not contact_type or not content:
        return _fail("Loại liên hệ và nội dung không được để trống.")
    cursor.execute(
        "INSERT INTO reception_contact_logs(patient_id, actor_id, contact_type, content, result) "
        "VALUES(%s,%s,%s,%s,%s)",
        (patient_id, user_id, contact_type, content, result),
    )
    _log(cursor, user_id, None, "CONTACT_LOG", f"patient_id={patient_id}; type={contact_type}")
    return _ok({"id": cursor.lastrowid}, "Đã lưu lịch sử chăm sóc.")
