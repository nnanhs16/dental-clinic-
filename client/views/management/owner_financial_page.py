"""C4 - Báo cáo doanh thu và chi phí theo kỳ, xuất Excel định dạng chuyên nghiệp."""
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QDateEdit, QFileDialog, QGridLayout, QHBoxLayout, QLabel,
    QMessageBox, QTableWidget,
)

from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import (
    format_currency, make_button, make_kpi_card, populate_table, style_table,
)


class OwnerFinancialPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Báo cáo doanh thu / chi phí",
            "Báo cáo điều hành theo khoảng thời gian. Dữ liệu chỉ xem và có thể xuất Excel.",
            parent,
        )
        self.controller = controller
        self.data = {}

        bar = QHBoxLayout()
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDisplayFormat("dd/MM/yyyy")
        self.date_from.setDate(QDate.currentDate().addMonths(-1))

        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDisplayFormat("dd/MM/yyyy")
        self.date_to.setDate(QDate.currentDate())

        refresh = make_button("Xem báo cáo", "primary")
        export = make_button("Xuất Excel", "secondary")
        refresh.clicked.connect(self.load_data)
        export.clicked.connect(self.export_excel)

        for widget in (
            QLabel("Từ ngày:"), self.date_from, QLabel("Đến ngày:"),
            self.date_to, refresh, export,
        ):
            bar.addWidget(widget)
        self.add_layout(bar)

        grid = QGridLayout()
        c1, self.revenue, self.revenue_sub = make_kpi_card(
            "Doanh thu hoàn thành", "0 đ", "Theo lịch khám đã hoàn thành", "₫"
        )
        c2, self.pending_cost, self.pending_sub = make_kpi_card(
            "Chi phí chờ duyệt", "0 đ", "Đề xuất đang chờ", "▤"
        )
        c3, self.approved_cost, self.approved_sub = make_kpi_card(
            "Chi phí đã duyệt", "0 đ", "Chưa xác nhận đã mua", "₫"
        )
        c4, self.purchased_cost, self.purchased_sub = make_kpi_card(
            "Chi phí đã mua", "0 đ", "Đã nhập kho", "✓"
        )
        for i, card in enumerate((c1, c2, c3, c4)):
            grid.addWidget(card, 0, i)
        self.add_layout(grid)

        self.table = QTableWidget()
        style_table(
            self.table,
            ["Dịch vụ", "Lượt đặt", "Hoàn thành", "Đã hủy", "Đơn giá", "Doanh thu ước tính"],
        )
        self.add_content(self.table)
        self.load_data()

    def filters(self):
        if self.date_from.date() > self.date_to.date():
            raise ValueError("Từ ngày không được lớn hơn đến ngày.")
        return {
            "date_from": self.date_from.date().toString("yyyy-MM-dd"),
            "date_to": self.date_to.date().toString("yyyy-MM-dd"),
        }

    def load_data(self):
        try:
            filters = self.filters()
        except ValueError as exc:
            QMessageBox.warning(self, "Khoảng thời gian", str(exc))
            return

        res = self.controller.get_executive_report(filters)
        if not res["success"]:
            QMessageBox.warning(self, "Báo cáo", res["message"])
            return

        self.data = res["data"] or {}
        procurement = self.data.get("procurement", {})
        service_rows = self.data.get("service_revenue", [])
        total_revenue = sum(
            float(row.get("estimated_revenue") or 0) for row in service_rows
        )

        self.revenue.setText(format_currency(total_revenue))
        self.pending_cost.setText(format_currency(procurement.get("pending_cost", 0)))
        self.approved_cost.setText(format_currency(procurement.get("approved_cost", 0)))
        self.purchased_cost.setText(format_currency(procurement.get("purchased_cost", 0)))
        self.pending_sub.setText("Đề xuất đang chờ duyệt")
        self.approved_sub.setText("Đã phê duyệt mua sắm")
        self.purchased_sub.setText("Đã xác nhận nhập kho")

        rows = [
            [
                row.get("service_name", ""),
                row.get("booking_count", 0),
                row.get("completed_count", 0),
                row.get("cancelled_count", 0),
                format_currency(row.get("unit_price", 0)),
                format_currency(row.get("estimated_revenue", 0)),
            ]
            for row in service_rows
        ]
        populate_table(self.table, rows)

    @staticmethod
    def _money(value):
        try:
            return float(value or 0)
        except (TypeError, ValueError):
            return 0.0

    def export_excel(self):
        if not self.data:
            QMessageBox.information(
                self, "Xuất Excel", "Chưa có dữ liệu báo cáo. Vui lòng bấm Xem báo cáo trước."
            )
            return

        default_name = (
            f"Bao_cao_doanh_thu_chi_phi_"
            f"{self.date_from.date().toString('yyyyMMdd')}_"
            f"{self.date_to.date().toString('yyyyMMdd')}.xlsx"
        )
        path, _ = QFileDialog.getSaveFileName(
            self, "Xuất báo cáo Excel", default_name, "Excel Workbook (*.xlsx)"
        )
        if not path:
            return
        if not path.lower().endswith(".xlsx"):
            path += ".xlsx"

        try:
            from openpyxl import Workbook
            from openpyxl.chart import BarChart, Reference
            from openpyxl.styles import (
                Alignment, Border, Font, PatternFill, Side,
            )
            from openpyxl.utils import get_column_letter

            wb = Workbook()
            ws = wb.active
            ws.title = "Tổng quan"

            navy = "17365D"
            teal = "258F8A"
            pale_blue = "EAF2F8"
            pale_teal = "E8F5F4"
            pale_green = "E2F0D9"
            pale_red = "FCE4D6"
            light_gray = "F3F6F9"
            white = "FFFFFF"
            dark = "243447"
            muted = "64748B"
            thin_gray = Side(style="thin", color="D7E0E8")
            money_fmt = '#,##0 "₫"'
            integer_fmt = '#,##0'

            date_from = self.date_from.date().toString("dd/MM/yyyy")
            date_to = self.date_to.date().toString("dd/MM/yyyy")
            services = self.data.get("service_revenue", []) or []
            procurement = self.data.get("procurement", {}) or {}
            inventory = self.data.get("inventory", {}) or {}
            reviews = self.data.get("reviews", {}) or {}

            revenue_total = sum(
                self._money(item.get("estimated_revenue")) for item in services
            )
            pending = self._money(procurement.get("pending_cost"))
            approved = self._money(procurement.get("approved_cost"))
            purchased = self._money(procurement.get("purchased_cost"))
            procurement_total = pending + approved + purchased

            # Shared workbook styling helpers.
            def merge_title(sheet, title, subtitle, end_col):
                sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=end_col)
                cell = sheet.cell(1, 1, title)
                cell.fill = PatternFill("solid", fgColor=navy)
                cell.font = Font(name="Calibri", size=18, bold=True, color=white)
                cell.alignment = Alignment(horizontal="center", vertical="center")
                for col in range(1, end_col + 1):
                    sheet.cell(1, col).fill = PatternFill("solid", fgColor=navy)
                sheet.row_dimensions[1].height = 34

                sheet.merge_cells(start_row=2, start_column=1, end_row=2, end_column=end_col)
                sub = sheet.cell(2, 1, subtitle)
                sub.font = Font(name="Calibri", size=10, italic=True, color=muted)
                sub.alignment = Alignment(horizontal="center")
                sheet.row_dimensions[2].height = 22

            def section(sheet, row, title, end_col):
                sheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
                cell = sheet.cell(row, 1, title)
                cell.fill = PatternFill("solid", fgColor=teal)
                cell.font = Font(bold=True, color=white, size=11)
                cell.alignment = Alignment(vertical="center")
                for col in range(1, end_col + 1):
                    sheet.cell(row, col).fill = PatternFill("solid", fgColor=teal)
                sheet.row_dimensions[row].height = 23

            def header_row(sheet, row, labels):
                for col, label in enumerate(labels, 1):
                    cell = sheet.cell(row, col, label)
                    cell.fill = PatternFill("solid", fgColor=navy)
                    cell.font = Font(bold=True, color=white)
                    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                    cell.border = Border(bottom=Side(style="medium", color=teal))
                sheet.row_dimensions[row].height = 30

            def finish_sheet(sheet, widths):
                sheet.sheet_view.showGridLines = False
                for col, width in enumerate(widths, 1):
                    sheet.column_dimensions[get_column_letter(col)].width = width
                sheet.sheet_properties.pageSetUpPr.fitToPage = True
                sheet.page_setup.fitToWidth = 1
                sheet.page_setup.fitToHeight = 0
                sheet.page_setup.orientation = "landscape"
                sheet.page_margins.left = 0.25
                sheet.page_margins.right = 0.25

            # SHEET 1: EXECUTIVE SUMMARY
            merge_title(
                ws, "BÁO CÁO DOANH THU VÀ CHI PHÍ",
                f"PHÒNG KHÁM NHA KHOA  |  Kỳ báo cáo: {date_from} - {date_to}", 4
            )
            section(ws, 4, "I. TỔNG QUAN TÀI CHÍNH", 4)
            header_row(ws, 5, ["CHỈ TIÊU", "GIÁ TRỊ", "CHỈ TIÊU", "GIÁ TRỊ"])
            summary = [
                ("Doanh thu hoàn thành", revenue_total, "Chi phí chờ duyệt", pending),
                ("Chi phí đã duyệt", approved, "Chi phí đã mua", purchased),
                ("Tổng chi phí mua sắm", procurement_total, "Chênh lệch doanh thu - chi phí mua sắm", revenue_total - procurement_total),
            ]
            for row_idx, values in enumerate(summary, 6):
                for col_idx, value in enumerate(values, 1):
                    cell = ws.cell(row_idx, col_idx, value)
                    cell.border = Border(bottom=thin_gray)
                    cell.alignment = Alignment(vertical="center", wrap_text=True)
                    if col_idx in (2, 4):
                        cell.number_format = money_fmt
                        cell.font = Font(bold=True, color=dark)
                    else:
                        cell.font = Font(bold=True, color=muted)
                ws.cell(row_idx, 2).fill = PatternFill("solid", fgColor=pale_green)
                ws.cell(row_idx, 4).fill = PatternFill("solid", fgColor=pale_red if row_idx != 8 else pale_teal)
                ws.row_dimensions[row_idx].height = 25

            section(ws, 10, "II. CHỈ SỐ HOẠT ĐỘNG", 4)
            header_row(ws, 11, ["CHỈ SỐ", "GIÁ TRỊ", "CHỈ SỐ", "GIÁ TRỊ"])
            operational = [
                ("Tổng lượt đặt", sum(int(x.get("booking_count") or 0) for x in services),
                 "Lượt hoàn thành", sum(int(x.get("completed_count") or 0) for x in services)),
                ("Lượt đã hủy", sum(int(x.get("cancelled_count") or 0) for x in services),
                 "Số dịch vụ", len(services)),
                ("Giá trị tồn kho", self._money(inventory.get("inventory_value")),
                 "Mặt hàng cảnh báo", int(inventory.get("alert_items") or 0)),
                ("Số lượt đánh giá", int(reviews.get("review_count") or 0),
                 "Điểm đánh giá trung bình", self._money(reviews.get("average_rating"))),
            ]
            for row_idx, values in enumerate(operational, 12):
                for col_idx, value in enumerate(values, 1):
                    cell = ws.cell(row_idx, col_idx, value)
                    cell.border = Border(bottom=thin_gray)
                    cell.alignment = Alignment(vertical="center")
                    cell.font = Font(color=dark, bold=(col_idx in (2, 4)))
                    if isinstance(value, float) and col_idx in (2, 4):
                        cell.number_format = money_fmt if "Giá trị tồn kho" in str(values) else "0.00"
                    elif isinstance(value, int):
                        cell.number_format = integer_fmt
                    if col_idx in (2, 4):
                        cell.fill = PatternFill("solid", fgColor=light_gray)
                ws.row_dimensions[row_idx].height = 23

            ws.merge_cells("A18:D18")
            ws["A18"] = (
                "Ghi chú: Doanh thu là số ước tính từ lịch khám COMPLETED theo đơn giá dịch vụ hiện tại. "
                "Chi phí là tổng giá trị đề xuất mua sắm theo trạng thái; không phải toàn bộ chi phí vận hành."
            )
            ws["A18"].font = Font(italic=True, size=9, color=muted)
            ws["A18"].alignment = Alignment(wrap_text=True, vertical="center")
            ws.row_dimensions[18].height = 34
            finish_sheet(ws, [38, 22, 43, 22])
            ws.freeze_panes = "A5"
            ws.print_area = "A1:D18"

            # SHEET 2: REVENUE BY SERVICE
            rev_ws = wb.create_sheet("Doanh thu")
            merge_title(
                rev_ws, "CHI TIẾT DOANH THU THEO DỊCH VỤ",
                f"Kỳ báo cáo: {date_from} - {date_to}", 7
            )
            rev_headers = ["STT", "DỊCH VỤ", "LƯỢT ĐẶT", "HOÀN THÀNH", "ĐÃ HỦY", "ĐƠN GIÁ", "DOANH THU ƯỚC TÍNH"]
            section(rev_ws, 4, "DANH SÁCH DỊCH VỤ", 7)
            header_row(rev_ws, 5, rev_headers)
            for idx, item in enumerate(services, 1):
                row = idx + 5
                vals = [
                    idx, item.get("service_name", ""),
                    int(item.get("booking_count") or 0),
                    int(item.get("completed_count") or 0),
                    int(item.get("cancelled_count") or 0),
                    self._money(item.get("unit_price")),
                    self._money(item.get("estimated_revenue")),
                ]
                for col, value in enumerate(vals, 1):
                    cell = rev_ws.cell(row, col, value)
                    cell.border = Border(bottom=thin_gray)
                    cell.alignment = Alignment(vertical="center", horizontal="left" if col == 2 else "right")
                    if col in (6, 7):
                        cell.number_format = money_fmt
                    elif col != 2:
                        cell.number_format = integer_fmt
                    if idx % 2 == 0:
                        cell.fill = PatternFill("solid", fgColor=light_gray)
                rev_ws.row_dimensions[row].height = 22
            total_row = len(services) + 6
            rev_ws.cell(total_row, 2, "TỔNG CỘNG")
            for col in (3, 4, 5, 7):
                letter = get_column_letter(col)
                if services:
                    rev_ws.cell(total_row, col, f"=SUM({letter}6:{letter}{total_row-1})")
                else:
                    rev_ws.cell(total_row, col, 0)
            for col in range(1, 8):
                cell = rev_ws.cell(total_row, col)
                cell.fill = PatternFill("solid", fgColor=pale_teal)
                cell.font = Font(bold=True, color=navy)
                cell.border = Border(top=Side(style="medium", color=teal))
                if col in (6, 7):
                    cell.number_format = money_fmt
            rev_ws.auto_filter.ref = f"A5:G{max(total_row-1, 5)}"
            rev_ws.freeze_panes = "A6"
            finish_sheet(rev_ws, [8, 32, 15, 16, 14, 20, 24])
            rev_ws.print_title_rows = "1:5"

            if services:
                chart = BarChart()
                chart.type = "bar"
                chart.style = 10
                chart.title = "Doanh thu ước tính theo dịch vụ"
                chart.y_axis.title = "Dịch vụ"
                chart.x_axis.title = "Doanh thu (VNĐ)"
                chart.height = 7
                chart.width = 15
                data_ref = Reference(rev_ws, min_col=7, min_row=5, max_row=total_row-1)
                cats_ref = Reference(rev_ws, min_col=2, min_row=6, max_row=total_row-1)
                chart.add_data(data_ref, titles_from_data=True)
                chart.set_categories(cats_ref)
                chart.legend = None
                rev_ws.add_chart(chart, f"A{total_row + 3}")

            # SHEET 3: PROCUREMENT COSTS
            cost_ws = wb.create_sheet("Chi phí mua sắm")
            merge_title(
                cost_ws, "TỔNG HỢP CHI PHÍ MUA SẮM",
                f"Kỳ báo cáo: {date_from} - {date_to}", 4
            )
            section(cost_ws, 4, "CHI PHÍ THEO TRẠNG THÁI ĐỀ XUẤT", 4)
            header_row(cost_ws, 5, ["TRẠNG THÁI", "DIỄN GIẢI", "SỐ TIỀN", "TỶ TRỌNG"])
            cost_items = [
                ("PENDING", "Đang chờ chủ phòng khám phê duyệt", pending),
                ("APPROVED", "Đã phê duyệt, chưa xác nhận đã mua", approved),
                ("PURCHASED", "Đã mua / đã nhập kho", purchased),
            ]
            for idx, (status, desc, amount) in enumerate(cost_items, 6):
                cost_ws.cell(idx, 1, status)
                cost_ws.cell(idx, 2, desc)
                cost_ws.cell(idx, 3, amount).number_format = money_fmt
                cost_ws.cell(idx, 4, f"=IFERROR(C{idx}/$C$9,0)").number_format = "0.0%"
                for col in range(1, 5):
                    cell = cost_ws.cell(idx, col)
                    cell.border = Border(bottom=thin_gray)
                    if idx % 2 == 1:
                        cell.fill = PatternFill("solid", fgColor=light_gray)
            cost_ws["A9"] = "TỔNG CHI PHÍ"
            cost_ws["C9"] = "=SUM(C6:C8)"
            cost_ws["C9"].number_format = money_fmt
            cost_ws["D9"] = "=SUM(D6:D8)"
            cost_ws["D9"].number_format = "0.0%"
            for col in range(1, 5):
                cost_ws.cell(9, col).fill = PatternFill("solid", fgColor=pale_teal)
                cost_ws.cell(9, col).font = Font(bold=True, color=navy)
                cost_ws.cell(9, col).border = Border(top=Side(style="medium", color=teal))
            cost_ws.merge_cells("A12:D12")
            cost_ws["A12"] = (
                "Lưu ý: Các khoản trên phản ánh giá trị đề xuất mua sắm theo trạng thái, "
                "không đại diện cho toàn bộ chi phí vận hành phòng khám."
            )
            cost_ws["A12"].font = Font(italic=True, size=9, color=muted)
            cost_ws["A12"].alignment = Alignment(wrap_text=True)
            cost_ws.row_dimensions[12].height = 32
            finish_sheet(cost_ws, [20, 48, 22, 16])
            cost_ws.freeze_panes = "A6"

            # SHEET 4: INVENTORY & CUSTOMER REVIEWS
            other_ws = wb.create_sheet("Vận hành")
            merge_title(
                other_ws, "CHỈ SỐ VẬN HÀNH BỔ SUNG",
                f"Dữ liệu hệ thống tại thời điểm xuất báo cáo | Kỳ lịch khám: {date_from} - {date_to}", 3
            )
            section(other_ws, 4, "TÌNH HÌNH TỒN KHO", 3)
            header_row(other_ws, 5, ["CHỈ TIÊU", "GIÁ TRỊ", "ĐƠN VỊ"])
            inventory_rows = [
                ("Tổng mặt hàng đang quản lý", int(inventory.get("total_items") or 0), "mặt hàng"),
                ("Mặt hàng cần cảnh báo", int(inventory.get("alert_items") or 0), "mặt hàng"),
                ("Giá trị tồn kho", self._money(inventory.get("inventory_value")), "VNĐ"),
            ]
            for row_idx, values in enumerate(inventory_rows, 6):
                for col, value in enumerate(values, 1):
                    other_ws.cell(row_idx, col, value)
                    other_ws.cell(row_idx, col).border = Border(bottom=thin_gray)
                other_ws.cell(row_idx, 2).number_format = money_fmt if row_idx == 8 else integer_fmt

            section(other_ws, 11, "ĐÁNH GIÁ DỊCH VỤ", 3)
            header_row(other_ws, 12, ["CHỈ TIÊU", "GIÁ TRỊ", "ĐƠN VỊ"])
            other_ws.cell(13, 1, "Số lượt đánh giá")
            other_ws.cell(13, 2, int(reviews.get("review_count") or 0))
            other_ws.cell(13, 3, "lượt")
            other_ws.cell(14, 1, "Điểm đánh giá trung bình")
            other_ws.cell(14, 2, self._money(reviews.get("average_rating")))
            other_ws.cell(14, 2).number_format = "0.00"
            other_ws.cell(14, 3, "/ 5")
            for row_idx in (13, 14):
                for col in range(1, 4):
                    other_ws.cell(row_idx, col).border = Border(bottom=thin_gray)
            finish_sheet(other_ws, [36, 22, 18])
            other_ws.freeze_panes = "A6"

            wb.properties.title = "Báo cáo doanh thu và chi phí"
            wb.properties.subject = f"Kỳ báo cáo {date_from} - {date_to}"
            wb.properties.creator = "Dental Clinic Management System"
            wb.save(path)

            QMessageBox.information(
                self, "Xuất Excel",
                "Đã xuất báo cáo Excel thành công với 4 sheet:\n"
                "• Tổng quan\n• Doanh thu\n• Chi phí mua sắm\n• Vận hành"
            )
        except ImportError:
            QMessageBox.warning(
                self, "Thiếu thư viện",
                "Chức năng xuất Excel cần thư viện openpyxl.\n"
                "Cài đặt bằng lệnh: pip install openpyxl"
            )
        except Exception as exc:
            QMessageBox.warning(self, "Xuất Excel", f"Không thể xuất báo cáo:\n{exc}")
