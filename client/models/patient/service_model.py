class ServiceModel:
    """
    MODEL:
    Quản lý dữ liệu dịch vụ nha khoa.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_services(self, search=None, category=None):
        return self.socket_service.get_services(
            search=search,
            category=category
        )