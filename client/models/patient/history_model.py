class HistoryModel:
    """
    MODEL:
    Quản lý dữ liệu lịch hẹn và hồ sơ khám
    của bệnh nhân.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    def get_appointments(self):
        return self.api_service.get_appointments()

    def get_medical_records(self):
        return self.api_service.get_medical_records()

    def update_appointment(
        self,
        appointment_id,
        data
    ):
        return self.api_service.update_appointment(
            appointment_id,
            data
        )

    def cancel_appointment(
        self,
        appointment_id
    ):
        return self.api_service.cancel_appointment(
            appointment_id
        )