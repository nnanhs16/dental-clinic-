"""Theo dõi hoạt động và công việc vận hành (MOD-07, MOD-08, MOD-09)."""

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
    PRIORITY_LABELS,
    TASK_STATUS_LABELS,
    make_button,
    populate_table,
    selected_row_id,
    style_table,
)


class TaskFormDialog(QDialog):
    def __init__(self, employees, task=None, parent=None):
        super().__init__(parent)
        self.employees = employees
        self.task = task
        self.setWindowTitle("Cập nhật công việc" if task else "Giao công việc vận hành")
        self.setMinimumWidth(440)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.title_input = QLineEdit()
        self.assignee_combo = QComboBox()
        self.assignee_combo.addItem("-- Chưa phân công --", None)
        for emp in self.employees:
            self.assignee_combo.addItem(
                f"{emp.get('employee_code', '')} - {emp.get('full_name', '')}",
                emp.get("id"),
            )

        self.priority_combo = QComboBox()
        for code, label in PRIORITY_LABELS.items():
            self.priority_combo.addItem(label, code)

        self.status_combo = QComboBox()
        for code, label in TASK_STATUS_LABELS.items():
            self.status_combo.addItem(label, code)

        self.due_input = QLineEdit(f"{date.today().isoformat()} 17:00:00")
        self.due_input.setPlaceholderText("YYYY-MM-DD HH:MM:SS (tùy chọn)")
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(90)

        if self.task:
            self.title_input.setText(self.task.get("title", ""))
            idx = self.assignee_combo.findData(self.task.get("assigned_to_employee_id"))
            if idx >= 0:
                self.assignee_combo.setCurrentIndex(idx)
            idx = self.priority_combo.findData(self.task.get("priority"))
            if idx >= 0:
                self.priority_combo.setCurrentIndex(idx)
            idx = self.status_combo.findData(self.task.get("status"))
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            self.due_input.setText(str(self.task.get("due_date") or ""))
            self.desc_input.setPlainText(self.task.get("description") or "")

        form.addRow("Tiêu đề công việc *:", self.title_input)
        form.addRow("Nhân viên phụ trách:", self.assignee_combo)
        form.addRow("Mức độ ưu tiên:", self.priority_combo)
        form.addRow("Trạng thái:", self.status_combo)
        form.addRow("Hạn hoàn thành:", self.due_input)
        form.addRow("Mô tả chi tiết:", self.desc_input)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        payload = {
            "title": self.title_input.text().strip(),
            "assigned_to_employee_id": self.assignee_combo.currentData(),
            "priority": self.priority_combo.currentData(),
            "status": self.status_combo.currentData(),
            "due_date": self.due_input.text().strip() or None,
            "description": self.desc_input.toPlainText().strip(),
        }
        if self.task:
            payload["task_id"] = self.task["id"]
        return payload


class OperationsTrackingPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Theo dõi hoạt động & Công việc",
            "Giám sát tiến độ công việc vận hành, lịch khám phòng khám và hỗ trợ chuyên môn.",
            parent,
        )
        self.controller = controller
        self._tasks_cache = []
        self._employees_cache = []
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_tasks_tab(), "Công việc vận hành")
        self.tabs.addTab(self._build_activity_tab(), "Hoạt động phòng khám")
        self.add_content(self.tabs)

    def _build_tasks_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        bar = QHBoxLayout()
        self.task_search = QLineEdit()
        self.task_search.setPlaceholderText("Tìm công việc...")
        self.status_filter = QComboBox()
        self.status_filter.addItem("Tất cả trạng thái", "")
        for code, label in TASK_STATUS_LABELS.items():
            self.status_filter.addItem(label, code)
        self.priority_filter = QComboBox()
        self.priority_filter.addItem("Tất cả ưu tiên", "")
        for code, label in PRIORITY_LABELS.items():
            self.priority_filter.addItem(label, code)

        filter_btn = make_button("Lọc", "secondary")
        add_btn = make_button("+ Giao việc", "primary")
        edit_btn = make_button("Cập nhật", "secondary")
        del_btn = make_button("Xóa", "danger")

        filter_btn.clicked.connect(self.load_tasks)
        add_btn.clicked.connect(self.add_task)
        edit_btn.clicked.connect(self.edit_task)
        del_btn.clicked.connect(self.delete_task)

        bar.addWidget(self.task_search, 1)
        bar.addWidget(self.status_filter)
        bar.addWidget(self.priority_filter)
        bar.addWidget(filter_btn)
        bar.addWidget(add_btn)
        bar.addWidget(edit_btn)
        bar.addWidget(del_btn)
        layout.addLayout(bar)

        self.tasks_table = QTableWidget()
        style_table(
            self.tasks_table,
            ["ID", "Tiêu đề", "Phụ trách", "Ưu tiên", "Trạng thái", "Hạn hoàn thành", "Người tạo", "Mô tả"],
        )
        layout.addWidget(self.tasks_table)
        return tab

    def _build_activity_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        top = QHBoxLayout()
        lbl = QLabel("Theo dõi lịch khám toàn phòng khám")
        lbl.setStyleSheet("font-size: 15px; font-weight: bold; color: #172B4D;")
        refresh_btn = make_button("Làm mới", "secondary")
        refresh_btn.clicked.connect(self.load_operations)
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(refresh_btn)
        layout.addLayout(top)

        self.appointments_table = QTableWidget()
        style_table(
            self.appointments_table,
            ["Mã lịch", "Bệnh nhân", "Mã BN", "Bác sĩ", "Dịch vụ", "Thời gian", "Trạng thái"],
        )
        layout.addWidget(self.appointments_table)

        prep_lbl = QLabel("Công việc chuẩn bị của phụ tá")
        prep_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #172B4D;")
        layout.addWidget(prep_lbl)

        self.prep_table = QTableWidget()
        style_table(self.prep_table, ["ID", "Mã lịch hẹn", "Mã phụ tá", "Nội dung", "Trạng thái", "Ghi chú"])
        self.prep_table.setMaximumHeight(200)
        layout.addWidget(self.prep_table)
        return tab

    def load_data(self):
        emp_res = self.controller.get_employees()
        if emp_res["success"]:
            self._employees_cache = emp_res["data"] or []
        self.load_tasks()
        self.load_operations()

    def load_tasks(self):
        res = self.controller.get_tasks(
            {
                "search": self.task_search.text().strip(),
                "status": self.status_filter.currentData(),
                "priority": self.priority_filter.currentData(),
            }
        )
        if not res["success"]:
            QMessageBox.warning(self, "Công việc", res["message"])
            return
        self._tasks_cache = res["data"] or []
        rows = [
            [
                t.get("id", ""),
                t.get("title", ""),
                t.get("assignee_name") or "Chưa gán",
                PRIORITY_LABELS.get(t.get("priority", ""), t.get("priority", "")),
                TASK_STATUS_LABELS.get(t.get("status", ""), t.get("status", "")),
                str(t.get("due_date") or "—")[:16],
                t.get("creator_username", ""),
                t.get("description", ""),
            ]
            for t in self._tasks_cache
        ]
        populate_table(self.tasks_table, rows, [t.get("id") for t in self._tasks_cache])

    def load_operations(self):
        res = self.controller.get_operations_overview()
        if not res["success"]:
            return
        data = res["data"] or {}
        appts = data.get("appointments", [])
        appt_rows = [
            [
                a.get("id", ""),
                a.get("patient_name", ""),
                a.get("patient_code", ""),
                a.get("doctor_name", ""),
                a.get("service_name", ""),
                str(a.get("appointment_datetime", ""))[:16],
                a.get("status", ""),
            ]
            for a in appts
        ]
        populate_table(self.appointments_table, appt_rows)

        preps = data.get("assistant_preparation_tasks", [])
        prep_rows = [
            [
                p.get("id", ""),
                p.get("appointment_id", ""),
                p.get("assistant_id", ""),
                p.get("task_name", ""),
                p.get("status", ""),
                p.get("note", ""),
            ]
            for p in preps
        ]
        populate_table(self.prep_table, prep_rows)

    def add_task(self):
        dlg = TaskFormDialog(self._employees_cache, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_task(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_tasks()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def edit_task(self):
        task_id = selected_row_id(self.tasks_table)
        task = next((item for item in self._tasks_cache if item.get("id") == task_id), None)
        if not task:
            QMessageBox.information(self, "Công việc", "Vui lòng chọn công việc cần cập nhật.")
            return
        dlg = TaskFormDialog(self._employees_cache, task=task, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.update_task(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_tasks()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def delete_task(self):
        task_id = selected_row_id(self.tasks_table)
        if not task_id:
            QMessageBox.information(self, "Công việc", "Vui lòng chọn công việc cần xóa.")
            return
        if QMessageBox.question(self, "Xác nhận", "Xóa công việc vận hành đã chọn?") != QMessageBox.StandardButton.Yes:
            return
        res = self.controller.delete_task(task_id)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_tasks()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])
