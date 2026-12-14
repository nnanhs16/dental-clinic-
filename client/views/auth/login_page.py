from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QFrame, QInputDialog
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

from client.config.login_roles import LOGIN_ROLES
from client.views.components.click_combo_box import ClickComboBox


class LoginPage(QWidget):
    login_success = Signal(object)

    def __init__(self, auth_controller, allowed_roles=None):
        super().__init__()

        self.auth_controller = auth_controller
        self.allowed_roles = allowed_roles
        self.is_register_mode = False

        self.setStyleSheet("""
            QWidget {
                background-color: #F5F7FA;
                font-family: Arial;
            }

            QLabel {
                background-color: transparent;
            }

            QFrame#loginCard {
                background-color: white;
                border-radius: 14px;
            }

            QLineEdit, QComboBox {
                border: 1px solid #D9DEE7;
                border-radius: 7px;
                padding: 12px;
                font-size: 14px;
                background: white;
                color: #172B4D;
            }

            QComboBox QAbstractItemView {
                background: white;
                color: #172B4D;
                selection-background-color: #D6E4FD;
                selection-color: #172B4D;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #2563EB;
            }

            QPushButton#loginButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 12px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton#loginButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton#loginButton:disabled {
                background-color: #93B4F5;
            }

            QPushButton#registerButton {
                background-color: #E8F0FE;
                color: #2563EB;
                border: none;
                border-radius: 7px;
                padding: 10px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#registerButton:hover {
                background-color: #D6E4FD;
            }

            QPushButton#backButton {
                background-color: transparent;
                color: #64748B;
                border: none;
                font-size: 13px;
            }

            QPushButton#backButton:hover {
                color: #2563EB;
            }
        """)

        self.setup_ui()

    # ==============================
    # KHỞI TẠO GIAO DIỆN
    # ==============================

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("loginCard")
        card.setFixedWidth(480)

        self.layout = QVBoxLayout(card)
        self.layout.setContentsMargins(40, 35, 40, 35)
        self.layout.setSpacing(16)

        # Tiêu đề
        self.title = QLabel("DENTAL CLINIC")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title.setFont(
            QFont("Arial", 23, QFont.Weight.Bold)
        )
        self.title.setStyleSheet("color: #2563EB;")

        self.subtitle = QLabel(
            "Chọn vai trò và đăng nhập"
        )
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setStyleSheet(
            "color: #64748B; font-size: 14px;"
        )

        self.layout.addWidget(self.title)
        self.layout.addWidget(self.subtitle)

        # ==============================
        # TÊN ĐĂNG NHẬP
        # ==============================

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText(
            "Tên đăng nhập"
        )

        self.layout.addWidget(self.username_input)

        # ==============================
        # HỌ VÀ TÊN
        # Chỉ hiện khi đăng ký
        # ==============================

        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText(
            "Họ và tên"
        )
        self.fullname_input.hide()

        self.layout.addWidget(self.fullname_input)

        # ==============================
        # EMAIL
        # Chỉ hiện khi đăng ký
        # ==============================

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText(
            "Email"
        )
        self.email_input.hide()

        self.layout.addWidget(self.email_input)

        # ==============================
        # SỐ ĐIỆN THOẠI
        # Chỉ hiện khi đăng ký
        # ==============================

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText(
            "Số điện thoại"
        )
        self.phone_input.hide()

        self.layout.addWidget(self.phone_input)

        # ==============================
        # MẬT KHẨU
        # ==============================

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText(
            "Mật khẩu"
        )
        self.password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        self.layout.addWidget(self.password_input)
        self.role_selector = ClickComboBox()
        self.role_selector.setAccessibleName("Vai trò đăng nhập")
        self.role_selector.setPlaceholderText("Chọn vai trò đăng nhập")
        for role, label, _ in LOGIN_ROLES:
            if self.allowed_roles is None or role in self.allowed_roles:
                self.role_selector.addItem(label, role)
        self.role_selector.setCurrentIndex(-1)
        if self.role_selector.count() == 1:
            self.role_selector.setCurrentIndex(0)
        self.layout.addWidget(self.role_selector)

        # ==============================
        # XÁC NHẬN MẬT KHẨU
        # Chỉ hiện khi đăng ký
        # ==============================

        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText(
            "Nhập lại mật khẩu"
        )
        self.confirm_password_input.setEchoMode(
            QLineEdit.EchoMode.Password
        )
        self.confirm_password_input.hide()

        self.layout.addWidget(
            self.confirm_password_input
        )

        # ==============================
        # NÚT ĐĂNG NHẬP / ĐĂNG KÝ
        # ==============================

        self.submit_button = QPushButton(
            "ĐĂNG NHẬP"
        )
        self.submit_button.setObjectName(
            "loginButton"
        )
        self.submit_button.clicked.connect(
            self.handle_submit
        )

        self.layout.addWidget(
            self.submit_button
        )

        self.forgot_button = QPushButton("Quên mật khẩu?")
        self.forgot_button.setObjectName("backButton")
        self.forgot_button.clicked.connect(self.handle_forgot_password)
        self.layout.addWidget(self.forgot_button)

        # ==============================
        # NÚT CHUYỂN SANG ĐĂNG KÝ
        # ==============================

        self.register_button = QPushButton(
            "Chưa có tài khoản? Đăng ký"
        )
        self.register_button.setObjectName(
            "registerButton"
        )
        self.register_button.clicked.connect(
            self.show_register
        )

        self.layout.addWidget(
            self.register_button
        )

        # ==============================
        # NÚT QUAY LẠI ĐĂNG NHẬP
        # ==============================

        self.back_button = QPushButton(
            "← Quay lại đăng nhập"
        )
        self.back_button.setObjectName(
            "backButton"
        )
        self.back_button.clicked.connect(
            self.show_login
        )
        self.back_button.hide()

        self.layout.addWidget(
            self.back_button
        )

        main_layout.addWidget(card)

        # Enter để submit
        self.password_input.returnPressed.connect(
            self.handle_submit
        )

        self.confirm_password_input.returnPressed.connect(
            self.handle_submit
        )

    # ==============================
    # CHUYỂN SANG ĐĂNG KÝ
    # ==============================

    def show_register(self):
        self.is_register_mode = True

        self.subtitle.setText(
            "Tạo tài khoản bệnh nhân mới"
        )

        self.fullname_input.show()
        self.email_input.show()
        self.phone_input.show()
        self.confirm_password_input.show()
        self.role_selector.hide()

        self.submit_button.setText(
            "ĐĂNG KÝ"
        )

        self.register_button.hide()
        self.forgot_button.hide()
        self.back_button.show()

        self.password_input.clear()
        self.confirm_password_input.clear()

    # ==============================
    # QUAY LẠI ĐĂNG NHẬP
    # ==============================

    def show_login(self):
        self.is_register_mode = False

        self.subtitle.setText(
            "Chọn vai trò và đăng nhập"
        )

        self.fullname_input.hide()
        self.email_input.hide()
        self.phone_input.hide()
        self.confirm_password_input.hide()
        self.role_selector.show()

        self.submit_button.setText(
            "ĐĂNG NHẬP"
        )

        self.register_button.show()
        self.forgot_button.show()
        self.back_button.hide()

        self.password_input.clear()
        self.confirm_password_input.clear()

    # ==============================
    # XỬ LÝ SUBMIT
    # ==============================

    def handle_submit(self):
        if self.is_register_mode:
            self.handle_register()
        else:
            self.handle_login()

    # ==============================
    # ĐĂNG NHẬP
    # ==============================

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu."
            )
            return

        role = self.role_selector.currentData()
        if not role:
            QMessageBox.warning(self, "Chọn vai trò", "Vui lòng chọn vai trò đăng nhập.")
            self.role_selector.setFocus()
            return

        self.submit_button.setEnabled(False)
        self.submit_button.setText(
            "ĐANG ĐĂNG NHẬP..."
        )

        try:
            result = self.auth_controller.login(
                username,
                password,
                role,
            )

            if result.get("success"):
                user_data = result.get(
                    "user_data",
                    {}
                )

                self.login_success.emit(
                    user_data
                )

            else:
                QMessageBox.warning(
                    self,
                    "Đăng nhập thất bại",
                    result.get(
                        "message",
                        "Tên đăng nhập hoặc mật khẩu không đúng."
                    )
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Lỗi",
                f"Không thể đăng nhập:\n{str(e)}"
            )

        finally:
            self.submit_button.setEnabled(True)

            if self.is_register_mode:
                self.submit_button.setText(
                    "ĐĂNG KÝ"
                )
            else:
                self.submit_button.setText(
                    "ĐĂNG NHẬP"
                )

    # ==============================
    # ĐĂNG KÝ
    # ==============================

    def handle_register(self):
        username = self.username_input.text().strip()
        fullname = self.fullname_input.text().strip()
        email = self.email_input.text().strip()
        phone_number = self.phone_input.text().strip()

        password = self.password_input.text()
        confirm_password = (
            self.confirm_password_input.text()
        )

        # Kiểm tra các trường bắt buộc
        if (
            not username
            or not fullname
            or not email
            or not phone_number
            or not password
            or not confirm_password
        ):
            QMessageBox.warning(
                self,
                "Thông báo",
                "Vui lòng nhập đầy đủ thông tin."
            )
            return

        # Kiểm tra username
        if len(username) < 4:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Tên đăng nhập phải có ít nhất 4 ký tự."
            )
            return

        # Kiểm tra email cơ bản
        if (
            "@" not in email
            or "." not in email.split("@")[-1]
        ):
            QMessageBox.warning(
                self,
                "Thông báo",
                "Email không hợp lệ."
            )
            return

        # Kiểm tra số điện thoại
        if (
            not phone_number.isdigit()
            or len(phone_number) != 10
        ):
            QMessageBox.warning(
                self,
                "Thông báo",
                "Số điện thoại phải gồm 10 chữ số."
            )
            return

        # Kiểm tra mật khẩu
        if len(password) < 8:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Mật khẩu phải có ít nhất 8 ký tự."
            )
            return

        # Kiểm tra xác nhận mật khẩu
        if password != confirm_password:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Mật khẩu xác nhận không khớp."
            )
            return

        self.submit_button.setEnabled(False)
        self.submit_button.setText(
            "ĐANG ĐĂNG KÝ..."
        )

        try:
            result = self.auth_controller.register(
                username=username,
                full_name=fullname,
                password=password,
                email=email,
                phone_number=phone_number
            )

            if result.get("success"):
                QMessageBox.information(
                    self,
                    "Đăng ký thành công",
                    "Tài khoản đã được tạo thành công!\n"
                    "Vui lòng đăng nhập."
                )

                self.show_login()

                # Giữ lại username vừa đăng ký
                self.username_input.setText(
                    username
                )

            else:
                QMessageBox.warning(
                    self,
                    "Đăng ký thất bại",
                    result.get(
                        "message",
                        "Không thể tạo tài khoản."
                    )
                )

        except Exception as e:
            QMessageBox.critical(
                self,
                "Lỗi đăng ký",
                f"Không thể đăng ký tài khoản:\n{str(e)}"
            )

        finally:
            self.submit_button.setEnabled(True)

            if self.is_register_mode:
                self.submit_button.setText(
                    "ĐĂNG KÝ"
                )
            else:
                self.submit_button.setText(
                    "ĐĂNG NHẬP"
                )
    def handle_forgot_password(self):
        identity, ok = QInputDialog.getText(
            self,
            "Quên mật khẩu",
            "Nhập tên đăng nhập, email hoặc số điện thoại đã đăng ký:",
        )
        identity = identity.strip()
        if not ok or not identity:
            return

        channel, ok = QInputDialog.getItem(
            self,
            "Phương thức nhận OTP",
            "Bạn muốn nhận mã đặt lại mật khẩu qua:",
            ["Email", "SMS"],
            0,
            False,
        )
        if not ok:
            return
        channel_code = "EMAIL" if channel == "Email" else "SMS"

        request_result = self.auth_controller.forgot_password_request(
            identity,
            channel_code,
        )
        if not request_result.get("success"):
            QMessageBox.warning(
                self,
                "Không gửi được OTP",
                request_result.get("message", "Không thể gửi mã xác minh."),
            )
            return

        QMessageBox.information(
            self,
            "Đã gửi OTP",
            request_result.get(
                "message",
                "Nếu thông tin tài khoản hợp lệ, mã OTP sẽ được gửi đến phương thức đã chọn.",
            ),
        )

        otp, ok = QInputDialog.getText(
            self,
            "Xác minh OTP",
            "Nhập mã OTP 6 chữ số (có hiệu lực 5 phút):",
        )
        if not ok:
            return

        password, ok = QInputDialog.getText(
            self,
            "Mật khẩu mới",
            "Nhập mật khẩu mới (ít nhất 8 ký tự):",
            QLineEdit.EchoMode.Password,
        )
        if not ok:
            return

        confirm, ok = QInputDialog.getText(
            self,
            "Xác nhận mật khẩu",
            "Nhập lại mật khẩu mới:",
            QLineEdit.EchoMode.Password,
        )
        if not ok:
            return
        if password != confirm:
            QMessageBox.warning(self, "Không khớp", "Hai mật khẩu không giống nhau.")
            return

        reset_result = self.auth_controller.forgot_password_reset(
            identity,
            channel_code,
            otp,
            password,
        )
        if reset_result.get("success"):
            QMessageBox.information(
                self,
                "Thành công",
                reset_result.get("message", "Đã đặt lại mật khẩu. Vui lòng đăng nhập lại."),
            )
        else:
            QMessageBox.warning(
                self,
                "Thất bại",
                reset_result.get("message", "Không thể đặt lại mật khẩu."),
            )
