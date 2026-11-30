class HistoryController:
    """
    CONTROLLER:
    Xử lý nghiệp vụ lịch hẹn và lịch sử khám.
    """

    def __init__(self, history_model):
        self.history_model = history_model

    # ==========================================
    # LẤY DANH SÁCH LỊCH HẸN
    # ==========================================

    def get_appointments(self):

        result = self.history_model.get_appointments()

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

    # ==========================================
    # LẤY LỊCH SỬ KHÁM
    # ==========================================

    def get_medical_records(self):

        result = self.history_model.get_medical_records()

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

    # ==========================================
    # ĐỔI LỊCH HẸN
    # ==========================================

    def reschedule_appointment(
        self,
        appointment_id,
        new_datetime
    ):

        if not appointment_id:
            return {
                "success": False,
                "message": "Không tìm thấy mã lịch hẹn."
            }

        if not new_datetime:
            return {
                "success": False,
                "message": "Vui lòng chọn ngày giờ mới."
            }

        return self.history_model.update_appointment(
            appointment_id,
            {
                "appointment_datetime": new_datetime
            }
        )

    # ==========================================
    # HỦY LỊCH HẸN
    # ==========================================

    def cancel_appointment(self, appointment_id):

        if not appointment_id:
            return {
                "success": False,
                "message": "Không tìm thấy mã lịch hẹn."
            }

        return self.history_model.cancel_appointment(
            appointment_id
        )