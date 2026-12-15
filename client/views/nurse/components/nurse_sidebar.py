from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

SIDEBAR_STYLESHEET = """
QWidget#NurseSidebar {
    background-color: #132944;
}

QLabel#SidebarLogo {
    background-color: #132944;
    color: #FFFFFF;
    font-size: 21px;
    font-weight: 800;
    letter-spacing: 0.8px;
}

QLabel#SidebarSubtitle {
    background-color: #132944;
    color: #9BB4D4;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.5px;
}

QLabel#MenuTitle {
    background-color: #132944;
    color: #8FAAD0;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.8px;
    padding-left: 6px;
}

QFrame#SidebarDivider {
    background-color: #264366;
    border: none;
    max-height: 1px;
    min-height: 1px;
}

QPushButton#SidebarMenuButton {
    background-color: #1B3556;
    color: #E6EFFA;
    border: 1px solid #284A75;
    border-radius: 8px;
    text-align: left;
    padding-left: 12px;
    padding-right: 12px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#SidebarMenuButton:hover {
    background-color: #244670;
    border: 1px solid #3B6CA6;
    color: #FFFFFF;
}

QPushButton#SidebarMenuButton:checked {
    background-color: #21837C;
    border: 1px solid #2FA198;
    color: #FFFFFF;
    font-weight: 700;
}

QPushButton#LogoutButton {
    background-color: #1B3556;
    color: #FFFFFF;
    border: 1px solid #2E527D;
    border-radius: 8px;
    text-align: left;
    padding-left: 12px;
    padding-right: 12px;
    font-size: 13px;
    font-weight: 700;
}

QPushButton#LogoutButton:hover {
    background-color: #C92A2A;
    border: 1px solid #E03131;
    color: #FFFFFF;
}

QLabel#FooterRoleLabel {
    background-color: transparent;
    color: #8FAAD0;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.4px;
}
"""


class NurseSidebar(QWidget):
    page_changed = Signal(str)
    logout_requested = Signal()

    MAIN_ITEMS = [
        ("dashboard", "▦", "Tổng quan"),
        ("patients", "♙", "Danh sách bệnh nhân"),
        ("medical_record", "▤", "Hồ sơ khám & chỉ định bác sĩ"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(276)
        self.setObjectName("NurseSidebar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.buttons: dict[str, QPushButton] = {}
        self.current_page = "dashboard"

        self._setup_ui()
        self.setStyleSheet(SIDEBAR_STYLESHEET)
        self.set_active_page("dashboard")

    def _make_button(self, text, object_name, height, checkable=True, on_click=None):
        btn = QPushButton(text)
        btn.setObjectName(object_name)
        btn.setCheckable(checkable)
        btn.setAutoExclusive(False)
        btn.setMinimumHeight(height)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        if on_click:
            btn.clicked.connect(on_click)
        return btn

    def _make_divider(self):
        divider = QFrame()
        divider.setObjectName("SidebarDivider")
        divider.setFrameShape(QFrame.Shape.HLine)
        return divider

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 22, 18, 18)
        layout.setSpacing(8)

        logo = QLabel("DENTAL CARE")
        logo.setObjectName("SidebarLogo")
        layout.addWidget(logo)

        subtitle = QLabel("HỆ THỐNG Y TÁ")
        subtitle.setObjectName("SidebarSubtitle")
        layout.addWidget(subtitle)

        layout.addSpacing(10)
        layout.addWidget(self._make_divider())
        layout.addSpacing(6)

        menu_title = QLabel("CHỨC NĂNG")
        menu_title.setObjectName("MenuTitle")
        layout.addWidget(menu_title)

        for page_id, icon, title in self.MAIN_ITEMS:
            btn = self._make_button(
                f"{icon}    {title}",
                "SidebarMenuButton",
                height=46,
                on_click=lambda checked=False, pid=page_id: self.page_changed.emit(pid),
            )
            self.buttons[page_id] = btn
            layout.addWidget(btn)

        layout.addStretch()
        layout.addWidget(self._make_divider())
        layout.addSpacing(6)

        footer_row = QHBoxLayout()
        footer_row.setSpacing(8)

        role_label = QLabel("PHÂN HỆ Y TÁ")
        role_label.setObjectName("FooterRoleLabel")

        self.logout_button = self._make_button(
            "↪  Đăng xuất",
            "LogoutButton",
            height=40,
            checkable=False,
            on_click=self.logout_requested.emit,
        )
        self.logout_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)

        footer_row.addWidget(role_label)
        footer_row.addStretch()
        footer_row.addWidget(self.logout_button)
        layout.addLayout(footer_row)

    def set_active_page(self, page_id: str):
        if page_id not in self.buttons:
            return
        self.current_page = page_id
        for key, btn in self.buttons.items():
            btn.setChecked(key == page_id)