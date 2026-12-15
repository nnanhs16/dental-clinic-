from PySide6.QtCore import QDate, Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
    QDateEdit,
)

DASHBOARD_STYLESHEET = """
QWidget#NurseDashboardPage {
    background-color: transparent;
}

QLabel#PageTitle {
    font-size: 22px;
    font-weight: 700;
    color: #0F172A;
}

QLabel#DateInfoLabel {
    font-size: 13px;
    font-weight: 500;
    color: #475569;
}

QLabel#MessageLabel {
    font-size: 13px;
    color: #475569;
}

QFrame#StatCard {
    background-color: #FFFFFF;
    border: 1px solid #D5DCE5;
    border-radius: 10px;
}

QLabel#StatCardTitle {
    font-size: 13px;
    font-weight: 600;
    color: #475569;
    border: none;
    background-color: transparent;
}

QLabel#StatCardValue {
    font-size: 28px;
    font-weight: 800;
    color: #2563EB;
    border: none;
    background-color: transparent;
}

QPushButton {
    background-color: #FFFFFF;
    color: #1E293B;
    border: 1px solid #CBD5E1;
    border-radius: 7px;
    padding: 7px 14px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #F1F5F9;
    border-color: #94A3B8;
}

QPushButton#PrimaryActionButton {
    background-color: #2563EB;
    color: #FFFFFF;
    border: 1px solid #2563EB;
}

QPushButton#PrimaryActionButton:hover {
    background-color: #1D4ED8;
    border-color: #1D4ED8;
}

"""


class NurseDashboardPage(QWidget):
    logout_requested = Signal()

    def __init__(
        self,
        controller,
        open_patients_callback=None,
        show_page_title: bool = False,
        parent=None,
    ):
        super().__init__(parent)
        self.setObjectName("NurseDashboardPage")

        self.controller = controller
        self.open_patients_callback = open_patients_callback
        self.show_page_title = show_page_title

        self._setup_ui()
        self.setStyleSheet(DASHBOARD_STYLESHEET)
        self.load_data()

    def _create_stat_card(self, title: str) -> QLabel:
        card = QFrame()
        card.setObjectName("StatCard")
        card.setFrameShape(QFrame.Shape.StyledPanel)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 14, 16, 14)
        card_layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setObjectName("StatCardTitle")

        value_label = QLabel("0")
        value_label.setObjectName("StatCardValue")
        value_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)

        value_label.card = card
        return value_label

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        if self.show_page_title:
            title = QLabel("Tổng quan công việc Y tá")
            title.setObjectName("PageTitle")
            layout.addWidget(title)

        # Bộ lọc ngày + nút Đăng xuất
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)

        filter_layout.addWidget(QLabel("Chọn ngày thống kê:"))

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setMinimumWidth(140)

        self.view_button = QPushButton("Xem tổng quan")
        self.view_button.setObjectName("PrimaryActionButton")
        self.view_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.view_button.clicked.connect(self.load_data)

        self.today_button = QPushButton("Hôm nay")
        self.today_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.today_button.clicked.connect(self.reset_today)


        filter_layout.addWidget(self.date_input)
        filter_layout.addWidget(self.view_button)
        filter_layout.addWidget(self.today_button)
        filter_layout.addStretch()

        layout.addLayout(filter_layout)

        # Ngày đang xem
        self.date_label = QLabel()
        self.date_label.setObjectName("DateInfoLabel")
        layout.addWidget(self.date_label)

        # Các thẻ thống kê
        grid = QGridLayout()
        grid.setSpacing(14)

        self.total_label = self._create_stat_card(
            "Ca khám được phân công"
        )
        self.checked_in_label = self._create_stat_card(
            "Bệnh nhân lễ tân đã xác nhận đến"
        )
        self.pending_label = self._create_stat_card(
            "Chưa chuẩn bị"
        )
        self.progress_label = self._create_stat_card(
            "Đang chuẩn bị"
        )
        self.completed_label = self._create_stat_card(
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
        self.message_label.setObjectName("MessageLabel")
        self.message_label.setWordWrap(True)
        layout.addWidget(self.message_label)

        # Nút thao tác
        buttons = QHBoxLayout()
        buttons.setSpacing(10)

        self.refresh_button = QPushButton("Làm mới dữ liệu")
        self.refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.refresh_button.clicked.connect(self.load_data)

        self.patients_button = QPushButton("Xem danh sách bệnh nhân")
        self.patients_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.patients_button.clicked.connect(self.open_patients)

        buttons.addWidget(self.refresh_button)
        buttons.addWidget(self.patients_button)
        buttons.addStretch()

        layout.addLayout(buttons)
        layout.addStretch()

    def reset_today(self):
        self.date_input.setDate(QDate.currentDate())
        self.load_data()

    def load_data(self):
        selected_date = self.date_input.date().toString("yyyy-MM-dd")
        display_date = self.date_input.date().toString("dd/MM/yyyy")

        self.view_button.setEnabled(False)
        self.refresh_button.setEnabled(False)
        self.date_label.setText(f"Đang xem tổng quan ngày: {display_date}")

        try:
            result = self.controller.get_appointments(date=selected_date)

            if not result.get("success"):
                self.reset_statistics()
                self.message_label.setText(
                    result.get("message", "Không thể tải dữ liệu tổng quan.")
                )
                return

            appointments = result.get("data") or []
            total = len(appointments)

            # Lọc các ca đã được lễ tân xác nhận đến (hỗ trợ cả CHECKED_IN / ARRIVED)
            arrived_statuses = {"CHECKED_IN", "ARRIVED", "IN_PROGRESS", "READY_FOR_DOCTOR"}
            checked_in = [
                item
                for item in appointments
                if str(item.get("status", "")).upper() in arrived_statuses
            ]

            pending = 0
            in_progress = 0
            completed = 0

            for item in checked_in:
                prep_status = str(
                    item.get("preparation_status")
                    or item.get("prep_status")
                    or "NOT_STARTED"
                ).upper()

                if prep_status == "NOT_STARTED":
                    pending += 1
                elif prep_status == "IN_PROGRESS":
                    in_progress += 1
                elif prep_status == "COMPLETED":
                    completed += 1

            self.total_label.setText(str(total))
            self.checked_in_label.setText(str(len(checked_in)))
            self.pending_label.setText(str(pending))
            self.progress_label.setText(str(in_progress))
            self.completed_label.setText(str(completed))

            self.message_label.setText(
                f"Ngày {display_date}: Có {total} ca được phân công, "
                f"{len(checked_in)} bệnh nhân đã được lễ tân xác nhận đến. "
                f"Trong đó {pending} ca chưa chuẩn bị, "
                f"{in_progress} ca đang chuẩn bị và "
                f"{completed} ca đã chuẩn bị."
            )

        except Exception as error:
            self.reset_statistics()
            self.message_label.setText(f"Lỗi tải dữ liệu: {error}")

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