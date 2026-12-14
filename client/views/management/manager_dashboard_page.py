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
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        toolbar = QHBoxLayout()
        self.summary_label = QLabel("Tình trạng vận hành phòng khám")
        self.summary_label.setStyleSheet("color: #334155; font-weight: bold;")
        refresh_btn = make_button("Làm mới", "secondary")
        refresh_btn.clicked.connect(self.load_data)
        toolbar.addWidget(self.summary_label)
        toolbar.addStretch()
        toolbar.addWidget(refresh_btn)
        self.add_layout(toolbar)

        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(12)
        c1, self.appt_val, self.appt_sub = make_kpi_card("Lịch hẹn hôm nay", "0", "Chờ: 0 | Đã xác nhận: 0", "▦")
        c2, self.sched_val, self.sched_sub = make_kpi_card("Ca trực hôm nay", "0", "Đang/sắp trực: 0", "⏰")
        c3, self.task_val, self.task_sub = make_kpi_card("Công việc đang mở", "0", "Hoàn thành: 0", "✓")
        c4, self.sup_val, self.sup_sub = make_kpi_card("Cảnh báo vật tư", "0", "Hết hàng: 0 | Chờ duyệt mua: 0", "⚠")
        kpi_grid.addWidget(c1, 0, 0)
        kpi_grid.addWidget(c2, 0, 1)
        kpi_grid.addWidget(c3, 0, 2)
        kpi_grid.addWidget(c4, 0, 3)
        self.add_layout(kpi_grid)

        middle_row = QHBoxLayout()
        middle_row.setSpacing(16)

        left_box = QVBoxLayout()
        left_title = QLabel("Vật tư sắp hết / hết hàng")
        left_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #172B4D;")
        self.supply_table = QTableWidget()
        style_table(self.supply_table, ["Mã VT", "Tên vật tư", "Tồn kho", "Tối thiểu", "Trạng thái"])
        left_box.addWidget(left_title)
        left_box.addWidget(self.supply_table)

        right_box = QVBoxLayout()
        right_title = QLabel("Công việc vận hành cần theo dõi")
        right_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #172B4D;")
        self.task_table = QTableWidget()
        style_table(self.task_table, ["Công việc", "Phụ trách", "Ưu tiên", "Trạng thái", "Hạn"])
        right_box.addWidget(right_title)
        right_box.addWidget(self.task_table)

        middle_row.addLayout(left_box, 1)
        middle_row.addLayout(right_box, 1)
        self.add_layout(middle_row)

        ann_title = QLabel("Thông báo nội bộ")
        ann_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #172B4D;")
        self.main_layout.addWidget(ann_title)
        self.ann_table = QTableWidget()
        style_table(self.ann_table, ["Tiêu đề", "Phân loại", "Đối tượng", "Người đăng", "Ngày tạo"])
        self.ann_table.setMaximumHeight(190)
        self.add_content(self.ann_table)

    def load_data(self):
        result = self.controller.get_dashboard_overview()
        if not result["success"]:
            QMessageBox.warning(self, "Dashboard Quản lý", result["message"])
            return

        data = result["data"] or {}
        appt = data.get("appointments", {})
        sched = data.get("schedules", {})
        tasks = data.get("tasks", {})
        sup = data.get("supplies", {})
        proc = data.get("purchase_requests", {})
        emp = data.get("employees", {})

        self.appt_val.setText(str(appt.get("today_count", 0)))
        self.appt_sub.setText(f"Chờ: {appt.get('pending', 0)} | Xác nhận: {appt.get('confirmed', 0)} | Tổng: {appt.get('total', 0)}")

        self.sched_val.setText(str(sched.get("today_count", 0)))
        self.sched_sub.setText(f"Đang/sắp trực: {sched.get('active_today', 0)} | NV hoạt động: {emp.get('active', 0)}")

        open_count = int(tasks.get("pending", 0)) + int(tasks.get("in_progress", 0))
        self.task_val.setText(str(open_count))
        self.task_sub.setText(f"Đang làm: {tasks.get('in_progress', 0)} | Hoàn thành: {tasks.get('completed', 0)}")

        alert_count = int(sup.get("low_stock", 0)) + int(sup.get("out_of_stock", 0))
        self.sup_val.setText(str(alert_count))
        self.sup_sub.setText(f"Hết hàng: {sup.get('out_of_stock', 0)} | Đề xuất chờ duyệt: {proc.get('pending', 0)}")

        self.summary_label.setText(
            f"Nhân sự: {emp.get('active', 0)} chính thức, {emp.get('probation', 0)} thử việc | "
            f"Tổng mặt hàng vật tư: {sup.get('total_items', 0)}"
        )

        sup_rows = [
            [
                s.get("supply_code", ""),
                s.get("name", ""),
                f"{s.get('quantity', 0)} {s.get('unit', '')}",
                s.get("min_quantity", 0),
                SUPPLY_STATUS_LABELS.get(s.get("status", ""), s.get("status", "")),
            ]
            for s in data.get("low_stock_supplies", [])
        ]
        populate_table(self.supply_table, sup_rows)

        task_rows = [
            [
                t.get("title", ""),
                t.get("assignee_name") or "Chưa gán",
                PRIORITY_LABELS.get(t.get("priority", ""), t.get("priority", "")),
                TASK_STATUS_LABELS.get(t.get("status", ""), t.get("status", "")),
                str(t.get("due_date") or "—")[:16],
            ]
            for t in data.get("open_tasks", [])
        ]
        populate_table(self.task_table, task_rows)

        ann_rows = [
            [
                a.get("title", ""),
                ANNOUNCEMENT_CATEGORY_LABELS.get(a.get("category", ""), a.get("category", "")),
                a.get("target_role", "ALL"),
                a.get("author_username", ""),
                str(a.get("created_at", ""))[:16],
            ]
            for a in data.get("announcements", [])
        ]
        populate_table(self.ann_table, ann_rows)
