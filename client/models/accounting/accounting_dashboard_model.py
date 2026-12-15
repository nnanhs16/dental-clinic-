class AccountingDashboardModel:
    """Model lấy dữ liệu tổng quan kế toán thông qua TCP Socket."""

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_dashboard(self, from_date, to_date):
        if self.socket_service is None:
            return {
                "success": False,
                "data": None,
                "message": "Chưa khởi tạo Socket Service."
            }

        if not hasattr(self.socket_service, "get_accounting_dashboard"):
            return {
                "success": False,
                "data": None,
                "message": "Socket Service chưa có hàm lấy dữ liệu kế toán."
            }

        return self.socket_service.get_accounting_dashboard(
            from_date=from_date,
            to_date=to_date
        )