class HomeController:
    """
    CONTROLLER:
    Xử lý dữ liệu thống kê trang chủ bệnh nhân.
    """

    def __init__(self, home_model):
        self.home_model = home_model

    # ==========================================
    # CHUẨN HÓA DỮ LIỆU
    # ==========================================

    def normalize_data(self, result):

        if not result.get("success"):
            return result

        data = result.get(
            "data",
            []
        )

        if isinstance(data, dict):
            data = data.get(
                "results",
                []
            )

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "data": data,
            "message": result.get(
                "message",
                ""
            )
        }

    # ==========================================
    # LỊCH HẸN
    # ==========================================

    def get_appointments(self):

        result = self.home_model.get_appointments()

        return self.normalize_data(
            result
        )

    # ==========================================
    # LỊCH SỬ KHÁM
    # ==========================================

    def get_medical_records(self):

        result = self.home_model.get_medical_records()

        return self.normalize_data(
            result
        )

    # ==========================================
    # DỊCH VỤ
    # ==========================================

    def get_services(self):

        result = self.home_model.get_services()

        return self.normalize_data(
            result
        )

    # ==========================================
    # THỐNG KÊ TRANG CHỦ
    # ==========================================

    def get_dashboard_statistics(self):

        appointments_result = self.get_appointments()

        records_result = self.get_medical_records()

        services_result = self.get_services()

        # Nếu một API lỗi thì vẫn cho trang chủ hiển thị
        appointments = (
            appointments_result.get("data", [])
            if appointments_result.get("success")
            else []
        )

        medical_records = (
            records_result.get("data", [])
            if records_result.get("success")
            else []
        )

        services = (
            services_result.get("data", [])
            if services_result.get("success")
            else []
        )

        # Lịch hẹn chưa bị hủy
        upcoming_appointments = []

        for appointment in appointments:

            status = appointment.get(
                "status",
                ""
            )

            if status not in [
                "CANCELLED",
                "COMPLETED",
            ]:

                upcoming_appointments.append(
                    appointment
                )

        # Chỉ tính dịch vụ đang hoạt động
        active_services = []

        for service in services:

            if service.get(
                "is_active",
                True
            ):
                active_services.append(
                    service
                )

        return {
            "success": True,
            "data": {
                "upcoming_appointments": len(
                    upcoming_appointments
                ),
                "medical_records": len(
                    medical_records
                ),
                "services": len(
                    active_services
                ),
            }
        }