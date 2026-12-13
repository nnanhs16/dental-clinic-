
from datetime import date


class HistoryController:
    """
    CONTROLLER:
    Xử lý nghiệp vụ lịch hẹn và lịch sử khám.
    """

    def __init__(self, history_model):
        self.history_model = history_model

    @staticmethod
    def _normalize_list_result(result, error_message):
        if not isinstance(result, dict):
            return {
                "success": False,
                "data": [],
                "message": error_message
            }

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

    # ==========================================
    # LẤY DANH SÁCH LỊCH HẸN
    # ==========================================

    def get_appointments(self):
        result = self.history_model.get_appointments()

        return self._normalize_list_result(
            result,
            "Dữ liệu lịch hẹn không hợp lệ."
        )

    # ==========================================
    # LẤY LỊCH SỬ KHÁM
    # ==========================================

    def get_medical_records(self):
        result = self.history_model.get_medical_records()

        return self._normalize_list_result(
            result,
            "Dữ liệu hồ sơ khám không hợp lệ."
        )

    # ==========================================
    # LẤY CHI TIẾT HỒ SƠ KHÁM
    # ==========================================

    def get_medical_record_detail(self, record_id):
        if not record_id:
            return {
                "success": False,
                "message": "Không tìm thấy mã hồ sơ khám."
            }

        result = self.history_model.get_medical_record_detail(
            record_id
        )

        if not isinstance(result, dict):
            return {
                "success": False,
                "message": "Phản hồi từ Server không hợp lệ."
            }

        if not result.get("success"):
            return result

        data = result.get("data")

        # Một số phản hồi có thể bọc dữ liệu trong key result.
        if isinstance(data, dict) and isinstance(data.get("result"), dict):
            data = data["result"]

        if isinstance(data, dict) and isinstance(data.get("record"), dict):
            data = data["record"]

        if not isinstance(data, dict):
            return {
                "success": False,
                "message": "Không tìm thấy thông tin chi tiết hồ sơ khám."
            }

        return {
            "success": True,
            "data": data,
            "message": result.get("message", "")
        }

    # ==========================================
    # ĐỔI LỊCH HẸN
    # ==========================================

    def reschedule_appointment(self, appointment_id, new_datetime):
        if not appointment_id:
            return {
                "success": False,
                "message": "Không tìm thấy mã lịch hẹn."
            }

        if not new_datetime:
            return {
                "success": False,
                "message": "Vui lòng chọn ngày giờ mới."
            }

        try:
            date.fromisoformat(new_datetime[:10])
        except (ValueError, TypeError):
            return {
                "success": False,
                "message": "Ngày giờ mới không hợp lệ."
            }

        return self.history_model.update_appointment(
            appointment_id,
            {
                "appointment_datetime": new_datetime
            }
        )

    # ==========================================
    # HỦY LỊCH HẸN
    # ==========================================

    def cancel_appointment(self, appointment_id):
        if not appointment_id:
            return {
                "success": False,
                "message": "Không tìm thấy mã lịch hẹn."
            }

        return self.history_model.cancel_appointment(
            appointment_id
        )
