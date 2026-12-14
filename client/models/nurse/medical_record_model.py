
class NurseMedicalRecordModel:
    """Lấy hồ sơ khám và chỉ định bác sĩ cho y tá."""

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def _normalize_response(self, response):
        if not isinstance(response, dict):
            return {
                "success": False,
                "message": "Phản hồi từ Server không hợp lệ.",
                "data": {}
            }

        if not response.get("success"):
            return {
                "success": False,
                "message": response.get(
                    "message", "Không thể tải dữ liệu."
                ),
                "data": {}
            }

        data = response.get("data") or {}

        if isinstance(data, list):
            data = data[0] if data else {}

        if not isinstance(data, dict):
            data = {}

        return {
            "success": True,
            "message": response.get("message", "Tải dữ liệu thành công."),
            "data": data
        }

    def get_medical_record(self, appointment_id):
        response = self.socket_service.get_nurse_medical_record(
            appointment_id
        )
        return self._normalize_response(response)

    def get_doctor_instructions(self, appointment_id):
        response = self.socket_service.get_nurse_doctor_instructions(
            appointment_id
        )
        return self._normalize_response(response)
