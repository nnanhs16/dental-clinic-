
class DoctorController:
    """Controller: gọi Model và chuẩn hóa dữ liệu trả về cho View."""

    def __init__(self, doctor_model):
        self.doctor_model = doctor_model

    @staticmethod
    def _normalize(result):
        if not isinstance(result, dict):
            return {
                "success": False,
                "message": "Phản hồi server không hợp lệ.",
                "data": []
            }

        if not result.get("success"):
            return {
                "success": False,
                "message": result.get("message", "Yêu cầu thất bại."),
                "data": []
            }

        data = result.get("data", [])

        if isinstance(data, dict):
            data = data.get("results", data.get("items", []))

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "message": result.get("message", ""),
            "data": data
        }

    def get_appointments(self):
        return self._normalize(
            self.doctor_model.get_appointments()
        )

    def get_medical_records(self):
        return self._normalize(
            self.doctor_model.get_medical_records()
        )

    def get_services(self):
        return self._normalize(
            self.doctor_model.get_services()
        )

    def update_appointment_status(self, appointment_id, status):
        return self._normalize(
            self.doctor_model.update_appointment_status(
                appointment_id, status
            )
        )

    def create_medical_record(self, data):
        return self._normalize(
            self.doctor_model.create_medical_record(data)
        )

    def get_support_logs(self, appointment_id):
        return self._normalize(
            self.doctor_model.get_support_logs(appointment_id)
        )

    # ==========================================
    # LỊCH SỬ BỆNH ÁN CỦA BỆNH NHÂN
    # ==========================================
    def get_patient_medical_history(self, appointment_id):
        return self._normalize(
            self.doctor_model.get_patient_medical_history(
                appointment_id
            )
        )
    def update_medical_record(self, data):
        return self._normalize(
            self.doctor_model.update_medical_record(data)
        )