from datetime import date


class PatientController:
    """
    Controller điều khiển các thao tác liên quan đến bệnh nhân.
    """

    def __init__(self, patient_model):
        self.patient_model = patient_model

    def load_profile(self):
        return self.patient_model.get_profile()

    def update_profile(self, data):
        # Kiểm tra họ tên
        if not data.get("full_name", "").strip():
            return {
                "success": False,
                "message": "Họ và tên không được để trống."
            }

        # Kiểm tra ngày sinh
        date_of_birth = data.get("date_of_birth")

        if date_of_birth:
            try:
                date.fromisoformat(date_of_birth)
            except ValueError:
                return {
                    "success": False,
                    "message": "Ngày sinh phải có định dạng YYYY-MM-DD."
                }

        # Sau khi hợp lệ, chuyển dữ liệu cho Model
        return self.patient_model.update_profile(data)