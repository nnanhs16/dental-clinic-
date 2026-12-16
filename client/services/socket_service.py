"""Dß╗ïch vß╗Ñ TCP Socket cho Client Dental Clinic.
Giao tiß║┐p trß╗▒c tiß║┐p bß║▒ng TCP Socket, kh├┤ng d├╣ng HTTP/HTTPS.
"""

import json
import socket
import struct
from typing import Any


class SocketService:
    """Client TCP: gß╗¡i JSON length-prefix v├á nhß║¡n phß║ún hß╗ôi JSON."""

    def __init__(self):
        # Import cß║Ñu h├¼nh tß║íi thß╗¥i ─æiß╗âm tß║ío service ─æß╗â tr├ính import v├▓ng.
        from client.config.settings import (
            SOCKET_HOST,
            SOCKET_PORT,
            SOCKET_TIMEOUT,
            MAX_PACKET_SIZE,
        )

        self.host = SOCKET_HOST
        self.port = SOCKET_PORT
        self.timeout = SOCKET_TIMEOUT
        self.max_packet_size = MAX_PACKET_SIZE

        self.user_id = None
        self.username = None
        self.role = None
        self.session_token = None

    @staticmethod
    def _recv_exact(sock: socket.socket, size: int) -> bytes:
        """Nhß║¡n ─æß╗º sß╗æ byte y├¬u cß║ºu tß╗½ socket."""
        chunks = bytearray()

        while len(chunks) < size:
            chunk = sock.recv(size - len(chunks))
            if not chunk:
                raise ConnectionError(
                    "Server ─æ├│ng kß║┐t nß╗æi tr╞░ß╗¢c khi nhß║¡n ─æß╗º g├│i tin."
                )
            chunks.extend(chunk)

        return bytes(chunks)

    def _exchange(self, packet: dict[str, Any], timeout=None) -> dict[str, Any]:
        """Gß╗¡i mß╗Öt g├│i JSON v├á nhß║¡n phß║ún hß╗ôi tß╗½ TCP Server."""
        try:
            payload = json.dumps(
                packet,
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")

            if len(payload) > self.max_packet_size:
                return {
                    "success": False,
                    "data": None,
                    "message": "G├│i tin v╞░ß╗út qu├í giß╗¢i hß║ín cho ph├⌐p.",
                }

            timeout = self.timeout if timeout is None else timeout
            with socket.create_connection(
                (self.host, self.port),
                timeout=timeout,
            ) as sock:
                sock.settimeout(timeout)
                sock.sendall(struct.pack("!I", len(payload)) + payload)

                header = self._recv_exact(sock, 4)
                response_size = struct.unpack("!I", header)[0]

                if response_size > self.max_packet_size:
                    raise ValueError("G├│i phß║ún hß╗ôi tß╗½ Server qu├í lß╗¢n.")

                response_bytes = self._recv_exact(sock, response_size)

            response = json.loads(response_bytes.decode("utf-8"))
            if not isinstance(response, dict):
                raise ValueError(
                    "Phß║ún hß╗ôi Server kh├┤ng ─æ├║ng ─æß╗ïnh dß║íng JSON object."
                )

            return response

        except (
            OSError,
            ConnectionError,
            TimeoutError,
            ValueError,
            json.JSONDecodeError,
            struct.error,
        ) as exc:
            return {
                "success": False,
                "data": None,
                "message": (
                    f"Kh├┤ng kß║┐t nß╗æi ─æ╞░ß╗úc Socket Server "
                    f"{self.host}:{self.port}. {exc}"
                ),
            }

    def _call(
        self,
        action: str,
        data: dict | None = None,
        authenticated: bool = True,
        *, timeout=None,
    ) -> dict[str, Any]:
        """Gß╗¡i y├¬u cß║ºu, tß╗▒ ─æ├¡nh k├¿m session token nß║┐u c├│."""
        packet = {
            "action": action,
            "data": data or {},
            "session_token": (
                self.session_token if authenticated else None
            ),
        }
        return self._exchange(packet, timeout)

    # ==================== T├ÇI KHOß║óN ====================

    
    def login(self, username, password):
        """─É─âng nhß║¡p v├á l╞░u th├┤ng tin phi├¬n ng╞░ß╗¥i d├╣ng."""

        result = self._call(
            "login",
            {
                "username": username,
                "password": password,
            },
            authenticated=False,
        )

        if not result.get("success"):
            return result

        data = result.get("data") or {}

        # Lß║Ñy token tr╞░ß╗¢c khi t├ích th├┤ng tin user
        session_token = (
            data.get("session_token")
            or data.get("token")
            or result.get("session_token")
            or result.get("token")
        )

        # Lß║Ñy th├┤ng tin t├ái khoß║ún
        user = data.get("user") if isinstance(data.get("user"), dict) else data

        self.user_id = user.get("id") or user.get("user_id")

        self.username = (
            user.get("username")
            or user.get("user_name")
            or user.get("email")
            or username
        )

        self.role = (
            user.get("role")
            or user.get("role_name")
            or user.get("user_role")
            or "Bß╗çnh nh├ón"
        )

        self.session_token = session_token

        print("[LOGIN DEBUG] user_id:", self.user_id)
        print("[LOGIN DEBUG] role:", self.role)
        print("[LOGIN DEBUG] token exists:", bool(self.session_token))

        return result


    def register(self, data):
        return self._call("register", data, authenticated=False)

    def forgot_password_request(self, identity, channel):
        return self._call(
            "forgot_password_request",
            {"identity": identity, "channel": channel},
            authenticated=False,
        )

    def forgot_password_reset(self, identity, channel, otp, new_password):
        return self._call(
            "forgot_password_reset",
            {
                "identity": identity,
                "channel": channel,
                "otp": otp,
                "new_password": new_password,
            },
            authenticated=False,
        )

    def send_patient_otp(self, channel):
        return self._call("send_patient_otp", {"channel": channel})

    def verify_patient_otp(self, channel, otp):
        return self._call("verify_patient_otp", {"channel": channel, "otp": otp})

    def get_patient_notifications(self):
        return self._call("patient_notifications")

    def mark_patient_notification_read(self, notification_id):
        return self._call("mark_patient_notification_read", {"notification_id": notification_id})

    def get_patient_loyalty(self):
        return self._call("patient_loyalty")

    def get_current_user(self):
        result = self._call("current_user")

        if result.get("success"):
            user = result.get("data") or {}
            if isinstance(user.get("user"), dict):
                user = user["user"]

            self.username = (
                user.get("username")
                or user.get("user_name")
                or user.get("email")
                or self.username
            )
            self.role = (
                user.get("role")
                or user.get("role_name")
                or user.get("user_role")
                or self.role
            )

        return result

    def logout(self):
        """Gß╗¡i action logout l├¬n Server rß╗ôi x├│a th├┤ng tin session ß╗ƒ Client."""
        # Gß╗¡i username/role dß╗▒ ph├▓ng ─æß╗â Server vß║½n ghi ─æ╞░ß╗úc log nß║┐u
        # session map bß╗ï mß║Ñt, nh╞░ng token vß║½n l├á th├┤ng tin session ch├¡nh.
        logout_data = {
            "username": self.username,
            "role": self.role or "Bß╗çnh nh├ón",
        }

        result = self._call("logout", logout_data, authenticated=True)

        # Chß╗ë x├│a th├┤ng tin local sau khi ─æ├ú gß╗¡i y├¬u cß║ºu logout.
        self.user_id = None
        self.username = None
        self.role = None
        self.session_token = None

        return result

    # ==================== Hß╗Æ S╞á Bß╗åNH NH├éN ====================

    def get_patient_profile(self):
        return self._call("patient_profile")

    def update_patient_profile(self, data):
        return self._call("update_patient_profile", data)

    # ==================== Dß╗èCH Vß╗ñ V├Ç B├üC S─¿ ====================

    def get_doctors(self):
        # Nß║┐u ─æ├ú ─æ─âng nhß║¡p, token ─æ╞░ß╗úc gß╗¡i k├¿m.
        return self._call("doctors")

    def get_services(self, search=None, category=None):
        # Nß║┐u ─æ├ú ─æ─âng nhß║¡p, token ─æ╞░ß╗úc gß╗¡i k├¿m.
        return self._call(
            "services",
            {"search": search, "category": category},
        )

    # ==================== Lß╗èCH Hß║╕N ====================

    def create_appointment(self, data):
        return self._call("create_appointment", data, timeout=max(self.timeout, 60))

    def get_appointments(self):
        return self._call("appointments")

    def get_doctor_busy_slots(self, doctor_id, selected_date):
        """Lß║Ñy c├íc khoß║úng thß╗¥i gian b├íc s─⌐ ─æ├ú c├│ lß╗ïch PENDING/CONFIRMED."""
        return self._call(
            "doctor_busy_slots",
            {"doctor_id": doctor_id, "date": str(selected_date)},
        )

    # ==================== CHß╗¿C N─éNG B├üC S─¿ ====================

    def get_doctor_appointments(self):
        return self._call("doctor_appointments")

    def update_doctor_appointment_status(self, appointment_id, status):
        return self._call(
            "doctor_update_appointment_status",
            {
                "appointment_id": appointment_id,
                "status": status
            }
        )

    def get_doctor_medical_records(self):
        return self._call("doctor_medical_records")

    def create_doctor_medical_record(self, data):
        return self._call("doctor_create_medical_record", data)

    def update_doctor_medical_record(self, data):
        return self._call("doctor_update_medical_record", data)

    def get_doctor_support_logs(self, appointment_id):
        return self._call(
            "doctor_support_logs",
            {"appointment_id": appointment_id},
        )

    def update_appointment(self, appointment_id, data):
        payload = dict(data or {})
        payload["appointment_id"] = appointment_id
        return self._call("update_appointment", payload)

    def cancel_appointment(self, appointment_id):
        return self._call(
            "cancel_appointment",
            {"appointment_id": appointment_id},
        )

    def get_doctor_patient_medical_history(self, appointment_id):
        """Lß║Ñy lß╗ïch sß╗¡ bß╗çnh ├ín cß╗ºa bß╗çnh nh├ón theo lß╗ïch hß║╣n."""
        return self._call(
            "doctor_patient_medical_history",
            {"appointment_id": appointment_id},
        )
# ==================== CHß╗¿C N─éNG PHß╗ñ T├ü ====================
    def get_assistant_preparation_tasks(self):
        return self._call("assistant_preparation_tasks")


    def update_assistant_preparation_status(
        self,
        task_id,
        status,
        note=None
    ):
        return self._call(
            "assistant_update_preparation_status",
            {
                "task_id": task_id,
                "status": status,
                "note": note
            }
        )


    def get_assistant_appointments(self):
        return self._call("assistant_appointments")

    
    def create_assistant_support_log(
        self,
        appointment_id,
        support_type,
        content
    ):
        return self._call(
            "assistant_create_support_log",
            {
                "appointment_id": appointment_id,
                "support_type": support_type,
                "content": content
            }
        )

    # ==================== Hß╗Æ S╞á KH├üM ====================

    def get_medical_records(self):
        return self._call("medical_records")

    def get_medical_record_detail(self, record_id):
        return self._call(
            "medical_record_detail",
            {"record_id": record_id},
        )

    # ==================== ─É├üNH GI├ü ====================

    def get_reviewable_service_appointments(self):
        """Lß║Ñy lß╗ïch kh├ím ─æ├ú ho├án th├ánh, ch╞░a ─æ╞░ß╗úc ─æ├ính gi├í dß╗ïch vß╗Ñ."""
        return self._call("reviewable_service_appointments")

    def get_reviews(self):
        return self._call("reviews")

    def create_review(self, data):
        return self._call("create_review", data)

    def update_review(self, review_id, data):
        payload = dict(data or {})
        payload["review_id"] = review_id
        return self._call("update_review", payload)

    def delete_review(self, review_id):
        return self._call("delete_review", {"review_id": review_id})

    # ==================== ─É├üNH GI├ü B├üC S─¿ ====================

    def get_doctor_reviews(self, doctor_id):
        """Lß║Ñy danh s├ích ─æ├ính gi├í cß╗ºa mß╗Öt b├íc s─⌐."""
        return self._call(
            "doctor_reviews",
            {"doctor_id": doctor_id},
            authenticated=False,
        )

    def get_my_doctor_reviews(self):
        """Lß║Ñy lß╗ïch sß╗¡ ─æ├ính gi├í b├íc s─⌐ cß╗ºa bß╗çnh nh├ón ─æang ─æ─âng nhß║¡p."""
        return self._call("my_doctor_reviews")

    def get_reviewable_appointments(self):
        """Lß║Ñy c├íc lß╗ïch hß║╣n ─æ├ú ho├án th├ánh ─æß╗º ─æiß╗üu kiß╗çn ─æ├ính gi├í."""
        return self._call("reviewable_doctor_appointments")

    def create_doctor_review(self, data):
        """Gß╗¡i ─æ├ính gi├í cho b├íc s─⌐ tß╗½ lß╗ïch hß║╣n hß╗úp lß╗ç."""
        return self._call("create_doctor_review", data)

    def get_assistant_support_history(self):
        return self._call("assistant_support_history")


    # ==================== B├üO C├üO Dß╗ñNG Cß╗ñ ====================

    def get_assistant_equipment_reports(self):
        """Lß║Ñy danh s├ích b├ío c├ío dß╗Ñng cß╗Ñ thiß║┐u hoß║╖c h╞░ hß╗Ång."""
        return self._call("assistant_equipment_reports")

    def create_assistant_equipment_report(self, data):
        """Tß║ío b├ío c├ío dß╗Ñng cß╗Ñ thiß║┐u hoß║╖c h╞░ hß╗Ång."""
        return self._call("assistant_create_equipment_report", data)

    # ==================== B├ÇN GIAO Dß╗ñNG Cß╗ñ ====================

    def get_assistant_equipment_handovers(self):
        """Lß║Ñy danh s├ích b├án giao dß╗Ñng cß╗Ñ."""
        return self._call("assistant_equipment_handovers")

    def create_assistant_equipment_handover(self, data):
        """Tß║ío phiß║┐u b├án giao dß╗Ñng cß╗Ñ."""
        return self._call("assistant_create_equipment_handover", data)

    def confirm_assistant_equipment_handover(self, handover_id):
        """X├íc nhß║¡n phiß║┐u b├án giao dß╗Ñng cß╗Ñ."""
        return self._call(
            "assistant_confirm_equipment_handover",
            {"handover_id": handover_id},
        )

    # ==================== B├üO C├üO Vß║¼T T╞» ====================

    def get_assistant_supply_reports(self):
        """Lß║Ñy danh s├ích b├ío c├ío vß║¡t t╞░ y tß║┐."""
        return self._call("assistant_supply_reports")

    def create_assistant_supply_report(self, data):
        """Tß║ío b├ío c├ío vß║¡t t╞░ y tß║┐."""
        return self._call("assistant_create_supply_report", data)

    def get_mgmt_dashboard_overview(self, filters=None):
        return self._call("mgmt_dashboard_overview", filters or {})

    def get_mgmt_owner_permissions(self):
        return self._call("mgmt_owner_permissions")

    def assign_mgmt_owner_role(self, employee_id, role):
        return self._call("mgmt_owner_assign_role", {"employee_id": employee_id, "role": role})

    def save_mgmt_owner_permissions(self, user_id, permissions):
        return self._call("mgmt_owner_save_permissions", {"user_id": user_id, "permissions": permissions})

    def get_mgmt_employees(self, filters=None):
        return self._call("mgmt_employees", filters or {})

    def create_mgmt_employee(self, data):
        return self._call("mgmt_create_employee", data)

    def update_mgmt_employee(self, data):
        return self._call("mgmt_update_employee", data)

    def delete_mgmt_employee(self, employee_id):
        return self._call("mgmt_delete_employee", {"employee_id": employee_id})

    def get_mgmt_work_schedules(self, filters=None):
        return self._call("mgmt_work_schedules", filters or {})

    def create_mgmt_work_schedule(self, data):
        return self._call("mgmt_create_work_schedule", data)

    def update_mgmt_work_schedule(self, data):
        return self._call("mgmt_update_work_schedule", data)

    def delete_mgmt_work_schedule(self, schedule_id):
        return self._call("mgmt_delete_work_schedule", {"schedule_id": schedule_id})

    def get_mgmt_services(self, filters=None):
        return self._call("mgmt_services", filters or {})

    def create_mgmt_service(self, data):
        return self._call("mgmt_create_service", data)

    def update_mgmt_service(self, data):
        return self._call("mgmt_update_service", data)

    def toggle_mgmt_service_status(self, service_id, is_active=None):
        payload = {"service_id": service_id}
        if is_active is not None:
            payload["is_active"] = is_active
        return self._call("mgmt_toggle_service_status", payload)

    def get_mgmt_operations_overview(self):
        return self._call("mgmt_operations_overview")

    def get_mgmt_tasks(self, filters=None):
        return self._call("mgmt_tasks", filters or {})

    def create_mgmt_task(self, data):
        return self._call("mgmt_create_task", data)

    def update_mgmt_task(self, data):
        return self._call("mgmt_update_task", data)

    def delete_mgmt_task(self, task_id):
        return self._call("mgmt_delete_task", {"task_id": task_id})

    def get_mgmt_supplies(self, filters=None):
        return self._call("mgmt_supplies", filters or {})

    def create_mgmt_supply(self, data):
        return self._call("mgmt_create_supply", data)

    def update_mgmt_supply(self, data):
        return self._call("mgmt_update_supply", data)

    def adjust_mgmt_supply_stock(self, supply_id, delta, note=""):
        return self._call(
            "mgmt_adjust_supply_stock",
            {"supply_id": supply_id, "delta": delta, "note": note},
        )

    def get_mgmt_purchase_requests(self, filters=None):
        return self._call("mgmt_purchase_requests", filters or {})

    def create_mgmt_purchase_request(self, data):
        return self._call("mgmt_create_purchase_request", data)

    def review_mgmt_purchase_request(self, request_id, status, review_note=""):
        return self._call(
            "mgmt_review_purchase_request",
            {
                "request_id": request_id,
                "status": status,
                "review_note": review_note,
            },
        )

    def get_mgmt_assistant_equipment_reports(self):
        return self._call("mgmt_assistant_equipment_reports")

    def update_mgmt_assistant_equipment_report(self, report_id, status, resolution_note=""):
        return self._call(
            "mgmt_update_assistant_equipment_report",
            {
                "report_id": report_id,
                "status": status,
                "resolution_note": resolution_note,
            },
        )

    def get_mgmt_assistant_equipment_handovers(self):
        return self._call("mgmt_assistant_equipment_handovers")

    def get_mgmt_assistant_supply_reports(self):
        return self._call("mgmt_assistant_supply_reports")

    def update_mgmt_assistant_supply_report(self, report_id, status, resolution_note=""):
        return self._call(
            "mgmt_update_assistant_supply_report",
            {
                "report_id": report_id,
                "status": status,
                "resolution_note": resolution_note,
            },
        )

    def get_mgmt_hr_report(self):
        return self._call("mgmt_hr_report")

    def get_mgmt_executive_report(self, filters=None):
        return self._call("mgmt_executive_report", filters or {})

    def get_mgmt_admin_records(self, filters=None):
        return self._call("mgmt_admin_records", filters or {})

    def create_mgmt_admin_record(self, data):
        return self._call("mgmt_create_admin_record", data)

    def update_mgmt_admin_record(self, data):
        return self._call("mgmt_update_admin_record", data)

    def delete_mgmt_admin_record(self, record_id):
        return self._call("mgmt_delete_admin_record", {"record_id": record_id})

    def get_mgmt_announcements(self, filters=None):
        return self._call("mgmt_announcements", filters or {})

    def create_mgmt_announcement(self, data):
        return self._call("mgmt_create_announcement", data)

    def update_mgmt_announcement(self, data):
        return self._call("mgmt_update_announcement", data)

    def delete_mgmt_announcement(self, announcement_id):
        return self._call("mgmt_delete_announcement", {"announcement_id": announcement_id})

    # ==================== RECEPTIONIST + NURSING (merged from feature branch) ====================
    def search_reception_patients(self, keyword="", examination_date=""):
        return self._call(
            "reception_search_patients",
            {
                "keyword": keyword,
                "examination_date": examination_date
            }
        )

        # ==================== ACCOUNTING ====================

    def get_accounting_dashboard(self, from_date=None, to_date=None):
        return self._call(
            "accounting_dashboard",
            {
                "from_date": from_date,
                "to_date": to_date
            }
        )
    def update_reception_patient(self, patient_id, data):
        return self._call(
            "reception_update_patient",
            {
                "patient_id": patient_id,
                **data
            }
        )

    def create_reception_patient(self, data):
        return self._call(
            "reception_create_patient",
            data
        )

    def check_reception_patient_duplicate(
        self,
        phone_number="",
        email="",
        patient_code=""
    ):
        return self._call(
            "reception_check_patient_duplicate",
            {
                "phone_number": phone_number,
                "email": email,
                "patient_code": patient_code,
            }
        )

    def get_reception_appointments(
        self,
        date="",
        status="",
        doctor_id=None
    ):
        return self._call(
            "reception_appointments",
            {
                "date": date,
                "status": status,
                "doctor_id": doctor_id,
            }
        )

    def create_reception_appointment(self, data):
        """Lß╗à t├ón tß║ío lß╗ïch hß║╣n cho bß╗çnh nh├ón ─æ├ú c├│ hß╗ô s╞í."""
        return self._call(
            "reception_create_appointment",
            data
        )

    def update_reception_appointment_status(
        self,
        appointment_id,
        status
    ):
        return self._call(
            "reception_update_appointment_status",
            {
                "appointment_id": appointment_id,
                "status": status,
            }
        )

    def reception_check_in(self, appointment_id, temperature="", blood_pressure="", vital_note=""):
        return self._call("reception_check_in", {"appointment_id": appointment_id, "temperature": temperature, "blood_pressure": blood_pressure, "vital_note": vital_note})

    def get_reception_intake(self, appointment_id):
        return self._call("reception_get_intake", {"appointment_id": appointment_id})

    def update_reception_intake(self, appointment_id, preparation_status, temperature="", blood_pressure="", vital_note=""):
        return self._call("reception_update_intake", {"appointment_id": appointment_id, "preparation_status": preparation_status, "temperature": temperature, "blood_pressure": blood_pressure, "vital_note": vital_note})

    def get_reception_dashboard(self, date=""):
        return self._call("reception_dashboard", {"date": date})

    def get_reception_reviews(self):
        return self._call("reception_reviews", {})

    def get_reception_contact_logs(self, patient_id=None):
        return self._call("reception_contact_logs", {"patient_id": patient_id})

    def create_reception_contact_log(self, patient_id, contact_type, content, result=""):
        return self._call("reception_create_contact_log", {"patient_id": patient_id, "contact_type": contact_type, "content": content, "result": result})

    def get_nurse_appointments(self, date="", status=""):
        return self._call(
            "nurse_appointments",
            {
                "date": date,
                "status": status
            }
        )

    def get_nurse_medical_record(self, appointment_id):
        return self._call(
            "nurse_medical_records",
            {"appointment_id": appointment_id}
        )

    def get_nurse_doctor_instructions(self, appointment_id):
        return self._call(
            "nurse_get_doctor_instructions",
            {"appointment_id": appointment_id}
        )

    def get_nurse_intake(self, appointment_id):
        return self._call(
            "nurse_get_intake",
            {"appointment_id": appointment_id}
        )

    def save_nurse_intake(self, data):
        return self._call(
            "nurse_save_intake",
            data
        )

    def update_nurse_preparation_status(self, appointment_id, status):
        return self._call(
            "nurse_update_preparation_status",
            {
                "appointment_id": appointment_id,
                "status": status
            }
        )
    def get_accounting_invoice_form_data(self):
        return self._call("accounting_invoice_form_data", {})


    def create_accounting_invoice(self, payload):
        return self._call("accounting_create_invoice", payload)

