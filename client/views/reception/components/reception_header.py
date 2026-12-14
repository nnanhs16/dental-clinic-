
from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QFrame
)
from PySide6.QtCore import Qt


class ReceptionHeader(QWidget):

    def __init__(self, user_name="Lễ tân"):
        super().__init__()

        self.user_name = user_name

        self.setFixedHeight(85)

        self.setup_ui()

    def setup_ui(self):

        main_layout = QHBoxLayout(self)

        main_layout.setContentsMargins(
            25, 10, 30, 10
        )

        main_layout.setSpacing(15)

        # PAGE TITLE
        self.title_label = QLabel("Tổng quan hoạt động")

        self.title_label.setStyleSheet("""
            font-size: 20px;
            font-weight: bold;
            color: #172B4D;
        """)

        main_layout.addWidget(self.title_label)

        main_layout.addStretch()

        # USER INFORMATION
        user_layout = QVBoxLayout()
        user_layout.setSpacing(3)

        name_label = QLabel(self.user_name)
        name_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        name_label.setStyleSheet("""
            font-size: 13px;
            font-weight: bold;
            color: #172B4D;
        """)

        role_label = QLabel("Nhân viên lễ tân")
        role_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
        )

        role_label.setStyleSheet("""
            font-size: 11px;
            color: #718096;
        """)

        user_layout.addWidget(name_label)
        user_layout.addWidget(role_label)

        main_layout.addLayout(user_layout)

        # AVATAR
        avatar = QLabel("LT")
        avatar.setFixedSize(42, 42)
        avatar.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        avatar.setStyleSheet("""
            background-color: #E8F1FD;
            color: #2F80ED;
            border-radius: 21px;
            font-size: 14px;
            font-weight: bold;
        """)

        main_layout.addWidget(avatar)

        self.setStyleSheet("""
            QWidget {
                background-color: white;
                border-bottom: 1px solid #E8EDF3;
            }
        """)

    def set_title(self, title):

        self.title_label.setText(title)
