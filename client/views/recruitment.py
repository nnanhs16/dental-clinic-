"""Recruitment and manager review screens."""
from datetime import datetime, timedelta

from PySide6.QtCore import QDate, QDateTime, Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (
    QAbstractItemView, QCheckBox, QComboBox, QDateEdit, QDateTimeEdit, QDialogButtonBox,
    QFormLayout, QFrame, QHeaderView, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from client.views.staff_theme import staff_dialog
from client.views.staff_workspace import StaffWorkspace


STATUS = {
    "NEW": "Mới tiếp nhận", "SCHEDULED": "Đã xếp lịch", "PASSED": "Phỏng vấn đạt",
    "FAILED": "Phỏng vấn chưa đạt", "SUBMITTED": "Chờ phê duyệt",
    "APPROVED": "Đã duyệt", "REJECTED": "Từ chối",
}
EVENT_LABELS = {
    "create": "Tạo hồ sơ", "edit": "Cập nhật hồ sơ", "schedule": "Xếp lịch phỏng vấn",
    "result": "Ghi kết quả", "submit": "Chuyển phê duyệt", "review": "Quản lý quyết định",
}
STATUS_COLORS = {
    "SCHEDULED": ("#DBEAFE", "#1D4ED8"), "PASSED": ("#D1FAE5", "#047857"),
    "SUBMITTED": ("#FEF3C7", "#92400E"), "APPROVED": ("#D1FAE5", "#047857"),
    "FAILED": ("#FEE2E2", "#991B1B"), "REJECTED": ("#FEE2E2", "#991B1B"),
}
COLUMNS = {
    "id": "Mã", "full_name": "Ứng viên", "position": "Vị trí", "status": "Trạng thái",
    "interview_at": "Lịch phỏng vấn", "interview_location": "Địa điểm",
}
PROFILE_FIELDS = {
    "full_name": ("Họ tên", 120), "email": ("Email", 254),
    "phone": ("Điện thoại", 25), "position": ("Vị trí ứng tuyển", 100),
}


class StatusFilter(QComboBox):
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.setFocus(Qt.FocusReason.MouseFocusReason)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            if self.rect().contains(event.position().toPoint()):
                self.showPopup()
            return
        super().mouseReleaseEvent(event)


class RecruitmentWindow(StaffWorkspace):
    def __init__(self, model, user):
        super().__init__("MOD-10 · Tuyển dụng", user)
        for key, title in (("recruitment", "Hồ sơ ứng viên"),
                           ("interviews", "Lịch phỏng vấn"), ("approval", "Theo dõi phê duyệt")):
            scope = "" if key == "recruitment" else key
            self.add_workspace_page(key, title, RecruitmentPage(model, scope=scope))
        self.page_changed.connect(lambda key: self.workspace_pages[key][1].load_data())
        self.workspace_pages["recruitment"][1].load_data()


class RecruitmentPage(QWidget):
    def __init__(self, model, *, reviewing=False, can_manage_reviewers=False, scope=""):
        super().__init__()
        self.model = model
        self.reviewing = reviewing
        self.scope = scope
        self.columns = {**COLUMNS, "interviewer": "Người phỏng vấn"} if scope == "interviews" else COLUMNS
        self.rows = []
        self.next_cursor = None
        self.history = [None]
        self.actions = []

        self.setObjectName("staffContent")
        self.setStyleSheet(StaffWorkspace.CONTENT_STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(*(24, 22, 24, 24) if reviewing else (0, 0, 0, 0))
        if reviewing:
            heading = QLabel("Duyệt hồ sơ ứng viên")
            heading.setObjectName("staffTitle")
            layout.addWidget(heading)
        self.status = QLabel()
        self.status.setObjectName("staffStatus")
        self.status.setWordWrap(True)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        layout.addWidget(self.status)
        layout.setSpacing(12)
        self.metrics = QHBoxLayout()
        self.metrics.setSpacing(12)
        layout.addLayout(self.metrics)

        panel = QFrame()
        panel.setObjectName("staffPanel")
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(14, 14, 14, 14)
        panel_layout.setSpacing(10)
        layout.addWidget(panel, 1)
        filters = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Tên, email, vị trí hoặc mã ứng viên")
        self.search.setMaxLength(120)
        self.search.returnPressed.connect(self.reload)
        filters.addWidget(self.search, 1)
        self.status_filter = StatusFilter()
        self.status_filter.addItem("Tất cả trạng thái", "")
        statuses = tuple(STATUS)
        if reviewing:
            statuses = ("SUBMITTED", "APPROVED", "REJECTED")
        elif scope == "approval":
            statuses = ("PASSED", "SUBMITTED", "APPROVED", "REJECTED")
        for value in statuses:
            self.status_filter.addItem(STATUS[value], value)
        if reviewing:
            self.status_filter.setCurrentIndex(self.status_filter.findData("SUBMITTED"))
        self.status_filter.currentIndexChanged.connect(self.reload)
        filters.addWidget(self.status_filter)
        if scope == "interviews":
            self.week = QDateEdit(QDate.currentDate())
            self.week.setCalendarPopup(True)
            self.week.setDisplayFormat("dd/MM/yyyy")
            self.week.setAccessibleName("Chọn ngày trong tuần phỏng vấn")
            filters.addWidget(QLabel("Tuần chứa ngày"))
            filters.addWidget(self.week)
            self.button(filters, "Tuần trước", lambda: self.week.setDate(self.week.date().addDays(-7)))
            self.button(filters, "Tuần sau", lambda: self.week.setDate(self.week.date().addDays(7)))
            self.week.dateChanged.connect(self.reload)
        self.button(filters, "Tìm / Tải lại", self.reload)
        panel_layout.addLayout(filters)

        toolbar = QHBoxLayout()
        if not reviewing and not scope:
            self.button(toolbar, "Thêm ứng viên", self.edit).setProperty("primary", True)
            self.row_action(toolbar, "Sửa hồ sơ", self.edit, {"NEW", "SCHEDULED", "PASSED", "FAILED"})
            self.row_action(toolbar, "Xếp lịch", self.schedule, {"NEW", "SCHEDULED"})
        if not reviewing and scope == "interviews":
            self.row_action(toolbar, "Đổi lịch", self.schedule, {"SCHEDULED"})
            self.row_action(toolbar, "Ghi kết quả", self.result, {"SCHEDULED"})
        if not reviewing and scope == "approval":
            self.row_action(toolbar, "Chuyển phê duyệt", self.submit, {"PASSED"})
        self.row_action(toolbar, "Xem chi tiết", self.detail, set(STATUS))
        toolbar.addStretch()
        if can_manage_reviewers:
            self.button(toolbar, "Quyền quản lý", self.review_permissions)
        panel_layout.addLayout(toolbar)

        self.table = QTableWidget(0, len(self.columns))
        self.table.setHorizontalHeaderLabels(list(self.columns.values()))
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.itemSelectionChanged.connect(self.update_actions)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(36)
        panel_layout.addWidget(self.table, 1)
        footer = QHBoxLayout()
        self.count = QLabel()
        footer.addWidget(self.count)
        footer.addStretch()
        self.previous = self.button(footer, "Trang trước", lambda: self.turn_page(False))
        self.next_page = self.button(footer, "Trang sau", lambda: self.turn_page(True))
        panel_layout.addLayout(footer)
        if reviewing:
            self.build_review_panel(panel_layout)
        self.update_actions()
        self.previous.setEnabled(False)
        self.next_page.setEnabled(False)

    def load_data(self):
        self.reload()

    @staticmethod
    def button(layout, label, callback):
        button = QPushButton(label)
        button.clicked.connect(lambda: callback())
        layout.addWidget(button)
        return button

    def row_action(self, layout, label, callback, statuses):
        def run():
            row = self.selected()
            if row and row["status"] in statuses:
                callback(row)

        self.actions.append((self.button(layout, label, run), statuses))

    def selected(self):
        selected = self.table.selectionModel().selectedRows()
        return self.rows[selected[0].row()] if selected else None

    def update_actions(self):
        row = self.selected()
        for button, statuses in self.actions:
            button.setEnabled(bool(row and row["status"] in statuses))
        if self.reviewing:
            self.update_review_panel(row)

    def review_permissions(self):
        rows = self.request("review_permissions", {})
        if rows is None:
            return
        if not rows:
            self.status.setText("Chưa có tài khoản quản lý đang hoạt động.")
            return
        dialog, form = self.form("Phân quyền tài khoản quản lý")
        manager = QComboBox()
        for row in rows:
            manager.addItem(row["username"], row["id"])
        allowed = QCheckBox("Cho xem và duyệt hồ sơ đã chuyển")
        feedback = QLabel()
        feedback.setWordWrap(True)
        feedback.setTextFormat(Qt.TextFormat.PlainText)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Lưu quyền")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        form.addRow("Tài khoản quản lý", manager)
        form.addRow("Tuyển dụng", allowed)
        delegated = {
            "operations": QCheckBox("Theo dõi hoạt động và công việc"),
            "inventory": QCheckBox("Vật tư và đề xuất mua sắm"),
        }
        for checkbox in delegated.values():
            form.addRow(checkbox)
        form.addRow(feedback)
        form.addRow(buttons)

        def load_selection(index):
            allowed.setChecked(bool(rows[index]["can_review"]))
            for group, checkbox in delegated.items():
                checkbox.setChecked(rows[index]["permissions"].get(group, True))
            feedback.clear()

        def save():
            result = self.request("set_review_permission", {
                "id": manager.currentData(), "can_review": allowed.isChecked(),
                "permissions": {group: checkbox.isChecked() for group, checkbox in delegated.items()},
            })
            if result is None:
                feedback.setText(self.status.text())
                return
            self.status.setText(f"Đã cập nhật quyền cho {manager.currentText()}.")
            dialog.accept()

        manager.currentIndexChanged.connect(load_selection)
        load_selection(0)
        buttons.accepted.connect(save)
        buttons.rejected.connect(dialog.reject)
        dialog.exec()

    def build_review_panel(self, layout):
        panel = QFrame()
        panel.setObjectName("staffPanel")
        body = QVBoxLayout(panel)
        body.setContentsMargins(12, 10, 12, 10)
        self.review_summary = QLabel()
        self.review_summary.setStyleSheet("font-weight: bold;")
        self.review_summary.setTextFormat(Qt.TextFormat.PlainText)
        self.review_summary.setWordWrap(True)
        body.addWidget(self.review_summary)
        self.review_context = QLabel()
        self.review_context.setTextFormat(Qt.TextFormat.PlainText)
        self.review_context.setWordWrap(True)
        body.addWidget(self.review_context)

        self.review_controls = QWidget()
        controls = QHBoxLayout(self.review_controls)
        controls.setContentsMargins(0, 0, 0, 0)
        self.review_note = QLineEdit()
        self.review_note.setMaxLength(500)
        self.review_note.setPlaceholderText("Ghi chú (bắt buộc khi từ chối)")
        self.review_note.setAccessibleName("Ghi chú duyệt hoặc lý do từ chối")
        controls.addWidget(self.review_note, 1)
        self.reject_button = self.button(controls, "Từ chối", lambda: self.decide("REJECTED"))
        self.approve_button = self.button(controls, "Duyệt hồ sơ", lambda: self.decide("APPROVED"))
        self.approve_button.setProperty("primary", True)
        body.addWidget(self.review_controls)
        self.review_candidate_id = None
        layout.addWidget(panel)

    def update_review_panel(self, row):
        candidate_id = row["id"] if row else None
        if candidate_id != self.review_candidate_id:
            self.review_note.clear()
            self.review_candidate_id = candidate_id
        self.review_controls.setVisible(bool(row and row["status"] == "SUBMITTED"))
        if row is None:
            self.review_summary.setText("Chọn hồ sơ để xem và xử lý.")
            self.review_context.clear()
            self.review_context.hide()
            return
        self.review_summary.setText(
            f"#{row['id']} · {row['full_name']} · {row['position']} · {STATUS[row['status']]}"
        )
        interview = row.get("interview_note")
        decision = row.get("review_note")
        context = [f"Nhận xét phỏng vấn: {interview}"] if interview else []
        if decision:
            context.append(f"Ghi chú quyết định: {decision}")
        self.review_context.setText("\n".join(context))
        self.review_context.setVisible(bool(context))

    def decide(self, outcome):
        row = self.selected()
        if not row or row["status"] != "SUBMITTED":
            return
        note = self.review_note.text().strip()
        if outcome == "REJECTED" and not note:
            self.status.setText("Nhập lý do từ chối trước khi lưu quyết định.")
            self.review_note.setFocus()
            return
        payload = {**self.row_data(row), "outcome": outcome, "note": note}
        if self.request("review", payload) is not None:
            message = "Đã duyệt hồ sơ" if outcome == "APPROVED" else "Đã từ chối hồ sơ"
            self.reload()
            self.status.setText(f"{message} #{row['id']} · {row['full_name']}.")

    def request(self, action, data):
        result = self.model.request(action, data)
        if not result.get("success"):
            self.status.setText(result.get("message") or "Không thể xử lý yêu cầu.")
            return None
        return result["data"]

    def reload(self, *_):
        self.load([None])

    def turn_page(self, forward):
        history = [*self.history, self.next_cursor] if forward else self.history[:-1]
        self.load(history)

    def load(self, history):
        query = {"search": self.search.text().strip(), "status": self.status_filter.currentData(),
                 "before_id": history[-1], "scope": self.scope}
        if self.scope == "interviews":
            day = self.week.date()
            query["week_start"] = day.addDays(1 - day.dayOfWeek()).toString("yyyy-MM-dd")
        data = self.request("review_queue" if self.reviewing else "list", query)
        self.table.clearSelection()
        if data is None:
            self.rows = []
            self.table.setRowCount(0)
            self.count.clear()
            StaffWorkspace.render_metrics(self.metrics, [])
            self.previous.setEnabled(False)
            self.next_page.setEnabled(False)
            self.update_actions()
            return
        self.status.clear()
        self.history = history
        self.rows = data["rows"]
        if self.scope == "interviews":
            self.rows.sort(key=lambda row: (row["interview_at"], row["id"]))
        totals = data["totals"]
        if self.reviewing:
            metrics = [(STATUS[key], totals.get(key, 0), "Hồ sơ đã chuyển cho quản lý")
                       for key in ("SUBMITTED", "APPROVED", "REJECTED")]
        else:
            metrics = [("Tổng hồ sơ", sum(totals.values()), "Toàn bộ ứng viên"),
                       (STATUS["SCHEDULED"], totals.get("SCHEDULED", 0), "Hồ sơ có lịch phỏng vấn"),
                       (STATUS["SUBMITTED"], totals.get("SUBMITTED", 0), "Đang chờ quản lý xử lý")]
        StaffWorkspace.render_metrics(self.metrics, metrics)
        self.next_cursor = data["next_before_id"]
        self.table.setRowCount(len(self.rows))
        for i, row in enumerate(self.rows):
            for j, key in enumerate(self.columns):
                value = STATUS[row[key]] if key == "status" else row.get(key)
                item = QTableWidgetItem(str(value) if value is not None else "")
                if key == "status":
                    bg, fg = STATUS_COLORS.get(row[key], ("#F1F5F9", "#475569"))
                    item.setBackground(QBrush(QColor(bg)))
                    item.setForeground(QBrush(QColor(fg)))
                self.table.setItem(i, j, item)
        if self.rows:
            self.count.setText(f"Trang {len(history)} · {len(self.rows)} hồ sơ")
        else:
            self.count.setText("Chưa có hồ sơ chờ duyệt." if self.reviewing and
                               self.status_filter.currentData() == "SUBMITTED" and not self.search.text().strip()
                               else "Không có hồ sơ phù hợp.")
        self.previous.setEnabled(len(history) > 1)
        self.next_page.setEnabled(self.next_cursor is not None)
        self.update_actions()

    def detail(self, row):
        dialog = staff_dialog(self)
        dialog.setWindowTitle(f"Hồ sơ #{row['id']}")
        form = QFormLayout(dialog)
        fields = {**COLUMNS, "email": "Email", "phone": "Điện thoại",
                  "interview_note": "Nhận xét phỏng vấn", "submitted_at": "Chuyển duyệt lúc",
                  "reviewed_at": "Duyệt lúc", "review_note": "Ghi chú phê duyệt"}
        for key, label in fields.items():
            value = STATUS[row[key]] if key == "status" else row.get(key)
            text = QLabel(str(value or "—"))
            text.setWordWrap(True)
            text.setTextFormat(Qt.TextFormat.PlainText)
            text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            form.addRow(label, text)
        history = self.request("history", self.row_data(row))
        timeline = QTableWidget(0, 4)
        timeline.setHorizontalHeaderLabels(["Thời gian", "Thao tác", "Người thực hiện", "Trạng thái"])
        timeline.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        timeline.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        if history is None:
            form.addRow(QLabel("Không tải được lịch sử thao tác."))
        elif not history:
            form.addRow(QLabel("Hồ sơ chưa có lịch sử thao tác được lưu."))
        else:
            timeline.setRowCount(len(history))
            for i, event in enumerate(history):
                values = (event["occurred_at"], EVENT_LABELS[event["action"]],
                          event["username"], STATUS[event["status"]])
                for j, value in enumerate(values):
                    timeline.setItem(i, j, QTableWidgetItem(str(value)))
            form.addRow("Lịch sử thao tác", timeline)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText("Đóng")
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        dialog.resize(740, 530)
        dialog.exec()

    def edit(self, row=None):
        dialog, form = self.form("Sửa hồ sơ" if row else "Thêm ứng viên")
        options = self.request("options", {})
        if options is None:
            return
        entries = {}
        for key, (label, length) in PROFILE_FIELDS.items():
            value = (row or {}).get(key, "")
            field = QLineEdit(value)
            field.setMaxLength(length)
            if key == "position" and options["positions"]:
                choices = StatusFilter()
                values = list(options["positions"])
                if value and value not in values:
                    values.insert(0, value)
                choices.addItems(values)
                if value:
                    choices.setCurrentText(value)
                else:
                    choices.setCurrentIndex(-1)
                    choices.setPlaceholderText("Chọn vị trí tuyển dụng")
                form.addRow(label, choices)
                entries[key] = choices.currentText
            else:
                form.addRow(label, field)
                entries[key] = field.text
        self.save_dialog(dialog, form, "edit" if row else "create", row,
                         lambda: {key: value() for key, value in entries.items()})

    def schedule(self, row):
        dialog, form = self.form("Xếp lịch phỏng vấn")
        start = datetime.now().replace(second=0, microsecond=0)
        start += timedelta(minutes=30 - start.minute % 30)
        if row.get("interview_at"):
            start = max(start, datetime.fromisoformat(row["interview_at"]))
        when = QDateTimeEdit(QDateTime.fromString(start.strftime("%Y-%m-%d %H:%M"), "yyyy-MM-dd HH:mm"))
        when.setCalendarPopup(True)
        when.setDisplayFormat("dd/MM/yyyy HH:mm")
        options = self.request("options", {})
        if not options:
            return
        location = StatusFilter()
        location.setEditable(True)
        location.lineEdit().setMaxLength(160)
        location.addItems(options["rooms"])
        location.setEditText(row.get("interview_location") or "")
        interviewer = StatusFilter()
        for person in options["interviewers"]:
            interviewer.addItem(person["username"], person["id"])
        index = interviewer.findData(row.get("interviewer_id"))
        interviewer.setCurrentIndex(max(0, index))
        form.addRow("Giờ bắt đầu (:00 hoặc :30)", when)
        form.addRow("Người phỏng vấn", interviewer)
        form.addRow("Phòng hoặc liên kết", location)
        self.save_dialog(dialog, form, "schedule", row, lambda: {
            "interview_at": when.dateTime().toString("yyyy-MM-dd HH:mm"),
            "interview_location": location.currentText(),
            "interviewer_id": interviewer.currentData(),
        })

    def result(self, row):
        self.outcome_dialog(row, "result", "Kết quả phỏng vấn", ("PASSED", "FAILED"))

    def outcome_dialog(self, row, action, title, options):
        dialog, form = self.form(title)
        outcome = QComboBox()
        for value in options:
            outcome.addItem(STATUS[value], value)
        note = QLineEdit()
        note.setMaxLength(500)
        form.addRow("Kết quả", outcome)
        form.addRow("Ghi chú", note)
        self.save_dialog(dialog, form, action, row,
                         lambda: {"outcome": outcome.currentData(), "note": note.text()})

    def submit(self, row):
        answer = QMessageBox.question(self, "Chuyển phê duyệt",
                                      f"Chuyển hồ sơ #{row['id']} vào danh sách chờ quản lý duyệt?")
        if answer == QMessageBox.StandardButton.Yes:
            if self.request("submit", self.row_data(row)) is not None:
                self.reload()
                self.status.setText("Đã chuyển hồ sơ cho quản lý.")

    def form(self, title):
        dialog = staff_dialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(480)
        return dialog, QFormLayout(dialog)

    @staticmethod
    def row_data(row):
        return {"id": row["id"], "version": row["version"]} if row else {}

    def save_dialog(self, dialog, form, action, row, payload):
        feedback = QLabel()
        feedback.setTextFormat(Qt.TextFormat.PlainText)
        feedback.setWordWrap(True)
        form.addRow(feedback)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText("Lưu")
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        form.addRow(buttons)

        def save():
            if self.request(action, {**self.row_data(row), **payload()}) is None:
                feedback.setText(self.status.text())
                return
            dialog.accept()
            self.reload()
            self.status.setText("Đã lưu hồ sơ.")

        buttons.accepted.connect(save)
        buttons.rejected.connect(dialog.reject)
        dialog.exec()
