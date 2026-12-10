"""Điều phối gói tin JSON nhận từ TCP Client và xử lý nghiệp vụ Dental Clinic."""
import base64
import hashlib
import hmac
import secrets
import threading
from datetime import datetime, date
from decimal import Decimal

from server.database import get_connection


def _ok(data=None, message="Thao tác thành công."):
    return {"success": True, "data": data, "message": message}


def _fail(message, data=None):
    return {"success": False, "data": data, "message": message}


def _hash_password(password, iterations=720000):
    salt = secrets.token_urlsafe(12)[:22]
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations)
    encoded = base64.b64encode(digest).decode("ascii")
    return f"pbkdf2_sha256${iterations}${salt}${encoded}"


def _check_password(password, encoded):
    try:
        algorithm, iterations, salt, expected = encoded.split("$", 3)
        if algorithm != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(iterations))
        actual = base64.b64encode(digest).decode("ascii")
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def _user_dict(row):
    full_name = " ".join(part for part in [row.get("last_name"), row.get("first_name")] if part).strip()
    return {
        "id": row["id"], "user_id": row["id"], "username": row.get("username"),
        "full_name": full_name or row.get("username", ""), "email": row.get("email"),
        "phone_number": row.get("phone_number"), "role": row.get("role"),
    }


def _patient_for_user(cursor, user_id):
    cursor.execute("SELECT * FROM patients WHERE user_id=%s", (user_id,))
    return cursor.fetchone()


def _profile(cursor, user_id):
    cursor.execute(
        "SELECT u.id, u.username, u.email, u.phone_number, u.role, "
        "p.id AS patient_id, p.patient_code, p.full_name, p.date_of_birth, "
        "p.gender, p.address, p.occupation "
        "FROM users u JOIN patients p ON p.user_id=u.id WHERE u.id=%s",
        (user_id,),
    )
    row = cursor.fetchone()
    if not row:
        return None
    return {k: row.get(k) for k in (
        "id", "username", "email", "phone_number", "role", "patient_id",
        "patient_code", "full_name", "date_of_birth", "gender", "address", "occupation"
    )}


def _require_patient(cursor, user_id):
    if not user_id:
        raise PermissionError("Vui lòng đăng nhập để thực hiện chức năng này.")
    cursor.execute("SELECT id, role, is_active FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    if not user or not user["is_active"]:
        raise PermissionError("Tài khoản không tồn tại hoặc đã bị khóa.")
    if user["role"] != "PATIENT":
        raise PermissionError("Chức năng này chỉ dành cho tài khoản bệnh nhân.")
    patient = _patient_for_user(cursor, user_id)
    if not patient:
        raise PermissionError("Tài khoản chưa có hồ sơ bệnh nhân.")
    return patient


def _require_doctor(cursor, user_id):
    """Xác thực user hiện tại là bác sĩ đang hoạt động, dựa trên session ở Server."""
    if not user_id:
        raise PermissionError("Vui lòng đăng nhập để thực hiện chức năng này.")
    cursor.execute("SELECT id, role, is_active FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    if not user or not user["is_active"]:
        raise PermissionError("Tài khoản không tồn tại hoặc đã bị khóa.")
    if user["role"] != "DOCTOR":
        raise PermissionError("Chức năng này chỉ dành cho tài khoản bác sĩ.")
    return user

def _require_assistant(cursor, user_id):
    """Xác thực tài khoản phụ tá nha khoa đang hoạt động."""
    if not user_id:
        raise PermissionError(
            "Vui lòng đăng nhập để thực hiện chức năng này."
        )

    cursor.execute(
        "SELECT id, role, is_active FROM users WHERE id=%s",
        (user_id,)
    )
    user = cursor.fetchone()

    if not user or not user["is_active"]:
        raise PermissionError(
            "Tài khoản không tồn tại hoặc đã bị khóa."
        )

    if user["role"] != "DENTAL_ASSISTANT":
        raise PermissionError(
            "Chức năng này chỉ dành cho phụ tá nha khoa."
        )

    return user

def _as_mysql_datetime(value):
    if not value:
        raise ValueError("Thiếu ngày giờ.")
    value = str(value).replace("T", " ")
    # MySQL DATETIME không lưu timezone offset; giữ giờ được chọn trên giao diện.
    if "+" in value:
        value = value.split("+", 1)[0]
    if value.endswith("Z"):
        value = value[:-1]
    return datetime.fromisoformat(value).strftime("%Y-%m-%d %H:%M:%S")


class SocketRequestHandler:
    def __init__(self):
        self.sessions = {}
        self.sessions_lock = threading.Lock()

    def _resolve_session(self, token):
        if not token:
            return None
        with self.sessions_lock:
            return self.sessions.get(token)

    def handle(self, packet):
        if not isinstance(packet, dict):
            return _fail("Gói tin không hợp lệ.")
        action = str(packet.get("action", "")).strip()
        data = packet.get("data") or {}
        # User ID không lấy trực tiếp từ gói tin để tránh Client giả mạo ID.
        public_actions = {"login", "register", "doctors", "services"}
        session_token = packet.get("session_token")
        user_id = None if action in public_actions else self._resolve_session(session_token)
        if action not in public_actions and not user_id:
            return _fail("Phiên Socket không hợp lệ hoặc đã hết hiệu lực. Vui lòng đăng nhập lại.")
        if not isinstance(data, dict):
            return _fail("Trường data phải là JSON object.")
        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    result = self._dispatch(cursor, connection, action, data, user_id)
                connection.commit()
                if action == "login" and result.get("success"):
                    token = secrets.token_urlsafe(32)
                    result.setdefault("data", {})["session_token"] = token
                    with self.sessions_lock:
                        self.sessions[token] = result["data"].get("id")
                if action == "logout" and session_token:
                    with self.sessions_lock:
                        self.sessions.pop(session_token, None)
                return result
        except PermissionError as exc:
            return _fail(str(exc))
        except ValueError as exc:
            return _fail(str(exc))
        except Exception as exc:
            # Lỗi chi tiết được in ở Socket Server; không gửi SQL/credential cho Client.
            print(f"[SERVER ERROR] action={action}: {exc}")
            return _fail("Server không xử lý được yêu cầu. Kiểm tra dữ liệu hoặc kết nối database.")

    def _staff_role(self, cursor, user_id, allowed):
        cursor.execute("SELECT role,is_active FROM users WHERE id=%s", (user_id,))
        row = cursor.fetchone()
        if not row or not row.get("is_active"):
            raise PermissionError("Tài khoản không hoạt động.")
        role = str(row.get("role") or "").upper().replace(" ", "_")
        if role not in allowed:
            raise PermissionError("Bạn không có quyền sử dụng chức năng này.")
        return role

    def _reception_dispatch(self, cursor, connection, action, data, user_id):
        reception_roles = {"RECEPTIONIST", "RECEPTION", "LE_TAN", "ADMIN", "ADMINISTRATOR"}
        nurse_roles = {"NURSE", "Y_TA", "ADMIN", "ADMINISTRATOR"}
        if action.startswith("nurse_"):
            self._staff_role(cursor, user_id, nurse_roles)
        elif action == "reception_dashboard":
            self._staff_role(cursor, user_id, reception_roles | nurse_roles)
        else:
            self._staff_role(cursor, user_id, reception_roles)

        if action == "reception_dashboard":
            cursor.execute("SELECT COUNT(*) AS total FROM appointments WHERE DATE(appointment_datetime)=CURDATE() AND status NOT IN ('CANCELLED','NO_SHOW')")
            total = cursor.fetchone()["total"]
            cursor.execute("SELECT COUNT(*) AS total FROM appointments WHERE DATE(appointment_datetime)=CURDATE() AND status IN ('PENDING','CONFIRMED')")
            pending = cursor.fetchone()["total"]
            cursor.execute("SELECT COUNT(*) AS total FROM appointments WHERE DATE(appointment_datetime)=CURDATE() AND status IN ('WAITING','CHECKED_IN')")
            checked = cursor.fetchone()["total"]
            cursor.execute("SELECT COUNT(*) AS total FROM appointments a LEFT JOIN reception_intake ri ON ri.appointment_id=a.id WHERE DATE(a.appointment_datetime)=CURDATE() AND a.status IN ('WAITING','CHECKED_IN','IN_PROGRESS') AND (ri.id IS NULL OR ri.preparation_status<>'READY')")
            nurse_pending = cursor.fetchone()["total"]
            cursor.execute("SELECT a.id AS appointment_id,CONCAT('CA-',LPAD(a.id,5,'0')) AS appointment_code,p.full_name AS patient_name,a.service_name,a.appointment_datetime,CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name,a.status FROM appointments a JOIN patients p ON p.id=a.patient_id JOIN users d ON d.id=a.doctor_id WHERE a.appointment_datetime>=NOW() AND a.status NOT IN ('CANCELLED','COMPLETED','NO_SHOW') ORDER BY a.appointment_datetime LIMIT 12")
            return _ok({"metrics":[total,pending,checked,nurse_pending],"upcoming":cursor.fetchall()},"Đã tải tổng quan tiếp nhận.")

        if action == "reception_patients":
            term = str(data.get("search") or "").strip()
            sql = "SELECT p.id,p.patient_code,p.full_name,p.date_of_birth,p.gender,p.address,p.occupation,u.phone_number,u.email FROM patients p JOIN users u ON u.id=p.user_id"
            params=[]
            if term:
                like=f"%{term}%"
                sql += " WHERE p.patient_code LIKE %s OR p.full_name LIKE %s OR u.phone_number LIKE %s OR u.email LIKE %s"
                params=[like,like,like,like]
            sql += " ORDER BY p.full_name LIMIT 300"
            cursor.execute(sql,params)
            return _ok(cursor.fetchall(),"Đã tải danh sách bệnh nhân.")

        if action == "reception_create_patient":
            full_name=str(data.get("full_name") or "").strip();phone=str(data.get("phone_number") or "").strip();email=str(data.get("email") or "").strip();address=str(data.get("address") or "").strip();occupation=str(data.get("occupation") or "").strip();dob=data.get("date_of_birth") or None;gender=str(data.get("gender") or "OTHER").upper()
            if not full_name:return _fail("Họ tên bệnh nhân là bắt buộc.")
            if phone:
                cursor.execute("SELECT id FROM users WHERE phone_number=%s",(phone,))
                if cursor.fetchone():return _fail("Số điện thoại đã có tài khoản/hồ sơ.")
            actor_id=user_id;username="bn_"+secrets.token_hex(5).upper();temporary_password=secrets.token_urlsafe(9)
            email=email or f"{username.lower()}@patient.local"
            now=datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
            cursor.execute("INSERT INTO users(password,last_login,is_superuser,username,first_name,last_name,email,is_staff,is_active,date_joined,role,phone_number,created_at,updated_at) VALUES(%s,NULL,0,%s,'','',%s,0,1,%s,'PATIENT',%s,%s,%s)",(_hash_password(temporary_password),username,email,now,phone or None,now,now))
            patient_user_id=cursor.lastrowid;patient_code="BN"+secrets.token_hex(5).upper()
            cursor.execute("INSERT INTO patients(patient_code,full_name,date_of_birth,gender,address,occupation,created_at,updated_at,user_id) VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s)",(patient_code,full_name,dob,gender,address,occupation,now,now,patient_user_id))
            patient_id=cursor.lastrowid
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details) VALUES(%s,NULL,'PATIENT_CREATE',%s)",(actor_id,f"patient_id={patient_id}; patient_code={patient_code}"))
            return _ok({"id":patient_id,"patient_code":patient_code,"username":username,"temporary_password":temporary_password},"Đã tạo hồ sơ bệnh nhân. Hãy cấp thông tin đăng nhập tạm thời cho bệnh nhân.")

        if action == "reception_update_patient":
            patient_id=data.get("patient_id")
            full_name=str(data.get("full_name") or "").strip()
            if not patient_id or not full_name: return _fail("Mã bệnh nhân và họ tên là bắt buộc.")
            cursor.execute("SELECT user_id FROM patients WHERE id=%s",(patient_id,));patient=cursor.fetchone()
            if not patient:return _fail("Không tìm thấy hồ sơ bệnh nhân.")
            cursor.execute("UPDATE patients SET full_name=%s,address=%s,occupation=%s,updated_at=NOW(6) WHERE id=%s",(full_name,str(data.get("address") or ""),str(data.get("occupation") or ""),patient_id))
            cursor.execute("UPDATE users SET phone_number=%s,email=%s,updated_at=NOW(6) WHERE id=%s",(str(data.get("phone_number") or "") or None,str(data.get("email") or ""),patient["user_id"]))
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details) VALUES(%s,NULL,'PATIENT_ADMIN_UPDATE',%s)",(user_id,f"patient_id={patient_id}"))
            return _ok(None,"Đã cập nhật thông tin hành chính.")

        if action == "reception_appointments":
            sql="SELECT a.id,CONCAT('CA-',LPAD(a.id,5,'0')) AS appointment_code,p.id AS patient_id,p.patient_code,p.full_name AS patient_name,u.phone_number,a.service_name,a.appointment_datetime,a.reason,a.status,a.doctor_id,CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name FROM appointments a JOIN patients p ON p.id=a.patient_id JOIN users u ON u.id=p.user_id JOIN users d ON d.id=a.doctor_id WHERE 1=1"
            params=[]
            if data.get("date_from"):sql+=" AND a.appointment_datetime >= %s";params.append(str(data["date_from"]) + " 00:00:00")
            if data.get("date_to"):sql+=" AND a.appointment_datetime < %s";params.append(str(data["date_to"]) + " 00:00:00")
            if data.get("status"):sql+=" AND a.status=%s";params.append(data["status"])
            if data.get("doctor_id"):sql+=" AND a.doctor_id=%s";params.append(data["doctor_id"])
            sql+=" ORDER BY a.appointment_datetime DESC LIMIT 500"
            cursor.execute(sql,params)
            return _ok(cursor.fetchall(),"Đã tải lịch hẹn.")

        if action == "reception_create_appointment":
            patient_id=data.get("patient_id");doctor_id=data.get("doctor_id");service=str(data.get("service_name") or "").strip();reason=str(data.get("reason") or "").strip();when=_as_mysql_datetime(data.get("appointment_datetime"))
            if not patient_id or not doctor_id or not service:return _fail("Bệnh nhân, bác sĩ và dịch vụ là bắt buộc.")
            cursor.execute("SELECT id FROM patients WHERE id=%s",(patient_id,));
            if not cursor.fetchone():return _fail("Hồ sơ bệnh nhân không tồn tại.")
            cursor.execute("SELECT id FROM users WHERE id=%s AND role='DOCTOR' AND is_active=1",(doctor_id,));
            if not cursor.fetchone():return _fail("Bác sĩ không tồn tại hoặc không hoạt động.")
            cursor.execute("SELECT id FROM appointments WHERE doctor_id=%s AND appointment_datetime=%s AND status NOT IN ('CANCELLED','NO_SHOW')",(doctor_id,when))
            if cursor.fetchone():return _fail("Bác sĩ đã có lịch ở thời điểm này. Vui lòng chọn giờ khác.")
            cursor.execute("INSERT INTO appointments(service_name,appointment_datetime,reason,status,created_at,updated_at,doctor_id,patient_id) VALUES(%s,%s,%s,'CONFIRMED',NOW(6),NOW(6),%s,%s)",(service,when,reason,doctor_id,patient_id));appointment_id=cursor.lastrowid
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details) VALUES(%s,%s,'APPOINTMENT_CREATE',%s)",(user_id,appointment_id,service))
            return _ok({"id":appointment_id},"Đã tạo và xác nhận lịch hẹn.")

        if action in ("reception_update_appointment","reception_checkin"):
            appointment_id=data.get("appointment_id");status=str(data.get("status") or "").upper()
            cursor.execute("SELECT id,status,doctor_id,appointment_datetime FROM appointments WHERE id=%s",(appointment_id,));appt=cursor.fetchone()
            if not appointment_id or not appt:return _fail("Không tìm thấy lịch hẹn.")
            if action == "reception_update_appointment" and not status:
                if appt["status"] in ("CANCELLED","COMPLETED","NO_SHOW"):return _fail("Không thể điều chỉnh lịch đã kết thúc.")
                new_when=_as_mysql_datetime(data.get("appointment_datetime") or appt["appointment_datetime"])
                doctor_id=data.get("doctor_id") or appt["doctor_id"]
                service=str(data.get("service_name") or "").strip()
                reason=str(data.get("reason") or "").strip()
                cursor.execute("SELECT id FROM users WHERE id=%s AND role='DOCTOR' AND is_active=1",(doctor_id,))
                if not cursor.fetchone():return _fail("Bác sĩ không hợp lệ.")
                cursor.execute("SELECT id FROM appointments WHERE doctor_id=%s AND appointment_datetime=%s AND id<>%s AND status NOT IN ('CANCELLED','NO_SHOW')",(doctor_id,new_when,appointment_id))
                if cursor.fetchone():return _fail("Bác sĩ đã có lịch ở thời điểm này.")
                cursor.execute("UPDATE appointments SET appointment_datetime=%s,doctor_id=%s,service_name=IF(%s='',service_name,%s),reason=%s,updated_at=NOW(6) WHERE id=%s",(new_when,doctor_id,service,service,reason,appointment_id))
                cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details) VALUES(%s,%s,'APPOINTMENT_RESCHEDULE',%s)",(user_id,appointment_id,new_when))
                return _ok(None,"Đã điều chỉnh lịch hẹn.")
            allowed_status={"PENDING","CONFIRMED","WAITING","CHECKED_IN","IN_PROGRESS","COMPLETED","CANCELLED","NO_SHOW"}
            if status not in allowed_status:return _fail("Trạng thái lịch hẹn không hợp lệ.")
            if appt["status"] in ("CANCELLED","COMPLETED") and status not in (appt["status"],):return _fail("Không thể thay đổi lịch đã hủy hoặc hoàn thành.")
            cursor.execute("UPDATE appointments SET status=%s,updated_at=NOW(6) WHERE id=%s",(status,appointment_id))
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details) VALUES(%s,%s,'APPOINTMENT_STATUS',%s)",(user_id,appointment_id,status))
            return _ok(None,"Đã cập nhật trạng thái tiếp đón.")

        if action == "nurse_queue":
            cursor.execute("SELECT a.id AS appointment_id,CONCAT('CA-',LPAD(a.id,5,'0')) AS appointment_code,p.full_name AS patient_name,p.patient_code,a.service_name,a.appointment_datetime,CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name,a.status,COALESCE(ri.preparation_status,'NOT_STARTED') AS preparation_status,COALESCE(ri.initial_note,'') AS initial_note,ri.temperature,ri.blood_pressure FROM appointments a JOIN patients p ON p.id=a.patient_id JOIN users d ON d.id=a.doctor_id LEFT JOIN reception_intake ri ON ri.appointment_id=a.id WHERE a.status IN ('WAITING','CHECKED_IN','IN_PROGRESS') ORDER BY a.appointment_datetime")
            return _ok(cursor.fetchall(),"Đã tải hàng đợi y tá.")

        if action == "nurse_save_intake":
            appointment_id=data.get("appointment_id");status=str(data.get("preparation_status") or "NOT_STARTED").upper();note=str(data.get("initial_note") or "").strip()
            if not appointment_id or status not in {"NOT_STARTED","PREPARING","READY"} or not note:return _fail("Ca khám, trạng thái chuẩn bị và thông tin ban đầu là bắt buộc.")
            cursor.execute("SELECT id,status FROM appointments WHERE id=%s",(appointment_id,));appt=cursor.fetchone()
            if not appt:return _fail("Không tìm thấy ca khám.")
            if appt["status"] not in ("WAITING","CHECKED_IN","IN_PROGRESS"):return _fail("Y tá chỉ ghi nhận ca đã được tiếp đón.")
            cursor.execute("INSERT INTO reception_intake(appointment_id,preparation_status,temperature,blood_pressure,initial_note,recorded_by) VALUES(%s,%s,%s,%s,%s,%s) ON DUPLICATE KEY UPDATE preparation_status=VALUES(preparation_status),temperature=VALUES(temperature),blood_pressure=VALUES(blood_pressure),initial_note=VALUES(initial_note),recorded_by=VALUES(recorded_by),updated_at=NOW(6)",(appointment_id,status,str(data.get("temperature") or "") or None,str(data.get("blood_pressure") or "") or None,note,user_id))
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details) VALUES(%s,%s,'NURSE_INTAKE',%s)",(user_id,appointment_id,status))
            if status=="READY":cursor.execute("UPDATE appointments SET status='IN_PROGRESS',updated_at=NOW(6) WHERE id=%s AND status IN ('WAITING','CHECKED_IN')",(appointment_id,))
            return _ok(None,"Đã lưu thông tin ban đầu và trạng thái chuẩn bị khám.")
        return _fail("Chức năng MOD-02/MOD-04 chưa được hỗ trợ.")

    def _dispatch(self, cursor, connection, action, data, user_id):
        if action.startswith("reception_") or action.startswith("nurse_"):
            return self._reception_dispatch(cursor, connection, action, data, user_id)
        if action == "login":
            return self._login(cursor, data)
        if action == "logout":
            return _ok(None, "Đã đăng xuất khỏi Socket Server.")
        if action == "register":
            return self._register(cursor, connection, data)
        if action == "doctors":
            # Tra ve thong tin bac si kem danh sach dich vu duoc gan.
            # Moi dich vu co ca id va name de Client loc va gui len khi dat lich.
            cursor.execute(
                """
                SELECT
                    u.id,
                    u.username,
                    u.first_name,
                    u.last_name,
                    u.email,
                    u.phone_number,
                    dp.specialty,
                    dp.qualification,
                    dp.experience_years,
                    dp.bio,
                    GROUP_CONCAT(
                        DISTINCT CONCAT(s.id, ':::', s.name)
                        ORDER BY s.id
                        SEPARATOR '~~~'
                    ) AS service_pairs
                FROM users AS u
                LEFT JOIN doctor_profiles AS dp
                    ON dp.doctor_id = u.id
                LEFT JOIN doctor_services AS ds
                    ON ds.doctor_id = u.id
                LEFT JOIN services AS s
                    ON s.id = ds.service_id
                    AND s.is_active = 1
                WHERE u.role = 'DOCTOR'
                    AND u.is_active = 1
                GROUP BY
                    u.id,
                    u.username,
                    u.first_name,
                    u.last_name,
                    u.email,
                    u.phone_number,
                    dp.specialty,
                    dp.qualification,
                    dp.experience_years,
                    dp.bio
                ORDER BY u.id
                """
            )

            rows = cursor.fetchall()
            doctors = []

            for row in rows:
                full_name = " ".join(
                    part for part in (
                        row.get("last_name"),
                        row.get("first_name")
                    ) if part
                ).strip()

                services = []
                raw_pairs = row.get("service_pairs") or ""
                for item in raw_pairs.split("~~~"):
                    if not item or ":::" not in item:
                        continue
                    service_id, service_name = item.split(":::", 1)
                    try:
                        service_id = int(service_id)
                    except (TypeError, ValueError):
                        continue
                    services.append({
                        "id": service_id,
                        "service_id": service_id,
                        "name": service_name.strip(),
                        "service_name": service_name.strip(),
                    })

                specialty = row.get("specialty") or ""
                service_names = [item["name"] for item in services]
                service_ids = [item["id"] for item in services]

                doctors.append({
                    "id": row["id"],
                    "user_id": row["id"],
                    "doctor_id": row["id"],
                    "username": row.get("username"),
                    "full_name": full_name or row.get("username", ""),
                    "email": row.get("email"),
                    "phone_number": row.get("phone_number"),
                    "specialty": specialty,
                    "specialization": specialty,
                    "speciality": specialty,
                    "qualification": row.get("qualification"),
                    "experience_years": row.get("experience_years"),
                    "bio": row.get("bio"),
                    "services": services,
                    "service_list": services,
                    "service_names": service_names,
                    "service_ids": service_ids,
                    "services_text": ", ".join(service_names),
                })

            return _ok(
                doctors,
                "Đã tải danh sách bác sĩ kèm chuyên môn và dịch vụ."
            )

        if action == "services":
            sql = "SELECT id,name,category,description,price,duration,is_active FROM services WHERE is_active=1"
            params = []
            if data.get("search"):
                sql += " AND (name LIKE %s OR description LIKE %s)"
                term = f"%{data['search']}%"
                params.extend([term, term])
            if data.get("category"):
                sql += " AND category=%s"
                params.append(data["category"])
            sql += " ORDER BY name"
            cursor.execute(sql, params)
            return _ok(cursor.fetchall(), "Đã tải danh sách dịch vụ.")
        if action == "current_user":
            if not user_id:
                return _fail("Phiên đăng nhập không hợp lệ.")
            cursor.execute("SELECT * FROM users WHERE id=%s AND is_active=1", (user_id,))
            row = cursor.fetchone()
            return _ok(_user_dict(row), "Đã lấy thông tin tài khoản.") if row else _fail("Không tìm thấy tài khoản.")
        if action == "patient_profile":
            patient = _require_patient(cursor, user_id)
            profile = _profile(cursor, user_id)
            return _ok(profile, "Đã lấy hồ sơ bệnh nhân.")
        if action == "update_patient_profile":
            patient = _require_patient(cursor, user_id)
            full_name = data.get("full_name", patient.get("full_name"))
            if not str(full_name or "").strip():
                return _fail("Họ và tên không được để trống.")
            cursor.execute(
                "UPDATE patients SET full_name=%s,date_of_birth=%s,gender=%s,address=%s,occupation=%s,updated_at=NOW(6) WHERE id=%s",
                (full_name, data.get("date_of_birth") or None, data.get("gender", patient.get("gender", "")),
                 data.get("address", patient.get("address", "")), data.get("occupation", patient.get("occupation", "")), patient["id"]),
            )
            cursor.execute("UPDATE users SET email=%s,phone_number=%s,updated_at=NOW(6) WHERE id=%s",
                           (data.get("email", ""), data.get("phone_number", ""), user_id))
            return _ok(_profile(cursor, user_id), "Cập nhật hồ sơ thành công.")
        # ======================================================
        # DOCTOR ACTIONS - dùng user_id lấy từ session Socket
        # ======================================================
        if action == "doctor_appointments":
            _require_doctor(cursor, user_id)
            cursor.execute(
                "SELECT a.id, a.service_name, a.appointment_datetime, a.reason, a.status, "
                "a.patient_id, a.doctor_id, p.full_name AS patient_name, "
                "p.patient_code, u.phone_number AS patient_phone "
                "FROM appointments a "
                "JOIN patients p ON p.id=a.patient_id "
                "JOIN users u ON u.id=p.user_id "
                "WHERE a.doctor_id=%s "
                "ORDER BY a.appointment_datetime ASC",
                (user_id,),
            )
            return _ok(cursor.fetchall(), "Đã tải lịch hẹn được phân công cho bác sĩ.")

        if action == "doctor_update_appointment_status":
            _require_doctor(cursor, user_id)
            appointment_id = data.get("appointment_id")
            new_status = str(data.get("status", "")).strip().upper()
            allowed_statuses = {"CONFIRMED", "COMPLETED", "CANCELLED"}
            if not appointment_id or new_status not in allowed_statuses:
                return _fail("Mã lịch hẹn hoặc trạng thái không hợp lệ.")
            cursor.execute(
                "SELECT id, status FROM appointments WHERE id=%s AND doctor_id=%s",
                (appointment_id, user_id),
            )
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("Không tìm thấy lịch hẹn được phân công cho bác sĩ này.")
            if appointment["status"] in ("CANCELLED", "COMPLETED"):
                return _fail("Lịch hẹn đã hủy hoặc hoàn thành, không thể đổi trạng thái.")
            cursor.execute(
                "UPDATE appointments SET status=%s, updated_at=NOW(6) "
                "WHERE id=%s AND doctor_id=%s",
                (new_status, appointment_id, user_id),
            )
            return _ok(None, "Đã cập nhật trạng thái lịch hẹn.")

        if action == "doctor_medical_records":
            _require_doctor(cursor, user_id)
            cursor.execute(
                "SELECT m.id, m.examination_date, m.service_name, m.diagnosis, m.result, "
                "m.treatment, m.follow_up_date, m.appointment_id, m.patient_id, "
                "p.full_name AS patient_name, p.patient_code "
                "FROM medical_records m "
                "JOIN patients p ON p.id=m.patient_id "
                "WHERE m.doctor_id=%s ORDER BY m.examination_date DESC",
                (user_id,),
            )
            return _ok(cursor.fetchall(), "Đã tải hồ sơ khám do bác sĩ lập.")

        if action == "doctor_create_medical_record":
            _require_doctor(cursor, user_id)
            appointment_id = data.get("appointment_id")
            diagnosis = str(data.get("diagnosis", "")).strip()
            result_text = str(data.get("result", "")).strip()
            treatment = str(data.get("treatment", "")).strip()
            follow_up_date = data.get("follow_up_date") or None
            if not appointment_id or not diagnosis:
                return _fail("Vui lòng chọn lịch hẹn và nhập chẩn đoán.")
            cursor.execute(
                "SELECT id, patient_id, service_name, status FROM appointments "
                "WHERE id=%s AND doctor_id=%s",
                (appointment_id, user_id),
            )
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("Lịch hẹn không thuộc bác sĩ đang đăng nhập.")
            if appointment["status"] != "COMPLETED":
                return _fail("Chỉ lập hồ sơ cho lịch hẹn đã hoàn thành.")
            cursor.execute(
                "SELECT id FROM medical_records WHERE appointment_id=%s",
                (appointment_id,),
            )
            if cursor.fetchone():
                return _fail("Lịch hẹn này đã có hồ sơ khám.")
            cursor.execute(
                "INSERT INTO medical_records "
                "(examination_date, service_name, diagnosis, result, treatment, follow_up_date, "
                "created_at, appointment_id, doctor_id, patient_id) "
                "VALUES(NOW(6), %s, %s, %s, %s, %s, NOW(6), %s, %s, %s)",
                (
                    appointment["service_name"],
                    diagnosis,
                    result_text,
                    treatment,
                    follow_up_date,
                    appointment_id,
                    user_id,
                    appointment["patient_id"]
                )
            )
            return _ok({"id": cursor.lastrowid}, "Đã tạo hồ sơ khám bệnh.")

        if action == "assistant_appointments":
            assistant = _require_assistant(cursor, user_id)

            cursor.execute(
                """
                SELECT
                    a.id,
                    a.service_name,
                    a.appointment_datetime,
                    a.status,
                    a.doctor_id,
                    CONCAT_WS(' ', d.last_name, d.first_name)
                        AS doctor_name,
                    p.full_name AS patient_name,
                    p.patient_code
                FROM assistant_appointment_assignments aa
                JOIN appointments a
                    ON a.id = aa.appointment_id
                JOIN users d
                    ON d.id = a.doctor_id
                JOIN patients p
                    ON p.id = a.patient_id
                WHERE aa.assistant_id = %s
                ORDER BY a.appointment_datetime ASC
                """,
                (assistant["id"],)
            )

            return _ok(
                cursor.fetchall(),
                "Đã tải các ca khám được phân công."
            )

        if action == "assistant_preparation_tasks":
            assistant = _require_assistant(cursor, user_id)

            cursor.execute(
                """
                SELECT
                    id,
                    appointment_id,
                    task_name,
                    status,
                    note,
                    created_at,
                    updated_at
                FROM assistant_preparation_tasks
                WHERE assistant_id = %s
                ORDER BY created_at DESC, id DESC
                """,
                (assistant["id"],)
            )

            return _ok(
                cursor.fetchall(),
                "Đã tải danh sách công việc chuẩn bị."
            )

        if action == "assistant_update_preparation_status":
            assistant = _require_assistant(cursor, user_id)

            task_id = data.get("task_id")
            status = str(data.get("status", "")).strip().upper()

            allowed_statuses = {
                "PENDING",
                "IN_PROGRESS",
                "COMPLETED",
            }

            if not task_id:
                return _fail("Thiếu mã công việc.")

            if status not in allowed_statuses:
                return _fail("Trạng thái công việc không hợp lệ.")

            cursor.execute(
                """
                SELECT id
                FROM assistant_preparation_tasks
                WHERE id = %s
                AND assistant_id = %s
                """,
                (task_id, assistant["id"])
            )

            if not cursor.fetchone():
                return _fail(
                    "Không tìm thấy công việc được giao cho tài khoản này."
                )

            cursor.execute(
                """
                UPDATE assistant_preparation_tasks
                SET status = %s,
                    updated_at = NOW(6)
                WHERE id = %s
                AND assistant_id = %s
                """,
                (status, task_id, assistant["id"])
            )

            return _ok(
                None,
                "Cập nhật trạng thái công việc thành công."
            )

        if action == "assistant_create_support_log":
            assistant = _require_assistant(cursor, user_id)

            # Kiểm tra và chuẩn hóa dữ liệu đầu vào
            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("Mã lịch hẹn không hợp lệ.")

            support_type = str(data.get("support_type", "")).strip()
            content = str(data.get("content", "")).strip()

            if appointment_id <= 0:
                return _fail("Mã lịch hẹn không hợp lệ.")

            if not support_type:
                return _fail("Vui lòng nhập loại hỗ trợ.")

            if not content:
                return _fail("Vui lòng nhập nội dung hỗ trợ.")

            # Chỉ cho phép phụ tá ghi nhận hỗ trợ
            # đối với lịch hẹn được phân công cho mình
            cursor.execute(
                """
                SELECT appointment_id
                FROM assistant_appointment_assignments
                WHERE appointment_id = %s
                  AND assistant_id = %s
                """,
                (appointment_id, assistant["id"])
            )

            assignment = cursor.fetchone()

            if not assignment:
                return _fail(
                    "Lịch hẹn không được phân công cho phụ tá này."
                )

            # Lưu ghi nhận hỗ trợ vào database
            cursor.execute(
                """
                INSERT INTO assistant_support_logs (
                    appointment_id,
                    assistant_id,
                    support_type,
                    content,
                    created_at
                )
                VALUES (%s, %s, %s, %s, NOW(6))
                """,
                (
                    appointment_id,
                    assistant["id"],
                    support_type,
                    content
                )
            )

            return _ok(
                {"id": cursor.lastrowid},
                "Đã lưu ghi nhận hỗ trợ bác sĩ thành công."
            )

        if action == "appointments":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "SELECT a.id,a.service_name,a.appointment_datetime,a.reason,a.status,a.doctor_id, "
                "CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name "
                "FROM appointments a JOIN users d ON d.id=a.doctor_id "
                "WHERE a.patient_id=%s ORDER BY a.appointment_datetime DESC", (patient["id"],)
            )
            return _ok(cursor.fetchall(), "Đã tải lịch hẹn.")
        if action == "create_appointment":
            patient = _require_patient(cursor, user_id)

            doctor_id = data.get("doctor_id") or data.get("doctor")
            service_id = data.get("service_id") or data.get("service")
            service_name = str(data.get("service_name", "")).strip()
            reason = str(data.get("reason", "")).strip()
            appointment_datetime = _as_mysql_datetime(
                data.get("appointment_datetime")
            )

            if not doctor_id or (not service_id and not service_name) or not reason:
                return _fail(
                    "Vui lòng chọn bác sĩ, dịch vụ và nhập lý do khám."
                )

            try:
                doctor_id = int(doctor_id)
            except (TypeError, ValueError):
                return _fail("Mã bác sĩ không hợp lệ.")

            cursor.execute(
                """
                SELECT id
                FROM users
                WHERE id = %s
                  AND role = 'DOCTOR'
                  AND is_active = 1
                """,
                (doctor_id,)
            )
            if not cursor.fetchone():
                return _fail("Bác sĩ không tồn tại hoặc không hoạt động.")

            # Bat buoc dich vu phai duoc gan cho bac si trong doctor_services.
            if service_id:
                try:
                    service_id = int(service_id)
                except (TypeError, ValueError):
                    return _fail("Mã dịch vụ không hợp lệ.")

                cursor.execute(
                    """
                    SELECT s.id, s.name
                    FROM doctor_services ds
                    JOIN services s ON s.id = ds.service_id
                    WHERE ds.doctor_id = %s
                      AND s.id = %s
                      AND s.is_active = 1
                    LIMIT 1
                    """,
                    (doctor_id, service_id)
                )
            else:
                cursor.execute(
                    """
                    SELECT s.id, s.name
                    FROM doctor_services ds
                    JOIN services s ON s.id = ds.service_id
                    WHERE ds.doctor_id = %s
                      AND s.name = %s
                      AND s.is_active = 1
                    LIMIT 1
                    """,
                    (doctor_id, service_name)
                )

            assigned_service = cursor.fetchone()
            if not assigned_service:
                return _fail(
                    "Dịch vụ đã chọn không thuộc phạm vi thực hiện "
                    "của bác sĩ này. Vui lòng chọn lại bác sĩ hoặc dịch vụ."
                )

            # Dung ten dich vu lay tu database, khong tin ten tu Client gui len.
            service_name = assigned_service["name"]

            cursor.execute(
                """
                INSERT INTO appointments(
                    service_name,
                    appointment_datetime,
                    reason,
                    status,
                    created_at,
                    updated_at,
                    doctor_id,
                    patient_id
                )
                VALUES(%s, %s, %s, 'PENDING', NOW(6), NOW(6), %s, %s)
                """,
                (
                    service_name,
                    appointment_datetime,
                    reason,
                    doctor_id,
                    patient["id"]
                )
            )
            return _ok(
                {
                    "id": cursor.lastrowid,
                    "doctor_id": doctor_id,
                    "service_id": assigned_service["id"],
                    "service_name": service_name,
                },
                "Đặt lịch khám thành công."
            )

        if action in ("update_appointment", "cancel_appointment"):
            patient = _require_patient(cursor, user_id)
            appointment_id = data.get("appointment_id")
            cursor.execute("SELECT id,status FROM appointments WHERE id=%s AND patient_id=%s", (appointment_id, patient["id"]))
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("Không tìm thấy lịch hẹn của bệnh nhân.")
            if appointment["status"] in ("CANCELLED", "COMPLETED"):
                return _fail("Không thể thay đổi lịch hẹn đã hủy hoặc hoàn thành.")
            if action == "cancel_appointment":
                cursor.execute("UPDATE appointments SET status='CANCELLED',updated_at=NOW(6) WHERE id=%s", (appointment_id,))
                return _ok(None, "Đã hủy lịch hẹn.")
            fields, values = [], []
            if data.get("appointment_datetime"):
                fields.append("appointment_datetime=%s")
                values.append(_as_mysql_datetime(data["appointment_datetime"]))
            if data.get("reason") is not None:
                fields.append("reason=%s")
                values.append(data["reason"])
            if data.get("doctor") or data.get("doctor_id"):
                doctor_id = data.get("doctor") or data.get("doctor_id")
                cursor.execute("SELECT id FROM users WHERE id=%s AND role='DOCTOR' AND is_active=1", (doctor_id,))
                if not cursor.fetchone():
                    return _fail("Bác sĩ không hợp lệ.")
                fields.append("doctor_id=%s")
                values.append(doctor_id)
            if not fields:
                return _fail("Không có dữ liệu cần cập nhật.")
            fields.append("updated_at=NOW(6)")
            values.append(appointment_id)
            cursor.execute(f"UPDATE appointments SET {', '.join(fields)} WHERE id=%s", values)
            return _ok(None, "Cập nhật lịch hẹn thành công.")
        if action in ("medical_records", "medical_record_detail"):
            patient = _require_patient(cursor, user_id)
            sql = (
                "SELECT m.id,m.examination_date,m.service_name,m.diagnosis,m.result,m.treatment,m.follow_up_date,"
                "m.appointment_id,m.doctor_id,CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name "
                "FROM medical_records m JOIN users d ON d.id=m.doctor_id WHERE m.patient_id=%s"
            )
            params = [patient["id"]]
            if action == "medical_record_detail":
                sql += " AND m.id=%s"
                params.append(data.get("record_id"))
            sql += " ORDER BY m.examination_date DESC"
            cursor.execute(sql, params)
            rows = cursor.fetchall()
            if action == "medical_record_detail":
                return _ok(rows[0], "Đã lấy hồ sơ khám.") if rows else _fail("Không tìm thấy hồ sơ khám.")
            return _ok(rows, "Đã tải lịch sử khám.")
        if action == "reviews":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "SELECT r.id,r.service_id,s.name AS service_name,r.rating,r.comment,r.created_at "
                "FROM reviews r JOIN services s ON s.id=r.service_id WHERE r.patient_id=%s ORDER BY r.created_at DESC",
                (patient["id"],),
            )
            return _ok(cursor.fetchall(), "Đã tải đánh giá.")
        if action == "create_review":
            patient = _require_patient(cursor, user_id)
            service_id, rating = data.get("service_id") or data.get("service"), int(data.get("rating", 0))
            comment = str(data.get("comment", "")).strip()
            if not service_id or not 1 <= rating <= 5 or not comment:
                return _fail("Vui lòng chọn dịch vụ, số sao từ 1 đến 5 và nhập nội dung.")
            cursor.execute("SELECT id FROM services WHERE id=%s AND is_active=1", (service_id,))
            if not cursor.fetchone():
                return _fail("Dịch vụ không tồn tại hoặc không hoạt động.")
            cursor.execute("INSERT INTO reviews(rating,comment,created_at,updated_at,patient_id,service_id) VALUES(%s,%s,NOW(6),NOW(6),%s,%s)",
                           (rating, comment, patient["id"], service_id))
            return _ok({"id": cursor.lastrowid}, "Gửi đánh giá thành công.")
        if action == "update_review":
            patient = _require_patient(cursor, user_id)
            review_id = data.get("review_id")
            rating = int(data.get("rating", 0))
            comment = str(data.get("comment", "")).strip()
            if not 1 <= rating <= 5 or not comment:
                return _fail("Số sao phải từ 1 đến 5 và nội dung không được trống.")
            cursor.execute("UPDATE reviews SET rating=%s,comment=%s,updated_at=NOW(6) WHERE id=%s AND patient_id=%s",
                           (rating, comment, review_id, patient["id"]))
            return _ok(None, "Cập nhật đánh giá thành công.") if cursor.rowcount else _fail("Không tìm thấy đánh giá.")
        if action == "delete_review":
            patient = _require_patient(cursor, user_id)
            cursor.execute("DELETE FROM reviews WHERE id=%s AND patient_id=%s", (data.get("review_id"), patient["id"]))
            return _ok(None, "Đã xóa đánh giá.") if cursor.rowcount else _fail("Không tìm thấy đánh giá.")
        return _fail(f"Chức năng chưa được hỗ trợ: {action}")

    def _login(self, cursor, data):
        username, password = str(data.get("username", "")).strip(), str(data.get("password", ""))
        if not username or not password:
            return _fail("Vui lòng nhập tên đăng nhập và mật khẩu.")
        cursor.execute("SELECT * FROM users WHERE username=%s AND is_active=1", (username,))
        user = cursor.fetchone()
        if not user or not _check_password(password, user.get("password", "")):
            return _fail("Tên đăng nhập hoặc mật khẩu không đúng.")
        return _ok(_user_dict(user), "Đăng nhập thành công.")

    def _register(self, cursor, connection, data):
        username = str(data.get("username", "")).strip()
        full_name = str(data.get("full_name", "")).strip()
        password = str(data.get("password", ""))
        email = str(data.get("email", "")).strip()
        phone = str(data.get("phone_number", "")).strip()
        if len(username) < 4 or not full_name or len(password) < 8 or not email:
            return _fail("Thông tin đăng ký chưa hợp lệ.")
        cursor.execute("SELECT id FROM users WHERE username=%s OR email=%s OR phone_number=%s", (username, email, phone))
        if cursor.fetchone():
            return _fail("Tên đăng nhập, email hoặc số điện thoại đã được sử dụng.")
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
        cursor.execute(
            "INSERT INTO users(password,last_login,is_superuser,username,first_name,last_name,email,is_staff,is_active,date_joined,role,phone_number,created_at,updated_at) "
            "VALUES(%s,NULL,0,%s,'','',%s,0,1,%s,'PATIENT',%s,%s,%s)",
            (_hash_password(password), username, email, now, phone or None, now, now),
        )
        user_id = cursor.lastrowid
        patient_code = "BN" + secrets.token_hex(5).upper()
        cursor.execute(
            "INSERT INTO patients(patient_code,full_name,date_of_birth,gender,address,occupation,created_at,updated_at,user_id) "
            "VALUES(%s,%s,NULL,'','','',%s,%s,%s)",
            (patient_code, full_name, now, now, user_id),
        )
        return _ok({"id": user_id, "username": username, "full_name": full_name, "role": "PATIENT"}, "Đăng ký tài khoản thành công.")
