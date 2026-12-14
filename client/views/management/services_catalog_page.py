"""Quản lý danh mục dịch vụ và giá (MOD-07, MOD-08)."""

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QTableWidget,
    QTextEdit,
    QVBoxLayout,
)

from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import (
    format_currency,
    make_button,
    populate_table,
    selected_row_id,
    style_table,
)

SERVICE_CATEGORIES = [
    ("GENERAL", "Khám tổng quát"),
    ("CLEANING", "Vệ sinh / Lấy cao răng"),
    ("COSMETIC", "Thẩm mỹ"),
    ("ORTHODONTICS", "Chỉnh nha / Niềng răng"),
    ("IMPLANT", "Cấy ghép Implant"),
    ("SURGERY", "Tiểu phẫu / Nhổ răng"),
]


class ServiceFormDialog(QDialog):
    def __init__(self, service=None, parent=None):
        super().__init__(parent)
        self.service = service
        self.setWindowTitle("Sửa dịch vụ & giá" if service else "Thêm dịch vụ mới")
        self.setMinimumWidth(420)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_input = QLineEdit()
        self.category_combo = QComboBox()
        for code, label in SERVICE_CATEGORIES:
            self.category_combo.addItem(f"{label} ({code})", code)
        self.price_input = QLineEdit("200000")
        self.duration_input = QLineEdit("30")
        self.active_check = QCheckBox("Đang cung cấp")
        self.active_check.setChecked(True)
        self.desc_input = QTextEdit()
        self.desc_input.setMaximumHeight(90)

        if self.service:
            self.name_input.setText(self.service.get("name", ""))
            idx = self.category_combo.findData(self.service.get("category"))
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
            self.price_input.setText(str(int(float(self.service.get("price") or 0))))
            self.duration_input.setText(str(self.service.get("duration") or 30))
            self.active_check.setChecked(bool(self.service.get("is_active", 1)))
            self.desc_input.setPlainText(self.service.get("description") or "")

        form.addRow("Tên dịch vụ *:", self.name_input)
        form.addRow("Nhóm dịch vụ *:", self.category_combo)
        form.addRow("Giá dịch vụ (VNĐ) *:", self.price_input)
        form.addRow("Thời lượng (phút) *:", self.duration_input)
        form.addRow("Trạng thái:", self.active_check)
        form.addRow("Mô tả:", self.desc_input)

        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_data(self):
        payload = {
            "name": self.name_input.text().strip(),
            "category": self.category_combo.currentData(),
            "price": self.price_input.text().strip() or "0",
            "duration": self.duration_input.text().strip() or "30",
            "is_active": self.active_check.isChecked(),
            "description": self.desc_input.toPlainText().strip(),
        }
        if self.service:
            payload["service_id"] = self.service["id"]
        return payload


class ServicesCatalogPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__(
            "Quản lý danh mục dịch vụ & Giá",
            "Quản lý bảng giá dịch vụ nha khoa, thời lượng thực hiện và trạng thái cung cấp.",
            parent,
        )
        self.controller = controller
        self._services_cache = []
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        bar = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Tìm tên dịch vụ hoặc mô tả...")
        self.category_filter = QComboBox()
        self.category_filter.addItem("Tất cả nhóm", "")
        for code, label in SERVICE_CATEGORIES:
            self.category_filter.addItem(label, code)

        search_btn = make_button("Tìm kiếm", "secondary")
        self.add_btn = make_button("+ Thêm dịch vụ", "primary")
        self.edit_btn = make_button("Sửa giá / Thông tin", "secondary")
        self.toggle_btn = make_button("Bật / Tắt hoạt động", "warning")

        search_btn.clicked.connect(self.load_data)
        self.add_btn.clicked.connect(self.add_service)
        self.edit_btn.clicked.connect(self.edit_service)
        self.toggle_btn.clicked.connect(self.toggle_status)

        bar.addWidget(self.search_input, 1)
        bar.addWidget(self.category_filter)
        bar.addWidget(search_btn)
        bar.addWidget(self.add_btn)
        bar.addWidget(self.edit_btn)
        bar.addWidget(self.toggle_btn)
        self.add_layout(bar)

        self.table = QTableWidget()
        style_table(self.table, ["ID", "Tên dịch vụ", "Nhóm", "Giá niêm yết", "Thời lượng", "Trạng thái", "Mô tả"])
        self.add_content(self.table)

        if not self.controller.is_executive():
            self.add_btn.setEnabled(False)
            self.edit_btn.setEnabled(False)
            self.toggle_btn.setEnabled(False)

    def load_data(self):
        res = self.controller.get_services(
            {
                "search": self.search_input.text().strip(),
                "category": self.category_filter.currentData(),
            }
        )
        if not res["success"]:
            QMessageBox.warning(self, "Dịch vụ", res["message"])
            return
        self._services_cache = res["data"] or []
        cat_map = dict(SERVICE_CATEGORIES)
        rows = [
            [
                s.get("id", ""),
                s.get("name", ""),
                cat_map.get(s.get("category", ""), s.get("category", "")),
                format_currency(s.get("price", 0)),
                f"{s.get('duration', 0)} phút",
                "Đang hoạt động" if s.get("is_active") else "Ngừng cung cấp",
                s.get("description", ""),
            ]
            for s in self._services_cache
        ]
        populate_table(self.table, rows, [s.get("id") for s in self._services_cache])

    def add_service(self):
        dlg = ServiceFormDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.create_service(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_data()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def edit_service(self):
        svc_id = selected_row_id(self.table)
        svc = next((item for item in self._services_cache if item.get("id") == svc_id), None)
        if not svc:
            QMessageBox.information(self, "Dịch vụ", "Vui lòng chọn dịch vụ cần sửa.")
            return
        dlg = ServiceFormDialog(service=svc, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            res = self.controller.update_service(dlg.get_data())
            if res["success"]:
                QMessageBox.information(self, "Thành công", res["message"])
                self.load_data()
            else:
                QMessageBox.warning(self, "Lỗi", res["message"])

    def toggle_status(self):
        svc_id = selected_row_id(self.table)
        if not svc_id:
            QMessageBox.information(self, "Dịch vụ", "Vui lòng chọn dịch vụ cần đổi trạng thái.")
            return
        res = self.controller.toggle_service_status(svc_id)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"])
            self.load_data()
        else:
            QMessageBox.warning(self, "Lỗi", res["message"])
