
class ReviewController:
    """Controller xử lý đánh giá dịch vụ và đánh giá bác sĩ."""

    def __init__(self, review_model):
        self.review_model = review_model

    @staticmethod
    def normalize_list(result):
        if isinstance(result, dict):
            if result.get("success") is False:
                return {
                    "success": False,
                    "data": [],
                    "message": result.get("message", "")
                }

            data = result.get("data", result.get("results", []))

            if isinstance(data, dict):
                data = data.get("results", [])

            if not isinstance(data, list):
                data = []

            return {
                "success": result.get("success", True),
                "data": data,
                "message": result.get("message", "")
            }

        if isinstance(result, list):
            return {
                "success": True,
                "data": result,
                "message": ""
            }

        return {
            "success": False,
            "data": [],
            "message": "Dữ liệu trả về không hợp lệ."
        }

    # ==================================================
    # ĐÁNH GIÁ DỊCH VỤ
    # ==================================================

    def get_services(self):
        return self.normalize_list(self.review_model.get_services())

    def get_reviews(self):
        return self.normalize_list(self.review_model.get_reviews())

    @staticmethod
    def validate_review(service_id, rating, comment):
        if service_id in (None, ""):
            return {
                "success": False,
                "message": "Vui lòng chọn dịch vụ."
            }

        try:
            rating = int(rating)
        except (TypeError, ValueError):
            return {
                "success": False,
                "message": "Mức đánh giá không hợp lệ."
            }

        if not 1 <= rating <= 5:
            return {
                "success": False,
                "message": "Đánh giá phải từ 1 đến 5 sao."
            }

        comment = str(comment or "").strip()
        if not comment:
            return {
                "success": False,
                "message": "Vui lòng nhập nội dung đánh giá."
            }

        return {
            "success": True,
            "data": {
                "service": service_id,
                "rating": rating,
                "comment": comment
            }
        }

    def create_review(self, service_id, rating, comment):
        checked = self.validate_review(service_id, rating, comment)
        if not checked["success"]:
            return checked

        return self.review_model.create_review(checked["data"])

    def update_review(self, review_id, service_id, rating, comment):
        if review_id in (None, ""):
            return {
                "success": False,
                "message": "Không xác định được đánh giá cần sửa."
            }

        checked = self.validate_review(service_id, rating, comment)
        if not checked["success"]:
            return checked

        return self.review_model.update_review(
            review_id,
            checked["data"]
        )

    def delete_review(self, review_id):
        if review_id in (None, ""):
            return {
                "success": False,
                "message": "Không xác định được đánh giá cần xóa."
            }

        return self.review_model.delete_review(review_id)

    # ==================================================
    # ĐÁNH GIÁ BÁC SĨ
    # ==================================================

    def get_doctor_reviews(self, doctor_id):
        if doctor_id in (None, ""):
            return {
                "success": False,
                "data": [],
                "message": "Thiếu mã bác sĩ."
            }

        return self.normalize_list(
            self.review_model.get_doctor_reviews(doctor_id)
        )

    def get_reviewable_appointments(self):
        return self.normalize_list(
            self.review_model.get_reviewable_appointments()
        )

    def get_my_doctor_reviews(self):
        return self.normalize_list(
            self.review_model.get_my_doctor_reviews()
        )

    def create_doctor_review(self, appointment_id, rating, comment):
        if appointment_id in (None, ""):
            return {
                "success": False,
                "message": "Vui lòng chọn lịch khám đủ điều kiện."
            }

        try:
            rating = int(rating)
        except (TypeError, ValueError):
            return {
                "success": False,
                "message": "Mức đánh giá không hợp lệ."
            }

        if not 1 <= rating <= 5:
            return {
                "success": False,
                "message": "Đánh giá phải từ 1 đến 5 sao."
            }

        comment = str(comment or "").strip()
        if not comment:
            return {
                "success": False,
                "message": "Vui lòng nhập nội dung đánh giá."
            }

        return self.review_model.create_doctor_review({
            "appointment_id": appointment_id,
            "rating": rating,
            "comment": comment
        })
