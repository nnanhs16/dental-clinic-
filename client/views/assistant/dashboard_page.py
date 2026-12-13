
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
from PySide6.QtCore import Qt, Signal


class DashboardPage(QWidget):
    appointment_selected = Signal(object)
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller
        self.appointments = []
        self.tasks = []
        self.selected_appointment_id = None

        self.setup_ui()
        self.apply_modern_style()
        self.load_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)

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

        # Lịch hẹn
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
        self.appointment_table.itemSelectionChanged.connect(
            self.on_appointment_selected
        )

        main_layout.addWidget(self.appointment_table)

        # Công việc chuẩn bị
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


    def apply_modern_style(self):
        """Đồng bộ giao diện hiện đại cho trang Phụ tá."""
        self.setStyleSheet("""
            QWidget {
                color: #243247;
                font-family: "Segoe UI";
                font-size: 13px;
            }

            QLabel {
                background: transparent;
            }

            QPushButton {
                background-color: #FFFFFF;
                color: #334155;
                border: 1px solid #D8E1EC;
                border-radius: 7px;
                padding: 9px 15px;
                min-height: 18px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #F0F6FF;
                border-color: #93B4E8;
                color: #1D4ED8;
            }
            QPushButton:pressed {
                background-color: #E3EEFF;
            }
            QPushButton:disabled {
                background-color: #EEF1F5;
                color: #9AA5B4;
                border-color: #E2E8F0;
            }

            QLineEdit, QTextEdit, QComboBox {
                background-color: #FFFFFF;
                color: #243247;
                border: 1px solid #D7E0EA;
                border-radius: 7px;
                padding: 8px 10px;
                selection-background-color: #DCEBFF;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 1px solid #4F83D1;
            }
            QComboBox::drop-down {
                border: none;
                width: 26px;
            }

            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F7F9FC;
                color: #334155;
                border: 1px solid #DFE6EF;
                border-radius: 9px;
                gridline-color: #E9EEF5;
                selection-background-color: #E5F0FF;
                selection-color: #173B70;
                outline: 0;
            }
            QTableWidget::item {
                padding: 7px;
                border: none;
            }
            QTableWidget::item:selected {
                background-color: #E5F0FF;
                color: #173B70;
            }
            QHeaderView::section {
                background-color: #EDF2F8;
                color: #34445B;
                padding: 11px 8px;
                border: none;
                border-bottom: 1px solid #DCE4EE;
                font-weight: 700;
            }
            QScrollBar:vertical {
                background: #F4F6FA;
                width: 10px;
                margin: 2px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #C5D0DE;
                min-height: 28px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background: #9EADBF;
            }
        """)

        for table in self.findChildren(QTableWidget):
            table.setShowGrid(False)
            table.setFrameShape(QTableWidget.Shape.NoFrame)
            table.setAlternatingRowColors(True)
            table.verticalHeader().setDefaultSectionSize(44)
            table.setStyleSheet("""
                QTableWidget {
                    background: #FFFFFF;
                    alternate-background-color: #F7F9FC;
                    color: #334155;
                    border: 1px solid #DFE6EF;
                    border-radius: 9px;
                    gridline-color: #E9EEF5;
                    selection-background-color: #E5F0FF;
                    selection-color: #173B70;
                    outline: 0;
                }
                QTableWidget::item {
                    padding: 8px;
                    border: none;
                    border-bottom: 1px solid #EEF2F6;
                }
                QTableWidget::item:selected {
                    background: #E5F0FF;
                    color: #173B70;
                }
                QHeaderView::section {
                    background: #EDF2F8;
                    color: #34445B;
                    padding: 11px 8px;
                    border: none;
                    border-bottom: 1px solid #DCE4EE;
                    font-weight: 700;
                }
            """)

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
        # Giữ lại lịch hẹn đang chọn nếu vẫn còn trong danh sách.
        previous_id = self.selected_appointment_id

        self.selected_appointment_id = None
        self.load_appointments()
        self.load_tasks()

        if previous_id is not None:
            for row in range(self.appointment_table.rowCount()):
                item = self.appointment_table.item(row, 0)

                if item and item.text() == str(previous_id):
                    self.appointment_table.selectRow(row)
                    return

        # Nếu chưa chọn lịch hẹn, mặc định chọn lịch đầu tiên.
        if self.appointment_table.rowCount() > 0:
            self.appointment_table.selectRow(0)
        else:
            self.selected_appointment_id = None
            self.display_tasks([])

    def load_appointments(self):
        try:
            result = (
                self.assistant_controller.get_assigned_appointments()
            )

            if not result or not result.get("success"):
                self.appointment_table.setRowCount(0)
                self.appointments = []
                return

            appointments = result.get("data", [])

            if isinstance(appointments, dict):
                appointments = appointments.get(
                    "appointments", []
                )

            if not isinstance(appointments, list):
                appointments = []

            self.appointments = [
                item for item in appointments
                if isinstance(item, dict)
            ]

            self.appointment_table.setRowCount(
                len(self.appointments)
            )

            for row, appointment in enumerate(self.appointments):
                appointment_id = (
                    appointment.get("id")
                    or appointment.get("appointment_id")
                )

                values = [
                    appointment_id,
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
            self.appointment_table.setRowCount(0)
            self.appointments = []

            QMessageBox.warning(
                self,
                "Lỗi",
                f"Không thể tải lịch hẹn:\n{error}"
            )

    def on_appointment_selected(self):
        selected_items = (
            self.appointment_table.selectedItems()
        )

        if not selected_items:
            return

        row = selected_items[0].row()
        id_item = self.appointment_table.item(row, 0)

        if not id_item:
            return

        try:
            appointment_id = int(id_item.text())
        except (TypeError, ValueError):
            return

        self.selected_appointment_id = appointment_id
        self.appointment_selected.emit(appointment_id)

        # Chỉ hiển thị công việc thuộc lịch hẹn đang chọn.
        filtered_tasks = [
            task for task in self.tasks
            if str(task.get("appointment_id")) == str(
                appointment_id
            )
        ]

        self.display_tasks(filtered_tasks)

    def load_tasks(self):
        try:
            result = (
                self.assistant_controller.get_preparation_tasks()
            )

            if not result or not result.get("success"):
                self.tasks = []
                self.display_tasks([])
                return

            tasks = result.get("data", [])

            if isinstance(tasks, dict):
                tasks = tasks.get("tasks", [])

            if not isinstance(tasks, list):
                tasks = []

            self.tasks = [
                task for task in tasks
                if isinstance(task, dict)
            ]

            # Nếu đã có lịch đang chọn thì lọc theo lịch đó.
            if self.selected_appointment_id is not None:
                filtered_tasks = [
                    task for task in self.tasks
                    if str(task.get("appointment_id")) == str(
                        self.selected_appointment_id
                    )
                ]
                self.display_tasks(filtered_tasks)
            else:
                self.display_tasks(self.tasks)

        except Exception as error:
            self.tasks = []
            self.display_tasks([])

            QMessageBox.warning(
                self,
                "Lỗi",
                f"Không thể tải công việc:\n{error}"
            )

    def display_tasks(self, tasks):
        status_names = {
            "PENDING": "Chờ thực hiện",
            "IN_PROGRESS": "Đang thực hiện",
            "COMPLETED": "Hoàn thành",
        }

        self.task_table.setRowCount(len(tasks))

        for row, task in enumerate(tasks):
            status = str(
                task.get("status", "")
            ).upper()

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
