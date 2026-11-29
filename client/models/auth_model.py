class AuthModel:
    """
    MODEL:
    Xử lý dữ liệu xác thực và giao tiếp với APIService.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    # ==============================
    # ĐĂNG NHẬP
    # ==============================

    def login(self, username, password):
        return self.api_service.login(username, password)

    # ==============================
    # ĐĂNG KÝ
    # ==============================

    def register(self, user_data):
        return self.api_service.register(user_data)

    # ==============================
    # LẤY THÔNG TIN USER
    # ==============================

    def get_current_user(self):
        return self.api_service.get_current_user()

    # ==============================
    # LẤY HỒ SƠ BỆNH NHÂN
    # ==============================

    def get_patient_profile(self):
        return self.api_service.get_patient_profile()

    # ==============================
    # ĐĂNG XUẤT
    # ==============================

    def logout(self):
        return self.api_service.logout()