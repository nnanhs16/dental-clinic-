from datetime import datetime, timezone


class HomeController:
    """
    CONTROLLER:
    Xử lý dữ liệu thống kê trang chủ bệnh nhân.
    """

    def __init__(self, home_model):
        self.home_model = home_model

    # ==========================================
    # CHUẨN HÓA DỮ LIỆU API
    # ==========================================

    def normalize_data(self, result):

        if not result.get("success"):
            return result

        data = result.get("data", [])

        # API có thể trả về dạng phân trang
        if isinstance(data, dict):
            data = data.get("results", [])

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "data": data,
            "message": result.get("message", "")
        }

    # ==========================================
    # LỊCH HẸN
    # ==========================================

    def get_appointments(self):

        result = self.home_model.get_appointments()

        return self.normalize_data(result)

    # ==========================================
    # LỊCH SỬ KHÁM
    # ==========================================

    def get_medical_records(self):

        result = self.home_model.get_medical_records()

        return self.normalize_data(result)

    # ==========================================
    # DỊCH VỤ
    # ==========================================

    def get_services(self):

        result = self.home_model.get_services()

        return self.normalize_data(result)

    # ==========================================
    # KIỂM TRA LỊCH HẸN SẮP TỚI
    # ==========================================

    def is_upcoming_appointment(self, appointment):

        status = appointment.get("status")

        # Chỉ tính lịch chưa hủy và chưa hoàn thành
        valid_statuses = [
            "PENDING",
            "CONFIRMED"
        ]

        if status not in valid_statuses:
            return False

        appointment_datetime = appointment.get(
            "appointment_datetime"
        )

        if not appointment_datetime:
            return False

        try:

            # Chuyển chuỗi ISO thành datetime
            appointment_datetime = datetime.fromisoformat(
                appointment_datetime.replace("Z", "+00:00")
            )

            # Nếu datetime không có timezone
            if appointment_datetime.tzinfo is None:
                appointment_datetime = appointment_datetime.replace(
                    tzinfo=timezone.utc
                )

            current_datetime = datetime.now(timezone.utc)

            return appointment_datetime > current_datetime

        except (ValueError, TypeError):

            return False

    # ==========================================
    # THỐNG KÊ TRANG CHỦ
    # ==========================================

    def get_dashboard_statistics(self):

        appointments_result = self.get_appointments()

        records_result = self.get_medical_records()

        services_result = self.get_services()

        # ======================================
        # KIỂM TRA LỖI API
        # ======================================

        errors = []

        if not appointments_result.get("success"):
            errors.append(
                appointments_result.get(
                    "message",
                    "Không thể tải lịch hẹn."
                )
            )

        if not records_result.get("success"):
            errors.append(
                records_result.get(
                    "message",
                    "Không thể tải lịch sử khám."
                )
            )

        if not services_result.get("success"):
            errors.append(
                services_result.get(
                    "message",
                    "Không thể tải dịch vụ."
                )
            )

        # Nếu cả 3 API đều lỗi
        if (
            not appointments_result.get("success")
            and not records_result.get("success")
            and not services_result.get("success")
        ):

            return {
                "success": False,
                "data": None,
                "message": "Không thể tải dữ liệu trang chủ."
            }

        # ======================================
        # LẤY DỮ LIỆU
        # ======================================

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

        # ======================================
        # ĐẾM LỊCH HẸN SẮP TỚI
        # ======================================

        upcoming_appointments = [
            appointment
            for appointment in appointments
            if self.is_upcoming_appointment(appointment)
        ]

        # ======================================
        # ĐẾM DỊCH VỤ ĐANG HOẠT ĐỘNG
        # ======================================

        active_services = [
            service
            for service in services
            if service.get("is_active", True)
        ]

        # ======================================
        # KẾT QUẢ
        # ======================================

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
                )
            },
            "message": (
                " ".join(errors)
                if errors
                else "Tải dữ liệu thành công."
            )
        }