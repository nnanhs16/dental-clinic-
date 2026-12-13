
class ReviewModel:
    """Model giao tiếp với SocketService cho đánh giá dịch vụ và bác sĩ."""

    def __init__(self, socket_service):
        self.socket_service = socket_service

    # ==================================================
    # ĐÁNH GIÁ DỊCH VỤ
    # ==================================================

    def get_services(self):
        return self.socket_service.get_services()

    def get_reviews(self):
        return self.socket_service.get_reviews()

    def create_review(self, data):
        return self.socket_service.create_review(data)

    def update_review(self, review_id, data):
        return self.socket_service.update_review(review_id, data)

    def delete_review(self, review_id):
        return self.socket_service.delete_review(review_id)

    # ==================================================
    # ĐÁNH GIÁ BÁC SĨ
    # ==================================================

    def get_doctor_reviews(self, doctor_id):
        """Lấy các đánh giá công khai của một bác sĩ."""
        return self.socket_service.get_doctor_reviews(doctor_id)

    def get_reviewable_appointments(self):
        """Lấy lịch khám đã hoàn thành nhưng chưa được đánh giá."""
        return self.socket_service.get_reviewable_appointments()

    def create_doctor_review(self, data):
        """Gửi đánh giá bác sĩ."""
        return self.socket_service.create_doctor_review(data)

    def get_my_doctor_reviews(self):
        """Lấy toàn bộ đánh giá bác sĩ của bệnh nhân hiện tại."""
        return self.socket_service.get_my_doctor_reviews()
