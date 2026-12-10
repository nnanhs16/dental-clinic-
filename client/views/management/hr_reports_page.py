"""Báo cáo tình hình nhân sự và Báo cáo điều hành (MOD-07, MOD-08, MOD-09)."""

import csv

from PySide6.QtWidgets import (
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QTableWidget,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import (
    CONTRACT_STATUS_LABELS,
    format_currency,
    make_button,
    make_kpi_card,
    populate_table,
    style_table,
)


class HrReportsPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Báo cáo nhân sự & Điều hành",
            "Thống kê cơ cấu nhân sự, quỹ lương, hiệu suất ca trực và doanh thu dịch vụ.",
            parent,
        )
        self.controller = controller
        self._hr_data = {}
        self._exec_data = {}
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        toolbar = QHBoxLayout()
        refresh_btn = make_button("Làm mới báo cáo", "secondary")
        export_btn = make_button("Xuất CSV nhân sự", "primary")
        refresh_btn.clicked.connect(self.load_data)
        export_btn.clicked.connect(self.export_hr_csv)
        toolbar.addStretch()
        toolbar.addWidget(refresh_btn)
        toolbar.addWidget(export_btn)
        self.add_layout(toolbar)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_hr_tab(), "Báo cáo tình hình nhân sự")
        if self.controller.is_executive():
            self.tabs.addTab(self._build_exec_tab(), "Báo cáo điều hành phòng khám")
        self.add_content(self.tabs)

    def _build_hr_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        kpi_grid = QGridLayout()
        c1, self.total_emp_val, self.total_emp_sub = make_kpi_card("Tổng nhân sự", "0", "Đang làm: 0 | Thử việc: 0", "♧")
        c2, self.payroll_val, self.payroll_sub = make_kpi_card("Quỹ lương cơ bản/tháng", "0 đ", "Nhân sự đang hoạt động", "₫")
        c3, self.shift_rate_val, self.shift_rate_sub = make_kpi_card("Tỷ lệ hoàn thành ca trực", "0%", "Tổng hợp lịch làm việc", "✓")
        kpi_grid.addWidget(c1, 0, 0)
        kpi_grid.addWidget(c2, 0, 1)
        kpi_grid.addWidget(c3, 0, 2)
        layout.addLayout(kpi_grid)

        dept_lbl = QLabel("Thống kê nhân sự theo phòng ban")
        dept_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #172B4D;")
        layout.addWidget(dept_lbl)

        self.dept_table = QTableWidget()
        style_table(self.dept_table, ["Phòng ban", "Tổng NV", "Chính thức", "Thử việc", "Tổng quỹ lương"])
        self.dept_table.setMaximumHeight(190)
        layout.addWidget(self.dept_table)

        staff_lbl = QLabel("Hiệu suất ca trực & Công việc theo nhân viên")
        staff_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #172B4D;")
        layout.addWidget(staff_lbl)

        self.staff_table = QTableWidget()
        style_table(
            self.staff_table,
            ["Mã NV", "Họ và tên", "Phòng ban", "Trạng thái", "Tổng ca", "Hoàn thành ca", "Vắng mặt", "Công việc", "Hoàn thành CV"],
        )
        layout.addWidget(self.staff_table)
        return tab

    def _build_exec_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(12)

        kpi_grid = QGridLayout()
        c1, self.exec_rev_val, self.exec_rev_sub = make_kpi_card("Doanh thu dịch vụ hoàn thành", "0 đ", "Tổng hợp từ lịch khám", "₫")
        c2, self.exec_proc_val, self.exec_proc_sub = make_kpi_card("Chi phí mua sắm đã duyệt", "0 đ", "Đã nhập kho: 0 đ", "▤")
        c3, self.exec_inv_val, self.exec_inv_sub = make_kpi_card("Giá trị tồn kho vật tư", "0 đ", "Cảnh báo tồn thấp: 0", "⚠")
        kpi_grid.addWidget(c1, 0, 0)
        kpi_grid.addWidget(c2, 0, 1)
        kpi_grid.addWidget(c3, 0, 2)
        layout.addLayout(kpi_grid)

        svc_lbl = QLabel("Báo cáo doanh thu ước tính theo dịch vụ")
        svc_lbl.setStyleSheet("font-size: 14px; font-weight: bold; color: #172B4D;")
        layout.addWidget(svc_lbl)

        self.exec_table = QTableWidget()
        style_table(
            self.exec_table,
            ["Dịch vụ", "Tổng lượt đặt", "Hoàn thành", "Đã hủy", "Đơn giá", "Doanh thu ước tính"],
        )
        layout.addWidget(self.exec_table)
        return tab

    def load_data(self):
        hr_res = self.controller.get_hr_report()
        if hr_res["success"]:
            self._hr_data = hr_res["data"] or {}
            summary = self._hr_data.get("summary", {})
            self.total_emp_val.setText(str(summary.get("total_employees", 0)))
            self.total_emp_sub.setText(
                f"Đang làm: {summary.get('active_count', 0)} | "
                f"Thử việc: {summary.get('probation_count', 0)} | "
                f"Nghỉ: {summary.get('resigned_count', 0)}"
            )
            self.payroll_val.setText(format_currency(summary.get("total_payroll", 0)))
            self.shift_rate_val.setText(f"{summary.get('shift_completion_rate', 0)}%")

            dept_rows = [
                [
                    d.get("department", ""),
                    d.get("total_count", 0),
                    d.get("active_count", 0),
                    d.get("probation_count", 0),
                    format_currency(d.get("department_payroll", 0)),
                ]
                for d in self._hr_data.get("by_department", [])
            ]
            populate_table(self.dept_table, dept_rows)

            staff_rows = [
                [
                    s.get("employee_code", ""),
                    s.get("full_name", ""),
                    s.get("department", ""),
                    CONTRACT_STATUS_LABELS.get(s.get("contract_status", ""), s.get("contract_status", "")),
                    s.get("total_shifts", 0),
                    s.get("completed_shifts", 0),
                    s.get("absent_shifts", 0),
                    s.get("total_tasks", 0),
                    s.get("completed_tasks", 0),
                ]
                for s in self._hr_data.get("staff_performance", [])
            ]
            populate_table(self.staff_table, staff_rows)
        else:
            QMessageBox.warning(self, "Báo cáo nhân sự", hr_res["message"])

        if self.controller.is_executive():
            exec_res = self.controller.get_executive_report()
            if exec_res["success"]:
                self._exec_data = exec_res["data"] or {}
                svcs = self._exec_data.get("service_revenue", [])
                total_rev = sum(float(item.get("estimated_revenue") or 0) for item in svcs)
                proc = self._exec_data.get("procurement", {})
                inv = self._exec_data.get("inventory", {})
                rev_info = self._exec_data.get("reviews", {})

                self.exec_rev_val.setText(format_currency(total_rev))
                self.exec_rev_sub.setText(
                    f"Đánh giá TB: {rev_info.get('average_rating', 0)}/5 ({rev_info.get('review_count', 0)} lượt)"
                )
                self.exec_proc_val.setText(format_currency(proc.get("approved_cost", 0)))
                self.exec_proc_sub.setText(
                    f"Đã nhập kho: {format_currency(proc.get('purchased_cost', 0))} | "
                    f"Chờ duyệt: {format_currency(proc.get('pending_cost', 0))}"
                )
                self.exec_inv_val.setText(format_currency(inv.get("inventory_value", 0)))
                self.exec_inv_sub.setText(
                    f"Tổng mặt hàng: {inv.get('total_items', 0)} | Cảnh báo tồn: {inv.get('alert_items', 0)}"
                )

                exec_rows = [
                    [
                        s.get("service_name", ""),
                        s.get("booking_count", 0),
                        s.get("completed_count", 0),
                        s.get("cancelled_count", 0),
                        format_currency(s.get("unit_price", 0)),
                        format_currency(s.get("estimated_revenue", 0)),
                    ]
                    for s in svcs
                ]
                populate_table(self.exec_table, exec_rows)

    def export_hr_csv(self):
        staff = self._hr_data.get("staff_performance") or []
        if not staff:
            QMessageBox.information(self, "Xuất CSV", "Không có dữ liệu nhân sự để xuất.")
            return
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Lưu báo cáo nhân sự CSV",
            "bao_cao_nhan_su.csv",
            "CSV Files (*.csv)",
        )
        if not file_path:
            return
        try:
            with open(file_path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(
                    ["Mã NV", "Họ và tên", "Phòng ban", "Chức vụ", "Trạng thái", "Tổng ca", "Hoàn thành ca", "Vắng mặt", "Công việc", "Hoàn thành CV"]
                )
                for s in staff:
                    writer.writerow(
                        [
                            s.get("employee_code", ""),
                            s.get("full_name", ""),
                            s.get("department", ""),
                            s.get("position_title", ""),
                            s.get("contract_status", ""),
                            s.get("total_shifts", 0),
                            s.get("completed_shifts", 0),
                            s.get("absent_shifts", 0),
                            s.get("total_tasks", 0),
                            s.get("completed_tasks", 0),
                        ]
                    )
            QMessageBox.information(self, "Thành công", f"Đã xuất báo cáo ra:\n{file_path}")
        except OSError as exc:
            QMessageBox.critical(self, "Lỗi xuất file", str(exc))
