class NurseModel:
    """Model MOD-04: gọi nghiệp vụ y tá qua SocketService."""

    def __init__(self, socket_service):
        self.socket = socket_service

    def nurse_queue(self):
        return self.socket.nurse_queue()

    def save_intake(self, appointment_id, data):
        return self.socket.nurse_save_intake(
            appointment_id,
            data
        )