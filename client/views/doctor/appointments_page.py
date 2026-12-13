
from PySide6.QtWidgets import (
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QComboBox,
    QWidget,
    QHeaderView,
    QAbstractItemView,
    QGroupBox,
    QDialog,
    QDialogButtonBox,
    QTextEdit,
)
from PySide6.QtCore import Qt

from client.views.base.base_page import BasePage
from client.views.doctor.dashboard_page import text_value


class AppointmentsPage(BasePage):
    """Màn hình xem và quản lý lịch hẹn của bác sĩ."""

    def __init__(self, controller, parent=None):
        super().__init__(
            "Lịch khám",
            "Theo dõi lịch hẹn, cập nhật tiến độ và xem thông tin bệnh nhân.",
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
                padding: 12px 7px;
                font-weight: bold;
            }

            QComboBox {
                background-color: #F8FAFC;
                color: #334155;
                border: 1px solid #D8E1EC;
                border-radius: 6px;
                padding: 6px;
                min-height: 25px;
            }

            QComboBox:focus {
                border: 1px solid #258F8A;
            }

            QPushButton {
                border: none;
                border-radius: 6px;
                padding: 8px 10px;
                font-size: 11px;
                font-weight: 600;
                min-height: 20px;
            }
        """)

        # ==================== THANH CÔNG CỤ ====================

        bar = QHBoxLayout()
        bar.setSpacing(10)

        description = QLabel("Danh sách các lịch hẹn được phân công")
        description.setStyleSheet("""
            QLabel {
                color: #64748B;
                font-size: 12px;
                background: transparent;
            }
        """)

        bar.addWidget(description)
        bar.addStretch()

        refresh_button = QPushButton("↻  Làm mới")
        refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #EAF1F8;
                color: #36516F;
                border: 1px solid #D8E3EF;
                padding: 9px 16px;
            }
            QPushButton:hover {
                background-color: #DCE8F4;
            }
        """)
        refresh_button.clicked.connect(self.load_data)

        bar.addWidget(refresh_button)
        self.add_layout(bar)

        # ==================== BẢNG LỊCH KHÁM ====================

        table_group = QGroupBox("DANH SÁCH LỊCH KHÁM")
        table_layout = QVBoxLayout(table_group)
        table_layout.setContentsMargins(10, 18, 10, 10)
        table_layout.setSpacing(8)

        self.table = QTableWidget(0, 7)

        self.table.setHorizontalHeaderLabels([
            "Mã lịch",
            "Bệnh nhân",
            "Dịch vụ",
            "Ngày giờ",
            "Trạng thái",
            "Cập nhật",
            "Hỗ trợ / Hồ sơ",
        ])

        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(400)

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
        self.table.verticalHeader().setDefaultSectionSize(105)

        header = self.table.horizontalHeader()

        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            5, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            6, QHeaderView.ResizeMode.ResizeToContents
        )

        table_layout.addWidget(self.table)
        self.add_content(table_group)

        self.load_data()

    # ==================== HỖ TRỢ GIAO DIỆN ====================

    def create_button(self, text, background, hover, color="white"):
        button = QPushButton(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setStyleSheet(f"""
            QPushButton {{
                background-color: {background};
                color: {color};
                border: none;
                border-radius: 6px;
                padding: 7px 9px;
                font-size: 11px;
                font-weight: 600;
            }}
            QPushButton:hover {{
                background-color: {hover};
            }}
        """)
        return button

    def create_status_item(self, status):
        status = text_value(status).upper()

        status_names = {
            "CONFIRMED": "Đã xác nhận",
            "IN_PROGRESS": "Đang khám",
            "COMPLETED": "Hoàn thành",
            "CANCELLED": "Đã hủy",
            "NO_SHOW": "Không đến",
        }

        colors = {
            "CONFIRMED": ("#DBEAFE", "#1D4ED8"),
            "IN_PROGRESS": ("#FEF3C7", "#B45309"),
            "COMPLETED": ("#D1FAE5", "#047857"),
            "CANCELLED": ("#FEE2E2", "#B91C1C"),
            "NO_SHOW": ("#F1F5F9", "#475569"),
        }

        background, foreground = colors.get(
            status, ("#F1F5F9", "#475569")
        )

        item = QTableWidgetItem(
            status_names.get(status, status or "Chưa xác định")
        )
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        item.setData(Qt.ItemDataRole.UserRole, status)

        return item, background, foreground

    # ==================== TẢI DỮ LIỆU ====================

    def load_data(self):
        result = self.controller.get_appointments()

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Lịch khám",
                result["message"],
            )
            return

        data = result["data"]
        self.table.setRowCount(len(data))

        for row, appointment in enumerate(data):
            appointment = (
                appointment
                if isinstance(appointment, dict)
                else {}
            )

            appointment_id = (
                appointment.get("id")
                or appointment.get("appointment_id")
            )

            patient_name = (
                appointment.get("patient_name")
                or appointment.get("patient")
                or appointment.get("patient_id")
            )

            service_name = (
                appointment.get("service_name")
                or appointment.get("service")
            )

            appointment_datetime = (
                appointment.get("appointment_datetime")
                or appointment.get("date_time")
                or appointment.get("date")
            )

            status = text_value(
                appointment.get("status")
            ).upper()

            values = [
                appointment_id,
                patient_name,
                service_name,
                appointment_datetime,
            ]

            for column, value in enumerate(values):
                cell = QTableWidgetItem(text_value(value))

                if column == 0:
                    cell.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(row, column, cell)

            # Trạng thái
            status_item, bg, fg = self.create_status_item(status)
            self.table.setItem(row, 4, status_item)

            status_label = QLabel(status_item.text())
            status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            status_label.setStyleSheet(f"""
                QLabel {{
                    background-color: {bg};
                    color: {fg};
                    border-radius: 11px;
                    padding: 6px 8px;
                    font-size: 10px;
                    font-weight: bold;
                }}
            """)
            self.table.setCellWidget(row, 4, status_label)

            # Combobox trạng thái
            status_combo = QComboBox()
            status_combo.addItems([
                "CONFIRMED",
                "IN_PROGRESS",
                "COMPLETED",
                "CANCELLED",
            ])

            index = status_combo.findText(status)

            if index >= 0:
                status_combo.setCurrentIndex(index)

            if status in ("COMPLETED", "CANCELLED"):
                status_combo.setEnabled(False)

            update_button = self.create_button(
                "Cập nhật",
                "#258F8A",
                "#1D7773",
            )

            update_button.setEnabled(
                status not in ("COMPLETED", "CANCELLED")
            )

            update_button.clicked.connect(
                lambda checked=False,
                aid=appointment_id,
                combo=status_combo:
                    self.update_status(aid, combo.currentText())
            )

            action_widget = QWidget()
            action_layout = QVBoxLayout(action_widget)
            action_layout.setContentsMargins(4, 4, 4, 4)
            action_layout.setSpacing(4)
            action_layout.addWidget(status_combo)
            action_layout.addWidget(update_button)

            self.table.setCellWidget(row, 5, action_widget)

            # ==================== CÁC NÚT CHỨC NĂNG ====================

            detail_widget = QWidget()
            detail_layout = QVBoxLayout(detail_widget)
            detail_layout.setContentsMargins(4, 4, 4, 4)
            detail_layout.setSpacing(5)

            support_button = self.create_button(
                "Ghi chú hỗ trợ",
                "#E0F2F1",
                "#C6EAE6",
                "#147D78",
            )
            support_button.clicked.connect(
                lambda checked=False, aid=appointment_id:
                    self.show_support_logs(aid)
            )

            patient_button = self.create_button(
                "Thông tin BN",
                "#EAF1F8",
                "#DCE8F4",
                "#36516F",
            )
            patient_button.clicked.connect(
                lambda checked=False, appt=dict(appointment):
                    self.show_patient_info(appt)
            )

            history_button = self.create_button(
                "Lịch sử bệnh án",
                "#EDE9FE",
                "#DDD6FE",
                "#6D28D9",
            )
            history_button.clicked.connect(
                lambda checked=False, aid=appointment_id:
                    self.show_patient_medical_history(aid)
            )

            detail_layout.addWidget(support_button)
            detail_layout.addWidget(patient_button)
            detail_layout.addWidget(history_button)

            self.table.setCellWidget(row, 6, detail_widget)

    # ==================== CẬP NHẬT TRẠNG THÁI ====================

    def update_status(self, appointment_id, status):
        if not appointment_id:
            QMessageBox.warning(
                self,
                "Lịch khám",
                "Không tìm thấy mã lịch hẹn.",
            )
            return

        result = self.controller.update_appointment_status(
            appointment_id,
            status,
        )

        if result["success"]:
            QMessageBox.information(
                self,
                "Lịch khám",
                "Cập nhật trạng thái lịch hẹn thành công.",
            )
            self.load_data()
        else:
            QMessageBox.warning(
                self,
                "Lịch khám",
                result["message"],
            )

    # ==================== GHI CHÚ HỖ TRỢ ====================

    def show_support_logs(self, appointment_id):
        if not appointment_id:
            QMessageBox.warning(
                self,
                "Ghi chú hỗ trợ",
                "Không tìm thấy mã lịch hẹn.",
            )
            return

        result = self.controller.get_support_logs(appointment_id)

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Ghi chú hỗ trợ",
                result["message"],
            )
            return

        logs = result["data"]

        if not logs:
            QMessageBox.information(
                self,
                "Ghi chú hỗ trợ",
                "Ca khám chưa có ghi chú hỗ trợ.",
            )
            return

        lines = []

        for log in logs:
            if not isinstance(log, dict):
                continue

            assistant = (
                log.get("assistant_name")
                or log.get("assistant_username")
                or "Phụ tá"
            )
            kind = log.get("support_type") or "Hỗ trợ"
            content = log.get("content") or ""
            created = log.get("created_at") or ""

            lines.append(
                f"{kind} — {assistant} ({created})\n{content}"
            )

        QMessageBox.information(
            self,
            "Ghi chú hỗ trợ",
            "\n\n".join(lines) or "Không có ghi chú.",
        )

    # ==================== LỊCH SỬ BỆNH ÁN ====================

    def show_patient_medical_history(self, appointment_id):
        """Lấy và hiển thị lịch sử khám trước đó của bệnh nhân."""

        if not appointment_id:
            QMessageBox.warning(
                self,
                "Lịch sử bệnh án",
                "Không tìm thấy mã lịch hẹn.",
            )
            return

        result = self.controller.get_patient_medical_history(
            appointment_id
        )

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Lịch sử bệnh án",
                result["message"],
            )
            return

        history = result["data"]

        if not history:
            QMessageBox.information(
                self,
                "Lịch sử bệnh án",
                "Bệnh nhân chưa có hồ sơ khám trước đó.",
            )
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Lịch sử bệnh án")
        dialog.resize(850, 620)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel(
            f"LỊCH SỬ KHÁM BỆNH ({len(history)} hồ sơ)"
        )
        title.setStyleSheet("""
            QLabel {
                color: #243B53;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        layout.addWidget(title)

        description = QLabel(
            "Danh sách các lần khám trước đó của bệnh nhân."
        )
        description.setStyleSheet("color: #64748B;")
        layout.addWidget(description)

        table = QTableWidget(len(history), 5)
        table.setHorizontalHeaderLabels([
            "Ngày khám",
            "Dịch vụ",
            "Chẩn đoán",
            "Điều trị",
            "Tái khám",
        ])

        table.setAlternatingRowColors(True)
        table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(75)

        header = table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            4, QHeaderView.ResizeMode.ResizeToContents
        )

        for row, record in enumerate(history):
            if not isinstance(record, dict):
                continue

            values = [
                record.get("examination_date"),
                record.get("service_name"),
                record.get("diagnosis"),
                record.get("treatment"),
                record.get("follow_up_date") or "Không hẹn",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(text_value(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter
                    | Qt.AlignmentFlag.AlignLeft
                )
                item.setToolTip(text_value(value))
                table.setItem(row, column, item)

        layout.addWidget(table)

        # Xem chi tiết hồ sơ được chọn
        detail_group = QGroupBox("CHI TIẾT HỒ SƠ KHÁM")
        detail_layout = QVBoxLayout(detail_group)

        detail_text = QTextEdit()
        detail_text.setReadOnly(True)
        detail_text.setPlaceholderText(
            "Chọn một hồ sơ trong bảng để xem kết quả khám."
        )
        detail_text.setMinimumHeight(110)

        def show_record_detail(row, column):
            if row < 0 or row >= len(history):
                return

            record = history[row]
            if not isinstance(record, dict):
                return

            detail_text.setPlainText(
                f"Mã hồ sơ: {text_value(record.get('id'))}\n"
                f"Bác sĩ: {text_value(record.get('doctor_name'))}\n"
                f"Ngày khám: {text_value(record.get('examination_date'))}\n"
                f"Dịch vụ: {text_value(record.get('service_name'))}\n\n"
                f"Chẩn đoán:\n{text_value(record.get('diagnosis'))}\n\n"
                f"Kết quả khám:\n{text_value(record.get('result'))}\n\n"
                f"Phương pháp điều trị:\n{text_value(record.get('treatment'))}\n\n"
                f"Ngày tái khám: "
                f"{text_value(record.get('follow_up_date') or 'Không hẹn')}"
            )

        table.cellClicked.connect(show_record_detail)
        layout.addWidget(detail_group)
        detail_layout.addWidget(detail_text)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Close
        )
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)

        dialog.exec()

    # ==================== THÔNG TIN BỆNH NHÂN ====================

    def show_patient_info(self, appointment):
        info = [
            f"Mã bệnh nhân: {text_value(appointment.get('patient_code'))}",
            f"Họ tên: {text_value(appointment.get('patient_name'))}",
            f"Số điện thoại: {text_value(appointment.get('patient_phone'))}",
            f"Dịch vụ: {text_value(appointment.get('service_name'))}",
            f"Lý do khám: {text_value(appointment.get('reason'))}",
        ]

        QMessageBox.information(
            self,
            "Thông tin bệnh nhân",
            "\n".join(info),
        )
