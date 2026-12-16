"""Model truy cập dữ liệu cho Chủ phòng khám, Quản lý và Hành chính - Nhân sự."""


class ManagementModel:
    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_dashboard_overview(self, filters=None):
        return self.socket_service.get_mgmt_dashboard_overview(filters)

    def get_owner_permissions(self):
        return self.socket_service.get_mgmt_owner_permissions()

    def assign_owner_role(self, employee_id, role):
        return self.socket_service.assign_mgmt_owner_role(employee_id, role)

    def save_owner_permissions(self, user_id, permissions):
        return self.socket_service.save_mgmt_owner_permissions(user_id, permissions)

    def get_employees(self, filters=None):
        return self.socket_service.get_mgmt_employees(filters)

    def create_employee(self, data):
        return self.socket_service.create_mgmt_employee(data)

    def update_employee(self, data):
        return self.socket_service.update_mgmt_employee(data)

    def delete_employee(self, employee_id):
        return self.socket_service.delete_mgmt_employee(employee_id)

    def get_work_schedules(self, filters=None):
        return self.socket_service.get_mgmt_work_schedules(filters)

    def create_work_schedule(self, data):
        return self.socket_service.create_mgmt_work_schedule(data)

    def update_work_schedule(self, data):
        return self.socket_service.update_mgmt_work_schedule(data)

    def delete_work_schedule(self, schedule_id):
        return self.socket_service.delete_mgmt_work_schedule(schedule_id)

    def get_services(self, filters=None):
        return self.socket_service.get_mgmt_services(filters)

    def create_service(self, data):
        return self.socket_service.create_mgmt_service(data)

    def update_service(self, data):
        return self.socket_service.update_mgmt_service(data)

    def toggle_service_status(self, service_id, is_active=None):
        return self.socket_service.toggle_mgmt_service_status(service_id, is_active)

    def get_operations_overview(self):
        return self.socket_service.get_mgmt_operations_overview()

    def get_tasks(self, filters=None):
        return self.socket_service.get_mgmt_tasks(filters)

    def create_task(self, data):
        return self.socket_service.create_mgmt_task(data)

    def update_task(self, data):
        return self.socket_service.update_mgmt_task(data)

    def delete_task(self, task_id):
        return self.socket_service.delete_mgmt_task(task_id)

    def get_supplies(self, filters=None):
        return self.socket_service.get_mgmt_supplies(filters)

    def create_supply(self, data):
        return self.socket_service.create_mgmt_supply(data)

    def update_supply(self, data):
        return self.socket_service.update_mgmt_supply(data)

    def adjust_supply_stock(self, supply_id, delta, note=""):
        return self.socket_service.adjust_mgmt_supply_stock(supply_id, delta, note)

    def get_purchase_requests(self, filters=None):
        return self.socket_service.get_mgmt_purchase_requests(filters)

    def create_purchase_request(self, data):
        return self.socket_service.create_mgmt_purchase_request(data)

    def review_purchase_request(self, request_id, status, review_note=""):
        return self.socket_service.review_mgmt_purchase_request(request_id, status, review_note)

    def get_assistant_equipment_reports(self):
        return self.socket_service.get_mgmt_assistant_equipment_reports()

    def update_assistant_equipment_report(self, report_id, status, resolution_note=""):
        return self.socket_service.update_mgmt_assistant_equipment_report(
            report_id, status, resolution_note
        )

    def get_assistant_equipment_handovers(self):
        return self.socket_service.get_mgmt_assistant_equipment_handovers()

    def get_assistant_supply_reports(self):
        return self.socket_service.get_mgmt_assistant_supply_reports()

    def update_assistant_supply_report(self, report_id, status, resolution_note=""):
        return self.socket_service.update_mgmt_assistant_supply_report(
            report_id, status, resolution_note
        )

    def get_hr_report(self):
        return self.socket_service.get_mgmt_hr_report()

    def get_executive_report(self, filters=None):
        return self.socket_service.get_mgmt_executive_report(filters)

    def get_admin_records(self, filters=None):
        return self.socket_service.get_mgmt_admin_records(filters)

    def create_admin_record(self, data):
        return self.socket_service.create_mgmt_admin_record(data)

    def update_admin_record(self, data):
        return self.socket_service.update_mgmt_admin_record(data)

    def delete_admin_record(self, record_id):
        return self.socket_service.delete_mgmt_admin_record(record_id)

    def get_announcements(self, filters=None):
        return self.socket_service.get_mgmt_announcements(filters)

    def create_announcement(self, data):
        return self.socket_service.create_mgmt_announcement(data)

    def update_announcement(self, data):
        return self.socket_service.update_mgmt_announcement(data)

    def delete_announcement(self, announcement_id):
        return self.socket_service.delete_mgmt_announcement(announcement_id)
