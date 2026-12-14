
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QTextEdit, QComboBox,
    QSpinBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFrame, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class SupplyReportsPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller

        self.setup_ui()
        self.load_data()

    def create_card(self):
        card = QFrame()
        card.setObjectName("contentCard")
        card.setFrameShape(QFrame.Shape.NoFrame)
        return card

    def create_label(self, text):
        label = QLabel(text)
        label.setObjectName("fieldLabel")
        return label

    def setup_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(16, 14, 16, 14)
        root_layout.setSpacing(12)

        # Cuộn nội dung khi cửa sổ có chiều cao nhỏ
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(16)

        # ================= HEADER =================
        title = QLabel("BÁO CÁO VẬT TƯ Y TẾ")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Theo dõi tình trạng vật tư y tế và gửi yêu cầu bổ sung khi cần thiết."
        )
        subtitle.setObjectName("pageSubtitle")

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # ================= FORM CARD =================
        form_card = self.create_card()
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(20, 18, 20, 20)
        form_layout.setSpacing(16)

        form_title = QLabel("THÔNG TIN VẬT TƯ")
        form_title.setObjectName("sectionTitle")
        form_layout.addWidget(form_title)

        fields_layout = QGridLayout()
        fields_layout.setHorizontalSpacing(22)
        fields_layout.setVerticalSpacing(14)

        # Tên vật tư
        self.supply_name_input = QLineEdit()
        self.supply_name_input.setPlaceholderText("Nhập tên vật tư y tế...")

        # Đơn vị tính
        self.unit_input = QLineEdit()
        self.unit_input.setPlaceholderText("Ví dụ: hộp, chiếc, cuộn, chai...")

        # Số lượng hiện tại
        self.current_quantity_input = QSpinBox()
        self.current_quantity_input.setRange(0, 999999)
        self.current_quantity_input.setValue(0)
        self.current_quantity_input.setMinimumHeight(38)

        # Mức tồn kho tối thiểu
        self.minimum_quantity_input = QSpinBox()
        self.minimum_quantity_input.setRange(0, 999999)
        self.minimum_quantity_input.setValue(5)
        self.minimum_quantity_input.setMinimumHeight(38)

        # Số lượng đề nghị
        self.requested_quantity_input = QSpinBox()
        self.requested_quantity_input.setRange(1, 999999)
        self.requested_quantity_input.setValue(10)
        self.requested_quantity_input.setMinimumHeight(38)

        # Loại báo cáo
        self.report_type_combo = QComboBox()
        self.report_type_combo.addItem("Sắp hết vật tư", "LOW_STOCK")
        self.report_type_combo.addItem("Đã hết vật tư", "OUT_OF_STOCK")
        self.report_type_combo.addItem("Đề nghị bổ sung", "RESTOCK")

        # Mô tả
        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText(
            "Mô tả tình trạng hoặc lý do cần bổ sung vật tư..."
        )
        self.description_input.setFixedHeight(75)

        fields = [
            ("Tên vật tư", self.supply_name_input),
            ("Đơn vị tính", self.unit_input),
            ("Số lượng hiện tại", self.current_quantity_input),
            ("Mức tồn kho tối thiểu", self.minimum_quantity_input),
            ("Số lượng đề nghị bổ sung", self.requested_quantity_input),
            ("Loại báo cáo", self.report_type_combo),
        ]

        for index, (label_text, widget) in enumerate(fields):
            row = index // 2
            col = (index % 2) * 2

            fields_layout.addWidget(
                self.create_label(label_text), row * 2, col
            )
            fields_layout.addWidget(widget, row * 2 + 1, col)

        # Mô tả chiếm toàn bộ chiều ngang
        description_row = 6
        fields_layout.addWidget(
            self.create_label("Mô tả"), description_row, 0, 1, 4
        )
        fields_layout.addWidget(
            self.description_input, description_row + 1, 0, 1, 4
        )

        fields_layout.setColumnStretch(1, 1)
        fields_layout.setColumnStretch(3, 1)

        form_layout.addLayout(fields_layout)

        # Ghi chú
        note = QLabel(
            "Lưu ý: Khi chọn loại báo cáo 'Đã hết vật tư', "
            "số lượng hiện tại sẽ tự động được đặt bằng 0."
        )
        note.setObjectName("helperText")
        note.setWordWrap(True)
        form_layout.addWidget(note)

        main_layout.addWidget(form_card)

        # ================= BUTTONS =================
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.submit_button = QPushButton("Gửi báo cáo")
        self.submit_button.setObjectName("primaryButton")
        self.submit_button.setMinimumHeight(42)

        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.setObjectName("secondaryButton")
        self.refresh_button.setMinimumHeight(42)

        button_layout.addWidget(self.submit_button)
        button_layout.addWidget(self.refresh_button)
        button_layout.addStretch()

        main_layout.addLayout(button_layout)

        # ================= HISTORY CARD =================
        history_card = self.create_card()
        history_layout = QVBoxLayout(history_card)
        history_layout.setContentsMargins(20, 18, 20, 18)
        history_layout.setSpacing(12)

        history_header = QHBoxLayout()

        history_title = QLabel("LỊCH SỬ BÁO CÁO VẬT TƯ")
        history_title.setObjectName("sectionTitle")

        history_header.addWidget(history_title)
        history_header.addStretch()

        history_layout.addLayout(history_header)

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Mã",
            "Tên vật tư",
            "Hiện có",
            "Tối thiểu",
            "Đề nghị",
            "Đơn vị",
            "Loại báo cáo",
            "Trạng thái",
            "Ghi chú xử lý",
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(260)
        self.table.verticalHeader().setDefaultSectionSize(40)

        history_layout.addWidget(self.table)
        main_layout.addWidget(history_card)

        main_layout.addStretch()

        scroll.setWidget(content)
        root_layout.addWidget(scroll)

        # ================= EVENTS =================
        self.submit_button.clicked.connect(self.submit_report)
        self.refresh_button.clicked.connect(self.load_data)

        self.report_type_combo.currentIndexChanged.connect(
            self.handle_report_type_changed
        )
        self.handle_report_type_changed()

        # ================= STYLE =================
        self.setStyleSheet("""
            QWidget {
                font-family: "Segoe UI";
                font-size: 13px;
                color: #334155;
            }

            QWidget#contentCard {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }

            QLabel#pageTitle {
                color: #172B4D;
                font-size: 23px;
                font-weight: bold;
            }

            QLabel#pageSubtitle {
                color: #64748B;
                font-size: 13px;
            }

            QLabel#sectionTitle {
                color: #172B4D;
                font-size: 16px;
                font-weight: bold;
            }

            QLabel#fieldLabel {
                color: #475569;
                font-size: 12px;
                font-weight: bold;
                border: none;
            }

            QLabel#helperText {
                color: #64748B;
                font-size: 12px;
                padding: 8px 10px;
                background-color: #F1F5F9;
                border-radius: 6px;
            }

            QLineEdit, QComboBox, QSpinBox, QTextEdit {
                background-color: #FFFFFF;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 8px 10px;
                color: #334155;
                min-height: 20px;
            }

            QLineEdit:focus, QComboBox:focus,
            QSpinBox:focus, QTextEdit:focus {
                border: 1px solid #258F8A;
            }

            QLineEdit:disabled, QSpinBox:disabled {
                background-color: #F1F5F9;
                color: #94A3B8;
            }

            QComboBox {
                padding-right: 20px;
            }

            QPushButton {
                border-radius: 7px;
                padding: 8px 18px;
                font-weight: bold;
            }

            QPushButton#primaryButton {
                background-color: #258F8A;
                color: white;
                border: none;
            }

            QPushButton#primaryButton:hover {
                background-color: #1D746F;
            }

            QPushButton#secondaryButton {
                background-color: #FFFFFF;
                color: #334155;
                border: 1px solid #CBD5E1;
            }

            QPushButton#secondaryButton:hover {
                background-color: #F1F5F9;
            }

            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 7px;
                gridline-color: transparent;
                selection-background-color: #E0F2F1;
                selection-color: #172B4D;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #334155;
                padding: 11px 6px;
                font-weight: bold;
                border: none;
                border-bottom: 1px solid #E2E8F0;
            }

            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

    def handle_report_type_changed(self):
        report_type = self.report_type_combo.currentData()

        # Khi hết vật tư, số lượng hiện tại phải bằng 0
        if report_type == "OUT_OF_STOCK":
            self.current_quantity_input.setValue(0)
            self.current_quantity_input.setEnabled(False)
        else:
            self.current_quantity_input.setEnabled(True)

    def submit_report(self):
        supply_name = self.supply_name_input.text().strip()
        unit = self.unit_input.text().strip()

        if not supply_name or not unit:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập tên vật tư và đơn vị tính."
            )
            return

        current_quantity = self.current_quantity_input.value()
        minimum_quantity = self.minimum_quantity_input.value()
        requested_quantity = self.requested_quantity_input.value()
        report_type = self.report_type_combo.currentData()

        if report_type == "LOW_STOCK" and current_quantity == 0:
            QMessageBox.warning(
                self,
                "Không hợp lệ",
                "Vật tư có số lượng bằng 0 nên chọn loại báo cáo Hết vật tư."
            )
            return

        if requested_quantity <= 0:
            QMessageBox.warning(
                self,
                "Không hợp lệ",
                "Số lượng đề nghị bổ sung phải lớn hơn 0."
            )
            return

        data = {
            "supply_name": supply_name,
            "current_quantity": current_quantity,
            "minimum_quantity": minimum_quantity,
            "requested_quantity": requested_quantity,
            "unit": unit,
            "report_type": report_type,
            "description": self.description_input.toPlainText().strip()
        }

        result = self.assistant_controller.create_supply_report(data)

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Gửi báo cáo thất bại",
                result.get("message", "Không thể gửi báo cáo vật tư.")
            )
            return

        QMessageBox.information(
            self,
            "Thành công",
            "Đã gửi báo cáo vật tư y tế thành công."
        )

        self.supply_name_input.clear()
        self.unit_input.clear()
        self.current_quantity_input.setValue(0)
        self.minimum_quantity_input.setValue(5)
        self.requested_quantity_input.setValue(10)
        self.description_input.clear()
        self.report_type_combo.setCurrentIndex(0)

        self.load_data()

    def load_data(self):
        result = self.assistant_controller.get_supply_reports()

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Lỗi tải dữ liệu",
                result.get("message", "Không thể tải báo cáo vật tư.")
            )
            return

        rows = result.get("data", [])

        if not isinstance(rows, list):
            rows = []

        self.table.setRowCount(len(rows))

        report_type_labels = {
            "LOW_STOCK": "Sắp hết",
            "OUT_OF_STOCK": "Đã hết",
            "RESTOCK": "Đề nghị bổ sung"
        }

        status_labels = {
            "PENDING": "Chờ xử lý",
            "PROCESSING": "Đang xử lý",
            "COMPLETED": "Đã hoàn thành",
            "REJECTED": "Từ chối"
        }

        status_colors = {
            "PENDING": "#D97706",
            "PROCESSING": "#2563EB",
            "COMPLETED": "#059669",
            "REJECTED": "#DC2626"
        }

        for row_index, row in enumerate(rows):
            report_type = row.get("report_type", "")
            status = row.get("status", "")

            values = [
                row.get("id", ""),
                row.get("supply_name", ""),
                row.get("current_quantity", ""),
                row.get("minimum_quantity", ""),
                row.get("requested_quantity", ""),
                row.get("unit", ""),
                report_type_labels.get(report_type, report_type),
                status_labels.get(status, status),
                row.get("resolution_note") or "",
            ]

            for col, value in enumerate(values):
                item = QTableWidgetItem(str(value if value is not None else ""))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if col == 7:
                    item.setForeground(
                        QColor(status_colors.get(status, "#64748B"))
                    )
                    item.setFont(
                        self.font()
                    )

                self.table.setItem(row_index, col, item)
