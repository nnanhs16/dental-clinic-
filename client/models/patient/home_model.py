class HomeModel:
    """
    MODEL:
    Lấy dữ liệu tổng quan trang chủ bệnh nhân.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_appointments(self):
        return self.socket_service.get_appointments()

    def get_medical_records(self):
        return self.socket_service.get_medical_records()

    def get_services(self):
        return self.socket_service.get_services()