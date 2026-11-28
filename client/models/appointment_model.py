class AppointmentModel:
    """
    MODEL:
    Quản lý dữ liệu liên quan đến lịch khám.
    Giao tiếp với APIService để lấy và gửi dữ liệu.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    def get_doctors(self):
        return self.api_service.get_doctors()

    def get_services(self):
        return self.api_service.get_services()

    def create_appointment(self, booking_data):
        return self.api_service.create_appointment(
            booking_data
        )