class ReviewModel:
    """
    MODEL:
    Quản lý dữ liệu dịch vụ và đánh giá bệnh nhân.
    """

    def __init__(self, api_service):
        self.api_service = api_service

    # =========================
    # DỊCH VỤ
    # =========================

    def get_services(self):
        return self.api_service.get_services()

    # =========================
    # ĐÁNH GIÁ
    # =========================

    def get_reviews(self):
        return self.api_service.get_reviews()

    def create_review(self, data):
        return self.api_service.create_review(data)

    def update_review(self, review_id, data):
        return self.api_service.update_review(
            review_id,
            data
        )

    def delete_review(self, review_id):
        return self.api_service.delete_review(
            review_id
        )