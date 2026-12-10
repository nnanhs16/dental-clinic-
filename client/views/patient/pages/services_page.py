from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QFrame,
    QGridLayout,
    QScrollArea
)
from PySide6.QtCore import Qt, Signal


class ServicesPage(QWidget):
    booking_requested = Signal(dict)

    """
    VIEW:
    Hiển thị danh sách dịch vụ nha khoa.
    Nhận Controller được inject từ bên ngoài.
    Không tự khởi tạo Model hoặc Controller.
    """

    def __init__(self, service_controller=None):
        super().__init__()

        self.service_controller = service_controller
        self.services = []

        self.setup_ui()
        self.load_services()

    # ==================================================
    # SETUP STYLE
    # ==================================================

    def setup_style(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FB;
                color: #172B4D;
                font-family: Arial;
            }

            QLabel {
                background-color: transparent;
            }

            QLineEdit {
                background-color: white;
                border: 1px solid #DCE5EF;
                border-radius: 8px;
                padding: 11px;
                font-size: 13px;
            }

            QPushButton {
                background-color: #278F8B;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px 18px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #207A77;
            }

            QPushButton#bookingButton {
                background-color: #278F8B;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 9px 14px;
                font-weight: bold;
            }
            QPushButton#bookingButton:hover {
                background-color: #207A77;
            }

            QFrame#serviceCard {
                background-color: white;
                border: 1px solid #E4EAF1;
                border-radius: 12px;
            }

            QLabel#serviceName {
                font-size: 17px;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#serviceDescription {
                font-size: 13px;
                color: #718096;
            }

            QLabel#servicePrice {
                font-size: 18px;
                font-weight: bold;
                color: #278F8B;
            }

            QLabel#serviceInfo {
                font-size: 12px;
                color: #718096;
            }
        """)

    # ==================================================
    # SETUP UI
    # ==================================================

    def setup_ui(self):

        self.setup_style()

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(18)

        # Tiêu đề
        title = QLabel("Dịch vụ nha khoa")
        title.setStyleSheet(
            "font-size: 23px; font-weight: bold;"
        )

        subtitle = QLabel(
            "Khám phá các dịch vụ chăm sóc răng miệng "
            "tại Dental Care."
        )

        subtitle.setStyleSheet(
            "font-size: 13px; color: #718096;"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # Thanh tìm kiếm
        search_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Nhập tên dịch vụ cần tìm..."
        )

        self.search_input.textChanged.connect(
            self.filter_services
        )

        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.clicked.connect(
            self.load_services
        )

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.refresh_button)

        main_layout.addLayout(search_layout)

        # Khu vực hiển thị dịch vụ
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)

        self.content_widget = QWidget()

        self.grid_layout = QGridLayout(
            self.content_widget
        )

        self.grid_layout.setSpacing(18)
        self.grid_layout.setContentsMargins(
            5, 5, 5, 5
        )

        self.scroll_area.setWidget(
            self.content_widget
        )

        main_layout.addWidget(self.scroll_area)

        # Trạng thái
        self.status_label = QLabel("")
        self.status_label.setStyleSheet(
            "color: #718096; font-size: 12px;"
        )

        main_layout.addWidget(self.status_label)

    # ==================================================
    # VIEW -> CONTROLLER: LOAD SERVICES
    # ==================================================

    def load_services(self):

        if not self.service_controller:

            self.status_label.setText(
                "Chưa khởi tạo ServiceController."
            )

            return

        self.refresh_button.setEnabled(False)

        self.status_label.setText(
            "Đang tải danh sách dịch vụ..."
        )

        try:

            result = self.service_controller.get_services()

            if not result.get("success"):

                self.status_label.setText(
                    result.get(
                        "message",
                        "Không thể tải dịch vụ."
                    )
                )

                return

            self.services = result.get("data", [])

            self.search_input.clear()

            self.display_services(
                self.services
            )

        except Exception as exc:

            self.status_label.setText(
                f"Lỗi tải dịch vụ: {exc}"
            )

        finally:

            self.refresh_button.setEnabled(True)

    # ==================================================
    # VIEW -> CONTROLLER: SEARCH
    # ==================================================

    def filter_services(self):

        keyword = self.search_input.text().strip()

        if not self.service_controller:
            return

        filtered_services = (
            self.service_controller.filter_services(
                self.services,
                keyword
            )
        )

        self.display_services(
            filtered_services
        )

    # ==================================================
    # VIEW: DISPLAY SERVICES
    # ==================================================

    def display_services(self, services):

        # Xóa các card cũ
        while self.grid_layout.count():

            item = self.grid_layout.takeAt(0)
            widget = item.widget()

            if widget:
                widget.deleteLater()

        # Không có dịch vụ
        if not services:

            empty_label = QLabel(
                "Không tìm thấy dịch vụ phù hợp."
            )

            empty_label.setAlignment(
                Qt.AlignCenter
            )

            empty_label.setStyleSheet("""
                font-size: 15px;
                color: #718096;
                padding: 30px;
            """)

            self.grid_layout.addWidget(
                empty_label,
                0,
                0
            )

            self.status_label.setText(
                "Không có dịch vụ để hiển thị."
            )

            return

        # Tạo card
        for index, service in enumerate(services):

            card = self.create_service_card(
                service
            )

            row = index // 2
            column = index % 2

            self.grid_layout.addWidget(
                card,
                row,
                column
            )

        self.status_label.setText(
            f"Tìm thấy {len(services)} dịch vụ."
        )

    # ==================================================
    # VIEW: CREATE SERVICE CARD
    # ==================================================

    def create_service_card(self, service):

        card = QFrame()
        card.setObjectName("serviceCard")
        card.setMinimumHeight(190)

        layout = QVBoxLayout(card)

        layout.setContentsMargins(
            20, 18, 20, 18
        )

        layout.setSpacing(10)

        # Tên dịch vụ
        name = QLabel(
            service.get(
                "name",
                "Dịch vụ"
            )
        )

        name.setObjectName(
            "serviceName"
        )

        name.setWordWrap(True)

        # Danh mục
        category = QLabel(
            service.get("category_display")
            or service.get(
                "category",
                "Nha khoa"
            )
        )

        category.setStyleSheet("""
            color: #278F8B;
            font-size: 12px;
            font-weight: bold;
        """)

        # Mô tả
        description = QLabel(
            service.get("description")
            or "Chưa có mô tả."
        )

        description.setObjectName(
            "serviceDescription"
        )

        description.setWordWrap(True)

        # Giá
        price = service.get(
            "price",
            0
        )

        try:

            price_text = (
                f"{float(price):,.0f} VNĐ"
            )

        except (ValueError, TypeError):

            price_text = f"{price} VNĐ"

        price_label = QLabel(
            price_text
        )

        price_label.setObjectName(
            "servicePrice"
        )

        # Thời gian
        duration = service.get(
            "duration",
            0
        )

        duration_label = QLabel(
            f"Thời gian thực hiện: {duration} phút"
        )

        duration_label.setObjectName(
            "serviceInfo"
        )

        # Thêm vào card
        layout.addWidget(name)
        layout.addWidget(category)
        layout.addWidget(description)
        layout.addStretch()
        layout.addWidget(price_label)
        layout.addWidget(duration_label)

        # Bệnh nhân chọn dịch vụ trước, sau đó mới chọn bác sĩ.
        booking_button = QPushButton("ĐẶT LỊCH NGAY")
        booking_button.setObjectName("bookingButton")
        booking_button.clicked.connect(
            lambda checked=False, selected=dict(service):
            self.booking_requested.emit(selected)
        )
        layout.addWidget(booking_button)

        return card