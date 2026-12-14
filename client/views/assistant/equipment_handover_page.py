
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QLineEdit, QTextEdit, QComboBox,
    QSpinBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QGroupBox, QFormLayout,
    QAbstractItemView, QFrame, QScrollArea, QDialog, QGridLayout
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

        history_actions = QHBoxLayout()
        history_actions.addStretch()

        self.detail_button = QPushButton("⌕  Xem chi tiết")
        self.detail_button.setObjectName("secondaryButton")
        self.detail_button.setMinimumHeight(40)

        self.confirm_button = QPushButton(
            "✓  Xác nhận phiếu đang chọn"
        )
        self.confirm_button.setObjectName("confirmButton")
        self.confirm_button.setMinimumHeight(40)

        history_actions.addWidget(self.detail_button)
        history_actions.addWidget(self.confirm_button)
        history_layout.addLayout(history_actions)

        content_layout.addWidget(history_card)
        content_layout.addStretch()

        # EVENTS
        self.add_item_button.clicked.connect(self.add_item)
        self.save_button.clicked.connect(self.save_handover)
        self.refresh_button.clicked.connect(self.load_data)
        self.confirm_button.clicked.connect(self.confirm_handover)
        self.detail_button.clicked.connect(self.show_selected_handover_detail)
        self.history_table.cellDoubleClicked.connect(
            self.show_handover_detail
        )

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

    def show_selected_handover_detail(self):
        row = self.history_table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self, "Chưa chọn phiếu",
                "Vui lòng chọn một phiếu bàn giao để xem chi tiết."
            )
            return
        self.show_handover_detail(row, 0)

    def show_handover_detail(self, row, column=0):
        """Mở cửa sổ chi tiết phiếu và các dụng cụ trong lần bàn giao."""
        if row < 0 or row >= len(self.handover_rows):
            return

        handover = self.handover_rows[row]
        if not isinstance(handover, dict):
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Chi tiết phiếu bàn giao #{handover.get('id', '')}")
        dialog.setMinimumSize(900, 700)
        dialog.resize(1040, 780)
        dialog.setSizeGripEnabled(True)
        dialog.setStyleSheet("""
            QDialog {
                background: #EAF1F7;
                font-family: "Segoe UI";
                color: #18324B;
            }
            QFrame#detailHeader {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #102C4A, stop:0.55 #146C75, stop:1 #159A91);
                border: 1px solid #0F6570;
                border-radius: 16px;
            }
            QLabel#detailTitle {
                background: transparent;
                color: #FFFFFF;
                font-size: 25px;
                font-weight: 800;
                padding: 0px;
                border: none;
            }
            QLabel#detailSubtitle {
                background: transparent;
                color: #E7FFFB;
                font-size: 12px;
                padding: 0px;
                border: none;
            }
            QFrame#detailHeader QLabel {
                background: transparent;
                border: none;
            }
            QLabel#statusBadge {
                background: #D1FAE5;
                color: #065F46;
                border: 1px solid #6EE7B7;
                border-radius: 10px;
                padding: 7px 13px;
                font-size: 12px;
                font-weight: 800;
            }
            QFrame#infoCard, QFrame#noteCard {
                background: white;
                border: 1px solid #D5E2EC;
                border-left: 5px solid #159A91;
                border-radius: 12px;
            }
            QLabel#fieldCaption {
                color: #71859A;
                font-size: 10px;
                font-weight: 800;
                letter-spacing: 1px;
            }
            QLabel#fieldValue {
                color: #16324F;
                font-size: 14px;
                font-weight: 750;
            }
            QLabel#sectionHeading {
                color: #123B59;
                font-size: 17px;
                font-weight: 800;
                padding: 4px 0;
            }
            QLabel#noteText {
                color: #344D63;
                font-size: 13px;
                padding-top: 3px;
            }
            QTableWidget {
                background: white;
                alternate-background-color: #F0F8F8;
                border: 1px solid #D4E3E9;
                border-radius: 11px;
                gridline-color: #E5EEF2;
                selection-background-color: #C8F0E9;
                selection-color: #123B59;
                font-size: 12px;
            }
            QHeaderView::section {
                background: #164E63;
                color: white;
                padding: 13px 9px;
                border: none;
                font-weight: 800;
            }
            QTableWidget::item { padding: 9px; }
            QPushButton#closeDetail {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #147D78, stop:1 #159A91);
                color: white;
                border: none;
                border-radius: 9px;
                padding: 12px 30px;
                font-size: 13px;
                font-weight: 800;
            }
            QPushButton#closeDetail:hover { background: #0F6865; }
        """)

        root = QVBoxLayout(dialog)
        root.setContentsMargins(20, 20, 20, 18)
        root.setSpacing(14)

        # Header
        header = QFrame()
        header.setObjectName("detailHeader")
        header.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(20, 17, 20, 17)
        header_layout.setSpacing(5)

        title = QLabel(f"Phiếu bàn giao #{handover.get('id', '—')}")
        title.setObjectName("detailTitle")
        title.setAutoFillBackground(False)
        title.setStyleSheet(
            "background: transparent; color: #FFFFFF; border: none;"
            "font-size: 25px; font-weight: 800; padding: 0px;"
        )
        subtitle = QLabel(
            "Thông tin người nhận, thời điểm bàn giao và tình trạng dụng cụ"
        )
        subtitle.setObjectName("detailSubtitle")
        subtitle.setAutoFillBackground(False)
        subtitle.setStyleSheet(
            "background: transparent; color: #E7FFFB; border: none;"
            "font-size: 12px; padding: 0px;"
        )
        header_row = QHBoxLayout()
        title_block = QVBoxLayout()
        title_block.addWidget(title)
        title_block.addWidget(subtitle)
        header_row.addLayout(title_block, 1)
        header_layout.addLayout(header_row)
        root.addWidget(header)

        status = str(handover.get("status") or "").upper()
        status_labels = {
            "DRAFT": "Bản nháp",
            "COMPLETED": "Đã xác nhận",
            "CANCELLED": "Đã hủy",
        }
        status_colors = {
            "DRAFT": "#B7791F",
            "COMPLETED": "#16845B",
            "CANCELLED": "#C24141",
        }
        status_badge = QLabel(status_labels.get(status, status or "Không xác định").upper())
        status_badge.setObjectName("statusBadge")
        if status == "DRAFT":
            status_badge.setStyleSheet("background:#FEF3C7;color:#92400E;border:1px solid #FCD34D;")
        elif status == "CANCELLED":
            status_badge.setStyleSheet("background:#FEE2E2;color:#991B1B;border:1px solid #FCA5A5;")
        header_row.addWidget(status_badge, 0, Qt.AlignmentFlag.AlignTop)

        # Information grid
        info_card = QFrame()
        info_card.setObjectName("infoCard")
        grid = QGridLayout(info_card)
        grid.setContentsMargins(18, 16, 18, 16)
        grid.setHorizontalSpacing(24)
        grid.setVerticalSpacing(16)

        def add_info(caption, value, r, c, color=None):
            cell = QVBoxLayout()
            cell.setSpacing(4)
            cap = QLabel(caption)
            cap.setObjectName("fieldCaption")
            val = QLabel(str(value if value not in (None, "") else "—"))
            val.setObjectName("fieldValue")
            if color:
                val.setStyleSheet(f"color: {color};")
            val.setWordWrap(True)
            cell.addWidget(cap)
            cell.addWidget(val)
            grid.addLayout(cell, r, c)

        add_info("MÃ PHIẾU", f"BG-{handover.get('id', '—')}", 0, 0)
        add_info("MÃ LỊCH HẸN", handover.get("appointment_id") or "Không liên kết", 0, 1)
        add_info("NGƯỜI NHẬN BÀN GIAO", handover.get("receiver_name"), 1, 0)
        add_info("NGÀY BÀN GIAO", handover.get("handover_date"), 1, 1)
        add_info(
            "TRẠNG THÁI",
            status_labels.get(status, status or "Không xác định"),
            2, 0, status_colors.get(status, "#64748B")
        )
        add_info("THỜI GIAN XÁC NHẬN", handover.get("confirmed_at") or "Chưa xác nhận", 2, 1)
        root.addWidget(info_card)

        # Equipment items
        items = handover.get("items") or []
        section_title = QLabel(f"Danh sách dụng cụ ({len(items)} mục)")
        section_title.setObjectName("sectionHeading")
        root.addWidget(section_title)

        items_table = QTableWidget(0, 4)
        items_table.setHorizontalHeaderLabels([
            "Tên dụng cụ", "Số lượng", "Tình trạng", "Ghi chú"
        ])
        items_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        items_table.verticalHeader().setVisible(False)
        items_table.verticalHeader().setDefaultSectionSize(48)
        items_table.setAlternatingRowColors(True)
        items_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        items_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        items_table.setMinimumHeight(190)

        condition_labels = {
            "GOOD": "Tốt",
            "NEEDS_CLEANING": "Cần vệ sinh",
            "DAMAGED": "Hư hỏng",
            "MISSING": "Thất lạc",
        }
        condition_colors = {
            "GOOD": "#16845B",
            "NEEDS_CLEANING": "#B7791F",
            "DAMAGED": "#C24141",
            "MISSING": "#7C3AED",
        }

        items_table.setRowCount(len(items))
        for item_row, item in enumerate(items):
            item = item if isinstance(item, dict) else {}
            condition = str(item.get("condition_status") or "").upper()
            values = [
                item.get("equipment_name") or "—",
                item.get("quantity") or 0,
                condition_labels.get(condition, condition or "—"),
                item.get("note") or "—",
            ]
            for col, value in enumerate(values):
                cell = QTableWidgetItem(str(value))
                if col in (1, 2):
                    cell.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col == 2:
                    from PySide6.QtGui import QColor
                    cell.setForeground(QColor(condition_colors.get(condition, "#64748B")))
                items_table.setItem(item_row, col, cell)

        root.addWidget(items_table, 1)

        note_card = QFrame()
        note_card.setObjectName("noteCard")
        note_layout = QVBoxLayout(note_card)
        note_layout.setContentsMargins(16, 12, 16, 12)
        note_layout.setSpacing(5)
        note_caption = QLabel("GHI CHÚ CHUNG")
        note_caption.setObjectName("fieldCaption")
        note_text = QLabel(
            str(handover.get("handover_note") or "Không có ghi chú cho phiếu bàn giao.")
        )
        note_text.setObjectName("noteText")
        note_text.setWordWrap(True)
        note_layout.addWidget(note_caption)
        note_layout.addWidget(note_text)
        root.addWidget(note_card)

        footer = QHBoxLayout()
        footer.addStretch()
        close_button = QPushButton("Đóng")
        close_button.setObjectName("closeDetail")
        close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        close_button.clicked.connect(dialog.accept)
        footer.addWidget(close_button)
        root.addLayout(footer)

        dialog.exec()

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
