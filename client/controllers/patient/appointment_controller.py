from datetime import datetime
from zoneinfo import ZoneInfo


class AppointmentController:
    """
    CONTROLLER:
    Điều phối nghiệp vụ đặt lịch khám.
    """

    def __init__(self, appointment_model):
        self.appointment_model = appointment_model

    # =====================================================
    # LẤY DANH SÁCH BÁC SĨ
    # =====================================================

    def get_doctors(self):
        result = self.appointment_model.get_doctors()

        if not result.get("success"):
            return result

        data = result.get("data", [])

        if isinstance(data, dict):
            data = data.get("results", [])

        if not isinstance(data, list):
            data = []

        # Nếu Server trả kết quả JOIN doctor_profiles + doctor_services
        # (mỗi dịch vụ là một dòng), gom lại thành một bác sĩ có services[].
        grouped = {}
        for row in data:
            if not isinstance(row, dict):
                continue

            doctor_id = row.get("id") or row.get("doctor_id")
            if doctor_id is None:
                grouped[id(row)] = dict(row)
                continue

            key = str(doctor_id)
            if key not in grouped:
                grouped[key] = dict(row)
                grouped[key]["services"] = []

            service_id = row.get("service_id")
            service_name = row.get("service_name")
            if service_id is not None or service_name:
                service_item = {
                    "id": service_id,
                    "name": service_name
                }
                if service_item not in grouped[key]["services"]:
                    grouped[key]["services"].append(service_item)

        data = list(grouped.values())

        return {
            "success": True,
            "data": data,
            "message": result.get("message", "")
        }

    # =====================================================
    # LẤY DANH SÁCH DỊCH VỤ
    # =====================================================

    def get_services(self):
        result = self.appointment_model.get_services()

        if not result.get("success"):
            return result

        data = result.get("data", [])

        if isinstance(data, dict):
            data = data.get("results", [])

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "data": data,
            "message": result.get("message", "")
        }

    @staticmethod
    def get_doctor_service_ids(doctor):
        """Chuẩn hóa ID/tên dịch vụ mà bác sĩ đảm nhiệm từ dữ liệu Server."""
        values = set()
        if not isinstance(doctor, dict):
            return values
        for key in ("services", "doctor_services", "service_ids", "services_ids",
                    "service_names", "supported_services"):
            raw = doctor.get(key)
            if isinstance(raw, dict):
                raw = [raw]
            if isinstance(raw, str):
                values.add(raw.strip().casefold())
            elif isinstance(raw, list):
                for item in raw:
                    if isinstance(item, dict):
                        for field in ("id", "service_id", "name", "service_name", "title"):
                            value = item.get(field)
                            if value is not None:
                                values.add(str(value).strip().casefold())
                    elif item is not None:
                        values.add(str(item).strip().casefold())
        for key in ("service_id", "service_name"):
            value = doctor.get(key)
            if value is not None:
                values.add(str(value).strip().casefold())
        return {value for value in values if value}

    @classmethod
    def filter_services_for_doctor(cls, doctor, services):
        """Chỉ trả dịch vụ có liên kết với bác sĩ; không fallback toàn bộ."""
        doctor_values = cls.get_doctor_service_ids(doctor)
        if not doctor_values:
            return []
        matched = []
        for service in services or []:
            if not isinstance(service, dict):
                continue
            service_values = {
                str(service.get(key)).strip().casefold()
                for key in ("id", "service_id", "name", "service_name", "title")
                if service.get(key) is not None
            }
            if doctor_values.intersection(service_values):
                matched.append(service)
        return matched

    # =====================================================
    # KIỂM TRA DỮ LIỆU ĐẶT LỊCH
    # =====================================================

    def validate_booking(self, booking_data):

        doctor_id = booking_data.get("doctor")
        service_name = booking_data.get("service_name")
        reason = booking_data.get("reason", "").strip()
        appointment_datetime = booking_data.get(
            "appointment_datetime"
        )

        if not doctor_id:
            return {
                "success": False,
                "message": "Vui lòng chọn bác sĩ."
            }

        if not service_name:
            return {
                "success": False,
                "message": "Vui lòng chọn dịch vụ khám."
            }

        if not reason:
            return {
                "success": False,
                "message": "Vui lòng nhập lý do khám."
            }

        if not appointment_datetime:
            return {
                "success": False,
                "message": "Vui lòng chọn ngày giờ khám."
            }

        try:
            selected_datetime = datetime.fromisoformat(
                appointment_datetime
            )

        except ValueError:
            return {
                "success": False,
                "message": "Ngày giờ khám không hợp lệ."
            }

        vietnam_timezone = ZoneInfo("Asia/Ho_Chi_Minh")
        now = datetime.now(vietnam_timezone)

        # Nếu datetime không có timezone thì gắn múi giờ Việt Nam
        if selected_datetime.tzinfo is None:
            selected_datetime = selected_datetime.replace(
                tzinfo=vietnam_timezone
            )

        if selected_datetime <= now:
            return {
                "success": False,
                "message": "Vui lòng chọn thời gian trong tương lai."
            }

        return {
            "success": True,
            "message": "Dữ liệu hợp lệ."
        }

    # =====================================================
    # TẠO LỊCH KHÁM
    # =====================================================

    def get_doctor_busy_slots(self, doctor_id, selected_date):
        if not doctor_id or not selected_date:
            return {"success": False, "message": "Vui lòng chọn bác sĩ và ngày cần kiểm tra.", "data": []}
        try:
            return self.appointment_model.get_doctor_busy_slots(doctor_id, selected_date)
        except Exception as exc:
            return {"success": False, "message": str(exc), "data": []}

    def create_appointment(self, booking_data):

        validation_result = self.validate_booking(
            booking_data
        )

        if not validation_result.get("success"):
            return validation_result

        return self.appointment_model.create_appointment(
            booking_data
        )