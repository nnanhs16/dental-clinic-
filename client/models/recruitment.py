"""Recruitment client model over the shared authenticated socket."""
class RecruitmentModel:
    def __init__(self, socket_service):
        self.socket_service = socket_service

    def request(self, action, data=None):
        return self.socket_service._call(f"recruitment_{action}", data)
