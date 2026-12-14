
class PreparationController:

    STATUS_OPTIONS = {
        "NOT_STARTED",
        "IN_PROGRESS",
        "COMPLETED"
    }

    def __init__(self, appointment_model, preparation_model):
        self.appointment_model = appointment_model
        self.preparation_model = preparation_model

    def get_appointments(self, date="", status=""):
        try:
            return self.appointment_model.get_appointments(
                date=date,
                status=status
            )
        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tải lịch hẹn: {error}",
                "data": []
            }

    def get_intake(self, appointment_id):
        if not appointment_id:
            return {
                "success": False,
                "message": "Vui lòng chọn lịch hẹn.",
                "data": None
            }

        try:
            return self.preparation_model.get_intake(
                appointment_id
            )
        except Exception as error:
            return {
                "success": False,
                "message": str(error),
                "data": None
            }

    def save_intake(
        self,
        appointment_id,
        temperature,
        blood_pressure,
        initial_note
    ):
        if not appointment_id:
            return {
                "success": False,
                "message": "Thiếu mã lịch hẹn."
            }

        temperature = str(temperature or "").strip()
        blood_pressure = str(blood_pressure or "").strip()
        initial_note = str(initial_note or "").strip()

        if not temperature and not blood_pressure:
            return {
                "success": False,
                "message": "Vui lòng nhập ít nhất một chỉ số sinh hiệu."
            }

        if not initial_note:
            return {
                "success": False,
                "message": "Vui lòng nhập ghi chú ban đầu."
            }

        try:
            return self.preparation_model.save_intake(
                appointment_id,
                temperature,
                blood_pressure,
                initial_note
            )
        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi lưu thông tin: {error}"
            }

    def update_status(self, appointment_id, status):
        if not appointment_id:
            return {
                "success": False,
                "message": "Thiếu mã lịch hẹn."
            }

        status = str(status or "").strip().upper()

        if status not in self.STATUS_OPTIONS:
            return {
                "success": False,
                "message": "Trạng thái chuẩn bị không hợp lệ."
            }

        try:
            return self.preparation_model.update_status(
                appointment_id,
                status
            )
        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi cập nhật trạng thái: {error}"
            }
