from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFrame
)

from PySide6.QtCore import Qt


class AccountPage(QWidget):
    """
    VIEW:

    Hiển thị giao diện tài khoản bệnh nhân.

    View chịu trách nhiệm:
    - Hiển thị thông tin
    - Nhận dữ liệu từ người dùng
    - Gửi yêu cầu tới PatientController
    - Hiển thị kết quả

    View không:
    - Khởi tạo Model
    - Khởi tạo Controller
    - Gọi API trực tiếp
    """

    def __init__(
        self,
        patient_controller=None,
        user_data=None
    ):
        super().__init__()

        # Controller được truyền từ MainWindow
        self.patient_controller = patient_controller

        # Dữ liệu người dùng đăng nhập
        self.user_data = user_data or {}

        self.setup_ui()

    # =========================================================
    # VIEW - THIẾT KẾ GIAO DIỆN
    # =========================================================

    def setup_ui(self):

        main_layout = QVBoxLayout(self)

        # Khắc phục QLabel bị kế thừa nền xám từ stylesheet toàn ứng dụng
        self.setStyleSheet("QLabel { background-color: transparent; }")

        main_layout.setContentsMargins(
            25, 20, 25, 20
        )

        main_layout.setSpacing(18)

        # =====================================================
        # TIÊU ĐỀ
        # =====================================================

        title = QLabel(
            "Tài khoản cá nhân"
        )

        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #173B57;
        """)

        subtitle = QLabel(
            "Quản lý và cập nhật thông tin cá nhân của bạn."
        )

        subtitle.setStyleSheet("""
            color: #718096;
            font-size: 13px;
        """)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # =====================================================
        # CARD THÔNG TIN
        # =====================================================

        card = QFrame()

        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)

        card_layout = QVBoxLayout(card)

        card_layout.setContentsMargins(
            25, 25, 25, 25
        )

        card_layout.setSpacing(18)

        # Tiêu đề Card
        form_title = QLabel(
            "Thông tin cá nhân"
        )

        form_title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #173B57;
            border: none;
        """)

        card_layout.addWidget(
            form_title
        )

        # =====================================================
        # FORM
        # =====================================================

        form = QFormLayout()

        form.setSpacing(15)

        form.setLabelAlignment(
            Qt.AlignmentFlag.AlignLeft
        )

        # Các trường nhập thông tin
        self.full_name_input = QLineEdit()
        self.email_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.date_of_birth_input = QLineEdit()
        self.gender_input = QLineEdit()
        self.address_input = QLineEdit()
        self.occupation_input = QLineEdit()

        # Placeholder
        self.date_of_birth_input.setPlaceholderText(
            "Ví dụ: 2005-03-16"
        )

        self.gender_input.setPlaceholderText(
            "Ví dụ: FEMALE hoặc MALE"
        )

        # Danh sách các Input
        self.inputs = [
            self.full_name_input,
            self.email_input,
            self.phone_input,
            self.date_of_birth_input,
            self.gender_input,
            self.address_input,
            self.occupation_input
        ]

        # =====================================================
        # STYLE INPUT
        # =====================================================

        for field in self.inputs:

            field.setMinimumHeight(38)

            field.setStyleSheet("""
                QLineEdit {
                    border: 1px solid #CBD5E0;
                    border-radius: 6px;
                    padding: 7px 10px;
                    font-size: 13px;
                    background-color: white;
                }

                QLineEdit:focus {
                    border: 1px solid #3182CE;
                }

                QLineEdit:disabled {
                    background-color: #EDF2F7;
                    color: #718096;
                }
            """)

        # =====================================================
        # THÊM INPUT VÀO FORM
        # =====================================================

        form.addRow(
            "Họ và tên:",
            self.full_name_input
        )

        form.addRow(
            "Email:",
            self.email_input
        )

        form.addRow(
            "Số điện thoại:",
            self.phone_input
        )

        form.addRow(
            "Ngày sinh:",
            self.date_of_birth_input
        )

        form.addRow(
            "Giới tính:",
            self.gender_input
        )

        form.addRow(
            "Địa chỉ:",
            self.address_input
        )

        form.addRow(
            "Nghề nghiệp:",
            self.occupation_input
        )

        card_layout.addLayout(form)

        # =====================================================
        # GHI CHÚ
        # =====================================================

        note = QLabel(
            "Lưu ý: Ngày sinh nhập theo định dạng YYYY-MM-DD."
        )

        note.setStyleSheet("""
            color: #718096;
            font-size: 12px;
            border: none;
        """)

        card_layout.addWidget(note)

        # =====================================================
        # BUTTON
        # =====================================================

        button_layout = QHBoxLayout()

        button_layout.addStretch()

        self.save_button = QPushButton(
            "Lưu thay đổi"
        )

        self.save_button.setMinimumSize(
            140,
            42
        )

        self.save_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.save_button.setStyleSheet("""
            QPushButton {
                background-color: #1E6A8D;
                color: white;
                border: none;
                border-radius: 7px;
                font-weight: bold;
                padding: 8px 15px;
            }

            QPushButton:hover {
                background-color: #15516F;
            }

            QPushButton:disabled {
                background-color: #A0AEC0;
            }
        """)

        # View kết nối sự kiện
        self.save_button.clicked.connect(
            self.save_profile
        )

        button_layout.addWidget(
            self.save_button
        )

        card_layout.addLayout(
            button_layout
        )

        main_layout.addWidget(card)

        main_layout.addStretch()

    # =========================================================
    # VIEW - HIỂN THỊ DỮ LIỆU
    # =========================================================

    def display_profile(
        self,
        profile
    ):
        """
        Hiển thị dữ liệu hồ sơ lên giao diện.
        """

        self.full_name_input.setText(
            str(profile.get("full_name") or "")
        )

        self.email_input.setText(
            str(profile.get("email") or "")
        )

        self.phone_input.setText(
            str(profile.get("phone_number") or "")
        )

        self.date_of_birth_input.setText(
            str(profile.get("date_of_birth") or "")
        )

        self.gender_input.setText(
            str(profile.get("gender") or "")
        )

        self.address_input.setText(
            str(profile.get("address") or "")
        )

        self.occupation_input.setText(
            str(profile.get("occupation") or "")
        )

    # =========================================================
    # VIEW -> CONTROLLER
    # LOAD PROFILE
    # =========================================================

    def load_profile(self):
        """
        View yêu cầu Controller lấy thông tin hồ sơ.
        """

        if not self.patient_controller:

            QMessageBox.warning(
                self,
                "Thông báo",
                "Chưa kết nối PatientController."
            )

            return

        result = self.patient_controller.load_profile()

        # =====================================================
        # KIỂM TRA KẾT QUẢ
        # =====================================================

        if not result.get("success"):

            QMessageBox.warning(
                self,
                "Thông báo",
                result.get(
                    "message",
                    "Không thể tải thông tin cá nhân."
                )
            )

            return

        profile = result.get(
            "data",
            {}
        )

        # =====================================================
        # XỬ LÝ DATA
        # =====================================================

        if (
            isinstance(profile, dict)
            and "results" in profile
        ):

            profile = profile["results"]

        if not isinstance(profile, dict):

            QMessageBox.warning(
                self,
                "Thông báo",
                "Dữ liệu hồ sơ không đúng định dạng."
            )

            return

        # =====================================================
        # HIỂN THỊ
        # =====================================================

        self.display_profile(
            profile
        )

    # =========================================================
    # VIEW -> CONTROLLER
    # SAVE PROFILE
    # =========================================================

    def save_profile(self):
        """
        Lấy dữ liệu từ giao diện.
        Gửi dữ liệu tới Controller.
        """

        if not self.patient_controller:

            QMessageBox.warning(
                self,
                "Thông báo",
                "Chưa kết nối PatientController."
            )

            return

        # =====================================================
        # LẤY DỮ LIỆU TỪ FORM
        # =====================================================

        data = {
            "full_name": self.full_name_input.text().strip(),

            "email": self.email_input.text().strip(),

            "phone_number": self.phone_input.text().strip(),

            "date_of_birth": (
                self.date_of_birth_input.text().strip()
                or None
            ),

            "gender": self.gender_input.text().strip(),

            "address": self.address_input.text().strip(),

            "occupation": self.occupation_input.text().strip()
        }

        # =====================================================
        # TRẠNG THÁI BUTTON
        # =====================================================

        self.save_button.setEnabled(False)

        self.save_button.setText(
            "Đang lưu..."
        )

        # =====================================================
        # VIEW -> CONTROLLER
        # =====================================================

        result = self.patient_controller.update_profile(
            data
        )

        # Khôi phục button
        self.save_button.setEnabled(True)

        self.save_button.setText(
            "Lưu thay đổi"
        )

        # =====================================================
        # XỬ LÝ KẾT QUẢ
        # =====================================================

        if result.get("success"):

            QMessageBox.information(
                self,
                "Thành công",
                "Thông tin cá nhân đã được cập nhật."
            )

            # Tải lại hồ sơ sau khi cập nhật
            self.load_profile()

        else:

            QMessageBox.warning(
                self,
                "Không thể cập nhật",
                result.get(
                    "message",
                    "Đã xảy ra lỗi khi lưu thông tin."
                )
            )