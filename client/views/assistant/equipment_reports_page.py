
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QComboBox,
    QSpinBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QFormLayout,
    QAbstractItemView, QFrame, QScrollArea, QDialog, QGridLayout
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

        detail_bar = QHBoxLayout()
        detail_bar.addStretch()
        self.detail_button = QPushButton("⌕  Xem chi tiết báo cáo")
        self.detail_button.setObjectName("detailButton")
        self.detail_button.setMinimumHeight(40)
        detail_bar.addWidget(self.detail_button)
        history_layout.addLayout(detail_bar)

        content_layout.addWidget(history_card)
        content_layout.addStretch()

        # EVENTS
        self.submit_button.clicked.connect(self.submit_report)
        self.refresh_button.clicked.connect(self.load_data)
        self.detail_button.clicked.connect(self.show_report_detail)
        self.table.cellDoubleClicked.connect(self.show_report_detail)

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

            QPushButton#detailButton {
                background-color: #172B4D;
                color: #FFFFFF;
                border: 1px solid #172B4D;
                padding: 10px 18px;
            }

            QPushButton#detailButton:hover {
                background-color: #258F8A;
                border-color: #258F8A;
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

                if col == 0:
                    item.setData(Qt.ItemDataRole.UserRole, row)

                if col == 5:
                    item.setForeground(
                        QColor(status_colors.get(status, "#64748B"))
                    )
                    font = item.font()
                    font.setBold(True)
                    item.setFont(font)

                self.table.setItem(row_index, col, item)

    def show_report_detail(self, row=None, column=None):
        """Mở cửa sổ chi tiết báo cáo dụng cụ đã chọn."""
        selected_row = self.table.currentRow() if row is None else row
        if selected_row < 0:
            QMessageBox.information(
                self, "Chưa chọn báo cáo",
                "Vui lòng chọn một báo cáo trong lịch sử."
            )
            return

        first_item = self.table.item(selected_row, 0)
        report = first_item.data(Qt.ItemDataRole.UserRole) if first_item else None
        if not isinstance(report, dict):
            return

        report_type = report.get("report_type", "")
        type_labels = {
            "MISSING": "THIẾU DỤNG CỤ",
            "DAMAGED": "DỤNG CỤ HƯ HỎNG",
        }
        status = report.get("status", "")
        status_info = {
            "PENDING": ("CHỜ XỬ LÝ", "#F59E0B", "#451A03", "#FEF3C7"),
            "PROCESSING": ("ĐANG XỬ LÝ", "#3B82F6", "#FFFFFF", "#1D4ED8"),
            "RESOLVED": ("ĐÃ XỬ LÝ", "#10B981", "#FFFFFF", "#047857"),
            "REJECTED": ("TỪ CHỐI", "#EF4444", "#FFFFFF", "#B91C1C"),
        }
        status_text, status_bg, status_fg, status_border = status_info.get(
            status, ("CHƯA CẬP NHẬT", "#64748B", "#FFFFFF", "#475569")
        )

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Chi tiết báo cáo dụng cụ #{report.get('id', '')}")
        dialog.setMinimumSize(780, 620)
        dialog.resize(900, 680)
        dialog.setModal(True)

        root = QVBoxLayout(dialog)
        root.setContentsMargins(20, 20, 20, 18)
        root.setSpacing(14)

        # Header nổi bật
        header = QFrame()
        header.setObjectName("detailHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(22, 18, 22, 18)

        header_text = QVBoxLayout()
        title = QLabel(f"BÁO CÁO DỤNG CỤ  #{report.get('id', '')}")
        title.setObjectName("detailTitle")
        subtitle = QLabel(
            "Thông tin sự cố, số lượng và tình trạng xử lý của dụng cụ"
        )
        subtitle.setObjectName("detailSubtitle")
        header_text.addWidget(title)
        header_text.addWidget(subtitle)
        header_layout.addLayout(header_text, 1)

        status_badge = QLabel(status_text)
        status_badge.setObjectName("statusBadge")
        status_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_badge.setStyleSheet(
            f"background-color: {status_bg}; color: {status_fg}; "
            f"border: 1px solid {status_border};"
        )
        header_layout.addWidget(status_badge, 0, Qt.AlignmentFlag.AlignVCenter)
        root.addWidget(header)

        # Thông tin tổng quan
        overview = QFrame()
        overview.setObjectName("detailCard")
        grid = QGridLayout(overview)
        grid.setContentsMargins(18, 16, 18, 18)
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(14)

        def add_info(row_index, col_index, label_text, value_text, accent=False):
            cell = QFrame()
            cell.setObjectName("infoCell")
            cell_layout = QVBoxLayout(cell)
            cell_layout.setContentsMargins(12, 10, 12, 10)
            cell_layout.setSpacing(5)
            label = QLabel(label_text.upper())
            label.setObjectName("infoLabel")
            value = QLabel(str(value_text if value_text not in (None, "") else "Chưa có thông tin"))
            value.setObjectName("infoValueAccent" if accent else "infoValue")
            value.setWordWrap(True)
            cell_layout.addWidget(label)
            cell_layout.addWidget(value)
            grid.addWidget(cell, row_index, col_index)

        section_title = QLabel("THÔNG TIN TỔNG QUAN")
        section_title.setObjectName("detailSectionTitle")
        root.addWidget(section_title)
        add_info(0, 0, "Mã báo cáo", f"BC-{report.get('id', '')}", True)
        add_info(0, 1, "Mã lịch hẹn", report.get("appointment_id") or "Không liên kết")
        add_info(0, 2, "Loại báo cáo", type_labels.get(report_type, report_type))
        add_info(1, 0, "Tên dụng cụ", report.get("equipment_name", ""), True)
        add_info(1, 1, "Số lượng", report.get("quantity", ""))
        add_info(1, 2, "Ngày tạo", report.get("created_at", ""))
        root.addWidget(overview)

        # Mô tả tình trạng
        desc_card = QFrame()
        desc_card.setObjectName("detailCard")
        desc_layout = QVBoxLayout(desc_card)
        desc_layout.setContentsMargins(18, 15, 18, 16)
        desc_layout.setSpacing(8)
        desc_heading = QLabel("MÔ TẢ TÌNH TRẠNG")
        desc_heading.setObjectName("detailSectionTitle")
        desc_text = QLabel(str(report.get("description") or "Không có mô tả."))
        desc_text.setObjectName("detailBody")
        desc_text.setWordWrap(True)
        desc_text.setMinimumHeight(58)
        desc_layout.addWidget(desc_heading)
        desc_layout.addWidget(desc_text)
        root.addWidget(desc_card)

        # Kết quả xử lý
        resolution_card = QFrame()
        resolution_card.setObjectName("resolutionCard")
        resolution_layout = QVBoxLayout(resolution_card)
        resolution_layout.setContentsMargins(18, 15, 18, 16)
        resolution_layout.setSpacing(8)
        resolution_heading = QLabel("PHẢN HỒI / KẾT QUẢ XỬ LÝ")
        resolution_heading.setObjectName("detailSectionTitle")
        resolution_text = QLabel(
            str(report.get("resolution_note") or "Chưa có phản hồi xử lý.")
        )
        resolution_text.setObjectName("detailBody")
        resolution_text.setWordWrap(True)
        resolution_text.setMinimumHeight(48)
        resolution_layout.addWidget(resolution_heading)
        resolution_layout.addWidget(resolution_text)
        root.addWidget(resolution_card)

        updated = QLabel(
            f"Cập nhật lần cuối: {report.get('updated_at') or 'Chưa có dữ liệu'}"
        )
        updated.setObjectName("detailFooter")
        root.addWidget(updated)

        buttons = QHBoxLayout()
        buttons.addStretch()
        close_button = QPushButton("ĐÓNG")
        close_button.setObjectName("detailCloseButton")
        close_button.setMinimumSize(120, 42)
        close_button.clicked.connect(dialog.accept)
        buttons.addWidget(close_button)
        root.addLayout(buttons)

        dialog.setStyleSheet("""
            QDialog {
                background: #E8EEF6;
                font-family: "Segoe UI";
            }
            QFrame#detailHeader {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #102544, stop:0.58 #173D61, stop:1 #087F83);
                border: 1px solid #0B6570;
                border-radius: 15px;
            }
            QLabel#detailTitle {
                color: #FFFFFF;
                background: transparent;
                font-size: 21px;
                font-weight: 800;
                border: none;
            }
            QLabel#detailSubtitle {
                color: #D5F3F1;
                background: transparent;
                font-size: 12px;
                border: none;
            }
            QLabel#statusBadge {
                border-radius: 9px;
                padding: 9px 13px;
                font-size: 11px;
                font-weight: 800;
            }
            QFrame#detailCard, QFrame#resolutionCard {
                background: #FFFFFF;
                border: 1px solid #CFDCEB;
                border-radius: 13px;
            }
            QFrame#resolutionCard {
                background: #E9F7F5;
                border: 1px solid #8DD5CC;
            }
            QFrame#infoCell {
                background: #F1F6FC;
                border: 1px solid #D7E3F0;
                border-left: 4px solid #159A91;
                border-radius: 8px;
            }
            QLabel#detailSectionTitle {
                color: #12345A;
                background: transparent;
                font-size: 12px;
                font-weight: 900;
                letter-spacing: 0.5px;
                border: none;
            }
            QLabel#infoLabel {
                color: #61758E;
                background: transparent;
                font-size: 10px;
                font-weight: 800;
                border: none;
            }
            QLabel#infoValue, QLabel#infoValueAccent {
                color: #203A59;
                background: transparent;
                font-size: 13px;
                font-weight: 700;
                border: none;
            }
            QLabel#infoValueAccent {
                color: #087F83;
                font-size: 14px;
            }
            QLabel#detailBody {
                color: #263B53;
                background: transparent;
                font-size: 13px;
                padding: 5px 2px;
                border: none;
            }
            QLabel#detailFooter {
                color: #64748B;
                background: transparent;
                font-size: 11px;
                font-style: italic;
            }
            QPushButton#detailCloseButton {
                color: #FFFFFF;
                background: #12345A;
                border: none;
                border-radius: 8px;
                font-weight: 800;
            }
            QPushButton#detailCloseButton:hover {
                background: #087F83;
            }
        """)

        dialog.exec()
