
class HistoryModel:
    """
    MODEL:
    Quản lý dữ liệu lịch hẹn và hồ sơ khám
    của bệnh nhân.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_appointments(self):
        return self.socket_service.get_appointments()

    def get_medical_records(self):
        return self.socket_service.get_medical_records()

    def get_medical_record_detail(self, record_id):
        return self.socket_service.get_medical_record_detail(record_id)

    def update_appointment(self, appointment_id, data):
        return self.socket_service.update_appointment(
            appointment_id,
            data
        )

    def cancel_appointment(self, appointment_id):
        return self.socket_service.cancel_appointment(
            appointment_id
        )
