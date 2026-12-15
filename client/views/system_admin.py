"""Client quản trị MOD-11 dùng chung phiên đăng nhập Dental Care."""
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QDialogButtonBox, QFormLayout, QFrame,
    QHeaderView, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout,
)

from client.views.staff_theme import staff_dialog
from client.views.staff_workspace import StaffWorkspace


PERMISSION_LABELS = {
    "accounts": "Tài khoản", "settings": "Cấu hình", "catalog": "Danh mục",
    "audit": "Nhật ký", "backups": "Sao lưu và phục hồi", "sessions": "Phiên và bảo mật",
    "health": "Vận hành",
}
SETTING_LABELS = {
    "session_minutes": "Thời hạn phiên mới (phút)",
    "password_min_length": "Độ dài mật khẩu tối thiểu",
    "login_attempt_limit": "Số lần đăng nhập sai trước khi khóa tạm",
    "login_lock_minutes": "Thời gian khóa tạm (phút)",
    "catalog_page_size": "Số mục tối đa khi tải danh mục",
}
COLUMNS = {
    "accounts": {"id": "ID", "username": "Tài khoản", "email": "Email", "role": "Vai trò",
                 "is_active": "Hoạt động", "is_superuser": "Quản trị gốc"},
    "catalog": {"id": "ID", "category": "Danh mục", "label": "Tên mục", "is_active": "Hoạt động"},
    "audit": {"occurred_at": "Thời gian", "user_id": "Tài khoản ID", "action": "Thao tác",
              "outcome": "Kết quả", "target": "Đối tượng ID"},
    "sessions": {"user_id": "Tài khoản ID", "expires_at": "Hết hạn"},
    "backups": {"backup_id": "Bản sao trên máy chủ (UTC)", "bytes": "Kích thước (byte)",
                "created_at": "Sao lưu lúc", "restored_at": "Phục hồi gần nhất"},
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


class AdminWindow(StaffWorkspace):
    def __init__(self, model, user=None):
        super().__init__("MOD-11 · Quản trị hệ thống", user)
        self.model = model
        self.pages = {}
        self.summary = {}
        self.account_options = {}
        self.restore_database = ""
        self.job = None
        self.build_pages()
        self.page_changed.connect(self.refresh)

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
        widget = QFrame()
        widget.setObjectName("staffPanel")
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)
        controls = QHBoxLayout()
        layout.addLayout(controls)
        refresh = QPushButton("Tải lại")
        refresh.clicked.connect(lambda: self.refresh(key))
        controls.addWidget(refresh)
        self.pages[key] = {"widget": widget, "layout": layout, "controls": controls, "rows": []}
        self.add_workspace_page(key, title, widget)
        return layout, controls

    def build_pages(self):
        layout, controls = self.page("dashboard", "Tổng quan")
        controls.addStretch()
        self.dashboard_metrics = QHBoxLayout()
        self.dashboard_metrics.setSpacing(12)
        layout.addLayout(self.dashboard_metrics)
        self.dashboard = QLabel()
        self.dashboard.setWordWrap(True)
        self.dashboard.setTextFormat(Qt.TextFormat.PlainText)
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
            page["details"].setTextFormat(Qt.TextFormat.PlainText)
            if key == "settings":
                self.button(controls, "Sửa tham số", lambda: self.edit_setting("settings"))
            layout.addWidget(page["details"])
            layout.addStretch()
            return

        if key == "accounts":
            self.button(controls, "Thêm nhân viên", lambda: self.edit_account({})).setProperty("primary", True)
            self.button(controls, "Ma trận quyền", self.show_matrix)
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
            self.button(controls, "Chính sách bảo mật", lambda: self.edit_setting("security"))
        elif key == "backups":
            self.button(controls, "Tạo bản sao", lambda: self.start_backup("create_backup", {}))
            self.button(controls, "Phục hồi bản sao", self.restore)
            self.button(controls, "Lịch sao lưu", self.edit_backup_hour)
            page["schedule"] = QLabel()
            page["schedule"].setWordWrap(True)
            layout.addWidget(page["schedule"])
        controls.addStretch()
        table = QTableWidget(0, len(COLUMNS[key]))
        table.setHorizontalHeaderLabels(list(COLUMNS[key].values()))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(36)
        table.setAlternatingRowColors(True)
        layout.addWidget(table)
        page["table"] = table

    @staticmethod
    def button(layout, label, callback):
        button = QPushButton(label)
        button.clicked.connect(callback)
        layout.addWidget(button)
        return button

    def field(self, controls, page, key, placeholder):
        entry = QLineEdit()
        entry.setPlaceholderText(placeholder)
        entry.returnPressed.connect(self.refresh_current)
        page.setdefault("filters", {})[key] = entry
        controls.addWidget(entry)

    def refresh_current(self, *_):
        current = self.stack.currentWidget()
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
            result = {key: value for key, value in result.items() if key == "catalog_page_size"}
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
                page["backup_hour"] = result["backup_hour"]
                hour = result["backup_hour"]
                label = "Sao lưu hằng ngày đang tắt." if hour < 0 else f"Sao lưu hằng ngày lúc {hour:02d}:00 (giờ cơ sở dữ liệu)."
                run = result["scheduled_run"]
                if run:
                    outcome = "thành công" if run["outcome"] == "OK" else "thất bại"
                    label += f" Lần tự động gần nhất: {outcome} · {run['occurred_at']}."
                page["schedule"].setText(label)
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
        indicators = {
            "accounts": ("Tài khoản", "Tổng số tài khoản"),
            "active_accounts": ("Đang hoạt động", "Có quyền đăng nhập"),
            "active_sessions": ("Phiên đăng nhập", "Phiên còn hiệu lực"),
            "recent_errors": ("Lỗi hệ thống", "Trong 24 giờ gần nhất"),
        }
        metrics = [(label, int(self.summary[key] or 0), description)
                   for key, (label, description) in indicators.items() if key in self.summary]
        self.render_metrics(self.dashboard_metrics, metrics)
        health = self.health_text(self.summary)
        self.dashboard.setText(health or ("" if metrics else "Tài khoản chưa được cấp quyền xem chỉ số."))

    def show_matrix(self):
        result = self.call("role_matrix")
        if result is None:
            return
        dialog = staff_dialog(self)
        dialog.setWindowTitle("Ma trận quyền quản trị hệ thống")
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("Quản trị gốc cấp quyền nhóm chức năng khi chỉnh sửa tài khoản."))
        permissions = result["permissions"]
        table = QTableWidget(len(result["rows"]), len(permissions) + 2)
        table.setHorizontalHeaderLabels(["Tài khoản", "Hoạt động", *(
            PERMISSION_LABELS[key] for key in permissions
        )])
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        for i, row in enumerate(result["rows"]):
            name = row["username"] + (" (gốc)" if row["is_superuser"] else "")
            values = [name, "Có" if row["is_active"] else "Không"]
            values.extend("Có" if key in row["permissions"] else "—" for key in permissions)
            for j, value in enumerate(values):
                table.setItem(i, j, QTableWidgetItem(value))
        layout.addWidget(table)
        dialog.resize(1050, 430)
        dialog.exec()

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
        dialog = staff_dialog(self)
        dialog.setWindowTitle("Tài khoản")
        form = QFormLayout(dialog)
        username = QLineEdit(row.get("username", ""))
        email = QLineEdit(row.get("email", ""))
        password = QLineEdit()
        password.setEchoMode(QLineEdit.EchoMode.Password)
        role = QComboBox()
        roles = self.account_options["roles"]
        if row.get("role") in self.account_options["protected_roles"] and not self.summary["root"]:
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
        dialog = staff_dialog(self)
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

    def edit_setting(self, page):
        security = page == "security"
        values = self.call("security") if security else self.pages["settings"].get("values", {})
        values = values or {}
        keys = list(values)
        if not keys:
            return
        labels = [SETTING_LABELS[key] for key in keys]
        label, ok = QInputDialog.getItem(self, "Cấu hình", "Tham số", labels, editable=False)
        if ok:
            key = keys[labels.index(label)]
            item = values[key]
            value, ok = QInputDialog.getInt(self, "Cấu hình", label, item["value"], item["min"], item["max"])
            action = "save_security_setting" if security else "save_setting"
            if ok and self.call(action, {"key": key, "value": value}) is not None and not security:
                self.refresh("settings")

    def revoke(self):
        row = self.selected("sessions")
        if row is None:
            return
        target = row["user_id"]
        if QMessageBox.question(self, "Thu hồi phiên", f"Kết thúc mọi phiên của tài khoản ID {target}?") == QMessageBox.StandardButton.Yes:
            if self.call("revoke_sessions", {"user_id": target}) is not None:
                self.refresh("sessions")

    def edit_backup_hour(self):
        current = self.pages["backups"].get("backup_hour", -1)
        hour, accepted = QInputDialog.getInt(
            self, "Lịch sao lưu", "Giờ sao lưu hằng ngày (0–23 theo giờ cơ sở dữ liệu, -1 để tắt)",
            current, -1, 23,
        )
        if accepted and self.call("save_backup_hour", {"key": "backup_hour", "value": hour}) is not None:
            self.refresh("backups")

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
