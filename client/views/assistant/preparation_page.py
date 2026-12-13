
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
    QTextEdit,
)
from PySide6.QtCore import Qt


class PreparationPage(QWidget):
    def __init__(self, assistant_controller):
        super().__init__()

        self.assistant_controller = assistant_controller
        self.current_tasks = []
        self.selected_appointment_id = None

        self.setup_ui()
        self.apply_modern_style()
        self.load_data()

    def set_selected_appointment(self, appointment_id):
        self.selected_appointment_id = appointment_id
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
            "Theo dõi công việc chuẩn bị, ghi nhận vệ sinh và xác nhận phòng khám."
        )
        description.setStyleSheet("""
            QLabel {
                color: #64748B;
                font-size: 13px;
                background-color: transparent;
            }
        """)
        main_layout.addWidget(description)

        # BẢNG CÔNG VIỆC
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

        # HƯỚNG DẪN THEO CÔNG VIỆC
        self.task_instruction = QLabel(
            "Chọn một công việc trong bảng để xem hướng dẫn."
        )
        self.task_instruction.setWordWrap(True)
        self.task_instruction.setStyleSheet("""
            QLabel {
                color: #1D4ED8;
                background-color: #EFF6FF;
                border-radius: 6px;
                padding: 10px;
                font-size: 13px;
            }
        """)
        main_layout.addWidget(self.task_instruction)

        # Ô GHI CHÚ
        note_label = QLabel("Ghi chú thực hiện:")
        note_label.setStyleSheet("""
            QLabel {
                color: #334155;
                font-weight: bold;
            }
        """)
        main_layout.addWidget(note_label)

        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText(
            "Nhập nội dung thực hiện công việc, tình trạng vệ sinh/khử khuẩn..."
        )
        self.note_input.setMaximumHeight(90)
        main_layout.addWidget(self.note_input)

        # KHU VỰC CẬP NHẬT
        control_layout = QHBoxLayout()

        status_label = QLabel("Trạng thái mới:")

        self.status_combo = QComboBox()
        self.status_combo.addItem("Đang thực hiện", "IN_PROGRESS")
        self.status_combo.addItem("Hoàn thành", "COMPLETED")
        self.status_combo.setMinimumWidth(180)

        self.update_button = QPushButton("Cập nhật công việc")
        self.update_button.setMinimumHeight(38)
        self.update_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.update_button.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                font-weight: bold;
                padding: 8px 15px;
            }
            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)
        self.update_button.clicked.connect(self.update_task_status)
        self.update_button.setEnabled(False)

        self.reload_button = QPushButton("Làm mới")
        self.reload_button.setMinimumHeight(38)
        self.reload_button.clicked.connect(self.load_data)

        control_layout.addWidget(status_label)
        control_layout.addWidget(self.status_combo)
        control_layout.addWidget(self.update_button)
        control_layout.addWidget(self.reload_button)
        control_layout.addStretch()

        main_layout.addLayout(control_layout)

        self.task_table.itemSelectionChanged.connect(
            self.on_task_selected
        )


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

        header = self.task_table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.task_table.setAlternatingRowColors(True)
        self.task_table.setMinimumHeight(300)

    # ==============================
    # LOAD DATA
    # ==============================

    def load_data(self):
        self.task_table.setRowCount(0)
        self.current_tasks = []

        try:
            result = self.assistant_controller.get_preparation_tasks()

            if not result or not result.get("success"):
                QMessageBox.warning(
                    self,
                    "Lỗi tải dữ liệu",
                    result.get("message", "Không thể tải danh sách công việc.")
                    if result else "Không nhận được phản hồi từ server."
                )
                return

            tasks = result.get("data", [])
            if not isinstance(tasks, list):
                tasks = []

            # Chỉ lấy công việc thuộc lịch hẹn đang chọn
            if self.selected_appointment_id is not None:
                tasks = [
                    task for task in tasks
                    if str(task.get("appointment_id"))
                    == str(self.selected_appointment_id)
                ]

            self.current_tasks = tasks

            status_map = {
                "PENDING": "Chờ thực hiện",
                "IN_PROGRESS": "Đang thực hiện",
                "COMPLETED": "Hoàn thành",
            }

            for task in tasks:
                row = self.task_table.rowCount()
                self.task_table.insertRow(row)

                status = task.get("status", "PENDING")

                values = [
                    task.get("id", ""),
                    task.get("appointment_id", ""),
                    task.get("task_name", ""),
                    status_map.get(status, status),
                    task.get("note") or "",
                ]

                for column, value in enumerate(values):
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                    if column in (2, 4):
                        item.setTextAlignment(
                            Qt.AlignmentFlag.AlignLeft
                            | Qt.AlignmentFlag.AlignVCenter
                        )

                    self.task_table.setItem(row, column, item)

                self.task_table.setRowHeight(row, 42)

            self.task_instruction.setText(
                "Chọn một công việc trong bảng để xem hướng dẫn."
            )
            self.note_input.clear()
            self.update_button.setEnabled(False)

        except Exception as error:
            QMessageBox.critical(
                self,
                "Lỗi kết nối",
                f"Không thể tải công việc.\n{error}"
            )

    # ==============================
    # SELECT TASK
    # ==============================

    def on_task_selected(self):
        selected_rows = self.task_table.selectionModel().selectedRows()
        has_selection = bool(selected_rows)

        self.update_button.setEnabled(has_selection)

        if not has_selection:
            self.task_instruction.setText(
                "Chọn một công việc trong bảng để xem hướng dẫn."
            )
            return

        row = selected_rows[0].row()
        task_id_item = self.task_table.item(row, 0)

        if not task_id_item:
            return

        task_id = str(task_id_item.text())

        task = next(
            (
                item for item in self.current_tasks
                if str(item.get("id")) == task_id
            ),
            None
        )

        if not task:
            return

        task_name = str(task.get("task_name", "")).lower()
        current_note = task.get("note") or ""
        status = task.get("status", "PENDING")

        self.note_input.setPlainText(current_note)

        if "vệ sinh" in task_name:
            self.task_instruction.setText(
                "GHI NHẬN VỆ SINH/KHỬ KHUẨN: "
                "Mô tả khu vực đã vệ sinh, dụng cụ đã khử khuẩn "
                "và tình trạng sau khi thực hiện. "
                "Cần có ghi chú trước khi chuyển sang Hoàn thành."
            )

        elif "xác nhận phòng khám đã sẵn sàng" in task_name:
            self.task_instruction.setText(
                "XÁC NHẬN PHÒNG KHÁM SẴN SÀNG: "
                "Kiểm tra các công việc chuẩn bị khác của cùng lịch hẹn. "
                "Server chỉ cho phép hoàn thành khi tất cả công việc "
                "khác đã hoàn thành."
            )

        else:
            self.task_instruction.setText(
                f"CÔNG VIỆC: {task.get('task_name', '')}. "
                "Nhập ghi chú nếu cần rồi cập nhật trạng thái."
            )

        if status == "COMPLETED":
            self.status_combo.setCurrentIndex(
                self.status_combo.findData("COMPLETED")
            )
        else:
            self.status_combo.setCurrentIndex(
                self.status_combo.findData("IN_PROGRESS")
            )

    # ==============================
    # UPDATE TASK STATUS
    # ==============================

    def update_task_status(self):
        selected_rows = self.task_table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Chưa chọn công việc",
                "Vui lòng chọn một công việc trong bảng."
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
        note = self.note_input.toPlainText().strip()

        if not status:
            QMessageBox.warning(
                self,
                "Thiếu trạng thái",
                "Vui lòng chọn trạng thái mới."
            )
            return

        task = next(
            (
                item for item in self.current_tasks
                if str(item.get("id")) == str(task_id)
            ),
            None
        )

        task_name = str(
            task.get("task_name", "") if task else ""
        ).lower()

        if (
            "vệ sinh" in task_name
            and status == "COMPLETED"
            and not note
        ):
            QMessageBox.warning(
                self,
                "Thiếu ghi chú",
                "Vui lòng ghi nhận nội dung vệ sinh/khử khuẩn trước khi hoàn thành."
            )
            return

        status_display = {
            "IN_PROGRESS": "Đang thực hiện",
            "COMPLETED": "Hoàn thành",
        }

        reply = QMessageBox.question(
            self,
            "Xác nhận cập nhật",
            f"Bạn có chắc muốn cập nhật công việc #{task_id} "
            f"sang trạng thái '{status_display.get(status)}'?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        self.update_button.setEnabled(False)

        try:
            result = self.assistant_controller.update_preparation_status(
                task_id,
                status,
                note
            )

            if result and result.get("success"):
                QMessageBox.information(
                    self,
                    "Thành công",
                    result.get(
                        "message",
                        "Đã cập nhật trạng thái và ghi chú công việc."
                    )
                )
                self.load_data()

            else:
                message = (
                    result.get(
                        "message",
                        "Cập nhật công việc thất bại."
                    )
                    if result else
                    "Không nhận được phản hồi từ server."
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
                f"Không thể cập nhật công việc:\n{error}"
            )

        finally:
            self.update_button.setEnabled(
                bool(self.task_table.selectionModel().selectedRows())
            )
