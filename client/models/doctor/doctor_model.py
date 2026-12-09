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