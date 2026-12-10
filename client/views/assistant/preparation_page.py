
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QComboBox,
    QMessageBox,
    QHeaderView,
)
from PySide6.QtCore import Qt


class PreparationPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)

        title = QLabel("Danh sách công việc chuẩn bị")
        title.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: #1E293B;
                background-color: transparent;
            }
        """)

        main_layout.addWidget(title)

        description = QLabel(
            "Chọn công việc và cập nhật trạng thái thực hiện."
        )
        description.setStyleSheet("""
            QLabel {
                color: #64748B;
                font-size: 13px;
                background-color: transparent;
            }
        """)

        main_layout.addWidget(description)

        self.task_table = QTableWidget()
        self.task_table.setColumnCount(5)
        self.task_table.setHorizontalHeaderLabels([
            "Mã công việc",
            "Mã lịch hẹn",
            "Nội dung công việc",
            "Trạng thái",
            "Ghi chú",
        ])

        self.setup_table()
        main_layout.addWidget(self.task_table)

        # Status controls
        control_layout = QHBoxLayout()

        status_label = QLabel("Trạng thái mới:")

        self.status_combo = QComboBox()
        self.status_combo.addItem(
            "Chờ thực hiện", "PENDING"
        )
        self.status_combo.addItem(
            "Đang thực hiện", "IN_PROGRESS"
        )
        self.status_combo.addItem(
            "Hoàn thành", "COMPLETED"
        )

        self.update_button = QPushButton("Cập nhật trạng thái")
        self.update_button.setMinimumHeight(40)
        self.update_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.update_button.clicked.connect(
            self.update_task_status
        )

        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.setMinimumHeight(40)
        self.refresh_button.clicked.connect(self.load_data)

        control_layout.addWidget(status_label)
        control_layout.addWidget(self.status_combo)
        control_layout.addWidget(self.update_button)
        control_layout.addWidget(self.refresh_button)
        control_layout.addStretch()

        main_layout.addLayout(control_layout)

    def setup_table(self):
        self.task_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.task_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.task_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.task_table.verticalHeader().setVisible(False)

        self.task_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.task_table.setAlternatingRowColors(True)

        self.task_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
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
        try:
            result = (
                self.assistant_controller
                .get_preparation_tasks()
            )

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
                    task.get("note", ""),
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

    def update_task_status(self):
        selected_rows = (
            self.task_table.selectionModel()
            .selectedRows()
        )

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Thông báo",
                "M hãy chọn một công việc trước."
            )
            return

        row = selected_rows[0].row()

        task_id_item = self.task_table.item(row, 0)

        if task_id_item is None:
            QMessageBox.warning(
                self,
                "Lỗi",
                "Không lấy được mã công việc."
            )
            return

        task_id = task_id_item.text()
        status = self.status_combo.currentData()

        try:
            result = (
                self.assistant_controller
                .update_preparation_status(
                    task_id,
                    status
                )
            )

            if result and result.get("success"):
                QMessageBox.information(
                    self,
                    "Thành công",
                    "Đã cập nhật trạng thái công việc."
                )
                self.load_data()
            else:
                message = (
                    result.get("message", "Cập nhật thất bại.")
                    if result
                    else "Không nhận được phản hồi từ server."
                )

                QMessageBox.warning(
                    self,
                    "Không thành công",
                    message
                )

        except Exception as error:
            QMessageBox.critical(
                self,
                "Lỗi",
                f"Không thể cập nhật trạng thái:\n{error}"
            )
