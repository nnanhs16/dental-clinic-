
from datetime import date

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFrame,
)
from PySide6.QtCore import Qt



class ReceptionStatCard(QFrame):
    """Thẻ thống kê riêng dành cho giao diện Lễ tân."""

    def __init__(self, title, value, description, icon=""):
        super().__init__()

        self.setObjectName("receptionStatCard")
        self.setMinimumHeight(130)

        self.setStyleSheet("""
            QFrame#receptionStatCard {
                background-color: white;
                border: 1px solid #E8EDF3;
                border-radius: 10px;
            }

            QLabel#receptionCardTitle {
                color: #718096;
                font-size: 13px;
            }

            QLabel#receptionCardValue {
                color: #172B4D;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#receptionCardDescription {
                color: #278F8B;
                font-size: 12px;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 15, 18, 15)
        layout.setSpacing(8)

        self.title_label = QLabel(f"{icon}  {title}")
        self.title_label.setObjectName("receptionCardTitle")

        self.value_label = QLabel(str(value))
        self.value_label.setObjectName("receptionCardValue")

        self.description_label = QLabel(description)
        self.description_label.setObjectName(
            "receptionCardDescription"
        )

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.description_label)
        layout.addStretch()

    def set_value(self, value):
        self.value_label.setText(str(value))

class DashboardPage(QWidget):

    def __init__(self, appointment_controller=None):
        super().__init__()

        self.appointment_controller = appointment_controller

        self.setup_ui()

    def setup_ui(self):

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        # ============================
        # TITLE
        # ============================

        header_layout = QHBoxLayout()

        title_layout = QVBoxLayout()
        title_layout.setSpacing(5)

        title = QLabel("Tổng quan hoạt động")
        title.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: #172B4D;
        """)

        description = QLabel(
            "Theo dõi lịch hẹn và tình trạng tiếp đón bệnh nhân."
        )
        description.setStyleSheet("""
            font-size: 12px;
            color: #718096;
        """)

        title_layout.addWidget(title)
        title_layout.addWidget(description)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        self.refresh_button = QPushButton("↻  Làm mới")
        self.refresh_button.setFixedSize(110, 38)
        self.refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #2F80ED;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1769C2;
            }
        """)

        self.refresh_button.clicked.connect(self.load_data)

        header_layout.addWidget(self.refresh_button)
        main_layout.addLayout(header_layout)

        # ============================
        # STATISTICS
        # ============================

        stats_layout = QGridLayout()
        stats_layout.setSpacing(15)

        self.total_card = ReceptionStatCard(
            "Tổng lịch hẹn hôm nay",
            0,
            "Tất cả lịch hẹn",
            "▦"
        )

        self.checked_in_card = ReceptionStatCard(
            "Bệnh nhân đã đến",
            0,
            "Đã ghi nhận tiếp đón",
            "♙"
        )

        self.waiting_card = ReceptionStatCard(
            "Đang chờ",
            0,
            "Chờ được tiếp nhận",
            "◷"
        )

        self.no_show_card = ReceptionStatCard(
            "Vắng mặt",
            0,
            "Không đến theo lịch",
            "!"
        )

        cards = [
            self.total_card,
            self.checked_in_card,
            self.waiting_card,
            self.no_show_card
        ]

        for index, card in enumerate(cards):
            stats_layout.addWidget(
                card,
                index // 2,
                index % 2
            )

        main_layout.addLayout(stats_layout)

        # ============================
        # APPOINTMENT TABLE TITLE
        # ============================

        table_title = QLabel("Lịch hẹn hôm nay")
        table_title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #172B4D;
        """)

        main_layout.addWidget(table_title)

        # ============================
        # TABLE CONTAINER
        # ============================

        table_container = QFrame()
        table_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E8EDF3;
                border-radius: 8px;
            }
        """)

        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(10, 10, 10, 10)

        self.appointment_table = QTableWidget(0, 6)

        self.appointment_table.setHorizontalHeaderLabels([
            "Thời gian",
            "Mã bệnh nhân",
            "Bệnh nhân",
            "Số điện thoại",
            "Dịch vụ",
            "Trạng thái"
        ])

        self.appointment_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.appointment_table.verticalHeader().setVisible(False)
        self.appointment_table.setMinimumHeight(280)
        self.appointment_table.setAlternatingRowColors(True)
        self.appointment_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.appointment_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.appointment_table.setStyleSheet("""
            QTableWidget {
                border: none;
                gridline-color: #E8EDF3;
                alternate-background-color: #F8FAFC;
                color: #172B4D;
            }

            QHeaderView::section {
                background-color: #F4F7FB;
                color: #52627A;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        table_layout.addWidget(self.appointment_table)
        main_layout.addWidget(table_container)

        # ============================
        # MESSAGE
        # ============================

        self.message_label = QLabel("")
        self.message_label.setStyleSheet("""
            color: #718096;
            font-size: 12px;
        """)

        main_layout.addWidget(self.message_label)
        main_layout.addStretch()

    # ============================
    # LOAD DATA
    # ============================

    def load_data(self):

        self.refresh_button.setEnabled(False)
        self.message_label.setText("Đang tải dữ liệu...")

        try:
            self.load_statistics()
            self.load_appointments()

        except Exception as error:
            self.message_label.setText(
                f"Không thể tải dữ liệu: {error}"
            )

        finally:
            self.refresh_button.setEnabled(True)

    # ============================
    # LOAD STATISTICS
    # ============================

    def load_statistics(self):

        if not self.appointment_controller:
            self.message_label.setText(
                "Chưa kết nối AppointmentController."
            )
            return

        result = self.appointment_controller.get_dashboard_summary()

        if not result.get("success"):
            self.message_label.setText(
                result.get("message", "Không thể tải thống kê.")
            )
            return

        summary = result.get("data") or {}

        self.total_card.set_value(
            str(summary.get("total", summary.get("total_appointments", 0)))
        )

        self.checked_in_card.set_value(
            str(summary.get("checked_in", 0))
        )

        self.waiting_card.set_value(
            str(summary.get("waiting", 0))
        )

        self.no_show_card.set_value(
            str(summary.get("no_show", 0))
        )

    # ============================
    # LOAD APPOINTMENTS
    # ============================

    def load_appointments(self):

        if not self.appointment_controller:
            return

        result = self.appointment_controller.get_appointments(
            appointment_date=date.today().isoformat()
        )

        if not result.get("success"):
            self.message_label.setText(
                result.get("message", "Không thể tải lịch hẹn.")
            )
            return

        appointments = result.get("data") or []

        self.set_appointments(appointments)

        self.message_label.setText(
            f"Đã tải {len(appointments)} lịch hẹn hôm nay."
        )

    # ============================
    # DISPLAY APPOINTMENTS
    # ============================

    def set_appointments(self, appointments):

        self.appointment_table.setRowCount(0)

        status_names = {
            "PENDING": "Chờ xác nhận",
            "CONFIRMED": "Đã xác nhận",
            "CHECKED_IN": "Đã đến",
            "COMPLETED": "Hoàn thành",
            "CANCELLED": "Đã hủy",
            "NO_SHOW": "Vắng mặt"
        }

        for appointment in appointments:

            row = self.appointment_table.rowCount()
            self.appointment_table.insertRow(row)

            appointment_datetime = appointment.get(
                "appointment_datetime"
            )

            if appointment_datetime:
                time_text = str(appointment_datetime)

                if " " in time_text:
                    time_text = time_text.split(" ")[1][:5]
                elif "T" in time_text:
                    time_text = time_text.split("T")[1][:5]
            else:
                time_text = ""

            values = [
                time_text,
                appointment.get("patient_code", ""),
                appointment.get("patient_name", ""),
                appointment.get("patient_phone", ""),
                appointment.get("service_name", ""),
                status_names.get(
                    str(appointment.get("status", "")).upper(),
                    appointment.get("status", "")
                )
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value or ""))

                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                self.appointment_table.setItem(
                    row,
                    column,
                    item
                )

        if not appointments:
            self.message_label.setText(
                "Hôm nay chưa có lịch hẹn."
            )
