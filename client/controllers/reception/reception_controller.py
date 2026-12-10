"""Controller MOD-02/MOD-04: validate đầu vào và chuyển Model."""
class ReceptionController:
    def __init__(self, model): self.model=model
    def doctors(self): return self.model.doctors()
    def services(self): return self.model.services()
    def dashboard(self): return self.model.dashboard()
    def search_patients(self, keyword=""): return self.model.search_patients(keyword.strip())
    def create_patient(self, data):
        if not str(data.get("full_name", "")).strip():
            return {"success":False,"message":"Họ tên không được để trống.","data":None}
        return self.model.create_patient(data)
    def update_patient(self, patient_id, data):
        if not str(data.get("full_name", "")).strip():
            return {"success":False,"message":"Họ tên không được để trống.","data":None}
        return self.model.update_patient(patient_id,data)
    def appointments(self, date_from="", date_to="", status="", doctor_id=""):
        return self.model.appointments(date_from,date_to,status,doctor_id)
    def create_appointment(self,data):
        required=("patient_id","doctor_id","service_name","appointment_datetime")
        if any(not str(data.get(k," ")).strip() for k in required):
            return {"success":False,"message":"Vui lòng nhập bệnh nhân, bác sĩ, dịch vụ và thời gian.","data":None}
        return self.model.create_appointment(data)
    def update_appointment(self,appointment_id,data): return self.model.update_appointment(appointment_id,data)
    def checkin(self,appointment_id,status): return self.model.checkin(appointment_id,status)
    def nurse_queue(self): return self.model.nurse_queue()
    def save_intake(self,appointment_id,data):
        if not str(data.get("initial_note","")).strip():
            return {"success":False,"message":"Nhập thông tin ban đầu trước khi lưu.","data":None}
        return self.model.save_intake(appointment_id,data)
