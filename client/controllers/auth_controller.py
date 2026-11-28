class AuthController:
    """
    CONTROLLER:
    Điều phối quá trình đăng nhập.
    """

    def __init__(self, auth_model):
        self.auth_model = auth_model

    def login(self, username, password):

        # Kiểm tra dữ liệu đầu vào
        if not username.strip():
            return {
                "success": False,
                "message": "Vui lòng nhập tên đăng nhập."
            }

        if not password:
            return {
                "success": False,
                "message": "Vui lòng nhập mật khẩu."
            }

        # Bước 1: Đăng nhập lấy JWT
        login_result = self.auth_model.login(
            username,
            password
        )

        if not login_result.get("success"):
            return {
                "success": False,
                "message": "Tên đăng nhập hoặc mật khẩu không chính xác."
            }

        # Bước 2: Lấy thông tin tài khoản
        user_result = self.auth_model.get_current_user()

        if not user_result.get("success"):
            self.auth_model.logout()

            return {
                "success": False,
                "message": "Không lấy được thông tin tài khoản."
            }

        user_data = user_result.get("data") or {}

        # Bước 3: Kiểm tra quyền
        if user_data.get("role") != "PATIENT":
            self.auth_model.logout()

            return {
                "success": False,
                "message": "Tài khoản này không thuộc nhóm bệnh nhân."
            }

        # Bước 4: Lấy hồ sơ bệnh nhân
        profile_result = self.auth_model.get_patient_profile()

        if profile_result.get("success"):
            profile_data = profile_result.get("data") or {}

            if isinstance(profile_data, dict):
                user_data.update(profile_data)

        # Đăng nhập thành công
        return {
            "success": True,
            "message": "Đăng nhập thành công.",
            "user_data": user_data
        }