
"""Dashboard Quản lý phòng khám (MOD-08)."""

from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QTableWidget,
    QVBoxLayout,
)

from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import (
    ANNOUNCEMENT_CATEGORY_LABELS,
    PRIORITY_LABELS,
    SUPPLY_STATUS_LABELS,
    TASK_STATUS_LABELS,
    make_button,
    make_kpi_card,
    populate_table,
    style_table,
)


class ManagerDashboardPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Dashboard Quản lý phòng khám",
            "Giám sát ca trực hôm nay, lịch hẹn, công việc vận hành và cảnh báo vật tư.",
            parent,
        )
        self.controller = controller
        self.dashboard_data = {}
        self.supply_records = []
        self.task_records = []
        self.announcement_records = []

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        # ================= TOOLBAR =================
        toolbar = QHBoxLayout()

        self.summary_label = QLabel("Tình trạng vận hành phòng khám")
        self.summary_label.setStyleSheet(
            "color: #334155; font-weight: bold;"
        )

        refresh_btn = make_button("Làm mới", "secondary")
        refresh_btn.clicked.connect(self.load_data)

        toolbar.addWidget(self.summary_label)
        toolbar.addStretch()
        toolbar.addWidget(refresh_btn)
        self.add_layout(toolbar)

        # ================= KPI =================
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(12)

        c1, self.appt_val, self.appt_sub = make_kpi_card(
            "Lịch hẹn hôm nay", "0",
            "Chờ: 0 | Đã xác nhận: 0", "▦"
        )
        c2, self.sched_val, self.sched_sub = make_kpi_card(
            "Ca trực hôm nay", "0",
            "Đang/sắp trực: 0", "⏰"
        )
        c3, self.task_val, self.task_sub = make_kpi_card(
            "Công việc đang mở", "0",
            "Hoàn thành: 0", "✓"
        )
        c4, self.sup_val, self.sup_sub = make_kpi_card(
            "Cảnh báo vật tư", "0",
            "Hết hàng: 0 | Chờ duyệt mua: 0", "⚠"
        )

        # Mỗi thẻ có nút xem chi tiết riêng
        self._add_kpi(kpi_grid, c1, "Xem lịch hẹn", self.show_appointments, 0, 0)
        self._add_kpi(kpi_grid, c2, "Xem ca trực", self.show_schedules, 0, 1)
        self._add_kpi(kpi_grid, c3, "Xem công việc", self.show_tasks, 0, 2)
        self._add_kpi(kpi_grid, c4, "Xem cảnh báo", self.show_supplies, 0, 3)

        self.add_layout(kpi_grid)

        # ================= BẢNG VẬT TƯ =================
        middle_row = QHBoxLayout()
        middle_row.setSpacing(16)

        left_box = QVBoxLayout()

        left_header = QHBoxLayout()
        left_title = QLabel("Vật tư sắp hết / hết hàng")
        left_title.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #172B4D;"
        )

        supply_all_btn = make_button("Xem tất cả", "secondary")
        supply_all_btn.clicked.connect(self.show_supplies)

        left_header.addWidget(left_title)
        left_header.addStretch()
        left_header.addWidget(supply_all_btn)

        self.supply_table = QTableWidget()
        style_table(
            self.supply_table,
            ["Mã VT", "Tên vật tư", "Tồn kho", "Tối thiểu", "Trạng thái"]
        )
        self.supply_table.cellClicked.connect(self.on_supply_clicked)

        left_box.addLayout(left_header)
        left_box.addWidget(self.supply_table)

        # ================= BẢNG CÔNG VIỆC =================
        right_box = QVBoxLayout()

        right_header = QHBoxLayout()
        right_title = QLabel("Công việc vận hành cần theo dõi")
        right_title.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #172B4D;"
        )

        task_all_btn = make_button("Xem tất cả", "secondary")
        task_all_btn.clicked.connect(self.show_tasks)

        right_header.addWidget(right_title)
        right_header.addStretch()
        right_header.addWidget(task_all_btn)

        self.task_table = QTableWidget()
        style_table(
            self.task_table,
            ["Công việc", "Phụ trách", "Ưu tiên", "Trạng thái", "Hạn"]
        )
        self.task_table.cellClicked.connect(self.on_task_clicked)

        right_box.addLayout(right_header)
        right_box.addWidget(self.task_table)

        middle_row.addLayout(left_box, 1)
        middle_row.addLayout(right_box, 1)

        self.add_layout(middle_row)

        # ================= THÔNG BÁO =================
        ann_header = QHBoxLayout()

        ann_title = QLabel("Thông báo nội bộ")
        ann_title.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #172B4D;"
        )

        ann_all_btn = make_button("Xem tất cả", "secondary")
        ann_all_btn.clicked.connect(self.show_announcements)

        ann_header.addWidget(ann_title)
        ann_header.addStretch()
        ann_header.addWidget(ann_all_btn)

        self.main_layout.addLayout(ann_header)

        self.ann_table = QTableWidget()
        style_table(
            self.ann_table,
            ["Tiêu đề", "Phân loại", "Đối tượng", "Người đăng", "Ngày tạo"]
        )
        self.ann_table.setMaximumHeight(220)
        self.ann_table.cellClicked.connect(self.on_announcement_clicked)

        self.add_content(self.ann_table)

    # ==================================================
    # TẠO THẺ KPI CÓ NÚT XEM CHI TIẾT
    # ==================================================
    def _add_kpi(self, grid, card, button_text, callback, row, col):
        layout = QVBoxLayout()
        layout.setSpacing(5)

        btn = make_button(button_text, "secondary")
        btn.clicked.connect(callback)

        layout.addWidget(card)
        layout.addWidget(btn)

        grid.addLayout(layout, row, col)

    # ==================================================
    # TẢI DỮ LIỆU DASHBOARD
    # ==================================================
    def load_data(self):
        result = self.controller.get_dashboard_overview()

        if not result["success"]:
            QMessageBox.warning(
                self, "Dashboard Quản lý", result["message"]
            )
            return

        data = result.get("data") or {}
        self.dashboard_data = data

        appt = data.get("appointments", {})
        sched = data.get("schedules", {})
        tasks = data.get("tasks", {})
        sup = data.get("supplies", {})
        proc = data.get("purchase_requests", {})
        emp = data.get("employees", {})

        # KPI lịch hẹn
        self.appt_val.setText(str(appt.get("today_count", 0)))
        self.appt_sub.setText(
            f"Chờ: {appt.get('pending', 0)} | "
            f"Xác nhận: {appt.get('confirmed', 0)} | "
            f"Tổng: {appt.get('total', 0)}"
        )

        # KPI ca trực
        self.sched_val.setText(str(sched.get("today_count", 0)))
        self.sched_sub.setText(
            f"Đang/sắp trực: {sched.get('active_today', 0)} | "
            f"NV hoạt động: {emp.get('active', 0)}"
        )

        # KPI công việc
        open_count = (
            int(tasks.get("pending", 0))
            + int(tasks.get("in_progress", 0))
        )
        self.task_val.setText(str(open_count))
        self.task_sub.setText(
            f"Đang làm: {tasks.get('in_progress', 0)} | "
            f"Hoàn thành: {tasks.get('completed', 0)}"
        )

        # KPI vật tư
        alert_count = (
            int(sup.get("low_stock", 0))
            + int(sup.get("out_of_stock", 0))
        )
        self.sup_val.setText(str(alert_count))
        self.sup_sub.setText(
            f"Hết hàng: {sup.get('out_of_stock', 0)} | "
            f"Đề xuất chờ duyệt: {proc.get('pending', 0)}"
        )

        self.summary_label.setText(
            f"Nhân sự: {emp.get('active', 0)} chính thức, "
            f"{emp.get('probation', 0)} thử việc | "
            f"Tổng mặt hàng vật tư: {sup.get('total_items', 0)}"
        )

        # Lưu dữ liệu gốc để mở chi tiết
        self.supply_records = data.get("low_stock_supplies", [])
        self.task_records = data.get("open_tasks", [])
        self.announcement_records = data.get("announcements", [])

        # Bảng vật tư
        sup_rows = [
            [
                s.get("supply_code", ""),
                s.get("name", ""),
                f"{s.get('quantity', 0)} {s.get('unit', '')}",
                s.get("min_quantity", 0),
                SUPPLY_STATUS_LABELS.get(
                    s.get("status", ""), s.get("status", "")
                ),
            ]
            for s in self.supply_records
        ]
        populate_table(self.supply_table, sup_rows)

        # Bảng công việc
        task_rows = [
            [
                t.get("title", ""),
                t.get("assignee_name") or "Chưa gán",
                PRIORITY_LABELS.get(
                    t.get("priority", ""), t.get("priority", "")
                ),
                TASK_STATUS_LABELS.get(
                    t.get("status", ""), t.get("status", "")
                ),
                str(t.get("due_date") or "—")[:16],
            ]
            for t in self.task_records
        ]
        populate_table(self.task_table, task_rows)

        # Bảng thông báo
        ann_rows = [
            [
                a.get("title", ""),
                ANNOUNCEMENT_CATEGORY_LABELS.get(
                    a.get("category", ""), a.get("category", "")
                ),
                a.get("target_role", "ALL"),
                a.get("author_username", ""),
                str(a.get("created_at", ""))[:16],
            ]
            for a in self.announcement_records
        ]
        populate_table(self.ann_table, ann_rows)

    # ==================================================
    # HIỂN THỊ CHI TIẾT BẢN GHI
    # ==================================================
    def show_record_detail(self, title, record, field_labels=None):
        if not record:
            QMessageBox.information(
                self, title, "Không tìm thấy dữ liệu chi tiết."
            )
            return

        field_labels = field_labels or {}

        lines = []
        for key, value in record.items():
            if value is None or value == "":
                value = "—"

            label = field_labels.get(key, key.replace("_", " ").capitalize())
            lines.append(f"{label}: {value}")

        QMessageBox.information(
            self,
            title,
            "\n".join(lines)
        )

    # ==================================================
    # BẤM VÀO DÒNG VẬT TƯ
    # ==================================================
    def on_supply_clicked(self, row, column):
        if row < 0 or row >= len(self.supply_records):
            return

        record = self.supply_records[row]

        labels = {
            "supply_code": "Mã vật tư",
            "name": "Tên vật tư",
            "category": "Danh mục",
            "unit": "Đơn vị",
            "quantity": "Số lượng tồn",
            "min_quantity": "Số lượng tối thiểu",
            "unit_price": "Đơn giá",
            "supplier_name": "Nhà cung cấp",
            "status": "Trạng thái",
            "note": "Ghi chú",
        }

        self.show_record_detail("Chi tiết vật tư", record, labels)

    # ==================================================
    # BẤM VÀO DÒNG CÔNG VIỆC
    # ==================================================
    def on_task_clicked(self, row, column):
        if row < 0 or row >= len(self.task_records):
            return

        record = self.task_records[row]

        labels = {
            "title": "Tên công việc",
            "description": "Mô tả",
            "assignee_name": "Người phụ trách",
            "assigned_to_employee_id": "Mã nhân viên phụ trách",
            "priority": "Mức ưu tiên",
            "status": "Trạng thái",
            "due_date": "Hạn hoàn thành",
            "created_at": "Ngày tạo",
        }

        self.show_record_detail("Chi tiết công việc", record, labels)

    # ==================================================
    # BẤM VÀO DÒNG THÔNG BÁO
    # ==================================================
    def on_announcement_clicked(self, row, column):
        if row < 0 or row >= len(self.announcement_records):
            return

        record = self.announcement_records[row]

        labels = {
            "title": "Tiêu đề",
            "content": "Nội dung",
            "category": "Phân loại",
            "target_role": "Đối tượng nhận",
            "author_username": "Người đăng",
            "created_at": "Ngày tạo",
            "status": "Trạng thái",
            "is_pinned": "Thông báo ghim",
        }

        self.show_record_detail("Chi tiết thông báo", record, labels)

    # ==================================================
    # XEM CHI TIẾT TỪ CÁC THẺ KPI
    # ==================================================
    def show_appointments(self):
        data = self.dashboard_data.get("appointments", {})

        message = (
            "TỔNG QUAN LỊCH HẸN HÔM NAY\n\n"
            f"Tổng lịch hẹn: {data.get('total', 0)}\n"
            f"Lịch hẹn hôm nay: {data.get('today_count', 0)}\n"
            f"Đang chờ: {data.get('pending', 0)}\n"
            f"Đã xác nhận: {data.get('confirmed', 0)}"
        )

        records = self.dashboard_data.get("today_appointments", [])

        if records:
            message += "\n\nDANH SÁCH LỊCH HẸN:\n"
            for item in records:
                message += (
                    f"\n• {item.get('patient_name', 'Bệnh nhân')}"
                    f" - {item.get('appointment_datetime', '')}"
                    f" - {item.get('status', '')}"
                )

        QMessageBox.information(self, "Chi tiết lịch hẹn", message)

    def show_schedules(self):
        data = self.dashboard_data.get("schedules", {})
        emp = self.dashboard_data.get("employees", {})

        message = (
            "TỔNG QUAN CA TRỰC HÔM NAY\n\n"
            f"Tổng ca trực: {data.get('today_count', 0)}\n"
            f"Đang/sắp trực: {data.get('active_today', 0)}\n"
            f"Nhân viên hoạt động: {emp.get('active', 0)}\n"
            f"Nhân viên thử việc: {emp.get('probation', 0)}"
        )

        records = self.dashboard_data.get("today_schedules", [])

        if records:
            message += "\n\nDANH SÁCH CA TRỰC:\n"
            for item in records:
                message += (
                    f"\n• {item.get('employee_name', 'Nhân viên')}"
                    f" - {item.get('shift_name', '')}"
                    f" - {item.get('start_time', '')}"
                    f" đến {item.get('end_time', '')}"
                )

        QMessageBox.information(self, "Chi tiết ca trực", message)

    def show_tasks(self):
        if not self.task_records:
            QMessageBox.information(
                self, "Công việc vận hành",
                "Hiện chưa có công việc cần theo dõi."
            )
            return

        lines = []
        for index, task in enumerate(self.task_records, 1):
            lines.append(
                f"{index}. {task.get('title', '')}\n"
                f"   Phụ trách: {task.get('assignee_name') or 'Chưa gán'}\n"
                f"   Ưu tiên: {PRIORITY_LABELS.get(task.get('priority', ''), task.get('priority', ''))}\n"
                f"   Trạng thái: {TASK_STATUS_LABELS.get(task.get('status', ''), task.get('status', ''))}\n"
                f"   Hạn: {task.get('due_date') or '—'}"
            )

        QMessageBox.information(
            self,
            "Danh sách công việc đang mở",
            "\n\n".join(lines)
        )

    def show_supplies(self):
        if not self.supply_records:
            QMessageBox.information(
                self, "Cảnh báo vật tư",
                "Hiện không có vật tư sắp hết hoặc hết hàng."
            )
            return

        lines = []
        for index, supply in enumerate(self.supply_records, 1):
            lines.append(
                f"{index}. {supply.get('name', '')}\n"
                f"   Mã: {supply.get('supply_code', '')}\n"
                f"   Tồn kho: {supply.get('quantity', 0)} {supply.get('unit', '')}\n"
                f"   Tối thiểu: {supply.get('min_quantity', 0)}\n"
                f"   Trạng thái: {SUPPLY_STATUS_LABELS.get(supply.get('status', ''), supply.get('status', ''))}"
            )

        QMessageBox.information(
            self,
            "Danh sách vật tư cần chú ý",
            "\n\n".join(lines)
        )

    def show_announcements(self):
        if not self.announcement_records:
            QMessageBox.information(
                self, "Thông báo nội bộ",
                "Hiện chưa có thông báo nội bộ."
            )
            return

        lines = []
        for index, ann in enumerate(self.announcement_records, 1):
            lines.append(
                f"{index}. {ann.get('title', '')}\n"
                f"   Phân loại: {ANNOUNCEMENT_CATEGORY_LABELS.get(ann.get('category', ''), ann.get('category', ''))}\n"
                f"   Đối tượng: {ann.get('target_role', 'ALL')}\n"
                f"   Người đăng: {ann.get('author_username', '')}\n"
                f"   Ngày tạo: {ann.get('created_at', '')}"
            )

        QMessageBox.information(
            self,
            "Danh sách thông báo nội bộ",
            "\n\n".join(lines)
        )
