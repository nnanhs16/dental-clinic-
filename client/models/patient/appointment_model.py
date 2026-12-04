class AppointmentModel:
    """
    MODEL:
    Quản lý dữ liệu liên quan đến lịch khám.
    Giao tiếp với SocketService để lấy và gửi dữ liệu.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_doctors(self):
        return self.socket_service.get_doctors()

    def get_services(self):
        return self.socket_service.get_services()

    def create_appointment(self, booking_data):
        return self.socket_service.create_appointment(booking_data)