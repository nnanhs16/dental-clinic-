class ReviewController:
    """
    CONTROLLER:
    Xử lý nghiệp vụ đánh giá dịch vụ.
    """

    def __init__(self, review_model):
        self.review_model = review_model

    # =========================
    # CHUẨN HÓA DANH SÁCH
    # =========================

    def normalize_list(self, result):

        if not result.get("success"):
            return result

        data = result.get("data", [])

        if isinstance(data, dict):
            data = data.get("results", [])

        if not isinstance(data, list):
            data = []

        return {
            "success": True,
            "data": data,
            "message": result.get("message", "")
        }

    # =========================
    # LẤY DỊCH VỤ
    # =========================

    def get_services(self):

        result = self.review_model.get_services()

        return self.normalize_list(result)

    # =========================
    # LẤY ĐÁNH GIÁ
    # =========================

    def get_reviews(self):

        result = self.review_model.get_reviews()

        return self.normalize_list(result)

    # =========================
    # VALIDATE ĐÁNH GIÁ
    # =========================

    def validate_review(
        self,
        service_id,
        rating,
        comment
    ):

        if service_id is None:
            return {
                "success": False,
                "message": "Vui lòng chọn dịch vụ."
            }

        if not comment or not comment.strip():
            return {
                "success": False,
                "message": "Vui lòng nhập nội dung đánh giá."
            }

        if not 1 <= rating <= 5:
            return {
                "success": False,
                "message": "Mức đánh giá phải từ 1 đến 5 sao."
            }

        return {
            "success": True,
            "message": ""
        }

    # =========================
    # TẠO ĐÁNH GIÁ
    # =========================

    def create_review(
        self,
        service_id,
        rating,
        comment
    ):

        validation = self.validate_review(
            service_id,
            rating,
            comment
        )

        if not validation["success"]:
            return validation

        data = {
            "service": service_id,
            "rating": rating,
            "comment": comment.strip()
        }

        return self.review_model.create_review(data)

    # =========================
    # CẬP NHẬT ĐÁNH GIÁ
    # =========================

    def update_review(
        self,
        review_id,
        service_id,
        rating,
        comment
    ):

        if not review_id:
            return {
                "success": False,
                "message": "Không tìm thấy đánh giá."
            }

        validation = self.validate_review(
            service_id,
            rating,
            comment
        )

        if not validation["success"]:
            return validation

        data = {
            "service": service_id,
            "rating": rating,
            "comment": comment.strip()
        }

        return self.review_model.update_review(
            review_id,
            data
        )

    # =========================
    # XÓA ĐÁNH GIÁ
    # =========================

    def delete_review(self, review_id):

        if not review_id:
            return {
                "success": False,
                "message": "Không tìm thấy đánh giá."
            }

        return self.review_model.delete_review(
            review_id
        )