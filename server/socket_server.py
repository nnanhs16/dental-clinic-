"""TCP Socket Server cho ứng dụng Dental Clinic standalone."""

import json
import os
import socket
import struct
import sys
import threading
from datetime import date, datetime
from decimal import Decimal

from server.socket_handler import SocketRequestHandler


HOST = os.getenv("DENTAL_SOCKET_BIND", "0.0.0.0")
PORT = int(os.getenv("DENTAL_SOCKET_PORT", "5000"))
MAX_PACKET_SIZE = 8 * 1024 * 1024


def recv_exact(sock, size):
    """Nhận đủ số byte cần thiết từ Socket."""
    chunks = bytearray()

    while len(chunks) < size:
        chunk = sock.recv(size - len(chunks))

        if not chunk:
            return None

        chunks.extend(chunk)

    return bytes(chunks)


def json_default(value):
    """Chuyển dữ liệu đặc biệt sang dạng JSON."""
    if isinstance(value, (datetime, date)):
        if isinstance(value, datetime):
            return value.isoformat(sep=" ")
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    return str(value)


def send_frame(sock, data):
    """Gửi JSON kèm 4 byte biểu thị độ dài gói tin."""
    payload = json.dumps(
        data,
        ensure_ascii=False,
        default=json_default,
        separators=(",", ":")
    ).encode("utf-8")

    sock.sendall(struct.pack("!I", len(payload)) + payload)


def local_ipv4_addresses():
    """Lấy các địa chỉ IPv4 của máy Server."""
    addresses = set()

    try:
        for info in socket.getaddrinfo(
            socket.gethostname(),
            None,
            socket.AF_INET
        ):
            ip = info[4][0]

            if not ip.startswith("127."):
                addresses.add(ip)

    except OSError:
        pass

    # Lấy IP của card mạng đang được sử dụng.
    try:
        with socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        ) as probe:
            probe.connect(("8.8.8.8", 80))
            ip = probe.getsockname()[0]

            if not ip.startswith("127."):
                addresses.add(ip)

    except OSError:
        pass

    return sorted(addresses) or ["127.0.0.1"]


class DentalSocketServer:
    def __init__(self, host=HOST, port=PORT):
        self.host = host
        self.port = port

        self.handler = SocketRequestHandler()
        self.server_socket = None
        self.running = False

        # Lưu tài khoản đã đăng nhập theo session token.
        self.sessions = {}
        self.sessions_lock = threading.Lock()

        # Dùng để in log đồng bộ giữa các Client.
        self.log_lock = threading.Lock()

    def log(self, message):
        """In log an toàn khi nhiều Client cùng kết nối và trên console không hỗ trợ UTF-8."""
        text = str(message)
        with self.log_lock:
            try:
                print(text, flush=True)
            except UnicodeEncodeError:
                encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
                safe_text = text.encode(encoding, errors="replace").decode(encoding, errors="replace")
                print(safe_text, flush=True)

    def start(self):
        """Khởi động TCP Socket Server."""
        self.server_socket = socket.socket(
            socket.AF_INET,
            socket.SOCK_STREAM
        )

        # Windows: không cho 2 Server dùng chung một port.
        if os.name == "nt":
            option = socket.SO_EXCLUSIVEADDRUSE
        else:
            option = socket.SO_REUSEADDR

        self.server_socket.setsockopt(socket.SOL_SOCKET, option, 1)

        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(50)
        self.running = True

        self.log("=" * 60)
        self.log(" DENTAL CLINIC - TCP SOCKET SERVER")
        self.log(f" Bind address : {self.host}")
        self.log(f" Socket port  : {self.port}")
        self.log(" Protocol     : TCP Socket + JSON length-prefix")
        self.log(" Server IPv4  :")

        for ip in local_ipv4_addresses():
            self.log(f"   - {ip}:{self.port}")

        self.log(" Waiting for client connections...")
        self.log("=" * 60)

        try:
            while self.running:
                client, address = self.server_socket.accept()

                thread = threading.Thread(
                    target=self.handle_client,
                    args=(client, address),
                    daemon=True
                )

                thread.start()

        except OSError as exc:
            if self.running:
                self.log(f"[SERVER ERROR] {exc}")

        except KeyboardInterrupt:
            self.log("[SERVER] Stop requested.")

        finally:
            self.stop()

    @staticmethod
    def get_user_info(user_data, fallback_username=None):
        """Lấy username và role từ dữ liệu tài khoản."""
        if not isinstance(user_data, dict):
            user_data = {}

        # Một số handler có thể trả thông tin user bên trong key user.
        if isinstance(user_data.get("user"), dict):
            user_data = user_data["user"]

        username = (
            user_data.get("username")
            or user_data.get("user_name")
            or user_data.get("email")
            or user_data.get("full_name")
            or fallback_username
            or "Chưa xác định"
        )

        role = (
            user_data.get("role")
            or user_data.get("role_name")
            or user_data.get("user_role")
            or "Bệnh nhân"
        )

        # Nếu role được trả về dưới dạng object.
        if isinstance(role, dict):
            role = (
                role.get("name")
                or role.get("title")
                or role.get("code")
                or "Bệnh nhân"
            )

        # Nếu role là danh sách.
        if isinstance(role, list):
            role = ", ".join(str(item) for item in role)

        return str(username), str(role)

    def get_action_name(self, action):
        """Tên thao tác hiển thị trên cửa sổ Server."""
        action_names = {
            "login": "Đăng nhập",
            "register": "Đăng ký tài khoản",
            "logout": "Đăng xuất",

            "current_user": "Xem thông tin tài khoản",
            "patient_profile": "Xem hồ sơ bệnh nhân",
            "update_patient_profile": "Cập nhật hồ sơ bệnh nhân",

            "doctors": "Xem danh sách bác sĩ",
            "services": "Xem danh sách dịch vụ",

            "create_appointment": "Đặt lịch khám",
            "update_appointment": "Thay đổi lịch khám",
            "cancel_appointment": "Hủy lịch khám",
            "appointments": "Xem lịch khám",

            # Chức năng bác sĩ
            "doctor_appointments": "Bác sĩ xem lịch hẹn",
            "doctor_update_appointment_status": "Bác sĩ cập nhật trạng thái lịch hẹn",
            "doctor_medical_records": "Bác sĩ xem hồ sơ bệnh án",
            "doctor_create_medical_record": "Bác sĩ tạo hồ sơ bệnh án",

            "medical_records": "Xem hồ sơ khám bệnh",
            "medical_record_detail": "Xem chi tiết hồ sơ khám bệnh",

            "reviews": "Xem đánh giá",
            "create_review": "Gửi đánh giá",
            "update_review": "Sửa đánh giá",
            "delete_review": "Xóa đánh giá",

            # Quản trị & Điều hành (MOD-07, MOD-08, MOD-09)
            "mgmt_dashboard_overview": "Xem dashboard tổng quan phòng khám",
            "mgmt_employees": "Xem danh sách nhân viên",
            "mgmt_create_employee": "Thêm nhân viên mới",
            "mgmt_update_employee": "Cập nhật hồ sơ nhân viên",
            "mgmt_delete_employee": "Ngừng hoạt động nhân viên",
            "mgmt_work_schedules": "Xem lịch làm việc nhân viên",
            "mgmt_create_work_schedule": "Phân công lịch làm việc",
            "mgmt_update_work_schedule": "Cập nhật lịch làm việc",
            "mgmt_delete_work_schedule": "Xóa lịch làm việc",
            "mgmt_services": "Xem danh mục dịch vụ quản trị",
            "mgmt_create_service": "Thêm dịch vụ mới",
            "mgmt_update_service": "Cập nhật dịch vụ và giá",
            "mgmt_toggle_service_status": "Đổi trạng thái dịch vụ",
            "mgmt_operations_overview": "Theo dõi hoạt động và công việc",
            "mgmt_tasks": "Xem danh sách công việc vận hành",
            "mgmt_create_task": "Giao công việc vận hành",
            "mgmt_update_task": "Cập nhật công việc vận hành",
            "mgmt_delete_task": "Xóa công việc vận hành",
            "mgmt_supplies": "Xem quản lý vật tư",
            "mgmt_create_supply": "Thêm vật tư mới",
            "mgmt_update_supply": "Cập nhật vật tư",
            "mgmt_adjust_supply_stock": "Điều chỉnh tồn kho vật tư",
            "mgmt_purchase_requests": "Xem đề xuất mua sắm",
            "mgmt_create_purchase_request": "Tạo đề xuất mua sắm",
            "mgmt_review_purchase_request": "Phê duyệt đề xuất mua sắm",
            "mgmt_hr_report": "Xem báo cáo tình hình nhân sự",
            "mgmt_executive_report": "Xem báo cáo điều hành chủ phòng khám",
            "mgmt_admin_records": "Xem hồ sơ hành chính",
            "mgmt_create_admin_record": "Tạo hồ sơ hành chính",
            "mgmt_update_admin_record": "Cập nhật hồ sơ hành chính",
            "mgmt_delete_admin_record": "Xóa hồ sơ hành chính",
            "mgmt_announcements": "Xem thông báo nội bộ",
            "mgmt_create_announcement": "Đăng thông báo nội bộ",
            "mgmt_update_announcement": "Cập nhật thông báo nội bộ",
            "mgmt_delete_announcement": "Xóa thông báo nội bộ",
        }

        return action_names.get(action, action)

    def log_user_activity(self, packet, response, address, size):
        """Ghi lại tài khoản, vai trò, thao tác và kết quả."""
        if not isinstance(packet, dict):
            return

        action = packet.get("action", "unknown")
        data = packet.get("data") or {}

        if not isinstance(data, dict):
            data = {}

        token = packet.get("session_token")
        user = None

        # Tìm tài khoản từ session token.
        if token:
            with self.sessions_lock:
                user = self.sessions.get(token)

        # Xử lý đăng nhập.
        if action == "login":
            login_username = data.get("username")

            if response.get("success"):
                result_data = response.get("data") or {}

                if not isinstance(result_data, dict):
                    result_data = {}

                username, role = self.get_user_info(
                    result_data,
                    fallback_username=login_username
                )

                new_token = result_data.get("session_token")

                if new_token:
                    with self.sessions_lock:
                        self.sessions[new_token] = {
                            "username": username,
                            "role": role
                        }

                user = {
                    "username": username,
                    "role": role
                }

            else:
                username = login_username or "Chưa xác định"
                role = "Chưa xác định"

                user = {
                    "username": username,
                    "role": role
                }

        # Nếu Server trả thông tin user từ current_user,
        # cập nhật lại session với username và role chính xác.
        elif action == "current_user" and response.get("success"):
            result_data = response.get("data") or {}

            if isinstance(result_data, dict):
                username, role = self.get_user_info(
                    result_data,
                    fallback_username=(
                        user.get("username") if user else None
                    )
                )

                user = {
                    "username": username,
                    "role": role
                }

                if token:
                    with self.sessions_lock:
                        self.sessions[token] = user

        # Logout có thể đến khi session map không còn thông tin.
        # Dùng username/role do Client gửi làm thông tin hiển thị dự phòng;
        # session token vẫn là căn cứ xác thực chính ở handler nghiệp vụ.
        if action == "logout" and not user:
            fallback_username = data.get("username")
            fallback_role = data.get("role")
            if fallback_username:
                user = {
                    "username": str(fallback_username),
                    "role": str(fallback_role or "Bệnh nhân"),
                }

        # Nếu chưa xác định được session.
        if not user:
            user = {
                "username": "Khách",
                "role": "Chưa đăng nhập"
            }

        username = user.get("username", "Chưa xác định")
        role = user.get("role", "Chưa xác định")

        action_name = self.get_action_name(action)

        success = response.get("success", False)
        status = "THÀNH CÔNG" if success else "THẤT BẠI"

        self.log("")
        self.log("-" * 60)
        self.log(f"[CLIENT]    {address[0]}:{address[1]}")
        self.log(f"[GÓI TIN]   action={action}, {size} byte (JSON)")
        self.log(f"[TÀI KHOẢN] {username}")
        self.log(f"[VAI TRÒ]   {role}")
        self.log(f"[THAO TÁC]  {action_name}")

        # Chi tiết các thao tác thay đổi dữ liệu.
        if action in (
            "create_appointment",
            "update_appointment",
            "cancel_appointment",
            "update_patient_profile",
            "create_review",
            "update_review",
            "delete_review",
            "mgmt_create_employee",
            "mgmt_update_employee",
            "mgmt_delete_employee",
            "mgmt_create_work_schedule",
            "mgmt_update_work_schedule",
            "mgmt_delete_work_schedule",
            "mgmt_create_service",
            "mgmt_update_service",
            "mgmt_toggle_service_status",
            "mgmt_create_task",
            "mgmt_update_task",
            "mgmt_delete_task",
            "mgmt_create_supply",
            "mgmt_update_supply",
            "mgmt_adjust_supply_stock",
            "mgmt_create_purchase_request",
            "mgmt_review_purchase_request",
            "mgmt_create_admin_record",
            "mgmt_update_admin_record",
            "mgmt_delete_admin_record",
            "mgmt_create_announcement",
            "mgmt_update_announcement",
            "mgmt_delete_announcement",
        ):
            self.log("[CHI TIẾT]")

            for key, value in data.items():
                if key == "password":
                    value = "********"

                self.log(f"   - {key}: {value}")

        self.log(f"[KẾT QUẢ] {status}")
        self.log(
            f"[THÔNG BÁO] "
            f"{response.get('message', '')}"
        )
        self.log("-" * 60)

        # Ghi log kết thúc session rõ ràng rồi mới xóa session.
        # Như vậy log vẫn có username/role đã lấy ở đầu hàm.
        if action == "logout":
            self.log(f"[LOGOUT] Đã ghi nhận đăng xuất tài khoản: {username}")

            if token:
                with self.sessions_lock:
                    self.sessions.pop(token, None)

    def handle_client(self, client, address):
        """Nhận packet, xử lý yêu cầu và gửi phản hồi."""
        with client:
            client.settimeout(30)

            try:
                while True:
                    header = recv_exact(client, 4)

                    if not header:
                        break

                    packet_size = struct.unpack("!I", header)[0]

                    if (
                        packet_size <= 0
                        or packet_size > MAX_PACKET_SIZE
                    ):
                        send_frame(
                            client,
                            {
                                "success": False,
                                "data": None,
                                "message": (
                                    "Kích thước gói tin "
                                    "không hợp lệ."
                                )
                            }
                        )
                        break

                    raw = recv_exact(client, packet_size)

                    if raw is None:
                        break

                    packet = json.loads(raw.decode("utf-8"))

                    if not isinstance(packet, dict):
                        send_frame(
                            client,
                            {
                                "success": False,
                                "data": None,
                                "message": "Packet không hợp lệ."
                            }
                        )
                        continue

                    # Server xử lý nghiệp vụ.
                    response = self.handler.handle(packet)

                    # Ghi tài khoản, vai trò và thao tác.
                    self.log_user_activity(
                        packet, response, address, packet_size
                    )

                    # Gửi kết quả về Client.
                    send_frame(client, response)

            except (
                ConnectionError,
                OSError,
                socket.timeout
            ) as exc:
                self.log(
                    f"[CLIENT ERROR] "
                    f"{address[0]}:{address[1]}: {exc}"
                )

            except Exception as exc:
                self.log(
                    f"[PACKET ERROR] "
                    f"{address[0]}:{address[1]}: {exc}"
                )

                try:
                    send_frame(
                        client,
                        {
                            "success": False,
                            "data": None,
                            "message": "Gói tin không hợp lệ."
                        }
                    )

                except OSError:
                    pass

    def stop(self):
        """Dừng Server."""
        self.running = False

        if self.server_socket:
            try:
                self.server_socket.close()
            except OSError:
                pass

            self.server_socket = None

        self.log("[SERVER] Server đã dừng.")


if __name__ == "__main__":
    DentalSocketServer().start()