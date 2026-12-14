
class PreparationModel:
    """Xử lý thông tin tiếp nhận và chuẩn bị khám."""

    ALLOWED_STATUSES = (
        "NOT_STARTED",
        "IN_PROGRESS",
        "COMPLETED"
    )

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_intake(self, appointment_id):
        return self.socket_service.get_nurse_intake(
            appointment_id
        )

    def save_intake(self, appointment_id, temperature,
                    blood_pressure, initial_note):

        payload = {
            "appointment_id": appointment_id,
            "temperature": temperature,
            "blood_pressure": blood_pressure,
            "initial_note": initial_note
        }

        return self.socket_service.save_nurse_intake(payload)

    def update_status(self, appointment_id, status):
        if status not in self.ALLOWED_STATUSES:
            return {
                "success": False,
                "message": "Trạng thái chuẩn bị không hợp lệ."
            }

        return self.socket_service.update_nurse_preparation_status(
            appointment_id,
            status
        )
