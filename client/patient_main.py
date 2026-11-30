import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow
)

from client.services.api_service import APIService
from client.controllers.auth_controller import AuthController
from client.models.auth_model import AuthModel
from client.views.auth.login_page import LoginPage
from client.views.patient.main_window import PatientMainWindow


class PatientLoginWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Dental Care - Đăng nhập")
        self.setFixedSize(1000, 700)

        # ==================================================
        # API SERVICE
        # ==================================================

        self.api_service = APIService()

        # ==================================================
        # AUTH MVC
        # ==================================================

        self.auth_model = AuthModel(
            self.api_service
        )

        self.auth_controller = AuthController(
            self.auth_model
        )

        # ==================================================
        # LOGIN PAGE
        # ==================================================

        self.login_page = LoginPage(
            self.auth_controller
        )

        self.setCentralWidget(
            self.login_page
        )

        # Kết nối đăng nhập thành công
        self.login_page.login_success.connect(
            self.open_patient_window
        )

        self.patient_window = None

    # ======================================================
    # MỞ PATIENT WINDOW
    # ======================================================

    def open_patient_window(
        self,
        user_data
    ):

        self.patient_window = PatientMainWindow(
            api_service=self.api_service,
            user_data=user_data
        )

        # Kết nối sự kiện đăng xuất
        self.patient_window.logout_requested.connect(
            self.handle_logout
        )

        self.patient_window.show()

        # Ẩn Login
        self.hide()

    # ======================================================
    # XỬ LÝ ĐĂNG XUẤT
    # ======================================================

    def handle_logout(self):

        # Đóng Patient Window
        if self.patient_window is not None:
            self.patient_window.close()
            self.patient_window = None

        # Hiển thị lại Login
        self.show()

        # Đưa Login lên trước
        self.raise_()
        self.activateWindow()


# ==========================================================
# MAIN
# ==========================================================

def main():

    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    window = PatientLoginWindow()
    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":
    main()