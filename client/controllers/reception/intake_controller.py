class IntakeController:
    ALLOWED_PREPARATION = {"NOT_STARTED", "IN_PROGRESS", "COMPLETED"}

    def __init__(self, intake_model):
        self.intake_model = intake_model

    def check_in(self, appointment_id, temperature="", blood_pressure="", vital_note=""):
        if not appointment_id:
            return {"success": False, "message": "Vui lòng chọn lịch hẹn."}
        return self.intake_model.check_in(
            appointment_id, temperature.strip(), blood_pressure.strip(), vital_note.strip()
        )

    def get_intake(self, appointment_id):
        if not appointment_id:
            return {"success": False, "message": "Thiếu mã lịch hẹn.", "data": None}
        return self.intake_model.get_intake(appointment_id)

    def update_intake(self, appointment_id, preparation_status, temperature="", blood_pressure="", vital_note=""):
        if preparation_status not in self.ALLOWED_PREPARATION:
            return {"success": False, "message": "Trạng thái chuẩn bị không hợp lệ."}
        return self.intake_model.update_intake(
            appointment_id, preparation_status, temperature.strip(), blood_pressure.strip(), vital_note.strip()
        )
