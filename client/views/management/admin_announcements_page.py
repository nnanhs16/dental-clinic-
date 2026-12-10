"""Quản lý hồ sơ hành chính và Thông báo nội bộ (MOD-07, MOD-08, MOD-09)."""

from datetime import date

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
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
    ANNOUNCEMENT_CATEGORY_LABELS,
    RECORD_STATUS_LABELS,
    RECORD_TYPE_LABELS,
    ROLE_LABELS,
    make_button,
    populate_table,
    selected_row_id,
    style_table,
)


class AdminRecordDialog(QDialog):
    def __init__(self, employees, record=None, parent=None):
        super().__init__(parent)
        self.employees = employees
        self.record = record
        self.setWindowTitle("Sửa hồ sơ hành chính" if record else "Thêm hồ sơ hành chính")
        self.setMinimumWidth(450)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Để trống để tự sinh mã (HS...)")
        self.title_input = QLineEdit()
        self.type_combo = QComboBox()
        for code, label in RECORD_TYPE_LABELS.items():
            self.type_combo.addItem(label, code)

        self.emp_combo = QComboBox()
        self.emp_combo.addItem("-- Hồ sơ chung phòng khám --", None)
        for e in self.employees:
            self.emp_combo.addItem(f"{e.get('employee_code', '')} - {e.get('full_name', '')}", e.get("id"))

        self.effective_input = QLineEdit(date.today().isoformat())
        self.expiry_input = QLineEdit()
        self.expiry_input.setPlaceholderText("YYYY-MM-DD (tùy chọn)")
        self.status_combo = QComboBox()
        for code, label in RECORD_STATUS_LABELS.items():
            self.status_combo.addItem(label, code)
        self.content_input = QTextEdit()
        self.content_input.setMaximumHeight(110)

        if self.record:
            self.code_input.setText(self.record.get("record_code", ""))
            self.code_input.setEnabled(False)
            self.title_input.setText(self.record.get("title", ""))
            idx = self.type_combo.findData(self.record.get("record_type"))
            if idx >= 0:
                self.type_combo.setCurrentIndex(idx)
            idx = self.emp_combo.findData(self.record.get("employee_id"))
            if idx >= 0:
                self.emp_combo.setCurrentIndex(idx)
            self.effective_input.setText(str(self.record.get("effective_date") or ""))
            self.expiry_input.setText(str(self.record.get("expiry_date") or ""))
            idx = self.status_combo.findData(self.record.get("status"))
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            self.content_input.setPlainText(self.record.get("content") or "")

        form.addRow("Mã hồ sơ:", self.code_input)
        form.addRow("Tiêu đề hồ sơ *:", self.title_input)
        form.addRow("Loại hồ sơ *:", self.type_combo)
        form.addRow("Nhân viên liên quan:", self.emp_combo)
        form.addRow("Ngày hiệu lực (YYYY-MM-DD):", self.effective_input)
        form.addRow("Ngày hết hạn (YYYY-MM-DD):", self.expiry_input)
        form.addRow("Trạng thái:", self.status_combo)
        form.addRow("Nội dung chi tiết *:", self.content_input)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        payload = {
            "title": self.title_input.text().strip(),
            "record_type": self.type_combo.currentData(),
            "employee_id": self.emp_combo.currentData(),
            "effective_date": self.effective_input.text().strip() or None,
            "expiry_date": self.expiry_input.text().strip() or None,
            "status": self.status_combo.currentData(),
            "content": self.content_input.toPlainText().strip(),
        }
        if self.record:
            payload["record_id"] = self.record["id"]
        else:
            payload["record_code"] = self.code_input.text().strip()
        return payload


class AnnouncementDialog(QDialog):
    def __init__(self, announcement=None, parent=None):
        super().__init__(parent)
        self.announcement = announcement
        self.setWindowTitle("Sửa thông báo nội bộ" if announcement else "Đăng thông báo nội bộ")
        self.setMinimumWidth(450)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.title_input = QLineEdit()
        self.category_combo = QComboBox()
        for code, label in ANNOUNCEMENT_CATEGORY_LABELS.items():
            self.category_combo.addItem(label, code)

        self.target_combo = QComboBox()
        self.target_combo.addItem("Tất cả nhân sự (ALL)", "ALL")
        for code, label in ROLE_LABELS.items():
            self.target_combo.addItem(f"{label} ({code})", code)

        self.status_combo = QComboBox()
        self.status_combo.addItem("Đã đăng (PUBLISHED)", "PUBLISHED")
        self.status_combo.addItem("Nháp (DRAFT)", "DRAFT")
        self.status_combo.addItem("Lưu trữ (ARCHIVED)", "ARCHIVED")

        self.pin_check = QCheckBox("Ghim thông báo lên đầu")
        self.content_input = QTextEdit()
        self.content_input.setMaximumHeight(130)

        if self.announcement:
            self.title_input.setText(self.announcement.get("title", ""))
            idx = self.category_combo.findData(self.announcement.get("category"))
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
            idx = self.target_combo.findData(self.announcement.get("target_role"))
            if idx >= 0:
                self.target_combo.setCurrentIndex(idx)
            idx = self.status_combo.findData(self.announcement.get("status"))
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            self.pin_check.setChecked(bool(self.announcement.get("is_pinned")))
            self.content_input.setPlainText(self.announcement.get("content") or "")

        form.addRow("Tiêu đề *:", self.title_input)
        form.addRow("Phân loại:", self.category_combo)
        form.addRow("Đối tượng nhận:", self.target_combo)
        form.addRow("Trạng thái:", self.status_combo)
        form.addRow("", self.pin_check)
        form.addRow("Nội dung thông báo *:", self.content_input)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        payload = {
            "title": self.title_input.text().strip(),
            "category": self.category_combo.currentData(),
            "target_role": self.target_combo.currentData(),
            "status": self.status_combo.currentData(),
            "is_pinned": self.pin_check.isChecked(),
            "content": self.content_input.toPlainText().strip(),
        }
        if self.announcement:
            payload["announcement_id"] = self.announcement["id"]
        return payload


class AdminAnnouncementsPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Hồ sơ hành chính & Thông báo nội bộ",
            "Lưu trữ hợp đồng, quyết định, giấy phép và phát hành thông báo nội bộ.",
            parent,
        )
        self.controller = controller
        self._employees_cache = []
        self._records_cache = []
        self._announcements_cache = []
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_records_tab(), "Hồ sơ hành chính")
        self.tabs.addTab(self._build_announcements_tab(), "Thông báo nội bộ")
        self.add_content(self.tabs)

    def _build_records_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        bar = QHBoxLayout()
        self.rec_search = QLineEdit()
        self.rec_search.setPlaceholderText("Tìm theo mã, tiêu đề, nội dung...")
        self.rec_type_filter = QComboBox()
        self.rec_type_filter.addItem("Tất cả loại hồ sơ", "")
        for code, label in RECORD_TYPE_LABELS.items():
            self.rec_type_filter.addItem(label, code)

        search_btn = make_button("Tìm kiếm", "secondary")
        add_btn = make_button("+ Thêm hồ sơ", "primary")
        edit_btn = make_button("Sửa", "secondary")
        del_btn = make_button("Xóa", "danger")

        search_btn.clicked.connect(self.load_records)
        add_btn.clicked.connect(self.add_record)
        edit_btn.clicked.connect(self.edit_record)
        del_btn.clicked.connect(self.delete_record)

        bar.addWidget(self.rec_search, 1)
        bar.addWidget(self.rec_type_filter)
        bar.addWidget(search_btn)
        bar.addWidget(add_btn)
        bar.addWidget(edit_btn)
        bar.addWidget(del_btn)
        layout.addLayout(bar)

        self.records_table = QTableWidget()
        style_table(
            self.records_table,
            ["Mã HS", "Tiêu đề", "Loại hồ sơ", "Nhân viên", "Hiệu lực", "Hết hạn", "Trạng thái", "Nội dung"],
        )
        layout.addWidget(self.records_table)
        return tab

    def _build_announcements_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        bar = QHBoxLayout()
        self.ann_search = QLineEdit()
        self.ann_search.setPlaceholderText("Tìm tiêu đề hoặc nội dung thông báo...")
        self.ann_cat_filter = QComboBox()
        self.ann_cat_filter.addItem("Tất cả phân loại", "")
        for code, label in ANNOUNCEMENT_CATEGORY_LABELS.items():
            self.ann_cat_filter.addItem(label, code)

        search_btn = make_button("Tìm kiếm", "secondary")
        add_btn = make_button("+ Đăng thông báo", "primary")
        edit_btn = make_button("Sửa", "secondary")
        del_btn = make_button("Xóa", "danger")

        search_btn.clicked.connect(self.load_announcements)
        add_btn.clicked.connect(self.add_announcement)
        edit_btn.clicked.connect(self.edit_announcement)
        del_btn.clicked.connect(self.delete_announcement)

        bar.addWidget(self.ann_search, 1)
        bar.addWidget(self.ann_cat_filter)
        bar.addWidget(search_btn)
        bar.addWidget(add_btn)
        bar.addWidget(edit_btn)
        bar.addWidget(del_btn)
        layout.addLayout(bar)

        self.ann_table = QTableWidget()
        style_table(
            self.ann_table,
            ["ID", "Tiêu đề", "Phân loại", "Đối tượng", "Ghim", "Trạng thái", "Người đăng", "Nội dung"],
        )
        layout.addWidget(self.ann_table)
        return tab

    def load_data(self):
        emp_res = self.controller.get_employees()
        if emp_res["success"]:
            self._employees_cache = emp_res["data"] or []
        self.load_records()
        self.load_announcements()

    def load_records(self):
        res = self.controller.get_admin_records(
            {
                "search": self.rec_search.text().strip(),
                "record_type": self.rec_type_filter.currentData(),
            }
        )
        if not res["success"]:
            QMessageBox.warning(self, "Hồ sơ hành chính", res["message"])
            return
        self._records_cache = res["data"] or []
        rows = [
            [
                r.get("record_code", ""),
                r.get("title", ""),
                RECORD_TYPE_LABELS.get(r.get("record_type", ""), r.get("record_type", "")),
                r.get("employee_name") or "Chung phòng khám",
                str(r.get("effective_date") or "—"),
                str(r.get("expiry_date") or "—"),
                RECORD_STATUS_LABELS.get(r.get("status", ""), r.get("status", "")),
                r.get("content", ""),
            ]
            for r in self._records_cache
        ]
        populate_table(self.records_table, rows, [r.get("id") for r in self._records_cache])

    def load_announcements(self):
        res = self.controller.get_announcements(
            {
                "search": self.ann_search.text().strip(),
                "category": self.ann_cat_filter.currentData(),
            }
        )
        if not res["success"]:
            QMessageBox.warning(self, "Thông báo nội bộ", res["message"])
            return
        self._announcements_cache = res["data"] or []
        rows = [
            [
                a.get("id", ""),
                a.get("title", ""),
                ANNOUNCEMENT_CATEGORY_LABELS.get(a.get("category", ""), a.get("category", "")),
                a.get("target_role", "ALL"),
                "Ghim" if a.get("is_pinned") else "—",
                a.get("status", ""),
                a.get("author_name") or a.get("author_username", ""),
                a.get("content", ""),
            ]
            for a in self._announcements_cache
        ]
        populate_table(self.ann_table, rows, [a.get("id") for a in self._announcements_cache])

    def add_record(self):
        dlg = AdminRecordDialog(self._employees_cache, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_admin_record(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_records()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def edit_record(self):
        rec_id = selected_row_id(self.records_table)
        rec = next((item for item in self._records_cache if item.get("id") == rec_id), None)
        if not rec:
            QMessageBox.information(self, "Hồ sơ", "Vui lòng chọn hồ sơ cần sửa.")
            return
        dlg = AdminRecordDialog(self._employees_cache, record=rec, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.update_admin_record(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_records()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def delete_record(self):
        rec_id = selected_row_id(self.records_table)
        if not rec_id:
            QMessageBox.information(self, "Hồ sơ", "Vui lòng chọn hồ sơ cần xóa.")
            return
        if QMessageBox.question(self, "Xác nhận", "Xóa hồ sơ hành chính đã chọn?") != QMessageBox.StandardButton.Yes:
            return
        res = self.controller.delete_admin_record(rec_id)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_records()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])

    def add_announcement(self):
        dlg = AnnouncementDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_announcement(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_announcements()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def edit_announcement(self):
        ann_id = selected_row_id(self.ann_table)
        ann = next((item for item in self._announcements_cache if item.get("id") == ann_id), None)
        if not ann:
            QMessageBox.information(self, "Thông báo", "Vui lòng chọn thông báo cần sửa.")
            return
        dlg = AnnouncementDialog(announcement=ann, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.update_announcement(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_announcements()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def delete_announcement(self):
        ann_id = selected_row_id(self.ann_table)
        if not ann_id:
            QMessageBox.information(self, "Thông báo", "Vui lòng chọn thông báo cần xóa.")
            return
        if QMessageBox.question(self, "Xác nhận", "Xóa thông báo nội bộ đã chọn?") != QMessageBox.StandardButton.Yes:
            return
        res = self.controller.delete_announcement(ann_id)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_announcements()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])
