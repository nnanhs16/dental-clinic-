
class AppointmentController:
    """
    Controller xử lý nghiệp vụ lịch hẹn dành cho Lễ tân.
    """

    ALLOWED_TRANSITIONS = {
        "PENDING": {"CONFIRMED", "CANCELLED"},
        "WAITING": {"CONFIRMED", "CANCELLED"},
        "CONFIRMED": {"CHECKED_IN", "CANCELLED", "NO_SHOW"},
        "CHECKED_IN": set(),
        "COMPLETED": set(),
        "CANCELLED": set(),
        "NO_SHOW": set(),
    }

    def __init__(self, appointment_model):
        self.appointment_model = appointment_model

    # =========================
    # DASHBOARD SUMMARY
    # =========================
    def get_dashboard_summary(self, date=""):
        try:
            result = self.appointment_model.get_dashboard_summary(
                date=date
            )

            if not isinstance(result, dict):
                return {
                    "success": False,
                    "message": "Dữ liệu thống kê không hợp lệ.",
                    "data": {}
                }

            return {
                "success": result.get("success", False),
                "message": result.get("message", ""),
                "data": result.get("data") or {}
            }

        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi tải thống kê tổng quan: {error}",
                "data": {}
            }

    # =========================
    # GET APPOINTMENTS
    # =========================
    def get_appointments(
        self,
        date="",
        status="",
        doctor_id=None,
        appointment_date=None
    ):
        if appointment_date is not None:
            date = appointment_date

        try:
            result = self.appointment_model.get_appointments(
                date=date,
                status=status,
                doctor_id=doctor_id
            )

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
                "message": f"Lỗi tải danh sách lịch hẹn: {error}",
                "data": []
            }

    # =========================
    # UPDATE APPOINTMENT STATUS
    # =========================
    def update_appointment_status(
        self,
        appointment_id,
        status,
        current_status=None
    ):
        if not appointment_id:
            return {
                "success": False,
                "message": "Vui lòng chọn lịch hẹn."
            }

        status = str(status).strip().upper()
        current_status = str(current_status or "").strip().upper()

        if not current_status:
            return {
                "success": False,
                "message": "Không xác định được trạng thái hiện tại."
            }

        allowed_next = self.ALLOWED_TRANSITIONS.get(
            current_status,
            set()
        )

        if status not in allowed_next:
            return {
                "success": False,
                "message": (
                    f"Không thể chuyển trạng thái từ "
                    f"{current_status} sang {status}."
                )
            }

        try:
            return self.appointment_model.update_appointment_status(
                appointment_id,
                status
            )

        except Exception as error:
            return {
                "success": False,
                "message": f"Lỗi cập nhật trạng thái: {error}"
            }
    def get_doctors(self):
        try:
            result = self.appointment_model.get_doctors()
            if not isinstance(result, dict):
                return {"success": False, "message": "Dữ liệu bác sĩ không hợp lệ.", "data": []}
            return {
                "success": result.get("success", False),
                "message": result.get("message", ""),
                "data": result.get("data") or [],
            }
        except Exception as error:
            return {"success": False, "message": f"Lỗi tải danh sách bác sĩ: {error}", "data": []}


    # =========================
    # TẠO LỊCH HẸN CHO BỆNH NHÂN
    # =========================
    def search_patients(self, keyword=""):
        try:
            return self.appointment_model.search_patients(keyword)
        except Exception as error:
            return {"success": False, "message": f"Lỗi tìm bệnh nhân: {error}", "data": []}

    def create_appointment_for_patient(self, patient_id, doctor_id, service_id, appointment_datetime, reason):
        if not all([patient_id, doctor_id, service_id, appointment_datetime, str(reason).strip()]):
            return {"success": False, "message": "Vui lòng nhập đầy đủ bệnh nhân, bác sĩ, dịch vụ, ngày giờ và lý do khám."}
        try:
            return self.appointment_model.create_reception_appointment({
                "patient_id": patient_id, "doctor_id": doctor_id,
                "service_id": service_id, "appointment_datetime": appointment_datetime,
                "reason": str(reason).strip()
            })
        except Exception as error:
            return {"success": False, "message": f"Lỗi tạo lịch hẹn: {error}"}
