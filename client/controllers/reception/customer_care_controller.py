class CustomerCareController:
    def __init__(self, model): self.model = model
    def get_contact_logs(self, patient_id=None): return self.model.get_contact_logs(patient_id)
    def create_contact_log(self, patient_id, contact_type, content, result=""):
        if not patient_id: return {"success": False, "message": "Vui lòng chọn bệnh nhân."}
        if not str(contact_type).strip() or not str(content).strip():
            return {"success": False, "message": "Loại liên hệ và nội dung không được để trống."}
        return self.model.create_contact_log(patient_id, contact_type, content, result)
    def get_reviews(self): return self.model.get_reviews()
