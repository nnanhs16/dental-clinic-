
class AppointmentModel:
    """
    Model quản lý lịch hẹn dành cho Lễ tân.
    Mọi thao tác dữ liệu đều thông qua SocketService.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_dashboard_summary(self, date=""):
        try:
            response = self.socket_service.get_reception_dashboard(
                date=date
            )

            if not isinstance(response, dict):
                return {
                    "success": False,
                    "message": "Phản hồi từ Server không hợp lệ.",
                    "data": {}
                }

            if not response.get("success", False):
                return {
                    "success": False,
                    "message": response.get(
                        "message",
                        "Không thể tải thống kê tổng quan."
                    ),
                    "data": {}
                }

            data = response.get("data") or {}

            return {
                "success": True,
                "message": response.get("message", ""),
                "data": data
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tải thống kê: {error}",
                "data": {}
            }
    def get_appointments(self, date="", status="", doctor_id=None):
        try:
            response = self.socket_service.get_reception_appointments(
                date=date,
                status=status,
                doctor_id=doctor_id
            )

            if not isinstance(response, dict):
                return {
                    "success": False,
                    "message": "Phản hồi từ máy chủ không hợp lệ.",
                    "data": []
                }

            if not response.get("success", False):
                return {
                    "success": False,
                    "message": response.get(
                        "message",
                        "Không thể tải danh sách lịch hẹn."
                    ),
                    "data": []
                }

            data = response.get("data", [])

            if isinstance(data, dict):
                data = data.get(
                    "appointments",
                    data.get("results", [])
                )

            if not isinstance(data, list):
                data = []

            return {
                "success": True,
                "message": response.get(
                    "message",
                    f"Tìm thấy {len(data)} lịch hẹn."
                ),
                "data": data
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tải lịch hẹn: {error}",
                "data": []
            }

    def update_appointment_status(self, appointment_id, status):
        if not appointment_id:
            return {
                "success": False,
                "message": "Vui lòng chọn lịch hẹn."
            }

        try:
            response = (
                self.socket_service.update_reception_appointment_status(
                    appointment_id,
                    status
                )
            )

            if not isinstance(response, dict):
                return {
                    "success": False,
                    "message": "Phản hồi từ máy chủ không hợp lệ."
                }

            return response

        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi cập nhật lịch hẹn: {error}"
            }
    def get_doctors(self):
        """Lấy danh sách bác sĩ từ action doctors hiện có."""
        try:
            response = self.socket_service.get_doctors()
            if not isinstance(response, dict) or not response.get("success", False):
                return {
                    "success": False,
                    "message": (response or {}).get("message", "Không tải được danh sách bác sĩ."),
                    "data": [],
                }
            data = response.get("data") or []
            if isinstance(data, dict):
                data = data.get("doctors", data.get("results", []))
            return {
                "success": True,
                "message": response.get("message", ""),
                "data": data if isinstance(data, list) else [],
            }
        except Exception as error:
            return {"success": False, "message": f"Lỗi tải bác sĩ: {error}", "data": []}


    # =========================
    # TẠO LỊCH HẸN CHO BỆNH NHÂN (LỄ TÂN)
    # =========================
    def search_patients(self, keyword=""):
        try:
            response = self.socket_service.search_reception_patients(keyword=keyword)
            if not isinstance(response, dict) or not response.get("success"):
                return {"success": False, "message": (response or {}).get("message", "Không tìm được bệnh nhân."), "data": []}
            data = response.get("data") or []
            if isinstance(data, dict):
                data = data.get("patients", data.get("results", []))
            return {"success": True, "message": response.get("message", ""), "data": data if isinstance(data, list) else []}
        except Exception as error:
            return {"success": False, "message": f"Lỗi tìm bệnh nhân: {error}", "data": []}

    def create_reception_appointment(self, data):
        try:
            response = self.socket_service._call("reception_create_appointment", data)
            return response if isinstance(response, dict) else {"success": False, "message": "Phản hồi Server không hợp lệ."}
        except Exception as error:
            return {"success": False, "message": f"Lỗi tạo lịch hẹn: {error}"}
