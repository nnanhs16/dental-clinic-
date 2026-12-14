
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QPushButton,
    QMessageBox,
    QComboBox,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QHBoxLayout,
    QDialog,
    QFrame,
    QGridLayout,
)
from PySide6.QtCore import Qt


class SupportPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller

        self.setup_ui()
        self.apply_modern_style()
        self.load_appointments()
        self.load_support_history()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(12)

        title = QLabel("Hỗ trợ bác sĩ")
        title.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #1E293B;
                background-color: transparent;
            }
        """)
        main_layout.addWidget(title)

        description = QLabel(
            "Ghi nhận nội dung hỗ trợ trong phạm vi nhiệm vụ được phân công."
        )
        description.setWordWrap(True)
        description.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #64748B;
                background-color: transparent;
            }
        """)
        main_layout.addWidget(description)

        # FORM GHI NHẬN HỖ TRỢ
        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        self.appointment_combo = QComboBox()

        self.support_type_input = QLineEdit()
        self.support_type_input.setPlaceholderText(
            "Ví dụ: Chuẩn bị dụng cụ"
        )

        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText(
            "Nhập nội dung hỗ trợ..."
        )
        self.note_input.setMinimumHeight(90)
        self.note_input.setMaximumHeight(120)

        form_layout.addRow(
            "Lịch hẹn được phân công:",
            self.appointment_combo
        )
        form_layout.addRow(
            "Loại hỗ trợ:",
            self.support_type_input
        )
        form_layout.addRow(
            "Nội dung:",
            self.note_input
        )

        main_layout.addLayout(form_layout)

        # BUTTONS
        button_layout = QHBoxLayout()

        self.reload_appointments_button = QPushButton(
            "Tải lại lịch hẹn"
        )
        self.reload_appointments_button.clicked.connect(
            self.load_appointments
        )

        self.save_button = QPushButton("Ghi nhận hỗ trợ")
        self.save_button.setMinimumHeight(40)
        self.save_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.save_button.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                padding: 8px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
            QPushButton:disabled {
                background-color: #93B4F5;
            }
        """)
        self.save_button.clicked.connect(self.save_support_note)

        button_layout.addWidget(self.reload_appointments_button)
        button_layout.addWidget(self.save_button)

        main_layout.addLayout(button_layout)

        # LỊCH SỬ HỖ TRỢ
        history_title = QLabel("Lịch sử hỗ trợ bác sĩ")
        history_title.setStyleSheet("""
            QLabel {
                font-size: 17px;
                font-weight: bold;
                color: #1E293B;
                margin-top: 8px;
            }
        """)
        main_layout.addWidget(history_title)

        history_button_layout = QHBoxLayout()

        self.reload_history_button = QPushButton(
            "Làm mới lịch sử"
        )
        self.reload_history_button.clicked.connect(
            self.load_support_history
        )

        history_button_layout.addStretch()
        history_button_layout.addWidget(
            self.reload_history_button
        )

        main_layout.addLayout(history_button_layout)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels([
            "Mã lịch hẹn",
            "Bệnh nhân",
            "Loại hỗ trợ",
            "Nội dung",
            "Thời gian",
        ])

        self.history_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.history_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.history_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.history_table.verticalHeader().setVisible(False)

        header = self.history_table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )

        self.history_table.setMinimumHeight(180)
        self.history_table.itemDoubleClicked.connect(
            self.show_history_detail
        )

        main_layout.addWidget(self.history_table)

        main_layout.addStretch()

    # ==============================
    # LOAD ASSIGNED APPOINTMENTS
    # ==============================


    def apply_modern_style(self):
        """Đồng bộ giao diện hiện đại cho trang Phụ tá."""
        self.setStyleSheet("""
            QWidget {
                color: #243247;
                font-family: "Segoe UI";
                font-size: 13px;
            }

            QLabel {
                background: transparent;
            }

            QPushButton {
                background-color: #FFFFFF;
                color: #334155;
                border: 1px solid #D8E1EC;
                border-radius: 7px;
                padding: 9px 15px;
                min-height: 18px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #F0F6FF;
                border-color: #93B4E8;
                color: #1D4ED8;
            }
            QPushButton:pressed {
                background-color: #E3EEFF;
            }
            QPushButton:disabled {
                background-color: #EEF1F5;
                color: #9AA5B4;
                border-color: #E2E8F0;
            }

            QLineEdit, QTextEdit, QComboBox {
                background-color: #FFFFFF;
                color: #243247;
                border: 1px solid #D7E0EA;
                border-radius: 7px;
                padding: 8px 10px;
                selection-background-color: #DCEBFF;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 1px solid #4F83D1;
            }
            QComboBox::drop-down {
                border: none;
                width: 26px;
            }

            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F7F9FC;
                color: #334155;
                border: 1px solid #DFE6EF;
                border-radius: 9px;
                gridline-color: #E9EEF5;
                selection-background-color: #E5F0FF;
                selection-color: #173B70;
                outline: 0;
            }
            QTableWidget::item {
                padding: 7px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #E5F0FF;
                color: #173B70;
            }
            QHeaderView::section {
                background-color: #EDF2F8;
                color: #34445B;
                padding: 11px 8px;
                border: none;
                border-bottom: 1px solid #DCE4EE;
                font-weight: 700;
            }
            QScrollBar:vertical {
                background: #F4F6FA;
                width: 10px;
                margin: 2px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #C5D0DE;
                min-height: 28px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: #9EADBF;
            }
        """)

        for table in self.findChildren(QTableWidget):
            table.setShowGrid(False)
            table.setFrameShape(QTableWidget.Shape.NoFrame)
            table.setAlternatingRowColors(True)
            table.verticalHeader().setDefaultSectionSize(44)
            table.setStyleSheet("""
                QTableWidget {
                    background: #FFFFFF;
                    alternate-background-color: #F7F9FC;
                    color: #334155;
                    border: 1px solid #DFE6EF;
                    border-radius: 9px;
                    gridline-color: #E9EEF5;
                    selection-background-color: #E5F0FF;
                    selection-color: #173B70;
                    outline: 0;
                }
                QTableWidget::item {
                    padding: 8px;
                    border: none;
                    border-bottom: 1px solid #EEF2F6;
                }
                QTableWidget::item:selected {
                    background: #E5F0FF;
                    color: #173B70;
                }
                QHeaderView::section {
                    background: #EDF2F8;
                    color: #34445B;
                    padding: 11px 8px;
                    border: none;
                    border-bottom: 1px solid #DCE4EE;
                    font-weight: 700;
                }
            """)

    def load_appointments(self):
        self.appointment_combo.clear()
        self.appointment_combo.addItem(
            "Đang tải lịch hẹn...",
            None
        )

        try:
            result = (
                self.assistant_controller.get_assigned_appointments()
            )

            if not result.get("success"):
                self.appointment_combo.clear()
                self.appointment_combo.addItem(
                    "Không tải được lịch hẹn",
                    None
                )
                QMessageBox.warning(
                    self,
                    "Lỗi tải dữ liệu",
                    result.get("message", "Không thể tải lịch hẹn.")
                )
                return

            appointments = result.get("data", [])
            self.appointment_combo.clear()

            if not appointments:
                self.appointment_combo.addItem(
                    "Chưa có lịch hẹn được phân công",
                    None
                )
                return

            for appointment in appointments:
                appointment_id = appointment.get("id")

                if appointment_id is None:
                    continue

                patient_name = appointment.get(
                    "patient_name", "Chưa có tên bệnh nhân"
                )
                service_name = appointment.get(
                    "service_name", "Chưa có dịch vụ"
                )
                doctor_name = appointment.get(
                    "doctor_name", "Chưa có bác sĩ"
                )
                appointment_datetime = appointment.get(
                    "appointment_datetime", ""
                )

                display_text = (
                    f"#{appointment_id} - {patient_name} - "
                    f"{service_name} - {appointment_datetime} "
                    f"- BS. {doctor_name}"
                )

                self.appointment_combo.addItem(
                    display_text,
                    appointment_id
                )

        except Exception as error:
            self.appointment_combo.clear()
            self.appointment_combo.addItem(
                "Lỗi tải danh sách lịch hẹn",
                None
            )
            QMessageBox.critical(
                self,
                "Lỗi kết nối",
                f"Không thể tải lịch hẹn.\n{error}"
            )

    # ==============================
    # SAVE SUPPORT NOTE
    # ==============================

    def save_support_note(self):
        appointment_id = self.appointment_combo.currentData()
        support_type = self.support_type_input.text().strip()
        note = self.note_input.toPlainText().strip()

        if appointment_id is None:
            QMessageBox.warning(
                self,
                "Thiếu lịch hẹn",
                "Vui lòng chọn lịch hẹn được phân công."
            )
            self.appointment_combo.setFocus()
            return

        if not support_type:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập loại hỗ trợ."
            )
            self.support_type_input.setFocus()
            return

        if not note:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập nội dung hỗ trợ."
            )
            self.note_input.setFocus()
            return

        self.save_button.setEnabled(False)
        self.save_button.setText("Đang lưu...")

        try:
            result = self.assistant_controller.create_support_log(
                appointment_id,
                support_type,
                note
            )

            if result.get("success"):
                QMessageBox.information(
                    self,
                    "Thành công",
                    result.get(
                        "message",
                        "Đã ghi nhận hỗ trợ thành công."
                    )
                )

                self.support_type_input.clear()
                self.note_input.clear()

                # Tải lại lịch sử sau khi lưu thành công
                self.load_support_history()

            else:
                QMessageBox.warning(
                    self,
                    "Không thể ghi nhận",
                    result.get(
                        "message",
                        "Lưu nội dung hỗ trợ thất bại."
                    )
                )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Lỗi kết nối",
                f"Không thể ghi nhận hỗ trợ.\n{error}"
            )

        finally:
            self.save_button.setEnabled(True)
            self.save_button.setText("Ghi nhận hỗ trợ")

    # ==============================
    # LOAD SUPPORT HISTORY
    # ==============================

    def load_support_history(self):
        self.history_table.setRowCount(0)

        try:
            result = (
                self.assistant_controller.get_support_history()
            )

            if not result.get("success"):
                QMessageBox.warning(
                    self,
                    "Lỗi tải lịch sử",
                    result.get(
                        "message",
                        "Không thể tải lịch sử hỗ trợ."
                    )
                )
                return

            records = result.get("data", [])

            for record in records:
                row = self.history_table.rowCount()
                self.history_table.insertRow(row)

                values = [
                    record.get("appointment_id", ""),
                    record.get("patient_name", ""),
                    record.get("support_type", ""),
                    record.get("content", ""),
                    record.get("created_at", ""),
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value or ""))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                    if column == 3:
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignLeft
                            | Qt.AlignmentFlag.AlignVCenter
                        )

                    self.history_table.setItem(
                        row,
                        column,
                        item
                    )

                self.history_table.setRowHeight(row, 38)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Lỗi kết nối",
                f"Không thể tải lịch sử hỗ trợ.\n{error}"
            )

    # ==============================
    # SHOW HISTORY DETAIL
    # ==============================

    def show_history_detail(self, item):
        """Hiển thị chi tiết lịch sử hỗ trợ bằng hộp thoại thiết kế riêng."""
        row = item.row()

        def cell_text(column):
            cell = self.history_table.item(row, column)
            return cell.text().strip() if cell else "—"

        appointment_id = cell_text(0)
        patient_name = cell_text(1)
        support_type = cell_text(2)
        content = cell_text(3)
        created_at = cell_text(4)

        dialog = QDialog(self)
        dialog.setWindowTitle(f"Chi tiết hỗ trợ bác sĩ · Lịch hẹn #{appointment_id}")
        dialog.setMinimumSize(680, 520)
        dialog.resize(760, 590)
        dialog.setModal(True)
        dialog.setObjectName("supportDetailDialog")
        dialog.setStyleSheet("""
            QDialog#supportDetailDialog {
                background: #F1F5F9;
                font-family: "Segoe UI";
            }
            QLabel { background: transparent; border: none; }
            QFrame#detailHeader {
                background: #142D4E;
                border: 1px solid #234B70;
                border-radius: 14px;
            }
            QLabel#headerEyebrow {
                color: #8FE3D5; font-size: 11px; font-weight: 700;
                letter-spacing: 1px;
            }
            QLabel#headerTitle {
                color: #FFFFFF; font-size: 23px; font-weight: 800;
            }
            QLabel#headerSubtitle {
                color: #D5E5F2; font-size: 12px;
            }
            QFrame#infoCard, QFrame#contentCard {
                background: #FFFFFF;
                border: 1px solid #D7E2ED;
                border-radius: 12px;
            }
            QLabel#sectionHeading {
                color: #173B5E; font-size: 14px; font-weight: 800;
            }
            QLabel#fieldCaption {
                color: #64748B; font-size: 11px; font-weight: 700;
            }
            QLabel#fieldValue {
                color: #172B4D; font-size: 14px; font-weight: 700;
            }
            QLabel#supportTypeValue {
                color: #087F78; font-size: 14px; font-weight: 800;
                background: #DDF6F1; border-radius: 8px; padding: 8px 12px;
            }
            QLabel#contentText {
                color: #26384D; font-size: 14px;
                background: #F8FAFC; border: 1px solid #E2EAF2;
                border-radius: 9px; padding: 14px;
            }
            QPushButton#closeDetailButton {
                background: #168F88; color: #FFFFFF; border: none;
                border-radius: 8px; padding: 10px 26px;
                font-size: 13px; font-weight: 800;
            }
            QPushButton#closeDetailButton:hover { background: #0F766E; }
        """)

        root = QVBoxLayout(dialog)
        root.setContentsMargins(20, 20, 20, 18)
        root.setSpacing(14)

        header = QFrame()
        header.setObjectName("detailHeader")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(22, 18, 22, 18)
        header_layout.setSpacing(6)

        eyebrow = QLabel("DENTAL CARE  /  ASSISTANT SUPPORT")
        eyebrow.setObjectName("headerEyebrow")
        title = QLabel(f"Chi tiết hỗ trợ · #{appointment_id}")
        title.setObjectName("headerTitle")
        title.setWordWrap(True)
        subtitle = QLabel("Thông tin ghi nhận công việc hỗ trợ bác sĩ")
        subtitle.setObjectName("headerSubtitle")

        header_layout.addWidget(eyebrow)
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        root.addWidget(header)

        info_card = QFrame()
        info_card.setObjectName("infoCard")
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(18, 16, 18, 18)
        info_layout.setSpacing(12)

        info_heading = QLabel("THÔNG TIN GHI NHẬN")
        info_heading.setObjectName("sectionHeading")
        info_layout.addWidget(info_heading)

        grid = QGridLayout()
        grid.setHorizontalSpacing(22)
        grid.setVerticalSpacing(14)

        def add_info(caption, value, r, c, special=False):
            cell = QVBoxLayout()
            cell.setSpacing(5)
            cap = QLabel(caption.upper())
            cap.setObjectName("fieldCaption")
            val = QLabel(value or "—")
            val.setObjectName("supportTypeValue" if special else "fieldValue")
            val.setWordWrap(True)
            cell.addWidget(cap)
            cell.addWidget(val)
            grid.addLayout(cell, r, c)

        add_info("Mã lịch hẹn", appointment_id, 0, 0)
        add_info("Bệnh nhân", patient_name, 0, 1)
        add_info("Loại hỗ trợ", support_type, 1, 0, True)
        add_info("Thời gian ghi nhận", created_at, 1, 1)
        info_layout.addLayout(grid)
        root.addWidget(info_card)

        content_card = QFrame()
        content_card.setObjectName("contentCard")
        content_layout = QVBoxLayout(content_card)
        content_layout.setContentsMargins(18, 16, 18, 18)
        content_layout.setSpacing(10)

        content_heading = QLabel("NỘI DUNG CÔNG VIỆC")
        content_heading.setObjectName("sectionHeading")
        content_layout.addWidget(content_heading)

        content_label = QLabel(content or "Không có nội dung ghi nhận.")
        content_label.setObjectName("contentText")
        content_label.setWordWrap(True)
        content_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        content_label.setMinimumHeight(110)
        content_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop
        )
        content_layout.addWidget(content_label)
        root.addWidget(content_card, 1)

        footer = QHBoxLayout()
        footer.addStretch()
        close_button = QPushButton("Đóng")
        close_button.setObjectName("closeDetailButton")
        close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        close_button.clicked.connect(dialog.accept)
        footer.addWidget(close_button)
        root.addLayout(footer)

        dialog.exec()

