"""Dịch vụ TCP Socket cho Client Dental Clinic.
Giao tiếp trực tiếp bằng TCP Socket, không dùng HTTP/HTTPS.
"""

import json
import socket
import struct
from typing import Any


class SocketService:
    """Client TCP: gửi JSON length-prefix và nhận phản hồi JSON."""

    def __init__(self):
        # Import cấu hình tại thời điểm tạo service để tránh import vòng.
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
        """Nhận đủ số byte yêu cầu từ socket."""
        chunks = bytearray()

        while len(chunks) < size:
            chunk = sock.recv(size - len(chunks))
            if not chunk:
                raise ConnectionError(
                    "Server đóng kết nối trước khi nhận đủ gói tin."
                )
            chunks.extend(chunk)

        return bytes(chunks)

    def _exchange(self, packet: dict[str, Any]) -> dict[str, Any]:
        """Gửi một gói JSON và nhận phản hồi từ TCP Server."""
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
                    "message": "Gói tin vượt quá giới hạn cho phép.",
                }

            with socket.create_connection(
                (self.host, self.port),
                timeout=self.timeout,
            ) as sock:
                sock.settimeout(self.timeout)
                sock.sendall(struct.pack("!I", len(payload)) + payload)

                header = self._recv_exact(sock, 4)
                response_size = struct.unpack("!I", header)[0]

                if response_size > self.max_packet_size:
                    raise ValueError("Gói phản hồi từ Server quá lớn.")

                response_bytes = self._recv_exact(sock, response_size)

            response = json.loads(response_bytes.decode("utf-8"))
            if not isinstance(response, dict):
                raise ValueError(
                    "Phản hồi Server không đúng định dạng JSON object."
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
                    f"Không kết nối được Socket Server "
                    f"{self.host}:{self.port}. {exc}"
                ),
            }

    def _call(
        self,
        action: str,
        data: dict | None = None,
        authenticated: bool = True,
    ) -> dict[str, Any]:
        """Gửi yêu cầu, tự đính kèm session token nếu có."""
        packet = {
            "action": action,
            "data": data or {},
            "session_token": (
                self.session_token if authenticated else None
            ),
        }
        return self._exchange(packet)

    # ==================== TÀI KHOẢN ====================

    
    def login(self, username, password):
        """Đăng nhập và lưu thông tin phiên người dùng."""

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

        # Lấy token trước khi tách thông tin user
        session_token = (
            data.get("session_token")
            or data.get("token")
            or result.get("session_token")
            or result.get("token")
        )

        # Lấy thông tin tài khoản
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
            or "Bệnh nhân"
        )

        self.session_token = session_token

        print("[LOGIN DEBUG] user_id:", self.user_id)
        print("[LOGIN DEBUG] role:", self.role)
        print("[LOGIN DEBUG] token exists:", bool(self.session_token))

        return result


    def register(self, data):
        return self._call("register", data, authenticated=False)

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
        """Gửi action logout lên Server rồi xóa thông tin session ở Client."""
        # Gửi username/role dự phòng để Server vẫn ghi được log nếu
        # session map bị mất, nhưng token vẫn là thông tin session chính.
        logout_data = {
            "username": self.username,
            "role": self.role or "Bệnh nhân",
        }

        result = self._call("logout", logout_data, authenticated=True)

        # Chỉ xóa thông tin local sau khi đã gửi yêu cầu logout.
        self.user_id = None
        self.username = None
        self.role = None
        self.session_token = None

        return result

    # ==================== HỒ SƠ BỆNH NHÂN ====================

    def get_patient_profile(self):
        return self._call("patient_profile")

    def update_patient_profile(self, data):
        return self._call("update_patient_profile", data)

    # ==================== DỊCH VỤ VÀ BÁC SĨ ====================

    def get_doctors(self):
        # Nếu đã đăng nhập, token được gửi kèm.
        return self._call("doctors")

    def get_services(self, search=None, category=None):
        # Nếu đã đăng nhập, token được gửi kèm.
        return self._call(
            "services",
            {"search": search, "category": category},
        )

    # ==================== LỊCH HẸN ====================

    def create_appointment(self, data):
        return self._call("create_appointment", data)

    def get_appointments(self):
        return self._call("appointments")

    # ==================== CHỨC NĂNG BÁC SĨ ====================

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

    def update_appointment(self, appointment_id, data):
        payload = dict(data or {})
        payload["appointment_id"] = appointment_id
        return self._call("update_appointment", payload)

    def cancel_appointment(self, appointment_id):
        return self._call(
            "cancel_appointment",
            {"appointment_id": appointment_id},
        )
# ==================== CHỨC NĂNG PHỤ TÁ ====================
    def get_assistant_preparation_tasks(self):
        return self._call("assistant_preparation_tasks")


    def update_assistant_preparation_status(self, task_id, status):
        return self._call(
            "assistant_update_preparation_status",
            {
                "task_id": task_id,
                "status": status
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

    # ==================== HỒ SƠ KHÁM ====================

    def get_medical_records(self):
        return self._call("medical_records")

    def get_medical_record_detail(self, record_id):
        return self._call(
            "medical_record_detail",
            {"record_id": record_id},
        )

    # ==================== ĐÁNH GIÁ ====================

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

    # ==================== CHỨC NĂNG LỄ TÂN ====================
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
    # ==================== LỄ TÂN - HỒ SƠ BỆNH NHÂN ====================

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

    # ==================== LỄ TÂN - LỊCH HẸN ====================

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
        """Lễ tân tạo lịch hẹn cho bệnh nhân đã có hồ sơ."""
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
    
    # ==================== LỄ TÂN - TIẾP NHẬN / CHĂM SÓC ====================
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

    # ==================== NURSE ====================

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

