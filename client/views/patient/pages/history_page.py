from datetime import datetime
from zoneinfo import ZoneInfo

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QMessageBox,
    QDialog,
    QFormLayout,
    QDateTimeEdit,
    QDialogButtonBox,
    QHeaderView,
)
from PySide6.QtCore import Qt, QDateTime
from PySide6.QtGui import QColor


# ==========================================================
# DIALOG ĐỔI LỊCH KHÁM
# ==========================================================

class RescheduleDialog(QDialog):
    """Dialog cho phép bệnh nhân chọn ngày giờ khám mới."""

    def __init__(self, current_datetime, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Đổi lịch khám")
        self.setMinimumWidth(380)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.datetime_edit = QDateTimeEdit()
        self.datetime_edit.setCalendarPopup(True)
        self.datetime_edit.setDisplayFormat("dd/MM/yyyy HH:mm")
        self.datetime_edit.setMinimumDateTime(QDateTime.currentDateTime())

        try:
            current = datetime.fromisoformat(
                str(current_datetime).replace("Z", "+00:00")
            )
            if current.tzinfo:
                current = current.astimezone(ZoneInfo("Asia/Ho_Chi_Minh"))
            self.datetime_edit.setDateTime(QDateTime(current))
        except (ValueError, AttributeError, TypeError):
            self.datetime_edit.setDateTime(
                QDateTime.currentDateTime().addDays(1)
            )

        form.addRow("Ngày giờ mới:", self.datetime_edit)
        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.button(QDialogButtonBox.Ok).setText("Xác nhận")
        buttons.button(QDialogButtonBox.Cancel).setText("Hủy")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_datetime(self):
        """Trả về ngày giờ theo múi giờ Việt Nam."""
        selected = self.datetime_edit.dateTime().toPython()
        return selected.replace(
            tzinfo=ZoneInfo("Asia/Ho_Chi_Minh")
        ).isoformat()


# ==========================================================
# HISTORY PAGE
# ==========================================================

class HistoryPage(QWidget):
    """
    Trang lịch hẹn và lịch sử khám của bệnh nhân.

    - Hiển thị dữ liệu thông qua Controller.
    - Không gọi Socket trực tiếp.
    - Nhấn đúp vào hồ sơ khám để xem chi tiết.
    """

    def __init__(self, history_controller=None):
        super().__init__()

        self.history_controller = history_controller
        self.appointments = []
        self.medical_records = []

        self.setStyleSheet("""
            QWidget {
                background-color: #F5F7FB;
                color: #172B4D;
                font-family: "Segoe UI", Arial;
                font-size: 13px;
            }
            QLabel { background: transparent; }
            QLabel#pageTitle {
                color: #142B4E;
                font-size: 25px;
                font-weight: 700;
            }
            QLabel#pageSubtitle {
                color: #718096;
                font-size: 13px;
            }
            QLabel#statusLabel {
                color: #64748B;
                font-size: 12px;
                padding: 5px 2px;
            }
            QTabWidget::pane {
                background: #FFFFFF;
                border: 1px solid #E5EAF1;
                border-radius: 12px;
                top: -1px;
            }
            QTabBar { background: transparent; }
            QTabBar::tab {
                background: #E9EEF5;
                color: #607089;
                padding: 11px 23px;
                min-width: 105px;
                margin-right: 6px;
                border: 1px solid #E5EAF1;
                border-bottom: none;
                border-top-left-radius: 9px;
                border-top-right-radius: 9px;
                font-weight: 600;
            }
            QTabBar::tab:selected {
                background: #FFFFFF;
                color: #168A86;
                border-color: #E5EAF1;
            }
            QTabBar::tab:hover:!selected {
                background: #F1F5F9;
                color: #1B7775;
            }
            QTableWidget {
                background: #FFFFFF;
                alternate-background-color: #F8FAFC;
                border: none;
                gridline-color: transparent;
                color: #243B5A;
                font-size: 13px;
                selection-background-color: #E3F4F2;
                selection-color: #163C50;
                outline: 0;
            }
            QTableWidget::item {
                padding: 8px 7px;
                border-bottom: 1px solid #EDF1F5;
            }
            QTableWidget::item:selected {
                background: #E3F4F2;
                color: #163C50;
            }
            QHeaderView::section {
                background: #F1F5F9;
                color: #52647D;
                padding: 13px 8px;
                border: none;
                border-bottom: 1px solid #E5EAF1;
                font-size: 12px;
                font-weight: 700;
            }
            QScrollBar:vertical {
                background: #F1F5F9;
                width: 9px;
                margin: 3px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #CBD5E1;
                min-height: 28px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover { background: #94A3B8; }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical { height: 0; }
            QPushButton {
                background: #218F8B;
                color: #FFFFFF;
                border: none;
                border-radius: 8px;
                padding: 9px 16px;
                min-height: 18px;
                font-weight: 650;
            }
            QPushButton:hover { background: #197C78; }
            QPushButton:pressed { background: #146B68; }
            QPushButton:disabled {
                background: #B8C8D0;
                color: #F8FAFC;
            }
            QPushButton#refreshButton {
                background: #E5F3F2;
                color: #167C78;
                border: 1px solid #D1EAE8;
                padding: 9px 16px;
            }
            QPushButton#refreshButton:hover { background: #D7EEEC; }
            QPushButton#cancelButton {
                background: #FCE8E7;
                color: #C2413B;
                border: 1px solid #F7D3D0;
            }
            QPushButton#cancelButton:hover { background: #F8D8D5; }
            QDialog { background: #FFFFFF; }
            QDateTimeEdit {
                background: #FFFFFF;
                border: 1px solid #DCE4ED;
                border-radius: 7px;
                padding: 9px;
                min-height: 22px;
            }
            QDateTimeEdit:focus { border: 1px solid #218F8B; }
            QLabel#detailTitle {
                color: #142B4E;
                font-size: 21px;
                font-weight: 700;
                padding-bottom: 8px;
            }
            QLabel#fieldLabel {
                color: #64748B;
                font-weight: 600;
                padding: 7px;
            }
            QLabel#fieldValue {
                color: #243B5A;
                background-color: #FFFFFF;
                border: 1px solid #E5EAF1;
                border-radius: 6px;
                padding: 8px;
            }
        """)

        self.setup_ui()

    # ==================================================
    # XÂY DỰNG GIAO DIỆN
    # ==================================================

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 22)
        main_layout.setSpacing(12)

        title = QLabel("Lịch hẹn và lịch sử khám")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Theo dõi lịch hẹn, kết quả khám và lịch tái khám của bạn."
        )
        subtitle.setObjectName("pageSubtitle")

        top_layout = QHBoxLayout()
        top_layout.addWidget(title)
        top_layout.addStretch()

        self.refresh_button = QPushButton("↻  Làm mới dữ liệu")
        self.refresh_button.setObjectName("refreshButton")
        self.refresh_button.setCursor(Qt.PointingHandCursor)
        self.refresh_button.clicked.connect(self.load_all_data)
        top_layout.addWidget(self.refresh_button)

        main_layout.addLayout(top_layout)
        main_layout.addWidget(subtitle)

        self.tabs = QTabWidget()

        # Tab lịch hẹn
        appointment_tab = QWidget()
        appointment_layout = QVBoxLayout(appointment_tab)

        self.appointment_table = QTableWidget()
        self.appointment_table.setColumnCount(6)
        self.appointment_table.setHorizontalHeaderLabels([
            "Mã lịch",
            "Bác sĩ",
            "Dịch vụ",
            "Ngày giờ",
            "Trạng thái",
            "Thao tác",
        ])
        self.configure_table(self.appointment_table)
        appointment_layout.addWidget(self.appointment_table)
        self.tabs.addTab(appointment_tab, "Lịch hẹn")

        # Tab lịch sử khám
        record_tab = QWidget()
        record_layout = QVBoxLayout(record_tab)

        self.record_table = QTableWidget()
        self.record_table.setColumnCount(6)
        self.record_table.setHorizontalHeaderLabels([
            "Ngày khám",
            "Bác sĩ",
            "Dịch vụ",
            "Chẩn đoán",
            "Kết quả",
            "Tái khám",
        ])
        self.configure_table(self.record_table)

        # Nhấn đúp vào dòng hồ sơ để xem chi tiết
        self.record_table.cellDoubleClicked.connect(
            self.show_medical_record_detail
        )

        record_layout.addWidget(self.record_table)
        self.tabs.addTab(record_tab, "Lịch sử khám")

        main_layout.addWidget(self.tabs)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        main_layout.addWidget(self.status_label)

    # ==================================================
    # CẤU HÌNH TABLE
    # ==================================================

    def configure_table(self, table):
        table.setAlternatingRowColors(True)
        table.setShowGrid(False)
        table.setWordWrap(False)
        table.setFocusPolicy(Qt.NoFocus)
        table.verticalHeader().setDefaultSectionSize(48)
        table.setSelectionBehavior(QTableWidget.SelectRows)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setMinimumHeight(420)
        table.setSortingEnabled(False)
        table.horizontalHeader().setMinimumSectionSize(90)
        table.setColumnWidth(0, 105)

    # ==================================================
    # TẢI DỮ LIỆU
    # ==================================================

    def load_all_data(self):
        if not self.history_controller:
            self.status_label.setText("Chưa kết nối Controller.")
            return

        get_appointments = getattr(
            self.history_controller, "get_appointments", None
        )
        get_records = getattr(
            self.history_controller, "get_medical_records", None
        )

        if not callable(get_appointments) or not callable(get_records):
            self.status_label.setText(
                "Controller chưa có hàm tải lịch hẹn/hồ sơ khám."
            )
            return

        self.status_label.setText("Đang tải dữ liệu...")
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("Đang tải...")

        try:
            appointment_result = get_appointments()
            record_result = get_records()

            if not isinstance(appointment_result, dict):
                appointment_result = {
                    "success": False,
                    "message": "Kết quả tải lịch hẹn không hợp lệ.",
                }

            if not isinstance(record_result, dict):
                record_result = {
                    "success": False,
                    "message": "Kết quả tải hồ sơ khám không hợp lệ.",
                }

            if appointment_result.get("success"):
                data = appointment_result.get("data", [])
                self.appointments = data if isinstance(data, list) else []
                self.display_appointments()
            else:
                self.appointments = []
                self.appointment_table.setRowCount(0)

            if record_result.get("success"):
                data = record_result.get("data", [])
                self.medical_records = data if isinstance(data, list) else []
                self.display_medical_records()
            else:
                self.medical_records = []
                self.record_table.setRowCount(0)

            if (
                appointment_result.get("success")
                and record_result.get("success")
            ):
                self.status_label.setText(
                    f"Có {len(self.appointments)} lịch hẹn và "
                    f"{len(self.medical_records)} hồ sơ khám."
                )
            else:
                messages = []
                if not appointment_result.get("success"):
                    messages.append(
                        "Lịch hẹn: "
                        + str(appointment_result.get("message", "Tải thất bại"))
                    )
                if not record_result.get("success"):
                    messages.append(
                        "Hồ sơ khám: "
                        + str(record_result.get("message", "Tải thất bại"))
                    )
                self.status_label.setText(" | ".join(messages))

        except Exception as exc:
            self.status_label.setText(f"Lỗi tải dữ liệu: {exc}")
            QMessageBox.warning(
                self,
                "Không thể làm mới dữ liệu",
                f"Đã xảy ra lỗi khi tải dữ liệu:\n{exc}",
            )
        finally:
            self.refresh_button.setEnabled(True)
            self.refresh_button.setText("↻  Làm mới dữ liệu")

    # ==================================================
    # FORMAT NGÀY GIỜ
    # ==================================================

    def format_datetime(self, value):
        if not value:
            return "Chưa cập nhật"

        try:
            dt = datetime.fromisoformat(
                str(value).replace("Z", "+00:00")
            )
            if dt.tzinfo:
                dt = dt.astimezone(ZoneInfo("Asia/Ho_Chi_Minh"))
            return dt.strftime("%d/%m/%Y %H:%M")
        except (ValueError, AttributeError, TypeError):
            return str(value)

    # ==================================================
    # HIỂN THỊ LỊCH HẸN
    # ==================================================

    def display_appointments(self):
        self.appointment_table.setRowCount(len(self.appointments))

        for row, appointment in enumerate(self.appointments):
            values = [
                appointment.get("id", ""),
                appointment.get("doctor_name")
                or appointment.get("doctor", ""),
                appointment.get("service_name", ""),
                self.format_datetime(
                    appointment.get("appointment_datetime")
                ),
                appointment.get("status", ""),
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.appointment_table.setItem(row, column, item)

                if column == 4:
                    status_colors = {
                        "PENDING": ("#FFF4D6", "#946200"),
                        "CONFIRMED": ("#E3F4F2", "#167C78"),
                        "COMPLETED": ("#E8EEF8", "#365B91"),
                        "CANCELLED": ("#FCE8E7", "#C2413B"),
                        "NO_SHOW": ("#F1EAFE", "#7650A8"),
                    }
                    bg, fg = status_colors.get(
                        str(value).upper(),
                        ("#F1F5F9", "#52647D"),
                    )
                    item.setBackground(QColor(bg))
                    item.setForeground(QColor(fg))
                    font = item.font()
                    font.setBold(True)
                    item.setFont(font)

            action_widget = QWidget()
            action_layout = QHBoxLayout(action_widget)
            action_layout.setContentsMargins(3, 3, 3, 3)
            action_layout.setSpacing(5)

            status = str(appointment.get("status", "")).upper()

            if status in ("PENDING", "CONFIRMED"):
                change_button = QPushButton("Đổi lịch")
                change_button.setCursor(Qt.PointingHandCursor)
                change_button.setMinimumWidth(76)
                change_button.clicked.connect(
                    lambda checked=False, a=appointment:
                    self.reschedule_appointment(a)
                )

                cancel_button = QPushButton("Hủy")
                cancel_button.setCursor(Qt.PointingHandCursor)
                cancel_button.setMinimumWidth(64)
                cancel_button.setObjectName("cancelButton")
                cancel_button.clicked.connect(
                    lambda checked=False, a=appointment:
                    self.cancel_appointment(a)
                )

                action_layout.addWidget(change_button)
                action_layout.addWidget(cancel_button)
            else:
                label = QLabel("Không có thao tác")
                label.setAlignment(Qt.AlignCenter)
                action_layout.addWidget(label)

            self.appointment_table.setCellWidget(
                row, 5, action_widget
            )

    # ==================================================
    # HIỂN THỊ DANH SÁCH HỒ SƠ KHÁM
    # ==================================================

    def display_medical_records(self):
        self.record_table.setRowCount(len(self.medical_records))

        for row, record in enumerate(self.medical_records):
            values = [
                self.format_datetime(record.get("examination_date")),
                record.get("doctor_name", ""),
                record.get("service_name", ""),
                record.get("diagnosis", ""),
                record.get("result", ""),
                self.format_datetime(record.get("follow_up_date"))
                if record.get("follow_up_date")
                else "Không có",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
                item.setToolTip(str(value))

                # Lưu ID hồ sơ ở cột đầu tiên để truy vấn chi tiết.
                if column == 0:
                    item.setData(Qt.UserRole, record.get("id"))

                self.record_table.setItem(row, column, item)

        self.record_table.setToolTip(
            "Nhấn đúp vào một hồ sơ để xem thông tin chi tiết."
        )

    # ==================================================
    # XEM CHI TIẾT HỒ SƠ KHÁM
    # ==================================================

    def show_medical_record_detail(self, row, column):
        item = self.record_table.item(row, 0)
        if item is None:
            return

        record_id = item.data(Qt.UserRole)
        if not record_id:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Không tìm thấy mã hồ sơ khám.",
            )
            return

        if not self.history_controller:
            QMessageBox.warning(
                self,
                "Lỗi",
                "Chưa kết nối HistoryController.",
            )
            return

        get_detail = getattr(
            self.history_controller,
            "get_medical_record_detail",
            None,
        )
        if not callable(get_detail):
            QMessageBox.warning(
                self,
                "Thiếu chức năng",
                "HistoryController chưa có hàm lấy chi tiết hồ sơ khám.",
            )
            return

        try:
            result = get_detail(record_id)
        except Exception as exc:
            QMessageBox.warning(
                self,
                "Lỗi tải hồ sơ",
                f"Không thể tải chi tiết hồ sơ:\n{exc}",
            )
            return

        if not isinstance(result, dict) or not result.get("success"):
            self.show_socket_error(
                "Không thể tải chi tiết hồ sơ",
                result if isinstance(result, dict) else {
                    "message": "Phản hồi từ Server không hợp lệ."
                },
            )
            return

        record = result.get("data", {})
        if not isinstance(record, dict):
            QMessageBox.warning(
                self,
                "Lỗi dữ liệu",
                "Thông tin hồ sơ khám không hợp lệ.",
            )
            return

        self.open_medical_record_dialog(record)

    def open_medical_record_dialog(self, record):
        dialog = QDialog(self)
        dialog.setWindowTitle("Chi tiết hồ sơ khám")
        dialog.setMinimumWidth(560)
        dialog.setMinimumHeight(430)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(12)

        title = QLabel("CHI TIẾT HỒ SƠ KHÁM")
        title.setObjectName("detailTitle")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        fields = [
            ("Mã hồ sơ", "id"),
            ("Ngày khám", "examination_date"),
            ("Bác sĩ", "doctor_name"),
            ("Dịch vụ", "service_name"),
            ("Chẩn đoán", "diagnosis"),
            ("Kết quả khám", "result"),
            ("Phương pháp điều trị", "treatment"),
            ("Ngày tái khám", "follow_up_date"),
            ("Mã lịch hẹn", "appointment_id"),
        ]

        for label_text, key in fields:
            value = record.get(key)

            if value in (None, ""):
                display_value = "Chưa cập nhật"
            elif key in ("examination_date", "follow_up_date"):
                display_value = self.format_datetime(value)
            else:
                display_value = str(value)

            label = QLabel(label_text)
            label.setObjectName("fieldLabel")

            value_label = QLabel(display_value)
            value_label.setObjectName("fieldValue")
            value_label.setWordWrap(True)
            value_label.setTextInteractionFlags(
                Qt.TextSelectableByMouse
            )

            form.addRow(label, value_label)

        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.button(QDialogButtonBox.Close).setText("Đóng")
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        dialog.exec()

    # ==================================================
    # ĐỔI LỊCH
    # ==================================================

    def reschedule_appointment(self, appointment):
        appointment_id = appointment.get("id")
        current_datetime = appointment.get("appointment_datetime", "")

        dialog = RescheduleDialog(current_datetime, self)
        if dialog.exec() != QDialog.Accepted:
            return

        new_datetime = dialog.get_datetime()

        result = self.history_controller.reschedule_appointment(
            appointment_id,
            new_datetime,
        )

        if result.get("success"):
            QMessageBox.information(
                self,
                "Thành công",
                "Đã gửi yêu cầu đổi lịch thành công.",
            )
            self.load_all_data()
        else:
            self.show_socket_error("Không thể đổi lịch", result)

    # ==================================================
    # HỦY LỊCH
    # ==================================================

    def cancel_appointment(self, appointment):
        appointment_id = appointment.get("id")

        answer = QMessageBox.question(
            self,
            "Xác nhận hủy lịch",
            f"Bạn có chắc muốn hủy lịch hẹn #{appointment_id} không?",
            QMessageBox.Yes | QMessageBox.No,
        )

        if answer != QMessageBox.Yes:
            return

        result = self.history_controller.cancel_appointment(
            appointment_id
        )

        if result.get("success"):
            QMessageBox.information(
                self,
                "Thành công",
                "Lịch hẹn đã được hủy.",
            )
            self.load_all_data()
        else:
            self.show_socket_error("Không thể hủy lịch", result)

    # ==================================================
    # HIỂN THỊ LỖI SOCKET
    # ==================================================

    def show_socket_error(self, title, result):
        error_data = result.get("data") or {}

        if isinstance(error_data, dict) and error_data:
            message = "\n".join(
                f"{key}: {value}"
                for key, value in error_data.items()
            )
        else:
            message = result.get("message", "Đã xảy ra lỗi.")

        QMessageBox.warning(self, title, str(message))
