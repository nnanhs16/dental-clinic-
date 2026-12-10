"""Xác thực nhân viên qua Socket; không áp dụng ràng buộc role PATIENT của AuthController."""
class StaffAuthController:
    def __init__(self, auth_model):
        self.auth_model = auth_model

    def login(self, username, password):
        username = str(username or "").strip()
        if not username or not password:
            return {"success": False, "message": "Vui lòng nhập tên đăng nhập và mật khẩu."}
        result = self.auth_model.login(username, password)
        if not result.get("success"):
            return {"success": False, "message": result.get("message", "Đăng nhập thất bại.")}
        current = self.auth_model.get_current_user()
        if not current.get("success"):
            self.auth_model.logout()
            return {"success": False, "message": current.get("message", "Không lấy được tài khoản.")}
        return {"success": True, "message": "Đăng nhập thành công.", "user_data": current.get("data") or {}}

    def logout(self):
        return self.auth_model.logout()
