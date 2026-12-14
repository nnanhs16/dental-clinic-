
class PatientController:
    """
    Controller quản lý chức năng hồ sơ bệnh nhân dành cho Lễ tân.
    """

    def __init__(self, patient_model):
        self.patient_model = patient_model

    def search_patients(self, keyword=""):
        keyword = str(keyword or "").strip()

        try:
            result = self.patient_model.search_patients(keyword)

            if not isinstance(result, dict):
                return {
                    "success": False,
                    "message": "Dữ liệu trả về không hợp lệ.",
                    "data": []
                }

            return {
                "success": result.get("success", False),
                "message": result.get("message", ""),
                "data": result.get("data", [])
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tìm kiếm hồ sơ bệnh nhân: {error}",
                "data": []
            }

    def get_patient_detail(self, patients, patient_id):
        if not patient_id:
            return {
                "success": False,
                "message": "Vui lòng chọn bệnh nhân.",
                "data": None
            }

        patient = self.patient_model.get_patient_by_id(
            patients,
            patient_id
        )

        if patient is None:
            return {
                "success": False,
                "message": "Không tìm thấy hồ sơ bệnh nhân.",
                "data": None
            }

        return {
            "success": True,
            "message": "Lấy thông tin bệnh nhân thành công.",
            "data": patient
        }
    def check_duplicate(self, keyword):
        keyword = str(keyword or "").strip()
        if not keyword:
            return {"success": False, "message": "Nhập mã bệnh nhân, số điện thoại hoặc email để kiểm tra.", "data": {}}

        if "@" in keyword:
            payload = {"email": keyword}
        elif keyword.isdigit() or (keyword.startswith("+") and keyword[1:].isdigit()):
            payload = {"phone_number": keyword}
        else:
            payload = {"patient_code": keyword}

        try:
            result = self.patient_model.check_duplicate(**payload)
            if not isinstance(result, dict):
                return {"success": False, "message": "Dữ liệu kiểm tra không hợp lệ.", "data": {}}
            return result
        except Exception as error:
            return {"success": False, "message": f"Lỗi kiểm tra hồ sơ trùng: {error}", "data": {}}

    def create_patient(self, data):
        if not isinstance(data, dict):
            return {
                "success": False,
                "message": "Dữ liệu hồ sơ không hợp lệ."
            }

        if not data.get("full_name", "").strip():
            return {
                "success": False,
                "message": "Vui lòng nhập họ tên."
            }

        if not data.get("phone_number", "").strip():
            return {
                "success": False,
                "message": "Vui lòng nhập số điện thoại."
            }

        try:
            return self.patient_model.create_patient(data)
        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tạo hồ sơ: {error}"
            }
    def update_patient(self, patient_id, data):
        if not patient_id:
            return {
                "success": False,
                "message": "Không xác định được bệnh nhân cần cập nhật."
            }

        if not isinstance(data, dict):
            return {
                "success": False,
                "message": "Dữ liệu cập nhật không hợp lệ."
            }

        if not data.get("full_name", "").strip():
            return {
                "success": False,
                "message": "Họ tên không được để trống."
            }

        try:
            return self.patient_model.update_patient(
                patient_id,
                data
            )
        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi cập nhật hồ sơ: {error}"
            }