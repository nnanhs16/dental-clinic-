class HomeModel:
    """
    MODEL:
    Lấy dữ liệu tổng quan trang chủ bệnh nhân.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    def get_appointments(self):
        return self.api_service.get_appointments()

    def get_medical_records(self):
        return self.api_service.get_medical_records()

    def get_services(self):
        return self.api_service.get_services()