
class AssistantModel:
    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_preparation_tasks(self):
        return self.socket_service.get_assistant_preparation_tasks()

    def update_preparation_status(self, task_id, status, note=None):
        return self.socket_service.update_assistant_preparation_status(
            task_id, status, note
        )

    def get_assigned_appointments(self):
        return self.socket_service.get_assistant_appointments()

    def create_support_log(self, appointment_id, support_type, content):
        return self.socket_service.create_assistant_support_log(
            appointment_id, support_type, content
        )

    def get_support_history(self):
        return self.socket_service.get_assistant_support_history()

    # Báo cáo dụng cụ thiếu / hư hỏng
    def get_equipment_reports(self):
        return self.socket_service.get_assistant_equipment_reports()

    def create_equipment_report(self, data):
        return self.socket_service.create_assistant_equipment_report(data)

    # Bàn giao dụng cụ
    def get_equipment_handovers(self):
        return self.socket_service.get_assistant_equipment_handovers()

    def create_equipment_handover(self, data):
        return self.socket_service.create_assistant_equipment_handover(data)

    def confirm_equipment_handover(self, handover_id):
        return self.socket_service.confirm_assistant_equipment_handover(
            handover_id
        )

    # Báo cáo vật tư y tế
    def get_supply_reports(self):
        return self.socket_service.get_assistant_supply_reports()

    def create_supply_report(self, data):
        return self.socket_service.create_assistant_supply_report(data)
