import sys
from PySide6.QtWidgets import QApplication, QMessageBox
from client.services.socket_service import SocketService
from client.controllers.auth_controller import AuthController
from client.models.auth_model import AuthModel
from client.views.auth.login_page import LoginPage
from client.models.nurse.nurse_model import NurseModel
from client.controllers.nurse.nurse_controller import NurseController
from client.views.nurse.nurse_window import NurseWindow

class NurseApplication:
    def __init__(self):
        self.app=QApplication(sys.argv)
        self.socket=SocketService()
        self.auth=AuthController(AuthModel(self.socket), allowed_roles={"NURSE","Y_TA"})
        self.login=LoginPage(self.auth)
        # Hide patient registration controls if this LoginPage exposes them.
        for attr in ("register_button","btn_register","back_button","btn_back"):
            widget=getattr(self.login,attr,None)
            if widget is not None: widget.hide()
        self.login.login_success.connect(self.open_app)
        self.login.show()

    def open_app(self,user_data):
        role=str(user_data.get("role") or "").upper().replace(" ","_")
        if role not in {"NURSE","Y_TA"}:
            QMessageBox.warning(self.login,"Sai vai trò","Client này chỉ dành cho tài khoản Y tá.")
            self.auth.logout(); return
        self.login.hide()
        controller=NurseController(
            NurseModel(self.socket)
        )
        self.window=NurseWindow(controller,user_data,self.return_to_login)
        self.window.show()

    def return_to_login(self):
        self.auth.logout(); self.login.show()

    def run(self): return self.app.exec()

if __name__=="__main__":
    sys.exit(NurseApplication().run())
