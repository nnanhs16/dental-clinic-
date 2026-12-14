
class AssistantController:
    def __init__(self, assistant_model):
        self.assistant_model = assistant_model

    @staticmethod
    def _normalize(result):
        if not isinstance(result, dict):
            return {
                "success": False,
                "message": "Phản hồi server không hợp lệ.",
                "data": []
            }

        if not result.get("success"):
            return {
                "success": False,
                "message": result.get("message", "Yêu cầu thất bại."),
                "data": result.get("data", [])
            }

        data = result.get("data", [])

        if isinstance(data, dict):
            for key in [
                "results", "items", "tasks", "appointments",
                "reports", "handovers"
            ]:
                if key in data:
                    data = data[key]
                    break

        return {
            "success": True,
            "message": result.get("message", ""),
            "data": data
        }

    def get_preparation_tasks(self):
        return self._normalize(
            self.assistant_model.get_preparation_tasks()
        )

    def update_preparation_status(self, task_id, status, note=None):
        return self._normalize(
            self.assistant_model.update_preparation_status(
                task_id, status, note
            )
        )

    def get_assigned_appointments(self):
        return self._normalize(
            self.assistant_model.get_assigned_appointments()
        )

    def create_support_log(self, appointment_id, support_type, content):
        return self._normalize(
            self.assistant_model.create_support_log(
                appointment_id, support_type, content
            )
        )

    def get_support_history(self):
        return self._normalize(
            self.assistant_model.get_support_history()
        )

    # Báo cáo dụng cụ
    def get_equipment_reports(self):
        return self._normalize(
            self.assistant_model.get_equipment_reports()
        )

    def create_equipment_report(self, data):
        return self._normalize(
            self.assistant_model.create_equipment_report(data)
        )

    # Bàn giao dụng cụ
    def get_equipment_handovers(self):
        return self._normalize(
            self.assistant_model.get_equipment_handovers()
        )

    def create_equipment_handover(self, data):
        return self._normalize(
            self.assistant_model.create_equipment_handover(data)
        )

    def confirm_equipment_handover(self, handover_id):
        return self._normalize(
            self.assistant_model.confirm_equipment_handover(handover_id)
        )

    # Báo cáo vật tư
    def get_supply_reports(self):
        return self._normalize(
            self.assistant_model.get_supply_reports()
        )

    def create_supply_report(self, data):
        return self._normalize(
            self.assistant_model.create_supply_report(data)
        )
