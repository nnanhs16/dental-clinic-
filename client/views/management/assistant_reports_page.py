"""Management view for equipment and supply reports submitted by assistants."""

from PySide6.QtWidgets import (
    QHBoxLayout,
    QInputDialog,
    QMessageBox,
    QTabWidget,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import (
    make_button,
    populate_table,
    selected_row_id,
    style_table,
)


class AssistantReportsPage(BasePage):
    EQUIPMENT_STATUS_LABELS = {
        "PENDING": "Chờ xử lý",
        "PROCESSING": "Đang xử lý",
        "RESOLVED": "Đã xử lý",
        "REJECTED": "Từ chối",
    }
    SUPPLY_STATUS_LABELS = {
        "PENDING": "Chờ xử lý",
        "PROCESSING": "Đang xử lý",
        "COMPLETED": "Đã xử lý",
        "REJECTED": "Từ chối",
    }
    CONDITION_LABELS = {
        "GOOD": "Tốt",
        "NEEDS_CLEANING": "Cần vệ sinh",
        "DAMAGED": "Hư hỏng",
        "MISSING": "Thất lạc",
    }

    def __init__(self, controller, parent=None):
        super().__init__(
            "Báo cáo & bàn giao của phụ tá",
            "Tiếp nhận báo cáo dụng cụ, vật tư và tra cứu lịch sử bàn giao.",
            parent,
        )
        self.controller = controller
        self.tabs = QTabWidget()
        self._build_ui()
        self.add_content(self.tabs)
        self.load_data()

    def _build_ui(self):
        equipment_tab = QWidget()
        layout = QVBoxLayout(equipment_tab)
        actions = QHBoxLayout()
        refresh = make_button("Làm mới", "secondary")
        update = make_button("Cập nhật trạng thái", "primary")
        refresh.clicked.connect(self.load_equipment_reports)
        update.clicked.connect(self.update_equipment_report)
        actions.addWidget(refresh)
        actions.addWidget(update)
        actions.addStretch()
        layout.addLayout(actions)
        self.equipment_table = QTableWidget()
        style_table(self.equipment_table, [
            "Mã", "Phụ tá", "Lịch hẹn", "Dụng cụ", "Loại", "Số lượng",
            "Mô tả", "Trạng thái", "Ghi chú xử lý", "Ngày gửi",
        ])
        layout.addWidget(self.equipment_table)
        self.tabs.addTab(equipment_tab, "Báo cáo dụng cụ")

        handover_tab = QWidget()
        layout = QVBoxLayout(handover_tab)
        actions = QHBoxLayout()
        refresh = make_button("Làm mới lịch sử", "secondary")
        refresh.clicked.connect(self.load_handovers)
        actions.addWidget(refresh)
        actions.addStretch()
        layout.addLayout(actions)
        self.handover_table = QTableWidget()
        style_table(self.handover_table, [
            "Mã phiếu", "Phụ tá", "Lịch hẹn", "Người nhận", "Ngày bàn giao",
            "Trạng thái", "Danh sách dụng cụ", "Ghi chú",
        ])
        layout.addWidget(self.handover_table)
        self.tabs.addTab(handover_tab, "Bàn giao dụng cụ")

        supply_tab = QWidget()
        layout = QVBoxLayout(supply_tab)
        actions = QHBoxLayout()
        refresh = make_button("Làm mới", "secondary")
        update = make_button("Cập nhật trạng thái", "primary")
        refresh.clicked.connect(self.load_supply_reports)
        update.clicked.connect(self.update_supply_report)
        actions.addWidget(refresh)
        actions.addWidget(update)
        actions.addStretch()
        layout.addLayout(actions)
        self.supply_table = QTableWidget()
        style_table(self.supply_table, [
            "Mã", "Phụ tá", "Vật tư", "Hiện có", "Tối thiểu",
            "Cần bổ sung", "Đơn vị", "Loại", "Mô tả", "Trạng thái",
            "Ghi chú xử lý", "Ngày gửi",
        ])
        layout.addWidget(self.supply_table)
        self.tabs.addTab(supply_tab, "Báo cáo vật tư")
        self.tabs.currentChanged.connect(self._refresh_tab)

    def load_data(self):
        self.load_equipment_reports()
        self.load_handovers()
        self.load_supply_reports()

    def _refresh_tab(self, index):
        {
            0: self.load_equipment_reports,
            1: self.load_handovers,
            2: self.load_supply_reports,
        }.get(index, lambda: None)()

    @staticmethod
    def _load_result(result, title):
        if not result.get("success"):
            QMessageBox.warning(
                None,
                title,
                result.get("message", "Không thể tải dữ liệu."),
            )
            return None
        return result.get("data") or []

    def load_equipment_reports(self):
        rows = self._load_result(
            self.controller.get_assistant_equipment_reports(),
            "Báo cáo dụng cụ",
        )
        if rows is None:
            return
        type_labels = {"MISSING": "Thiếu dụng cụ", "DAMAGED": "Hư hỏng"}
        values = [
            [
                row.get("id", ""),
                row.get("assistant_username", ""),
                row.get("appointment_id") or "—",
                row.get("equipment_name", ""),
                type_labels.get(row.get("report_type"), row.get("report_type", "")),
                row.get("quantity", 0),
                row.get("description", ""),
                self.EQUIPMENT_STATUS_LABELS.get(row.get("status"), row.get("status", "")),
                row.get("resolution_note") or "",
                row.get("created_at") or "",
            ]
            for row in rows
        ]
        populate_table(self.equipment_table, values, [row["id"] for row in rows])

    def load_handovers(self):
        rows = self._load_result(
            self.controller.get_assistant_equipment_handovers(),
            "Bàn giao dụng cụ",
        )
        if rows is None:
            return
        status_labels = {
            "DRAFT": "Chưa xác nhận",
            "COMPLETED": "Đã bàn giao",
            "CANCELLED": "Đã hủy",
        }
        values = []
        for row in rows:
            items = "; ".join(
                "{} x{} ({}){}".format(
                    item.get("equipment_name", ""),
                    item.get("quantity", 0),
                    self.CONDITION_LABELS.get(
                        item.get("condition_status"),
                        item.get("condition_status", ""),
                    ),
                    f": {item.get('note')}" if item.get("note") else "",
                )
                for item in row.get("items", [])
            )
            values.append([
                row.get("id", ""),
                row.get("assistant_username", ""),
                row.get("appointment_id") or "—",
                row.get("receiver_name", ""),
                row.get("confirmed_at") or row.get("handover_date") or row.get("created_at") or "",
                status_labels.get(row.get("status"), row.get("status", "")),
                items,
                row.get("handover_note") or "",
            ])
        populate_table(self.handover_table, values, [row["id"] for row in rows])

    def load_supply_reports(self):
        rows = self._load_result(
            self.controller.get_assistant_supply_reports(),
            "Báo cáo vật tư",
        )
        if rows is None:
            return
        type_labels = {
            "LOW_STOCK": "Sắp hết",
            "OUT_OF_STOCK": "Đã hết",
            "RESTOCK": "Cần bổ sung",
        }
        values = [
            [
                row.get("id", ""),
                row.get("assistant_username", ""),
                row.get("supply_name", ""),
                row.get("current_quantity", 0),
                row.get("minimum_quantity", 0),
                row.get("requested_quantity", 0),
                row.get("unit", ""),
                type_labels.get(row.get("report_type"), row.get("report_type", "")),
                row.get("description") or "",
                self.SUPPLY_STATUS_LABELS.get(row.get("status"), row.get("status", "")),
                row.get("resolution_note") or "",
                row.get("created_at") or "",
            ]
            for row in rows
        ]
        populate_table(self.supply_table, values, [row["id"] for row in rows])

    def _update_report(self, table, status_options, update_call, title, refresh):
        report_id = selected_row_id(table)
        if not report_id:
            QMessageBox.information(self, title, "Vui lòng chọn báo cáo cần xử lý.")
            return
        labels = [label for label, _ in status_options]
        selected, accepted = QInputDialog.getItem(
            self, title, "Trạng thái:", labels, 0, False
        )
        if not accepted:
            return
        status = dict(status_options)[selected]
        note, accepted = QInputDialog.getMultiLineText(
            self, title, "Ghi chú xử lý:", ""
        )
        if not accepted:
            return
        result = update_call(report_id, status, note.strip())
        if result.get("success"):
            QMessageBox.information(
                self, title, result.get("message", "Đã cập nhật trạng thái.")
            )
            refresh()
        else:
            QMessageBox.warning(
                self, title, result.get("message", "Không thể cập nhật báo cáo.")
            )

    def update_equipment_report(self):
        self._update_report(
            self.equipment_table,
            [
                ("Chờ xử lý", "PENDING"),
                ("Đang xử lý", "PROCESSING"),
                ("Đã xử lý", "RESOLVED"),
                ("Từ chối", "REJECTED"),
            ],
            self.controller.update_assistant_equipment_report,
            "Xử lý báo cáo dụng cụ",
            self.load_equipment_reports,
        )

    def update_supply_report(self):
        self._update_report(
            self.supply_table,
            [
                ("Chờ xử lý", "PENDING"),
                ("Đang xử lý", "PROCESSING"),
                ("Đã xử lý", "COMPLETED"),
                ("Từ chối", "REJECTED"),
            ],
            self.controller.update_assistant_supply_report,
            "Xử lý báo cáo vật tư",
            self.load_supply_reports,
        )
