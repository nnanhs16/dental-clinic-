class DoctorModel:
    """
    MODEL:
    Quản lý dữ liệu bác sĩ và giao tiếp với APIService.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    def get_doctors(self):
        return self.api_service.get_doctors()