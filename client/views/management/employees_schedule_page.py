"""Quản lý nhân viên và lịch làm việc (MOD-08, MOD-09)."""

from datetime import date

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QTableWidget,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import (
    CONTRACT_STATUS_LABELS,
    EMPLOYMENT_TYPE_LABELS,
    MANAGEABLE_EMPLOYEE_ROLES,
    ROLE_LABELS,
    SCHEDULE_STATUS_LABELS,
    SHIFT_LABELS,
    format_currency,
    make_button,
    populate_table,
    selected_row_id,
    style_table,
)


class EmployeeFormDialog(QDialog):
    def __init__(self, employee=None, parent=None):
        super().__init__(parent)
        self.employee = employee
        self.setWindowTitle("Sửa hồ sơ nhân viên" if employee else "Thêm nhân viên mới")
        self.setMinimumWidth(460)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.username_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Để trống để tự sinh mã (VD: NV...)")
        self.fullname_input = QLineEdit()

        self.role_combo = QComboBox()
        for code in MANAGEABLE_EMPLOYEE_ROLES:
            label = ROLE_LABELS.get(code, code)
            self.role_combo.addItem(f"{label} ({code})", code)

        self.dept_input = QLineEdit()
        self.dept_input.setPlaceholderText("VD: Bác sĩ, Phụ tá, Quản lý, Hành chính - Nhân sự")
        self.position_input = QLineEdit()

        self.emp_type_combo = QComboBox()
        for code, label in EMPLOYMENT_TYPE_LABELS.items():
            self.emp_type_combo.addItem(label, code)

        self.status_combo = QComboBox()
        for code, label in CONTRACT_STATUS_LABELS.items():
            self.status_combo.addItem(label, code)

        self.hire_date_input = QLineEdit(date.today().isoformat())
        self.salary_input = QLineEdit("12000000")
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.address_input = QLineEdit()
        self.doc_note_input = QTextEdit()
        self.doc_note_input.setMaximumHeight(70)

        if not self.employee:
            form.addRow("Tên đăng nhập *:", self.username_input)
            form.addRow("Mật khẩu (>=8 ký tự) *:", self.password_input)
            form.addRow("Mã nhân viên:", self.code_input)
        else:
            self.username_input.setText(self.employee.get("username", ""))
            self.username_input.setEnabled(False)
            form.addRow("Tên đăng nhập:", self.username_input)

        form.addRow("Họ và tên *:", self.fullname_input)
        form.addRow("Vai trò *:", self.role_combo)
        form.addRow("Phòng ban *:", self.dept_input)
        form.addRow("Chức vụ *:", self.position_input)
        form.addRow("Loại hợp đồng:", self.emp_type_combo)
        form.addRow("Trạng thái:", self.status_combo)
        form.addRow("Ngày vào làm (YYYY-MM-DD):", self.hire_date_input)
        form.addRow("Lương cơ bản (VNĐ):", self.salary_input)
        form.addRow("Số điện thoại:", self.phone_input)
        form.addRow("Email:", self.email_input)
        form.addRow("Địa chỉ:", self.address_input)
        form.addRow("Ghi chú hồ sơ hành chính:", self.doc_note_input)

        if self.employee:
            self.fullname_input.setText(self.employee.get("full_name", ""))
            idx = self.role_combo.findData(self.employee.get("role"))
            if idx >= 0:
                self.role_combo.setCurrentIndex(idx)
            self.dept_input.setText(self.employee.get("department", ""))
            self.position_input.setText(self.employee.get("position_title", ""))
            idx = self.emp_type_combo.findData(self.employee.get("employment_type"))
            if idx >= 0:
                self.emp_type_combo.setCurrentIndex(idx)
            idx = self.status_combo.findData(self.employee.get("contract_status"))
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            self.hire_date_input.setText(str(self.employee.get("hire_date") or ""))
            self.salary_input.setText(str(int(float(self.employee.get("base_salary") or 0))))
            self.phone_input.setText(self.employee.get("phone_number") or "")
            self.email_input.setText(self.employee.get("email") or "")
            self.address_input.setText(self.employee.get("address") or "")
            self.doc_note_input.setPlainText(self.employee.get("admin_document_note") or "")

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        payload = {
            "full_name": self.fullname_input.text().strip(),
            "role": self.role_combo.currentData(),
            "department": self.dept_input.text().strip(),
            "position_title": self.position_input.text().strip(),
            "employment_type": self.emp_type_combo.currentData(),
            "contract_status": self.status_combo.currentData(),
            "hire_date": self.hire_date_input.text().strip() or None,
            "base_salary": self.salary_input.text().strip() or "0",
            "phone_number": self.phone_input.text().strip(),
            "email": self.email_input.text().strip(),
            "address": self.address_input.text().strip(),
            "admin_document_note": self.doc_note_input.toPlainText().strip(),
        }
        if self.employee:
            payload["employee_id"] = self.employee["id"]
        else:
            payload["username"] = self.username_input.text().strip()
            payload["password"] = self.password_input.text()
            payload["employee_code"] = self.code_input.text().strip()
        return payload


class ScheduleFormDialog(QDialog):
    def __init__(self, employees, schedule=None, parent=None):
        super().__init__(parent)
        self.employees = employees
        self.schedule = schedule
        self.setWindowTitle("Cập nhật lịch làm việc" if schedule else "Phân công lịch làm việc")
        self.setMinimumWidth(430)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.emp_combo = QComboBox()
        for emp in self.employees:
            self.emp_combo.addItem(
                f"{emp.get('employee_code', '')} - {emp.get('full_name', '')} ({emp.get('department', '')})",
                emp.get("id"),
            )

        self.date_input = QLineEdit(date.today().isoformat())
        self.shift_combo = QComboBox()
        for code, label in SHIFT_LABELS.items():
            self.shift_combo.addItem(label, code)

        self.start_input = QLineEdit("08:00")
        self.end_input = QLineEdit("12:00")
        self.room_input = QLineEdit()
        self.task_input = QLineEdit()
        self.status_combo = QComboBox()
        for code, label in SCHEDULE_STATUS_LABELS.items():
            self.status_combo.addItem(label, code)
        self.note_input = QTextEdit()
        self.note_input.setMaximumHeight(65)

        if self.schedule:
            idx = self.emp_combo.findData(self.schedule.get("employee_id"))
            if idx >= 0:
                self.emp_combo.setCurrentIndex(idx)
            self.emp_combo.setEnabled(False)
            self.date_input.setText(str(self.schedule.get("work_date") or ""))
            idx = self.shift_combo.findData(self.schedule.get("shift_name"))
            if idx >= 0:
                self.shift_combo.setCurrentIndex(idx)
            self.start_input.setText(self.schedule.get("start_time") or "")
            self.end_input.setText(self.schedule.get("end_time") or "")
            self.room_input.setText(self.schedule.get("room_or_area") or "")
            self.task_input.setText(self.schedule.get("assigned_task") or "")
            idx = self.status_combo.findData(self.schedule.get("status"))
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            self.note_input.setPlainText(self.schedule.get("note") or "")

        form.addRow("Nhân viên *:", self.emp_combo)
        form.addRow("Ngày làm việc (YYYY-MM-DD) *:", self.date_input)
        form.addRow("Ca làm việc *:", self.shift_combo)
        form.addRow("Giờ bắt đầu *:", self.start_input)
        form.addRow("Giờ kết thúc *:", self.end_input)
        form.addRow("Phòng / Khu vực:", self.room_input)
        form.addRow("Công việc phân công:", self.task_input)
        form.addRow("Trạng thái:", self.status_combo)
        form.addRow("Ghi chú:", self.note_input)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        payload = {
            "employee_id": self.emp_combo.currentData(),
            "work_date": self.date_input.text().strip(),
            "shift_name": self.shift_combo.currentData(),
            "start_time": self.start_input.text().strip(),
            "end_time": self.end_input.text().strip(),
            "room_or_area": self.room_input.text().strip(),
            "assigned_task": self.task_input.text().strip(),
            "status": self.status_combo.currentData(),
            "note": self.note_input.toPlainText().strip(),
        }
        if self.schedule:
            payload["schedule_id"] = self.schedule["id"]
        return payload


class EmployeesSchedulePage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Quản lý nhân viên & Lịch làm việc",
            "Quản lý hồ sơ nhân sự, hợp đồng, mức lương và phân công ca trực.",
            parent,
        )
        self.controller = controller
        self._employees_cache = []
        self._schedules_cache = []
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_employees_tab(), "Danh sách nhân viên")
        self.tabs.addTab(self._build_schedules_tab(), "Lịch làm việc & Phân công")
        self.add_content(self.tabs)

    def _build_employees_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        bar = QHBoxLayout()
        self.emp_search = QLineEdit()
        self.emp_search.setPlaceholderText("Tìm theo mã NV, họ tên, username...")
        self.emp_status_filter = QComboBox()
        self.emp_status_filter.addItem("Tất cả trạng thái", "")
        for code, label in CONTRACT_STATUS_LABELS.items():
            self.emp_status_filter.addItem(label, code)

        search_btn = make_button("Tìm kiếm", "secondary")
        add_btn = make_button("+ Thêm nhân viên", "primary")
        edit_btn = make_button("Sửa", "secondary")
        deactivate_btn = make_button("Nghỉ việc / Khóa", "danger")

        search_btn.clicked.connect(self.load_employees)
        add_btn.clicked.connect(self.add_employee)
        edit_btn.clicked.connect(self.edit_employee)
        deactivate_btn.clicked.connect(self.deactivate_employee)

        bar.addWidget(self.emp_search, 1)
        bar.addWidget(self.emp_status_filter)
        bar.addWidget(search_btn)
        if not self.controller.is_owner():
            bar.addWidget(add_btn)
        bar.addWidget(edit_btn)
        if not self.controller.is_owner():
            bar.addWidget(deactivate_btn)
        layout.addLayout(bar)

        self.emp_table = QTableWidget()
        style_table(
            self.emp_table,
            ["Mã NV", "Họ và tên", "Username", "Vai trò", "Phòng ban", "Chức vụ", "Trạng thái", "Lương cơ bản", "SĐT"],
        )
        layout.addWidget(self.emp_table)
        return tab

    def _build_schedules_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        bar = QHBoxLayout()
        self.sched_date_filter = QLineEdit()
        self.sched_date_filter.setPlaceholderText("Lọc ngày YYYY-MM-DD (để trống = tất cả)")
        self.sched_status_filter = QComboBox()
        self.sched_status_filter.addItem("Tất cả trạng thái", "")
        for code, label in SCHEDULE_STATUS_LABELS.items():
            self.sched_status_filter.addItem(label, code)

        filter_btn = make_button("Lọc lịch", "secondary")
        add_btn = make_button("+ Phân công ca", "primary")
        edit_btn = make_button("Cập nhật", "secondary")
        del_btn = make_button("Xóa lịch", "danger")

        filter_btn.clicked.connect(self.load_schedules)
        add_btn.clicked.connect(self.add_schedule)
        edit_btn.clicked.connect(self.edit_schedule)
        del_btn.clicked.connect(self.delete_schedule)

        bar.addWidget(QLabel("Ngày:"))
        bar.addWidget(self.sched_date_filter)
        bar.addWidget(self.sched_status_filter)
        bar.addWidget(filter_btn)
        bar.addWidget(add_btn)
        bar.addWidget(edit_btn)
        bar.addWidget(del_btn)
        layout.addLayout(bar)

        self.sched_table = QTableWidget()
        style_table(
            self.sched_table,
            ["Mã NV", "Nhân viên", "Phòng ban", "Ngày", "Ca trực", "Khung giờ", "Phòng/Khu vực", "Công việc", "Trạng thái"],
        )
        layout.addWidget(self.sched_table)
        return tab

    def load_data(self):
        self.load_employees()
        self.load_schedules()

    def load_employees(self):
        res = self.controller.get_employees(
            {
                "search": self.emp_search.text().strip(),
                "contract_status": self.emp_status_filter.currentData(),
            }
        )
        if not res["success"]:
            QMessageBox.warning(self, "Nhân viên", res["message"])
            return
        self._employees_cache = res["data"] or []
        rows = [
            [
                e.get("employee_code", ""),
                e.get("full_name", ""),
                e.get("username", ""),
                ROLE_LABELS.get(e.get("role", ""), e.get("role", "")),
                e.get("department", ""),
                e.get("position_title", ""),
                CONTRACT_STATUS_LABELS.get(e.get("contract_status", ""), e.get("contract_status", "")),
                format_currency(e.get("base_salary", 0)),
                e.get("phone_number", ""),
            ]
            for e in self._employees_cache
        ]
        populate_table(self.emp_table, rows, [e.get("id") for e in self._employees_cache])

    def add_employee(self):
        dlg = EmployeeFormDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_employee(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_employees()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def edit_employee(self):
        emp_id = selected_row_id(self.emp_table)
        emp = next((item for item in self._employees_cache if item.get("id") == emp_id), None)
        if not emp:
            QMessageBox.information(self, "Nhân viên", "Vui lòng chọn một nhân viên để sửa.")
            return
        dlg = EmployeeFormDialog(employee=emp, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.update_employee(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_employees()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def deactivate_employee(self):
        emp_id = selected_row_id(self.emp_table)
        if not emp_id:
            QMessageBox.information(self, "Nhân viên", "Vui lòng chọn nhân viên cần khóa.")
            return
        if QMessageBox.question(self, "Xác nhận", "Chuyển nhân viên này sang nghỉ việc và khóa tài khoản?") != QMessageBox.StandardButton.Yes:
            return
        res = self.controller.delete_employee(emp_id)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_employees()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])

    def load_schedules(self):
        res = self.controller.get_work_schedules(
            {
                "work_date": self.sched_date_filter.text().strip() or None,
                "status": self.sched_status_filter.currentData(),
            }
        )
        if not res["success"]:
            QMessageBox.warning(self, "Lịch làm việc", res["message"])
            return
        self._schedules_cache = res["data"] or []
        rows = [
            [
                s.get("employee_code", ""),
                s.get("employee_name", ""),
                s.get("department", ""),
                str(s.get("work_date", "")),
                SHIFT_LABELS.get(s.get("shift_name", ""), s.get("shift_name", "")),
                f"{s.get('start_time', '')} - {s.get('end_time', '')}",
                s.get("room_or_area", ""),
                s.get("assigned_task", ""),
                SCHEDULE_STATUS_LABELS.get(s.get("status", ""), s.get("status", "")),
            ]
            for s in self._schedules_cache
        ]
        populate_table(self.sched_table, rows, [s.get("id") for s in self._schedules_cache])

    def add_schedule(self):
        active_emps = [e for e in self._employees_cache if e.get("contract_status") != "RESIGNED"]
        if not active_emps:
            QMessageBox.warning(self, "Lịch làm việc", "Chưa có nhân viên đang hoạt động để phân công.")
            return
        dlg = ScheduleFormDialog(active_emps, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_work_schedule(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_schedules()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def edit_schedule(self):
        sched_id = selected_row_id(self.sched_table)
        sched = next((item for item in self._schedules_cache if item.get("id") == sched_id), None)
        if not sched:
            QMessageBox.information(self, "Lịch làm việc", "Vui lòng chọn lịch làm việc cần cập nhật.")
            return
        dlg = ScheduleFormDialog(self._employees_cache, schedule=sched, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.update_work_schedule(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_schedules()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def delete_schedule(self):
        sched_id = selected_row_id(self.sched_table)
        if not sched_id:
            QMessageBox.information(self, "Lịch làm việc", "Vui lòng chọn lịch cần xóa.")
            return
        if QMessageBox.question(self, "Xác nhận", "Xóa lịch phân công đã chọn?") != QMessageBox.StandardButton.Yes:
            return
        res = self.controller.delete_work_schedule(sched_id)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_schedules()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])
