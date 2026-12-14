
class AuthModel:
    """
    Model xác thực và giao tiếp với SocketService.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def login(self, username, password):
        return self.socket_service.login(username, password)

    def get_current_user(self):
        return self.socket_service.get_current_user()

    def get_patient_profile(self):
        return self.socket_service.get_patient_profile()

    def register(self, user_data):
        return self.socket_service.register(user_data)

    def logout(self):
        return self.socket_service.logout()
