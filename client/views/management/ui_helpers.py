"""Các hàm và hằng số dùng chung cho giao diện Quản trị & Điều hành."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHeaderView,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

ROLE_LABELS = {
    "CLINIC_OWNER": "Chủ phòng khám",
    "CLINIC_MANAGER": "Quản lý phòng khám",
    "HR_ADMIN": "Hành chính - Nhân sự",
    "DOCTOR": "Bác sĩ",
    "DENTAL_ASSISTANT": "Phụ tá nha khoa",
    "RECEPTIONIST": "Lễ tân",
    "STAFF": "Nhân viên",
    "SYSTEM_ADMIN": "Quản trị hệ thống",
}

EMPLOYMENT_TYPE_LABELS = {
    "FULL_TIME": "Toàn thời gian",
    "PART_TIME": "Bán thời gian",
    "CONTRACT": "Hợp đồng",
}

CONTRACT_STATUS_LABELS = {
    "ACTIVE": "Đang làm việc",
    "PROBATION": "Thử việc",
    "RESIGNED": "Đã nghỉ việc",
    "SUSPENDED": "Tạm đình chỉ",
}

SHIFT_LABELS = {
    "MORNING": "Ca sáng",
    "AFTERNOON": "Ca chiều",
    "EVENING": "Ca tối",
    "FULL_DAY": "Cả ngày",
}

SCHEDULE_STATUS_LABELS = {
    "SCHEDULED": "Đã lên lịch",
    "IN_PROGRESS": "Đang trực",
    "COMPLETED": "Hoàn thành",
    "ABSENT": "Vắng mặt",
    "CANCELLED": "Đã hủy",
}

PRIORITY_LABELS = {
    "LOW": "Thấp",
    "MEDIUM": "Trung bình",
    "HIGH": "Cao",
    "URGENT": "Khẩn cấp",
}

TASK_STATUS_LABELS = {
    "PENDING": "Chờ xử lý",
    "IN_PROGRESS": "Đang thực hiện",
    "COMPLETED": "Hoàn thành",
    "CANCELLED": "Đã hủy",
}

SUPPLY_STATUS_LABELS = {
    "AVAILABLE": "Đủ hàng",
    "LOW_STOCK": "Sắp hết",
    "OUT_OF_STOCK": "Hết hàng",
    "DISCONTINUED": "Ngừng dùng",
}

URGENCY_LABELS = {
    "LOW": "Thấp",
    "NORMAL": "Bình thường",
    "HIGH": "Cao",
    "URGENT": "Khẩn cấp",
}

PURCHASE_STATUS_LABELS = {
    "PENDING": "Chờ duyệt",
    "APPROVED": "Đã phê duyệt",
    "REJECTED": "Từ chối",
    "PURCHASED": "Đã nhập kho",
}

RECORD_TYPE_LABELS = {
    "CONTRACT": "Hợp đồng lao động",
    "DECISION": "Quyết định",
    "LICENSE": "Giấy phép / Chứng chỉ",
    "REGULATION": "Nội quy / Quy chế",
    "OTHER": "Hồ sơ khác",
}

RECORD_STATUS_LABELS = {
    "ACTIVE": "Còn hiệu lực",
    "EXPIRED": "Hết hiệu lực",
    "ARCHIVED": "Lưu trữ",
}

ANNOUNCEMENT_CATEGORY_LABELS = {
    "GENERAL": "Thông báo chung",
    "HR_POLICY": "Chính sách nhân sự",
    "OPERATIONS": "Vận hành phòng khám",
    "URGENT": "Khẩn cấp",
    "SCHEDULE": "Lịch làm việc",
}


def format_currency(amount):
    try:
        value = int(round(float(amount or 0)))
    except (TypeError, ValueError):
        value = 0
    return f"{value:,}".replace(",", ".") + " đ"


def safe_text(value, default="—"):
    if value is None or value == "":
        return default
    return str(value)


def make_button(text, variant="primary"):
    styles = {
        "primary": (
            "background-color: #258F8A; color: white; border: 1px solid #258F8A; "
            "border-radius: 6px; padding: 8px 14px; font-weight: 600;"
        ),
        "secondary": (
            "background-color: white; color: #172B4D; border: 1px solid #D5DEE8; "
            "border-radius: 6px; padding: 8px 14px; font-weight: 600;"
        ),
        "success": (
            "background-color: #16836F; color: white; border: 1px solid #16836F; "
            "border-radius: 6px; padding: 8px 14px; font-weight: 600;"
        ),
        "danger": (
            "background-color: #B9424B; color: white; border: 1px solid #B9424B; "
            "border-radius: 6px; padding: 8px 14px; font-weight: 600;"
        ),
        "warning": (
            "background-color: #A96516; color: white; border: 1px solid #A96516; "
            "border-radius: 6px; padding: 8px 14px; font-weight: 600;"
        ),
    }
    btn = QPushButton(text)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.setMinimumHeight(38)
    btn.setStyleSheet(f"""
        QPushButton {{ {styles.get(variant, styles['primary'])} }}
        QPushButton:hover {{ border-color: #172B4D; }}
        QPushButton:pressed {{ padding-top: 9px; }}
        QPushButton:disabled {{
            background-color: #E8EDF2;
            color: #8290A2;
            border-color: #E0E6EC;
        }}
    """)
    return btn


def make_kpi_card(title, value_text="0", subtitle_text="", icon=""):
    card = QFrame()
    card.setObjectName("kpiCard")
    card.setMinimumHeight(124)
    card.setStyleSheet("""
        QFrame#kpiCard {
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 9px;
        }
    """)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(18, 14, 18, 14)
    layout.setSpacing(7)

    title_lbl = QLabel(f"{icon}  {title}".strip())
    title_lbl.setStyleSheet("color: #52647A; font-size: 13px; background: transparent;")

    value_lbl = QLabel(value_text)
    value_lbl.setStyleSheet("color: #172B4D; font-size: 24px; font-weight: 700; background: transparent;")

    sub_lbl = QLabel(subtitle_text)
    sub_lbl.setWordWrap(True)
    sub_lbl.setStyleSheet("color: #52647A; font-size: 12px; background: transparent;")

    layout.addWidget(title_lbl)
    layout.addWidget(value_lbl)
    layout.addWidget(sub_lbl)
    layout.addStretch()
    return card, value_lbl, sub_lbl


def style_table(table: QTableWidget, headers: list[str]):
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)
    table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
    table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
    table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(38)
    table.horizontalHeader().setMinimumSectionSize(90)
    table.horizontalHeader().setDefaultSectionSize(120)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
    table.horizontalHeader().setStretchLastSection(True)
    table.setAlternatingRowColors(True)
    table.setWordWrap(False)
    table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
    table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
    table.setMinimumHeight(260)
    table.setStyleSheet("""
        QTableWidget {
            background-color: white;
            alternate-background-color: #F5F8FB;
            border: 1px solid #E2E8F0;
            border-radius: 7px;
            gridline-color: #EDF1F5;
            color: #26364A;
            font-size: 13px;
            selection-background-color: #DDF3F0;
            selection-color: #155E59;
        }
        QHeaderView::section {
            background-color: #E8EFF6;
            color: #172B4D;
            padding: 10px 8px;
            border: none;
            font-weight: bold;
            border-bottom: 1px solid #D8E1EA;
        }
        QTableWidget::item:selected {
            background-color: #DDF3F0;
            color: #155E59;
        }
        QTableCornerButton::section {
            background-color: #E8EFF6;
            border: none;
        }
    """)


def populate_table(table: QTableWidget, rows: list[list], row_ids: list | None = None):
    table.setRowCount(len(rows))
    for r_idx, row_values in enumerate(rows):
        for c_idx, val in enumerate(row_values):
            item = QTableWidgetItem(safe_text(val, ""))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if c_idx == 0 and row_ids is not None and r_idx < len(row_ids):
                item.setData(Qt.ItemDataRole.UserRole, row_ids[r_idx])
            table.setItem(r_idx, c_idx, item)


def selected_row_id(table: QTableWidget):
    row = table.currentRow()
    if row < 0:
        return None
    item = table.item(row, 0)
    if not item:
        return None
    val = item.data(Qt.ItemDataRole.UserRole)
    if val is not None:
        return val
    return item.text()
