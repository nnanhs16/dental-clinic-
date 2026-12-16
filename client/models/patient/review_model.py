
class ReviewModel:
    """Model giao tiếp với SocketService cho đánh giá dịch vụ và đánh giá bác sĩ."""

    def __init__(self, socket_service):
        self.socket_service = socket_service

    # ==================== ĐÁNH GIÁ DỊCH VỤ ====================

    def get_reviewable_service_appointments(self):
        """Lấy lịch khám đã hoàn thành, đủ điều kiện đánh giá dịch vụ."""
        method = getattr(
            self.socket_service,
            "get_reviewable_service_appointments",
            None,
        )

        if not callable(method):
            return {
                "success": False,
                "data": [],
                "message": "SocketService chưa hỗ trợ lấy lịch khám đánh giá dịch vụ.",
            }

        return method()

    def get_reviews(self):
        """Lấy danh sách đánh giá dịch vụ của bệnh nhân."""
        return self.socket_service.get_reviews()

    def create_review(self, data):
        """Tạo đánh giá dịch vụ."""
        return self.socket_service.create_review(data)

    def update_review(self, review_id, data):
        """Cập nhật đánh giá dịch vụ."""
        return self.socket_service.update_review(review_id, data)

    def delete_review(self, review_id):
        """Xóa đánh giá dịch vụ."""
        return self.socket_service.delete_review(review_id)

    # ==================== ĐÁNH GIÁ BÁC SĨ ====================

    def get_doctor_reviews(self, doctor_id):
        """Lấy đánh giá của một bác sĩ."""
        return self.socket_service.get_doctor_reviews(doctor_id)

    def get_reviewable_appointments(self):
        """Lấy lịch khám đủ điều kiện đánh giá bác sĩ."""
        return self.socket_service.get_reviewable_appointments()

    def create_doctor_review(self, data):
        """Tạo đánh giá bác sĩ."""
        return self.socket_service.create_doctor_review(data)

    def get_my_doctor_reviews(self):
        """Lấy đánh giá bác sĩ của bệnh nhân hiện tại."""
        return self.socket_service.get_my_doctor_reviews()
