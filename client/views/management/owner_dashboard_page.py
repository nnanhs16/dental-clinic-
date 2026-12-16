"""Dashboard Chủ phòng khám (MOD-07)."""

from PySide6.QtCore import QDate

from PySide6.QtWidgets import (
    QGridLayout,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QMessageBox,
    QTableWidget,
    QVBoxLayout,
    QWidget,
    QDateEdit,
)

from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import (
    ANNOUNCEMENT_CATEGORY_LABELS,
    URGENCY_LABELS,
    format_currency,
    make_button,
    make_kpi_card,
    populate_table,
    selected_row_id,
    style_table,
)


class OwnerDashboardPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Dashboard Chủ phòng khám",
            "Tổng quan tài chính, hiệu suất dịch vụ, nhân sự và phê duyệt mua sắm.",
            parent,
        )
        self.controller = controller
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        toolbar = QHBoxLayout()
        self.rating_label = QLabel("Đánh giá dịch vụ: —")
        self.rating_label.setStyleSheet("color: #334155; font-weight: bold;")
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDisplayFormat("dd/MM/yyyy")
        self.date_from.setDate(QDate.currentDate().addDays(-30))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDisplayFormat("dd/MM/yyyy")
        self.date_to.setDate(QDate.currentDate())
        refresh_btn = make_button("Làm mới", "secondary")
        refresh_btn.clicked.connect(self.load_data)
        toolbar.addWidget(QLabel("Từ ngày:"))
        toolbar.addWidget(self.date_from)
        toolbar.addWidget(QLabel("Đến ngày:"))
        toolbar.addWidget(self.date_to)
        toolbar.addWidget(self.rating_label)
        toolbar.addStretch()
        toolbar.addWidget(refresh_btn)
        self.add_layout(toolbar)

        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(12)
        c1, self.rev_val, self.rev_sub = make_kpi_card("Doanh thu ước tính", "0 đ", "Lịch hẹn tiềm năng: 0 đ", "₫")
        c2, self.appt_val, self.appt_sub = make_kpi_card("Tổng lịch hẹn", "0", "Hoàn thành: 0 | Hôm nay: 0", "▦")
        c3, self.emp_val, self.emp_sub = make_kpi_card("Nhân sự đang làm việc", "0", "Thử việc: 0 | Tổng: 0", "♧")
        c4, self.proc_val, self.proc_sub = make_kpi_card("Đề xuất chờ duyệt", "0", "Giá trị kho: 0 đ", "▤")
        kpi_grid.addWidget(c1, 0, 0)
        kpi_grid.addWidget(c2, 0, 1)
        kpi_grid.addWidget(c3, 0, 2)
        kpi_grid.addWidget(c4, 0, 3)
        self.add_layout(kpi_grid)

        middle_row = QHBoxLayout()
        middle_row.setSpacing(16)

        left_box = QVBoxLayout()
        left_title = QLabel("Top dịch vụ & Doanh thu ước tính")
        left_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #172B4D;")
        self.services_table = QTableWidget()
        style_table(self.services_table, ["Dịch vụ", "Lượt đặt", "Hoàn thành", "Đơn giá", "Doanh thu"])
        left_box.addWidget(left_title)
        left_box.addWidget(self.services_table)

        right_box = QVBoxLayout()
        right_header = QHBoxLayout()
        right_title = QLabel("Đề xuất mua sắm chờ phê duyệt")
        right_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #172B4D;")
        self.approve_btn = make_button("Phê duyệt", "success")
        self.reject_btn = make_button("Từ chối", "danger")
        self.approve_btn.clicked.connect(lambda: self._quick_review("APPROVED"))
        self.reject_btn.clicked.connect(lambda: self._quick_review("REJECTED"))
        right_header.addWidget(right_title)
        right_header.addStretch()
        right_header.addWidget(self.approve_btn)
        right_header.addWidget(self.reject_btn)
        self.pending_table = QTableWidget()
        style_table(self.pending_table, ["Mã ĐX", "Vật tư", "SL", "Dự toán", "Mức độ", "Người đề xuất"])
        right_box.addLayout(right_header)
        right_box.addWidget(self.pending_table)

        middle_row.addLayout(left_box, 1)
        middle_row.addLayout(right_box, 1)
        self.add_layout(middle_row)

        ann_title = QLabel("Thông báo nội bộ mới nhất")
        ann_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #172B4D;")
        self.main_layout.addWidget(ann_title)
        self.ann_table = QTableWidget()
        style_table(self.ann_table, ["Tiêu đề", "Phân loại", "Đối tượng", "Ghim", "Người đăng", "Ngày tạo"])
        self.ann_table.setMaximumHeight(190)
        self.add_content(self.ann_table)

        if not self.controller.is_executive():
            self.approve_btn.setEnabled(False)
            self.reject_btn.setEnabled(False)

    def load_data(self):
        if self.date_from.date() > self.date_to.date():
            QMessageBox.warning(self, "Khoảng thời gian", "Từ ngày không được lớn hơn đến ngày.")
            return
        filters = {
            "date_from": self.date_from.date().toString("yyyy-MM-dd"),
            "date_to": self.date_to.date().toString("yyyy-MM-dd"),
        }
        result = self.controller.get_dashboard_overview(filters)
        if not result["success"]:
            QMessageBox.warning(self, "Dashboard Chủ phòng khám", result["message"])
            return

        data = result["data"] or {}
        fin = data.get("finance", {})
        appt = data.get("appointments", {})
        emp = data.get("employees", {})
        proc = data.get("purchase_requests", {})
        sup = data.get("supplies", {})
        rev = data.get("reviews", {})

        self.rev_val.setText(format_currency(fin.get("completed_revenue", 0)))
        self.rev_sub.setText(f"Đang chờ/xác nhận: {format_currency(fin.get('pipeline_revenue', 0))}")

        self.appt_val.setText(str(appt.get("total", 0)))
        self.appt_sub.setText(f"Hoàn thành: {appt.get('completed', 0)} | Hôm nay: {appt.get('today_count', 0)}")

        self.emp_val.setText(str(emp.get("active", 0)))
        self.emp_sub.setText(f"Thử việc: {emp.get('probation', 0)} | Tổng: {emp.get('total', 0)}")

        self.proc_val.setText(str(proc.get("pending", 0)))
        self.proc_sub.setText(f"Dự toán chờ: {format_currency(proc.get('pending_cost', 0))} | Kho: {format_currency(sup.get('inventory_value', 0))}")

        self.rating_label.setText(
            f"Đánh giá khách hàng: {rev.get('average_rating', 0)}/5 ({rev.get('count', 0)} lượt) | "
            f"Dịch vụ hoạt động: {fin.get('active_services', 0)}"
        )

        svc_rows = [
            [
                s.get("service_name", ""),
                s.get("booking_count", 0),
                s.get("completed_count", 0),
                format_currency(s.get("unit_price", 0)),
                format_currency(s.get("revenue", 0)),
            ]
            for s in data.get("top_services", [])
        ]
        populate_table(self.services_table, svc_rows)

        pending = data.get("pending_purchases", [])
        pending_rows = [
            [
                p.get("request_code", ""),
                p.get("item_name", ""),
                f"{p.get('requested_quantity', 0)} {p.get('unit', '')}",
                format_currency(p.get("total_estimated_cost", 0)),
                URGENCY_LABELS.get(p.get("urgency", ""), p.get("urgency", "")),
                p.get("requester_username", ""),
            ]
            for p in pending
        ]
        populate_table(self.pending_table, pending_rows, [p.get("id") for p in pending])

        ann_rows = [
            [
                a.get("title", ""),
                ANNOUNCEMENT_CATEGORY_LABELS.get(a.get("category", ""), a.get("category", "")),
                a.get("target_role", "ALL"),
                "Có" if a.get("is_pinned") else "Không",
                a.get("author_username", ""),
                str(a.get("created_at", ""))[:16],
            ]
            for a in data.get("announcements", [])
        ]
        populate_table(self.ann_table, ann_rows)

    def _quick_review(self, new_status):
        req_id = selected_row_id(self.pending_table)
        if not req_id:
            QMessageBox.information(self, "Phê duyệt", "Vui lòng chọn một đề xuất mua sắm chờ duyệt.")
            return
        label = "Ghi chú phê duyệt (không bắt buộc):" if new_status == "APPROVED" else "Lý do từ chối (bắt buộc):"
        note, ok = QInputDialog.getText(self, "Phê duyệt đề xuất mua sắm", label)
        if not ok:
            return
        res = self.controller.review_purchase_request(req_id, new_status, note.strip())
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_data()
        else:
            QMessageBox.warning(self, "Không thành công", res["message"])
