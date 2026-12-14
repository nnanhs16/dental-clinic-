
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFrame,
    QGridLayout, QDateEdit, QMessageBox
)
from PySide6.QtCore import QDate, Qt


class NurseDashboardPage(QWidget):

    def __init__(self, controller, open_patients_callback=None):
        super().__init__()

        self.controller = controller
        self.open_patients_callback = open_patients_callback

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(18)

        # Tiêu đề
        title = QLabel("Tổng quan công việc Y tá")
        title.setStyleSheet(
            "font-size:24px;font-weight:bold;"
        )
        layout.addWidget(title)

        # Bộ lọc ngày
        filter_layout = QHBoxLayout()

        filter_layout.addWidget(QLabel("Chọn ngày thống kê:"))

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setMinimumWidth(140)

        self.view_button = QPushButton("Xem tổng quan")
        self.view_button.clicked.connect(self.load_data)

        self.today_button = QPushButton("Hôm nay")
        self.today_button.clicked.connect(self.reset_today)

        filter_layout.addWidget(self.date_input)
        filter_layout.addWidget(self.view_button)
        filter_layout.addWidget(self.today_button)
        filter_layout.addStretch()

        layout.addLayout(filter_layout)

        # Ngày đang xem
        self.date_label = QLabel()
        self.date_label.setStyleSheet(
            "font-size:14px;color:#475467;"
        )
        layout.addWidget(self.date_label)

        # Các thẻ thống kê
        grid = QGridLayout()
        grid.setSpacing(14)

        self.total_label = self.create_stat_card(
            "Ca khám được phân công"
        )

        self.checked_in_label = self.create_stat_card(
            "Bệnh nhân đã tiếp nhận"
        )

        self.pending_label = self.create_stat_card(
            "Chưa chuẩn bị"
        )

        self.progress_label = self.create_stat_card(
            "Đang chuẩn bị"
        )

        self.completed_label = self.create_stat_card(
            "Đã chuẩn bị"
        )

        grid.addWidget(self.total_label.card, 0, 0)
        grid.addWidget(self.checked_in_label.card, 0, 1)
        grid.addWidget(self.pending_label.card, 1, 0)
        grid.addWidget(self.progress_label.card, 1, 1)
        grid.addWidget(self.completed_label.card, 2, 0, 1, 2)

        layout.addLayout(grid)

        # Thông báo
        self.message_label = QLabel("")
        self.message_label.setWordWrap(True)
        self.message_label.setStyleSheet(
            "color:#475467;font-size:13px;"
        )
        layout.addWidget(self.message_label)

        # Nút thao tác
        buttons = QHBoxLayout()

        self.refresh_button = QPushButton("Làm mới dữ liệu")
        self.refresh_button.clicked.connect(self.load_data)

        patients_button = QPushButton("Xem danh sách bệnh nhân")
        patients_button.clicked.connect(self.open_patients)

        buttons.addWidget(self.refresh_button)
        buttons.addWidget(patients_button)
        buttons.addStretch()

        layout.addLayout(buttons)
        layout.addStretch()

        # Tải dữ liệu ngày hiện tại lần đầu
        self.load_data()

    def create_stat_card(self, title):
        card = QFrame()
        card.setFrameShape(QFrame.Shape.StyledPanel)

        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #d5dce5;
                border-radius: 8px;
            }
        """)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "font-size:14px;color:#555;border:none;"
        )

        value_label = QLabel("0")
        value_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft
        )
        value_label.setStyleSheet(
            "font-size:28px;font-weight:bold;"
            "color:#2563eb;border:none;"
        )

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        # Giữ tham chiếu tới card để thêm vào Grid
        value_label.card = card

        return value_label

    def reset_today(self):
        self.date_input.setDate(QDate.currentDate())
        self.load_data()

    def load_data(self):
        selected_date = self.date_input.date().toString(
            "yyyy-MM-dd"
        )

        display_date = self.date_input.date().toString(
            "dd/MM/yyyy"
        )

        self.view_button.setEnabled(False)
        self.refresh_button.setEnabled(False)

        self.date_label.setText(
            f"Đang xem tổng quan ngày: {display_date}"
        )

        try:
            result = self.controller.get_appointments(
                date=selected_date
            )

            if not result.get("success"):
                self.reset_statistics()
                self.message_label.setText(
                    result.get(
                        "message",
                        "Không thể tải dữ liệu tổng quan."
                    )
                )
                return

            appointments = result.get("data") or []

            # Tổng số ca được phân công trong ngày
            total = len(appointments)

            # Bệnh nhân đã được lễ tân tiếp nhận
            checked_in = [
                item for item in appointments
                if str(item.get("status", "")).upper()
                == "CHECKED_IN"
            ]

            pending = 0
            in_progress = 0
            completed = 0

            for item in checked_in:
                preparation_status = str(
                    item.get("preparation_status")
                    or "NOT_STARTED"
                ).upper()

                if preparation_status == "NOT_STARTED":
                    pending += 1

                elif preparation_status == "IN_PROGRESS":
                    in_progress += 1

                elif preparation_status == "COMPLETED":
                    completed += 1

            # Cập nhật giao diện
            self.total_label.setText(str(total))
            self.checked_in_label.setText(
                str(len(checked_in))
            )
            self.pending_label.setText(str(pending))
            self.progress_label.setText(str(in_progress))
            self.completed_label.setText(str(completed))

            self.message_label.setText(
                f"Ngày {display_date}: Có {total} ca được phân công, "
                f"{len(checked_in)} bệnh nhân đã tiếp nhận. "
                f"Trong đó {pending} ca chưa chuẩn bị, "
                f"{in_progress} ca đang chuẩn bị và "
                f"{completed} ca đã chuẩn bị."
            )

        except Exception as error:
            self.reset_statistics()
            self.message_label.setText(
                f"Lỗi tải dữ liệu: {error}"
            )

        finally:
            self.view_button.setEnabled(True)
            self.refresh_button.setEnabled(True)

    def reset_statistics(self):
        self.total_label.setText("0")
        self.checked_in_label.setText("0")
        self.pending_label.setText("0")
        self.progress_label.setText("0")
        self.completed_label.setText("0")

    def open_patients(self):
        if self.open_patients_callback:
            self.open_patients_callback()
