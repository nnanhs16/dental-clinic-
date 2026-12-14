class IntakeModel:
    def __init__(self, socket_service):
        self.socket_service = socket_service

    def check_in(self, appointment_id, temperature="", blood_pressure="", vital_note=""):
        return self.socket_service.reception_check_in(
            appointment_id, temperature, blood_pressure, vital_note
        )

    def get_intake(self, appointment_id):
        return self.socket_service.get_reception_intake(appointment_id)

    def update_intake(self, appointment_id, preparation_status, temperature="", blood_pressure="", vital_note=""):
        return self.socket_service.update_reception_intake(
            appointment_id, preparation_status, temperature, blood_pressure, vital_note
        )
