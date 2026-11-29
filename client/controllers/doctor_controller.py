class DoctorController:
    """
    CONTROLLER:
    Điều phối dữ liệu và nghiệp vụ liên quan đến bác sĩ.
    """

    def __init__(self, doctor_model):

        self.doctor_model = doctor_model

    # ==========================================
    # LẤY DANH SÁCH BÁC SĨ
    # ==========================================

    def get_doctors(self):

        try:

            result = self.doctor_model.get_doctors()

            if not result:

                return {
                    "success": False,
                    "data": [],
                    "message": "Không nhận được phản hồi từ Model."
                }

            if not result.get("success"):

                return {
                    "success": False,
                    "data": result.get("data", []),
                    "message": result.get(
                        "message",
                        "Không thể tải danh sách bác sĩ."
                    )
                }

            doctors = result.get(
                "data", []
            )

            # API có thể trả pagination
            if isinstance(doctors, dict):

                doctors = doctors.get(
                    "results", []
                )

            if not isinstance(
                doctors, list
            ):

                doctors = []

            return {
                "success": True,
                "data": doctors,
                "message": "Lấy danh sách bác sĩ thành công."
            }

        except Exception as e:

            return {
                "success": False,
                "data": [],
                "message": f"Lỗi DoctorController: {str(e)}"
            }