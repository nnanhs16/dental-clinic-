
class PatientModel:
    """
    Model xử lý dữ liệu hồ sơ bệnh nhân dành cho Lễ tân.
    Không truy cập MySQL trực tiếp, mọi thao tác đều thông qua SocketService.
    """

    def __init__(self, socket_service):
        self.socket_service = socket_service

    def search_patients(self, keyword=""):
        keyword = str(keyword or "").strip()

        response = self.socket_service.search_reception_patients(
            keyword
        )

        if not isinstance(response, dict):
            return {
                "success": False,
                "message": "Phản hồi từ máy chủ không hợp lệ.",
                "data": []
            }

        if not response.get("success", False):
            return {
                "success": False,
                "message": response.get(
                    "message",
                    "Không thể tải danh sách bệnh nhân."
                ),
                "data": []
            }

        data = response.get("data", [])

        if isinstance(data, dict):
            data = data.get("patients", data.get("results", []))

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "message": response.get(
                "message",
                f"Tìm thấy {len(data)} hồ sơ bệnh nhân."
            ),
            "data": data
        }

    def get_patient_by_id(self, patients, patient_id):
        """
        Lấy một bệnh nhân từ danh sách đã tìm kiếm.
        Chưa gọi truy vấn riêng đến Server.
        """
        for patient in patients:
            if str(patient.get("patient_id")) == str(patient_id):
                return patient

        return None

    def update_patient(self, patient_id, data):
        response = self.socket_service.update_reception_patient(
            patient_id,
            data
        )

        if not isinstance(response, dict):
            return {
                "success": False,
                "message": "Phản hồi từ Server không hợp lệ."
            }

        return {
            "success": response.get("success", False),
            "message": response.get("message", ""),
            "data": response.get("data")
        }
    def check_duplicate(self, phone_number="", email="", patient_code=""):
        """Kiểm tra trùng hồ sơ bằng action đã có trên Socket Server."""
        response = self.socket_service.check_reception_patient_duplicate(
            phone_number=phone_number,
            email=email,
            patient_code=patient_code,
        )
        if not isinstance(response, dict):
            return {"success": False, "message": "Phản hồi từ máy chủ không hợp lệ.", "data": {}}
        return {
            "success": response.get("success", False),
            "message": response.get("message", ""),
            "data": response.get("data") or {},
        }
    def create_patient(self, data):
        response = self.socket_service.create_reception_patient(data)

        if not isinstance(response, dict):
            return {
                "success": False,
                "message": "Phản hồi từ Server không hợp lệ.",
                "data": None
            }

        return {
            "success": response.get("success", False),
            "message": response.get("message", ""),
            "data": response.get("data")
        }
