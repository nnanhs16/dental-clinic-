
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QComboBox,
    QSpinBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFormLayout,
    QAbstractItemView, QFrame, QScrollArea
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class EquipmentReportsPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller

        self.setup_ui()
        self.load_data()

    def create_card(self, title, description=None):
        card = QFrame()
        card.setObjectName("contentCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(12)

        heading = QLabel(title)
        heading.setObjectName("sectionTitle")
        layout.addWidget(heading)

        if description:
            desc = QLabel(description)
            desc.setObjectName("sectionDescription")
            layout.addWidget(desc)

        return card, layout

    def setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 8, 12, 8)
        root.setSpacing(14)

        # HEADER
        header = QHBoxLayout()

        title_area = QVBoxLayout()

        title = QLabel("Báo cáo dụng cụ")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Ghi nhận và theo dõi tình trạng dụng cụ thiếu hoặc hư hỏng."
        )
        subtitle.setObjectName("pageSubtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        header.addLayout(title_area)
        header.addStretch()

        self.refresh_button = QPushButton("↻  Làm mới")
        self.refresh_button.setObjectName("secondaryButton")
        self.refresh_button.setMinimumHeight(38)

        header.addWidget(self.refresh_button)
        root.addLayout(header)

        # SCROLL CONTENT
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(2, 4, 8, 8)
        content_layout.setSpacing(14)

        scroll.setWidget(content)
        root.addWidget(scroll)

        # FORM CARD
        form_card, form_layout = self.create_card(
            "Thông tin báo cáo",
            "Nhập thông tin dụng cụ cần báo cáo để quản lý tiếp nhận và xử lý."
        )

        form = QFormLayout()
        form.setHorizontalSpacing(20)
        form.setVerticalSpacing(12)

        self.equipment_name_input = QLineEdit()
        self.equipment_name_input.setPlaceholderText(
            "Ví dụ: Kìm nha khoa, gương khám..."
        )

        self.report_type_combo = QComboBox()
        self.report_type_combo.addItem(
            "Thiếu dụng cụ", "MISSING"
        )
        self.report_type_combo.addItem(
            "Dụng cụ hư hỏng", "DAMAGED"
        )

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 9999)
        self.quantity_input.setValue(1)

        self.appointment_input = QLineEdit()
        self.appointment_input.setPlaceholderText(
            "Nhập mã lịch hẹn nếu có"
        )

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText(
            "Mô tả tình trạng, nguyên nhân hoặc vị trí phát hiện..."
        )
        self.description_input.setMaximumHeight(85)

        form.addRow("Tên dụng cụ", self.equipment_name_input)
        form.addRow("Loại báo cáo", self.report_type_combo)
        form.addRow("Số lượng", self.quantity_input)
        form.addRow("Mã lịch hẹn", self.appointment_input)
        form.addRow("Mô tả tình trạng", self.description_input)

        form_layout.addLayout(form)

        # SUBMIT BUTTON
        button_layout = QHBoxLayout()

        self.submit_button = QPushButton("Gửi báo cáo")
        self.submit_button.setObjectName("primaryButton")
        self.submit_button.setMinimumHeight(42)

        button_layout.addWidget(self.submit_button)
        button_layout.addStretch()

        form_layout.addLayout(button_layout)
        content_layout.addWidget(form_card)

        # HISTORY CARD
        history_card, history_layout = self.create_card(
            "Lịch sử báo cáo",
            "Theo dõi các báo cáo đã gửi và trạng thái xử lý từ phía quản lý."
        )

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Mã báo cáo",
            "Lịch hẹn",
            "Tên dụng cụ",
            "Loại báo cáo",
            "Số lượng",
            "Trạng thái",
            "Ghi chú xử lý",
            "Ngày tạo"
        ])

        self.configure_table(self.table)
        self.table.setMinimumHeight(280)

        history_layout.addWidget(self.table)
        content_layout.addWidget(history_card)
        content_layout.addStretch()

        # EVENTS
        self.submit_button.clicked.connect(self.submit_report)
        self.refresh_button.clicked.connect(self.load_data)

        # STYLE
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
                font-size: 25px;
                font-weight: 700;
            }

            QLabel#pageSubtitle {
                color: #64748B;
                font-size: 13px;
            }

            QLabel#sectionTitle {
                color: #172B4D;
                font-size: 16px;
                font-weight: 700;
                border: none;
            }

            QLabel#sectionDescription {
                color: #94A3B8;
                font-size: 12px;
                border: none;
            }

            QLineEdit, QComboBox, QSpinBox, QTextEdit {
                background-color: #F8FAFC;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding: 9px;
                min-height: 20px;
                selection-background-color: #258F8A;
            }

            QLineEdit:focus, QComboBox:focus,
            QSpinBox:focus, QTextEdit:focus {
                border: 1px solid #258F8A;
                background-color: #FFFFFF;
            }

            QPushButton {
                border-radius: 7px;
                padding: 9px 16px;
                font-weight: 600;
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
                gridline-color: #F1F5F9;
                selection-background-color: #DDF3EF;
                selection-color: #172B4D;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #334155;
                padding: 10px 7px;
                font-weight: 700;
                border: none;
                border-bottom: 1px solid #E2E8F0;
            }

            QTableWidget::item {
                padding: 7px;
            }

            QScrollArea {
                border: none;
                background: transparent;
            }

            QScrollBar:vertical {
                background: #F1F5F9;
                width: 8px;
                border-radius: 4px;
            }

            QScrollBar::handle:vertical {
                background: #CBD5E1;
                border-radius: 4px;
                min-height: 25px;
            }
        """)

    def configure_table(self, table):
        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(40)

    @staticmethod
    def get_value(row, key, default=""):
        return row.get(key, default) if isinstance(row, dict) else default

    def submit_report(self):
        equipment_name = self.equipment_name_input.text().strip()
        description = self.description_input.toPlainText().strip()

        if not equipment_name:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Vui lòng nhập tên dụng cụ."
            )
            return

        if not description:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Vui lòng mô tả tình trạng dụng cụ."
            )
            return

        appointment_text = self.appointment_input.text().strip()

        try:
            appointment_id = (
                int(appointment_text) if appointment_text else None
            )
        except ValueError:
            QMessageBox.warning(
                self, "Không hợp lệ",
                "Mã lịch hẹn phải là số nguyên."
            )
            return

        data = {
            "equipment_name": equipment_name,
            "report_type": self.report_type_combo.currentData(),
            "quantity": self.quantity_input.value(),
            "description": description,
            "appointment_id": appointment_id,
        }

        result = self.assistant_controller.create_equipment_report(data)

        if not result.get("success"):
            QMessageBox.warning(
                self, "Gửi báo cáo thất bại",
                result.get("message", "Không thể gửi báo cáo.")
            )
            return

        QMessageBox.information(
            self, "Thành công",
            "Đã gửi báo cáo dụng cụ thành công."
        )

        self.equipment_name_input.clear()
        self.description_input.clear()
        self.appointment_input.clear()
        self.quantity_input.setValue(1)

        self.load_data()

    def load_data(self):
        result = self.assistant_controller.get_equipment_reports()

        if not result.get("success"):
            QMessageBox.warning(
                self, "Lỗi tải dữ liệu",
                result.get("message", "Không thể tải báo cáo dụng cụ.")
            )
            return

        rows = result.get("data", [])
        if not isinstance(rows, list):
            rows = []

        self.table.setRowCount(len(rows))

        type_labels = {
            "MISSING": "Thiếu dụng cụ",
            "DAMAGED": "Hư hỏng",
        }

        status_labels = {
            "PENDING": "Chờ xử lý",
            "PROCESSING": "Đang xử lý",
            "RESOLVED": "Đã xử lý",
            "REJECTED": "Từ chối",
        }

        status_colors = {
            "PENDING": "#D97706",
            "PROCESSING": "#2563EB",
            "RESOLVED": "#059669",
            "REJECTED": "#DC2626",
        }

        for row_index, row in enumerate(rows):
            report_type = self.get_value(row, "report_type")
            status = self.get_value(row, "status")

            values = [
                self.get_value(row, "id"),
                self.get_value(row, "appointment_id") or "—",
                self.get_value(row, "equipment_name"),
                type_labels.get(report_type, report_type),
                self.get_value(row, "quantity"),
                status_labels.get(status, status),
                self.get_value(row, "resolution_note"),
                self.get_value(row, "created_at"),
            ]

            for col, value in enumerate(values):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if col == 5:
                    item.setForeground(
                        QColor(status_colors.get(status, "#64748B"))
                    )
                    item.setFont(item.font())

                self.table.setItem(row_index, col, item)
