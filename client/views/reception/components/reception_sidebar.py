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
QWidget#ReceptionSidebar {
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
    letter-spacing: 0.4px;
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

/* Các nút trong khu vực CHỨC NĂNG */
QPushButton#SidebarMenuButton,
QPushButton#AccountingToggleButton {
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

QPushButton#SidebarMenuButton:hover,
QPushButton#AccountingToggleButton:hover {
    background-color: #244670;
    border: 1px solid #3B6CA6;
    color: #FFFFFF;
}

QPushButton#SidebarMenuButton:checked,
QPushButton#AccountingToggleButton:checked {
    background-color: #21837C;
    border: 1px solid #2FA198;
    color: #FFFFFF;
    font-weight: 700;
}

QLabel#AccountingLabel,
QLabel#AccountingArrow {
    background-color: transparent;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 600;
}

/* Menu con Kế toán */
QWidget#AccountingSubMenu {
    background-color: #0E1F36;
    border: 1px solid #1E3859;
    border-radius: 8px;
    margin-left: 4px;
}

QPushButton#AccountingSubMenuButton {
    background-color: #162C49;
    color: #D2E0F2;
    border: 1px solid transparent;
    border-radius: 7px;
    text-align: left;
    padding-left: 12px;
    padding-right: 10px;
    font-size: 12px;
    font-weight: 500;
}

QPushButton#AccountingSubMenuButton:hover {
    background-color: #22426B;
    color: #FFFFFF;
}

QPushButton#AccountingSubMenuButton:checked {
    background-color: #21837C;
    border: 1px solid #2FA198;
    color: #FFFFFF;
    font-weight: 700;
}

/* Nút Đăng xuất */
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
"""


class ReceptionSidebar(QWidget):
    page_changed = Signal(str)
    logout_requested = Signal()

    MAIN_ITEMS = [
        ("dashboard", "▦", "Tổng quan"),
        ("patients", "♙", "Hồ sơ bệnh nhân"),
        ("appointments", "▤", "Lịch hẹn & tiếp đón"),
    ]

    ACCOUNTING_ITEMS = [
        ("accounting_dashboard", "Tổng quan doanh thu"),
        ("accounting_invoice", "Lập hóa đơn"),
        # ("accounting_payment", "Ghi nhận thanh toán"),
        # ("accounting_history", "Lịch sử thanh toán"),
        # ("accounting_debt", "Quản lý công nợ"),
        # ("accounting_report", "Báo cáo thu tiền"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(276)
        self.setObjectName("ReceptionSidebar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        self.accounting_expanded = False
        self.buttons: dict[str, QPushButton] = {}
        self.current_page = "dashboard"

        self._setup_ui()
        self.setStyleSheet(SIDEBAR_STYLESHEET)
        self.change_page("dashboard")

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
        layout.setSpacing(7)

        logo = QLabel("DENTAL CARE")
        logo.setObjectName("SidebarLogo")
        layout.addWidget(logo)

        subtitle = QLabel("HỆ THỐNG QUẢN LÝ PHÒNG KHÁM")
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
                on_click=lambda checked=False, pid=page_id: self.change_page(pid),
            )
            self.buttons[page_id] = btn
            layout.addWidget(btn)

        self.accounting_button = self._make_button(
            "",
            "AccountingToggleButton",
            height=46,
            on_click=self.toggle_accounting_menu,
        )
        toggle_layout = QHBoxLayout(self.accounting_button)
        toggle_layout.setContentsMargins(0, 0, 4, 0)

        self.accounting_label = QLabel("▣    Kế toán")
        self.accounting_label.setObjectName("AccountingLabel")
        self.accounting_label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.accounting_arrow = QLabel("▾")
        self.accounting_arrow.setObjectName("AccountingArrow")
        self.accounting_arrow.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        toggle_layout.addWidget(self.accounting_label)
        toggle_layout.addStretch()
        toggle_layout.addWidget(self.accounting_arrow)
        layout.addWidget(self.accounting_button)

        self.accounting_menu = QWidget()
        self.accounting_menu.setObjectName("AccountingSubMenu")
        self.accounting_menu.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        sub_layout = QVBoxLayout(self.accounting_menu)
        sub_layout.setContentsMargins(6, 6, 6, 6)
        sub_layout.setSpacing(4)

        for page_id, title in self.ACCOUNTING_ITEMS:
            sub_btn = self._make_button(
                f"•   {title}",
                "AccountingSubMenuButton",
                height=38,
                on_click=lambda checked=False, pid=page_id: self.change_page(pid),
            )
            self.buttons[page_id] = sub_btn
            sub_layout.addWidget(sub_btn)

        self.accounting_menu.setVisible(False)
        layout.addWidget(self.accounting_menu)

        layout.addStretch()
        layout.addWidget(self._make_divider())
        layout.addSpacing(4)

        self.logout_button = self._make_button(
            "↪    Đăng xuất",
            "LogoutButton",
            height=44,
            checkable=False,
            on_click=self.logout_requested.emit,
        )
        layout.addWidget(self.logout_button)

    def change_page(self, page_id):
        if page_id not in self.buttons:
            return

        self.current_page = page_id
        for key, btn in self.buttons.items():
            btn.setChecked(key == page_id)

        is_accounting = page_id.startswith("accounting_")
        self.accounting_button.setChecked(is_accounting)
        if is_accounting and not self.accounting_expanded:
            self.accounting_expanded = True
            self.accounting_menu.setVisible(True)
            self.accounting_arrow.setText("▴")

        self.page_changed.emit(page_id)

    def toggle_accounting_menu(self):
        self.accounting_expanded = not self.accounting_expanded
        self.accounting_menu.setVisible(self.accounting_expanded)
        self.accounting_arrow.setText("▴" if self.accounting_expanded else "▾")