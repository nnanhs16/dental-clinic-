class ReviewModel:
    """MODEL: giao tiếp với SocketService thông qua các hàm Socket."""

    def __init__(self, socket_service):
        self.socket_service = socket_service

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