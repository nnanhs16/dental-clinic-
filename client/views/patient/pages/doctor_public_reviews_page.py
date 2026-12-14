from datetime import datetime
from zoneinfo import ZoneInfo

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QListWidget, QListWidgetItem, QSizePolicy, QMessageBox
)


class DoctorPublicReviewsPage(QWidget):
    """Trang chỉ đọc: hiển thị các đánh giá công khai của một bác sĩ."""

    def __init__(self, review_controller=None, parent=None):
        super().__init__(parent)
        self.review_controller = review_controller
        self.doctor = None
        self.reviews = []
        self.setObjectName("DoctorPublicReviewsPage")
        self._build_ui()

    def _build_ui(self):
        self.setStyleSheet("""
            QWidget#DoctorPublicReviewsPage {
                background:#F3F7FA; color:#173B57; font-family:"Segoe UI";
            }
            QLabel { background:transparent; }
            QLabel#title { color:#173B57; font-size:25px; font-weight:700; }
            QLabel#muted { color:#71869A; font-size:13px; }
            QFrame#panel, QFrame#reviewCard {
                background:#FFFFFF; border:1px solid #E2EAF0; border-radius:12px;
            }
            QLabel#average { color:#168C89; font-size:28px; font-weight:700; }
            QLabel#stars { color:#D69E20; font-size:17px; font-weight:700; }
            QLabel#reviewer { color:#173B57; font-size:14px; font-weight:700; }
            QLabel#comment { color:#36536D; font-size:13px; }
            QLabel#date { color:#91A0AE; font-size:11px; }
            QPushButton {
                background:#E8F5F3; color:#167C78; border:1px solid #D1EAE8;
                border-radius:8px; padding:9px 15px; font-weight:600;
            }
            QPushButton:hover { background:#D9EFED; }
            QListWidget { background:transparent; border:none; outline:0; }
            QListWidget::item { border:none; padding:0; }
        """)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(14)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        self.title_label = QLabel("Đánh giá bác sĩ")
        self.title_label.setObjectName("title")
        self.subtitle_label = QLabel("Các nhận xét của khách hàng dành cho bác sĩ.")
        self.subtitle_label.setObjectName("muted")
        titles.addWidget(self.title_label)
        titles.addWidget(self.subtitle_label)
        header.addLayout(titles, 1)

        self.refresh_button = QPushButton("↻  Làm mới")
        self.refresh_button.clicked.connect(self.load_reviews)
        header.addWidget(self.refresh_button, 0, Qt.AlignTop)
        root.addLayout(header)

        summary = QFrame()
        summary.setObjectName("panel")
        summary_layout = QHBoxLayout(summary)
        summary_layout.setContentsMargins(18, 14, 18, 14)
        summary_layout.setSpacing(18)

        self.average_label = QLabel("--")
        self.average_label.setObjectName("average")
        summary_layout.addWidget(self.average_label)

        summary_text = QVBoxLayout()
        self.stars_label = QLabel("☆☆☆☆☆")
        self.stars_label.setObjectName("stars")
        self.count_label = QLabel("Chưa có lượt đánh giá")
        self.count_label.setObjectName("muted")
        summary_text.addWidget(self.stars_label)
        summary_text.addWidget(self.count_label)
        summary_layout.addLayout(summary_text)
        summary_layout.addStretch()
        root.addWidget(summary)

        heading = QLabel("Nhận xét từ khách hàng")
        heading.setStyleSheet("font-size:17px;font-weight:700;color:#173B57;")
        root.addWidget(heading)

        self.review_list = QListWidget()
        self.review_list.setSpacing(9)
        root.addWidget(self.review_list, 1)

        self.status_label = QLabel("")
        self.status_label.setObjectName("muted")
        root.addWidget(self.status_label)

    def set_doctor(self, doctor):
        self.doctor = doctor or {}
        name = (
            self.doctor.get("full_name")
            or self.doctor.get("doctor_name")
            or self.doctor.get("username")
            or "Bác sĩ"
        )
        self.title_label.setText(f"Đánh giá bác sĩ {name}")
        self.subtitle_label.setText(
            "Tất cả nhận xét khách hàng đã gửi cho bác sĩ này."
        )
        self.load_reviews()

    @staticmethod
    def _format_date(value):
        if not value:
            return "Chưa cập nhật ngày"
        try:
            dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            if dt.tzinfo:
                dt = dt.astimezone(ZoneInfo("Asia/Ho_Chi_Minh"))
            return dt.strftime("%d/%m/%Y %H:%M")
        except (ValueError, TypeError, AttributeError):
            return str(value)

    def load_reviews(self):
        if not self.doctor:
            self.status_label.setText("Chưa chọn bác sĩ.")
            return
        if not self.review_controller:
            self.status_label.setText("Chưa kết nối ReviewController.")
            return

        doctor_id = self.doctor.get("id") or self.doctor.get("doctor_id")
        if doctor_id in (None, ""):
            self.status_label.setText("Không xác định được mã bác sĩ.")
            return

        self.refresh_button.setEnabled(False)
        self.refresh_button.setText("Đang tải...")
        try:
            result = self.review_controller.get_doctor_reviews(doctor_id)
            if not isinstance(result, dict) or not result.get("success"):
                message = (
                    result.get("message", "Không tải được đánh giá.")
                    if isinstance(result, dict)
                    else "Phản hồi từ máy chủ không hợp lệ."
                )
                self.review_list.clear()
                self.review_list.addItem(message)
                self.average_label.setText("--")
                self.stars_label.setText("☆☆☆☆☆")
                self.count_label.setText("Chưa tải được dữ liệu")
                self.status_label.setText(message)
                return

            rows = result.get("data") or []
            self.reviews = rows if isinstance(rows, list) else []
            count = len(self.reviews)
            ratings = []
            for row in self.reviews:
                try:
                    ratings.append(max(0, min(5, int(row.get("rating") or 0))))
                except (TypeError, ValueError):
                    continue
            average = sum(ratings) / len(ratings) if ratings else 0

            self.average_label.setText(f"{average:.1f} / 5" if ratings else "--")
            rounded = round(average)
            self.stars_label.setText("★" * rounded + "☆" * (5 - rounded))
            self.count_label.setText(f"{count} lượt đánh giá")

            self.review_list.clear()
            if not self.reviews:
                empty = QListWidgetItem("Bác sĩ chưa có đánh giá nào từ khách hàng.")
                empty.setTextAlignment(Qt.AlignCenter)
                empty.setForeground(QColor("#71869A"))
                self.review_list.addItem(empty)
            else:
                for review in self.reviews:
                    self._add_review(review)
            self.status_label.setText(
                f"Đang hiển thị {count} đánh giá dành cho bác sĩ này."
            )
        except Exception as exc:
            self.status_label.setText(f"Lỗi tải đánh giá: {exc}")
            QMessageBox.warning(self, "Lỗi tải đánh giá", str(exc))
        finally:
            self.refresh_button.setEnabled(True)
            self.refresh_button.setText("↻  Làm mới")

    def _add_review(self, review):
        name = (
            review.get("patient_name")
            or review.get("full_name")
            or review.get("username")
            or "Khách hàng"
        )
        try:
            rating = max(0, min(5, int(review.get("rating") or 0)))
        except (TypeError, ValueError):
            rating = 0

        comment = str(review.get("comment") or "").strip()
        if not comment:
            comment = "Khách hàng không để lại nội dung nhận xét."

        card = QFrame()
        card.setObjectName("reviewCard")
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 13, 16, 13)
        layout.setSpacing(7)

        top = QHBoxLayout()
        reviewer = QLabel(str(name))
        reviewer.setObjectName("reviewer")
        stars = QLabel("★" * rating + "☆" * (5 - rating))
        stars.setObjectName("stars")
        top.addWidget(reviewer)
        top.addStretch()
        top.addWidget(stars)
        layout.addLayout(top)

        comment_label = QLabel(comment)
        comment_label.setObjectName("comment")
        comment_label.setWordWrap(True)
        layout.addWidget(comment_label)

        date_label = QLabel(self._format_date(review.get("created_at")))
        date_label.setObjectName("date")
        layout.addWidget(date_label)

        item = QListWidgetItem()
        item.setSizeHint(card.sizeHint())
        self.review_list.addItem(item)
        self.review_list.setItemWidget(item, card)
