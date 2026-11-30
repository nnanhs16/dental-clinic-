class PatientModel:
    """
    Model xử lý dữ liệu bệnh nhân.
    Không chứa giao diện.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    def get_profile(self):
        """
        Lấy thông tin hồ sơ bệnh nhân từ Server.
        """
        return self.api_service.get_patient_profile()

    def update_profile(self, data):
        """
        Cập nhật thông tin hồ sơ bệnh nhân.
        """
        return self.api_service.update_patient_profile(data)