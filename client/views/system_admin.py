"""Client quản trị MOD-11 dùng chung phiên đăng nhập Dental Care."""
from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout,
    QHeaderView, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QTabWidget, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)


PERMISSION_LABELS = {
    "accounts": "Tài khoản và vai trò", "settings": "Cấu hình", "catalog": "Danh mục",
    "audit": "Nhật ký", "backups": "Sao lưu và phục hồi", "sessions": "Phiên đăng nhập",
    "health": "Vận hành",
}
SETTING_LABELS = {
    "session_minutes": "Thời hạn phiên mới (phút)",
    "password_min_length": "Độ dài mật khẩu tối thiểu",
    "catalog_page_size": "Số mục tối đa khi tải danh mục",
}
COLUMNS = {
    "accounts": {"id": "ID", "username": "Tài khoản", "email": "Email", "role": "Vai trò",
                 "is_active": "Hoạt động", "is_superuser": "Quản trị gốc"},
    "catalog": {"id": "ID", "category": "Danh mục", "label": "Tên mục", "is_active": "Hoạt động"},
    "audit": {"occurred_at": "Thời gian", "user_id": "Tài khoản ID", "action": "Thao tác",
              "outcome": "Kết quả", "target": "Đối tượng ID"},
    "sessions": {"user_id": "Tài khoản ID", "expires_at": "Hết hạn"},
    "backups": {"backup_id": "Bản sao trên máy chủ (UTC)", "bytes": "Kích thước (byte)"},
}


class BackupJob(QThread):
    completed = Signal(dict)

    def __init__(self, model, action, payload, parent):
        super().__init__(parent)
        self.model = model
        self.action = action
        self.payload = payload

    def run(self):
        self.completed.emit(self.model.request(self.action, self.payload, timeout=260))


class AdminWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, model):
        super().__init__()
        self.model = model
        self.setWindowTitle("Dental Clinic — Quản trị hệ thống")
        self.resize(1100, 700)
        self.pages = {}
        self.summary = {}
        self.account_options = {}
        self.restore_database = ""
        self.job = None

        container = QWidget(self)
        self.setCentralWidget(container)
        layout = QVBoxLayout(container)
        header = QHBoxLayout()
        header.addWidget(QLabel("Quản trị hệ thống"))
        header.addStretch()
        logout = QPushButton("Đăng xuất")
        logout.clicked.connect(self.logout_requested.emit)
        header.addWidget(logout)
        layout.addLayout(header)
        self.status = QLabel()
        layout.addWidget(self.status)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)
        self.build_pages()
        self.tabs.currentChanged.connect(self.refresh_current)

    def closeEvent(self, event):
        if self.job is not None:
            event.ignore()
        else:
            super().closeEvent(event)

    def call(self, action, data=None):
        result = self.model.request(action, data)
        self.status.setText(str(result.get("message", "")))
        if not result.get("success"):
            QMessageBox.warning(self, "Quản trị hệ thống", self.status.text())
            return None
        return result.get("data")

    def page(self, key, title):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        controls = QHBoxLayout()
        layout.addLayout(controls)
        refresh = QPushButton("Tải lại")
        refresh.clicked.connect(lambda: self.refresh(key))
        controls.addWidget(refresh)
        self.pages[key] = {"widget": widget, "layout": layout, "controls": controls, "rows": []}
        self.tabs.addTab(widget, title)
        return layout, controls

    def build_pages(self):
        layout, _ = self.page("dashboard", "Tổng quan")
        self.dashboard = QLabel()
        self.dashboard.setWordWrap(True)
        layout.addWidget(self.dashboard)
        layout.addStretch()
        summary = self.call("dashboard")
        if summary is None:
            self.dashboard.setText("Không tải được dữ liệu quản trị. Hãy kiểm tra kết nối và migration MOD-11.")
            return
        self.summary = summary
        self.render_dashboard()
        for key, title in PERMISSION_LABELS.items():
            if key in summary["permissions"]:
                self.build_page(key, title)

    def build_page(self, key, title):
        layout, controls = self.page(key, title)
        page = self.pages[key]
        if key in ("settings", "health"):
            page["details"] = QLabel()
            page["details"].setWordWrap(True)
            if key == "settings":
                self.button(controls, "Sửa tham số", self.edit_setting)
            layout.addWidget(page["details"])
            layout.addStretch()
            return

        if key == "accounts":
            self.button(controls, "Thêm nhân viên", lambda: self.edit_account({}))
            self.button(controls, "Sửa tài khoản", lambda: self.edit_selected(key, self.edit_account))
            self.field(controls, page, "search", "Tên tài khoản hoặc email")
        elif key == "catalog":
            self.button(controls, "Thêm mục", lambda: self.edit_catalog({}))
            self.button(controls, "Sửa mục", lambda: self.edit_selected(key, self.edit_catalog))
        elif key == "audit":
            for name, label in (("from", "Từ YYYY-MM-DD"), ("until", "Trước YYYY-MM-DD"),
                                ("user_id", "ID người dùng"), ("action", "Mã thao tác"),
                                ("outcome", "OK / DENIED / ERROR")):
                self.field(controls, page, name, label)
        elif key == "sessions":
            self.button(controls, "Thu hồi phiên", self.revoke)
        elif key == "backups":
            self.button(controls, "Tạo bản sao", lambda: self.start_backup("create_backup", {}))
            self.button(controls, "Phục hồi bản sao", self.restore)
        controls.addStretch()
        table = QTableWidget(0, len(COLUMNS[key]))
        table.setHorizontalHeaderLabels(list(COLUMNS[key].values()))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        layout.addWidget(table)
        page["table"] = table

    @staticmethod
    def button(layout, label, callback):
        button = QPushButton(label)
        button.clicked.connect(callback)
        layout.addWidget(button)

    def field(self, controls, page, key, placeholder):
        entry = QLineEdit()
        entry.setPlaceholderText(placeholder)
        entry.returnPressed.connect(self.refresh_current)
        page.setdefault("filters", {})[key] = entry
        controls.addWidget(entry)

    def refresh_current(self, *_):
        current = self.tabs.currentWidget()
        for key, page in self.pages.items():
            if page["widget"] is current:
                self.refresh(key)
                return

    def refresh(self, key):
        page = self.pages[key]
        data = {name: field.text().strip() for name, field in page.get("filters", {}).items()
                if field.text().strip()}
        if "user_id" in data:
            try:
                data["user_id"] = int(data["user_id"])
            except ValueError:
                QMessageBox.warning(self, "Nhật ký", "ID người dùng phải là số nguyên.")
                return
        result = self.call(key, data)
        if result is None:
            return
        if key == "dashboard":
            self.summary = result
            self.render_dashboard()
        elif key == "settings":
            page["values"] = result
            page["details"].setText("\n".join(
                f"{SETTING_LABELS[name]}: {item['value']}" for name, item in result.items()
            ))
        elif key == "health":
            page["details"].setText(self.health_text(result))
        else:
            if key == "accounts":
                self.account_options = result
            if key == "backups":
                self.restore_database = result["restore_database"]
            self.fill_table(key, result["rows"] if isinstance(result, dict) else result)

    @staticmethod
    def health_text(values):
        if "database_version" not in values:
            return ""
        return (
            f"Socket: {values['socket']}\nCơ sở dữ liệu: {values['database']}\n"
            f"Phiên bản SQL: {values['database_version']}\nGiờ SQL: {values['database_time']}\n"
            f"Dung lượng trống: {values['backup_disk_free_bytes'] / (1024 ** 3):.2f} GiB"
        )

    def render_dashboard(self):
        labels = {"accounts": "Tổng tài khoản", "active_accounts": "Tài khoản hoạt động",
                  "recent_errors": "Lỗi trong 24 giờ", "active_sessions": "Phiên đang hoạt động"}
        lines = [f"{label}: {self.summary[key] or 0}" for key, label in labels.items()
                 if key in self.summary]
        health = self.health_text(self.summary)
        if health:
            lines.append(health)
        if not lines:
            lines.append("Tài khoản chưa được cấp quyền xem chỉ số tổng quan.")
        self.dashboard.setText("\n".join(lines))

    def fill_table(self, key, rows):
        page = self.pages[key]
        table = page["table"]
        page["rows"] = rows
        table.clearSelection()
        table.setRowCount(len(rows))
        for index, row in enumerate(rows):
            for col, field in enumerate(COLUMNS[key]):
                value = row.get(field)
                if field in ("is_active", "is_superuser"):
                    value = "Có" if value else "Không"
                item = QTableWidgetItem("" if value is None else str(value))
                table.setItem(index, col, item)

    def selected(self, key):
        page = self.pages[key]
        selected = page["table"].selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Quản trị hệ thống", "Chọn một hàng để tiếp tục.")
            return None
        return page["rows"][selected[0].row()]

    def edit_selected(self, key, callback):
        row = self.selected(key)
        if row is not None:
            callback(row)

    def edit_account(self, row):
        if row.get("is_superuser") or row.get("id") == self.summary["account_id"]:
            QMessageBox.information(self, "Tài khoản", "Tài khoản này được bảo vệ.")
            return
        if not self.account_options:
            self.refresh("accounts")
            if not self.account_options:
                return
        dialog = QDialog(self)
        dialog.setWindowTitle("Tài khoản")
        form = QFormLayout(dialog)
        username = QLineEdit(row.get("username", ""))
        email = QLineEdit(row.get("email", ""))
        password = QLineEdit()
        password.setEchoMode(QLineEdit.EchoMode.Password)
        role = QComboBox()
        roles = self.account_options["roles"]
        if not self.summary["root"]:
            roles = [name for name in roles if name != "SYSTEM_ADMIN"]
        if row.get("role") == "SYSTEM_ADMIN" and not self.summary["root"]:
            QMessageBox.warning(self, "Tài khoản", "Chỉ quản trị gốc được sửa tài khoản này.")
            return
        if row.get("role") == "PATIENT":
            roles = ["PATIENT"]
        elif row.get("role") and row["role"] not in roles:
            roles = [row["role"], *roles]
        role.addItems(roles)
        if row:
            role.setCurrentText(row["role"])
        enabled = QCheckBox("Cho phép đăng nhập")
        enabled.setChecked(bool(row.get("is_active", True)))
        form.addRow("Tên đăng nhập", username)
        form.addRow("Email", email)
        form.addRow("Mật khẩu mới" if row else "Mật khẩu", password)
        form.addRow("Vai trò", role)
        form.addRow("Trạng thái", enabled)
        checks = {}
        for grant in self.account_options["permissions"]:
            check = QCheckBox(PERMISSION_LABELS[grant])
            check.setChecked(grant in row.get("permissions", []))
            form.addRow(check)
            checks[grant] = check
        def toggle_grants():
            for check in checks.values():
                check.setVisible(self.summary["root"] and role.currentText() == "SYSTEM_ADMIN")
        role.currentTextChanged.connect(toggle_grants)
        toggle_grants()

        self.save_dialog(dialog, form, "accounts", "save_account", lambda: {
            "id": row.get("id"), "username": username.text(), "email": email.text(),
            "password": password.text(), "role": role.currentText(), "is_active": enabled.isChecked(),
            "permissions": [grant for grant, check in checks.items() if check.isChecked()]
            if role.currentText() == "SYSTEM_ADMIN" else [],
        })

    def edit_catalog(self, row):
        dialog = QDialog(self)
        dialog.setWindowTitle("Mục danh mục")
        form = QFormLayout(dialog)
        category = QLineEdit(row.get("category", ""))
        label = QLineEdit(row.get("label", ""))
        enabled = QCheckBox("Đang sử dụng")
        enabled.setChecked(bool(row.get("is_active", True)))
        form.addRow("Danh mục", category)
        form.addRow("Tên mục", label)
        form.addRow(enabled)
        self.save_dialog(dialog, form, "catalog", "save_catalog", lambda: {
            "id": row.get("id"), "category": category.text(), "label": label.text(),
            "is_active": enabled.isChecked(),
        })

    def save_dialog(self, dialog, form, page, action, payload):
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        form.addRow(buttons)
        def save():
            if self.call(action, payload()) is not None:
                dialog.accept()
                self.refresh(page)
        buttons.accepted.connect(save)
        buttons.rejected.connect(dialog.reject)
        dialog.exec()

    def edit_setting(self):
        values = self.pages["settings"].get("values", {})
        keys = list(values)
        if not keys:
            return
        labels = [SETTING_LABELS[key] for key in keys]
        label, ok = QInputDialog.getItem(self, "Cấu hình", "Tham số", labels, editable=False)
        if ok:
            key = keys[labels.index(label)]
            item = values[key]
            value, ok = QInputDialog.getInt(self, "Cấu hình", label, item["value"], item["min"], item["max"])
            if ok and self.call("save_setting", {"key": key, "value": value}) is not None:
                self.refresh("settings")

    def revoke(self):
        row = self.selected("sessions")
        if row is None:
            return
        target = row["user_id"]
        if QMessageBox.question(self, "Thu hồi phiên", f"Kết thúc mọi phiên của tài khoản ID {target}?") == QMessageBox.StandardButton.Yes:
            if self.call("revoke_sessions", {"user_id": target}) is not None:
                self.refresh("sessions")

    def restore(self):
        row = self.selected("backups")
        if row is None:
            return
        if not self.restore_database:
            QMessageBox.information(self, "Phục hồi", "Máy chủ chưa cấu hình cơ sở dữ liệu phục hồi.")
            return
        name, ok = QInputDialog.getText(
            self, "Phục hồi dữ liệu", f"Nhập tên cơ sở dữ liệu đích để xác nhận: {self.restore_database}",
        )
        if ok:
            self.start_backup("restore_backup", {"backup_id": row["backup_id"], "confirm_database": name})

    def start_backup(self, action, payload):
        self.centralWidget().setEnabled(False)
        self.status.setText("Máy chủ đang xử lý. Vui lòng chờ.")
        self.job = BackupJob(self.model, action, payload, self)
        self.job.completed.connect(self.backup_result)
        self.job.finished.connect(self.end_backup)
        self.job.finished.connect(self.job.deleteLater)
        self.job.start()

    def backup_result(self, result):
        self.status.setText(str(result.get("message", "")))
        if result.get("success"):
            details = result["data"]
            message = details["backup_id"]
            if "database" in details:
                message += "\nCơ sở dữ liệu phục hồi: " + details["database"]
            QMessageBox.information(self, "Sao lưu và phục hồi", message)
        else:
            QMessageBox.warning(self, "Sao lưu và phục hồi", self.status.text())

    def end_backup(self):
        self.job = None
        self.centralWidget().setEnabled(True)
        self.refresh("backups")
