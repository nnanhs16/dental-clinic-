class PatientModel:
    """
    Model xử lý dữ liệu bệnh nhân.
    Không chứa giao diện.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def get_profile(self):
        """
        Lấy thông tin hồ sơ bệnh nhân từ Server.
        """
        return self.socket_service.get_patient_profile()

    def update_profile(self, data):
        """
        Cập nhật thông tin hồ sơ bệnh nhân.
        """
        return self.socket_service.update_patient_profile(data)
