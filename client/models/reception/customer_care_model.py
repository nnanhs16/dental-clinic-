class CustomerCareModel:
    def __init__(self, socket_service): self.socket_service = socket_service
    def get_contact_logs(self, patient_id=None): return self.socket_service.get_reception_contact_logs(patient_id)
    def create_contact_log(self, patient_id, contact_type, content, result=""):
        return self.socket_service.create_reception_contact_log(patient_id, contact_type, content, result)
    def get_reviews(self): return self.socket_service.get_reception_reviews()
