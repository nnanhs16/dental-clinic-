
class AuthController:
    """
    AuthController dùng chung cho tất cả client.

    Chức năng:
    - Đăng nhập qua Socket
    - Kiểm tra role theo client
    - Lấy thông tin tài khoản
    - Lấy hồ sơ bệnh nhân
    - Đăng ký bệnh nhân
    - Đăng xuất
    """

    def __init__(self, auth_model, allowed_roles=None):
        self.auth_model = auth_model
        self.allowed_roles = allowed_roles

    # ==================================================
    # CHUẨN HÓA ROLE
    # ==================================================

    @staticmethod
    def normalize_role(role):
        return str(role or "").upper().strip().replace(" ", "_")

    # ==================================================
    # ĐĂNG NHẬP CHUNG
    # ==================================================

    def login(self, username, password, allowed_roles=None):
        username = str(username or "").strip()
        password = str(password or "")

        if not username or not password:
            return {
                "success": False,
                "message": "Vui lòng nhập tên đăng nhập và mật khẩu."
            }

        # Đăng nhập qua Socket
        result = self.auth_model.login(username, password)

        if not isinstance(result, dict) or not result.get("success"):
            return {
                "success": False,
                "message": (
                    result.get("message", "Đăng nhập thất bại.")
                    if isinstance(result, dict)
                    else "Đăng nhập thất bại."
                )
            }

        # Lấy thông tin tài khoản hiện tại
        user_result = self.auth_model.get_current_user()

        if not isinstance(user_result, dict) or not user_result.get("success"):
            self.auth_model.logout()

            return {
                "success": False,
                "message": (
                    user_result.get(
                        "message",
                        "Không thể lấy thông tin tài khoản."
                    )
                    if isinstance(user_result, dict)
                    else "Không thể lấy thông tin tài khoản."
                )
            }

        user_data = user_result.get("data") or {}

        if not isinstance(user_data, dict):
            self.auth_model.logout()

            return {
                "success": False,
                "message": "Dữ liệu tài khoản không hợp lệ."
            }

        # Chuẩn hóa role
        role = self.normalize_role(user_data.get("role"))
        user_data["role"] = role

        # Nếu login không truyền role thì dùng role đã cấu hình
        # trong lúc khởi tạo AuthController
        if allowed_roles is None:
            allowed_roles = self.allowed_roles

        # Kiểm tra role nếu client có yêu cầu
        if allowed_roles is not None:
            normalized_roles = {
                self.normalize_role(item)
                for item in allowed_roles
            }

            if role not in normalized_roles:
                self.auth_model.logout()

                return {
                    "success": False,
                    "message": (
                        "Tài khoản không có quyền truy cập "
                        "client này."
                    )
                }

        # Nếu là bệnh nhân thì lấy thêm hồ sơ bệnh nhân
        if role == "PATIENT":
            profile_result = self.auth_model.get_patient_profile()

            if (
                isinstance(profile_result, dict)
                and profile_result.get("success")
            ):
                profile_data = profile_result.get("data") or {}

                if isinstance(profile_data, dict):
                    user_data.update(profile_data)

                    # Đảm bảo role không bị ghi đè
                    user_data["role"] = role

        return {
            "success": True,
            "message": "Đăng nhập thành công.",
            "user_data": user_data
        }

    # ==================================================
    # ĐĂNG KÝ TÀI KHOẢN BỆNH NHÂN
    # ==================================================

    def register(
        self,
        username,
        full_name,
        password,
        email="",
        phone_number=""
    ):
        username = str(username or "").strip()
        full_name = str(full_name or "").strip()
        email = str(email or "").strip()
        phone_number = str(phone_number or "").strip()
        password = str(password or "")

        # Kiểm tra username
        if not username:
            return {
                "success": False,
                "message": "Vui lòng nhập tên đăng nhập."
            }

        if len(username) < 4:
            return {
                "success": False,
                "message": "Tên đăng nhập phải có ít nhất 4 ký tự."
            }

        # Kiểm tra họ tên
        if not full_name:
            return {
                "success": False,
                "message": "Vui lòng nhập họ và tên."
            }

        # Kiểm tra email
        if not email:
            return {
                "success": False,
                "message": "Vui lòng nhập email."
            }

        if "@" not in email or "." not in email.split("@")[-1]:
            return {
                "success": False,
                "message": "Email không hợp lệ."
            }

        # Kiểm tra số điện thoại
        if not phone_number:
            return {
                "success": False,
                "message": "Vui lòng nhập số điện thoại."
            }

        if not phone_number.isdigit() or len(phone_number) != 10:
            return {
                "success": False,
                "message": "Số điện thoại phải gồm 10 chữ số."
            }

        # Kiểm tra mật khẩu
        if not password:
            return {
                "success": False,
                "message": "Vui lòng nhập mật khẩu."
            }

        if len(password) < 8:
            return {
                "success": False,
                "message": "Mật khẩu phải có ít nhất 8 ký tự."
            }

        # Dữ liệu gửi Server
        register_data = {
            "username": username,
            "full_name": full_name,
            "password": password,
            "email": email,
            "phone_number": phone_number
        }

        # Gọi Model
        result = self.auth_model.register(register_data)

        if not isinstance(result, dict) or not result.get("success"):
            error_data = (
                result.get("data") or {}
                if isinstance(result, dict)
                else {}
            )

            if isinstance(error_data, dict):
                # Xử lý lỗi email
                email_error = error_data.get("email")

                if email_error:
                    error_text = str(email_error).lower()

                    if (
                        "đã được sử dụng" in error_text
                        or "already" in error_text
                        or "unique" in error_text
                    ):
                        return {
                            "success": False,
                            "message": "Email đã được đăng ký."
                        }

                    return {
                        "success": False,
                        "message": "Email không hợp lệ."
                    }

                # Xử lý lỗi số điện thoại
                phone_error = error_data.get("phone_number")

                if phone_error:
                    error_text = str(phone_error).lower()

                    if (
                        "đã được sử dụng" in error_text
                        or "already" in error_text
                        or "unique" in error_text
                    ):
                        return {
                            "success": False,
                            "message": "Số điện thoại đã được đăng ký."
                        }

                    return {
                        "success": False,
                        "message": "Số điện thoại không hợp lệ."
                    }

                if "full_name" in error_data:
                    return {
                        "success": False,
                        "message": "Họ và tên không hợp lệ."
                    }

                if "username" in error_data:
                    return {
                        "success": False,
                        "message": (
                            "Tên đăng nhập không hợp lệ "
                            "hoặc đã được sử dụng."
                        )
                    }

                if "password" in error_data:
                    return {
                        "success": False,
                        "message": "Mật khẩu không hợp lệ."
                    }

            return {
                "success": False,
                "message": (
                    result.get("message", "Đăng ký tài khoản thất bại.")
                    if isinstance(result, dict)
                    else "Đăng ký tài khoản thất bại."
                )
            }

        return {
            "success": True,
            "message": "Đăng ký tài khoản thành công.",
            "data": result.get("data")
        }

    # ==================================================
    # ĐĂNG XUẤT CHUNG
    # ==================================================

    def logout(self):
        return self.auth_model.logout()
