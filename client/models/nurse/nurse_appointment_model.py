
class NurseAppointmentModel:
    """Lấy lịch hẹn đủ điều kiện để Y tá tiếp nhận."""

    ALLOWED_APPOINTMENT_STATUSES = ("CONFIRMED", "CHECKED_IN")

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_appointments(self, date="", status=""):
        response = self.socket_service.get_nurse_appointments(
            date=date,
            status=status
        )

        if not isinstance(response, dict):
            return {
                "success": False,
                "message": "Phản hồi từ Server không hợp lệ.",
                "data": []
            }

        if not response.get("success"):
            return {
                "success": False,
                "message": response.get("message", "Không thể tải lịch hẹn."),
                "data": []
            }

        data = response.get("data", [])

        if isinstance(data, dict):
            data = data.get("appointments", data.get("results", []))

        if not isinstance(data, list):
            data = []

        # Kiểm tra bổ sung phía Client.
        data = [
            item for item in data
            if item.get("status") in self.ALLOWED_APPOINTMENT_STATUSES
        ]

        return {
            "success": True,
            "message": response.get("message", "Tải lịch hẹn thành công."),
            "data": data
        }
