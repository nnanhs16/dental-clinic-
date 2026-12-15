"""Äiá»u phá»‘i gÃ³i tin JSON nháº­n tá»« TCP Client vÃ  xá»­ lÃ½ nghiá»‡p vá»¥ Dental Clinic."""
import base64
import hashlib
import hmac
import secrets
import threading
from datetime import datetime, date
from decimal import Decimal

from server.database import get_connection


def _ok(data=None, message="Thao tÃ¡c thÃ nh cÃ´ng."):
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
        raise PermissionError("Vui lÃ²ng Ä‘Äƒng nháº­p Ä‘á»ƒ thá»±c hiá»‡n chá»©c nÄƒng nÃ y.")
    cursor.execute("SELECT id, role, is_active FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    if not user or not user["is_active"]:
        raise PermissionError("TÃ i khoáº£n khÃ´ng tá»“n táº¡i hoáº·c Ä‘Ã£ bá»‹ khÃ³a.")
    if user["role"] != "PATIENT":
        raise PermissionError("Chá»©c nÄƒng nÃ y chá»‰ dÃ nh cho tÃ i khoáº£n bá»‡nh nhÃ¢n.")
    patient = _patient_for_user(cursor, user_id)
    if not patient:
        raise PermissionError("TÃ i khoáº£n chÆ°a cÃ³ há»“ sÆ¡ bá»‡nh nhÃ¢n.")
    return patient


def _require_doctor(cursor, user_id):
    """XÃ¡c thá»±c user hiá»‡n táº¡i lÃ  bÃ¡c sÄ© Ä‘ang hoáº¡t Ä‘á»™ng, dá»±a trÃªn session á»Ÿ Server."""
    if not user_id:
        raise PermissionError("Vui lÃ²ng Ä‘Äƒng nháº­p Ä‘á»ƒ thá»±c hiá»‡n chá»©c nÄƒng nÃ y.")
    cursor.execute("SELECT id, role, is_active FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    if not user or not user["is_active"]:
        raise PermissionError("TÃ i khoáº£n khÃ´ng tá»“n táº¡i hoáº·c Ä‘Ã£ bá»‹ khÃ³a.")
    if user["role"] != "DOCTOR":
        raise PermissionError("Chá»©c nÄƒng nÃ y chá»‰ dÃ nh cho tÃ i khoáº£n bÃ¡c sÄ©.")
    return user

def _require_assistant(cursor, user_id):
    """XÃ¡c thá»±c tÃ i khoáº£n phá»¥ tÃ¡ nha khoa Ä‘ang hoáº¡t Ä‘á»™ng."""
    if not user_id:
        raise PermissionError(
            "Vui lÃ²ng Ä‘Äƒng nháº­p Ä‘á»ƒ thá»±c hiá»‡n chá»©c nÄƒng nÃ y."
        )

    cursor.execute(
        "SELECT id, role, is_active FROM users WHERE id=%s",
        (user_id,)
    )
    user = cursor.fetchone()

    if not user or not user["is_active"]:
        raise PermissionError(
            "TÃ i khoáº£n khÃ´ng tá»“n táº¡i hoáº·c Ä‘Ã£ bá»‹ khÃ³a."
        )

    if user["role"] != "DENTAL_ASSISTANT":
        raise PermissionError(
            "Chá»©c nÄƒng nÃ y chá»‰ dÃ nh cho phá»¥ tÃ¡ nha khoa."
        )

    return user

def _require_receptionist(cursor, user_id):
    """XÃ¡c thá»±c tÃ i khoáº£n lá»… tÃ¢n Ä‘ang hoáº¡t Ä‘á»™ng."""
    if not user_id:
        raise PermissionError(
            "Vui lÃ²ng Ä‘Äƒng nháº­p Ä‘á»ƒ thá»±c hiá»‡n chá»©c nÄƒng nÃ y."
        )

    cursor.execute(
        "SELECT id, role, is_active FROM users WHERE id=%s",
        (user_id,)
    )
    user = cursor.fetchone()

    if not user or not user["is_active"]:
        raise PermissionError(
            "TÃ i khoáº£n khÃ´ng tá»“n táº¡i hoáº·c Ä‘Ã£ bá»‹ khÃ³a."
        )

    if user["role"] != "RECEPTIONIST":
        raise PermissionError(
            "Chá»©c nÄƒng nÃ y chá»‰ dÃ nh cho tÃ i khoáº£n lá»… tÃ¢n."
        )

    return user


def _require_nurse(cursor, user_id):
    """XÃ¡c thá»±c tÃ i khoáº£n y tÃ¡ Ä‘ang hoáº¡t Ä‘á»™ng."""
    if not user_id:
        raise PermissionError(
            "Vui lÃ²ng Ä‘Äƒng nháº­p Ä‘á»ƒ thá»±c hiá»‡n chá»©c nÄƒng nÃ y."
        )

    cursor.execute(
        "SELECT id, role, is_active FROM users WHERE id=%s",
        (user_id,)
    )
    user = cursor.fetchone()

    if not user or not user["is_active"]:
        raise PermissionError(
            "TÃ i khoáº£n khÃ´ng tá»“n táº¡i hoáº·c Ä‘Ã£ bá»‹ khÃ³a."
        )

    if user["role"] != "NURSE":
        raise PermissionError(
            "Chá»©c nÄƒng nÃ y chá»‰ dÃ nh cho tÃ i khoáº£n y tÃ¡."
        )

    return user


def _require_nurse_assignment(cursor, nurse_id, appointment_id):
    """Chá»‰ cho Nurse truy cáº­p ca khÃ¡m Ä‘Ã£ Ä‘Æ°á»£c phÃ¢n cÃ´ng."""
    try:
        appointment_id = int(appointment_id)
    except (TypeError, ValueError):
        raise ValueError("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")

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
            "Báº¡n khÃ´ng Ä‘Æ°á»£c phÃ¢n cÃ´ng phá»¥ trÃ¡ch lá»‹ch háº¹n nÃ y."
        )

    return appointment_id

def _as_mysql_datetime(value):
    if not value:
        raise ValueError("Thiáº¿u ngÃ y giá».")
    value = str(value).replace("T", " ")
    # MySQL DATETIME khÃ´ng lÆ°u timezone offset; giá»¯ giá» Ä‘Æ°á»£c chá»n trÃªn giao diá»‡n.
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
            return _fail("GÃ³i tin khÃ´ng há»£p lá»‡.")
        action = str(packet.get("action", "")).strip()
        data = packet.get("data") or {}
        # User ID khÃ´ng láº¥y trá»±c tiáº¿p tá»« gÃ³i tin Ä‘á»ƒ trÃ¡nh Client giáº£ máº¡o ID.
        public_actions = {"login", "register", "doctors", "services"}
        session_token = packet.get("session_token")
        user_id = None if action in public_actions else self._resolve_session(session_token)
        if action not in public_actions and not user_id:
            return _fail("PhiÃªn Socket khÃ´ng há»£p lá»‡ hoáº·c Ä‘Ã£ háº¿t hiá»‡u lá»±c. Vui lÃ²ng Ä‘Äƒng nháº­p láº¡i.")
        if not isinstance(data, dict):
            return _fail("TrÆ°á»ng data pháº£i lÃ  JSON object.")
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
            import traceback

            print(
                f"[SERVER ERROR] {action[:80]}: "
                f"{type(exc).__name__}: {exc}"
            )
            traceback.print_exc()

            result, outcome = _fail(
                "Server không thể xử lý yêu cầu. "
                "Vui lòng kiểm tra dữ liệu hoặc kết nối database.",
                "ERROR"
            )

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

            from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
            import secrets
            from datetime import datetime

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
            return _ok(None, "ÄÃ£ Ä‘Äƒng xuáº¥t khá»i Socket Server.")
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
                    "service_names": service_names,
                    "services_text": ", ".join(service_names),
                })

            return _ok(
                doctors,
                "ÄÃ£ táº£i danh sÃ¡ch bÃ¡c sÄ© kÃ¨m chuyÃªn mÃ´n vÃ  dá»‹ch vá»¥."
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
            return _ok(cursor.fetchall(), "ÄÃ£ táº£i danh sÃ¡ch dá»‹ch vá»¥.")
        if action == "current_user":
            if not user_id:
                return _fail("PhiÃªn Ä‘Äƒng nháº­p khÃ´ng há»£p lá»‡.")

            cursor.execute(
                "SELECT * FROM users WHERE id=%s AND is_active=1",
                (user_id,)
            )
            row = cursor.fetchone()

            return (
                _ok(_user_dict(row), "ÄÃ£ láº¥y thÃ´ng tin tÃ i khoáº£n.")
                if row else _fail("KhÃ´ng tÃ¬m tháº¥y tÃ i khoáº£n.")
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
                "ÄÃ£ táº£i danh sÃ¡ch lá»‹ch háº¹n Ä‘Æ°á»£c phÃ¢n cÃ´ng cho y tÃ¡."
            )


        # Láº¥y thÃ´ng tin tiáº¿p nháº­n cho Y tÃ¡
        if action == "nurse_get_intake":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")
            _require_nurse_assignment(cursor, user_id, appointment_id)
            cursor.execute(
                "SELECT id FROM appointments WHERE id=%s",
                (appointment_id,)
            )
            if not cursor.fetchone():
                return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n.")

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
                "ÄÃ£ táº£i thÃ´ng tin tiáº¿p nháº­n."
            )

        # LÆ°u thÃ´ng tin ban Ä‘áº§u cá»§a bá»‡nh nhÃ¢n
        if action == "nurse_save_intake":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")
            _require_nurse_assignment(cursor, user_id, appointment_id)

            temperature = str(data.get("temperature") or "").strip() or None
            blood_pressure = str(data.get("blood_pressure") or "").strip() or None
            initial_note = str(data.get("initial_note") or "").strip()

            if not temperature and not blood_pressure:
                return _fail("Vui lÃ²ng nháº­p Ã­t nháº¥t má»™t chá»‰ sá»‘ sinh hiá»‡u.")

            if not initial_note:
                return _fail("Vui lÃ²ng nháº­p ghi chÃº ban Ä‘áº§u.")

            cursor.execute(
                "SELECT id, status FROM appointments WHERE id=%s",
                (appointment_id,)
            )
            appointment = cursor.fetchone()

            if not appointment:
                return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n.")

            if appointment["status"] != "CHECKED_IN":
                return _fail(
                    "Bá»‡nh nhÃ¢n cáº§n Ä‘Æ°á»£c Lá»… tÃ¢n tiáº¿p nháº­n trÆ°á»›c khi Y tÃ¡ ghi nháº­n."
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
                    "Báº£ng reception_intake thiáº¿u cá»™t ghi chÃº ban Ä‘áº§u."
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
                "ÄÃ£ lÆ°u thÃ´ng tin ban Ä‘áº§u cá»§a bá»‡nh nhÃ¢n."
            )

        # Cáº­p nháº­t tráº¡ng thÃ¡i chuáº©n bá»‹ khÃ¡m
        if action == "nurse_update_preparation_status":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")
            _require_nurse_assignment(cursor, user_id, appointment_id)

            status = str(data.get("status") or "").strip().upper()

            allowed_statuses = {
                "NOT_STARTED",
                "IN_PROGRESS",
                "COMPLETED"
            }

            if status not in allowed_statuses:
                return _fail("Tráº¡ng thÃ¡i chuáº©n bá»‹ khÃ´ng há»£p lá»‡.")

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
                return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n.")

            if appointment["status"] != "CHECKED_IN":
                return _fail(
                    "Bá»‡nh nhÃ¢n chÆ°a Ä‘Æ°á»£c Lá»… tÃ¢n tiáº¿p nháº­n."
                )

            cursor.execute(
                "SELECT id FROM reception_intake WHERE appointment_id=%s",
                (appointment_id,)
            )

            if not cursor.fetchone():
                return _fail(
                    "Vui lÃ²ng lÆ°u thÃ´ng tin tiáº¿p nháº­n trÆ°á»›c khi cáº­p nháº­t tráº¡ng thÃ¡i."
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
                "ÄÃ£ cáº­p nháº­t tráº¡ng thÃ¡i chuáº©n bá»‹ khÃ¡m."
            )


        # Nurse xem há»“ sÆ¡ khÃ¡m cá»§a ca Ä‘Æ°á»£c phÃ¢n cÃ´ng - MOD-04-06
        if action == "nurse_medical_records":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")

            # Chá»‰ Ä‘Æ°á»£c xem lá»‹ch Ä‘Ã£ phÃ¢n cÃ´ng cho y tÃ¡ Ä‘Äƒng nháº­p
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
                return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n.")

            # Æ¯u tiÃªn dá»‹ch vá»¥ Ä‘Æ°á»£c ghi trong há»“ sÆ¡ bÃ¡c sÄ©,
            # náº¿u chÆ°a cÃ³ thÃ¬ láº¥y dá»‹ch vá»¥ tá»« lá»‹ch háº¹n.
            record["service_name"] = (
                record.get("medical_service_name")
                or record.get("service_name")
            )

            return _ok(
                record,
                "ÄÃ£ táº£i thÃ´ng tin lá»‹ch háº¹n vÃ  há»“ sÆ¡ khÃ¡m."
            )


        # Nurse theo dÃµi chá»‰ Ä‘á»‹nh bÃ¡c sÄ© - MOD-04-07
        if action == "nurse_get_doctor_instructions":
            _require_nurse(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")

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
                    "BÃ¡c sÄ© chÆ°a láº­p há»“ sÆ¡ hoáº·c chá»‰ Ä‘á»‹nh cho ca khÃ¡m nÃ y."
                )

            return _ok(
                instructions,
                "ÄÃ£ táº£i thÃ´ng tin chá»‰ Ä‘á»‹nh cá»§a bÃ¡c sÄ©. Cháº¿ Ä‘á»™ chá»‰ xem."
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
                return _fail("Há» tÃªn vÃ  sá»‘ Ä‘iá»‡n thoáº¡i lÃ  báº¯t buá»™c.")

            if not phone.replace("+", "").isdigit() or len(phone) > 15:
                return _fail("Sá»‘ Ä‘iá»‡n thoáº¡i khÃ´ng há»£p lá»‡.")

            if gender not in ("MALE", "FEMALE", "OTHER"):
                return _fail("Giá»›i tÃ­nh khÃ´ng há»£p lá»‡.")

            if email:
                cursor.execute(
                    "SELECT id FROM users WHERE email=%s LIMIT 1",
                    (email,)
                )
                if cursor.fetchone():
                    return _fail("Email Ä‘Ã£ Ä‘Æ°á»£c sá»­ dá»¥ng.")

            cursor.execute(
                "SELECT id FROM users WHERE phone_number=%s LIMIT 1",
                (phone,)
            )
            if cursor.fetchone():
                return _fail("Sá»‘ Ä‘iá»‡n thoáº¡i Ä‘Ã£ tá»“n táº¡i trong há»‡ thá»‘ng.")

            birth_date = None
            if dob:
                try:
                    birth_date = date.fromisoformat(dob)
                except ValueError:
                    return _fail("NgÃ y sinh khÃ´ng há»£p lá»‡.")

            now = datetime.now()
            patient_code = "BN" + secrets.token_hex(5).upper()

            # Má»—i há»“ sÆ¡ cáº§n má»™t tÃ i khoáº£n liÃªn káº¿t trong báº£ng users.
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
                "Táº¡o há»“ sÆ¡ bá»‡nh nhÃ¢n thÃ nh cÃ´ng."
            )


        if action == "reception_update_patient":
            _require_receptionist(cursor, user_id)

            try:
                patient_id = int(data.get("patient_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ há»“ sÆ¡ bá»‡nh nhÃ¢n khÃ´ng há»£p lá»‡.")

            full_name = str(data.get("full_name", "")).strip()
            phone = str(data.get("phone_number", "")).strip()
            email = str(data.get("email", "")).strip()
            gender = str(data.get("gender", "")).strip().upper()
            address = str(data.get("address", "")).strip()
            occupation = str(data.get("occupation", "")).strip()
            dob = str(data.get("date_of_birth", "")).strip()

            if not full_name:
                return _fail("Há» tÃªn khÃ´ng Ä‘Æ°á»£c Ä‘á»ƒ trá»‘ng.")

            if len(full_name) > 100:
                return _fail("Há» tÃªn khÃ´ng Ä‘Æ°á»£c vÆ°á»£t quÃ¡ 100 kÃ½ tá»±.")

            if not phone:
                return _fail("Sá»‘ Ä‘iá»‡n thoáº¡i khÃ´ng Ä‘Æ°á»£c Ä‘á»ƒ trá»‘ng.")

            if not (
                phone.isdigit()
                or (phone.startswith("+") and phone[1:].isdigit())
            ) or len(phone) > 15:
                return _fail("Sá»‘ Ä‘iá»‡n thoáº¡i khÃ´ng há»£p lá»‡.")

            if gender not in ("MALE", "FEMALE", "OTHER"):
                return _fail("Giá»›i tÃ­nh khÃ´ng há»£p lá»‡.")

            if len(email) > 254:
                return _fail("Email quÃ¡ dÃ i.")

            if email:
                import re
                if not re.fullmatch(
                    r"[^@\s]+@[^@\s]+\.[^@\s]+", email
                ):
                    return _fail("Email khÃ´ng há»£p lá»‡.")

            birth_date = None
            if dob:
                try:
                    birth_date = date.fromisoformat(dob)
                except ValueError:
                    return _fail("NgÃ y sinh khÃ´ng há»£p lá»‡.")

            # XÃ¡c Ä‘á»‹nh tÃ i khoáº£n liÃªn káº¿t vá»›i há»“ sÆ¡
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
                return _fail("KhÃ´ng tÃ¬m tháº¥y há»“ sÆ¡ bá»‡nh nhÃ¢n.")

            linked_user_id = patient["user_id"]

            # Kiá»ƒm tra sá»‘ Ä‘iá»‡n thoáº¡i trÃ¹ng tÃ i khoáº£n khÃ¡c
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
                return _fail("Sá»‘ Ä‘iá»‡n thoáº¡i Ä‘Ã£ Ä‘Æ°á»£c sá»­ dá»¥ng.")

            # Kiá»ƒm tra email trÃ¹ng tÃ i khoáº£n khÃ¡c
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
                    return _fail("Email Ä‘Ã£ Ä‘Æ°á»£c sá»­ dá»¥ng.")

            # Cáº­p nháº­t há»“ sÆ¡ bá»‡nh nhÃ¢n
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

            # Cáº­p nháº­t thÃ´ng tin liÃªn há»‡ cá»§a tÃ i khoáº£n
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
                "Cáº­p nháº­t thÃ´ng tin bá»‡nh nhÃ¢n thÃ nh cÃ´ng."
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
                f"TÃ¬m tháº¥y {len(patients)} há»“ sÆ¡ bá»‡nh nhÃ¢n."
            )


        # ==================== RECEPTION - APPOINTMENTS / INTAKE / CARE ====================
        if action == "reception_check_patient_duplicate":
            _require_receptionist(cursor, user_id)
            phone = str(data.get("phone_number", "")).strip()
            email = str(data.get("email", "")).strip()
            code = str(data.get("patient_code", "")).strip()
            if not any((phone, email, code)):
                return _fail("Nháº­p Ã­t nháº¥t má»™t thÃ´ng tin Ä‘á»ƒ kiá»ƒm tra trÃ¹ng.")
            cursor.execute(
                "SELECT p.id AS patient_id,p.patient_code,p.full_name,u.email,u.phone_number "
                "FROM patients p JOIN users u ON u.id=p.user_id WHERE "
                "(%s<>'' AND u.phone_number=%s) OR (%s<>'' AND u.email=%s) OR (%s<>'' AND p.patient_code=%s) LIMIT 20",
                (phone, phone, email, email, code, code)
            )
            matches = cursor.fetchall() or []
            return _ok({"duplicate": bool(matches), "matches": matches}, "ÄÃ£ kiá»ƒm tra thÃ´ng tin trÃ¹ng.")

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
            return _ok(cursor.fetchall() or [], "ÄÃ£ táº£i danh sÃ¡ch lá»‹ch háº¹n.")


        if action == "reception_create_appointment":
            _require_receptionist(cursor, user_id)

            # Láº¥y dá»¯ liá»‡u tá»« Client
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
                return _fail("ThÃ´ng tin bá»‡nh nhÃ¢n, bÃ¡c sÄ©, dá»‹ch vá»¥ hoáº·c ngÃ y giá» khÃ´ng há»£p lá»‡.")

            if not reason:
                return _fail("Vui lÃ²ng nháº­p lÃ½ do khÃ¡m.")

            # 1. Kiá»ƒm tra bá»‡nh nhÃ¢n Ä‘Ã£ tá»“n táº¡i vÃ  Ä‘ang hoáº¡t Ä‘á»™ng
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
                return _fail("Bá»‡nh nhÃ¢n khÃ´ng tá»“n táº¡i hoáº·c tÃ i khoáº£n Ä‘Ã£ bá»‹ khÃ³a.")

            # 2. Kiá»ƒm tra bÃ¡c sÄ© Ä‘ang hoáº¡t Ä‘á»™ng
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
                return _fail("BÃ¡c sÄ© khÃ´ng tá»“n táº¡i hoáº·c khÃ´ng hoáº¡t Ä‘á»™ng.")

            # 3. Kiá»ƒm tra dá»‹ch vá»¥ cÃ³ Ä‘Æ°á»£c phÃ¢n cÃ´ng cho bÃ¡c sÄ©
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
                    "Dá»‹ch vá»¥ khÃ´ng hoáº¡t Ä‘á»™ng hoáº·c khÃ´ng thuá»™c bÃ¡c sÄ© Ä‘Ã£ chá»n."
                )

            # 4. Táº¡o lá»‹ch háº¹n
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
                "Lá»… tÃ¢n táº¡o lá»‹ch háº¹n thÃ nh cÃ´ng."
            )


        if action == "reception_update_appointment_status":
            _require_receptionist(cursor, user_id)

            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")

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
                return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n.")

            current_status = str(
                appointment["status"]
            ).strip().upper()

            if new_status not in allowed_transitions.get(
                current_status, set()
            ):
                return _fail(
                    f"KhÃ´ng thá»ƒ chuyá»ƒn tráº¡ng thÃ¡i tá»« "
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

            return _ok(
                {
                    "appointment_id": appointment_id,
                    "old_status": current_status,
                    "status": new_status
                },
                "ÄÃ£ cáº­p nháº­t tráº¡ng thÃ¡i lá»‹ch háº¹n."
            )

        if action == "reception_dashboard":
            _require_receptionist(cursor, user_id)
            day=str(data.get("date", "")).strip() or date.today().isoformat()
            cursor.execute("SELECT COUNT(*) AS total,SUM(status='CHECKED_IN') AS checked_in,SUM(status IN ('PENDING','CONFIRMED')) AS waiting,SUM(status='NO_SHOW') AS no_show,SUM(status='COMPLETED') AS completed FROM appointments WHERE DATE(appointment_datetime)=%s", (day,))
            row=cursor.fetchone() or {}
            return _ok({k:int(v or 0) for k,v in row.items()}, "ÄÃ£ táº£i thá»‘ng kÃª tá»•ng quan.")

        if action == "reception_check_in":
            _require_receptionist(cursor, user_id)
            try: appointment_id=int(data.get("appointment_id"))
            except (TypeError,ValueError): return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")
            cursor.execute("SELECT id,status FROM appointments WHERE id=%s", (appointment_id,)); appointment=cursor.fetchone()
            if not appointment: return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n.")
            if appointment["status"] not in ("CONFIRMED","CHECKED_IN"):
                return _fail("Chá»‰ tiáº¿p nháº­n lá»‹ch Ä‘Ã£ xÃ¡c nháº­n hoáº·c Ä‘ang tiáº¿p nháº­n.")
            cursor.execute("SHOW COLUMNS FROM reception_intake")
            columns={row.get("Field") for row in (cursor.fetchall() or [])}
            note_col="initial_note" if "initial_note" in columns else ("vital_note" if "vital_note" in columns else None)
            if not note_col: return _fail("Báº£ng reception_intake thiáº¿u cá»™t ghi chÃº ban Ä‘áº§u.")
            temperature=str(data.get("temperature", "")).strip() or None
            pressure=str(data.get("blood_pressure", "")).strip() or None
            note=str(data.get("vital_note", "")).strip()
            cursor.execute("SELECT id FROM reception_intake WHERE appointment_id=%s", (appointment_id,)); exists=cursor.fetchone()
            if exists:
                cursor.execute(f"UPDATE reception_intake SET temperature=%s,blood_pressure=%s,{note_col}=%s,recorded_by=%s,updated_at=NOW(6) WHERE appointment_id=%s", (temperature,pressure,note,user_id,appointment_id))
            else:
                cursor.execute(f"INSERT INTO reception_intake(appointment_id,preparation_status,temperature,blood_pressure,{note_col},recorded_by,created_at,updated_at) VALUES(%s,'NOT_STARTED',%s,%s,%s,%s,NOW(6),NOW(6))", (appointment_id,temperature,pressure,note,user_id))
            cursor.execute("UPDATE appointments SET status='CHECKED_IN',updated_at=NOW(6) WHERE id=%s", (appointment_id,))
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details,created_at) VALUES(%s,%s,'CHECK_IN',%s,NOW(6))", (user_id,appointment_id,"Lá»… tÃ¢n xÃ¡c nháº­n bá»‡nh nhÃ¢n Ä‘Ã£ Ä‘áº¿n."))
            return _ok({"appointment_id":appointment_id}, "ÄÃ£ ghi nháº­n bá»‡nh nhÃ¢n Ä‘áº¿n phÃ²ng khÃ¡m.")

        if action == "reception_get_intake":
            _require_receptionist(cursor, user_id)
            try: appointment_id=int(data.get("appointment_id"))
            except (TypeError,ValueError): return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")
            cursor.execute("SELECT * FROM reception_intake WHERE appointment_id=%s", (appointment_id,))
            return _ok(cursor.fetchone(), "ÄÃ£ táº£i thÃ´ng tin tiáº¿p nháº­n.")

        if action == "reception_update_intake":
            _require_receptionist(cursor, user_id)
            try: appointment_id=int(data.get("appointment_id"))
            except (TypeError,ValueError): return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")
            prep=str(data.get("preparation_status","NOT_STARTED")).strip().upper()
            if prep not in {"NOT_STARTED","IN_PROGRESS","COMPLETED"}: return _fail("Tráº¡ng thÃ¡i chuáº©n bá»‹ khÃ´ng há»£p lá»‡.")
            cursor.execute("SELECT id FROM reception_intake WHERE appointment_id=%s", (appointment_id,))
            if not cursor.fetchone(): return _fail("ChÆ°a cÃ³ thÃ´ng tin tiáº¿p nháº­n cho lá»‹ch háº¹n nÃ y.")
            cursor.execute("SHOW COLUMNS FROM reception_intake")
            columns={row.get("Field") for row in (cursor.fetchall() or [])}
            note_col="initial_note" if "initial_note" in columns else "vital_note"
            cursor.execute(f"UPDATE reception_intake SET preparation_status=%s,temperature=%s,blood_pressure=%s,{note_col}=%s,updated_at=NOW(6) WHERE appointment_id=%s", (prep,str(data.get("temperature","")).strip() or None,str(data.get("blood_pressure","")).strip() or None,str(data.get("vital_note","")).strip(),appointment_id))
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details,created_at) VALUES(%s,%s,'UPDATE_INTAKE',%s,NOW(6))", (user_id,appointment_id,f"Cáº­p nháº­t chuáº©n bá»‹: {prep}"))
            return _ok(None, "ÄÃ£ cáº­p nháº­t thÃ´ng tin tiáº¿p nháº­n.")

        if action == "reception_reviews":
            _require_receptionist(cursor, user_id)
            cursor.execute("SELECT r.id,r.rating,r.comment,r.created_at,p.id AS patient_id,p.patient_code,p.full_name AS patient_name,s.name AS service_name,u.phone_number FROM reviews r JOIN patients p ON p.id=r.patient_id JOIN users u ON u.id=p.user_id LEFT JOIN services s ON s.id=r.service_id ORDER BY r.created_at DESC LIMIT 300")
            return _ok(cursor.fetchall() or [], "ÄÃ£ táº£i pháº£n há»“i khÃ¡ch hÃ ng.")

        if action == "reception_contact_logs":
            _require_receptionist(cursor, user_id)
            patient_id=data.get("patient_id")
            sql="SELECT id,actor_id,appointment_id,action,details,created_at FROM reception_activity_log WHERE action='CUSTOMER_CONTACT'"
            params=[]
            if patient_id:
                sql += " AND details LIKE %s"; params.append(f"%patient_id={patient_id}%")
            sql += " ORDER BY created_at DESC LIMIT 300"
            cursor.execute(sql,params)
            return _ok(cursor.fetchall() or [], "ÄÃ£ táº£i lá»‹ch sá»­ chÄƒm sÃ³c khÃ¡ch hÃ ng.")

        if action == "reception_create_contact_log":
            _require_receptionist(cursor, user_id)
            try: patient_id=int(data.get("patient_id"))
            except (TypeError,ValueError): return _fail("Vui lÃ²ng chá»n bá»‡nh nhÃ¢n há»£p lá»‡.")
            contact_type=str(data.get("contact_type","")).strip(); content=str(data.get("content","")).strip(); outcome=str(data.get("result","")).strip()
            if not contact_type or not content: return _fail("Loáº¡i liÃªn há»‡ vÃ  ná»™i dung khÃ´ng Ä‘Æ°á»£c Ä‘á»ƒ trá»‘ng.")
            cursor.execute("SELECT id FROM patients WHERE id=%s",(patient_id,))
            if not cursor.fetchone(): return _fail("KhÃ´ng tÃ¬m tháº¥y bá»‡nh nhÃ¢n.")
            details=f"patient_id={patient_id}; type={contact_type}; content={content}; result={outcome}"
            cursor.execute("INSERT INTO reception_activity_log(actor_id,appointment_id,action,details,created_at) VALUES(%s,NULL,'CUSTOMER_CONTACT',%s,NOW(6))",(user_id,details))
            return _ok({"id":cursor.lastrowid},"ÄÃ£ lÆ°u lá»‹ch sá»­ chÄƒm sÃ³c khÃ¡ch hÃ ng.")

        if action == "patient_profile":
            patient = _require_patient(cursor, user_id)
            profile = _profile(cursor, user_id)
            return _ok(profile, "ÄÃ£ láº¥y há»“ sÆ¡ bá»‡nh nhÃ¢n.")
        if action == "update_patient_profile":
            patient = _require_patient(cursor, user_id)
            full_name = data.get("full_name", patient.get("full_name"))
            if not str(full_name or "").strip():
                return _fail("Há» vÃ  tÃªn khÃ´ng Ä‘Æ°á»£c Ä‘á»ƒ trá»‘ng.")
            cursor.execute(
                "UPDATE patients SET full_name=%s,date_of_birth=%s,gender=%s,address=%s,occupation=%s,updated_at=NOW(6) WHERE id=%s",
                (full_name, data.get("date_of_birth") or None, data.get("gender", patient.get("gender", "")),
                 data.get("address", patient.get("address", "")), data.get("occupation", patient.get("occupation", "")), patient["id"]),
            )
            cursor.execute("UPDATE users SET email=%s,phone_number=%s,updated_at=NOW(6) WHERE id=%s",
                           (data.get("email", ""), data.get("phone_number", ""), user_id))
            return _ok(_profile(cursor, user_id), "Cáº­p nháº­t há»“ sÆ¡ thÃ nh cÃ´ng.")
        # ======================================================
        # DOCTOR ACTIONS - dÃ¹ng user_id láº¥y tá»« session Socket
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
            return _ok(cursor.fetchall(), "ÄÃ£ táº£i lá»‹ch háº¹n Ä‘Æ°á»£c phÃ¢n cÃ´ng cho bÃ¡c sÄ©.")

        if action == "doctor_update_appointment_status":
            _require_doctor(cursor, user_id)
            appointment_id = data.get("appointment_id")
            new_status = str(data.get("status", "")).strip().upper()
            allowed_statuses = {"CONFIRMED", "COMPLETED", "CANCELLED"}
            if not appointment_id or new_status not in allowed_statuses:
                return _fail("MÃ£ lá»‹ch háº¹n hoáº·c tráº¡ng thÃ¡i khÃ´ng há»£p lá»‡.")
            cursor.execute(
                "SELECT id, status FROM appointments WHERE id=%s AND doctor_id=%s",
                (appointment_id, user_id),
            )
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n Ä‘Æ°á»£c phÃ¢n cÃ´ng cho bÃ¡c sÄ© nÃ y.")
            if appointment["status"] in ("CANCELLED", "COMPLETED"):
                return _fail("Lá»‹ch háº¹n Ä‘Ã£ há»§y hoáº·c hoÃ n thÃ nh, khÃ´ng thá»ƒ Ä‘á»•i tráº¡ng thÃ¡i.")
            cursor.execute(
                "UPDATE appointments SET status=%s, updated_at=NOW(6) "
                "WHERE id=%s AND doctor_id=%s",
                (new_status, appointment_id, user_id),
            )
            return _ok(None, "ÄÃ£ cáº­p nháº­t tráº¡ng thÃ¡i lá»‹ch háº¹n.")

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
            return _ok(cursor.fetchall(), "ÄÃ£ táº£i há»“ sÆ¡ khÃ¡m do bÃ¡c sÄ© láº­p.")

        if action == "doctor_create_medical_record":
            _require_doctor(cursor, user_id)
            appointment_id = data.get("appointment_id")
            diagnosis = str(data.get("diagnosis", "")).strip()
            result_text = str(data.get("result", "")).strip()
            treatment = str(data.get("treatment", "")).strip()
            follow_up_date = data.get("follow_up_date") or None
            if not appointment_id or not diagnosis:
                return _fail("Vui lÃ²ng chá»n lá»‹ch háº¹n vÃ  nháº­p cháº©n Ä‘oÃ¡n.")
            cursor.execute(
                "SELECT id, patient_id, service_name, status FROM appointments "
                "WHERE id=%s AND doctor_id=%s",
                (appointment_id, user_id),
            )
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("Lá»‹ch háº¹n khÃ´ng thuá»™c bÃ¡c sÄ© Ä‘ang Ä‘Äƒng nháº­p.")
            if appointment["status"] != "COMPLETED":
                return _fail("Chá»‰ láº­p há»“ sÆ¡ cho lá»‹ch háº¹n Ä‘Ã£ hoÃ n thÃ nh.")
            cursor.execute(
                "SELECT id FROM medical_records WHERE appointment_id=%s",
                (appointment_id,),
            )
            if cursor.fetchone():
                return _fail("Lá»‹ch háº¹n nÃ y Ä‘Ã£ cÃ³ há»“ sÆ¡ khÃ¡m.")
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
            return _ok({"id": cursor.lastrowid}, "ÄÃ£ táº¡o há»“ sÆ¡ khÃ¡m bá»‡nh.")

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
                "ÄÃ£ táº£i cÃ¡c ca khÃ¡m Ä‘Æ°á»£c phÃ¢n cÃ´ng."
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
                "ÄÃ£ táº£i danh sÃ¡ch cÃ´ng viá»‡c chuáº©n bá»‹."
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
                return _fail("Thiáº¿u mÃ£ cÃ´ng viá»‡c.")

            if status not in allowed_statuses:
                return _fail("Tráº¡ng thÃ¡i cÃ´ng viá»‡c khÃ´ng há»£p lá»‡.")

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
                    "KhÃ´ng tÃ¬m tháº¥y cÃ´ng viá»‡c Ä‘Æ°á»£c giao cho tÃ i khoáº£n nÃ y."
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
                "Cáº­p nháº­t tráº¡ng thÃ¡i cÃ´ng viá»‡c thÃ nh cÃ´ng."
            )

        if action == "assistant_create_support_log":
            assistant = _require_assistant(cursor, user_id)

            # Kiá»ƒm tra vÃ  chuáº©n hÃ³a dá»¯ liá»‡u Ä‘áº§u vÃ o
            try:
                appointment_id = int(data.get("appointment_id"))
            except (TypeError, ValueError):
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")

            support_type = str(data.get("support_type", "")).strip()
            content = str(data.get("content", "")).strip()

            if appointment_id <= 0:
                return _fail("MÃ£ lá»‹ch háº¹n khÃ´ng há»£p lá»‡.")

            if not support_type:
                return _fail("Vui lÃ²ng nháº­p loáº¡i há»— trá»£.")

            if not content:
                return _fail("Vui lÃ²ng nháº­p ná»™i dung há»— trá»£.")

            # Chá»‰ cho phÃ©p phá»¥ tÃ¡ ghi nháº­n há»— trá»£
            # Ä‘á»‘i vá»›i lá»‹ch háº¹n Ä‘Æ°á»£c phÃ¢n cÃ´ng cho mÃ¬nh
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
                    "Lá»‹ch háº¹n khÃ´ng Ä‘Æ°á»£c phÃ¢n cÃ´ng cho phá»¥ tÃ¡ nÃ y."
                )

            # LÆ°u ghi nháº­n há»— trá»£ vÃ o database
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
                "ÄÃ£ lÆ°u ghi nháº­n há»— trá»£ bÃ¡c sÄ© thÃ nh cÃ´ng."
            )

        if action == "appointments":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "SELECT a.id,a.service_name,a.appointment_datetime,a.reason,a.status,a.doctor_id, "
                "CONCAT_WS(' ',d.last_name,d.first_name) AS doctor_name "
                "FROM appointments a JOIN users d ON d.id=a.doctor_id "
                "WHERE a.patient_id=%s ORDER BY a.appointment_datetime DESC", (patient["id"],)
            )
            return _ok(cursor.fetchall(), "ÄÃ£ táº£i lá»‹ch háº¹n.")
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
                    "Vui lÃ²ng chá»n bÃ¡c sÄ©, dá»‹ch vá»¥ vÃ  nháº­p lÃ½ do khÃ¡m."
                )

            try:
                doctor_id = int(doctor_id)
            except (TypeError, ValueError):
                return _fail("MÃ£ bÃ¡c sÄ© khÃ´ng há»£p lá»‡.")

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
                return _fail("BÃ¡c sÄ© khÃ´ng tá»“n táº¡i hoáº·c khÃ´ng hoáº¡t Ä‘á»™ng.")

            # Bat buoc dich vu phai duoc gan cho bac si trong doctor_services.
            if service_id:
                try:
                    service_id = int(service_id)
                except (TypeError, ValueError):
                    return _fail("MÃ£ dá»‹ch vá»¥ khÃ´ng há»£p lá»‡.")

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
                    "Dá»‹ch vá»¥ Ä‘Ã£ chá»n khÃ´ng thuá»™c pháº¡m vi thá»±c hiá»‡n "
                    "cá»§a bÃ¡c sÄ© nÃ y. Vui lÃ²ng chá»n láº¡i bÃ¡c sÄ© hoáº·c dá»‹ch vá»¥."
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
                "Äáº·t lá»‹ch khÃ¡m thÃ nh cÃ´ng."
            )

        if action in ("update_appointment", "cancel_appointment"):
            patient = _require_patient(cursor, user_id)
            appointment_id = data.get("appointment_id")
            cursor.execute("SELECT id,status FROM appointments WHERE id=%s AND patient_id=%s", (appointment_id, patient["id"]))
            appointment = cursor.fetchone()
            if not appointment:
                return _fail("KhÃ´ng tÃ¬m tháº¥y lá»‹ch háº¹n cá»§a bá»‡nh nhÃ¢n.")
            if appointment["status"] in ("CANCELLED", "COMPLETED"):
                return _fail("KhÃ´ng thá»ƒ thay Ä‘á»•i lá»‹ch háº¹n Ä‘Ã£ há»§y hoáº·c hoÃ n thÃ nh.")
            if action == "cancel_appointment":
                cursor.execute("UPDATE appointments SET status='CANCELLED',updated_at=NOW(6) WHERE id=%s", (appointment_id,))
                return _ok(None, "ÄÃ£ há»§y lá»‹ch háº¹n.")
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
                    return _fail("BÃ¡c sÄ© khÃ´ng há»£p lá»‡.")
                fields.append("doctor_id=%s")
                values.append(doctor_id)
            if not fields:
                return _fail("KhÃ´ng cÃ³ dá»¯ liá»‡u cáº§n cáº­p nháº­t.")
            fields.append("updated_at=NOW(6)")
            values.append(appointment_id)
            cursor.execute(f"UPDATE appointments SET {', '.join(fields)} WHERE id=%s", values)
            return _ok(None, "Cáº­p nháº­t lá»‹ch háº¹n thÃ nh cÃ´ng.")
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
                return _ok(rows[0], "ÄÃ£ láº¥y há»“ sÆ¡ khÃ¡m.") if rows else _fail("KhÃ´ng tÃ¬m tháº¥y há»“ sÆ¡ khÃ¡m.")
            return _ok(rows, "ÄÃ£ táº£i lá»‹ch sá»­ khÃ¡m.")
        if action == "reviews":
            patient = _require_patient(cursor, user_id)
            cursor.execute(
                "SELECT r.id,r.service_id,s.name AS service_name,r.rating,r.comment,r.created_at "
                "FROM reviews r JOIN services s ON s.id=r.service_id WHERE r.patient_id=%s ORDER BY r.created_at DESC",
                (patient["id"],),
            )
            return _ok(cursor.fetchall(), "ÄÃ£ táº£i Ä‘Ã¡nh giÃ¡.")
        if action == "create_review":
            patient = _require_patient(cursor, user_id)
            service_id, rating = data.get("service_id") or data.get("service"), int(data.get("rating", 0))
            comment = str(data.get("comment", "")).strip()
            if not service_id or not 1 <= rating <= 5 or not comment:
                return _fail("Vui lÃ²ng chá»n dá»‹ch vá»¥, sá»‘ sao tá»« 1 Ä‘áº¿n 5 vÃ  nháº­p ná»™i dung.")
            cursor.execute("SELECT id FROM services WHERE id=%s AND is_active=1", (service_id,))
            if not cursor.fetchone():
                return _fail("Dá»‹ch vá»¥ khÃ´ng tá»“n táº¡i hoáº·c khÃ´ng hoáº¡t Ä‘á»™ng.")
            cursor.execute("INSERT INTO reviews(rating,comment,created_at,updated_at,patient_id,service_id) VALUES(%s,%s,NOW(6),NOW(6),%s,%s)",
                           (rating, comment, patient["id"], service_id))
            return _ok({"id": cursor.lastrowid}, "Gá»­i Ä‘Ã¡nh giÃ¡ thÃ nh cÃ´ng.")
        if action == "update_review":
            patient = _require_patient(cursor, user_id)
            review_id = data.get("review_id")
            rating = int(data.get("rating", 0))
            comment = str(data.get("comment", "")).strip()
            if not 1 <= rating <= 5 or not comment:
                return _fail("Sá»‘ sao pháº£i tá»« 1 Ä‘áº¿n 5 vÃ  ná»™i dung khÃ´ng Ä‘Æ°á»£c trá»‘ng.")
            cursor.execute("UPDATE reviews SET rating=%s,comment=%s,updated_at=NOW(6) WHERE id=%s AND patient_id=%s",
                           (rating, comment, review_id, patient["id"]))
            return _ok(None, "Cáº­p nháº­t Ä‘Ã¡nh giÃ¡ thÃ nh cÃ´ng.") if cursor.rowcount else _fail("KhÃ´ng tÃ¬m tháº¥y Ä‘Ã¡nh giÃ¡.")
        if action == "delete_review":
            patient = _require_patient(cursor, user_id)
            cursor.execute("DELETE FROM reviews WHERE id=%s AND patient_id=%s", (data.get("review_id"), patient["id"]))
            return _ok(None, "ÄÃ£ xÃ³a Ä‘Ã¡nh giÃ¡.") if cursor.rowcount else _fail("KhÃ´ng tÃ¬m tháº¥y Ä‘Ã¡nh giÃ¡.")
        return _fail(f"Chá»©c nÄƒng chÆ°a Ä‘Æ°á»£c há»— trá»£: {action}")

    def _login(self, cursor, data):
        username, password = str(data.get("username", "")).strip(), str(data.get("password", ""))
        if not username or not password:
            return _fail("Vui lÃ²ng nháº­p tÃªn Ä‘Äƒng nháº­p vÃ  máº­t kháº©u.")
        cursor.execute("SELECT * FROM users WHERE username=%s AND is_active=1", (username,))
        user = cursor.fetchone()
        if not user or not _check_password(password, user.get("password", "")):
            return _fail("TÃªn Ä‘Äƒng nháº­p hoáº·c máº­t kháº©u khÃ´ng Ä‘Ãºng.")
        return _ok(_user_dict(user), "ÄÄƒng nháº­p thÃ nh cÃ´ng.")

    def _register(self, cursor, connection, data):
        username = str(data.get("username", "")).strip()
        full_name = str(data.get("full_name", "")).strip()
        password = str(data.get("password", ""))
        email = str(data.get("email", "")).strip()
        phone = str(data.get("phone_number", "")).strip()
        if len(username) < 4 or not full_name or len(password) < 8 or not email:
            return _fail("ThÃ´ng tin Ä‘Äƒng kÃ½ chÆ°a há»£p lá»‡.")
        cursor.execute("SELECT id FROM users WHERE username=%s OR email=%s OR phone_number=%s", (username, email, phone))
        if cursor.fetchone():
            return _fail("TÃªn Ä‘Äƒng nháº­p, email hoáº·c sá»‘ Ä‘iá»‡n thoáº¡i Ä‘Ã£ Ä‘Æ°á»£c sá»­ dá»¥ng.")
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
        return _ok({"id": user_id, "username": username, "full_name": full_name, "role": "PATIENT"}, "ÄÄƒng kÃ½ tÃ i khoáº£n thÃ nh cÃ´ng.")
