"""Controller chuẩn hóa dữ liệu và phân quyền UI cho phân hệ MOD-07, MOD-08, MOD-09."""


class ManagementController:
    EXECUTIVE_ROLES = {"CLINIC_OWNER", "CLINIC_MANAGER", "SYSTEM_ADMIN"}
    OWNER_ROLES = {"CLINIC_OWNER", "SYSTEM_ADMIN"}

    def __init__(self, management_model, user_data=None):
        self.model = management_model
        self.user_data = user_data or {}

    @property
    def role(self):
        return str(self.user_data.get("role") or "").strip().upper()

    def is_owner(self):
        return self.role in self.OWNER_ROLES

    def is_executive(self):
        return self.role in self.EXECUTIVE_ROLES

    @staticmethod
    def _normalize(result, default_data=None):
        if default_data is None:
            default_data = []
        if not isinstance(result, dict):
            return {
                "success": False,
                "message": "Phản hồi server không hợp lệ.",
                "data": default_data,
            }
        if not result.get("success"):
            return {
                "success": False,
                "message": result.get("message", "Yêu cầu thất bại."),
                "data": result.get("data", default_data),
            }
        data = result.get("data")
        if data is None:
            data = default_data
        return {
            "success": True,
            "message": result.get("message", ""),
            "data": data,
        }

    def get_dashboard_overview(self, filters=None):
        return self._normalize(self.model.get_dashboard_overview(filters), default_data={})

    def get_owner_permissions(self):
        return self._normalize(self.model.get_owner_permissions(), default_data={"employees": []})

    def assign_owner_role(self, employee_id, role):
        return self._normalize(self.model.assign_owner_role(employee_id, role), default_data={})

    def save_owner_permissions(self, user_id, permissions):
        return self._normalize(self.model.save_owner_permissions(user_id, permissions), default_data={})

    def get_employees(self, filters=None):
        return self._normalize(self.model.get_employees(filters), default_data=[])

    def create_employee(self, data):
        return self._normalize(self.model.create_employee(data), default_data={})

    def update_employee(self, data):
        return self._normalize(self.model.update_employee(data), default_data={})

    def delete_employee(self, employee_id):
        return self._normalize(self.model.delete_employee(employee_id), default_data={})

    def get_work_schedules(self, filters=None):
        return self._normalize(self.model.get_work_schedules(filters), default_data=[])

    def create_work_schedule(self, data):
        return self._normalize(self.model.create_work_schedule(data), default_data={})

    def update_work_schedule(self, data):
        return self._normalize(self.model.update_work_schedule(data), default_data={})

    def delete_work_schedule(self, schedule_id):
        return self._normalize(self.model.delete_work_schedule(schedule_id), default_data={})

    def get_services(self, filters=None):
        return self._normalize(self.model.get_services(filters), default_data=[])

    def create_service(self, data):
        return self._normalize(self.model.create_service(data), default_data={})

    def update_service(self, data):
        return self._normalize(self.model.update_service(data), default_data={})

    def toggle_service_status(self, service_id, is_active=None):
        return self._normalize(self.model.toggle_service_status(service_id, is_active), default_data={})

    def get_operations_overview(self):
        return self._normalize(self.model.get_operations_overview(), default_data={})

    def get_tasks(self, filters=None):
        return self._normalize(self.model.get_tasks(filters), default_data=[])

    def create_task(self, data):
        return self._normalize(self.model.create_task(data), default_data={})

    def update_task(self, data):
        return self._normalize(self.model.update_task(data), default_data={})

    def delete_task(self, task_id):
        return self._normalize(self.model.delete_task(task_id), default_data={})

    def get_supplies(self, filters=None):
        return self._normalize(self.model.get_supplies(filters), default_data=[])

    def create_supply(self, data):
        return self._normalize(self.model.create_supply(data), default_data={})

    def update_supply(self, data):
        return self._normalize(self.model.update_supply(data), default_data={})

    def adjust_supply_stock(self, supply_id, delta, note=""):
        return self._normalize(self.model.adjust_supply_stock(supply_id, delta, note), default_data={})

    def get_purchase_requests(self, filters=None):
        return self._normalize(self.model.get_purchase_requests(filters), default_data=[])

    def create_purchase_request(self, data):
        return self._normalize(self.model.create_purchase_request(data), default_data={})

    def review_purchase_request(self, request_id, status, review_note=""):
        return self._normalize(self.model.review_purchase_request(request_id, status, review_note), default_data={})

    def get_assistant_equipment_reports(self):
        return self._normalize(self.model.get_assistant_equipment_reports(), default_data=[])

    def update_assistant_equipment_report(self, report_id, status, resolution_note=""):
        return self._normalize(
            self.model.update_assistant_equipment_report(report_id, status, resolution_note),
            default_data={},
        )

    def get_assistant_equipment_handovers(self):
        return self._normalize(
            self.model.get_assistant_equipment_handovers(),
            default_data=[],
        )

    def get_assistant_supply_reports(self):
        return self._normalize(self.model.get_assistant_supply_reports(), default_data=[])

    def update_assistant_supply_report(self, report_id, status, resolution_note=""):
        return self._normalize(
            self.model.update_assistant_supply_report(report_id, status, resolution_note),
            default_data={},
        )

    def get_hr_report(self):
        return self._normalize(self.model.get_hr_report(), default_data={})

    def get_executive_report(self, filters=None):
        return self._normalize(self.model.get_executive_report(filters), default_data={})

    def get_admin_records(self, filters=None):
        return self._normalize(self.model.get_admin_records(filters), default_data=[])

    def create_admin_record(self, data):
        return self._normalize(self.model.create_admin_record(data), default_data={})

    def update_admin_record(self, data):
        return self._normalize(self.model.update_admin_record(data), default_data={})

    def delete_admin_record(self, record_id):
        return self._normalize(self.model.delete_admin_record(record_id), default_data={})

    def get_announcements(self, filters=None):
        return self._normalize(self.model.get_announcements(filters), default_data=[])

    def create_announcement(self, data):
        return self._normalize(self.model.create_announcement(data), default_data={})

    def update_announcement(self, data):
        return self._normalize(self.model.update_announcement(data), default_data={})

    def delete_announcement(self, announcement_id):
        return self._normalize(self.model.delete_announcement(announcement_id), default_data={})
