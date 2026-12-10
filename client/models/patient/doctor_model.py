class DoctorModel:
    """
    MODEL:
    Quản lý dữ liệu bác sĩ và giao tiếp với SocketService.
    """

    def __init__(self, socket_service):

        self.socket_service = socket_service

    # ==========================================
    # LẤY DANH SÁCH BÁC SĨ TỪ SERVER
    # ==========================================

    def get_doctors(self):

        return self.socket_service.get_doctors()