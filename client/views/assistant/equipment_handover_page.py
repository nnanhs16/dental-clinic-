
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QComboBox,
    QSpinBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QGroupBox, QFormLayout,
    QAbstractItemView, QFrame, QScrollArea
)
from PySide6.QtCore import Qt


class EquipmentHandoverPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller
        self.pending_items = []
        self.handover_rows = []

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

        title = QLabel("Bàn giao dụng cụ")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Quản lý và theo dõi tình trạng dụng cụ sau mỗi ca làm việc."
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

        # CARD 1: GENERAL INFORMATION
        info_card, info_layout = self.create_card(
            "Thông tin phiếu bàn giao",
            "Nhập thông tin người nhận và nội dung bàn giao."
        )

        info_form = QFormLayout()
        info_form.setHorizontalSpacing(20)
        info_form.setVerticalSpacing(12)

        self.receiver_input = QLineEdit()
        self.receiver_input.setPlaceholderText(
            "Nhập tên người nhận bàn giao"
        )

        self.appointment_input = QLineEdit()
        self.appointment_input.setPlaceholderText(
            "Nhập mã lịch hẹn nếu có"
        )

        self.handover_note_input = QTextEdit()
        self.handover_note_input.setPlaceholderText(
            "Nhập ghi chú chung cho phiếu bàn giao..."
        )
        self.handover_note_input.setMaximumHeight(65)

        info_form.addRow("Người nhận bàn giao", self.receiver_input)
        info_form.addRow("Mã lịch hẹn", self.appointment_input)
        info_form.addRow("Ghi chú chung", self.handover_note_input)

        info_layout.addLayout(info_form)
        content_layout.addWidget(info_card)

        # CARD 2: ADD EQUIPMENT
        item_card, item_layout = self.create_card(
            "Danh sách dụng cụ",
            "Thêm từng dụng cụ và ghi nhận tình trạng trước khi bàn giao."
        )

        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        name_column = QVBoxLayout()
        name_label = QLabel("Tên dụng cụ")
        name_label.setObjectName("fieldLabel")

        self.equipment_name_input = QLineEdit()
        self.equipment_name_input.setPlaceholderText("Ví dụ: Kìm nha khoa")

        name_column.addWidget(name_label)
        name_column.addWidget(self.equipment_name_input)

        quantity_column = QVBoxLayout()
        quantity_label = QLabel("Số lượng")
        quantity_label.setObjectName("fieldLabel")

        self.quantity_input = QSpinBox()
        self.quantity_input.setRange(1, 9999)
        self.quantity_input.setValue(1)

        quantity_column.addWidget(quantity_label)
        quantity_column.addWidget(self.quantity_input)

        condition_column = QVBoxLayout()
        condition_label = QLabel("Tình trạng")
        condition_label.setObjectName("fieldLabel")

        self.condition_combo = QComboBox()
        self.condition_combo.addItem("Tốt", "GOOD")
        self.condition_combo.addItem("Cần vệ sinh", "NEEDS_CLEANING")
        self.condition_combo.addItem("Hư hỏng", "DAMAGED")
        self.condition_combo.addItem("Thất lạc", "MISSING")

        condition_column.addWidget(condition_label)
        condition_column.addWidget(self.condition_combo)

        note_column = QVBoxLayout()
        note_label = QLabel("Ghi chú")
        note_label.setObjectName("fieldLabel")

        self.item_note_input = QLineEdit()
        self.item_note_input.setPlaceholderText("Ghi chú thêm")

        note_column.addWidget(note_label)
        note_column.addWidget(self.item_note_input)

        input_layout.addLayout(name_column, 3)
        input_layout.addLayout(quantity_column, 1)
        input_layout.addLayout(condition_column, 2)
        input_layout.addLayout(note_column, 2)

        item_layout.addLayout(input_layout)

        add_layout = QHBoxLayout()

        self.add_item_button = QPushButton("+  Thêm dụng cụ")
        self.add_item_button.setObjectName("primaryButton")
        self.add_item_button.setMinimumHeight(38)

        self.item_count_label = QLabel("0 dụng cụ đã thêm")
        self.item_count_label.setObjectName("mutedText")

        add_layout.addWidget(self.add_item_button)
        add_layout.addWidget(self.item_count_label)
        add_layout.addStretch()

        item_layout.addLayout(add_layout)

        self.items_table = QTableWidget()
        self.items_table.setColumnCount(5)
        self.items_table.setHorizontalHeaderLabels([
            "Tên dụng cụ",
            "Số lượng",
            "Tình trạng",
            "Ghi chú",
            "Thao tác"
        ])

        self.configure_table(self.items_table)
        self.items_table.setMinimumHeight(170)

        item_layout.addWidget(self.items_table)
        content_layout.addWidget(item_card)

        # SAVE ACTIONS
        action_card, action_layout = self.create_card(
            "Hoàn tất bàn giao",
            "Lưu phiếu ở trạng thái nháp, sau đó xác nhận khi đã bàn giao."
        )

        buttons = QHBoxLayout()

        self.save_button = QPushButton("Lưu phiếu bàn giao")
        self.save_button.setObjectName("primaryButton")
        self.save_button.setMinimumHeight(42)

        buttons.addWidget(self.save_button)
        buttons.addStretch()

        action_layout.addLayout(buttons)
        content_layout.addWidget(action_card)

        # HISTORY
        history_card, history_layout = self.create_card(
            "Lịch sử bàn giao",
            "Theo dõi các phiếu đã lập và trạng thái xác nhận."
        )

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(7)
        self.history_table.setHorizontalHeaderLabels([
            "Mã phiếu",
            "Lịch hẹn",
            "Người nhận",
            "Ngày bàn giao",
            "Số dụng cụ",
            "Trạng thái",
            "Thời gian xác nhận"
        ])

        self.configure_table(self.history_table)
        self.history_table.setMinimumHeight(220)

        history_layout.addWidget(self.history_table)

        self.confirm_button = QPushButton(
            "✓  Xác nhận phiếu đang chọn"
        )
        self.confirm_button.setObjectName("confirmButton")
        self.confirm_button.setMinimumHeight(40)

        history_layout.addWidget(
            self.confirm_button,
            alignment=Qt.AlignmentFlag.AlignRight
        )

        content_layout.addWidget(history_card)
        content_layout.addStretch()

        # EVENTS
        self.add_item_button.clicked.connect(self.add_item)
        self.save_button.clicked.connect(self.save_handover)
        self.refresh_button.clicked.connect(self.load_data)
        self.confirm_button.clicked.connect(self.confirm_handover)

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

            QLabel#fieldLabel {
                color: #475569;
                font-weight: 600;
                padding-bottom: 3px;
            }

            QLabel#mutedText {
                color: #64748B;
                padding-left: 8px;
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

            QPushButton#confirmButton {
                background-color: #2563EB;
                color: white;
                border: none;
            }

            QPushButton#confirmButton:hover {
                background-color: #1D4ED8;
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
        table.verticalHeader().setDefaultSectionSize(38)

    def add_item(self):
        name = self.equipment_name_input.text().strip()

        if not name:
            QMessageBox.warning(
                self, "Thiếu thông tin", "Vui lòng nhập tên dụng cụ."
            )
            return

        item = {
            "equipment_name": name,
            "quantity": self.quantity_input.value(),
            "condition_status": self.condition_combo.currentData(),
            "note": self.item_note_input.text().strip()
        }

        self.pending_items.append(item)
        self.render_items()

        self.equipment_name_input.clear()
        self.quantity_input.setValue(1)
        self.item_note_input.clear()
        self.condition_combo.setCurrentIndex(0)

    def render_items(self):
        self.items_table.setRowCount(len(self.pending_items))

        condition_labels = {
            "GOOD": "Tốt",
            "NEEDS_CLEANING": "Cần vệ sinh",
            "DAMAGED": "Hư hỏng",
            "MISSING": "Thất lạc"
        }

        for row, item in enumerate(self.pending_items):
            values = [
                item["equipment_name"],
                item["quantity"],
                condition_labels.get(
                    item["condition_status"],
                    item["condition_status"]
                ),
                item["note"]
            ]

            for col, value in enumerate(values):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.items_table.setItem(row, col, cell)

            remove_button = QPushButton("Xóa")
            remove_button.setStyleSheet("""
                QPushButton {
                    color: #DC2626;
                    background-color: #FEF2F2;
                    border: 1px solid #FECACA;
                    padding: 5px 10px;
                }
                QPushButton:hover {
                    background-color: #FEE2E2;
                }
            """)
            remove_button.clicked.connect(
                lambda checked=False, index=row: self.remove_item(index)
            )
            self.items_table.setCellWidget(row, 4, remove_button)

        self.item_count_label.setText(
            f"{len(self.pending_items)} dụng cụ đã thêm"
        )

    def remove_item(self, index):
        if 0 <= index < len(self.pending_items):
            self.pending_items.pop(index)
            self.render_items()

    def save_handover(self):
        receiver_name = self.receiver_input.text().strip()

        if not receiver_name:
            QMessageBox.warning(
                self, "Thiếu thông tin", "Vui lòng nhập tên người nhận."
            )
            return

        if not self.pending_items:
            QMessageBox.warning(
                self, "Thiếu dụng cụ",
                "Vui lòng thêm ít nhất một dụng cụ."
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
            "receiver_name": receiver_name,
            "handover_note": self.handover_note_input.toPlainText().strip(),
            "appointment_id": appointment_id,
            "items": self.pending_items.copy()
        }

        result = self.assistant_controller.create_equipment_handover(data)

        if not result.get("success"):
            QMessageBox.warning(
                self, "Lưu thất bại",
                result.get("message", "Không thể lưu phiếu bàn giao.")
            )
            return

        QMessageBox.information(
            self, "Thành công",
            "Đã lưu phiếu bàn giao ở trạng thái nháp."
        )

        self.receiver_input.clear()
        self.appointment_input.clear()
        self.handover_note_input.clear()
        self.pending_items.clear()
        self.render_items()

        self.load_data()

    def load_data(self):
        result = self.assistant_controller.get_equipment_handovers()

        if not result.get("success"):
            QMessageBox.warning(
                self, "Lỗi tải dữ liệu",
                result.get("message", "Không thể tải lịch sử bàn giao.")
            )
            return

        rows = result.get("data", [])
        if not isinstance(rows, list):
            rows = []

        self.handover_rows = rows
        self.history_table.setRowCount(len(rows))

        status_labels = {
            "DRAFT": "Bản nháp",
            "COMPLETED": "Đã xác nhận",
            "CANCELLED": "Đã hủy"
        }

        status_colors = {
            "DRAFT": "#D97706",
            "COMPLETED": "#059669",
            "CANCELLED": "#DC2626"
        }

        for row_index, row in enumerate(rows):
            items = row.get("items", []) or []
            status = row.get("status", "")

            values = [
                row.get("id", ""),
                row.get("appointment_id") or "—",
                row.get("receiver_name", ""),
                row.get("handover_date", ""),
                len(items),
                status_labels.get(status, status),
                row.get("confirmed_at") or "—"
            ]

            for col, value in enumerate(values):
                cell = QTableWidgetItem(str(value))
                cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                if col == 5:
                    cell.setForeground(
                        Qt.GlobalColor.white
                    )
                    cell.setBackground(
                        Qt.GlobalColor.white
                    )
                    cell.setForeground(
                        __import__("PySide6.QtGui", fromlist=["QColor"])
                        .QColor(status_colors.get(status, "#64748B"))
                    )

                self.history_table.setItem(row_index, col, cell)

    def confirm_handover(self):
        selected_row = self.history_table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self, "Chưa chọn phiếu",
                "Vui lòng chọn một phiếu bàn giao."
            )
            return

        if selected_row >= len(self.handover_rows):
            return

        handover = self.handover_rows[selected_row]

        if handover.get("status") != "DRAFT":
            QMessageBox.information(
                self, "Thông báo",
                "Chỉ có thể xác nhận phiếu đang ở trạng thái nháp."
            )
            return

        confirm = QMessageBox.question(
            self,
            "Xác nhận bàn giao",
            f"Bạn có chắc chắn xác nhận phiếu #{handover.get('id')}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        result = self.assistant_controller.confirm_equipment_handover(
            handover.get("id")
        )

        if not result.get("success"):
            QMessageBox.warning(
                self, "Xác nhận thất bại",
                result.get("message", "Không thể xác nhận bàn giao.")
            )
            return

        QMessageBox.information(
            self, "Thành công", "Đã xác nhận bàn giao dụng cụ."
        )

        self.load_data()
