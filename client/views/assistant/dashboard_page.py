
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QHeaderView,
)
from PySide6.QtCore import Qt


class DashboardPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)

        # Welcome section
        welcome_label = QLabel("Xin chào, trợ lý nha khoa!")
        welcome_label.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #1E293B;
                background-color: transparent;
            }
        """)

        description_label = QLabel(
            "Theo dõi lịch hẹn và công việc được phân công."
        )
        description_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #64748B;
                background-color: transparent;
            }
        """)

        main_layout.addWidget(welcome_label)
        main_layout.addWidget(description_label)

        # Appointment section
        appointment_header = QHBoxLayout()

        appointment_title = QLabel("Lịch hẹn được phân công")
        appointment_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #334155;
                background-color: transparent;
            }
        """)

        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.setFixedWidth(100)
        self.refresh_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.refresh_button.clicked.connect(self.load_data)

        appointment_header.addWidget(appointment_title)
        appointment_header.addStretch()
        appointment_header.addWidget(self.refresh_button)

        main_layout.addLayout(appointment_header)

        self.appointment_table = QTableWidget()
        self.appointment_table.setColumnCount(6)
        self.appointment_table.setHorizontalHeaderLabels([
            "Mã lịch hẹn",
            "Bệnh nhân",
            "Mã bệnh nhân",
            "Dịch vụ",
            "Bác sĩ",
            "Thời gian",
        ])

        self.setup_table(self.appointment_table)
        main_layout.addWidget(self.appointment_table)

        # Preparation task section
        task_title = QLabel("Công việc chuẩn bị")
        task_title.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: #334155;
                background-color: transparent;
            }
        """)

        main_layout.addWidget(task_title)

        self.task_table = QTableWidget()
        self.task_table.setColumnCount(4)
        self.task_table.setHorizontalHeaderLabels([
            "Mã công việc",
            "Mã lịch hẹn",
            "Nội dung",
            "Trạng thái",
        ])

        self.setup_table(self.task_table)
        main_layout.addWidget(self.task_table)

    def setup_table(self, table):
        table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        table.verticalHeader().setVisible(False)

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        table.setAlternatingRowColors(True)

        table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 6px;
                gridline-color: #E2E8F0;
                color: #334155;
            }

            QHeaderView::section {
                background-color: #E2E8F0;
                color: #334155;
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)

    def load_data(self):
        self.load_appointments()
        self.load_tasks()

    def load_appointments(self):
        try:
            result = self.assistant_controller.get_assigned_appointments()

            if not result or not result.get("success"):
                self.appointment_table.setRowCount(0)
                return

            appointments = result.get("data", [])

            if isinstance(appointments, dict):
                appointments = appointments.get("appointments", [])

            if not isinstance(appointments, list):
                appointments = []

            self.appointment_table.setRowCount(len(appointments))

            for row, appointment in enumerate(appointments):
                values = [
                    appointment.get("id", ""),
                    appointment.get("patient_name", ""),
                    appointment.get("patient_code", ""),
                    appointment.get("service_name", ""),
                    appointment.get("doctor_name", ""),
                    appointment.get("appointment_datetime", ""),
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value or ""))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )
                    self.appointment_table.setItem(
                        row, column, item
                    )

        except Exception as error:
            QMessageBox.warning(
                self,
                "Lỗi",
                f"Không thể tải lịch hẹn:\n{error}"
            )

    def load_tasks(self):
        try:
            result = self.assistant_controller.get_preparation_tasks()

            if not result or not result.get("success"):
                self.task_table.setRowCount(0)
                return

            tasks = result.get("data", [])

            if isinstance(tasks, dict):
                tasks = tasks.get("tasks", [])

            if not isinstance(tasks, list):
                tasks = []

            self.task_table.setRowCount(len(tasks))

            status_names = {
                "PENDING": "Chờ thực hiện",
                "IN_PROGRESS": "Đang thực hiện",
                "COMPLETED": "Hoàn thành",
            }

            for row, task in enumerate(tasks):
                status = task.get("status", "")

                values = [
                    task.get("id", ""),
                    task.get("appointment_id", ""),
                    task.get("task_name", ""),
                    status_names.get(status, status),
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value or ""))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )
                    self.task_table.setItem(
                        row, column, item
                    )

        except Exception as error:
            QMessageBox.warning(
                self,
                "Lỗi",
                f"Không thể tải công việc:\n{error}"
            )
