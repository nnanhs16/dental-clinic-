
class DoctorModel:
    """Model truy cập dữ liệu dành riêng cho bác sĩ."""

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_appointments(self):
        return self.socket_service.get_doctor_appointments()

    def update_appointment_status(self, appointment_id, status):
        return self.socket_service.update_doctor_appointment_status(
            appointment_id,
            status
        )

    def get_medical_records(self):
        return self.socket_service.get_doctor_medical_records()

    def create_medical_record(self, data):
        return self.socket_service.create_doctor_medical_record(data)

    def get_services(self):
        return self.socket_service.get_services()

    def get_support_logs(self, appointment_id):
        return self.socket_service.get_doctor_support_logs(
            appointment_id
        )

    # ==========================================
    # LỊCH SỬ BỆNH ÁN BỆNH NHÂN
    # ==========================================
    def get_patient_medical_history(self, appointment_id):
        return self.socket_service.get_doctor_patient_medical_history(
            appointment_id
        )
    def update_medical_record(self, data):
        return self.socket_service.update_doctor_medical_record(data)
