"""Quản lý vật tư ở mức quản trị và Phê duyệt đề xuất mua sắm (MOD-07, MOD-08, MOD-09)."""

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QInputDialog,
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
    PURCHASE_STATUS_LABELS,
    SUPPLY_STATUS_LABELS,
    URGENCY_LABELS,
    format_currency,
    make_button,
    populate_table,
    selected_row_id,
    style_table,
)


class SupplyFormDialog(QDialog):
    def __init__(self, supply=None, parent=None):
        super().__init__(parent)
        self.supply = supply
        self.setWindowTitle("Cập nhật vật tư" if supply else "Thêm vật tư mới")
        self.setMinimumWidth(430)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Để trống để tự sinh mã (VT...)")
        self.name_input = QLineEdit()
        self.category_input = QLineEdit("Vật tư tiêu hao")
        self.unit_input = QLineEdit("Hộp")
        self.qty_input = QLineEdit("0")
        self.min_qty_input = QLineEdit("10")
        self.price_input = QLineEdit("0")
        self.supplier_input = QLineEdit()
        self.note_input = QTextEdit()
        self.note_input.setMaximumHeight(70)

        if not self.supply:
            form.addRow("Mã vật tư:", self.code_input)
        else:
            self.code_input.setText(self.supply.get("supply_code", ""))
            self.code_input.setEnabled(False)
            form.addRow("Mã vật tư:", self.code_input)
            self.name_input.setText(self.supply.get("name", ""))
            self.category_input.setText(self.supply.get("category", ""))
            self.unit_input.setText(self.supply.get("unit", ""))
            self.qty_input.setText(str(self.supply.get("quantity", 0)))
            self.min_qty_input.setText(str(self.supply.get("min_quantity", 10)))
            self.price_input.setText(str(int(float(self.supply.get("unit_price") or 0))))
            self.supplier_input.setText(self.supply.get("supplier_name") or "")
            self.note_input.setPlainText(self.supply.get("note") or "")

        form.addRow("Tên vật tư *:", self.name_input)
        form.addRow("Nhóm vật tư *:", self.category_input)
        form.addRow("Đơn vị tính *:", self.unit_input)
        form.addRow("Số lượng tồn *:", self.qty_input)
        form.addRow("Ngưỡng cảnh báo tối thiểu:", self.min_qty_input)
        form.addRow("Đơn giá (VNĐ):", self.price_input)
        form.addRow("Nhà cung cấp:", self.supplier_input)
        form.addRow("Ghi chú:", self.note_input)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        payload = {
            "name": self.name_input.text().strip(),
            "category": self.category_input.text().strip(),
            "unit": self.unit_input.text().strip(),
            "quantity": self.qty_input.text().strip() or "0",
            "min_quantity": self.min_qty_input.text().strip() or "10",
            "unit_price": self.price_input.text().strip() or "0",
            "supplier_name": self.supplier_input.text().strip(),
            "note": self.note_input.toPlainText().strip(),
        }
        if self.supply:
            payload["supply_id"] = self.supply["id"]
        else:
            payload["supply_code"] = self.code_input.text().strip()
        return payload


class PurchaseRequestDialog(QDialog):
    def __init__(self, supplies, parent=None):
        super().__init__(parent)
        self.supplies = supplies
        self.setWindowTitle("Tạo đề xuất mua sắm vật tư")
        self.setMinimumWidth(440)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.supply_combo = QComboBox()
        self.supply_combo.addItem("-- Vật tư mới / ngoài danh mục --", None)
        for s in self.supplies:
            self.supply_combo.addItem(
                f"{s.get('supply_code', '')} - {s.get('name', '')} (Tồn: {s.get('quantity', 0)})",
                s,
            )
        self.supply_combo.currentIndexChanged.connect(self._on_supply_selected)

        self.name_input = QLineEdit()
        self.category_input = QLineEdit("Vật tư tiêu hao")
        self.unit_input = QLineEdit("Hộp")
        self.qty_input = QLineEdit("10")
        self.price_input = QLineEdit("0")
        self.urgency_combo = QComboBox()
        for code, label in URGENCY_LABELS.items():
            self.urgency_combo.addItem(label, code)
        self.urgency_combo.setCurrentIndex(1)
        self.reason_input = QTextEdit()
        self.reason_input.setMaximumHeight(85)

        form.addRow("Chọn vật tư có sẵn:", self.supply_combo)
        form.addRow("Tên vật tư đề xuất *:", self.name_input)
        form.addRow("Nhóm vật tư:", self.category_input)
        form.addRow("Đơn vị tính:", self.unit_input)
        form.addRow("Số lượng đề xuất *:", self.qty_input)
        form.addRow("Đơn giá dự kiến (VNĐ):", self.price_input)
        form.addRow("Mức độ khẩn cấp:", self.urgency_combo)
        form.addRow("Lý do đề xuất *:", self.reason_input)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_supply_selected(self):
        supply = self.supply_combo.currentData()
        if isinstance(supply, dict):
            self.name_input.setText(supply.get("name", ""))
            self.category_input.setText(supply.get("category", ""))
            self.unit_input.setText(supply.get("unit", ""))
            self.price_input.setText(str(int(float(supply.get("unit_price") or 0))))

    def get_data(self):
        supply = self.supply_combo.currentData()
        return {
            "supply_id": supply.get("id") if isinstance(supply, dict) else None,
            "item_name": self.name_input.text().strip(),
            "category": self.category_input.text().strip(),
            "unit": self.unit_input.text().strip(),
            "requested_quantity": self.qty_input.text().strip() or "1",
            "estimated_unit_price": self.price_input.text().strip() or "0",
            "urgency": self.urgency_combo.currentData(),
            "reason": self.reason_input.toPlainText().strip(),
        }


class SuppliesProcurementPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Quản lý vật tư & Đề xuất mua sắm",
            "Theo dõi tồn kho vật tư nha khoa, tạo và phê duyệt đề xuất mua sắm.",
            parent,
        )
        self.controller = controller
        self._supplies_cache = []
        self._requests_cache = []
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_supplies_tab(), "Quản lý vật tư tồn kho")
        self.tabs.addTab(self._build_procurement_tab(), "Đề xuất mua sắm & Phê duyệt")
        self.add_content(self.tabs)

    def _build_supplies_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        bar = QHBoxLayout()
        self.sup_search = QLineEdit()
        self.sup_search.setPlaceholderText("Tìm theo mã, tên vật tư, nhà cung cấp...")
        self.sup_status_filter = QComboBox()
        self.sup_status_filter.addItem("Tất cả trạng thái", "")
        for code, label in SUPPLY_STATUS_LABELS.items():
            self.sup_status_filter.addItem(label, code)

        search_btn = make_button("Tìm kiếm", "secondary")
        self.add_sup_btn = make_button("+ Thêm vật tư", "primary")
        self.edit_sup_btn = make_button("Sửa", "secondary")
        self.adjust_btn = make_button("Nhập / Xuất kho", "warning")

        search_btn.clicked.connect(self.load_supplies)
        self.add_sup_btn.clicked.connect(self.add_supply)
        self.edit_sup_btn.clicked.connect(self.edit_supply)
        self.adjust_btn.clicked.connect(self.adjust_stock)

        bar.addWidget(self.sup_search, 1)
        bar.addWidget(self.sup_status_filter)
        bar.addWidget(search_btn)
        bar.addWidget(self.add_sup_btn)
        bar.addWidget(self.edit_sup_btn)
        bar.addWidget(self.adjust_btn)
        layout.addLayout(bar)

        self.supplies_table = QTableWidget()
        style_table(
            self.supplies_table,
            ["Mã VT", "Tên vật tư", "Nhóm", "ĐVT", "Tồn kho", "Tối thiểu", "Đơn giá", "Nhà cung cấp", "Trạng thái"],
        )
        layout.addWidget(self.supplies_table)

        if not self.controller.is_executive():
            self.add_sup_btn.setEnabled(False)
            self.edit_sup_btn.setEnabled(False)
            self.adjust_btn.setEnabled(False)
        return tab

    def _build_procurement_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(10)

        bar = QHBoxLayout()
        self.req_status_filter = QComboBox()
        self.req_status_filter.addItem("Tất cả trạng thái", "")
        for code, label in PURCHASE_STATUS_LABELS.items():
            self.req_status_filter.addItem(label, code)

        filter_btn = make_button("Lọc", "secondary")
        create_btn = make_button("+ Tạo đề xuất", "primary")
        self.approve_btn = make_button("Phê duyệt", "success")
        self.reject_btn = make_button("Từ chối", "danger")
        self.purchased_btn = make_button("Đã mua & Nhập kho", "warning")

        filter_btn.clicked.connect(self.load_requests)
        create_btn.clicked.connect(self.create_request)
        self.approve_btn.clicked.connect(lambda: self.review_request("APPROVED"))
        self.reject_btn.clicked.connect(lambda: self.review_request("REJECTED"))
        self.purchased_btn.clicked.connect(lambda: self.review_request("PURCHASED"))

        bar.addWidget(self.req_status_filter)
        bar.addWidget(filter_btn)
        bar.addStretch()
        bar.addWidget(create_btn)
        bar.addWidget(self.approve_btn)
        bar.addWidget(self.reject_btn)
        bar.addWidget(self.purchased_btn)
        layout.addLayout(bar)

        self.requests_table = QTableWidget()
        style_table(
            self.requests_table,
            ["Mã ĐX", "Tên vật tư", "SL", "Dự toán", "Khẩn cấp", "Người đề xuất", "Trạng thái", "Người duyệt", "Ghi chú duyệt"],
        )
        layout.addWidget(self.requests_table)

        if not self.controller.is_executive():
            self.approve_btn.setEnabled(False)
            self.reject_btn.setEnabled(False)
            self.purchased_btn.setEnabled(False)
        return tab

    def load_data(self):
        self.load_supplies()
        self.load_requests()

    def load_supplies(self):
        res = self.controller.get_supplies(
            {
                "search": self.sup_search.text().strip(),
                "status": self.sup_status_filter.currentData(),
            }
        )
        if not res["success"]:
            QMessageBox.warning(self, "Vật tư", res["message"])
            return
        self._supplies_cache = res["data"] or []
        rows = [
            [
                s.get("supply_code", ""),
                s.get("name", ""),
                s.get("category", ""),
                s.get("unit", ""),
                s.get("quantity", 0),
                s.get("min_quantity", 0),
                format_currency(s.get("unit_price", 0)),
                s.get("supplier_name", ""),
                SUPPLY_STATUS_LABELS.get(s.get("status", ""), s.get("status", "")),
            ]
            for s in self._supplies_cache
        ]
        populate_table(self.supplies_table, rows, [s.get("id") for s in self._supplies_cache])

    def load_requests(self):
        res = self.controller.get_purchase_requests({"status": self.req_status_filter.currentData()})
        if not res["success"]:
            QMessageBox.warning(self, "Đề xuất mua sắm", res["message"])
            return
        self._requests_cache = res["data"] or []
        rows = [
            [
                r.get("request_code", ""),
                r.get("item_name", ""),
                f"{r.get('requested_quantity', 0)} {r.get('unit', '')}",
                format_currency(r.get("total_estimated_cost", 0)),
                URGENCY_LABELS.get(r.get("urgency", ""), r.get("urgency", "")),
                r.get("requester_name", ""),
                PURCHASE_STATUS_LABELS.get(r.get("status", ""), r.get("status", "")),
                r.get("reviewer_name", ""),
                r.get("review_note", ""),
            ]
            for r in self._requests_cache
        ]
        populate_table(self.requests_table, rows, [r.get("id") for r in self._requests_cache])

    def add_supply(self):
        dlg = SupplyFormDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_supply(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_supplies()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def edit_supply(self):
        sup_id = selected_row_id(self.supplies_table)
        sup = next((item for item in self._supplies_cache if item.get("id") == sup_id), None)
        if not sup:
            QMessageBox.information(self, "Vật tư", "Vui lòng chọn vật tư cần sửa.")
            return
        dlg = SupplyFormDialog(supply=sup, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.update_supply(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_supplies()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def adjust_stock(self):
        sup_id = selected_row_id(self.supplies_table)
        if not sup_id:
            QMessageBox.information(self, "Tồn kho", "Vui lòng chọn vật tư cần điều chỉnh.")
            return
        delta, ok = QInputDialog.getInt(
            self,
            "Điều chỉnh tồn kho",
            "Nhập số lượng thay đổi (+ để nhập kho, - để xuất kho):",
            1,
            -10000,
            10000,
        )
        if not ok or delta == 0:
            return
        res = self.controller.adjust_supply_stock(sup_id, delta)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_supplies()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])

    def create_request(self):
        dlg = PurchaseRequestDialog(self._supplies_cache, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_purchase_request(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_requests()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def review_request(self, new_status):
        req_id = selected_row_id(self.requests_table)
        if not req_id:
            QMessageBox.information(self, "Đề xuất mua sắm", "Vui lòng chọn đề xuất cần xử lý.")
            return
        prompts = {
            "APPROVED": "Ghi chú phê duyệt (tùy chọn):",
            "REJECTED": "Lý do từ chối (bắt buộc):",
            "PURCHASED": "Ghi chú nhập kho (tùy chọn):",
        }
        note, ok = QInputDialog.getText(self, "Xử lý đề xuất mua sắm", prompts[new_status])
        if not ok:
            return
        res = self.controller.review_purchase_request(req_id, new_status, note.strip())
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_data()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])
