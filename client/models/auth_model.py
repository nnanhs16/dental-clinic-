class AuthModel:
    """
    MODEL:
    Xử lý dữ liệu xác thực và giao tiếp với SocketService.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    # ==============================
    # ĐĂNG NHẬP
    # ==============================

    def login(self, username, password, expected_role=None):
        if expected_role is None:
            return self.socket_service.login(username, password)
        return self.socket_service.login(username, password, expected_role)

    # ==============================
    # ĐĂNG KÝ
    # ==============================

    def register(self, user_data):
        return self.socket_service.register(user_data)

    # ==============================
    # LẤY THÔNG TIN USER
    # ==============================

    def get_current_user(self):
        return self.socket_service.get_current_user()

    # ==============================
    # LẤY HỒ SƠ BỆNH NHÂN
    # ==============================

    def get_patient_profile(self):
        return self.socket_service.get_patient_profile()

    # ==============================
    # ĐĂNG XUẤT
    # ==============================

    def logout(self):
        return self.socket_service.logout()
    def forgot_password_request(self, identity, channel):
        return self.socket_service.forgot_password_request(identity, channel)

    def forgot_password_reset(self, identity, channel, otp, new_password):
        return self.socket_service.forgot_password_reset(identity, channel, otp, new_password)
