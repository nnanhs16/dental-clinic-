"""Điều phối gói tin JSON nhận từ TCP Client và xử lý nghiệp vụ Dental Clinic."""
import base64
import hashlib
import hmac
import secrets
import threading
from datetime import datetime, date, timedelta, timezone
from zoneinfo import ZoneInfo
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from server import admin_handler, recruitment_handler
from server.management_handler import ManagementRequestHandler
from server.database import get_connection
from server.patient_features import (
    issue_otp, verify_otp, refresh_reminders, tier_for_points, send_appointment_confirmation,
)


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
        "SELECT u.id, u.username, u.email, u.phone_number, u.role, u.email_verified, u.phone_verified, "
        "p.id AS patient_id, p.patient_code, p.full_name, p.date_of_birth, "
        "p.gender, p.address, p.occupation "
        "FROM users u JOIN patients p ON p.user_id=u.id WHERE u.id=%s",
        (user_id,),
    )
    row = cursor.fetchone()
    if not row:
        return None
    return {k: row.get(k) for k in (
        "id", "username", "email", "phone_number", "role", "email_verified", "phone_verified", "patient_id",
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


def _parse_assistant_integer(value, label, minimum):
    try:
        if isinstance(value, bool):
            raise ValueError
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} phải là số nguyên hợp lệ.") from None
    if parsed < minimum or str(value).strip() != str(parsed):
        raise ValueError(f"{label} phải lớn hơn hoặc bằng {minimum}.")
    return parsed


def _as_mysql_datetime(value):
    """Chuyển ISO datetime từ Client về giờ Việt Nam trước khi lưu MySQL DATETIME."""
    if not value:
        raise ValueError("Thiếu ngày giờ.")
    raw = str(value).strip().replace("Z", "+00:00")
    parsed = datetime.fromisoformat(raw)
    if parsed.tzinfo is not None:
        parsed = parsed.astimezone(ZoneInfo("Asia/Ho_Chi_Minh")).replace(tzinfo=None)
    return parsed


def _validate_future_appointment(value):
    appointment_dt = _as_mysql_datetime(value)
    now_vn = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).replace(tzinfo=None)
    if appointment_dt <= now_vn:
        raise ValueError("Không thể đặt hoặc đổi lịch vào thời gian đã qua.")
    return appointment_dt


def _require_receptionist(cursor, user_id):
    """Xác thực tài khoản lễ tân đang hoạt động."""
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

    if user["role"] != "RECEPTIONIST":
        raise PermissionError(
            "Chức năng này chỉ dành cho tài khoản lễ tân."
        )

    return user

def _require_nurse(cursor, user_id):
    """Xác thực tài khoản y tá đang hoạt động."""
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

    if user["role"] != "NURSE":
        raise PermissionError(
            "Chức năng này chỉ dành cho tài khoản y tá."
        )

    return user

def _assign_nurses_for_appointment(cursor, appointment_id, assigned_by):
    # The caller holds a lock on the appointment until check-in commits.
    cursor.execute(
        """
        INSERT INTO nurse_appointment_assignments
            (nurse_id, appointment_id, assigned_by, status)
        SELECT DISTINCT u.id, a.id, %s, 'ASSIGNED'
        FROM appointments a
        JOIN work_schedules ws ON ws.work_date = DATE(a.appointment_datetime)
        JOIN employees e ON e.id = ws.employee_id
        JOIN users u ON u.id = e.user_id
        LEFT JOIN nurse_appointment_assignments existing
            ON existing.appointment_id = a.id AND existing.nurse_id = u.id
        WHERE a.id = %s AND u.role = 'NURSE' AND u.is_active = 1
            AND ws.status IN ('SCHEDULED', 'IN_PROGRESS', 'COMPLETED')
            AND existing.id IS NULL
        """,
        (assigned_by, appointment_id),
    )


def _require_nurse_assignment(cursor, nurse_id, appointment_id):
    """Chỉ cho Nurse truy cập ca khám đã được phân công."""
    try:
        appointment_id = int(appointment_id)
    except (TypeError, ValueError):
        raise ValueError("Mã lịch hẹn không hợp lệ.")

    cursor.execute(
        """
        SELECT id
        FROM nurse_appointment_assignments
        WHERE nurse_id = %s
          AND appointment_id = %s
          AND status = 'ASSIGNED'
        LIMIT 1
        """,
        (nurse_id, appointment_id)
    )

    if not cursor.fetchone():
        raise PermissionError(
            "Bạn không được phân công phụ trách lịch hẹn này."
        )

    return appointment_id

class SocketRequestHandler:
    def __init__(self):
        self.management = ManagementRequestHandler()
        self.sessions = {}
        self.sessions_lock = threading.Lock()

    def _prune_sessions(self):
        now = datetime.now(timezone.utc)
        expired = [token for token, (_, until) in self.sessions.items() if until <= now]
        for token in expired:
            del self.sessions[token]

    def _resolve_session(self, token):
        if not isinstance(token, str) or not token:
            return None
        with self.sessions_lock:
            self._prune_sessions()
            return self.sessions.get(token, (None, None))[0]

    def session_rows(self):
        with self.sessions_lock:
            self._prune_sessions()
            return [{"user_id": user_id, "expires_at": until.isoformat()}
                    for user_id, until in self.sessions.values()]

    def revoke_sessions(self, user_id):
        with self.sessions_lock:
            tokens = [token for token, (uid, _) in self.sessions.items() if uid == user_id]
            for token in tokens:
                del self.sessions[token]

    def handle(self, packet):
        if not isinstance(packet, dict):
            return _fail("Gói tin không hợp lệ.")
        action = str(packet.get("action", "")).strip()
        data = packet.get("data") or {}
        if not isinstance(data, dict):
            return _fail("Trường data phải là JSON object.")

        # User ID không lấy trực tiếp từ gói tin để tránh Client giả mạo ID.
        public_actions = {
            "login",
            "register",
            "doctors",
            "services",
            "doctor_reviews",
            "forgot_password_request",
            "forgot_password_reset",
        }
        session_token = packet.get("session_token")
        user_id = None if action in public_actions else self._resolve_session(session_token)
        staff_action = action.startswith(("admin_", "recruitment_"))
        staff_reads = (
            "admin_audit", "recruitment_list", "recruitment_review_queue", "recruitment_history",
            "recruitment_review_access", "recruitment_review_permissions", "recruitment_options",
        )
        if action not in public_actions and not user_id:
            if staff_action:
                admin_handler.record_event(None, action, "DENIED")
            return _fail("Phiên Socket không hợp lệ hoặc đã hết hiệu lực. Vui lòng đăng nhập lại.")

        logged_user = user_id
        target = data.get("user_id", data.get("id"))
        try:
            with get_connection() as connection:
                with connection.cursor() as cursor:
                    if user_id and action != "logout":
                        cursor.execute("SELECT is_active FROM users WHERE id=%s", (user_id,))
                        account = cursor.fetchone()
                        if not account or not account["is_active"]:
                            self.revoke_sessions(user_id)
                            raise PermissionError("Tài khoản không tồn tại hoặc đã bị khóa.")
                    result = self._dispatch(cursor, connection, action, data, user_id)
                    if result.get("success"):
                        if action == "login":
                            duration = admin_handler.policy(cursor, "session_minutes")
                            logged_user = result["data"]["id"]
                        connection.commit()
                    elif action == "login":
                        connection.commit()
                    else:
                        connection.rollback()
            outcome = "OK" if result.get("success") else "DENIED"
            if result.get("success"):
                if action == "login":
                    token = secrets.token_urlsafe(32)
                    result["data"]["session_token"] = token
                    with self.sessions_lock:
                        self._prune_sessions()
                        self.sessions[token] = (
                            logged_user, datetime.now(timezone.utc) + timedelta(minutes=duration),
                        )
                elif action == "create_appointment":
                    self._send_booking_email(user_id, result)
                elif action.startswith("recruitment_") and action not in staff_reads:
                    target = result["data"]["id"]
                elif action in ("admin_create_backup", "admin_restore_backup"):
                    target = result["data"]["backup_id"]
                elif action == "logout" and session_token:
                    with self.sessions_lock:
                        self.sessions.pop(session_token, None)
                elif action in ("admin_save_account", "admin_revoke_sessions", "forgot_password_reset",
                                "mgmt_owner_assign_role"):
                    target = result["data"]["id"]
                    self.revoke_sessions(target)
        except (PermissionError, ValueError) as exc:
            result, outcome = _fail(str(exc)), "DENIED"
        except Exception as exc:
            import traceback

            print(
                f"[SERVER ERROR] {action[:80]}: "
                f"{type(exc).__name__}: {exc}"
            )
            traceback.print_exc()

            result, outcome = _fail(
                "Server không thể xử lý yêu cầu. "
                "Vui lòng kiểm tra dữ liệu hoặc kết nối database."
            ), "ERROR"

        staff_mutation = staff_action and action not in staff_reads
        legacy_mutation = logged_user and outcome == "OK" and action.startswith((
            "create_", "update_", "delete_", "cancel_", "doctor_update_", "doctor_create_",
            "assistant_update_", "assistant_create_", "mgmt_create_", "mgmt_update_",
            "mgmt_delete_", "mgmt_adjust_", "mgmt_review_", "mgmt_toggle_",
        ))
        if staff_mutation or action in ("login", "logout", "forgot_password_reset") or outcome == "ERROR" or legacy_mutation or (
            staff_action and outcome == "DENIED"
        ):
            admin_handler.record_event(logged_user, action, outcome, target)
        return result

    def _send_booking_email(self, user_id, result):
        appointment_id = result["data"]["id"]
        email_sent = False
        message = "Đã đặt lịch và gửi email xác nhận đã nhận yêu cầu."
        try:
            with get_connection() as connection, connection.cursor() as cursor:
                cursor.execute(
                    "SELECT u.email,p.full_name,a.service_name,a.appointment_datetime,"
                    "CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name "
                    "FROM appointments a JOIN patients p ON p.id=a.patient_id "
                    "JOIN users u ON u.id=p.user_id JOIN users d ON d.id=a.doctor_id "
                    "WHERE a.id=%s AND p.user_id=%s",
                    (appointment_id, user_id),
                )
                appointment = cursor.fetchone()
            email = (appointment["email"] or "").strip() if appointment else ""
            if email:
                send_appointment_confirmation(
                    email, appointment["full_name"], appointment_id, appointment["service_name"],
                    appointment["doctor_name"], appointment["appointment_datetime"],
                )
                email_sent = True
            else:
                message = "Đã đặt lịch. Hãy cập nhật email trong hồ sơ để nhận thư xác nhận."
        except Exception as exc:
            print(f"[BOOKING EMAIL] appointment={appointment_id}: {type(exc).__name__}")
            message = "Đã đặt lịch, nhưng chưa gửi được email. Bạn có thể xem lịch trong ứng dụng."
        result["data"]["email_sent"] = email_sent
        result["message"] = message

    def _dispatch(self, cursor, connection, action, data, user_id):

        # ==================== ACCOUNTING: INVOICE ====================
        if action == "accounting_invoice_form_data":
            _require_receptionist(cursor, user_id)

            cursor.execute("""
                SELECT id, patient_code, full_name
                FROM patients
                ORDER BY full_name, id
            """)
            patients = cursor.fetchall() or []

            cursor.execute("""
                SELECT id, name, category, price, duration
                FROM services
                WHERE is_active = 1
                ORDER BY name, id
            """)
            services = cursor.fetchall() or []

            # Chuyển Decimal thành số để JSON socket serialize được.
            for service in services:
                service["price"] = float(service.get("price") or 0)

            return _ok(
                {"patients": patients, "services": services},
                "Đã tải danh sách bệnh nhân và dịch vụ."
            )

        if action == "accounting_create_invoice":
            _require_receptionist(cursor, user_id)


            patient_id = data.get("patient_id")
            raw_items = data.get("items")
            note = str(data.get("note", "")).strip()
            payment_method = str(data.get("payment_method", "CASH")).strip().upper()
            allowed_methods = {"CASH", "BANK_TRANSFER", "CARD", "OTHER"}

            if not patient_id:
                return _fail("Vui lòng chọn bệnh nhân.")
            if not isinstance(raw_items, list) or not raw_items:
                return _fail("Hóa đơn phải có ít nhất một dịch vụ.")
            if payment_method not in allowed_methods:
                return _fail("Phương thức thanh toán không hợp lệ.")

            try:
                discount = Decimal(str(data.get("discount", 0))).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
                paid_amount = Decimal(str(data.get("paid_amount", 0))).quantize(
                    Decimal("0.01"), rounding=ROUND_HALF_UP
                )
            except (InvalidOperation, TypeError, ValueError):
                return _fail("Số tiền giảm giá hoặc thanh toán không hợp lệ.")

            if discount < 0 or paid_amount < 0:
                return _fail("Số tiền không được âm.")

            cursor.execute(
                "SELECT id, patient_code FROM patients WHERE id=%s",
                (patient_id,)
            )
            patient = cursor.fetchone()
            if not patient:
                return _fail("Không tìm thấy bệnh nhân đã chọn.")

            # Lấy giá dịch vụ trực tiếp từ DB, không tin đơn giá gửi từ Client.
            normalized_items = []
            subtotal = Decimal("0.00")
            for item in raw_items:
                service_id = item.get("service_id")
                try:
                    quantity = int(item.get("quantity", 1))
                except (TypeError, ValueError):
                    return _fail("Số lượng dịch vụ không hợp lệ.")
                if not service_id or quantity < 1 or quantity > 100:
                    return _fail("Dịch vụ hoặc số lượng không hợp lệ.")

                cursor.execute(
                    "SELECT id, name, price FROM services WHERE id=%s AND is_active=1",
                    (service_id,)
                )
                service = cursor.fetchone()
                if not service:
                    return _fail(f"Dịch vụ ID {service_id} không tồn tại hoặc đã ngừng hoạt động.")

                unit_price = Decimal(str(service["price"])).quantize(Decimal("0.01"))
                line_total = (unit_price * quantity).quantize(Decimal("0.01"))
                subtotal += line_total
                normalized_items.append({
                    "service_id": service["id"],
                    "description": service["name"],
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "line_total": line_total,
                })

            if discount > subtotal:
                return _fail("Giảm giá không được lớn hơn tổng tiền dịch vụ.")

            total_amount = (subtotal - discount).quantize(Decimal("0.01"))
            # Theo nghiệp vụ dự án: tạo hóa đơn là tự động thanh toán đủ
            paid_amount = total_amount

            balance = Decimal("0.00")

            if total_amount > 0:
                invoice_status = "PAID"
            else:
                invoice_status = "UNPAID"

            stamp = datetime.now().strftime("%Y%m%d%H%M%S")
            invoice_code = "HD" + stamp + secrets.token_hex(2).upper()
            cursor.execute("""
                INSERT INTO invoices
                    (invoice_code, patient_id, subtotal, discount, total_amount,
                     paid_amount, balance, status, note, created_by, issued_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, NOW(6))
            """, (
                invoice_code, patient_id, subtotal, discount, total_amount,
                paid_amount, balance, invoice_status, note or None, user_id
            ))
            invoice_id = cursor.lastrowid

            for item in normalized_items:
                cursor.execute("""
                    INSERT INTO invoice_items
                        (invoice_id, service_id, description, quantity, unit_price, line_total)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    invoice_id, item["service_id"], item["description"],
                    item["quantity"], item["unit_price"], item["line_total"]
                ))

            payment_code = None
            if paid_amount > 0:
                payment_code = "GD" + stamp + secrets.token_hex(2).upper()
                cursor.execute("""
                    INSERT INTO payments
                        (payment_code, invoice_id, amount, payment_method,
                         note, received_by, paid_at, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, NOW(6), NOW(6))
                """, (
                    payment_code, invoice_id, paid_amount, payment_method,
                    note or None, user_id
                ))

            return _ok({
                "invoice_id": invoice_id,
                "invoice_code": invoice_code,
                "payment_code": payment_code,
                "subtotal": float(subtotal),
                "discount": float(discount),
                "total_amount": float(total_amount),
                "paid_amount": float(paid_amount),
                "balance": float(balance),
                "status": invoice_status,
            }, "Đã tạo hóa đơn và ghi nhận khoản thanh toán.")

        # ==================== ACCOUNTING ====================
        if action == "accounting_dashboard":
            _require_receptionist(cursor, user_id)

            from_date = str(data.get("from_date", "")).strip()
            to_date = str(data.get("to_date", "")).strip()

            # Mặc định thống kê trong ngày hiện tại.
            if not from_date:
                from_date = date.today().isoformat()
            if not to_date:
                to_date = date.today().isoformat()

            try:
                date.fromisoformat(from_date)
                date.fromisoformat(to_date)
            except ValueError:
                return _fail("Khoảng thời gian không hợp lệ.")

            if from_date > to_date:
                return _fail("Ngày bắt đầu không được sau ngày kết thúc.")

            # Tổng hóa đơn, tiền đã thu và công nợ.
            cursor.execute(
                """
                SELECT
                    COUNT(*) AS invoice_count,
                    COALESCE(SUM(total_amount), 0) AS total_revenue,
                    COALESCE(SUM(balance), 0) AS total_debt
                FROM invoices
                WHERE DATE(issued_at) BETWEEN %s AND %s
                """,
                (from_date, to_date)
            )
            invoice_summary = cursor.fetchone() or {}

            # Tiền thực thu trong khoảng thời gian.
            cursor.execute(
                """
                SELECT
                    COUNT(*) AS payment_count,
                    COALESCE(SUM(amount), 0) AS collected_amount
                FROM payments
                WHERE DATE(paid_at) BETWEEN %s AND %s
                """,
                (from_date, to_date)
            )
            payment_summary = cursor.fetchone() or {}


            # Tiền thực thu riêng trong ngày hiện tại.
            cursor.execute(
                """
                SELECT COALESCE(SUM(amount), 0) AS today_collected
                FROM payments
                WHERE DATE(paid_at) = CURDATE()
                """
            )
            today_summary = cursor.fetchone() or {}



            # Danh sách giao dịch gần nhất.
            cursor.execute(
                """
                SELECT
                    p.id,
                    p.payment_code,
                    p.amount,
                    p.payment_method,
                    p.paid_at,
                    i.invoice_code,
                    i.status AS invoice_status,
                    i.balance AS invoice_balance,
                    pt.patient_code,
                    pt.full_name AS patient_name
                FROM payments p
                JOIN invoices i ON i.id = p.invoice_id
                JOIN patients pt ON pt.id = i.patient_id
                WHERE DATE(p.paid_at) BETWEEN %s AND %s
                ORDER BY p.paid_at DESC, p.id DESC
                LIMIT 10
                """,
                (from_date, to_date)
            )
            recent_payments = cursor.fetchall() or []

            return _ok(
                {
                    "from_date": from_date,
                    "to_date": to_date,
                    "invoice_count": invoice_summary.get("invoice_count", 0),
                    "total_revenue": invoice_summary.get("total_revenue", 0),

                    # Tổng tiền thanh toán phát sinh trong khoảng ngày lọc
                    "total_paid": payment_summary.get("collected_amount", 0),

                    "total_debt": invoice_summary.get("total_debt", 0),
                    "payment_count": payment_summary.get("payment_count", 0),
                    "collected_amount": payment_summary.get("collected_amount", 0),
                    "today_collected": today_summary.get("today_collected", 0),
                    "recent_payments": recent_payments
                },
                "Đã tải dữ liệu tổng quan kế toán."
            )

        if action.startswith("mgmt_"):
            return self.management.handle(cursor, action, data, user_id)
        if action.startswith("admin_"):
            return _ok(admin_handler.dispatch(cursor, self, action[6:], data, user_id, _hash_password))
        if action.startswith("recruitment_"):
            command = action.removeprefix("recruitment_")
            return _ok(recruitment_handler.dispatch(cursor, command, data, user_id))
        if action == "shared_catalog":
            category = admin_handler.string(data, "category", 40)
            cursor.execute("SELECT id,label FROM admin_catalog WHERE category=%s AND is_active=1 "
                           "ORDER BY label LIMIT %s", (category, admin_handler.policy(cursor, "catalog_page_size")))
            return _ok(cursor.fetchall())
        if action == "login":
            return self._login(cursor, data)
        if action == "logout":
            return _ok(None, "Đã đăng xuất khỏi Socket Server.")
        if action == "register":
            return self._register(cursor, connection, data)
        if action == "forgot_password_request":
            identity = str(data.get("identity", data.get("username_or_email", ""))).strip()
            channel = str(data.get("channel", "EMAIL")).upper()
            if not identity:
                return _fail("Vui lòng nhập tên đăng nhập, email hoặc số điện thoại.")
            if channel not in ("EMAIL", "SMS"):
                return _fail("Phương thức nhận OTP không hợp lệ.")

            cursor.execute(
                "SELECT id,email,phone_number FROM users "
                "WHERE (username=%s OR email=%s OR phone_number=%s) "
                "AND role='PATIENT' AND is_active=1 LIMIT 1",
                (identity, identity, identity),
            )
            user = cursor.fetchone()
            destination = None
            if user:
                destination = user.get("email") if channel == "EMAIL" else user.get("phone_number")
            if not user or not destination:
                # Thông báo chung, không tiết lộ tài khoản có tồn tại hay không.
                return _ok(
                    None,
                    "Nếu tài khoản hợp lệ có thông tin liên hệ tương ứng, mã OTP sẽ được gửi.",
                )

            sent, message = issue_otp(
                cursor, user["id"], channel, "RESET_PASSWORD", destination
            )
            return _ok(None, message) if sent else _fail(message)

        if action == "forgot_password_reset":
            identity = str(data.get("identity", data.get("username_or_email", ""))).strip()
            channel = str(data.get("channel", "EMAIL")).upper()
            code = str(data.get("otp", "")).strip()
            password = str(data.get("new_password", ""))
            if channel not in ("EMAIL", "SMS"):
                return _fail("Phương thức nhận OTP không hợp lệ.")
            minimum = admin_handler.policy(cursor, "password_min_length")
            if not minimum <= len(password) <= 128:
                return _fail(f"Mật khẩu mới phải có từ {minimum} đến 128 ký tự.")
            cursor.execute(
                "SELECT id FROM users "
                "WHERE (username=%s OR email=%s OR phone_number=%s) "
                "AND role='PATIENT' AND is_active=1 LIMIT 1",
                (identity, identity, identity),
            )
            user = cursor.fetchone()
            if not user or not verify_otp(
                cursor, user["id"], "RESET_PASSWORD", code, channel=channel
            ):
                return _fail("OTP không đúng, không khớp phương thức nhận hoặc đã hết hạn.")
            cursor.execute(
                "UPDATE users SET password=%s,updated_at=NOW(6) WHERE id=%s",
                (_hash_password(password), user["id"]),
            )
            cursor.execute("DELETE FROM admin_login_guard WHERE user_id=%s", (user["id"],))
            return _ok({"id": user["id"]}, "Đặt lại mật khẩu thành công. Hãy đăng nhập lại.")
        if action == "doctors":
            # Lay thong tin bac si, chuyen mon va cac dich vu duoc phan cong.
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
                        SEPARATOR '|||'
                    ) AS service_data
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

                raw_services = row.get("service_data") or ""

                services = []
                service_names = []

                for item in raw_services.split("|||"):
                    if not item.strip():
                        continue

                    service_id, separator, service_name = item.partition(":::")

                    if separator and service_id.strip():
                        services.append({
                            "id": int(service_id.strip()),
                            "service_id": int(service_id.strip()),
                            "name": service_name.strip(),
                            "service_name": service_name.strip()
                        })

                        service_names.append(service_name.strip())

                specialty = row.get("specialty") or ""

                doctors.append({
                    "id": row["id"],
                    "user_id": row["id"],
                    "username": row.get("username"),
                    "full_name": full_name or row.get("username", ""),
                    "email": row.get("email"),
                    "phone_number": row.get("phone_number"),

                    # Cac ten field pho bien de Client co the doc duoc.
                    "specialty": specialty,
                    "specialization": specialty,
                    "speciality": specialty,
                    "qualification": row.get("qualification"),
                    "experience_years": row.get("experience_years"),
                    "bio": row.get("bio"),

                    # Danh sach dich vu va chuoi hien thi.
                    "services": services,
                    "service_names": service_names,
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
            new_email = str(data.get("email", "")).strip()
            new_phone = str(data.get("phone_number", "")).strip()
            cursor.execute("UPDATE users SET email=%s,phone_number=%s,"
                           "email_verified=IF(email<>%s,0,email_verified),"
                           "phone_verified=IF(COALESCE(phone_number,'')<>%s,0,phone_verified),"
                           "updated_at=NOW(6) WHERE id=%s",
                           (new_email, new_phone, new_email, new_phone, user_id))
            return _ok(_profile(cursor, user_id), "Cập nhật hồ sơ thành công.")
        if action == "send_patient_otp":
            _require_patient(cursor, user_id)
            channel = str(data.get("channel", "EMAIL")).upper()
            cursor.execute("SELECT email,phone_number FROM users WHERE id=%s", (user_id,))
            contact = cursor.fetchone() or {}
            purpose = "VERIFY_EMAIL" if channel == "EMAIL" else "VERIFY_PHONE"
            destination = contact.get("email") if channel == "EMAIL" else contact.get("phone_number")
            sent, message = issue_otp(cursor, user_id, channel, purpose, destination)
            return _ok(None, message) if sent else _fail(message)
        if action == "verify_patient_otp":
            _require_patient(cursor, user_id)
            channel = str(data.get("channel", "EMAIL")).upper()
            purpose = "VERIFY_EMAIL" if channel == "EMAIL" else "VERIFY_PHONE"
            if channel not in ("EMAIL", "SMS") or not verify_otp(cursor, user_id, purpose, data.get("otp", "")):
                return _fail("OTP không đúng, đã hết hạn hoặc đã được sử dụng.")
            column = "email_verified" if channel == "EMAIL" else "phone_verified"
            cursor.execute(f"UPDATE users SET {column}=1,updated_at=NOW(6) WHERE id=%s", (user_id,))
            return _ok(None, "Xác minh thành công.")
        if action == "patient_notifications":
            patient = _require_patient(cursor, user_id)
            refresh_reminders(cursor, patient["id"])
            cursor.execute("SELECT id,title,content,is_read,created_at FROM patient_notifications WHERE patient_id=%s ORDER BY created_at DESC LIMIT 100", (patient["id"],))
            return _ok(cursor.fetchall(), "Đã tải thông báo.")
        if action == "mark_patient_notification_read":
            patient = _require_patient(cursor, user_id)
            cursor.execute("UPDATE patient_notifications SET is_read=1 WHERE id=%s AND patient_id=%s", (data.get("notification_id"), patient["id"]))
            return _ok(None, "Đã đánh dấu đã đọc.")
        if action == "patient_loyalty":
            patient = _require_patient(cursor, user_id)
            cursor.execute("INSERT IGNORE INTO patient_loyalty_accounts(patient_id,points,tier) VALUES(%s,0,'DONG')", (patient["id"],))
            cursor.execute("SELECT points,tier FROM patient_loyalty_accounts WHERE patient_id=%s", (patient["id"],))
            account = cursor.fetchone() or {"points": 0, "tier": "DONG"}
            cursor.execute("SELECT amount,points,description,created_at FROM patient_loyalty_transactions WHERE patient_id=%s ORDER BY created_at DESC LIMIT 50", (patient["id"],))
            account["transactions"] = cursor.fetchall()
            account["next_tier_points"] = 500 if account["points"] < 500 else (1000 if account["points"] < 1000 else None)
            return _ok(account, "Đã tải điểm tích lũy và hạng thành viên.")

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

        if action == "doctor_support_logs":
            _require_doctor(cursor, user_id)
            appointment_id = data.get("appointment_id")
            if not appointment_id:
                return _fail("Thiếu mã lịch hẹn.")
            cursor.execute(
                "SELECT id FROM appointments WHERE id=%s AND doctor_id=%s",
                (appointment_id, user_id),
            )
            if not cursor.fetchone():
                return _fail("Bạn không có quyền xem ghi chú của lịch hẹn này.")
            cursor.execute(
                """
                SELECT sl.id, sl.appointment_id, sl.assistant_id,
                       u.username AS assistant_username,
                       CONCAT_WS(' ', u.last_name, u.first_name) AS assistant_name,
                       sl.support_type, sl.content, sl.created_at
                FROM assistant_support_logs sl
                JOIN users u ON u.id=sl.assistant_id
                WHERE sl.appointment_id=%s
                ORDER BY sl.created_at DESC, sl.id DESC
                """,
                (appointment_id,),
            )
            return _ok(cursor.fetchall(), "Đã tải ghi chú hỗ trợ của phụ tá.")


        if action == "doctor_patient_medical_history":
            _require_doctor(cursor, user_id)

            appointment_id = data.get("appointment_id")

            if not appointment_id:
                return _fail("Thiếu mã lịch hẹn.")

            # Kiểm tra lịch hẹn có thuộc bác sĩ đang đăng nhập không.
            # Đồng thời lấy patient_id từ database, không nhận patient_id từ Client.
            cursor.execute(
                """
                SELECT id, patient_id
                FROM appointments
                WHERE id = %s AND doctor_id = %s
                """,
                (appointment_id, user_id),
            )

            appointment = cursor.fetchone()

            if not appointment:
                return _fail(
                    "Không tìm thấy lịch hẹn hoặc bạn không có quyền xem bệnh án này."
                )

           # Chỉ lấy hồ sơ bệnh án thuộc đúng lịch khám đang được chọn.
            cursor.execute(
                """
                SELECT
                    m.id,
                    m.examination_date,
                    m.service_name,
                    m.diagnosis,
                    m.result,
                    m.treatment,
                    m.follow_up_date,
                    m.appointment_id,
                    m.doctor_id,
                    CONCAT_WS(
                        ' ',
                        d.last_name,
                        d.first_name
                    ) AS doctor_name
                FROM medical_records m
                JOIN users d ON d.id = m.doctor_id
                WHERE m.patient_id = %s
                ORDER BY m.examination_date DESC, m.id DESC
                """,
                (appointment["patient_id"],),
            )

            history = cursor.fetchall()

            return _ok(
                history,
                "Đã tải lịch sử bệnh án của bệnh nhân."
            )


        if action == "doctor_update_appointment_status":
            _require_doctor(cursor, user_id)
            appointment_id = data.get("appointment_id")
            new_status = str(data.get("status", "")).strip().upper()
            allowed_statuses = {"CONFIRMED", "IN_PROGRESS", "COMPLETED", "CANCELLED"}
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
            if appointment["status"] == "IN_PROGRESS" and new_status == "CONFIRMED":
                return _fail("Ca khám đã được tiếp nhận, không thể chuyển ngược về đã xác nhận.")
            cursor.execute(
                "UPDATE appointments SET status=%s, updated_at=NOW(6) "
                "WHERE id=%s AND doctor_id=%s",
                (new_status, appointment_id, user_id),
            )
            cursor.execute("SELECT patient_id,service_name FROM appointments WHERE id=%s", (appointment_id,))
            appt = cursor.fetchone()
            status_labels = {"CONFIRMED": "đã được xác nhận", "COMPLETED": "đã hoàn thành", "CANCELLED": "đã bị hủy"}
            status_text = status_labels.get(new_status, new_status)
            cursor.execute("INSERT IGNORE INTO patient_notifications(patient_id,notification_key,title,content,created_at) VALUES(%s,%s,%s,%s,NOW())", (appt["patient_id"], f"STATUS-{appointment_id}-{new_status}", "Cập nhật lịch khám", f"Lịch {appt['service_name']} của bạn {status_text}."))
            if new_status == "COMPLETED":
                cursor.execute("SELECT p.id,price FROM patients p JOIN appointments a ON a.patient_id=p.id JOIN services s ON s.name=a.service_name WHERE a.id=%s LIMIT 1", (appointment_id,))
                price_row = cursor.fetchone()
                amount = int(price_row.get("price") or 0) if price_row else 0
                earned = amount // 10000
                cursor.execute("INSERT IGNORE INTO patient_loyalty_accounts(patient_id,points,tier) VALUES(%s,0,'DONG')", (appt["patient_id"],))
                cursor.execute("INSERT IGNORE INTO patient_loyalty_transactions(patient_id,appointment_id,amount,points,description,created_at) VALUES(%s,%s,%s,%s,%s,NOW())", (appt["patient_id"], appointment_id, amount, earned, "Tích điểm sau khi hoàn thành lịch khám"))
                if cursor.rowcount:
                    cursor.execute("UPDATE patient_loyalty_accounts SET points=points+%s WHERE patient_id=%s", (earned, appt["patient_id"]))
                    cursor.execute("SELECT points FROM patient_loyalty_accounts WHERE patient_id=%s", (appt["patient_id"],))
                    points_row = cursor.fetchone()
                    cursor.execute("UPDATE patient_loyalty_accounts SET tier=%s WHERE patient_id=%s", (tier_for_points(int(points_row["points"])), appt["patient_id"]))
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
            if appointment["status"] not in ("IN_PROGRESS", "COMPLETED"):
                return _fail("Chỉ lập hồ sơ khi bác sĩ đã tiếp nhận ca khám.")
            cursor.execute(
                "SELECT id FROM medical_records WHERE appointment_id=%s",
                (appointment_id,),
            )
            if cursor.fetchone():
                return _fail("Lịch hẹn này đã có hồ sơ khám.")
            cursor.execute(
                "INSERT INTO medical_records "
                "(examination_date, service_name, diagnosis, result, treatment, follow_up_date, "
                "created_at, appointment_id, doctor_id, patient_id, is_visible_to_patient) "
                "VALUES(NOW(6), %s, %s, %s, %s, %s, NOW(6), %s, %s, %s, 1)",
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


        if action == "doctor_update_medical_record":
            _require_doctor(cursor, user_id)

            record_id = data.get("record_id")
            diagnosis = str(data.get("diagnosis", "")).strip()
            result_text = str(data.get("result", "")).strip()
            treatment = str(data.get("treatment", "")).strip()
            follow_up_date = data.get("follow_up_date") or None

            if not record_id or not diagnosis:
                return _fail("Vui lòng chọn hồ sơ và nhập chẩn đoán.")

            # Chỉ cập nhật hồ sơ thuộc bác sĩ đang đăng nhập
            cursor.execute(
                """
                SELECT id
                FROM medical_records
                WHERE id=%s AND doctor_id=%s
                """,
                (record_id, user_id),
            )

            if not cursor.fetchone():
                return _fail(
                    "Không tìm thấy hồ sơ hoặc bạn không có quyền chỉnh sửa."
                )

            cursor.execute(
                """
                UPDATE medical_records
                SET diagnosis=%s,
                    result=%s,
                    treatment=%s,
                    follow_up_date=%s
                WHERE id=%s AND doctor_id=%s
                """,
                (
                    diagnosis,
                    result_text,
                    treatment,
                    follow_up_date,
                    record_id,
                    user_id,
                ),
            )

            return _ok(
                {"id": record_id},
                "Cập nhật hồ sơ bệnh án thành công."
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

            try:
                task_id = int(data.get("task_id"))
            except (TypeError, ValueError):
                return _fail("Mã công việc không hợp lệ.")

            status = str(data.get("status", "")).strip().upper()

            allowed_statuses = {
                "PENDING",
                "IN_PROGRESS",
                "COMPLETED",
            }

            if task_id <= 0:
                return _fail("Mã công việc không hợp lệ.")

            if status not in allowed_statuses:
                return _fail("Trạng thái công việc không hợp lệ.")

            # Ghi chú có thể không được gửi nếu chỉ cập nhật trạng thái.
            note = data.get("note")
            if note is not None:
                note = str(note).strip()
                if len(note) > 1000:
                    return _fail("Ghi chú không được vượt quá 1000 ký tự.")

            # Chỉ lấy công việc thuộc phụ tá đang đăng nhập.
            cursor.execute(
                """
                SELECT id, appointment_id, task_name, status
                FROM assistant_preparation_tasks
                WHERE id = %s AND assistant_id = %s
                """,
                (task_id, assistant["id"])
            )

            task = cursor.fetchone()

            if not task:
                return _fail(
                    "Không tìm thấy công việc được giao cho tài khoản này."
                )

            task_name = str(task.get("task_name") or "").strip().lower()

            # Ghi nhận vệ sinh/khử khuẩn phải có nội dung mô tả
            # khi chuyển công việc sang trạng thái hoàn thành.
            if (
                "vệ sinh" in task_name
                and status == "COMPLETED"
                and not note
                and not task.get("status") == "COMPLETED"
            ):
                return _fail(
                    "Vui lòng ghi chú nội dung vệ sinh/khử khuẩn trước khi hoàn thành."
                )

            # Chỉ xác nhận phòng khám sẵn sàng khi các công việc
            # chuẩn bị khác của cùng lịch hẹn đã hoàn thành.
            if (
                "xác nhận phòng khám đã sẵn sàng" in task_name
                and status == "COMPLETED"
            ):
                cursor.execute(
                    """
                    SELECT COUNT(*) AS unfinished_count
                    FROM assistant_preparation_tasks
                    WHERE assistant_id = %s
                      AND appointment_id = %s
                      AND id <> %s
                      AND status <> 'COMPLETED'
                    """,
                    (
                        assistant["id"],
                        task["appointment_id"],
                        task_id
                    )
                )

                unfinished = cursor.fetchone() or {}

                if int(unfinished.get("unfinished_count") or 0) > 0:
                    return _fail(
                        "Chưa thể xác nhận phòng khám sẵn sàng. "
                        "Vui lòng hoàn thành tất cả công việc chuẩn bị khác trước."
                    )

            cursor.execute(
                """
                UPDATE assistant_preparation_tasks
                SET status = %s,
                    note = COALESCE(%s, note),
                    updated_at = NOW(6)
                WHERE id = %s
                  AND assistant_id = %s
                """,
                (status, note, task_id, assistant["id"])
            )

            return _ok(
                None,
                "Cập nhật trạng thái và ghi chú công việc thành công."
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


        if action == "assistant_support_history":
            assistant = _require_assistant(cursor, user_id)

            cursor.execute(
                """
                SELECT
                    sl.id,
                    sl.appointment_id,
                    sl.support_type,
                    sl.content,
                    sl.created_at,
                    a.service_name,
                    a.appointment_datetime,
                    p.full_name AS patient_name
                FROM assistant_support_logs sl
                JOIN appointments a
                    ON a.id = sl.appointment_id
                JOIN patients p
                    ON p.id = a.patient_id
                WHERE sl.assistant_id = %s
                ORDER BY sl.created_at DESC, sl.id DESC
                """,
                (assistant["id"],)
            )

            return _ok(
                cursor.fetchall(),
                "Đã tải lịch sử hỗ trợ bác sĩ."
            )

        # ======================================================
        # ASSISTANT EQUIPMENT / SUPPLY ACTIONS
        # ======================================================
        if action == "assistant_equipment_reports":
            assistant = _require_assistant(cursor, user_id)
            cursor.execute(
                """
                SELECT er.id, er.appointment_id, er.equipment_name,
                       er.report_type, er.quantity, er.description,
                       er.status, er.resolution_note, er.created_at,
                       er.updated_at, a.service_name,
                       a.appointment_datetime
                FROM assistant_equipment_reports er
                LEFT JOIN appointments a ON a.id = er.appointment_id
                WHERE er.assistant_id = %s
                ORDER BY er.created_at DESC, er.id DESC
                """,
                (assistant["id"],)
            )
            return _ok(cursor.fetchall(), "Đã tải báo cáo tình trạng thiết bị.")

        if action == "assistant_create_equipment_report":
            assistant = _require_assistant(cursor, user_id)
            equipment_name = str(data.get("equipment_name", "")).strip()
            report_type = str(data.get("report_type", "")).strip().upper()
            description = str(data.get("description", "")).strip()
            try:
                quantity = int(data.get("quantity", 1))
            except (TypeError, ValueError):
                return _fail("Số lượng thiết bị không hợp lệ.")

            appointment_id = data.get("appointment_id") or None
            if appointment_id:
                appointment_id = _parse_assistant_integer(
                    appointment_id, "Mã lịch hẹn", 1
                )
            if not equipment_name or len(equipment_name) > 150:
                return _fail("Vui lòng nhập tên thiết bị hợp lệ.")
            if report_type not in ("MISSING", "DAMAGED"):
                return _fail("Loại báo cáo thiết bị không hợp lệ.")
            if quantity <= 0 or str(data.get("quantity", 1)).strip() != str(quantity):
                return _fail("Số lượng phải lớn hơn 0.")
            if not description or len(description) > 2000:
                return _fail("Vui lòng nhập mô tả tình trạng thiết bị không quá 2000 ký tự.")

            if appointment_id:
                cursor.execute(
                    """
                    SELECT appointment_id
                    FROM assistant_appointment_assignments
                    WHERE appointment_id = %s AND assistant_id = %s
                    """,
                    (appointment_id, assistant["id"])
                )
                if not cursor.fetchone():
                    return _fail("Lịch hẹn không được phân công cho phụ tá này.")

            cursor.execute(
                """
                INSERT INTO assistant_equipment_reports
                    (assistant_id, appointment_id, equipment_name,
                     report_type, quantity, description, status,
                     created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, 'PENDING', NOW(), NOW())
                """,
                (assistant["id"], appointment_id, equipment_name,
                 report_type, quantity, description)
            )
            return _ok(
                {"id": cursor.lastrowid},
                "Đã gửi báo cáo thiết bị thành công."
            )

        if action == "assistant_equipment_handovers":
            assistant = _require_assistant(cursor, user_id)
            cursor.execute(
                """
                SELECT h.id, h.appointment_id, h.handover_date,
                       h.receiver_name, h.handover_note, h.status,
                       h.confirmed_at, h.created_at,
                       a.service_name, a.appointment_datetime
                FROM assistant_equipment_handover h
                LEFT JOIN appointments a ON a.id = h.appointment_id
                WHERE h.assistant_id = %s
                ORDER BY h.created_at DESC, h.id DESC
                """,
                (assistant["id"],)
            )
            handovers = cursor.fetchall()
            for handover in handovers:
                cursor.execute(
                    """
                    SELECT id, equipment_name, quantity,
                           condition_status, note
                    FROM assistant_equipment_handover_items
                    WHERE handover_id = %s
                    ORDER BY id
                    """,
                    (handover["id"],)
                )
                handover["items"] = cursor.fetchall()
            return _ok(handovers, "Đã tải danh sách phiếu bàn giao thiết bị.")

        if action == "assistant_create_equipment_handover":
            assistant = _require_assistant(cursor, user_id)
            receiver_name = str(data.get("receiver_name", "")).strip()
            handover_note = str(data.get("handover_note", data.get("note", ""))).strip()
            appointment_id = data.get("appointment_id") or None
            items = data.get("items")

            if not receiver_name or len(receiver_name) > 150:
                return _fail("Vui lòng nhập tên người nhận hợp lệ.")
            if len(handover_note) > 2000:
                return _fail("Ghi chú bàn giao không được vượt quá 2000 ký tự.")
            if not isinstance(items, list) or not items or len(items) > 100:
                return _fail("Phiếu bàn giao phải có ít nhất một thiết bị.")

            if appointment_id:
                appointment_id = _parse_assistant_integer(
                    appointment_id, "Mã lịch hẹn", 1
                )
                cursor.execute(
                    """
                    SELECT appointment_id
                    FROM assistant_appointment_assignments
                    WHERE appointment_id = %s AND assistant_id = %s
                    """,
                    (appointment_id, assistant["id"])
                )
                if not cursor.fetchone():
                    return _fail("Lịch hẹn không được phân công cho phụ tá này.")

            normalized_items = []
            allowed_conditions = {"GOOD", "NEEDS_CLEANING", "DAMAGED", "MISSING"}
            for item in items:
                if not isinstance(item, dict):
                    return _fail("Thông tin thiết bị bàn giao không hợp lệ.")
                name = str(item.get("equipment_name", "")).strip()
                condition = str(item.get("condition_status", "GOOD")).strip().upper()
                note = str(item.get("note", "")).strip()
                try:
                    quantity = _parse_assistant_integer(
                        item.get("quantity", 1), "Số lượng thiết bị bàn giao", 1
                    )
                except ValueError as exc:
                    return _fail(str(exc))
                if not name or len(name) > 150:
                    return _fail("Tên thiết bị bàn giao không hợp lệ.")
                if condition not in allowed_conditions:
                    return _fail("Tình trạng thiết bị bàn giao không hợp lệ.")
                if len(note) > 1000:
                    return _fail("Ghi chú thiết bị không được vượt quá 1000 ký tự.")
                normalized_items.append((name, quantity, condition, note or None))

            cursor.execute(
                """
                INSERT INTO assistant_equipment_handover
                    (assistant_id, appointment_id, receiver_name,
                     handover_note, status, handover_date, created_at)
                VALUES (%s, %s, %s, %s, 'DRAFT', NOW(), NOW())
                """,
                (assistant["id"], appointment_id, receiver_name, handover_note or None)
            )
            handover_id = cursor.lastrowid
            cursor.executemany(
                """
                INSERT INTO assistant_equipment_handover_items
                    (handover_id, equipment_name, quantity, condition_status, note)
                VALUES (%s, %s, %s, %s, %s)
                """,
                [
                    (handover_id, name, quantity, condition, note)
                    for name, quantity, condition, note in normalized_items
                ]
            )
            return _ok(
                {"id": handover_id},
                "Đã tạo phiếu bàn giao thiết bị ở trạng thái bản nháp."
            )

        if action == "assistant_confirm_equipment_handover":
            assistant = _require_assistant(cursor, user_id)
            try:
                handover_id = int(data.get("handover_id", data.get("id")))
            except (TypeError, ValueError):
                return _fail("Mã phiếu bàn giao không hợp lệ.")
            if handover_id <= 0:
                return _fail("Mã phiếu bàn giao không hợp lệ.")

            cursor.execute(
                """
                SELECT id, status
                FROM assistant_equipment_handover
                WHERE id = %s AND assistant_id = %s
                FOR UPDATE
                """,
                (handover_id, assistant["id"])
            )
            handover = cursor.fetchone()
            if not handover:
                return _fail("Không tìm thấy phiếu bàn giao của tài khoản này.")
            if handover["status"] != "DRAFT":
                return _fail("Chỉ có thể xác nhận phiếu bàn giao ở trạng thái bản nháp.")

            cursor.execute(
                """
                SELECT COUNT(*) AS item_count
                FROM assistant_equipment_handover_items
                WHERE handover_id = %s
                """,
                (handover_id,)
            )
            if int((cursor.fetchone() or {}).get("item_count") or 0) == 0:
                return _fail("Phiếu bàn giao chưa có thiết bị.")

            cursor.execute(
                """
                UPDATE assistant_equipment_handover
                SET status = 'COMPLETED', confirmed_at = NOW()
                WHERE id = %s AND assistant_id = %s AND status = 'DRAFT'
                """,
                (handover_id, assistant["id"])
            )
            return _ok(
                {"id": handover_id},
                "Đã xác nhận hoàn tất phiếu bàn giao thiết bị."
            )

        if action == "assistant_supply_reports":
            assistant = _require_assistant(cursor, user_id)
            cursor.execute(
                """
                SELECT id, supply_name, current_quantity, minimum_quantity,
                       requested_quantity, unit, report_type, description,
                       status, resolution_note, created_at, updated_at
                FROM assistant_supply_reports
                WHERE assistant_id = %s
                ORDER BY created_at DESC, id DESC
                """,
                (assistant["id"],)
            )
            return _ok(cursor.fetchall(), "Đã tải báo cáo vật tư.")

        if action == "assistant_create_supply_report":
            assistant = _require_assistant(cursor, user_id)
            supply_name = str(data.get("supply_name", "")).strip()
            unit = str(data.get("unit", "")).strip()
            report_type = str(data.get("report_type", "LOW_STOCK")).strip().upper()
            description = str(data.get("description", "")).strip()
            try:
                current_quantity = _parse_assistant_integer(
                    data.get("current_quantity", 0), "Số lượng hiện tại", 0
                )
                minimum_quantity = _parse_assistant_integer(
                    data.get("minimum_quantity", 0), "Mức tồn tối thiểu", 0
                )
                requested_quantity = _parse_assistant_integer(
                    data.get("requested_quantity", 0), "Số lượng đề nghị", 0
                )
            except ValueError as exc:
                return _fail(str(exc))

            allowed_types = {"LOW_STOCK", "OUT_OF_STOCK", "RESTOCK"}
            if not supply_name or len(supply_name) > 150:
                return _fail("Vui lòng nhập tên vật tư hợp lệ.")
            if not unit or len(unit) > 30:
                return _fail("Vui lòng nhập đơn vị vật tư hợp lệ.")
            if report_type not in allowed_types:
                return _fail("Loại báo cáo vật tư không hợp lệ.")
            if min(current_quantity, minimum_quantity, requested_quantity) < 0:
                return _fail("Số lượng vật tư không được âm.")
            if report_type == "OUT_OF_STOCK" and current_quantity != 0:
                return _fail("Báo cáo hết vật tư yêu cầu số lượng hiện tại bằng 0.")
            if report_type == "LOW_STOCK" and current_quantity == 0:
                return _fail("Vật tư đã hết, hãy chọn loại báo cáo 'Đã hết'.")
            if report_type == "LOW_STOCK" and current_quantity > minimum_quantity:
                return _fail("Số lượng hiện tại không thấp hơn mức tối thiểu.")
            if requested_quantity <= 0:
                return _fail("Vui lòng nhập số lượng vật tư cần bổ sung.")
            if len(description) > 2000:
                return _fail("Mô tả báo cáo không được vượt quá 2000 ký tự.")

            cursor.execute(
                """
                INSERT INTO assistant_supply_reports
                    (assistant_id, supply_name, current_quantity,
                     minimum_quantity, requested_quantity, unit,
                     report_type, description, status, created_at, updated_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'PENDING', NOW(), NOW())
                """,
                (assistant["id"], supply_name, current_quantity,
                 minimum_quantity, requested_quantity, unit,
                 report_type, description or None)
            )
            return _ok(
                {"id": cursor.lastrowid},
                "Đã gửi báo cáo vật tư thành công."
            )
        if action == "doctor_busy_slots":
            _require_patient(cursor, user_id)
            doctor_id = data.get("doctor_id")
            selected_date = data.get("date")
            if not doctor_id or not selected_date:
                return _fail("Thiếu bác sĩ hoặc ngày cần kiểm tra.")
            try:
                day_value = date.fromisoformat(str(selected_date)[:10])
            except ValueError:
                return _fail("Ngày kiểm tra không hợp lệ.")
            cursor.execute(
                "SELECT a.id,a.appointment_datetime,a.service_name,"
                "COALESCE(s.duration,30) AS duration "
                "FROM appointments a LEFT JOIN services s ON s.name=a.service_name "
                "WHERE a.doctor_id=%s AND DATE(a.appointment_datetime)=%s "
                "AND UPPER(a.status) IN ('PENDING','CONFIRMED') "
                "ORDER BY a.appointment_datetime",
                (doctor_id, day_value),
            )
            busy = []
            for row in cursor.fetchall():
                start_value = row["appointment_datetime"]
                duration_value = max(int(row.get("duration") or 30), 1)
                busy.append({
                    "appointment_id": row["id"],
                    "start": start_value.isoformat(sep=" "),
                    "end": (start_value + timedelta(minutes=duration_value)).isoformat(sep=" "),
                    "service_name": row.get("service_name"),
                    "duration": duration_value,
                })
            return _ok(busy, "Đã tải các khung giờ bác sĩ đang bận.")

        if action == "appointments":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "SELECT a.id,a.service_name,a.appointment_datetime,a.reason,a.status,a.doctor_id, "
                "CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name "
                "FROM appointments a JOIN users d ON d.id=a.doctor_id "
                "WHERE a.patient_id=%s "
                "ORDER BY a.appointment_datetime DESC, a.id DESC",
                (patient["id"],)
            )
            return _ok(cursor.fetchall(), "Đã tải lịch hẹn.")
        if action == "create_appointment":
            patient = _require_patient(cursor, user_id)
            doctor_id = data.get("doctor") or data.get("doctor_id")
            service_id = data.get("service_id")
            service_name = str(data.get("service_name", "")).strip()
            reason = str(data.get("reason", "")).strip()
            appointment_dt = _validate_future_appointment(data.get("appointment_datetime"))

            if not doctor_id or not service_name or not reason:
                return _fail("Vui lòng chọn bác sĩ, dịch vụ và nhập lý do khám.")
            if len(reason) > 1000:
                return _fail("Lý do khám không được vượt quá 1000 ký tự.")

            # Khóa dòng bác sĩ để các yêu cầu đặt lịch đồng thời được kiểm tra tuần tự.
            cursor.execute(
                "SELECT id FROM users WHERE id=%s AND role='DOCTOR' AND is_active=1 FOR UPDATE",
                (doctor_id,),
            )
            if not cursor.fetchone():
                return _fail("Bác sĩ không tồn tại hoặc không hoạt động.")

            # Dịch vụ phải đang hoạt động và được phân công cho bác sĩ đã chọn.
            if service_id:
                cursor.execute(
                    "SELECT s.id, s.name, s.duration FROM services s "
                    "JOIN doctor_services ds ON ds.service_id=s.id "
                    "WHERE s.id=%s AND ds.doctor_id=%s AND s.is_active=1",
                    (service_id, doctor_id),
                )
            else:
                cursor.execute(
                    "SELECT s.id, s.name, s.duration FROM services s "
                    "JOIN doctor_services ds ON ds.service_id=s.id "
                    "WHERE s.name=%s AND ds.doctor_id=%s AND s.is_active=1",
                    (service_name, doctor_id),
                )
            service = cursor.fetchone()
            if not service:
                return _fail("Dịch vụ không hoạt động hoặc chưa được phân công cho bác sĩ này.")

            duration = max(int(service.get("duration") or 30), 1)
            end_dt = appointment_dt + timedelta(minutes=duration)

            # Chỉ lịch đang chờ/xác nhận chiếm khung giờ. CANCELLED/COMPLETED/NO_SHOW không chiếm chỗ.
            cursor.execute(
                "SELECT a.id FROM appointments a "
                "LEFT JOIN services old_s ON old_s.name=a.service_name "
                "WHERE a.doctor_id=%s AND UPPER(a.status) IN ('PENDING','CONFIRMED') "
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
                (service["name"], appointment_dt, reason, doctor_id, patient["id"]),
            )
            appointment_id = cursor.lastrowid
            cursor.execute("INSERT IGNORE INTO patient_notifications(patient_id,notification_key,title,content,created_at) VALUES(%s,%s,%s,%s,NOW())", (patient["id"], f"BOOKING-{appointment_id}", "Đã tiếp nhận yêu cầu đặt lịch", f"Yêu cầu khám {service['name']} đã được gửi và đang chờ xác nhận."))
            return _ok({"id": appointment_id}, "Đặt lịch khám thành công.")

        if action in ("update_appointment", "cancel_appointment"):
            patient = _require_patient(cursor, user_id)
            appointment_id = data.get("appointment_id")
            cursor.execute(
                "SELECT id,status,doctor_id,service_name,appointment_datetime "
                "FROM appointments WHERE id=%s AND patient_id=%s FOR UPDATE",
                (appointment_id, patient["id"]),
            )
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("Không tìm thấy lịch hẹn của bệnh nhân.")
            status = str(appointment.get("status") or "").upper()
            if status in ("CANCELLED", "COMPLETED", "NO_SHOW"):
                return _fail("Không thể thay đổi lịch hẹn đã hủy, hoàn thành hoặc vắng mặt.")

            if action == "cancel_appointment":
                cursor.execute(
                    "UPDATE appointments SET status='CANCELLED',updated_at=NOW(6) WHERE id=%s",
                    (appointment_id,),
                )
                return _ok(None, "Đã hủy lịch hẹn và giải phóng khung giờ.")

            new_doctor_id = data.get("doctor") or data.get("doctor_id") or appointment["doctor_id"]
            new_datetime_raw = data.get("appointment_datetime")
            new_datetime = (
                _validate_future_appointment(new_datetime_raw)
                if new_datetime_raw else appointment["appointment_datetime"]
            )
            new_reason = data.get("reason", None)
            if new_reason is not None and len(str(new_reason).strip()) > 1000:
                return _fail("Lý do khám không được vượt quá 1000 ký tự.")

            cursor.execute(
                "SELECT id FROM users WHERE id=%s AND role='DOCTOR' AND is_active=1 FOR UPDATE",
                (new_doctor_id,),
            )
            if not cursor.fetchone():
                return _fail("Bác sĩ không tồn tại hoặc không hoạt động.")

            cursor.execute(
                "SELECT s.id,s.name,s.duration FROM services s "
                "JOIN doctor_services ds ON ds.service_id=s.id "
                "WHERE s.name=%s AND ds.doctor_id=%s AND s.is_active=1",
                (appointment["service_name"], new_doctor_id),
            )
            service = cursor.fetchone()
            if not service:
                return _fail("Bác sĩ mới chưa được phân công dịch vụ của lịch hẹn này.")

            duration = max(int(service.get("duration") or 30), 1)
            end_dt = new_datetime + timedelta(minutes=duration)
            cursor.execute(
                "SELECT a.id FROM appointments a "
                "LEFT JOIN services old_s ON old_s.name=a.service_name "
                "WHERE a.doctor_id=%s AND a.id<>%s "
                "AND UPPER(a.status) IN ('PENDING','CONFIRMED') "
                "AND a.appointment_datetime < %s "
                "AND DATE_ADD(a.appointment_datetime, INTERVAL COALESCE(old_s.duration, 30) MINUTE) > %s "
                "LIMIT 1",
                (new_doctor_id, appointment_id, end_dt, new_datetime),
            )
            if cursor.fetchone():
                return _fail("Bác sĩ đang bận trong khung giờ mới. Vui lòng chọn giờ khác.")

            cursor.execute(
                "UPDATE appointments SET doctor_id=%s,appointment_datetime=%s,"
                "reason=COALESCE(%s,reason),updated_at=NOW(6) WHERE id=%s",
                (new_doctor_id, new_datetime, new_reason, appointment_id),
            )
            return _ok(None, "Cập nhật lịch hẹn thành công.")

        if action in ("medical_records", "medical_record_detail"):
            patient = _require_patient(cursor, user_id)
            sql = (
                "SELECT m.id,m.examination_date,m.service_name,m.diagnosis,m.result,m.treatment,m.follow_up_date,"
                "m.appointment_id,m.doctor_id,CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name "
                "FROM medical_records m JOIN users d ON d.id=m.doctor_id "
                "WHERE m.patient_id=%s AND m.is_visible_to_patient=1"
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
        # ==================== ĐÁNH GIÁ BÁC SĨ ====================
        if action == "doctor_reviews":
            doctor_id = data.get("doctor_id")
            if not doctor_id:
                return _fail("Thiếu mã bác sĩ.")
            cursor.execute(
                "SELECT id FROM users WHERE id=%s AND role='DOCTOR' AND is_active=1",
                (doctor_id,),
            )
            if not cursor.fetchone():
                return _fail("Không tìm thấy bác sĩ.")
            cursor.execute(
                "SELECT dr.id, dr.doctor_id, dr.rating, dr.comment, dr.created_at, "
                "p.full_name AS patient_name "
                "FROM doctor_reviews dr JOIN patients p ON p.id=dr.patient_id "
                "WHERE dr.doctor_id=%s ORDER BY dr.created_at DESC",
                (doctor_id,),
            )
            return _ok(cursor.fetchall(), "Đã tải đánh giá bác sĩ.")

        if action == "reviewable_doctor_appointments":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "SELECT a.id, a.doctor_id, a.service_name, a.appointment_datetime, "
                "CONCAT_WS(' ', d.last_name, d.first_name) AS doctor_name "
                "FROM appointments a JOIN users d ON d.id=a.doctor_id "
                "LEFT JOIN doctor_reviews dr ON dr.appointment_id=a.id "
                "WHERE a.patient_id=%s AND UPPER(a.status)='COMPLETED' "
                "AND dr.id IS NULL ORDER BY d.last_name, d.first_name, a.appointment_datetime DESC",
                (patient["id"],),
            )
            return _ok(cursor.fetchall(), "Đã tải các lịch khám đủ điều kiện đánh giá.")

        if action == "my_doctor_reviews":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "SELECT dr.id, dr.doctor_id, dr.rating, dr.comment, dr.created_at, "
                "a.service_name, a.appointment_datetime, "
                "CONCAT_WS(' ', d.last_name, d.first_name) AS doctor_name "
                "FROM doctor_reviews dr "
                "JOIN appointments a ON a.id=dr.appointment_id "
                "JOIN users d ON d.id=dr.doctor_id "
                "WHERE dr.patient_id=%s "
                "ORDER BY dr.created_at DESC, dr.id DESC",
                (patient["id"],),
            )
            return _ok(cursor.fetchall(), "Đã tải lịch sử đánh giá bác sĩ.")

        if action == "create_doctor_review":
            patient = _require_patient(cursor, user_id)
            appointment_id = data.get("appointment_id")
            try:
                rating = int(data.get("rating", 0))
            except (TypeError, ValueError):
                return _fail("Mức đánh giá không hợp lệ.")
            comment = str(data.get("comment", "")).strip()
            if not appointment_id or not 1 <= rating <= 5 or not comment:
                return _fail("Vui lòng chọn lịch khám, đánh giá từ 1 đến 5 sao và nhập nhận xét.")
            cursor.execute(
                "SELECT id, doctor_id, status FROM appointments WHERE id=%s AND patient_id=%s",
                (appointment_id, patient["id"]),
            )
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("Lịch khám không thuộc tài khoản bệnh nhân này.")
            if str(appointment.get("status", "")).upper() != "COMPLETED":
                return _fail("Chỉ lịch khám đã hoàn thành mới được đánh giá bác sĩ.")
            cursor.execute("SELECT id FROM doctor_reviews WHERE appointment_id=%s", (appointment_id,))
            if cursor.fetchone():
                return _fail("Lịch khám này đã được đánh giá bác sĩ.")
            cursor.execute(
                "INSERT INTO doctor_reviews "
                "(appointment_id, patient_id, doctor_id, rating, comment, created_at, updated_at) "
                "VALUES (%s, %s, %s, %s, %s, NOW(6), NOW(6))",
                (appointment_id, patient["id"], appointment["doctor_id"], rating, comment),
            )
            return _ok({"id": cursor.lastrowid}, "Gửi đánh giá bác sĩ thành công.")

        if action == "reviewable_service_appointments":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                """
                SELECT
                    a.id AS appointment_id,
                    a.service_name,
                    a.appointment_datetime,
                    a.doctor_id,
                    CONCAT_WS(' ', d.last_name, d.first_name) AS doctor_name
                FROM appointments a
                LEFT JOIN users d ON d.id = a.doctor_id
                LEFT JOIN reviews r ON r.appointment_id = a.id
                WHERE a.patient_id = %s
                  AND UPPER(a.status) = 'COMPLETED'
                  AND r.id IS NULL
                ORDER BY a.appointment_datetime DESC, a.id DESC
                """,
                (patient["id"],),
            )
            return _ok(
                cursor.fetchall(),
                "Đã tải các lịch khám đủ điều kiện đánh giá dịch vụ."
            )

        if action == "reviews":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                """
                SELECT
                    r.id,
                    r.appointment_id,
                    r.service_id,
                    s.name AS service_name,
                    r.rating,
                    r.comment,
                    r.created_at
                FROM reviews r
                LEFT JOIN services s ON s.id = r.service_id
                WHERE r.patient_id = %s
                ORDER BY r.created_at DESC, r.id DESC
                """,
                (patient["id"],),
            )
            return _ok(cursor.fetchall(), "Đã tải đánh giá.")

        if action == "create_review":
            patient = _require_patient(cursor, user_id)
            appointment_id = data.get("appointment_id")
            try:
                rating = int(data.get("rating", 0))
            except (TypeError, ValueError):
                return _fail("Mức đánh giá không hợp lệ.")

            comment = str(data.get("comment", "")).strip()
            if not appointment_id or not 1 <= rating <= 5 or not comment:
                return _fail(
                    "Vui lòng chọn lịch khám, đánh giá từ 1 đến 5 sao "
                    "và nhập nội dung."
                )

            # Lấy dịch vụ trực tiếp từ lịch khám của bệnh nhân hiện tại.
            cursor.execute(
                """
                SELECT a.id, a.service_name, a.status, s.id AS service_id
                FROM appointments a
                LEFT JOIN services s ON s.name = a.service_name
                WHERE a.id = %s AND a.patient_id = %s
                LIMIT 1
                """,
                (appointment_id, patient["id"]),
            )
            appointment = cursor.fetchone()

            if not appointment:
                return _fail("Lịch khám không thuộc tài khoản bệnh nhân này.")

            if str(appointment.get("status", "")).upper() != "COMPLETED":
                return _fail("Chỉ lịch khám đã hoàn thành mới được đánh giá dịch vụ.")

            if not appointment.get("service_id"):
                return _fail("Không tìm thấy dịch vụ tương ứng với lịch khám.")

            cursor.execute(
                "SELECT id FROM reviews WHERE appointment_id = %s LIMIT 1",
                (appointment_id,),
            )
            if cursor.fetchone():
                return _fail("Lịch khám này đã được đánh giá dịch vụ.")

            # Mỗi bệnh nhân chỉ có một đánh giá cho mỗi dịch vụ (ràng buộc trong DB).
            cursor.execute(
                "SELECT id FROM reviews WHERE patient_id=%s AND service_id=%s LIMIT 1",
                (patient["id"], appointment["service_id"]),
            )
            if cursor.fetchone():
                return _fail("Bạn đã đánh giá dịch vụ này. Hãy sửa đánh giá cũ.")

            cursor.execute(
                """
                INSERT INTO reviews
                    (rating, comment, created_at, updated_at,
                     patient_id, service_id, appointment_id)
                VALUES (%s, %s, NOW(6), NOW(6), %s, %s, %s)
                """,
                (
                    rating,
                    comment,
                    patient["id"],
                    appointment["service_id"],
                    appointment_id,
                ),
            )
            return _ok(
                {"id": cursor.lastrowid},
                "Gửi đánh giá dịch vụ thành công."
            )

        if action == "update_review":
            patient = _require_patient(cursor, user_id)
            review_id = data.get("review_id")
            try:
                rating = int(data.get("rating", 0))
            except (TypeError, ValueError):
                return _fail("Mức đánh giá không hợp lệ.")

            comment = str(data.get("comment", "")).strip()
            if not review_id or not 1 <= rating <= 5 or not comment:
                return _fail("Số sao phải từ 1 đến 5 và nội dung không được trống.")

            cursor.execute(
                """
                UPDATE reviews
                SET rating = %s, comment = %s, updated_at = NOW(6)
                WHERE id = %s AND patient_id = %s
                """,
                (rating, comment, review_id, patient["id"]),
            )
            return _ok(None, "Cập nhật đánh giá thành công.") if cursor.rowcount else _fail(
                "Không tìm thấy đánh giá."
            )

        if action == "delete_review":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "DELETE FROM reviews WHERE id = %s AND patient_id = %s",
                (data.get("review_id"), patient["id"]),
            )
            return _ok(None, "Đã xóa đánh giá.") if cursor.rowcount else _fail(
                "Không tìm thấy đánh giá."
            )
        # ==================== NURSE ACTIONS ====================


        if action == "nurse_appointments":
            _require_nurse(cursor, user_id)

            sql = """
                SELECT
                    a.id AS appointment_id,
                    a.id AS appointment_code,
                    a.patient_id,
                    a.doctor_id,
                    a.service_name,
                    a.appointment_datetime,
                    a.reason,
                    a.status,
                    p.patient_code,
                    p.full_name AS patient_name,
                    CONCAT_WS(' ', d.last_name, d.first_name)
                        AS doctor_name,
                    ri.preparation_status,
                    na.status AS assignment_status
                FROM nurse_appointment_assignments na
                INNER JOIN appointments a
                    ON a.id = na.appointment_id
                INNER JOIN patients p
                    ON p.id = a.patient_id
                LEFT JOIN users d
                    ON d.id = a.doctor_id
                LEFT JOIN reception_intake ri
                    ON ri.appointment_id = a.id
                WHERE na.nurse_id = %s
                AND na.status = 'ASSIGNED'
            """

            params = [user_id]

            appointment_date = str(data.get("date", "")).strip()
            status = str(data.get("status", "")).strip().upper()

            if appointment_date:
                sql += " AND DATE(a.appointment_datetime) = %s"
                params.append(appointment_date)

            if status:
                sql += " AND a.status = %s"
                params.append(status)

            sql += """
                ORDER BY a.appointment_datetime ASC
                LIMIT 500
            """

            cursor.execute(sql, params)
            appointments = cursor.fetchall() or []

            return _ok(
                appointments,
                "Đã tải danh sách lịch hẹn được phân công cho y tá."
            )


        # Lấy thông tin tiếp nhận cho Y tá
        if action == "nurse_get_intake":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("Mã lịch hẹn không hợp lệ.")
            _require_nurse_assignment(cursor, user_id, appointment_id)
            cursor.execute(
                "SELECT id FROM appointments WHERE id=%s",
                (appointment_id,)
            )
            if not cursor.fetchone():
                return _fail("Không tìm thấy lịch hẹn.")

            cursor.execute("SHOW COLUMNS FROM reception_intake")
            columns = {
                row["Field"] for row in cursor.fetchall()
            }

            note_col = (
                "initial_note"
                if "initial_note" in columns
                else "vital_note"
                if "vital_note" in columns
                else None
            )

            cursor.execute(
                "SELECT * FROM reception_intake WHERE appointment_id=%s",
                (appointment_id,)
            )
            intake = cursor.fetchone()

            if intake and note_col:
                intake["initial_note"] = intake.get(note_col) or ""

            return _ok(
                intake or {},
                "Đã tải thông tin tiếp nhận."
            )

        # Lưu thông tin ban đầu của bệnh nhân
        if action == "nurse_save_intake":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("Mã lịch hẹn không hợp lệ.")
            _require_nurse_assignment(cursor, user_id, appointment_id)

            temperature = str(data.get("temperature") or "").strip() or None
            blood_pressure = str(data.get("blood_pressure") or "").strip() or None
            initial_note = str(data.get("initial_note") or "").strip()

            if not temperature and not blood_pressure:
                return _fail("Vui lòng nhập ít nhất một chỉ số sinh hiệu.")

            if not initial_note:
                return _fail("Vui lòng nhập ghi chú ban đầu.")

            cursor.execute(
                "SELECT id, status FROM appointments WHERE id=%s",
                (appointment_id,)
            )
            appointment = cursor.fetchone()

            if not appointment:
                return _fail("Không tìm thấy lịch hẹn.")

            if appointment["status"] != "CHECKED_IN":
                return _fail(
                    "Bệnh nhân cần được Lễ tân tiếp nhận trước khi Y tá ghi nhận."
                )

            cursor.execute("SHOW COLUMNS FROM reception_intake")
            columns = {
                row["Field"] for row in cursor.fetchall()
            }

            note_col = (
                "initial_note"
                if "initial_note" in columns
                else "vital_note"
                if "vital_note" in columns
                else None
            )

            if not note_col:
                return _fail(
                    "Bảng reception_intake thiếu cột ghi chú ban đầu."
                )

            cursor.execute(
                "SELECT id FROM reception_intake WHERE appointment_id=%s",
                (appointment_id,)
            )
            existing = cursor.fetchone()

            if existing:
                cursor.execute(
                    f"""
                    UPDATE reception_intake
                    SET temperature=%s,
                        blood_pressure=%s,
                        {note_col}=%s,
                        recorded_by=%s,
                        updated_at=NOW(6)
                    WHERE appointment_id=%s
                    """,
                    (
                        temperature,
                        blood_pressure,
                        initial_note,
                        user_id,
                        appointment_id
                    )
                )
            else:
                cursor.execute(
                    f"""
                    INSERT INTO reception_intake (
                        appointment_id,
                        preparation_status,
                        temperature,
                        blood_pressure,
                        {note_col},
                        recorded_by,
                        created_at,
                        updated_at
                    )
                    VALUES (%s, 'NOT_STARTED', %s, %s, %s, %s, NOW(6), NOW(6))
                    """,
                    (
                        appointment_id,
                        temperature,
                        blood_pressure,
                        initial_note,
                        user_id
                    )
                )

            return _ok(
                {"appointment_id": appointment_id},
                "Đã lưu thông tin ban đầu của bệnh nhân."
            )

        # Cập nhật trạng thái chuẩn bị khám
        if action == "nurse_update_preparation_status":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("Mã lịch hẹn không hợp lệ.")
            _require_nurse_assignment(cursor, user_id, appointment_id)

            status = str(data.get("status") or "").strip().upper()

            allowed_statuses = {
                "NOT_STARTED",
                "IN_PROGRESS",
                "COMPLETED"
            }

            if status not in allowed_statuses:
                return _fail("Trạng thái chuẩn bị không hợp lệ.")

            cursor.execute(
                """
                SELECT id, status
                FROM appointments
                WHERE id=%s
                """,
                (appointment_id,)
            )
            appointment = cursor.fetchone()

            if not appointment:
                return _fail("Không tìm thấy lịch hẹn.")

            if appointment["status"] != "CHECKED_IN":
                return _fail(
                    "Bệnh nhân chưa được Lễ tân tiếp nhận."
                )

            cursor.execute(
                "SELECT id FROM reception_intake WHERE appointment_id=%s",
                (appointment_id,)
            )

            if not cursor.fetchone():
                return _fail(
                    "Vui lòng lưu thông tin tiếp nhận trước khi cập nhật trạng thái."
                )

            cursor.execute(
                """
                UPDATE reception_intake
                SET preparation_status=%s,
                    updated_at=NOW(6)
                WHERE appointment_id=%s
                """,
                (status, appointment_id)
            )

            return _ok(
                {
                    "appointment_id": appointment_id,
                    "preparation_status": status
                },
                "Đã cập nhật trạng thái chuẩn bị khám."
            )


        # Nurse xem hồ sơ khám của ca được phân công - MOD-04-06
        if action == "nurse_medical_records":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("Mã lịch hẹn không hợp lệ.")

            # Chỉ được xem lịch đã phân công cho y tá đăng nhập
            _require_nurse_assignment(
                cursor, user_id, appointment_id
            )

            cursor.execute(
                """
                SELECT
                    a.id AS appointment_id,
                    a.patient_id,
                    a.doctor_id,

                    a.service_name,

                    a.appointment_datetime
                        AS examination_date,

                    CONCAT_WS(
                        ' ',
                        d.last_name,
                        d.first_name
                    ) AS doctor_name,

                    p.patient_code,
                    p.full_name AS patient_name,

                    m.id AS medical_record_id,

                    COALESCE(
                        m.service_name,
                        a.service_name
                    ) AS medical_service_name,

                    m.diagnosis,
                    m.result,
                    m.treatment,
                    m.follow_up_date

                FROM appointments a

                INNER JOIN patients p
                    ON p.id = a.patient_id

                LEFT JOIN users d
                    ON d.id = a.doctor_id

                LEFT JOIN medical_records m
                    ON m.appointment_id = a.id

                WHERE a.id = %s

                ORDER BY m.id DESC
                LIMIT 1
                """,
                (appointment_id,)
            )

            record = cursor.fetchone()

            if not record:
                return _fail("Không tìm thấy lịch hẹn.")

            # Ưu tiên dịch vụ được ghi trong hồ sơ bác sĩ,
            # nếu chưa có thì lấy dịch vụ từ lịch hẹn.
            record["service_name"] = (
                record.get("medical_service_name")
                or record.get("service_name")
            )

            return _ok(
                record,
                "Đã tải thông tin lịch hẹn và hồ sơ khám."
            )


        # Nurse theo dõi chỉ định bác sĩ - MOD-04-07
        if action == "nurse_get_doctor_instructions":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("Mã lịch hẹn không hợp lệ.")

            _require_nurse_assignment(cursor, user_id, appointment_id)

            cursor.execute(
                """
                SELECT
                    m.id AS medical_record_id,
                    m.appointment_id,
                    m.examination_date,
                    m.diagnosis,
                    m.result,
                    m.treatment,
                    m.follow_up_date,
                    CONCAT_WS(' ', d.last_name, d.first_name)
                        AS doctor_name,
                    p.full_name AS patient_name,
                    p.patient_code
                FROM medical_records m
                INNER JOIN patients p
                    ON p.id = m.patient_id
                LEFT JOIN users d
                    ON d.id = m.doctor_id
                WHERE m.appointment_id = %s
                LIMIT 1
                """,
                (appointment_id,)
            )

            instructions = cursor.fetchone()

            if not instructions:
                return _ok(
                    None,
                    "Bác sĩ chưa lập hồ sơ hoặc chỉ định cho ca khám này."
                )

            return _ok(
                instructions,
                "Đã tải thông tin chỉ định của bác sĩ. Chế độ chỉ xem."
            )

        if action == "reception_create_patient":
            _require_receptionist(cursor, user_id)

            full_name = str(data.get("full_name", "")).strip()
            phone = str(data.get("phone_number", "")).strip()
            email = str(data.get("email", "")).strip()
            gender = str(data.get("gender", "")).strip().upper()
            address = str(data.get("address", "")).strip()
            occupation = str(data.get("occupation", "")).strip()
            dob = str(data.get("date_of_birth", "")).strip()

            if not full_name or not phone:
                return _fail("Họ tên và số điện thoại là bắt buộc.")

            if not phone.replace("+", "").isdigit() or len(phone) > 15:
                return _fail("Số điện thoại không hợp lệ.")

            if gender not in ("MALE", "FEMALE", "OTHER"):
                return _fail("Giới tính không hợp lệ.")

            if email:
                cursor.execute(
                    "SELECT id FROM users WHERE email=%s LIMIT 1",
                    (email,)
                )
                if cursor.fetchone():
                    return _fail("Email đã được sử dụng.")

            cursor.execute(
                "SELECT id FROM users WHERE phone_number=%s LIMIT 1",
                (phone,)
            )
            if cursor.fetchone():
                return _fail("Số điện thoại đã tồn tại trong hệ thống.")

            birth_date = None
            if dob:
                try:
                    birth_date = date.fromisoformat(dob)
                except ValueError:
                    return _fail("Ngày sinh không hợp lệ.")

            now = datetime.now()
            patient_code = "BN" + secrets.token_hex(5).upper()

            # Mỗi hồ sơ cần một tài khoản liên kết trong bảng users.
            username = "patient_" + secrets.token_hex(6)
            account_email = email or (
                phone.replace("+", "") + "_" +
                secrets.token_hex(3) + "@patient.local"
            )

            temporary_password = secrets.token_urlsafe(24)

            cursor.execute(
                """
                INSERT INTO users (
                    password, last_login, is_superuser,
                    username, first_name, last_name,
                    email, is_staff, is_active, date_joined,
                    role, phone_number, created_at, updated_at
                )
                VALUES (%s, NULL, 0, %s, '', '', %s,
                        0, 1, %s, 'PATIENT', %s, %s, %s)
                """,
                (
                    _hash_password(temporary_password),
                    username,
                    account_email,
                    now,
                    phone,
                    now,
                    now
                )
            )

            user_id_new = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO patients (
                    patient_code, full_name, date_of_birth,
                    gender, address, occupation,
                    created_at, updated_at, user_id
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    patient_code,
                    full_name,
                    birth_date,
                    gender,
                    address,
                    occupation,
                    now,
                    now,
                    user_id_new
                )
            )

            patient_id = cursor.lastrowid

            return _ok(
                {
                    "patient_id": patient_id,
                    "patient_code": patient_code,
                    "full_name": full_name,
                    "phone_number": phone,
                    "email": account_email
                },
                "Tạo hồ sơ bệnh nhân thành công."
            )


        if action == "reception_update_patient":
            _require_receptionist(cursor, user_id)

            try:
                patient_id = int(data.get("patient_id"))
            except (TypeError, ValueError):
                return _fail("Mã hồ sơ bệnh nhân không hợp lệ.")

            full_name = str(data.get("full_name", "")).strip()
            phone = str(data.get("phone_number", "")).strip()
            email = str(data.get("email", "")).strip()
            gender = str(data.get("gender", "")).strip().upper()
            address = str(data.get("address", "")).strip()
            occupation = str(data.get("occupation", "")).strip()
            dob = str(data.get("date_of_birth", "")).strip()

            if not full_name:
                return _fail("Họ tên không được để trống.")

            if len(full_name) > 100:
                return _fail("Họ tên không được vượt quá 100 ký tự.")

            if not phone:
                return _fail("Số điện thoại không được để trống.")

            if not (
                phone.isdigit()
                or (phone.startswith("+") and phone[1:].isdigit())
            ) or len(phone) > 15:
                return _fail("Số điện thoại không hợp lệ.")

            if gender not in ("MALE", "FEMALE", "OTHER"):
                return _fail("Giới tính không hợp lệ.")

            if len(email) > 254:
                return _fail("Email quá dài.")

            if email:
                import re
                if not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+", email
                ):
                    return _fail("Email không hợp lệ.")

            birth_date = None
            if dob:
                try:
                    birth_date = date.fromisoformat(dob)
                except ValueError:
                    return _fail("Ngày sinh không hợp lệ.")

            # Xác định tài khoản liên kết với hồ sơ
            cursor.execute(
                """
                SELECT p.id, p.user_id
                FROM patients p
                WHERE p.id = %s
                FOR UPDATE
                """,
                (patient_id,)
            )
            patient = cursor.fetchone()

            if not patient:
                return _fail("Không tìm thấy hồ sơ bệnh nhân.")

            linked_user_id = patient["user_id"]

            # Kiểm tra số điện thoại trùng tài khoản khác
            cursor.execute(
                """
                SELECT id FROM users
                WHERE phone_number = %s
                  AND id <> %s
                LIMIT 1
                """,
                (phone, linked_user_id)
            )

            if cursor.fetchone():
                return _fail("Số điện thoại đã được sử dụng.")

            # Kiểm tra email trùng tài khoản khác
            if email:
                cursor.execute(
                    """
                    SELECT id FROM users
                    WHERE email = %s
                      AND id <> %s
                    LIMIT 1
                    """,
                    (email, linked_user_id)
                )

                if cursor.fetchone():
                    return _fail("Email đã được sử dụng.")

            # Cập nhật hồ sơ bệnh nhân
            cursor.execute(
                """
                UPDATE patients
                SET full_name = %s,
                    date_of_birth = %s,
                    gender = %s,
                    address = %s,
                    occupation = %s,
                    updated_at = NOW(6)
                WHERE id = %s
                """,
                (
                    full_name,
                    birth_date,
                    gender,
                    address,
                    occupation,
                    patient_id
                )
            )

            # Cập nhật thông tin liên hệ của tài khoản
            cursor.execute(
                """
                UPDATE users
                SET phone_number = %s,
                    email = %s,
                    updated_at = NOW(6)
                WHERE id = %s
                """,
                (phone, email, linked_user_id)
            )

            return _ok(
                {
                    "patient_id": patient_id,
                    "full_name": full_name,
                    "phone_number": phone,
                    "email": email
                },
                "Cập nhật thông tin bệnh nhân thành công."
            )

        # ==================== RECEPTIONIST ACTIONS ====================

        if action == "reception_search_patients":
            _require_receptionist(cursor, user_id)

            keyword = str(data.get("keyword", "")).strip()

            sql = """
                SELECT
                    p.id AS patient_id,
                    p.patient_code,
                    p.full_name,
                    p.date_of_birth,
                    p.gender,
                    p.address,
                    p.occupation,
                    u.id AS user_id,
                    u.username,
                    u.email,
                    u.phone_number,
                    (
                        SELECT DATE_FORMAT(
                            MAX(a.appointment_datetime),
                            '%%d/%%m/%%Y'
                        )
                        FROM appointments a
                        WHERE a.patient_id = p.id
                          AND a.status = 'COMPLETED'
                    ) AS last_examination_date

                FROM patients p
                INNER JOIN users u ON u.id = p.user_id

                WHERE u.role = 'PATIENT'
                  AND u.is_active = 1
            """

            params = []

            if keyword:
                search_term = f"%{keyword}%"

                sql += """
                    AND (
                        p.patient_code LIKE %s
                        OR p.full_name LIKE %s
                        OR u.phone_number LIKE %s
                        OR u.email LIKE %s
                    )
                """

                params.extend([
                    search_term,
                    search_term,
                    search_term,
                    search_term
                ])

            sql += """
                ORDER BY p.created_at DESC, p.id DESC
            """

            cursor.execute(sql, params)
            patients = cursor.fetchall() or []

            return _ok(
                patients,
                f"Tìm thấy {len(patients)} hồ sơ bệnh nhân."
            )


        # ==================== RECEPTION - APPOINTMENTS / INTAKE / CARE ====================
        if action == "reception_check_patient_duplicate":
            _require_receptionist(cursor, user_id)
            phone = str(data.get("phone_number", "")).strip()
            email = str(data.get("email", "")).strip()
            code = str(data.get("patient_code", "")).strip()
            if not any((phone, email, code)):
                return _fail("Nhập ít nhất một thông tin để kiểm tra trùng.")
            cursor.execute(
                "SELECT p.id AS patient_id,p.patient_code,p.full_name,u.email,u.phone_number "
                "FROM patients p JOIN users u ON u.id=p.user_id WHERE "
                "(%s<>'' AND u.phone_number=%s) OR (%s<>'' AND u.email=%s) OR (%s<>'' AND p.patient_code=%s) LIMIT 20",
                (phone, phone, email, email, code, code)
            )
            matches = cursor.fetchall() or []
            return _ok({"duplicate": bool(matches), "matches": matches}, "Đã kiểm tra thông tin trùng.")

        if action == "reception_appointments":
            _require_receptionist(cursor, user_id)
            sql = ("SELECT a.id AS appointment_id,a.id AS appointment_code,a.service_name,"
                   "a.appointment_datetime,a.reason,a.status,a.patient_id,p.patient_code,"
                   "p.full_name AS patient_name,u.phone_number AS patient_phone,a.doctor_id,"
                   "CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name "
                   "FROM appointments a JOIN patients p ON p.id=a.patient_id "
                   "JOIN users u ON u.id=p.user_id LEFT JOIN users d ON d.id=a.doctor_id WHERE 1=1")
            params=[]; day=str(data.get("date", "")).strip(); status=str(data.get("status", "")).strip().upper(); doctor=data.get("doctor_id")
            if day: sql += " AND DATE(a.appointment_datetime)=%s"; params.append(day)
            if status: sql += " AND a.status=%s"; params.append(status)
            if doctor: sql += " AND a.doctor_id=%s"; params.append(doctor)
            keyword=str(data.get("keyword", "")).strip()
            if keyword:
                like=f"%{keyword}%"; sql += " AND (p.patient_code LIKE %s OR p.full_name LIKE %s OR u.phone_number LIKE %s)"; params.extend([like,like,like])
            sql += " ORDER BY a.appointment_datetime ASC LIMIT 500"
            cursor.execute(sql, params)
            return _ok(cursor.fetchall() or [], "Đã tải danh sách lịch hẹn.")


        if action == "reception_create_appointment":
            _require_receptionist(cursor, user_id)

            # Lấy dữ liệu từ Client
            patient_id = data.get("patient_id")
            doctor_id = data.get("doctor_id")
            service_id = data.get("service_id")
            reason = str(data.get("reason", "")).strip()

            try:
                patient_id = int(patient_id)
                doctor_id = int(doctor_id)
                service_id = int(service_id)
                appointment_datetime = _as_mysql_datetime(
                    data.get("appointment_datetime")
                )
            except (TypeError, ValueError):
                return _fail("Thông tin bệnh nhân, bác sĩ, dịch vụ hoặc ngày giờ không hợp lệ.")

            if not reason:
                return _fail("Vui lòng nhập lý do khám.")

            # 1. Kiểm tra bệnh nhân đã tồn tại và đang hoạt động
            cursor.execute(
                """
                SELECT p.id
                FROM patients p
                JOIN users u ON u.id = p.user_id
                WHERE p.id = %s
                  AND u.role = 'PATIENT'
                  AND u.is_active = 1
                LIMIT 1
                """,
                (patient_id,)
            )
            patient = cursor.fetchone()

            if not patient:
                return _fail("Bệnh nhân không tồn tại hoặc tài khoản đã bị khóa.")

            # 2. Kiểm tra bác sĩ đang hoạt động
            cursor.execute(
                """
                SELECT id
                FROM users
                WHERE id = %s
                  AND role = 'DOCTOR'
                  AND is_active = 1
                LIMIT 1
                """,
                (doctor_id,)
            )

            if not cursor.fetchone():
                return _fail("Bác sĩ không tồn tại hoặc không hoạt động.")

            # 3. Kiểm tra dịch vụ có được phân công cho bác sĩ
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

            service = cursor.fetchone()

            if not service:
                return _fail(
                    "Dịch vụ không hoạt động hoặc không thuộc bác sĩ đã chọn."
                )

            # 4. Tạo lịch hẹn
            cursor.execute(
                """
                INSERT INTO appointments (
                    service_name,
                    appointment_datetime,
                    reason,
                    status,
                    created_at,
                    updated_at,
                    doctor_id,
                    patient_id
                )
                VALUES (
                    %s, %s, %s, 'PENDING',
                    NOW(6), NOW(6), %s, %s
                )
                """,
                (
                    service["name"],
                    appointment_datetime,
                    reason,
                    doctor_id,
                    patient_id
                )
            )

            return _ok(
                {
                    "id": cursor.lastrowid,
                    "patient_id": patient_id,
                    "doctor_id": doctor_id,
                    "service_id": service["id"],
                    "service_name": service["name"]
                },
                "Lễ tân tạo lịch hẹn thành công."
            )


        if action == "reception_update_appointment_status":
            _require_receptionist(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("Mã lịch hẹn không hợp lệ.")

            new_status = str(data.get("status", "")).strip().upper()

            allowed_transitions = {
                "WAITING": {"CONFIRMED", "CANCELLED"},
                "PENDING": {"CONFIRMED", "CANCELLED"},
                "CONFIRMED": {"CHECKED_IN", "CANCELLED", "NO_SHOW"},
                "CHECKED_IN": set(),
                "COMPLETED": set(),
                "CANCELLED": set(),
                "NO_SHOW": set(),
            }

            cursor.execute(
                "SELECT status FROM appointments WHERE id=%s FOR UPDATE",
                (appointment_id,)
            )
            appointment = cursor.fetchone()

            if not appointment:
                return _fail("Không tìm thấy lịch hẹn.")

            current_status = str(
                appointment["status"]
            ).strip().upper()

            if new_status not in allowed_transitions.get(
                current_status, set()
            ):
                return _fail(
                    f"Không thể chuyển trạng thái từ "
                    f"{current_status} sang {new_status}."
                )

            cursor.execute(
                """
                UPDATE appointments
                SET status=%s, updated_at=NOW(6)
                WHERE id=%s
                """,
                (new_status, appointment_id)
            )

            cursor.execute(
                """
                INSERT INTO reception_activity_log
                (actor_id, appointment_id, action, details, created_at)
                VALUES (%s, %s, 'UPDATE_APPOINTMENT_STATUS', %s, NOW(6))
                """,
                (
                    user_id,
                    appointment_id,
                    f"{current_status} -> {new_status}"
                )
            )

            if new_status == "CHECKED_IN":
                _assign_nurses_for_appointment(cursor, appointment_id, user_id)

            return _ok(
                {
                    "appointment_id": appointment_id,
                    "old_status": current_status,
                    "status": new_status
                },
                "Đã cập nhật trạng thái lịch hẹn."
            )

        if action == "reception_dashboard":
            _require_receptionist(cursor, user_id)
            day=str(data.get("date", "")).strip() or date.today().isoformat()
            cursor.execute("SELECT COUNT(*) AS total,SUM(status='CHECKED_IN') AS checked_in,SUM(status IN ('PENDING','CONFIRMED')) AS waiting,SUM(status='NO_SHOW') AS no_show,SUM(status='COMPLETED') AS completed FROM appointments WHERE DATE(appointment_datetime)=%s", (day,))
            row=cursor.fetchone() or {}
            return _ok({k:int(v or 0) for k,v in row.items()}, "Đã tải thống kê tổng quan.")

        if action == "reception_check_in":
            _require_receptionist(cursor, user_id)
            try: appointment_id=int(data.get("appointment_id"))
            except (TypeError,ValueError): return _fail("Mã lịch hẹn không hợp lệ.")
            cursor.execute("SELECT id,status FROM appointments WHERE id=%s FOR UPDATE", (appointment_id,)); appointment=cursor.fetchone()
            if not appointment: return _fail("Không tìm thấy lịch hẹn.")
            if appointment["status"] not in ("CONFIRMED","CHECKED_IN"):
                return _fail("Chỉ tiếp nhận lịch đã xác nhận hoặc đang tiếp nhận.")
            cursor.execute("SHOW COLUMNS FROM reception_intake")
            columns={row.get("Field") for row in (cursor.fetchall() or [])}
            note_col="initial_note" if "initial_note" in columns else ("vital_note" if "vital_note" in columns else None)
            if not note_col: return _fail("Bảng reception_intake thiếu cột ghi chú ban đầu.")
            temperature=str(data.get("temperature", "")).strip() or None
            pressure=str(data.get("blood_pressure", "")).strip() or None
            note=str(data.get("vital_note", "")).strip()
            cursor.execute("SELECT id FROM reception_intake WHERE appointment_id=%s", (appointment_id,)); exists=cursor.fetchone()
            if exists:
                cursor.execute(f"UPDATE reception_intake SET temperature=%s,blood_pressure=%s,{note_col}=%s,recorded_by=%s,updated_at=NOW(6) WHERE appointment_id=%s", (temperature,pressure,note,user_id,appointment_id))
            else:
                cursor.execute(f"INSERT INTO reception_intake(appointment_id,preparation_status,temperature,blood_pressure,{note_col},recorded_by,created_at,updated_at) VALUES(%s,'NOT_STARTED',%s,%s,%s,%s,NOW(6),NOW(6))", (appointment_id,temperature,pressure,note,user_id))
            cursor.execute("UPDATE appointments SET status='CHECKED_IN',updated_at=NOW(6) WHERE id=%s", (appointment_id,))
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details,created_at) VALUES(%s,%s,'CHECK_IN',%s,NOW(6))", (user_id,appointment_id,"Lễ tân xác nhận bệnh nhân đã đến."))
            _assign_nurses_for_appointment(cursor, appointment_id, user_id)
            return _ok({"appointment_id":appointment_id}, "Đã ghi nhận bệnh nhân đến phòng khám.")

        if action == "reception_get_intake":
            _require_receptionist(cursor, user_id)
            try: appointment_id=int(data.get("appointment_id"))
            except (TypeError,ValueError): return _fail("Mã lịch hẹn không hợp lệ.")
            cursor.execute("SELECT * FROM reception_intake WHERE appointment_id=%s", (appointment_id,))
            return _ok(cursor.fetchone(), "Đã tải thông tin tiếp nhận.")

        if action == "reception_update_intake":
            _require_receptionist(cursor, user_id)
            try: appointment_id=int(data.get("appointment_id"))
            except (TypeError,ValueError): return _fail("Mã lịch hẹn không hợp lệ.")
            prep=str(data.get("preparation_status","NOT_STARTED")).strip().upper()
            if prep not in {"NOT_STARTED","IN_PROGRESS","COMPLETED"}: return _fail("Trạng thái chuẩn bị không hợp lệ.")
            cursor.execute("SELECT id FROM reception_intake WHERE appointment_id=%s", (appointment_id,))
            if not cursor.fetchone(): return _fail("Chưa có thông tin tiếp nhận cho lịch hẹn này.")
            cursor.execute("SHOW COLUMNS FROM reception_intake")
            columns={row.get("Field") for row in (cursor.fetchall() or [])}
            note_col="initial_note" if "initial_note" in columns else "vital_note"
            cursor.execute(f"UPDATE reception_intake SET preparation_status=%s,temperature=%s,blood_pressure=%s,{note_col}=%s,updated_at=NOW(6) WHERE appointment_id=%s", (prep,str(data.get("temperature","")).strip() or None,str(data.get("blood_pressure","")).strip() or None,str(data.get("vital_note","")).strip(),appointment_id))
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details,created_at) VALUES(%s,%s,'UPDATE_INTAKE',%s,NOW(6))", (user_id,appointment_id,f"Cập nhật chuẩn bị: {prep}"))
            return _ok(None, "Đã cập nhật thông tin tiếp nhận.")

        if action == "reception_reviews":
            _require_receptionist(cursor, user_id)
            cursor.execute("SELECT r.id,r.rating,r.comment,r.created_at,p.id AS patient_id,p.patient_code,p.full_name AS patient_name,s.name AS service_name,u.phone_number FROM reviews r JOIN patients p ON p.id=r.patient_id JOIN users u ON u.id=p.user_id LEFT JOIN services s ON s.id=r.service_id ORDER BY r.created_at DESC LIMIT 300")
            return _ok(cursor.fetchall() or [], "Đã tải phản hồi khách hàng.")

        if action == "reception_contact_logs":
            _require_receptionist(cursor, user_id)
            patient_id=data.get("patient_id")
            sql="SELECT id,actor_id,appointment_id,action,details,created_at FROM reception_activity_log WHERE action='CUSTOMER_CONTACT'"
            params=[]
            if patient_id:
                sql += " AND details LIKE %s"; params.append(f"%patient_id={patient_id}%")
            sql += " ORDER BY created_at DESC LIMIT 300"
            cursor.execute(sql,params)
            return _ok(cursor.fetchall() or [], "Đã tải lịch sử chăm sóc khách hàng.")

        if action == "reception_create_contact_log":
            _require_receptionist(cursor, user_id)
            try: patient_id=int(data.get("patient_id"))
            except (TypeError,ValueError): return _fail("Vui lòng chọn bệnh nhân hợp lệ.")
            contact_type=str(data.get("contact_type","")).strip(); content=str(data.get("content","")).strip(); outcome=str(data.get("result","")).strip()
            if not contact_type or not content: return _fail("Loại liên hệ và nội dung không được để trống.")
            cursor.execute("SELECT id FROM patients WHERE id=%s",(patient_id,))
            if not cursor.fetchone(): return _fail("Không tìm thấy bệnh nhân.")
            details=f"patient_id={patient_id}; type={contact_type}; content={content}; result={outcome}"
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details,created_at) VALUES(%s,NULL,'CUSTOMER_CONTACT',%s,NOW(6))",(user_id,details))
            return _ok({"id":cursor.lastrowid},"Đã lưu lịch sử chăm sóc khách hàng.")

        return _fail(f"Chức năng chưa được hỗ trợ: {action}")

    def _login(self, cursor, data):
        username, password = str(data.get("username", "")).strip(), str(data.get("password", ""))
        if not username or not password or len(username) > 150 or len(password) > 128:
            return _fail("Vui lòng nhập tên đăng nhập và mật khẩu.")
        cursor.execute("SELECT * FROM users WHERE username=%s AND is_active=1 FOR UPDATE", (username,))
        user = cursor.fetchone()
        invalid = "Thông tin đăng nhập không hợp lệ. Nếu đã thử nhiều lần, vui lòng thử lại sau."
        if not user:
            return _fail(invalid)
        account_id = user["id"]
        cursor.execute("SELECT failures,window_started_at,locked_until,NOW(6) AS clock "
                       "FROM admin_login_guard WHERE user_id=%s", (account_id,))
        guard = cursor.fetchone()
        if guard and guard["locked_until"] and guard["locked_until"] > guard["clock"]:
            return _fail(invalid)
        if not _check_password(password, user.get("password", "")):
            duration = admin_handler.policy(cursor, "login_lock_minutes")
            limit = admin_handler.policy(cursor, "login_attempt_limit")
            now = guard["clock"] if guard else datetime.now()
            previous = (guard and guard["locked_until"] is None
                        and guard["window_started_at"] + timedelta(minutes=duration) > now)
            failures = guard["failures"] + 1 if previous else 1
            started = guard["window_started_at"] if previous else now
            locked = now + timedelta(minutes=duration) if failures >= limit else None
            cursor.execute(
                "INSERT INTO admin_login_guard(user_id,failures,window_started_at,locked_until) "
                "VALUES(%s,%s,%s,%s) ON DUPLICATE KEY UPDATE failures=VALUES(failures), "
                "window_started_at=VALUES(window_started_at),locked_until=VALUES(locked_until)",
                (account_id, failures, started, locked),
            )
            if locked:
                cursor.execute(
                    "INSERT INTO admin_audit(user_id,action,outcome,target) VALUES(%s,%s,%s,%s)",
                    (account_id, "auth_temporary_lock", "DENIED", account_id),
                )
            return _fail(invalid)
        if guard:
            cursor.execute("DELETE FROM admin_login_guard WHERE user_id=%s", (account_id,))
        return _ok(_user_dict(user), "Đăng nhập thành công.")

    def _register(self, cursor, connection, data):
        username = str(data.get("username", "")).strip()
        full_name = str(data.get("full_name", "")).strip()
        password = str(data.get("password", ""))
        email = str(data.get("email", "")).strip()
        phone = str(data.get("phone_number", "")).strip()
        if len(username) < 4 or not full_name or not admin_handler.policy(cursor, "password_min_length") <= len(password) <= 128 or not email:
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
