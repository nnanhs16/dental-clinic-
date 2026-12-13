
class AssistantModel:
    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_preparation_tasks(self):
        return self.socket_service.get_assistant_preparation_tasks()

    def update_preparation_status(self, task_id, status, note=None):
        return self.socket_service.update_assistant_preparation_status(
            task_id,
            status,
            note
        )

    def get_assigned_appointments(self):
        return self.socket_service.get_assistant_appointments()

    # ==============================
    # GHI NHẬN HỖ TRỢ BÁC SĨ
    # ==============================

    def create_support_log(
        self,
        appointment_id,
        support_type,
        content
    ):
        return self.socket_service.create_assistant_support_log(
            appointment_id,
            support_type,
            content
        )
    def get_support_history(self):
        return self.socket_service.get_assistant_support_history()