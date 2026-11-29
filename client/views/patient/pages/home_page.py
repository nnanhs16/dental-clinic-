from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QGridLayout,
)

from PySide6.QtCore import Qt, Signal


class HomePage(QWidget):
    booking_requested = Signal()
    navigation_requested = Signal(str)

    def __init__(self, user_data=None, home_controller=None):
        super().__init__()

        self.user_data = user_data or {}
        self.home_controller = home_controller

        self.setup_ui()

    # ==================================================
    # STYLE
    # ==================================================

    def setup_style(self):
        self.setObjectName("homePage")

        self.setStyleSheet("""
            QWidget#homePage {
                background-color: #F4F7FB;
                color: #172B4D;
                font-family: Arial;
            }

            QLabel {
                background-color: transparent;
            }

            QFrame#card {
                background-color: white;
                border: 1px solid #E8EDF3;
                border-radius: 12px;
            }

            QLabel#heading {
                background-color: transparent;
                font-size: 23px;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#subheading {
                background-color: transparent;
                font-size: 14px;
                color: #718096;
            }

            QLabel#cardTitle {
                background-color: transparent;
                font-size: 15px;
                font-weight: bold;
                color: #52627A;
            }

            QLabel#cardValue {
                background-color: transparent;
                font-size: 25px;
                font-weight: bold;
                color: #278F8B;
            }

            QLabel#cardDescription {
                background-color: transparent;
                font-size: 12px;
                color: #718096;
            }

            QPushButton#bookingButton {
                background-color: #278F8B;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 13px 22px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#bookingButton:hover {
                background-color: #207A77;
            }

            QPushButton#quickButton {
                background-color: white;
                border: 1px solid #DCE5EF;
                border-radius: 8px;
                padding: 13px;
                text-align: left;
                color: #172B4D;
                font-size: 13px;
            }

            QPushButton#quickButton:hover {
                border: 1px solid #278F8B;
                background-color: #F0FAF9;
            }

            QPushButton#refreshButton {
                background-color: white;
                color: #278F8B;
                border: 1px solid #DCE5EF;
                border-radius: 8px;
                padding: 8px 14px;
                font-weight: bold;
            }

            QPushButton#refreshButton:hover {
                background-color: #F0FAF9;
                border: 1px solid #278F8B;
            }

            QPushButton:disabled {
                background-color: #E2E8F0;
                color: #94A3B8;
            }
        """)

    # ==================================================
    # SETUP UI
    # ==================================================

    def setup_ui(self):
        self.setup_style()

        main_layout = QVBoxLayout(self)

        main_layout.setContentsMargins(
            30, 25, 30, 25
        )

        main_layout.setSpacing(22)

        # ==================================================
        # HEADER
        # ==================================================

        welcome_layout = QHBoxLayout()

        welcome_info = QVBoxLayout()

        welcome_info.setSpacing(8)

        name = (
            self.user_data.get("full_name")
            or self.user_data.get("username")
            or "Bạn"
        )

        self.heading = QLabel(
            f"Xin chào, {name}!"
        )

        self.heading.setObjectName(
            "heading"
        )

        subtitle = QLabel(
            "Chào mừng bạn đến với hệ thống chăm sóc "
            "răng miệng Dental Care."
        )

        subtitle.setObjectName(
            "subheading"
        )

        subtitle.setWordWrap(True)

        welcome_info.addWidget(
            self.heading
        )

        welcome_info.addWidget(
            subtitle
        )

        welcome_layout.addLayout(
            welcome_info
        )

        welcome_layout.addStretch()

        # Nút làm mới

        self.refresh_button = QPushButton(
            "⟳  Làm mới"
        )

        self.refresh_button.setObjectName(
            "refreshButton"
        )

        self.refresh_button.setCursor(
            Qt.PointingHandCursor
        )

        self.refresh_button.clicked.connect(
            self.load_statistics
        )

        welcome_layout.addWidget(
            self.refresh_button
        )

        # Nút đặt lịch

        booking_button = QPushButton(
            "+ Đặt lịch khám"
        )

        booking_button.setObjectName(
            "bookingButton"
        )

        booking_button.setCursor(
            Qt.PointingHandCursor
        )

        booking_button.clicked.connect(
            self.booking_requested.emit
        )

        welcome_layout.addWidget(
            booking_button
        )

        main_layout.addLayout(
            welcome_layout
        )

        # ==================================================
        # STATISTICS CARDS
        # ==================================================

        grid = QGridLayout()

        grid.setSpacing(18)

        self.appointment_card = self.create_card(
            "Lịch hẹn sắp tới",
            "0",
            "Cuộc hẹn"
        )

        self.records_card = self.create_card(
            "Lịch sử khám",
            "0",
            "Lần khám"
        )

        self.services_card = self.create_card(
            "Dịch vụ nha khoa",
            "0",
            "Dịch vụ"
        )

        grid.addWidget(
            self.appointment_card,
            0,
            0
        )

        grid.addWidget(
            self.records_card,
            0,
            1
        )

        grid.addWidget(
            self.services_card,
            0,
            2
        )

        main_layout.addLayout(
            grid
        )

        # ==================================================
        # INTRODUCTION CARD
        # ==================================================

        intro_card = QFrame()

        intro_card.setObjectName(
            "card"
        )

        intro_layout = QVBoxLayout(
            intro_card
        )

        intro_layout.setContentsMargins(
            22, 20, 22, 20
        )

        intro_layout.setSpacing(
            12
        )

        intro_title = QLabel(
            "Chăm sóc nụ cười của bạn"
        )

        intro_title.setStyleSheet("""
            background-color: transparent;
            font-size: 19px;
            font-weight: bold;
            color: #173B57;
        """)

        intro_text = QLabel(
            "Dental Care đồng hành cùng bạn trong hành trình "
            "chăm sóc sức khỏe răng miệng. "
            "Hãy đặt lịch để được bác sĩ tư vấn và thăm khám."
        )

        intro_text.setWordWrap(
            True
        )

        intro_text.setStyleSheet("""
            background-color: transparent;
            font-size: 14px;
            color: #718096;
        """)

        intro_layout.addWidget(
            intro_title
        )

        intro_layout.addWidget(
            intro_text
        )

        main_layout.addWidget(
            intro_card
        )

        # ==================================================
        # QUICK ACCESS
        # ==================================================

        quick_title = QLabel(
            "Truy cập nhanh"
        )

        quick_title.setStyleSheet("""
            background-color: transparent;
            font-size: 19px;
            font-weight: bold;
            color: #173B57;
        """)

        main_layout.addWidget(
            quick_title
        )

        quick_layout = QHBoxLayout()

        quick_layout.setSpacing(
            15
        )

        quick_items = [
            ("✚   Xem dịch vụ", "services"),
            ("♙   Tìm bác sĩ", "doctors"),
            ("▤   Lịch sử khám", "history"),
            ("♧   Hồ sơ cá nhân", "account"),
        ]

        for title, page_id in quick_items:

            button = QPushButton(
                title
            )

            button.setObjectName(
                "quickButton"
            )

            button.setCursor(
                Qt.PointingHandCursor
            )

            button.clicked.connect(
                lambda checked=False, p=page_id:
                self.open_page(p)
            )

            quick_layout.addWidget(
                button
            )

        main_layout.addLayout(
            quick_layout
        )

        main_layout.addStretch()

    # ==================================================
    # CREATE CARD
    # ==================================================

    def create_card(
        self,
        title,
        value,
        description
    ):

        card = QFrame()

        card.setObjectName(
            "card"
        )

        layout = QVBoxLayout(
            card
        )

        layout.setContentsMargins(
            20, 18, 20, 18
        )

        layout.setSpacing(
            10
        )

        # Card title

        title_label = QLabel(
            title
        )

        title_label.setObjectName(
            "cardTitle"
        )

        # Card value

        value_label = QLabel(
            value
        )

        value_label.setObjectName(
            "cardValue"
        )

        # Card description

        description_label = QLabel(
            description
        )

        description_label.setObjectName(
            "cardDescription"
        )

        layout.addWidget(
            title_label
        )

        layout.addWidget(
            value_label
        )

        layout.addWidget(
            description_label
        )

        # Lưu label hiển thị số liệu

        card.value_label = value_label

        return card

    # ==================================================
    # LOAD STATISTICS
    # ==================================================

    def load_statistics(self):

        if not self.home_controller:

            self.show_statistics_error(
                "Chưa khởi tạo HomeController."
            )

            return

        self.refresh_button.setEnabled(
            False
        )

        self.refresh_button.setText(
            "Đang tải..."
        )

        try:

            result = (
                self.home_controller
                .get_dashboard_statistics()
            )

            if not result or not result.get("success"):

                message = (
                    result.get(
                        "message",
                        "Không thể tải dữ liệu trang chủ."
                    )
                    if result
                    else "Không nhận được dữ liệu từ Controller."
                )

                self.show_statistics_error(
                    message
                )

                return

            data = result.get("data") or {}

            # Lịch hẹn sắp tới

            self.appointment_card.value_label.setText(
                str(
                    data.get(
                        "upcoming_appointments",
                        0
                    )
                )
            )

            # Lịch sử khám

            self.records_card.value_label.setText(
                str(
                    data.get(
                        "medical_records",
                        0
                    )
                )
            )

            # Dịch vụ

            self.services_card.value_label.setText(
                str(
                    data.get(
                        "services",
                        0
                    )
                )
            )

            message = result.get(
                "message",
                ""
            )

            if (
                message
                and message != "Tải dữ liệu thành công."
            ):

                self.heading.setToolTip(
                    message
                )

            else:

                self.heading.setToolTip(
                    ""
                )

        except Exception as exc:

            self.show_statistics_error(
                f"Đã xảy ra lỗi khi tải thống kê: {exc}"
            )

        finally:

            self.refresh_button.setEnabled(
                True
            )

            self.refresh_button.setText(
                "⟳  Làm mới"
            )

    # ==================================================
    # SHOW ERROR
    # ==================================================

    def show_statistics_error(
        self,
        message
    ):

        self.heading.setToolTip(
            message
        )

    # ==================================================
    # NAVIGATION
    # ==================================================

    def open_page(
        self,
        page_id
    ):

        # View chỉ phát tín hiệu yêu cầu điều hướng.
        # MainWindow nhận tín hiệu và thực hiện điều hướng.

        self.navigation_requested.emit(
            page_id
        )