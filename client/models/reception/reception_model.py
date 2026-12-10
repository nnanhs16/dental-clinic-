"""Model MOD-02/MOD-04: gọi nghiệp vụ qua SocketService."""
class ReceptionModel:
    def __init__(self, socket_service):
        self.socket = socket_service

    def doctors(self): return self.socket.get_doctors()
    def services(self): return self.socket.get_services()
    def dashboard(self): return self.socket.reception_dashboard()
    def search_patients(self, keyword=""): return self.socket.reception_patients(keyword)
    def create_patient(self, data): return self.socket.reception_create_patient(data)
    def update_patient(self, patient_id, data): return self.socket.reception_update_patient(patient_id, data)
    def appointments(self, date_from="", date_to="", status="", doctor_id=""):
        return self.socket.reception_appointments(date_from, date_to, status, doctor_id)
    def create_appointment(self, data): return self.socket.reception_create_appointment(data)
    def update_appointment(self, appointment_id, data): return self.socket.reception_update_appointment(appointment_id, data)
    def checkin(self, appointment_id, status): return self.socket.reception_checkin(appointment_id, status)
    def nurse_queue(self): return self.socket.nurse_queue()
    def save_intake(self, appointment_id, data): return self.socket.nurse_save_intake(appointment_id, data)
