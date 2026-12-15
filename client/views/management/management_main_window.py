"""Cửa sổ chính cho Chủ phòng khám, Quản lý và Hành chính - Nhân sự (MOD-07, MOD-08, MOD-09)."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from client.views.management.admin_announcements_page import AdminAnnouncementsPage
from client.views.management.assistant_reports_page import AssistantReportsPage
from client.views.management.employees_schedule_page import EmployeesSchedulePage
from client.views.management.hr_reports_page import HrReportsPage
from client.views.management.manager_dashboard_page import ManagerDashboardPage
from client.views.management.operations_tracking_page import OperationsTrackingPage
from client.views.management.owner_dashboard_page import OwnerDashboardPage
from client.views.management.services_catalog_page import ServicesCatalogPage
from client.views.management.supplies_procurement_page import SuppliesProcurementPage
from client.views.management.ui_helpers import ROLE_LABELS
from client.views.recruitment import RecruitmentPage


class ManagementMainWindow(QMainWindow):
    logout_requested = Signal()

    def __init__(self, controller, user_data=None, parent=None, *, recruitment_model=None):
        super().__init__(parent)
        self.controller = controller
        self.recruitment_model = recruitment_model
        self.user_data = user_data or {}
        self.role = str(self.user_data.get("role") or "").strip().upper()

        palette = self.palette()
        for role, color in {
            QPalette.ColorRole.Window: "#F4F6F9",
            QPalette.ColorRole.WindowText: "#334155",
            QPalette.ColorRole.Base: "#FFFFFF",
            QPalette.ColorRole.AlternateBase: "#F4F6F9",
            QPalette.ColorRole.Text: "#334155",
            QPalette.ColorRole.PlaceholderText: "#64748B",
            QPalette.ColorRole.Button: "#FFFFFF",
            QPalette.ColorRole.ButtonText: "#172B4D",
            QPalette.ColorRole.ToolTipBase: "#FFFFFF",
            QPalette.ColorRole.ToolTipText: "#172B4D",
            QPalette.ColorRole.Highlight: "#DDF3F0",
            QPalette.ColorRole.HighlightedText: "#155E59",
        }.items():
            palette.setColor(role, QColor(color))
        self.setPalette(palette)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F4F6F9;
            }
            QTabWidget::pane {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 7px;
                top: -1px;
            }
            QTabBar::tab {
                background-color: #E8EFF6;
                color: #40536B;
                padding: 9px 15px;
                margin-right: 4px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
            }
            QTabBar::tab:hover {
                background-color: #DCE7F1;
            }
            QTabBar::tab:selected {
                background-color: #FFFFFF;
                color: #176F6B;
                font-weight: 600;
                border: 1px solid #E2E8F0;
                border-bottom: 2px solid #258F8A;
            }
        """)

        role_title = ROLE_LABELS.get(self.role, "Quản trị & Điều hành")
        self.setWindowTitle(f"Dental Care - {role_title}")
        self.resize(1340, 820)
        self.setMinimumSize(1120, 700)

        self.nav_buttons = []
        self.setup_ui(role_title)

    def setup_ui(self, role_title):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QHBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Sidebar
        sidebar = QWidget()
        sidebar.setObjectName("managementSidebar")
        sidebar.setFixedWidth(255)
        sidebar.setStyleSheet(
            "QWidget#managementSidebar { background-color: #172B4D; }"
        )

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(15, 22, 15, 16)
        sidebar_layout.setSpacing(7)

        brand_label = QLabel(f"DENTAL CARE\n{role_title.upper()}")
        brand_label.setWordWrap(True)
        brand_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 16px;
                font-weight: 700;
                background: transparent;
                padding: 0 3px;
            }
        """)
        sidebar_layout.addWidget(brand_label)
        sidebar_layout.addSpacing(18)

        # Main Content
        content_widget = QWidget()
        content_widget.setObjectName("managementContent")
        content_widget.setStyleSheet(
            "QWidget#managementContent { background-color: #F4F6F9; }"
        )
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack)

        page_specs = self._build_page_specs()
        for index, (label, page_cls) in enumerate(page_specs):
            page = page_cls(self.controller)
            self.stack.addWidget(page)

            btn = self._create_nav_button(label)
            btn.clicked.connect(lambda checked=False, i=index: self.switch_page(i))
            self.nav_buttons.append(btn)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        account_title = QLabel(f"♟  {role_title.upper()}")
        account_title.setStyleSheet(
            "QLabel { color: #CBD5E1; font-size: 11px; font-weight: bold; background: transparent; padding: 6px 4px; }"
        )
        sidebar_layout.addWidget(account_title)

        display_name = self.user_data.get("full_name") or self.user_data.get("username") or "Quản trị viên"
        account_label = QLabel(display_name)
        account_label.setWordWrap(True)
        account_label.setStyleSheet("""
            QLabel {
                color: #F8FAFC;
                font-size: 13px;
                background: transparent;
                padding: 2px 4px 10px 4px;
            }
        """)
        sidebar_layout.addWidget(account_label)

        logout_btn = QPushButton("↪   Đăng xuất")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setMinimumHeight(40)
        logout_btn.setStyleSheet("""
            QPushButton {
                color: white;
                text-align: left;
                padding: 10px 14px;
                border: 1px solid #405577;
                border-radius: 6px;
                background: transparent;
                font-size: 13px;
                padding: 9px 12px;
            }
            QPushButton:hover {
                background-color: #233D62;
            }
            QPushButton:pressed {
                background-color: #203758;
            }
        """)
        logout_btn.clicked.connect(self.logout_requested.emit)
        sidebar_layout.addWidget(logout_btn)

        root_layout.addWidget(sidebar)
        root_layout.addWidget(content_widget, 1)

        if self.nav_buttons:
            self.switch_page(0)

    def _build_page_specs(self):
        specs = []
        if self.role in {"CLINIC_OWNER", "SYSTEM_ADMIN"}:
            specs.append(("Dashboard Chủ phòng khám", OwnerDashboardPage))
        specs.append(("Dashboard Quản lý", ManagerDashboardPage))
        specs.append(("Nhân sự & Lịch làm việc", EmployeesSchedulePage))
        if self.recruitment_model and self.role in {"CLINIC_OWNER", "CLINIC_MANAGER"}:
            specs.append(("Duyệt hồ sơ ứng viên", self._recruitment_page))
        if self.role in {"CLINIC_OWNER", "CLINIC_MANAGER", "SYSTEM_ADMIN"}:
            specs.append(("Danh mục dịch vụ & Giá", ServicesCatalogPage))
        specs.append(("Theo dõi hoạt động & CV", OperationsTrackingPage))
        specs.append(("Vật tư & Đề xuất mua sắm", SuppliesProcurementPage))
        if self.role in {"CLINIC_OWNER", "CLINIC_MANAGER"}:
            specs.append(("Báo cáo phụ tá", AssistantReportsPage))
        specs.append(("Báo cáo nhân sự & ĐH", HrReportsPage))
        specs.append(("Hồ sơ HC & Thông báo", AdminAnnouncementsPage))
        return specs

    def _recruitment_page(self, _controller):
        return RecruitmentPage(
            self.recruitment_model, reviewing=True, can_manage_reviewers=self.role == "CLINIC_OWNER",
        )

    @staticmethod
    def _create_nav_button(text):
        button = QPushButton(text.replace("&", "&&"))
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(40)
        button.setCheckable(True)
        button.setStyleSheet("""
            QPushButton {
                color: #E7EEF7;
                text-align: left;
                padding: 9px 10px;
                border: 1px solid transparent;
                border-left: 3px solid transparent;
                border-radius: 6px;
                background: transparent;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #233D62;
            }
            QPushButton:checked {
                color: white;
                background-color: #245A68;
                border-left: 3px solid #6EE7D8;
                font-weight: bold;
            }
        """)
        return button

    def switch_page(self, index):
        if index < 0 or index >= self.stack.count():
            return
        self.stack.setCurrentIndex(index)
        for i, button in enumerate(self.nav_buttons):
            button.setChecked(i == index)
        page = self.stack.widget(index)
        if hasattr(page, "load_data"):
            page.load_data()
