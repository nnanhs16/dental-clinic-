"""Mô hình TCP của Client quản trị hệ thống."""


class AdminModel:
    def __init__(self, socket_service):
        self.socket_service = socket_service

    def request(self, action, data=None, *, timeout=None):
        return self.socket_service._call(f"admin_{action}", data, timeout=timeout)
