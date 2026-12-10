
"""Điểm chạy giao diện lễ tân/y tá (MOD-02 + MOD-04)."""

import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox
)

from client.services.socket_service import SocketService
from client.models.auth_model import AuthModel
from client.controllers.auth_controller import AuthController
from client.views.auth.login_page import LoginPage

from client.models.reception.reception_model import ReceptionModel
from client.controllers.reception.reception_controller import ReceptionController
from client.views.reception.reception_window import ReceptionWindow


class ReceptionLogin(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Dental Care - Nhân viên")
        self.resize(1000, 700)

        # Socket dùng chung cho đăng nhập và các module
        self.socket = SocketService()

        # AuthController dùng chung toàn hệ thống
        self.auth = AuthController(
            AuthModel(self.socket),
            allowed_roles={
                "RECEPTIONIST",
                "RECEPTION",
                "LE_TAN",
                "NURSE",
                "Y_TA",
                "ADMIN",
                "ADMINISTRATOR"
            }
        )

        # Giao diện đăng nhập
        self.login = LoginPage(self.auth)

        if hasattr(self.login, "subtitle"):
            self.login.subtitle.setText(
                "Đăng nhập tài khoản nhân viên"
            )

        self.login.register_button.hide()
        self.login.back_button.hide()

        self.setCentralWidget(self.login)

        # Đăng nhập thành công -> mở giao diện nhân viên
        self.login.login_success.connect(self.open_app)

        self.window = None

    def handle_logout(self):
        self.auth.logout()

        self.show()
        self.raise_()
        self.activateWindow()

    def open_app(self, user):
        role = str(
            (user or {}).get("role")
            or self.socket.role
            or ""
        ).upper().replace(" ", "_")

        allowed_roles = {
            "RECEPTIONIST",
            "RECEPTION",
            "LE_TAN",
            "NURSE",
            "Y_TA",
            "ADMIN",
            "ADMINISTRATOR"
        }

        # Kiểm tra role trước khi mở giao diện
        if role not in allowed_roles:
            QMessageBox.warning(
                self,
                "Sai vai trò",
                f"Tài khoản có vai trò '{role}', "
                "không được vào phân hệ lễ tân/y tá."
            )

            self.auth.logout()
            return

        # Khởi tạo module lễ tân/y tá
        model = ReceptionModel(self.socket)

        controller = ReceptionController(model)

        self.window = ReceptionWindow(
            controller,
            user,
            logout_callback=self.handle_logout
        )

        self.window.show()
        self.hide()

        self.window.destroyed.connect(self.show)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = ReceptionLogin()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
