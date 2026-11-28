class AuthModel:
    """
    MODEL:
    Xử lý dữ liệu xác thực và giao tiếp với APIService.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    def login(self, username, password):
        return self.api_service.login(username, password)

    def get_current_user(self):
        return self.api_service.get_current_user()

    def get_patient_profile(self):
        return self.api_service.get_patient_profile()

    def logout(self):
        return self.api_service.logout()