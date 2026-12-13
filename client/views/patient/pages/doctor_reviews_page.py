
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QComboBox,
    QSpinBox,
    QTextEdit,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QFrame,
    QMessageBox,
    QScrollArea,
    QSizePolicy,
)
from PySide6.QtCore import Qt


class DoctorReviewsPage(QWidget):
    """Trang đánh giá bác sĩ và xem lại lịch sử đánh giá."""

    def __init__(self, review_controller=None):
        super().__init__()

        self.review_controller = review_controller
        self.eligible_appointments = []
        self.reviews = []
        self.my_reviews = []
        self._loading = False

        self.setup_ui()

    # ==================================================
    # GIAO DIỆN
    # ==================================================

    def setup_ui(self):
        self.setObjectName("doctorReviewsPage")

        self.setStyleSheet("""
            QWidget#doctorReviewsPage {
                background-color: #F3F5F8;
                color: #173B57;
                font-family: Arial;
                font-size: 13px;
            }

            QScrollArea {
                background-color: transparent;
                border: none;
            }

            QWidget#contentWidget {
                background-color: #F3F5F8;
            }

            QLabel#pageTitle {
                color: #173B57;
                font-size: 25px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#subtitle {
                color: #718096;
                font-size: 13px;
                background: transparent;
            }

            QLabel#sectionTitle {
                color: #173B57;
                font-size: 16px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#fieldLabel {
                color: #244765;
                font-size: 13px;
                font-weight: normal;
                background: transparent;
            }

            QFrame#panel {
                background-color: white;
                border: 1px solid #DDE5EE;
                border-radius: 12px;
            }

            QComboBox {
                background-color: white;
                color: #173B57;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding-left: 11px;
                padding-right: 30px;
                min-height: 42px;
                max-height: 42px;
                font-size: 13px;
            }

            QComboBox:hover {
                border: 1px solid #278F8B;
            }

            QComboBox:focus {
                border: 1px solid #278F8B;
            }

            QComboBox::drop-down {
                width: 30px;
                border: none;
                subcontrol-origin: padding;
                subcontrol-position: top right;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                color: #173B57;
                selection-background-color: #D9F0ED;
                selection-color: #173B57;
                border: 1px solid #CBD5E1;
                outline: none;
                padding: 4px;
            }

            QSpinBox {
                background-color: white;
                color: #173B57;
                border: 1px solid #CBD5E1;
                border-radius: 7px;
                padding-left: 11px;
                padding-right: 30px;
                min-height: 42px;
                max-height: 42px;
                font-size: 13px;
            }

            QSpinBox::up-button,
            QSpinBox::down-button {
                width: 22px;
                border: none;
            }

            QTextEdit {
                background-color: white;
                color: #173B57;
                border: 1px solid #CBD5E1;
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }

            QTextEdit:focus {
                border: 1px solid #278F8B;
            }

            QListWidget {
                background-color: white;
                color: #173B57;
                border: 1px solid #DDE5EE;
                border-radius: 9px;
                padding: 8px;
                font-size: 13px;
                outline: none;
            }

            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #EDF1F5;
            }

            QListWidget::item:selected {
                background-color: #E4F3F1;
                color: #173B57;
            }

            QPushButton {
                min-height: 40px;
                max-height: 40px;
                padding-left: 18px;
                padding-right: 18px;
                border: none;
                border-radius: 7px;
                background-color: #278F8B;
                color: white;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #207A77;
            }

            QPushButton:pressed {
                background-color: #176C69;
            }

            QPushButton:disabled {
                background-color: #CBD5E0;
                color: #718096;
            }

            QPushButton#refreshButton {
                background-color: #E7F2F1;
                color: #207A77;
                border: 1px solid #C5E1DE;
            }

            QPushButton#refreshButton:hover {
                background-color: #D6EAE7;
            }

            QScrollBar:vertical {
                background: #E9EEF3;
                width: 10px;
                margin: 0;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical {
                background: #AEBECD;
                min-height: 30px;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical:hover {
                background: #8299AD;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)

        # ==================================================
        # SCROLL AREA
        # ==================================================

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        outer_layout.addWidget(self.scroll_area)

        self.content_widget = QWidget()
        self.content_widget.setObjectName("contentWidget")
        self.content_widget.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Preferred
        )

        self.scroll_area.setWidget(self.content_widget)

        root = QVBoxLayout(self.content_widget)
        root.setContentsMargins(28, 24, 28, 28)
        root.setSpacing(14)

        # ==================================================
        # TIÊU ĐỀ
        # ==================================================

        title = QLabel("Đánh giá bác sĩ")
        title.setObjectName("pageTitle")
        root.addWidget(title)

        subtitle = QLabel(
            "Chỉ những lịch khám đã hoàn thành và chưa được "
            "đánh giá mới được phép gửi đánh giá."
        )
        subtitle.setObjectName("subtitle")
        subtitle.setWordWrap(True)
        root.addWidget(subtitle)

        # ==================================================
        # FORM ĐÁNH GIÁ
        # ==================================================

        self.form_panel = QFrame()
        self.form_panel.setObjectName("panel")
        self.form_panel.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Minimum
        )

        form = QVBoxLayout(self.form_panel)
        form.setContentsMargins(22, 20, 22, 20)
        form.setSpacing(12)

        # Chọn bác sĩ
        doctor_label = QLabel("1. Chọn bác sĩ đã khám")
        doctor_label.setObjectName("fieldLabel")
        form.addWidget(doctor_label)

        self.doctor_combo = QComboBox()
        self.doctor_combo.setMinimumHeight(42)
        self.doctor_combo.setMaximumHeight(42)
        self.doctor_combo.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        self.doctor_combo.currentIndexChanged.connect(
            self.on_doctor_changed
        )

        form.addWidget(self.doctor_combo)

        # Chọn lịch khám
        appointment_label = QLabel(
            "2. Chọn lịch khám đã hoàn thành"
        )
        appointment_label.setObjectName("fieldLabel")
        form.addWidget(appointment_label)

        self.appointment_combo = QComboBox()
        self.appointment_combo.setMinimumHeight(42)
        self.appointment_combo.setMaximumHeight(42)
        self.appointment_combo.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        form.addWidget(self.appointment_combo)

        # Số sao
        rating_label = QLabel("3. Mức độ hài lòng")
        rating_label.setObjectName("fieldLabel")
        form.addWidget(rating_label)

        self.rating_input = QSpinBox()
        self.rating_input.setRange(1, 5)
        self.rating_input.setValue(5)
        self.rating_input.setSuffix(" / 5 sao")
        self.rating_input.setMinimumHeight(42)
        self.rating_input.setMaximumHeight(42)

        form.addWidget(self.rating_input)

        # Nội dung
        comment_label = QLabel("4. Nội dung đánh giá")
        comment_label.setObjectName("fieldLabel")
        form.addWidget(comment_label)

        self.comment_input = QTextEdit()
        self.comment_input.setPlaceholderText(
            "Chia sẻ trải nghiệm của bạn với bác sĩ..."
        )
        self.comment_input.setMinimumHeight(110)
        self.comment_input.setMaximumHeight(110)
        self.comment_input.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed
        )

        form.addWidget(self.comment_input)

        # Nút thao tác
        buttons = QHBoxLayout()
        buttons.setSpacing(10)

        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.setObjectName("refreshButton")
        self.refresh_button.clicked.connect(self.load_data)

        self.submit_button = QPushButton("Gửi đánh giá")
        self.submit_button.clicked.connect(self.submit_review)

        buttons.addWidget(self.refresh_button)
        buttons.addStretch()
        buttons.addWidget(self.submit_button)

        form.addLayout(buttons)

        root.addWidget(self.form_panel)

        # ==================================================
        # ĐÁNH GIÁ CÔNG KHAI
        # ==================================================

        public_title = QLabel("Đánh giá từ bệnh nhân")
        public_title.setObjectName("sectionTitle")
        root.addWidget(public_title)

        self.review_list = QListWidget()
        self.review_list.setMinimumHeight(125)
        self.review_list.setMaximumHeight(190)
        self.review_list.setWordWrap(True)
        self.review_list.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.review_list.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        root.addWidget(self.review_list)

        # ==================================================
        # LỊCH SỬ ĐÁNH GIÁ CỦA BỆNH NHÂN
        # ==================================================

        my_title = QLabel("Đánh giá đã gửi")
        my_title.setObjectName("sectionTitle")
        root.addWidget(my_title)

        self.my_review_list = QListWidget()
        self.my_review_list.setMinimumHeight(125)
        self.my_review_list.setMaximumHeight(230)
        self.my_review_list.setWordWrap(True)
        self.my_review_list.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.my_review_list.setVerticalScrollBarPolicy(
            Qt.ScrollBarAsNeeded
        )

        root.addWidget(self.my_review_list)

        root.addStretch(1)

        self.submit_button.setEnabled(False)

    # ==================================================
    # TIỆN ÍCH HIỂN THỊ
    # ==================================================

    @staticmethod
    def _safe_rating(value):
        try:
            return max(0, min(5, int(value or 0)))
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def _format_value(value):
        if value is None:
            return ""

        if hasattr(value, "strftime"):
            return value.strftime("%d/%m/%Y %H:%M")

        return str(value)

    def _set_empty_item(self, widget, message):
        widget.clear()

        item = QListWidgetItem(message)
        item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        widget.addItem(item)

    # ==================================================
    # TẢI DỮ LIỆU
    # ==================================================

    def load_data(self):
        if self._loading:
            return

        if not self.review_controller:
            QMessageBox.warning(
                self,
                "Lỗi",
                "ReviewController chưa được khởi tạo."
            )
            return

        self._loading = True
        self.refresh_button.setEnabled(False)

        try:
            self.load_reviewable_appointments()
            self.load_my_reviews()

        except Exception as exc:
            QMessageBox.warning(
                self,
                "Lỗi tải dữ liệu",
                str(exc)
            )

        finally:
            self._loading = False
            self.refresh_button.setEnabled(True)
            self._update_submit_state()

    # ==================================================
    # TẢI LỊCH KHÁM CHƯA ĐÁNH GIÁ
    # ==================================================

    def load_reviewable_appointments(self):
        result = (
            self.review_controller.get_reviewable_appointments()
        )

        self.eligible_appointments = []

        if not result.get("success"):
            self.doctor_combo.clear()
            self.appointment_combo.clear()

            self.doctor_combo.addItem(
                "Không thể tải danh sách bác sĩ",
                None
            )

            self.appointment_combo.addItem(
                "Không có dữ liệu",
                None
            )

            self.submit_button.setEnabled(False)

            self._set_empty_item(
                self.review_list,
                result.get("message")
                or "Không tải được danh sách lịch khám."
            )
            return

        self.eligible_appointments = result.get("data") or []

        previous_doctor = self.doctor_combo.currentData()

        doctors = {}

        for appointment in self.eligible_appointments:
            doctor_id = appointment.get("doctor_id")

            if doctor_id in (None, ""):
                continue

            doctor_name = (
                appointment.get("doctor_name")
                or f"Bác sĩ #{doctor_id}"
            )

            doctors[str(doctor_id)] = (
                doctor_id,
                doctor_name
            )

        self.doctor_combo.blockSignals(True)
        self.doctor_combo.clear()

        for doctor_id, doctor_name in sorted(
            doctors.values(),
            key=lambda item: str(item[1]).lower()
        ):
            self.doctor_combo.addItem(
                str(doctor_name),
                doctor_id
            )

        restore_index = self.doctor_combo.findData(
            previous_doctor
        )

        if restore_index >= 0:
            self.doctor_combo.setCurrentIndex(restore_index)

        if self.doctor_combo.count() == 0:
            self.doctor_combo.addItem(
                "Không có bác sĩ đủ điều kiện đánh giá",
                None
            )

        self.doctor_combo.blockSignals(False)

        self.on_doctor_changed()

    # ==================================================
    # CHỌN BÁC SĨ
    # ==================================================

    def on_doctor_changed(self, *_):
        doctor_id = self.doctor_combo.currentData()

        self.appointment_combo.clear()
        self.review_list.clear()

        if doctor_id is None:
            self.appointment_combo.addItem(
                "Không có lịch khám đủ điều kiện",
                None
            )

            self.submit_button.setEnabled(False)

            self._set_empty_item(
                self.review_list,
                "Bạn chưa có lịch khám hoàn thành nào chưa được đánh giá."
            )
            return

        appointments = [
            appointment
            for appointment in self.eligible_appointments
            if str(appointment.get("doctor_id")) == str(doctor_id)
        ]

        for appointment in appointments:
            appointment_id = (
                appointment.get("id")
                or appointment.get("appointment_id")
            )

            appointment_date = self._format_value(
                appointment.get("appointment_datetime")
            )

            label = (
                f"#{appointment_id}  |  "
                f"{appointment.get('service_name') or 'Lịch khám'}"
                f"  |  {appointment_date}"
            )

            self.appointment_combo.addItem(
                label,
                appointment_id
            )

        if self.appointment_combo.count() == 0:
            self.appointment_combo.addItem(
                "Không có lịch khám đủ điều kiện",
                None
            )

        self._update_submit_state()

        self.load_public_reviews(doctor_id)

    # ==================================================
    # ĐÁNH GIÁ CÔNG KHAI CỦA BÁC SĨ
    # ==================================================

    def load_public_reviews(self, doctor_id):
        self.review_list.clear()

        result = self.review_controller.get_doctor_reviews(
            doctor_id
        )

        if not result.get("success"):
            self._set_empty_item(
                self.review_list,
                result.get("message")
                or "Không tải được đánh giá của bác sĩ."
            )
            return

        self.reviews = result.get("data") or []

        if not self.reviews:
            self._set_empty_item(
                self.review_list,
                "Bác sĩ chưa có đánh giá nào."
            )
            return

        for review in self.reviews:
            patient_name = (
                review.get("patient_name")
                or "Bệnh nhân"
            )

            rating = self._safe_rating(
                review.get("rating")
            )

            stars = "★" * rating + "☆" * (5 - rating)

            comment = review.get("comment") or ""

            created_at = self._format_value(
                review.get("created_at")
            )

            text = (
                f"{patient_name}    {stars}\n"
                f"{comment}\n"
                f"Ngày đánh giá: {created_at}"
            )

            item = QListWidgetItem(text)
            item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            self.review_list.addItem(item)

    # ==================================================
    # LỊCH SỬ ĐÁNH GIÁ CỦA BỆNH NHÂN
    # ==================================================

    def load_my_reviews(self):
        self.my_review_list.clear()

        result = self.review_controller.get_my_doctor_reviews()

        if not result.get("success"):
            self._set_empty_item(
                self.my_review_list,
                result.get("message")
                or "Không tải được lịch sử đánh giá."
            )
            return

        self.my_reviews = result.get("data") or []

        if not self.my_reviews:
            self._set_empty_item(
                self.my_review_list,
                "Bạn chưa gửi đánh giá bác sĩ nào."
            )
            return

        for review in self.my_reviews:
            doctor_name = (
                review.get("doctor_name")
                or "Bác sĩ"
            )

            rating = self._safe_rating(
                review.get("rating")
            )

            stars = "★" * rating + "☆" * (5 - rating)

            comment = review.get("comment") or ""

            service_name = (
                review.get("service_name")
                or "Lịch khám"
            )

            appointment_date = self._format_value(
                review.get("appointment_datetime")
            )

            created_at = self._format_value(
                review.get("created_at")
            )

            text = (
                f"{doctor_name}    {stars}\n"
                f"Dịch vụ: {service_name}\n"
                f"Lịch khám: {appointment_date}\n"
                f"Nhận xét: {comment}\n"
                f"Ngày đánh giá: {created_at}"
            )

            item = QListWidgetItem(text)
            item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)

            self.my_review_list.addItem(item)

    # ==================================================
    # TRẠNG THÁI NÚT GỬI
    # ==================================================

    def _update_submit_state(self):
        has_appointment = (
            self.appointment_combo.currentData() is not None
        )

        self.submit_button.setEnabled(
            has_appointment and not self._loading
        )

    # ==================================================
    # GỬI ĐÁNH GIÁ
    # ==================================================

    def submit_review(self):
        appointment_id = self.appointment_combo.currentData()

        if appointment_id is None:
            QMessageBox.information(
                self,
                "Chưa đủ điều kiện",
                "Bạn chỉ có thể đánh giá sau khi hoàn thành lịch khám."
            )
            return

        comment = self.comment_input.toPlainText().strip()

        if not comment:
            QMessageBox.warning(
                self,
                "Thiếu nội dung",
                "Vui lòng nhập nội dung đánh giá."
            )
            self.comment_input.setFocus()
            return

        self.submit_button.setEnabled(False)
        self.refresh_button.setEnabled(False)

        try:
            result = self.review_controller.create_doctor_review(
                appointment_id,
                self.rating_input.value(),
                comment
            )

            if result.get("success"):
                QMessageBox.information(
                    self,
                    "Thành công",
                    "Đánh giá bác sĩ đã được lưu thành công."
                )

                self.comment_input.clear()
                self.rating_input.setValue(5)

                # Tải lại lịch chưa đánh giá và lịch sử đánh giá.
                self.load_data()

            else:
                QMessageBox.warning(
                    self,
                    "Không thể gửi đánh giá",
                    result.get("message")
                    or "Vui lòng thử lại."
                )

        except Exception as exc:
            QMessageBox.critical(
                self,
                "Lỗi gửi đánh giá",
                str(exc)
            )

        finally:
            self.refresh_button.setEnabled(True)
            self._update_submit_state()
