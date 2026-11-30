class ServiceModel:
    """
    MODEL:
    Quản lý dữ liệu dịch vụ nha khoa.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    def get_services(self, search=None, category=None):
        return self.api_service.get_services(
            search=search,
            category=category
        )