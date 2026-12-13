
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
                "message": result.get(
                    "message",
                    "Yêu cầu thất bại."
                ),
                "data": result.get("data", [])
            }

        data = result.get("data", [])

        if isinstance(data, dict):
            possible_keys = [
                "results",
                "items",
                "tasks",
                "appointments"
            ]

            for key in possible_keys:
                if key in data:
                    data = data[key]
                    break

        return {
            "success": True,
            "message": result.get("message", ""),
            "data": data
        }

    # ==============================
    # LẤY DANH SÁCH CÔNG VIỆC
    # ==============================

    def get_preparation_tasks(self):
        result = self.assistant_model.get_preparation_tasks()
        return self._normalize(result)

    # ==============================
    # CẬP NHẬT TRẠNG THÁI
    # ==============================

    def update_preparation_status(self, task_id, status, note=None):
        result = self.assistant_model.update_preparation_status(
            task_id,
            status,
            note
        )
        return self._normalize(result)

    # ==============================
    # LẤY LỊCH HẸN ĐƯỢC PHÂN CÔNG
    # ==============================

    def get_assigned_appointments(self):
        result = self.assistant_model.get_assigned_appointments()
        return self._normalize(result)

    # ==============================
    # GHI NHẬN HỖ TRỢ BÁC SĨ
    # ==============================

    def create_support_log(
        self,
        appointment_id,
        support_type,
        content
    ):
        result = self.assistant_model.create_support_log(
            appointment_id,
            support_type,
            content
        )

        return self._normalize(result)
    def get_support_history(self):
        result = self.assistant_model.get_support_history()
        return self._normalize(result)