class NurseController:
    """Controller MOD-04: kiểm tra dữ liệu tiếp nhận."""

    def __init__(self, model):
        self.model = model

    def nurse_queue(self):
        return self.model.nurse_queue()

    def save_intake(self, appointment_id, data):
        if not appointment_id:
            return {
                "success": False,
                "message": "Vui lòng chọn bệnh nhân.",
                "data": None
            }

        if not str(data.get("initial_note", "")).strip():
            return {
                "success": False,
                "message": "Nhập thông tin ban đầu trước khi lưu.",
                "data": None
            }

        return self.model.save_intake(
            appointment_id,
            data
        )