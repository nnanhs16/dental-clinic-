from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QFormLayout,
    QGroupBox, QLabel, QComboBox, QTableWidget,
    QTableWidgetItem, QPushButton, QSpinBox,
    QDoubleSpinBox, QLineEdit, QMessageBox,
    QHeaderView, QWidget
)

from .accounting_components import AccountingPage


class InvoicePage(AccountingPage):

    create_invoice_requested = Signal(dict)

    def __init__(self):
        super().__init__(
            "Lập hóa đơn",
            "Tạo hóa đơn và ghi nhận thanh toán cho bệnh nhân."
        )

        self.patients = []
        self.services = []

        # ================= THÔNG TIN BỆNH NHÂN =================

        patient_group = QGroupBox("Thông tin bệnh nhân")
        patient_layout = QFormLayout(patient_group)

        self.patient_combo = QComboBox()
        self.patient_combo.addItem("-- Chọn bệnh nhân --", None)

        patient_layout.addRow("Bệnh nhân:", self.patient_combo)

        self.main_layout.addWidget(patient_group)

        # ================= THÊM DỊCH VỤ =================

        service_group = QGroupBox("Thêm dịch vụ")
        service_layout = QHBoxLayout(service_group)

        self.service_combo = QComboBox()

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 100)
        self.quantity_input.setValue(1)

        self.add_service_button = QPushButton("Thêm dịch vụ")
        self.remove_service_button = QPushButton("Xóa dòng")

        service_layout.addWidget(QLabel("Dịch vụ:"))
        service_layout.addWidget(self.service_combo, 3)
        service_layout.addWidget(QLabel("Số lượng:"))
        service_layout.addWidget(self.quantity_input)
        service_layout.addWidget(self.add_service_button)
        service_layout.addWidget(self.remove_service_button)

        self.main_layout.addWidget(service_group)

        # ================= BẢNG DỊCH VỤ =================

        self.service_table = QTableWidget(0, 5)
        self.service_table.setHorizontalHeaderLabels([
            "Mã dịch vụ",
            "Tên dịch vụ",
            "Số lượng",
            "Đơn giá",
            "Thành tiền"
        ])

        self.service_table.setColumnHidden(0, True)
        self.service_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.main_layout.addWidget(self.service_table)

        # ================= TỔNG TIỀN =================

        total_layout = QHBoxLayout()

        self.total_label = QLabel("Tổng tiền: 0 đ")
        self.discount_input = QDoubleSpinBox()
        self.discount_input.setRange(0, 1000000000)
        self.discount_input.setDecimals(0)
        self.discount_input.setSuffix(" đ")

        self.paid_input = QDoubleSpinBox()
        self.paid_input.setRange(0, 1000000000)
        self.paid_input.setDecimals(0)
        self.paid_input.setSuffix(" đ")

        total_layout.addWidget(self.total_label)
        total_layout.addWidget(QLabel("Giảm giá:"))
        total_layout.addWidget(self.discount_input)
        total_layout.addWidget(QLabel("Khách thanh toán:"))
        total_layout.addWidget(self.paid_input)

        self.main_layout.addLayout(total_layout)

        # ================= PHƯƠNG THỨC THANH TOÁN =================

        payment_layout = QHBoxLayout()

        self.payment_method = QComboBox()
        self.payment_method.addItem("Tiền mặt", "CASH")
        self.payment_method.addItem("Chuyển khoản", "BANK_TRANSFER")
        self.payment_method.addItem("Thẻ", "CARD")
        self.payment_method.addItem("Khác", "OTHER")

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("Ghi chú hóa đơn")

        payment_layout.addWidget(QLabel("Phương thức:"))
        payment_layout.addWidget(self.payment_method)
        payment_layout.addWidget(QLabel("Ghi chú:"))
        payment_layout.addWidget(self.note_input)

        self.main_layout.addLayout(payment_layout)

        # ================= NÚT TẠO HÓA ĐƠN =================

        self.create_button = QPushButton("Tạo hóa đơn và ghi nhận thanh toán")
        self.create_button.clicked.connect(self.submit_invoice)

        self.add_service_button.clicked.connect(self.add_service)
        self.remove_service_button.clicked.connect(self.remove_service)

        self.discount_input.valueChanged.connect(self.update_total)
        self.main_layout.addWidget(self.create_button)

        self.main_layout.addStretch()

    # ================= LOAD BỆNH NHÂN =================

    def load_patients(self, patients):
        self.patients = patients or []

        self.patient_combo.clear()
        self.patient_combo.addItem("-- Chọn bệnh nhân --", None)

        for patient in self.patients:
            label = (
                f"{patient.get('patient_code', '')} - "
                f"{patient.get('full_name', '')}"
            )

            self.patient_combo.addItem(label, patient.get("id"))

    # ================= LOAD DỊCH VỤ =================

    def load_services(self, services):
        self.services = services or []

        self.service_combo.clear()
        self.service_combo.addItem("-- Chọn dịch vụ --", None)

        for service in self.services:
            label = (
                f"{service.get('name', '')} - "
                f"{self.money(service.get('price', 0))}"
            )

            self.service_combo.addItem(label, service.get("id"))

    # ================= THÊM DỊCH VỤ =================

    def add_service(self):
        service_id = self.service_combo.currentData()

        if not service_id:
            QMessageBox.warning(
                self, "Thông báo", "Vui lòng chọn dịch vụ."
            )
            return

        service = next(
            (s for s in self.services if s.get("id") == service_id),
            None
        )

        if not service:
            return

        quantity = self.quantity_input.value()

        # Nếu dịch vụ đã tồn tại thì cộng số lượng.
        for row in range(self.service_table.rowCount()):
            if self.service_table.item(row, 0).text() == str(service_id):
                old_quantity = int(
                    self.service_table.item(row, 2).text()
                )
                new_quantity = old_quantity + quantity

                if new_quantity > 100:
                    QMessageBox.warning(
                        self, "Thông báo",
                        "Số lượng không được vượt quá 100."
                    )
                    return

                self.service_table.item(row, 2).setText(str(new_quantity))
                self.update_row_total(row)
                self.update_total()
                return

        row = self.service_table.rowCount()
        self.service_table.insertRow(row)

        price = float(service.get("price") or 0)

        values = [
            str(service_id),
            service.get("name", ""),
            str(quantity),
            self.money(price),
            self.money(price * quantity)
        ]

        for col, value in enumerate(values):
            item = QTableWidgetItem(str(value))
            self.service_table.setItem(row, col, item)

        self.update_total()

    # ================= XÓA DỊCH VỤ =================

    def remove_service(self):
        row = self.service_table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "Thông báo",
                "Vui lòng chọn dòng dịch vụ cần xóa."
            )
            return

        self.service_table.removeRow(row)
        self.update_total()

    # ================= TÍNH TIỀN HIỂN THỊ =================

    def update_row_total(self, row):
        quantity = int(self.service_table.item(row, 2).text())

        service_id = int(self.service_table.item(row, 0).text())

        service = next(
            (s for s in self.services if s.get("id") == service_id),
            None
        )

        if not service:
            return

        price = float(service.get("price") or 0)

        self.service_table.item(row, 4).setText(
            self.money(price * quantity)
        )

    def update_total(self):
        subtotal = 0

        for row in range(self.service_table.rowCount()):
            value = self.service_table.item(row, 4).text()
            subtotal += float(
                value.replace(".", "").replace(" đ", "")
            )

        discount = self.discount_input.value()
        total = max(0, subtotal - discount)

        self.total_label.setText(
            f"Tổng tiền: {self.money(total)}"
        )

        self.paid_input.setMaximum(total)

    # ================= GỬI YÊU CẦU TẠO HÓA ĐƠN =================

    def submit_invoice(self):
        patient_id = self.patient_combo.currentData()

        items = []

        for row in range(self.service_table.rowCount()):
            items.append({
                "service_id": int(
                    self.service_table.item(row, 0).text()
                ),
                "quantity": int(
                    self.service_table.item(row, 2).text()
                )
            })

        if not patient_id:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Vui lòng chọn bệnh nhân."
            )
            return

        if not items:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Vui lòng thêm ít nhất một dịch vụ."
            )
            return

        payload = {
            "patient_id": patient_id,
            "items": items,
            "discount": self.discount_input.value(),
            "paid_amount": self.paid_input.value(),
            "payment_method": self.payment_method.currentData(),
            "note": self.note_input.text().strip()
        }

        self.create_invoice_requested.emit(payload)

    # ================= THÔNG BÁO =================

    def show_error(self, message):
        QMessageBox.critical(self, "Lỗi", str(message))

    def show_success(self, data):
        QMessageBox.information(
            self,
            "Tạo hóa đơn thành công",
            (
                f"Mã hóa đơn: {data.get('invoice_code')}\n"
                f"Mã giao dịch: {data.get('payment_code') or 'Chưa thanh toán'}\n"
                f"Tổng tiền: {self.money(data.get('total_amount', 0))}\n"
                f"Đã thanh toán: {self.money(data.get('paid_amount', 0))}\n"
                f"Công nợ: {self.money(data.get('balance', 0))}\n"
                f"Trạng thái: {data.get('status')}"
            )
        )

    def set_busy(self, busy):
        self.create_button.setEnabled(not busy)
        self.create_button.setText(
            "Đang xử lý..." if busy
            else "Tạo hóa đơn và ghi nhận thanh toán"
        )

    def clear_form(self):
        self.service_table.setRowCount(0)
        self.discount_input.setValue(0)
        self.paid_input.setValue(0)
        self.note_input.clear()
        self.patient_combo.setCurrentIndex(0)
        self.update_total()

    @staticmethod
    def money(value):
        return f"{float(value or 0):,.0f}".replace(",", ".") + " đ"

    def load_data(self):
        # Controller sẽ được gọi thông qua hàm này ở MainWindow.
        if hasattr(self, "controller"):
            self.controller.load_form_data()