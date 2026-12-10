
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFormLayout,
    QLineEdit,
    QTextEdit,
    QPushButton,
    QMessageBox,
)
from PySide6.QtCore import Qt


class SupportPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)

        # ==============================
        # TITLE
        # ==============================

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
            "Ghi nhận nội dung hỗ trợ trong phạm vi "
            "nhiệm vụ được phân công."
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

        # ==============================
        # FORM
        # ==============================

        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        self.appointment_id_input = QLineEdit()
        self.appointment_id_input.setPlaceholderText(
            "Nhập mã lịch hẹn"
        )

        self.support_type_input = QLineEdit()
        self.support_type_input.setPlaceholderText(
            "Ví dụ: Chuẩn bị dụng cụ"
        )

        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText(
            "Nhập nội dung hỗ trợ..."
        )
        self.note_input.setMinimumHeight(150)

        form_layout.addRow(
            "Mã lịch hẹn:",
            self.appointment_id_input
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

        # ==============================
        # SAVE BUTTON
        # ==============================

        self.save_button = QPushButton(
            "Ghi nhận hỗ trợ"
        )
        self.save_button.setMinimumHeight(42)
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
                padding: 10px;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton:disabled {
                background-color: #93B4F5;
            }
        """)

        self.save_button.clicked.connect(
            self.save_support_note
        )

        main_layout.addWidget(self.save_button)
        main_layout.addStretch()

    # ==============================
    # SAVE SUPPORT NOTE
    # ==============================

    def save_support_note(self):
        appointment_text = (
            self.appointment_id_input.text().strip()
        )

        support_type = (
            self.support_type_input.text().strip()
        )

        note = (
            self.note_input.toPlainText().strip()
        )

        # Validate appointment ID
        if not appointment_text:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "M hãy nhập mã lịch hẹn."
            )
            self.appointment_id_input.setFocus()
            return

        try:
            appointment_id = int(appointment_text)

            if appointment_id <= 0:
                raise ValueError

        except ValueError:
            QMessageBox.warning(
                self,
                "Mã lịch hẹn không hợp lệ",
                "Mã lịch hẹn phải là số nguyên dương."
            )
            self.appointment_id_input.setFocus()
            return

        # Validate support type
        if not support_type:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "M hãy nhập loại hỗ trợ."
            )
            self.support_type_input.setFocus()
            return

        # Validate note
        if not note:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "M hãy nhập nội dung hỗ trợ."
            )
            self.note_input.setFocus()
            return

        # Check controller method
        if not hasattr(
            self.assistant_controller,
            "create_support_log"
        ):
            QMessageBox.critical(
                self,
                "Chưa kết nối chức năng",
                "Controller chưa có hàm create_support_log()."
            )
            return

        # ==============================
        # CALL CONTROLLER
        # ==============================

        self.save_button.setEnabled(False)
        self.save_button.setText("Đang ghi nhận...")

        try:
            result = (
                self.assistant_controller.create_support_log(
                    appointment_id,
                    support_type,
                    note
                )
            )

            if not isinstance(result, dict):
                QMessageBox.warning(
                    self,
                    "Lỗi",
                    "Server trả về dữ liệu không hợp lệ."
                )
                return

            if result.get("success"):
                QMessageBox.information(
                    self,
                    "Thành công",
                    result.get(
                        "message",
                        "Đã ghi nhận hỗ trợ thành công."
                    )
                )

                # Chỉ xóa dữ liệu khi lưu thành công
                self.appointment_id_input.clear()
                self.support_type_input.clear()
                self.note_input.clear()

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
            self.save_button.setText(
                "Ghi nhận hỗ trợ"
            )
