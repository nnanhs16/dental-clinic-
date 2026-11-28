class ServiceController:
    """
    CONTROLLER:
    Điều phối dữ liệu và nghiệp vụ dịch vụ nha khoa.
    """

    def __init__(self, service_model):
        self.service_model = service_model

    def get_services(self, search=None, category=None):

        result = self.service_model.get_services(
            search=search,
            category=category
        )

        if not result.get("success"):
            return result

        services = result.get("data", [])

        # Xử lý dữ liệu API phân trang
        if isinstance(services, dict):
            services = services.get("results", [])

        if not isinstance(services, list):
            services = []

        return {
            "success": True,
            "data": services,
            "message": result.get("message", "")
        }