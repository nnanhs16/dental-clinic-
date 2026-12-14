class AuthController:

    def __init__(self, auth_model):
        self.auth_model = auth_model

    # ==============================
    # ĐĂNG NHẬP
    # ==============================

    def login(self, username, password, expected_role=None):
        username = username.strip()

        if not username or not password:
            return {
                "success": False,
                "message": "Vui lòng nhập tên đăng nhập và mật khẩu."
            }

        result = (self.auth_model.login(username, password, expected_role)
                  if expected_role is not None else self.auth_model.login(username, password))

        if not result.get("success"):
            return {
                "success": False,
                "message": result.get(
                    "message",
                    "Tên đăng nhập hoặc mật khẩu không đúng."
                )
            }

        user_result = self.auth_model.get_current_user()

        if not user_result.get("success"):
            self.auth_model.logout()

            return {
                "success": False,
                "message": "Không thể lấy thông tin tài khoản."
            }

        user_data = user_result.get("data") or {}

        role = user_data.get("role")

        # Chỉ lấy hồ sơ bệnh nhân nếu đăng nhập là PATIENT
        if role == "PATIENT":
            profile_result = self.auth_model.get_patient_profile()

            if profile_result.get("success"):
                profile_data = profile_result.get("data") or {}

                if isinstance(profile_data, dict):
                    user_data.update(profile_data)

        return {
            "success": True,
            "message": "Đăng nhập thành công.",
            "user_data": user_data
        }

    # ==============================
    # ĐĂNG KÝ TÀI KHOẢN BỆNH NHÂN
    # ==============================

    def register(
        self,
        username,
        full_name,
        password,
        email="",
        phone_number=""
    ):
        username = username.strip()
        full_name = full_name.strip()
        email = email.strip()
        phone_number = phone_number.strip()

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

        # Chuẩn bị dữ liệu gửi Server
        register_data = {
            "username": username,
            "full_name": full_name,
            "password": password,
            "email": email,
            "phone_number": phone_number
        }

        # Gọi Model
        result = self.auth_model.register(register_data)

        if not result.get("success"):
            error_data = result.get("data") or {}

            if isinstance(error_data, dict):
                email_error = error_data.get("email")
                if email_error:
                    error_text = str(email_error).lower()
                    if "đã được sử dụng" in error_text or "already" in error_text or "unique" in error_text:
                        return {"success": False, "message": "Email đã được đăng ký."}
                    return {"success": False, "message": "Email không hợp lệ."}

                phone_error = error_data.get("phone_number")
                if phone_error:
                    error_text = str(phone_error).lower()
                    if "đã được sử dụng" in error_text or "already" in error_text or "unique" in error_text:
                        return {"success": False, "message": "Số điện thoại đã được đăng ký."}
                    return {"success": False, "message": "Số điện thoại không hợp lệ."}

                if "full_name" in error_data:
                    return {"success": False, "message": "Họ và tên không hợp lệ."}
                if "username" in error_data:
                    return {"success": False, "message": "Tên đăng nhập không hợp lệ hoặc đã được sử dụng."}
                if "password" in error_data:
                    return {"success": False, "message": "Mật khẩu không hợp lệ."}

            return {
                "success": False,
                "message": result.get("message", "Đăng ký tài khoản thất bại.")
            }

        return {
            "success": True,
            "message": "Đăng ký tài khoản thành công.",
            "data": result.get("data")
        }

    # ==============================
    # ĐĂNG XUẤT
    # ==============================

    def logout(self):
        return self.auth_model.logout()
    def forgot_password_request(self, identity, channel):
        identity = identity.strip()
        channel = str(channel).upper()
        if not identity:
            return {"success": False, "message": "Vui lòng nhập tên đăng nhập, email hoặc số điện thoại."}
        if channel not in ("EMAIL", "SMS"):
            return {"success": False, "message": "Phương thức nhận OTP không hợp lệ."}
        return self.auth_model.forgot_password_request(identity, channel)

    def forgot_password_reset(self, identity, channel, otp, new_password):
        if not str(otp).isdigit() or len(str(otp)) != 6:
            return {"success": False, "message": "OTP phải gồm 6 chữ số."}
        if len(new_password) < 8:
            return {"success": False, "message": "Mật khẩu mới phải có ít nhất 8 ký tự."}
        if channel not in ("EMAIL", "SMS"):
            return {"success": False, "message": "Phương thức nhận OTP không hợp lệ."}
        return self.auth_model.forgot_password_reset(identity.strip(), channel, otp.strip(), new_password)
