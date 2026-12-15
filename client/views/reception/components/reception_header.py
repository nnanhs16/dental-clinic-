
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QFrame,
    QSizePolicy
)
from PySide6.QtCore import Qt


class ReceptionHeader(QWidget):

    def __init__(self, user_name="Lễ tân"):
        super().__init__()

        self.user_name = user_name

        self.setObjectName("ReceptionHeader")
        self.setFixedHeight(105)

        self.setup_ui()

    def setup_ui(self):

        # =========================
        # MAIN LAYOUT
        # =========================
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(28, 12, 28, 12)
        main_layout.setSpacing(20)

        # =========================
        # LEFT: PAGE INFORMATION
        # =========================
        title_layout = QVBoxLayout()
        title_layout.setSpacing(5)

        self.breadcrumb_label = QLabel(
            "DENTAL CARE  /  KHU VỰC LỄ TÂN"
        )
        self.breadcrumb_label.setObjectName("BreadcrumbLabel")

        self.title_label = QLabel("Tổng quan hoạt động")
        self.title_label.setObjectName("PageTitle")
        self.title_label.setWordWrap(False)

        title_layout.addWidget(self.breadcrumb_label)
        title_layout.addWidget(self.title_label)

        main_layout.addLayout(title_layout)

        main_layout.addStretch()

        # =========================
        # RIGHT: USER PROFILE
        # =========================
        self.user_frame = QFrame()
        self.user_frame.setObjectName("UserProfile")
        self.user_frame.setFixedSize(190, 70)

        user_frame_layout = QHBoxLayout(self.user_frame)
        user_frame_layout.setContentsMargins(12, 8, 12, 8)
        user_frame_layout.setSpacing(12)

        # USER INFORMATION
        user_layout = QVBoxLayout()
        user_layout.setSpacing(4)

        self.name_label = QLabel(self.user_name)
        self.name_label.setObjectName("UserName")
        self.name_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        self.role_label = QLabel("Nhân viên lễ tân")
        self.role_label.setObjectName("UserRole")
        self.role_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        user_layout.addWidget(self.name_label)
        user_layout.addWidget(self.role_label)

        user_frame_layout.addLayout(user_layout)

        # AVATAR
        self.avatar = QLabel("LT")
        self.avatar.setObjectName("UserAvatar")
        self.avatar.setFixedSize(44, 44)
        self.avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        user_frame_layout.addWidget(self.avatar)

        main_layout.addWidget(self.user_frame)

        # =========================
        # STYLESHEET
        # =========================
        self.setStyleSheet("""
            QWidget#ReceptionHeader {
                background-color: #F4F7FB;
                border: none;
                border-bottom: 1px solid #E2E8F0;
            }

            QLabel#BreadcrumbLabel {
                color: #7186A6;
                font-size: 10px;
                font-weight: bold;
                letter-spacing: 1px;
                background: transparent;
            }

            QLabel#PageTitle {
                color: #172B4D;
                font-size: 23px;
                font-weight: bold;
                background: transparent;
            }

            QFrame#UserProfile {
                background-color: #FFFFFF;
                border: 1px solid #DCE5F0;
                border-radius: 13px;
            }

            QLabel#UserName {
                color: #172B4D;
                font-size: 13px;
                font-weight: bold;
                background: transparent;
            }

            QLabel#UserRole {
                color: #7186A6;
                font-size: 11px;
                background: transparent;
            }

            QLabel#UserAvatar {
                background-color: #E5EEFF;
                color: #2563EB;
                border: 1px solid #C9DCFF;
                border-radius: 22px;
                font-size: 14px;
                font-weight: bold;
            }
        """)

    # =========================
    # UPDATE PAGE TITLE
    # =========================
    def set_title(self, title):
        self.title_label.setText(title)

    # =========================
    # UPDATE USER NAME
    # =========================
    def set_user_name(self, user_name):

        self.user_name = user_name
        self.name_label.setText(user_name)
