from datetime import datetime
from zoneinfo import ZoneInfo


class AppointmentController:
    """
    CONTROLLER:
    Điều phối nghiệp vụ đặt lịch khám.
    """

    def __init__(self, appointment_model):
        self.appointment_model = appointment_model

    # =====================================================
    # LẤY DANH SÁCH BÁC SĨ
    # =====================================================

    def get_doctors(self):
        result = self.appointment_model.get_doctors()

        if not result.get("success"):
            return result

        data = result.get("data", [])

        if isinstance(data, dict):
            data = data.get("results", [])

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "data": data,
            "message": result.get("message", "")
        }

    # =====================================================
    # LẤY DANH SÁCH DỊCH VỤ
    # =====================================================

    def get_services(self):
        result = self.appointment_model.get_services()

        if not result.get("success"):
            return result

        data = result.get("data", [])

        if isinstance(data, dict):
            data = data.get("results", [])

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "data": data,
            "message": result.get("message", "")
        }

    # =====================================================
    # KIỂM TRA DỮ LIỆU ĐẶT LỊCH
    # =====================================================

    def validate_booking(self, booking_data):

        doctor_id = booking_data.get("doctor")
        service_name = booking_data.get("service_name")
        reason = booking_data.get("reason", "").strip()
        appointment_datetime = booking_data.get(
            "appointment_datetime"
        )

        if not doctor_id:
            return {
                "success": False,
                "message": "Vui lòng chọn bác sĩ."
            }

        if not service_name:
            return {
                "success": False,
                "message": "Vui lòng chọn dịch vụ khám."
            }

        if not reason:
            return {
                "success": False,
                "message": "Vui lòng nhập lý do khám."
            }

        if not appointment_datetime:
            return {
                "success": False,
                "message": "Vui lòng chọn ngày giờ khám."
            }

        try:
            selected_datetime = datetime.fromisoformat(
                appointment_datetime
            )

        except ValueError:
            return {
                "success": False,
                "message": "Ngày giờ khám không hợp lệ."
            }

        vietnam_timezone = ZoneInfo("Asia/Ho_Chi_Minh")
        now = datetime.now(vietnam_timezone)

        # Nếu datetime không có timezone thì gắn múi giờ Việt Nam
        if selected_datetime.tzinfo is None:
            selected_datetime = selected_datetime.replace(
                tzinfo=vietnam_timezone
            )

        if selected_datetime <= now:
            return {
                "success": False,
                "message": "Vui lòng chọn thời gian trong tương lai."
            }

        return {
            "success": True,
            "message": "Dữ liệu hợp lệ."
        }

    # =====================================================
    # TẠO LỊCH KHÁM
    # =====================================================

    def create_appointment(self, booking_data):

        validation_result = self.validate_booking(
            booking_data
        )

        if not validation_result.get("success"):
            return validation_result

        return self.appointment_model.create_appointment(
            booking_data
        )