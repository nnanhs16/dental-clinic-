class DoctorController:
    """
    CONTROLLER:
    Điều phối dữ liệu và nghiệp vụ liên quan đến bác sĩ.
    """

    def __init__(self, doctor_model):
        self.doctor_model = doctor_model

    def get_doctors(self):

        result = self.doctor_model.get_doctors()

        if not result.get("success"):
            return result

        doctors = result.get("data", [])

        # API có thể trả danh sách trong results
        if isinstance(doctors, dict):
            doctors = doctors.get("results", [])

        if not isinstance(doctors, list):
            doctors = []

        return {
            "success": True,
            "data": doctors,
            "message": result.get("message", "")
        }