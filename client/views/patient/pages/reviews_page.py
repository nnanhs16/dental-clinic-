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


class ReviewsPage(QWidget):
    """
    VIEW:
    Giao diện đánh giá dịch vụ bệnh nhân.

    MVC:
    View -> Controller -> Model -> SocketService
    """

    def __init__(self, review_controller=None):
        super().__init__()

        # Controller được truyền từ MainWindow
        self.review_controller = review_controller

        self.services = []
        self.reviews = []
        self.editing_review_id = None

        self.setup_ui()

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
            "Chỉ những dịch vụ thuộc lịch khám đã hoàn thành và chưa được "
            "đánh giá mới xuất hiện tại đây."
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
            "Hãy chia sẻ trải nghiệm thực tế của bạn về dịch vụ đã sử dụng..."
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
            self.refresh_reviews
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

        # Force all labels in this page to have transparent backgrounds.
        self.make_labels_transparent()

    # ==================================================
    # LABEL STYLE FIX
    # ==================================================

    def make_labels_transparent(self, root=None):
        widgets = (root or self).findChildren(QLabel)
        for label in widgets:
            current = label.styleSheet() or ""
            if "background-color: transparent" not in current.lower() and \
                    "background: transparent" not in current.lower():
                label.setStyleSheet(current + "\nbackground-color: transparent;\n")
            label.setAttribute(Qt.WA_StyledBackground, False)

    # ==================================================
    # LOAD SERVICES
    # ==================================================

    def load_services(self):
        """Tải các lịch khám đã hoàn thành và chưa được đánh giá dịch vụ."""
        if not self.review_controller:
            return

        try:
            result = self.review_controller.get_reviewable_service_appointments()
        except Exception as exc:
            self.show_error("Không thể tải lịch khám", {"message": str(exc)})
            return

        if not isinstance(result, dict) or not result.get("success"):
            self.show_error("Không thể tải lịch khám đủ điều kiện", result)
            return

        self.services = result.get("data", []) or []
        self.service_combo.clear()

        if not self.services:
            self.service_combo.addItem("Không có lịch khám nào đủ điều kiện đánh giá", None)
            self.service_combo.setEnabled(False)
            return

        self.service_combo.setEnabled(True)
        for appointment in self.services:
            appointment_id = appointment.get("appointment_id", appointment.get("id"))
            service_name = appointment.get("service_name") or "Dịch vụ"
            doctor_name = appointment.get("doctor_name") or "Chưa có thông tin bác sĩ"
            appointment_date = appointment.get("appointment_datetime") or ""
            display_text = (
                f"{service_name} | BS. {doctor_name} | "
                f"{appointment_date} | Mã lịch: {appointment_id}"
            )
            self.service_combo.addItem(display_text, appointment_id)

    # ==================================================
    # LOAD REVIEWS
    # ==================================================

    def refresh_reviews(self):
        """Refresh the review list with visible loading feedback."""
        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("⟳  Đang tải...")
        try:
            self.load_reviews()
        finally:
            self.refresh_button.setEnabled(True)
            self.refresh_button.setText("⟳  Làm mới danh sách")

    def load_reviews(self):
        try:
            result = self.review_controller.get_reviews()
        except Exception as exc:
            self.show_error("Không thể tải đánh giá", {"message": str(exc)})
            return

        if not isinstance(result, dict) or not result.get("success"):
            self.show_error("Không thể tải đánh giá", result)
            return

        self.reviews = result.get("data", []) or []
        self.review_list.clear()

        if not self.reviews:
            self.show_empty_reviews()
            self.make_labels_transparent()
            return

        for review in self.reviews:
            self.add_review_card(review)

        # Also apply to labels created dynamically inside review cards.
        self.make_labels_transparent()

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
            "Sau khi lịch khám hoàn thành, dịch vụ đủ điều kiện sẽ xuất hiện ở biểu mẫu phía trên."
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
            comment if comment else "Người dùng chưa để lại nội dung."
        )

        comment_label.setWordWrap(True)
        comment_label.setStyleSheet("""
            font-size: 13px;
            color: #4A5568;
            border: none;
        """)

        card_layout.addWidget(comment_label)

        # =====================================
        # DATE + ACTIONS
        # =====================================

        footer_layout = QHBoxLayout()
        footer_layout.setSpacing(8)

        date_label = QLabel(str(date_text) if date_text else "")
        date_label.setStyleSheet("""
            font-size: 11px;
            color: #A0AEC0;
            border: none;
        """)

        footer_layout.addWidget(date_label)
        footer_layout.addStretch()

        edit_button = QPushButton("Chỉnh sửa")
        edit_button.setCursor(Qt.PointingHandCursor)
        edit_button.setStyleSheet(
            self.get_button_style("#E6F4F3", "#207D79", "#D5EFED")
        )
        edit_button.clicked.connect(
            lambda checked=False, data=review: self.edit_review(data)
        )

        delete_button = QPushButton("Xóa")
        delete_button.setCursor(Qt.PointingHandCursor)
        delete_button.setStyleSheet(
            self.get_button_style("#FFF1F2", "#C53030", "#FFE4E6")
        )
        delete_button.clicked.connect(
            lambda checked=False, rid=review_id: self.delete_review(rid)
        )

        footer_layout.addWidget(edit_button)
        footer_layout.addWidget(delete_button)
        card_layout.addLayout(footer_layout)

        item = QListWidgetItem()
        item.setSizeHint(card.sizeHint())
        self.review_list.addItem(item)
        self.review_list.setItemWidget(item, card)

    # ==================================================
    # FORM HELPERS
    # ==================================================

    def reset_form(self):
        self.editing_review_id = None
        self.rating_input.setValue(5)
        self.comment_input.clear()
        if self.service_combo.count() > 0:
            self.service_combo.setCurrentIndex(0)

        self.editing_label.setVisible(False)
        self.submit_button.setText("★  Gửi đánh giá")

    def edit_review(self, review):
        appointment_id = review.get("appointment_id")
        if appointment_id in (None, ""):
            QMessageBox.information(
                self,
                "Không thể chỉnh sửa",
                "Đánh giá cũ chưa gắn với mã lịch khám nên không thể chỉnh sửa "
                "theo quy trình mới. Bạn vẫn có thể xóa đánh giá này."
            )
            return

        index = self.service_combo.findData(appointment_id)
        if index < 0:
            # Lịch đã được đánh giá nên không còn nằm trong danh sách chờ.
            # Tạo tạm một lựa chọn để cho phép sửa đánh giá của chính mình.
            self.service_combo.addItem(
                f"{review.get('service_name', 'Dịch vụ')} | Lịch khám đã đánh giá",
                appointment_id
            )
            index = self.service_combo.count() - 1

        self.editing_review_id = review.get("id")
        self.service_combo.setEnabled(True)
        self.service_combo.setCurrentIndex(index)

        self.rating_input.setValue(
            max(1, min(5, int(review.get("rating", 5) or 5)))
        )
        self.comment_input.setPlainText(review.get("comment", "") or "")
        self.editing_label.setVisible(True)
        self.submit_button.setText("Lưu chỉnh sửa")

        self.scroll_area.verticalScrollBar().setValue(0)
        self.service_combo.setFocus()

    # ==================================================
    # SUBMIT / UPDATE REVIEW
    # ==================================================

    def submit_review(self):
        if not self.review_controller:
            self.show_error("Không thể gửi đánh giá", {
                "message": "ReviewController chưa được khởi tạo."
            })
            return

        appointment_id = self.service_combo.currentData()
        comment = self.comment_input.toPlainText().strip()
        rating = self.rating_input.value()

        if appointment_id is None:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Bạn chưa có lịch khám hoàn thành nào đủ điều kiện đánh giá dịch vụ."
            )
            return

        if not comment:
            QMessageBox.warning(
                self, "Thiếu nội dung", "Vui lòng nhập nội dung đánh giá."
            )
            self.comment_input.setFocus()
            return

        payload = {
            "appointment_id": appointment_id,
            "rating": rating,
            "comment": comment,
        }

        try:
            if self.editing_review_id is not None:
                method = self._find_controller_method(
                    "update_review", "edit_review"
                )
                if method is None:
                    self.show_error("Không thể cập nhật đánh giá", {
                        "message": "ReviewController chưa có hàm update_review()."
                    })
                    return

                result = self._call_update_method(
                    method, self.editing_review_id, payload
                )
                success_title = "Cập nhật đánh giá"
                success_message = "Đánh giá đã được cập nhật."
            else:
                method = self._find_controller_method(
                    "create_review", "add_review", "submit_review"
                )
                if method is None:
                    self.show_error("Không thể gửi đánh giá", {
                        "message": "ReviewController chưa có hàm tạo đánh giá."
                    })
                    return

                result = self._call_create_method(method, payload)
                success_title = "Gửi đánh giá"
                success_message = "Đánh giá của bạn đã được gửi."

            if self._is_success(result):
                QMessageBox.information(self, success_title, success_message)
                self.reset_form()
                self.load_services()
                self.load_reviews()
            else:
                self.show_error(success_title, result)

        except Exception as exc:
            self.show_error("Có lỗi khi xử lý đánh giá", {
                "message": str(exc)
            })

    # ==================================================
    # DELETE REVIEW
    # ==================================================

    def delete_review(self, review_id):
        if review_id is None:
            return

        confirm = QMessageBox.question(
            self,
            "Xác nhận xóa",
            "Bạn có chắc chắn muốn xóa đánh giá này?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )

        if confirm != QMessageBox.Yes:
            return

        method = self._find_controller_method("delete_review", "remove_review")
        if method is None:
            self.show_error("Không thể xóa đánh giá", {
                "message": "ReviewController chưa có hàm delete_review()."
            })
            return

        try:
            result = method(review_id)
            if self._is_success(result):
                QMessageBox.information(
                    self, "Xóa đánh giá", "Đánh giá đã được xóa."
                )
                self.load_reviews()
                self.load_services()
            else:
                self.show_error("Không thể xóa đánh giá", result)
        except Exception as exc:
            self.show_error("Có lỗi khi xóa đánh giá", {
                "message": str(exc)
            })

    # ==================================================
    # CONTROLLER CALL HELPERS
    # ==================================================

    def _find_controller_method(self, *names):
        if not self.review_controller:
            return None
        for name in names:
            method = getattr(self.review_controller, name, None)
            if callable(method):
                return method
        return None

    @staticmethod
    def _call_create_method(method, payload):
        # Support controllers that accept a payload dictionary or keyword args.
        try:
            return method(payload)
        except TypeError:
            return method(**payload)

    @staticmethod
    def _call_update_method(method, review_id, payload):
        # Support (id, payload), (payload, id), and keyword-style controllers.
        try:
            return method(review_id, payload)
        except TypeError:
            try:
                return method(payload, review_id)
            except TypeError:
                return method(review_id=review_id, **payload)

    @staticmethod
    def _is_success(result):
        if isinstance(result, dict):
            return bool(result.get("success", result.get("status") in (200, 201, 204)))
        return bool(result)

    # ==================================================
    # ERROR DISPLAY
    # ==================================================

    def show_error(self, title, result=None):
        if isinstance(result, dict):
            message = (
                result.get("message")
                or result.get("error")
                or result.get("detail")
                or str(result)
            )
        else:
            message = str(result) if result is not None else "Vui lòng thử lại."

        QMessageBox.warning(self, title, message)
