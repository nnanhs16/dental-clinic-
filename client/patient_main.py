
import sys

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QMessageBox
)

from client.services.socket_service import SocketService
from client.controllers.auth_controller import AuthController
from client.models.auth_model import AuthModel
from client.views.auth.login_page import LoginPage
from client.models.system_admin import AdminModel
from client.models.recruitment import RecruitmentModel
from client.controllers.management.management_controller import ManagementController
from client.models.management.management_model import ManagementModel
from client.views.management.management_main_window import ManagementMainWindow
from client.views.management.hr_admin_main_window import HRAdminMainWindow
from client.views.system_admin import AdminWindow
from client.views.recruitment import RecruitmentWindow
from client.views.staff_theme import staff_palette

# Patient
from client.views.patient.main_window import PatientMainWindow

# Doctor
from client.models.doctor.doctor_model import DoctorModel
from client.controllers.doctor.doctor_controller import DoctorController
from client.views.doctor.doctor_main_window import DoctorMainWindow

# Assistant / Dental Assistant
from client.models.assistant.assistant_model import AssistantModel
from client.controllers.assistant.assistant_controller import AssistantController
from client.views.assistant.assistant_main_window import AssistantMainWindow

# Receptionist
from client.views.reception.main_window import ReceptionMainWindow

# Nurse
from client.views.nurse.main_window import NurseMainWindow
class PatientLoginWindow(QMainWindow):

    def __init__(self, *, allowed_roles=None, module_name=None):
        super().__init__()
        self.allowed_roles = allowed_roles
        self.module_name = module_name
        title = f"Đăng nhập {module_name}" if module_name else "Đăng nhập"
        self.setWindowTitle(f"Dental Care - {title}")
        if allowed_roles is not None:
            self.setPalette(staff_palette(self.palette()))
        self.setFixedSize(1000, 700)

        # ==============================================
        # TCP SOCKET SERVICE
        # ==============================================

        self.socket_service = SocketService()

        # ==============================================
        # AUTH MVC
        # ==============================================

        self.auth_model = AuthModel(
            self.socket_service
        )

        self.auth_controller = AuthController(
            self.auth_model
        )

        # ==============================================
        # LOGIN PAGE
        # ==============================================

        self.login_page = LoginPage(
            self.auth_controller
        )

        if allowed_roles is not None:
            self.login_page.subtitle.setText(module_name)
            self.login_page.register_button.hide()
            self.login_page.forgot_button.hide()
        self.setCentralWidget(
            self.login_page
        )

        self.login_page.login_success.connect(
            self.open_role_window
        )

        self.active_window = None

    # ==============================================
    # OPEN WINDOW BY ROLE
    # ==============================================

    def open_role_window(self, user_data):

        role = str(
            user_data.get("role", "")
        ).strip().upper()

        # ==========================================
        # PATIENT - GIỮ NGUYÊN PHẦN BỆNH NHÂN
        # ==========================================

        if self.allowed_roles is not None and role not in self.allowed_roles:
            self.auth_controller.logout()
            self.login_page.password_input.clear()
            QMessageBox.warning(self, "Sai phân hệ", f"Tài khoản này không thuộc {self.module_name}.")
            return

        if role == "SYSTEM_ADMIN":
            window = AdminWindow(AdminModel(self.socket_service), user_data)

        elif role == "HR_STAFF":
            window = RecruitmentWindow(RecruitmentModel(self.socket_service), user_data)

        elif role in ("ADMIN_STAFF", "STAFF"):
            controller = ManagementController(ManagementModel(self.socket_service), user_data)
            window = HRAdminMainWindow(controller, user_data)

        elif role in ("CLINIC_MANAGER", "CLINIC_OWNER", "HR_ADMIN"):
            controller = ManagementController(ManagementModel(self.socket_service), user_data)
            window = ManagementMainWindow(
                controller, user_data, recruitment_model=RecruitmentModel(self.socket_service),
            )

        elif role == "PATIENT":

            window = PatientMainWindow(
                socket_service=self.socket_service,
                user_data=user_data
            )

        # ==========================================
        # DOCTOR - PHẦN BÁC SĨ
        # ==========================================

        elif role == "DOCTOR":

            doctor_model = DoctorModel(
                self.socket_service
            )

            doctor_controller = DoctorController(
                doctor_model
            )

            window = DoctorMainWindow(
                doctor_controller
            )

        # ==========================================
        # DENTAL ASSISTANT - PHẦN PHỤ TÁ
        # ==========================================

        elif role == "DENTAL_ASSISTANT":

            assistant_model = AssistantModel(
                self.socket_service
            )

            assistant_controller = AssistantController(
                assistant_model
            )

            window = AssistantMainWindow(
                assistant_controller,
                user=user_data
            )
        # ==========================================
        # RECEPTIONIST - PHẦN LỄ TÂN
        # ==========================================

        elif role == "RECEPTIONIST":

            window = ReceptionMainWindow(
                socket_service=self.socket_service,
                user_data=user_data
            )

        # ==========================================
        # NURSE - PHẦN Y TÁ
        # ==========================================

        elif role == "NURSE":

            window = NurseMainWindow(
                socket_service=self.socket_service,
                user_data=user_data
            )
        # ==========================================
        # UNSUPPORTED ROLE
        # ==========================================

        else:

            QMessageBox.warning(
                self,
                "Không có quyền truy cập",
                f"Role '{role}' chưa được hỗ trợ."
            )

            self.auth_controller.logout()
            return

        # ==========================================
        # CONNECT LOGOUT
        # ==========================================

        if hasattr(window, "logout_requested"):

            window.logout_requested.connect(
                self.handle_logout
            )

        self.active_window = window

        window.show()

        self.hide()

    # ==============================================
    # LOGOUT
    # ==============================================

    def handle_logout(self):

        result = self.auth_controller.logout()

        if not result.get("success"):

            print(
                f"Lỗi đăng xuất: {result.get('message')}"
            )

        if self.active_window is not None:

            self.active_window.close()
            self.active_window = None

        self.show()
        self.raise_()
        self.activateWindow()


# ==============================================
# MAIN
# ==============================================

def main(*, allowed_roles=None, module_name=None):

    app = QApplication(sys.argv)

    app.setStyle("Fusion")

    if allowed_roles is not None:
        app.setPalette(staff_palette(app.palette()))

    window = PatientLoginWindow(allowed_roles=allowed_roles, module_name=module_name)

    window.show()

    sys.exit(
        app.exec()
    )


if __name__ == "__main__":
    main()
