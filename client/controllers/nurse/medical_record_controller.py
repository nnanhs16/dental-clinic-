
class NurseMedicalRecordController:

    def __init__(self, medical_record_model):
        self.medical_record_model = medical_record_model

    def get_medical_record(self, appointment_id):
        if not appointment_id:
            return {
                "success": False,
                "message": "Vui lòng chọn lịch hẹn.",
                "data": {}
            }

        try:
            return self.medical_record_model.get_medical_record(
                appointment_id
            )
        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tải hồ sơ khám: {error}",
                "data": {}
            }

    def get_doctor_instructions(self, appointment_id):
        if not appointment_id:
            return {
                "success": False,
                "message": "Vui lòng chọn lịch hẹn.",
                "data": {}
            }

        try:
            return self.medical_record_model.get_doctor_instructions(
                appointment_id
            )
        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tải chỉ định bác sĩ: {error}",
                "data": {}
            }
