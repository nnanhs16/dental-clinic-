from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QTextEdit,
    QPushButton,
    QFrame,
    QMessageBox,
    QListWidget,
    QListWidgetItem,
    QSpinBox,
    QScrollArea,
    QSizePolicy,
)

from PySide6.QtCore import Qt

from client.models.review_model import ReviewModel
from client.controllers.review_controller import ReviewController


class ReviewsPage(QWidget):
    """
    VIEW:
    Giao diện đánh giá dịch vụ bệnh nhân.

    MVC:
    View -> Controller -> Model -> APIService
    """

    def __init__(self, api_service):
        super().__init__()

        self.review_model = ReviewModel(api_service)

        self.review_controller = ReviewController(
            self.review_model
        )

        self.services = []
        self.reviews = []
        self.editing_review_id = None

        self.setup_ui()
        self.load_services()
        self.load_reviews()

    # ==================================================
    # STYLE
    # ==================================================

    def get_button_style(
        self,
        background,
        foreground,
        hover,
        border="none"
    ):

        return f"""
            QPushButton {{
                background-color: {background};
                color: {foreground};
                border: {border};
                border-radius: 8px;
                padding: 9px 16px;
                font-size: 13px;
                font-weight: 600;
            }}

            QPushButton:hover {{
                background-color: {hover};
            }}

            QPushButton:pressed {{
                background-color: {background};
            }}

            QPushButton:disabled {{
                background-color: #E2E8F0;
                color: #A0AEC0;
            }}
        """

    # ==================================================
    # SETUP UI
    # ==================================================

    def setup_ui(self):

        self.setStyleSheet("""
            ReviewsPage {
                background-color: #F3F5F8;
            }

            QLabel {
                color: #173B57;
                background: transparent;
            }
        """)

        # Main layout
        outer_layout = QVBoxLayout(self)

        outer_layout.setContentsMargins(
            0, 0, 0, 0
        )

        outer_layout.setSpacing(0)

        # Scroll area
        self.scroll_area = QScrollArea()

        self.scroll_area.setWidgetResizable(True)

        self.scroll_area.setFrameShape(
            QFrame.NoFrame
        )

        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )

        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #F3F5F8;
                border: none;
            }

            QScrollBar:vertical {
                background-color: #F3F5F8;
                width: 9px;
                margin: 2px;
                border-radius: 4px;
            }

            QScrollBar::handle:vertical {
                background-color: #CBD5E0;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #26938E;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        self.content_widget = QWidget()

        self.content_widget.setStyleSheet("""
            QWidget {
                background-color: #F3F5F8;
            }
        """)

        self.content_layout = QVBoxLayout(
            self.content_widget
        )

        self.content_layout.setContentsMargins(
            28, 24, 28, 28
        )

        self.content_layout.setSpacing(20)

        self.scroll_area.setWidget(
            self.content_widget
        )

        outer_layout.addWidget(
            self.scroll_area
        )

        # ==================================================
        # HEADER
        # ==================================================

        header_layout = QVBoxLayout()

        header_layout.setSpacing(7)

        title = QLabel(
            "Đánh giá dịch vụ"
        )

        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #173B57;
        """)

        subtitle = QLabel(
            "Chia sẻ trải nghiệm của bạn để giúp phòng khám "
            "nâng cao chất lượng dịch vụ."
        )

        subtitle.setWordWrap(True)

        subtitle.setStyleSheet("""
            font-size: 13px;
            color: #718096;
        """)

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)

        self.content_layout.addLayout(
            header_layout
        )

        # ==================================================
        # FORM CARD
        # ==================================================

        self.form_card = QFrame()

        self.form_card.setObjectName(
            "formCard"
        )

        self.form_card.setStyleSheet("""
            QFrame#formCard {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 14px;
            }
        """)

        form_layout = QVBoxLayout(
            self.form_card
        )

        form_layout.setContentsMargins(
            24, 22, 24, 24
        )

        form_layout.setSpacing(16)

        # Form title
        form_title_layout = QHBoxLayout()

        form_title = QLabel(
            "Gửi đánh giá"
        )

        form_title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #173B57;
        """)

        form_title_layout.addWidget(
            form_title
        )

        form_title_layout.addStretch()

        self.editing_label = QLabel(
            "ĐANG CHỈNH SỬA"
        )

        self.editing_label.setVisible(
            False
        )

        self.editing_label.setStyleSheet("""
            background-color: #FFF4D6;
            color: #9A6700;
            border-radius: 6px;
            padding: 5px 9px;
            font-size: 11px;
            font-weight: bold;
        """)

        form_title_layout.addWidget(
            self.editing_label
        )

        form_layout.addLayout(
            form_title_layout
        )

        # ==================================================
        # SERVICE
        # ==================================================

        service_section = QVBoxLayout()

        service_section.setSpacing(7)

        service_label = QLabel(
            "Dịch vụ"
        )

        service_label.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #334155;
        """)

        self.service_combo = QComboBox()

        self.service_combo.setMinimumHeight(
            44
        )

        self.service_combo.setCursor(
            Qt.PointingHandCursor
        )

        self.service_combo.setMaxVisibleItems(
            8
        )

        self.service_combo.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        self.service_combo.setStyleSheet("""
            QComboBox {
                background-color: #FFFFFF;
                color: #173B57;
                border: 1px solid #D5DEE8;
                border-radius: 8px;
                padding: 9px 12px;
                font-size: 13px;
            }

            QComboBox:hover {
                border: 1px solid #26938E;
            }

            QComboBox:focus {
                border: 1px solid #26938E;
            }

            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 35px;
                border-left: 1px solid #E2E8F0;
                border-top-right-radius: 8px;
                border-bottom-right-radius: 8px;
            }

            QComboBox::down-arrow {
                width: 10px;
                height: 10px;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                color: #173B57;
                border: 1px solid #D5DEE8;
                border-radius: 6px;
                selection-background-color: #E6F4F3;
                selection-color: #173B57;
                outline: none;
                padding: 5px;
            }

            QComboBox QAbstractItemView::item {
                min-height: 34px;
                padding: 8px 10px;
                border-radius: 5px;
            }

            QComboBox QAbstractItemView::item:hover {
                background-color: #E6F4F3;
                color: #173B57;
            }

            QComboBox QAbstractItemView::item:selected {
                background-color: #D5EFED;
                color: #173B57;
            }
        """)

        service_section.addWidget(
            service_label
        )

        service_section.addWidget(
            self.service_combo
        )

        form_layout.addLayout(
            service_section
        )

        # ==================================================
        # RATING
        # ==================================================

        rating_section = QVBoxLayout()

        rating_section.setSpacing(7)

        rating_label = QLabel(
            "Mức độ hài lòng"
        )

        rating_label.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #334155;
        """)

        self.rating_input = QSpinBox()

        self.rating_input.setRange(
            1, 5
        )

        self.rating_input.setValue(
            5
        )

        self.rating_input.setSuffix(
            " / 5 sao"
        )

        self.rating_input.setMinimumHeight(
            44
        )

        self.rating_input.setCursor(
            Qt.PointingHandCursor
        )

        self.rating_input.setStyleSheet("""
            QSpinBox {
                background-color: white;
                color: #173B57;
                border: 1px solid #D5DEE8;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
            }

            QSpinBox:hover {
                border: 1px solid #26938E;
            }

            QSpinBox:focus {
                border: 1px solid #26938E;
            }

            QSpinBox::up-button {
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 28px;
                border: none;
            }

            QSpinBox::down-button {
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 28px;
                border: none;
            }
        """)

        rating_section.addWidget(
            rating_label
        )

        rating_section.addWidget(
            self.rating_input
        )

        form_layout.addLayout(
            rating_section
        )

        # ==================================================
        # COMMENT
        # ==================================================

        comment_section = QVBoxLayout()

        comment_section.setSpacing(7)

        comment_label = QLabel(
            "Nội dung đánh giá"
        )

        comment_label.setStyleSheet("""
            font-size: 13px;
            font-weight: 600;
            color: #334155;
        """)

        self.comment_input = QTextEdit()

        self.comment_input.setPlaceholderText(
            "Hãy chia sẻ trải nghiệm của bạn về dịch vụ, "
            "bác sĩ hoặc chất lượng chăm sóc..."
        )

        self.comment_input.setMinimumHeight(
            125
        )

        self.comment_input.setMaximumHeight(
            180
        )

        self.comment_input.setStyleSheet("""
            QTextEdit {
                background-color: white;
                color: #334155;
                border: 1px solid #D5DEE8;
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }

            QTextEdit:hover {
                border: 1px solid #26938E;
            }

            QTextEdit:focus {
                border: 1px solid #26938E;
            }
        """)

        comment_section.addWidget(
            comment_label
        )

        comment_section.addWidget(
            self.comment_input
        )

        form_layout.addLayout(
            comment_section
        )

        # ==================================================
        # FORM BUTTONS
        # ==================================================

        button_layout = QHBoxLayout()

        button_layout.setSpacing(
            10
        )

        button_layout.addStretch()

        self.clear_button = QPushButton(
            "Làm mới"
        )

        self.clear_button.setCursor(
            Qt.PointingHandCursor
        )

        self.clear_button.setMinimumHeight(
            42
        )

        self.clear_button.setMinimumWidth(
            105
        )

        self.clear_button.setStyleSheet(
            self.get_button_style(
                "#EDF2F7",
                "#4A5568",
                "#DDE6EF",
                "1px solid #D5DEE8"
            )
        )

        self.clear_button.clicked.connect(
            self.reset_form
        )

        self.submit_button = QPushButton(
            "★  Gửi đánh giá"
        )

        self.submit_button.setCursor(
            Qt.PointingHandCursor
        )

        self.submit_button.setMinimumHeight(
            42
        )

        self.submit_button.setMinimumWidth(
            155
        )

        self.submit_button.setStyleSheet(
            self.get_button_style(
                "#26938E",
                "white",
                "#207D79"
            )
        )

        self.submit_button.clicked.connect(
            self.submit_review
        )

        button_layout.addWidget(
            self.clear_button
        )

        button_layout.addWidget(
            self.submit_button
        )

        form_layout.addLayout(
            button_layout
        )

        self.content_layout.addWidget(
            self.form_card
        )

        # ==================================================
        # REVIEW HEADER
        # ==================================================

        reviews_header = QHBoxLayout()

        reviews_title = QLabel(
            "Đánh giá của tôi"
        )

        reviews_title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: #173B57;
        """)

        self.refresh_button = QPushButton(
            "⟳  Làm mới danh sách"
        )

        self.refresh_button.setCursor(
            Qt.PointingHandCursor
        )

        self.refresh_button.setStyleSheet(
            self.get_button_style(
                "#FFFFFF",
                "#26938E",
                "#E6F4F3",
                "1px solid #C5E5E2"
            )
        )

        self.refresh_button.clicked.connect(
            self.load_reviews
        )

        reviews_header.addWidget(
            reviews_title
        )

        reviews_header.addStretch()

        reviews_header.addWidget(
            self.refresh_button
        )

        self.content_layout.addLayout(
            reviews_header
        )

        # ==================================================
        # REVIEW LIST
        # ==================================================

        self.review_list = QListWidget()

        self.review_list.setSpacing(
            12
        )

        self.review_list.setMinimumHeight(
            180
        )

        self.review_list.setStyleSheet("""
            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
            }

            QListWidget::item {
                background-color: transparent;
                border: none;
                padding: 0px;
            }

            QListWidget::item:selected {
                background-color: transparent;
                border: none;
            }
        """)

        self.content_layout.addWidget(
            self.review_list
        )

        self.content_layout.addStretch()

    # ==================================================
    # LOAD SERVICES
    # ==================================================

    def load_services(self):

        result = (
            self.review_controller.get_services()
        )

        if not result.get("success"):

            self.show_error(
                "Không thể tải dịch vụ",
                result
            )

            return

        self.services = result.get(
            "data",
            []
        )

        self.service_combo.clear()

        for service in self.services:

            if not service.get(
                "is_active",
                True
            ):
                continue

            service_id = service.get(
                "id"
            )

            service_name = service.get(
                "name",
                service.get(
                    "service_name",
                    "Dịch vụ"
                )
            )

            self.service_combo.addItem(
                service_name,
                service_id
            )

    # ==================================================
    # LOAD REVIEWS
    # ==================================================

    def load_reviews(self):

        result = (
            self.review_controller.get_reviews()
        )

        if not result.get("success"):

            self.show_error(
                "Không thể tải đánh giá",
                result
            )

            return

        self.reviews = result.get(
            "data",
            []
        )

        self.review_list.clear()

        if not self.reviews:

            self.show_empty_reviews()

            return

        for review in self.reviews:

            self.add_review_card(
                review
            )

    # ==================================================
    # EMPTY STATE
    # ==================================================

    def show_empty_reviews(self):

        container = QWidget()

        container.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)

        layout = QVBoxLayout(
            container
        )

        layout.setContentsMargins(
            20, 25, 20, 25
        )

        layout.setSpacing(
            10
        )

        icon = QLabel(
            "☆"
        )

        icon.setAlignment(
            Qt.AlignCenter
        )

        icon.setStyleSheet("""
            font-size: 35px;
            color: #A0AEC0;
            border: none;
        """)

        title = QLabel(
            "Bạn chưa có đánh giá nào"
        )

        title.setAlignment(
            Qt.AlignCenter
        )

        title.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            color: #4A5568;
            border: none;
        """)

        description = QLabel(
            "Hãy gửi đánh giá đầu tiên về dịch vụ bạn đã sử dụng."
        )

        description.setAlignment(
            Qt.AlignCenter
        )

        description.setWordWrap(
            True
        )

        description.setStyleSheet("""
            font-size: 13px;
            color: #718096;
            border: none;
        """)

        layout.addWidget(icon)
        layout.addWidget(title)
        layout.addWidget(description)

        item = QListWidgetItem()

        item.setSizeHint(
            container.sizeHint()
        )

        self.review_list.addItem(
            item
        )

        self.review_list.setItemWidget(
            item,
            container
        )

    # ==================================================
    # REVIEW CARD
    # ==================================================

    def add_review_card(
        self,
        review
    ):

        review_id = review.get(
            "id"
        )

        service_name = review.get(
            "service_name",
            "Dịch vụ"
        )

        rating = int(
            review.get(
                "rating",
                0
            )
        )

        comment = review.get(
            "comment",
            ""
        )

        date_text = review.get(
            "created_at",
            ""
        )

        # =====================================
        # CARD
        # =====================================

        card = QFrame()

        card.setObjectName(
            "reviewCard"
        )

        card.setStyleSheet("""
            QFrame#reviewCard {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)

        card_layout = QVBoxLayout(
            card
        )

        card_layout.setContentsMargins(
            20, 17, 20, 17
        )

        card_layout.setSpacing(
            12
        )

        # =====================================
        # HEADER
        # =====================================

        header_layout = QHBoxLayout()

        header_layout.setSpacing(
            8
        )

        service_label = QLabel(
            service_name
        )

        service_label.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            color: #173B57;
            border: none;
        """)

        stars_label = QLabel(
            "★" * rating +
            "☆" * (5 - rating)
        )

        stars_label.setStyleSheet("""
            font-size: 17px;
            color: #F6B93B;
            border: none;
        """)

        header_layout.addWidget(
            service_label
        )

        header_layout.addStretch()

        header_layout.addWidget(
            stars_label
        )

        card_layout.addLayout(
            header_layout
        )

        # =====================================
        # COMMENT
        # =====================================

        comment_label = QLabel(
            comment if comment else
            "Không có nội dung nhận xét."
        )

        comment_label.setWordWrap(
            True
        )

        comment_label.setStyleSheet("""
            font-size: 13px;
            color: #64748B;
            border: none;
        """)

        card_layout.addWidget(
            comment_label
        )

        # =====================================
        # DATE
        # =====================================

        if date_text:

            date_label = QLabel(
                f"Ngày đánh giá: {date_text}"
            )

            date_label.setStyleSheet("""
                font-size: 11px;
                color: #94A3B8;
                border: none;
            """)

            card_layout.addWidget(
                date_label
            )

        # =====================================
        # BUTTONS
        # =====================================

        buttons_layout = QHBoxLayout()

        buttons_layout.setSpacing(
            10
        )

        buttons_layout.addStretch()

        edit_button = QPushButton(
            "✎  Chỉnh sửa"
        )

        edit_button.setCursor(
            Qt.PointingHandCursor
        )

        edit_button.setMinimumHeight(
            36
        )

        edit_button.setMinimumWidth(
            115
        )

        edit_button.setStyleSheet(
            self.get_button_style(
                "#E6F4F3",
                "#218B87",
                "#26938E"
            )
        )

        delete_button = QPushButton(
            "✕  Xóa"
        )

        delete_button.setCursor(
            Qt.PointingHandCursor
        )

        delete_button.setMinimumHeight(
            36
        )

        delete_button.setMinimumWidth(
            85
        )

        delete_button.setStyleSheet(
            self.get_button_style(
                "#FDECEC",
                "#DC4C4C",
                "#DC4C4C"
            )
        )

        edit_button.clicked.connect(
            lambda checked=False,
            r=review:
            self.edit_review(r)
        )

        delete_button.clicked.connect(
            lambda checked=False,
            rid=review_id:
            self.delete_review(rid)
        )

        buttons_layout.addWidget(
            edit_button
        )

        buttons_layout.addWidget(
            delete_button
        )

        card_layout.addLayout(
            buttons_layout
        )

        # =====================================
        # LIST ITEM
        # =====================================

        item = QListWidgetItem()

        item.setSizeHint(
            card.sizeHint()
        )

        self.review_list.addItem(
            item
        )

        self.review_list.setItemWidget(
            item,
            card
        )

    # ==================================================
    # SUBMIT REVIEW
    # ==================================================

    def submit_review(self):

        service_id = (
            self.service_combo.currentData()
        )

        rating = (
            self.rating_input.value()
        )

        comment = (
            self.comment_input
            .toPlainText()
            .strip()
        )

        if self.editing_review_id is None:

            result = (
                self.review_controller.create_review(
                    service_id,
                    rating,
                    comment
                )
            )

            success_message = (
                "Đánh giá của bạn đã được gửi thành công."
            )

        else:

            result = (
                self.review_controller.update_review(
                    self.editing_review_id,
                    service_id,
                    rating,
                    comment
                )
            )

            success_message = (
                "Đánh giá đã được cập nhật thành công."
            )

        if result.get("success"):

            QMessageBox.information(
                self,
                "Thành công",
                success_message
            )

            self.reset_form()

            self.load_reviews()

        else:

            self.show_error(
                "Không thể gửi đánh giá",
                result
            )

    # ==================================================
    # EDIT REVIEW
    # ==================================================

    def edit_review(
        self,
        review
    ):

        self.editing_review_id = (
            review.get("id")
        )

        service_id = review.get(
            "service"
        )

        index = self.service_combo.findData(
            service_id
        )

        if index >= 0:

            self.service_combo.setCurrentIndex(
                index
            )

        self.rating_input.setValue(
            int(
                review.get(
                    "rating",
                    5
                )
            )
        )

        self.comment_input.setPlainText(
            review.get(
                "comment",
                ""
            )
        )

        self.submit_button.setText(
            "✓  Cập nhật đánh giá"
        )

        self.editing_label.setVisible(
            True
        )

        self.form_card.setStyleSheet("""
            QFrame#formCard {
                background-color: white;
                border: 1px solid #E8C76A;
                border-radius: 14px;
            }
        """)

        self.form_card.setFocus()

        self.scroll_area.verticalScrollBar().setValue(
            0
        )

    # ==================================================
    # DELETE REVIEW
    # ==================================================

    def delete_review(
        self,
        review_id
    ):

        answer = QMessageBox.question(
            self,
            "Xác nhận xóa",
            "Bạn có chắc chắn muốn xóa đánh giá này không?",
            QMessageBox.Yes |
            QMessageBox.No,
            QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            return

        result = (
            self.review_controller.delete_review(
                review_id
            )
        )

        if result.get("success"):

            QMessageBox.information(
                self,
                "Thành công",
                "Đã xóa đánh giá."
            )

            self.load_reviews()

            if self.editing_review_id == review_id:

                self.reset_form()

        else:

            self.show_error(
                "Không thể xóa đánh giá",
                result
            )

    # ==================================================
    # RESET FORM
    # ==================================================

    def reset_form(self):

        self.editing_review_id = None

        self.rating_input.setValue(
            5
        )

        self.comment_input.clear()

        self.submit_button.setText(
            "★  Gửi đánh giá"
        )

        self.editing_label.setVisible(
            False
        )

        self.form_card.setStyleSheet("""
            QFrame#formCard {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 14px;
            }
        """)

    # ==================================================
    # SHOW ERROR
    # ==================================================

    def show_error(
        self,
        title,
        result
    ):

        error_data = result.get(
            "data"
        )

        message = ""

        if isinstance(error_data, dict):

            messages = []

            for key, value in error_data.items():

                if isinstance(value, list):

                    value = ", ".join(
                        str(item)
                        for item in value
                    )

                messages.append(
                    f"{key}: {value}"
                )

            message = "\n".join(
                messages
            )

        elif isinstance(error_data, str):

            message = error_data

        if not message:

            message = result.get(
                "message",
                "Đã xảy ra lỗi."
            )

        QMessageBox.warning(
            self,
            title,
            message
        )