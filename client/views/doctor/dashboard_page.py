
from PySide6.QtWidgets import (
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
    QMessageBox,
    QHeaderView,
    QAbstractItemView,
    QGroupBox,
    QFrame,
)
from PySide6.QtCore import Qt

from client.views.base.base_page import BasePage


def text_value(value):
    if isinstance(value, dict):
        return str(
            value.get("name")
            or value.get("full_name")
            or value.get("id")
            or "—"
        )
    return "—" if value is None or value == "" else str(value)


class DashboardPage(BasePage):

    def __init__(self, controller, parent=None):
        super().__init__(
            "Tổng quan bác sĩ",
            "Theo dõi nhanh lịch khám và hồ sơ bệnh án của bạn.",
            parent,
        )

        self.controller = controller

        self.setStyleSheet("""
            QWidget {
                font-family: "Segoe UI";
                font-size: 12px;
            }

            QGroupBox {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                margin-top: 14px;
                padding: 16px 12px 12px 12px;
                font-size: 13px;
                font-weight: bold;
                color: #243B53;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 7px;
                background-color: white;
            }

            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                gridline-color: #EDF1F5;
                color: #334155;
                selection-background-color: #DDF3F0;
                selection-color: #155E59;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #334155;
                border: none;
                border-bottom: 1px solid #DCE4ED;
                padding: 12px 8px;
                font-weight: bold;
            }
        """)

        # ==================== THẺ THỐNG KÊ ====================

        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(14)

        self.app_count, app_card = self.create_stat_card(
            "TỔNG LỊCH HẸN",
            "—",
            "Lịch khám được phân công",
            "#E8F1FF",
            "#2563EB",
        )

        self.record_count, record_card = self.create_stat_card(
            "HỒ SƠ BỆNH ÁN",
            "—",
            "Hồ sơ đã được lập",
            "#E2F5F1",
            "#168477",
        )

        self.in_progress_count, progress_card = self.create_stat_card(
            "ĐANG THỰC HIỆN",
            "—",
            "Ca khám đang xử lý",
            "#FFF3DB",
            "#B7791F",
        )

        self.completed_count, completed_card = self.create_stat_card(
            "ĐÃ HOÀN THÀNH",
            "—",
            "Ca khám đã kết thúc",
            "#E5F5E9",
            "#23834D",
        )

        for card in (
            app_card,
            record_card,
            progress_card,
            completed_card,
        ):
            stats_layout.addWidget(card, 1)

        self.add_layout(stats_layout)

        # ==================== BẢNG LỊCH HẸN ====================

        table_group = QGroupBox("DANH SÁCH LỊCH KHÁM")
        table_layout = QVBoxLayout(table_group)
        table_layout.setContentsMargins(12, 18, 12, 12)
        table_layout.setSpacing(10)

        toolbar = QHBoxLayout()

        description = QLabel(
            "Các lịch khám được phân công cho bác sĩ"
        )
        description.setStyleSheet("""
            QLabel {
                color: #64748B;
                font-size: 11px;
                background: transparent;
            }
        """)

        toolbar.addWidget(description)
        toolbar.addStretch()

        refresh = QPushButton("↻  Làm mới")
        refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh.setStyleSheet("""
            QPushButton {
                background-color: #EAF1F8;
                color: #36516F;
                border: 1px solid #D8E3EF;
                border-radius: 7px;
                padding: 9px 15px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #DCE8F4;
            }
        """)
        refresh.clicked.connect(self.load_data)

        toolbar.addWidget(refresh)
        table_layout.addLayout(toolbar)

        self.table = QTableWidget(0, 4)

        self.table.setHorizontalHeaderLabels([
            "Mã lịch",
            "Bệnh nhân",
            "Ngày giờ",
            "Trạng thái",
        ])

        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(300)

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(45)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )

        table_layout.addWidget(self.table)
        self.add_content(table_group)

        self.load_data()

    # ==================== TẠO THẺ THỐNG KÊ ====================

    def create_stat_card(
        self,
        title,
        value,
        description,
        background,
        accent,
    ):
        card = QFrame()
        card.setMinimumHeight(125)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
            }}
        """)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(15, 13, 15, 13)
        layout.setSpacing(5)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            QLabel {{
                color: {accent};
                font-size: 10px;
                font-weight: bold;
                background: transparent;
                border: none;
            }}
        """)

        value_label = QLabel(value)
        value_label.setStyleSheet("""
            QLabel {
                color: #243B53;
                font-size: 27px;
                font-weight: bold;
                background: transparent;
                border: none;
            }
        """)

        description_label = QLabel(description)
        description_label.setStyleSheet("""
            QLabel {
                color: #94A3B8;
                font-size: 10px;
                background: transparent;
                border: none;
            }
        """)

        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addWidget(description_label)
        layout.addStretch()

        return value_label, card

    # ==================== MÀU TRẠNG THÁI ====================

    def status_style(self, status):
        styles = {
            "CONFIRMED": ("Đã xác nhận", "#DBEAFE", "#1D4ED8"),
            "IN_PROGRESS": ("Đang khám", "#FEF3C7", "#B45309"),
            "COMPLETED": ("Hoàn thành", "#D1FAE5", "#047857"),
            "CANCELLED": ("Đã hủy", "#FEE2E2", "#B91C1C"),
            "NO_SHOW": ("Không đến", "#F1F5F9", "#475569"),
        }

        return styles.get(
            status,
            (status or "Chưa xác định", "#F1F5F9", "#475569"),
        )

    # ==================== TẢI DỮ LIỆU ====================

    def load_data(self):
        a = self.controller.get_appointments()
        r = self.controller.get_medical_records()

        if not a["success"]:
            QMessageBox.warning(
                self,
                "Lịch hẹn",
                a["message"],
            )
            appointments = []
        else:
            appointments = a["data"]

        if not r["success"]:
            QMessageBox.warning(
                self,
                "Hồ sơ bệnh án",
                r["message"],
            )
            records = []
        else:
            records = r["data"]

        # Chuẩn hóa dữ liệu
        appointments = [
            item if isinstance(item, dict) else {}
            for item in appointments
        ]

        records = [
            item if isinstance(item, dict) else {}
            for item in records
        ]

        # Thống kê
        statuses = [
            text_value(item.get("status")).upper()
            for item in appointments
        ]

        self.app_count.setText(str(len(appointments)))
        self.record_count.setText(str(len(records)))

        self.in_progress_count.setText(
            str(statuses.count("IN_PROGRESS"))
        )

        self.completed_count.setText(
            str(statuses.count("COMPLETED"))
        )

        # Bảng lịch khám
        self.table.setRowCount(len(appointments))

        for row, item in enumerate(appointments):
            appointment_id = (
                item.get("id")
                or item.get("appointment_id")
            )

            patient_name = (
                item.get("patient_name")
                or item.get("patient")
                or item.get("patient_id")
            )

            appointment_datetime = (
                item.get("appointment_datetime")
                or item.get("date_time")
                or item.get("date")
            )

            status = text_value(item.get("status")).upper()

            values = [
                appointment_id,
                patient_name,
                appointment_datetime,
            ]

            for col, value in enumerate(values):
                cell = QTableWidgetItem(text_value(value))

                if col == 0:
                    cell.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(row, col, cell)

            # Hiển thị trạng thái
            name, background, foreground = self.status_style(status)

            status_label = QLabel(name)
            status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            status_label.setStyleSheet(f"""
                QLabel {{
                    background-color: {background};
                    color: {foreground};
                    border-radius: 11px;
                    padding: 6px 10px;
                    font-size: 10px;
                    font-weight: bold;
                }}
            """)

            self.table.setCellWidget(row, 3, status_label)
