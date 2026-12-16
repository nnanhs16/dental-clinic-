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
    "NURSE": "Y tá / Điều dưỡng",
    "DENTAL_ASSISTANT": "Phụ tá nha khoa",
    "RECEPTIONIST": "Lễ tân",
    "STAFF": "Nhân viên",
    "SYSTEM_ADMIN": "Quản trị hệ thống",
}

# Các role nhân viên thông thường được phép thêm trong MOD-08.
MANAGEABLE_EMPLOYEE_ROLES = (
    "DOCTOR",
    "NURSE",
    "DENTAL_ASSISTANT",
    "RECEPTIONIST",
    "STAFF",
)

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
            "background-color: #258F8A; color: white; border: none; "
            "border-radius: 6px; padding: 8px 14px; font-weight: bold;"
        ),
        "secondary": (
            "background-color: #E2E8F0; color: #1E293B; border: none; "
            "border-radius: 6px; padding: 8px 14px; font-weight: bold;"
        ),
        "success": (
            "background-color: #16A34A; color: white; border: none; "
            "border-radius: 6px; padding: 8px 14px; font-weight: bold;"
        ),
        "danger": (
            "background-color: #DC2626; color: white; border: none; "
            "border-radius: 6px; padding: 8px 14px; font-weight: bold;"
        ),
        "warning": (
            "background-color: #D97706; color: white; border: none; "
            "border-radius: 6px; padding: 8px 14px; font-weight: bold;"
        ),
    }
    btn = QPushButton(text)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.setMinimumHeight(34)
    btn.setStyleSheet(f"QPushButton {{ {styles.get(variant, styles['primary'])} }}")
    return btn


def make_kpi_card(title, value_text="0", subtitle_text="", icon=""):
    card = QFrame()
    card.setObjectName("kpiCard")
    card.setMinimumHeight(112)
    card.setStyleSheet("""
        QFrame#kpiCard {
            background-color: white;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
        }
    """)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(16, 12, 16, 12)
    layout.setSpacing(6)

    title_lbl = QLabel(f"{icon}  {title}".strip())
    title_lbl.setStyleSheet("color: #64748B; font-size: 13px; background: transparent;")

    value_lbl = QLabel(value_text)
    value_lbl.setStyleSheet("color: #172B4D; font-size: 22px; font-weight: bold; background: transparent;")

    sub_lbl = QLabel(subtitle_text)
    sub_lbl.setStyleSheet("color: #258F8A; font-size: 12px; background: transparent;")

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
    table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    table.setAlternatingRowColors(True)
    table.setStyleSheet("""
        QTableWidget {
            background-color: white;
            alternate-background-color: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            gridline-color: #E2E8F0;
            color: #1E293B;
            font-size: 13px;
        }
        QHeaderView::section {
            background-color: #EEF2F6;
            color: #334155;
            padding: 9px;
            border: none;
            font-weight: bold;
        }
        QTableWidget::item:selected {
            background-color: #D8F0EE;
            color: #172B4D;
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
