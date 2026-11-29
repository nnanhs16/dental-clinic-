class ServiceController:
    """
    CONTROLLER:
    Điều phối dữ liệu và xử lý logic dịch vụ nha khoa.
    """

    def __init__(self, service_model):
        self.service_model = service_model

    # ==================================================
    # LẤY DANH SÁCH DỊCH VỤ
    # ==================================================

    def get_services(self, search=None, category=None):

        result = self.service_model.get_services(
            search=search,
            category=category
        )

        if not result or not result.get("success"):

            return {
                "success": False,
                "data": [],
                "message": (
                    result.get("message", "Không thể tải dịch vụ.")
                    if result
                    else "Không nhận được phản hồi từ Model."
                )
            }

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

    # ==================================================
    # TÌM KIẾM DỊCH VỤ
    # ==================================================

    def filter_services(self, services, keyword):

        if not isinstance(services, list):
            return []

        keyword = (
            str(keyword or "")
            .strip()
            .lower()
        )

        # Không nhập từ khóa -> trả về toàn bộ
        if not keyword:
            return services

        filtered_services = []

        for service in services:

            name = str(
                service.get("name", "")
            ).lower()

            category = str(
                service.get("category_display")
                or service.get("category", "")
            ).lower()

            description = str(
                service.get("description", "")
            ).lower()

            # Tìm theo tên, danh mục hoặc mô tả
            if (
                keyword in name
                or keyword in category
                or keyword in description
            ):
                filtered_services.append(service)

        return filtered_services