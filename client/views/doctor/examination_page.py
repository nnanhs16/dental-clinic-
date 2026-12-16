
from PySide6.QtWidgets import (
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QFrame,
    QLabel,
    QPushButton,
    QComboBox,
    QTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QGroupBox,
    QDateEdit,
    QHeaderView,
    QAbstractItemView,
    QSizePolicy,
    QLayout,
    QDialog, QFormLayout

)
from PySide6.QtCore import QDate, Qt

from client.views.base.base_page import BasePage
from client.views.doctor.dashboard_page import text_value


class MedicalRecordsPage(BasePage):
    """Tra cứu và tạo hồ sơ bệnh án của bác sĩ."""

    def __init__(self, controller, parent=None):
        super().__init__(
            "Hồ sơ bệnh án",
            "Tra cứu hồ sơ, ghi nhận triệu chứng, chẩn đoán và kế hoạch điều trị.",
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
                padding: 12px;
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

            QLabel {
                color: #334155;
                background: transparent;
            }

            QTextEdit, QComboBox, QDateEdit {
                background-color: #F8FAFC;
                color: #243B53;
                border: 1px solid #D8E1EC;
                border-radius: 6px;
                padding: 5px;
                selection-background-color: #258F8A;
            }

            QTextEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 1px solid #258F8A;
                background-color: white;
            }

            QPushButton {
                border: none;
                border-radius: 7px;
                padding: 9px 17px;
                font-size: 12px;
                font-weight: 600;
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
                padding: 11px 8px;
                font-weight: bold;
            }
        """)

        # ==================== FORM BỆNH ÁN ====================

        form_group = QGroupBox("THÔNG TIN KHÁM VÀ ĐIỀU TRỊ")
        form_group.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )
        form_group.setMinimumHeight(570)

        form_layout = QVBoxLayout(form_group)
        form_layout.setContentsMargins(16, 22, 16, 16)
        form_layout.setSpacing(13)
        form_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)

        # Lịch khám
        appointment_label = QLabel("Lịch khám *")
        appointment_label.setStyleSheet(
            "font-weight: 600; color: #243B53;"
        )

        self.appointment_combo = QComboBox()
        self.appointment_combo.setMinimumHeight(40)
        self.appointment_combo.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        form_layout.addWidget(appointment_label)
        form_layout.addWidget(self.appointment_combo)

        # Triệu chứng
        symptoms_label = QLabel("Triệu chứng / tình trạng răng miệng")
        symptoms_label.setStyleSheet(
            "font-weight: 600; color: #243B53;"
        )

        self.symptoms_input = QTextEdit()
        self.symptoms_input.setPlaceholderText(
            "Mô tả triệu chứng, tình trạng răng, nướu và các dấu hiệu lâm sàng..."
        )
        self.symptoms_input.setFixedHeight(85)
        self.symptoms_input.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        form_layout.addWidget(symptoms_label)
        form_layout.addWidget(self.symptoms_input)

        # Chẩn đoán
        diagnosis_label = QLabel("Chẩn đoán của bác sĩ *")
        diagnosis_label.setStyleSheet(
            "font-weight: 600; color: #243B53;"
        )

        self.diagnosis_input = QTextEdit()
        self.diagnosis_input.setPlaceholderText(
            "Nhập kết quả chẩn đoán sau khi thăm khám..."
        )
        self.diagnosis_input.setFixedHeight(85)
        self.diagnosis_input.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        form_layout.addWidget(diagnosis_label)
        form_layout.addWidget(self.diagnosis_input)

        # Kế hoạch điều trị
        treatment_label = QLabel(
            "Kế hoạch điều trị / dịch vụ đã thực hiện"
        )
        treatment_label.setStyleSheet(
            "font-weight: 600; color: #243B53;"
        )

        self.treatment_input = QTextEdit()
        self.treatment_input.setPlaceholderText(
            "Nhập phương án điều trị, thủ thuật hoặc dịch vụ đã thực hiện..."
        )
        self.treatment_input.setFixedHeight(85)
        self.treatment_input.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        form_layout.addWidget(treatment_label)
        form_layout.addWidget(self.treatment_input)

        # Lịch tái khám
        follow_up_label = QLabel("Lịch tái khám")
        follow_up_label.setStyleSheet(
            "font-weight: 600; color: #243B53;"
        )

        follow_row = QHBoxLayout()
        follow_row.setSpacing(12)

        self.follow_up_input = QDateEdit()
        self.follow_up_input.setCalendarPopup(True)
        self.follow_up_input.setDisplayFormat("dd/MM/yyyy")
        self.follow_up_input.setDate(QDate.currentDate())
        self.follow_up_input.setFixedHeight(40)

        self.no_follow_up = QComboBox()
        self.no_follow_up.addItems([
            "Có ngày tái khám",
            "Không cần tái khám",
        ])
        self.no_follow_up.setFixedHeight(40)

        self.no_follow_up.currentIndexChanged.connect(
            lambda index: self.follow_up_input.setEnabled(index == 0)
        )

        follow_row.addWidget(self.follow_up_input, 1)
        follow_row.addWidget(self.no_follow_up, 1)

        form_layout.addWidget(follow_up_label)
        form_layout.addLayout(follow_row)

        # Ghi chú
        note = QLabel("* Trường có dấu sao là thông tin bắt buộc.")
        note.setStyleSheet("""
            QLabel {
                color: #94A3B8;
                font-size: 11px;
                font-style: italic;
            }
        """)
        form_layout.addWidget(note)

        # Nút lưu
        form_buttons = QHBoxLayout()
        form_buttons.addStretch()

        self.create_button = QPushButton("Lưu hồ sơ bệnh án")
        self.create_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.create_button.setMinimumHeight(42)
        self.create_button.setStyleSheet("""
            QPushButton {
                background-color: #258F8A;
                color: white;
                padding: 10px 22px;
            }

            QPushButton:hover {
                background-color: #1D7773;
            }

            QPushButton:pressed {
                background-color: #155E59;
            }
        """)
        self.create_button.clicked.connect(self.create_medical_record)

        form_buttons.addWidget(self.create_button)
        form_layout.addLayout(form_buttons)

        self.add_content(form_group)

        # ==================== DANH SÁCH BỆNH ÁN ====================

        table_group = QGroupBox("DANH SÁCH HỒ SƠ BỆNH ÁN")
        table_group.setMinimumHeight(350)
        table_group.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )

        table_layout = QVBoxLayout(table_group)
        table_layout.setContentsMargins(12, 20, 12, 12)
        table_layout.setSpacing(10)

        bar = QHBoxLayout()

        description = QLabel(
            "Các hồ sơ bệnh án do bác sĩ lập"
        )
        description.setStyleSheet(
            "color: #64748B; font-size: 11px;"
        )

        bar.addWidget(description)
        bar.addStretch()

        refresh_button = QPushButton("↻  Làm mới")
        refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #EAF1F8;
                color: #36516F;
                border: 1px solid #D8E3EF;
            }

            QPushButton:hover {
                background-color: #DCE8F4;
            }
        """)
        refresh_button.clicked.connect(self.load_data)

        bar.addWidget(refresh_button)

        edit_button = QPushButton("✎  Chỉnh sửa")
        edit_button.setCursor(Qt.CursorShape.PointingHandCursor)
        edit_button.setStyleSheet("""
            QPushButton {
                background-color: #258F8A;
                color: white;
            }
            QPushButton:hover {
                background-color: #1D7773;
            }
        """)
        edit_button.clicked.connect(self.edit_selected_record)

        bar.addWidget(edit_button)
        table_layout.addLayout(bar)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels([
            "Mã hồ sơ",
            "Bệnh nhân",
            "Ngày khám",
            "Chẩn đoán",
        ])

        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(False)
        self.table.setMinimumHeight(250)

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(42)

        table_layout.addWidget(self.table)
        self.table.cellDoubleClicked.connect(
            self.show_medical_record_detail
        )
        self.add_content(table_group)

        # Khởi tạo dữ liệu
        self.no_follow_up.setCurrentIndex(0)
        self.load_data()

    # ==================== LẤY DỮ LIỆU ====================

    def load_data(self):
        self.load_completed_appointments()
        self.load_medical_records()

    def load_completed_appointments(self):
        """Lấy lịch khám đang thực hiện hoặc đã hoàn thành."""

        self.appointment_combo.clear()

        result = self.controller.get_appointments()

        if not result["success"]:
            self.appointment_combo.addItem(
                "Không thể tải lịch hẹn",
                None,
            )
            return

        appointments = result["data"]

        for appointment in appointments:
            if not isinstance(appointment, dict):
                continue

            status = text_value(
                appointment.get("status")
            ).upper()

            if status not in ("IN_PROGRESS", "COMPLETED"):
                continue

            appointment_id = (
                appointment.get("id")
                or appointment.get("appointment_id")
            )

            if not appointment_id:
                continue

            patient_name = (
                appointment.get("patient_name")
                or appointment.get("patient")
                or appointment.get("patient_id")
                or "Bệnh nhân"
            )

            appointment_date = (
                appointment.get("appointment_datetime")
                or appointment.get("date_time")
                or appointment.get("date")
                or ""
            )

            display_text = (
                f"Lịch #{appointment_id}  |  "
                f"{text_value(patient_name)}  |  "
                f"{text_value(appointment_date)}"
            )

            self.appointment_combo.addItem(
                display_text,
                appointment_id,
            )

        if self.appointment_combo.count() == 0:
            self.appointment_combo.addItem(
                "Không có lịch khám đang thực hiện hoặc đã hoàn thành",
                None,
            )

    
    def load_medical_records(self):
        """Tải danh sách hồ sơ bệnh án."""

        result = self.controller.get_medical_records()

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Hồ sơ bệnh án",
                result["message"],
            )
            return

        records = result["data"]
        self.table.setRowCount(len(records))

        for row, record in enumerate(records):
            record = record if isinstance(record, dict) else {}

            values = [
                record.get("id") or record.get("record_id"),
                record.get("patient_name")
                or record.get("patient")
                or record.get("patient_id"),
                record.get("visit_date")
                or record.get("examination_date")
                or record.get("created_at")
                or record.get("date"),
                record.get("diagnosis")
                or record.get("diagnosis_text"),
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(text_value(value))

                if column == 0:
                    item.setData(Qt.ItemDataRole.UserRole, record)
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                    )

                self.table.setItem(row, column, item)


    def show_medical_record_detail(self, row, column):
        """Hiển thị chi tiết bệnh án bằng cửa sổ riêng, dễ đọc và đồng bộ giao diện."""

        first_item = self.table.item(row, 0)
        if not first_item:
            return

        record = first_item.data(Qt.ItemDataRole.UserRole)
        if not isinstance(record, dict):
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Chi tiết hồ sơ bệnh án")
        dialog.setMinimumSize(680, 620)
        dialog.resize(760, 700)
        dialog.setModal(True)
        dialog.setStyleSheet("""
            QDialog {
                background: #F4F7FB;
                font-family: "Segoe UI";
                color: #243B53;
            }
            QLabel { background: transparent; }
            QFrame#headerCard, QFrame#infoCard, QFrame#contentCard {
                background: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
            QLabel#dialogTitle {
                color: #183153;
                font-size: 20px;
                font-weight: 700;
            }
            QLabel#dialogSubtitle {
                color: #64748B;
                font-size: 11px;
            }
            QLabel#sectionTitle {
                color: #183153;
                font-size: 13px;
                font-weight: 700;
            }
            QLabel#fieldLabel {
                color: #64748B;
                font-size: 10px;
                font-weight: 600;
            }
            QLabel#fieldValue {
                color: #243B53;
                font-size: 12px;
                font-weight: 600;
            }
            QLabel#bodyValue {
                color: #334155;
                font-size: 12px;
            }
            QPushButton {
                background: #258F8A;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 9px 25px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover { background: #1D7773; }
        """)

        root = QVBoxLayout(dialog)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(12)

        # Tiêu đề
        header = QFrame()
        header.setObjectName("headerCard")
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(18, 15, 18, 15)
        header_layout.setSpacing(4)

        title = QLabel("CHI TIẾT HỒ SƠ BỆNH ÁN")
        title.setObjectName("dialogTitle")
        subtitle = QLabel("Thông tin thăm khám và kết quả điều trị của bệnh nhân")
        subtitle.setObjectName("dialogSubtitle")
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        root.addWidget(header)

        def add_section_title(layout, text):
            label = QLabel(text)
            label.setObjectName("sectionTitle")
            layout.addWidget(label)

        def add_field(grid, label_text, value, row_index, column):
            wrapper = QVBoxLayout()
            wrapper.setSpacing(4)
            label = QLabel(label_text.upper())
            label.setObjectName("fieldLabel")
            value_label = QLabel(text_value(value) or "Chưa có thông tin")
            value_label.setObjectName("fieldValue")
            value_label.setWordWrap(True)
            wrapper.addWidget(label)
            wrapper.addWidget(value_label)
            grid.addLayout(wrapper, row_index, column)

        # Thông tin hành chính
        info_card = QFrame()
        info_card.setObjectName("infoCard")
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(18, 15, 18, 16)
        info_layout.setSpacing(13)
        add_section_title(info_layout, "THÔNG TIN BỆNH NHÂN")

        info_grid = QGridLayout()
        info_grid.setHorizontalSpacing(28)
        info_grid.setVerticalSpacing(15)
        add_field(info_grid, "Mã hồ sơ",
                  record.get("id") or record.get("record_id"), 0, 0)
        add_field(info_grid, "Mã lịch hẹn", record.get("appointment_id"), 0, 1)
        add_field(info_grid, "Bệnh nhân", record.get("patient_name")
                  or record.get("patient"), 1, 0)
        add_field(info_grid, "Mã bệnh nhân", record.get("patient_code"), 1, 1)
        add_field(info_grid, "Ngày khám", record.get("examination_date")
                  or record.get("visit_date") or record.get("created_at"), 2, 0)
        add_field(info_grid, "Dịch vụ", record.get("service_name"), 2, 1)
        info_layout.addLayout(info_grid)
        root.addWidget(info_card)

        # Nội dung chuyên môn
        content_card = QFrame()
        content_card.setObjectName("contentCard")
        content_layout = QVBoxLayout(content_card)
        content_layout.setContentsMargins(18, 15, 18, 16)
        content_layout.setSpacing(11)
        add_section_title(content_layout, "KẾT QUẢ THĂM KHÁM")

        def add_text_block(label_text, value):
            block = QVBoxLayout()
            block.setSpacing(5)
            label = QLabel(label_text)
            label.setObjectName("fieldLabel")
            value_label = QLabel(text_value(value) or "Không có thông tin")
            value_label.setObjectName("bodyValue")
            value_label.setWordWrap(True)
            value_label.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextSelectableByMouse
            )
            value_label.setStyleSheet(
                "background:#F8FAFC; border:1px solid #E8EEF5; "
                "border-radius:7px; padding:10px;"
            )
            block.addWidget(label)
            block.addWidget(value_label)
            content_layout.addLayout(block)

        add_text_block("Triệu chứng / Kết quả khám", record.get("result"))
        add_text_block("Chẩn đoán", record.get("diagnosis"))
        add_text_block("Phương pháp điều trị", record.get("treatment"))

        follow_up_card = QFrame()
        follow_up_card.setStyleSheet(
            "QFrame { background:#E8F5F3; border:1px solid #CBE9E4; "
            "border-radius:8px; }"
        )
        follow_layout = QHBoxLayout(follow_up_card)
        follow_layout.setContentsMargins(12, 10, 12, 10)
        follow_label = QLabel("LỊCH TÁI KHÁM")
        follow_label.setObjectName("fieldLabel")
        follow_value = QLabel(
            text_value(record.get("follow_up_date")) or "Không cần tái khám"
        )
        follow_value.setStyleSheet(
            "color:#176B66; font-size:12px; font-weight:700;"
        )
        follow_layout.addWidget(follow_label)
        follow_layout.addStretch()
        follow_layout.addWidget(follow_value)
        content_layout.addWidget(follow_up_card)
        root.addWidget(content_card)

        buttons = QHBoxLayout()
        buttons.addStretch()
        close_button = QPushButton("Đóng")
        close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        close_button.clicked.connect(dialog.accept)
        buttons.addWidget(close_button)
        root.addLayout(buttons)

        dialog.exec()


    def edit_selected_record(self):
        """Mở hộp thoại chỉnh sửa bệnh án."""

        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self,
                "Chỉnh sửa bệnh án",
                "Vui lòng chọn hồ sơ cần chỉnh sửa."
            )
            return

        item = self.table.item(row, 0)
        record = item.data(Qt.ItemDataRole.UserRole) if item else None

        if not isinstance(record, dict):
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Chỉnh sửa hồ sơ bệnh án")
        dialog.setMinimumWidth(520)

        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        symptoms_input = QTextEdit()
        symptoms_input.setPlainText(str(record.get("result") or ""))
        symptoms_input.setFixedHeight(90)

        diagnosis_input = QTextEdit()
        diagnosis_input.setPlainText(str(record.get("diagnosis") or ""))
        diagnosis_input.setFixedHeight(90)

        treatment_input = QTextEdit()
        treatment_input.setPlainText(str(record.get("treatment") or ""))
        treatment_input.setFixedHeight(90)

        follow_up_input = QDateEdit()
        follow_up_input.setCalendarPopup(True)
        follow_up_input.setDisplayFormat("dd/MM/yyyy")

        no_follow_up = QComboBox()
        no_follow_up.addItems([
            "Có ngày tái khám",
            "Không cần tái khám",
        ])

        follow_up = record.get("follow_up_date")

        if follow_up:
            try:
                date_text = str(follow_up)[:10]
                date = QDate.fromString(date_text, "yyyy-MM-dd")

                if date.isValid():
                    follow_up_input.setDate(date)
            except (ValueError, TypeError):
                pass
        else:
            no_follow_up.setCurrentIndex(1)

        follow_up_input.setEnabled(no_follow_up.currentIndex() == 0)

        no_follow_up.currentIndexChanged.connect(
            lambda index: follow_up_input.setEnabled(index == 0)
        )

        form.addRow("Triệu chứng:", symptoms_input)
        form.addRow("Chẩn đoán:", diagnosis_input)
        form.addRow("Điều trị:", treatment_input)
        form.addRow("Ngày tái khám:", follow_up_input)
        form.addRow("Trạng thái tái khám:", no_follow_up)

        layout.addLayout(form)

        buttons = QHBoxLayout()

        save_button = QPushButton("Lưu thay đổi")
        cancel_button = QPushButton("Hủy")

        save_button.setStyleSheet(
            "background-color: #258F8A; color: white;"
        )

        cancel_button.setStyleSheet(
            "background-color: #E2E8F0; color: #334155;"
        )

        buttons.addStretch()
        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

        cancel_button.clicked.connect(dialog.reject)

        def save_changes():
            diagnosis = diagnosis_input.toPlainText().strip()

            if not diagnosis:
                QMessageBox.warning(
                    dialog,
                    "Thông báo",
                    "Vui lòng nhập chẩn đoán."
                )
                return

            confirm = QMessageBox.question(
                dialog,
                "Xác nhận",
                "Bạn có chắc muốn cập nhật hồ sơ bệnh án?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            )

            if confirm != QMessageBox.StandardButton.Yes:
                return

            data = {
                "record_id": record.get("id") or record.get("record_id"),
                "result": symptoms_input.toPlainText().strip(),
                "diagnosis": diagnosis,
                "treatment": treatment_input.toPlainText().strip(),
                "follow_up_date": (
                    follow_up_input.date().toString("yyyy-MM-dd")
                    if no_follow_up.currentIndex() == 0
                    else None
                )
            }

            save_button.setEnabled(False)

            try:
                result = self.controller.update_medical_record(data)

                if result["success"]:
                    QMessageBox.information(
                        dialog,
                        "Thành công",
                        "Cập nhật hồ sơ bệnh án thành công."
                    )
                    dialog.accept()
                    self.load_medical_records()
                else:
                    QMessageBox.warning(
                        dialog,
                        "Không thể cập nhật",
                        result["message"]
                    )
            finally:
                save_button.setEnabled(True)

        save_button.clicked.connect(save_changes)

        dialog.exec()

    # ==================== TẠO BỆNH ÁN ====================

    def create_medical_record(self):
        """Gửi yêu cầu tạo bệnh án lên server."""

        appointment_id = self.appointment_combo.currentData()

        if not appointment_id:
            QMessageBox.warning(
                self,
                "Tạo bệnh án",
                "Vui lòng chọn lịch khám đang thực hiện hoặc đã hoàn thành.",
            )
            return

        symptoms = self.symptoms_input.toPlainText().strip()
        diagnosis = self.diagnosis_input.toPlainText().strip()
        treatment = self.treatment_input.toPlainText().strip()

        if not diagnosis:
            QMessageBox.warning(
                self,
                "Tạo bệnh án",
                "Vui lòng nhập chẩn đoán.",
            )
            self.diagnosis_input.setFocus()
            return

        confirm = QMessageBox.question(
            self,
            "Xác nhận lưu hồ sơ",
            "Bạn có chắc muốn lưu hồ sơ bệnh án này?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirm != QMessageBox.StandardButton.Yes:
            return

        data = {
            "appointment_id": appointment_id,
            "result": symptoms,
            "diagnosis": diagnosis,
            "treatment": treatment,
            "follow_up_date": (
                self.follow_up_input.date().toString("yyyy-MM-dd")
                if self.no_follow_up.currentIndex() == 0
                else None
            ),
        }

        self.create_button.setEnabled(False)

        try:
            result = self.controller.create_medical_record(data)

            if result["success"]:
                QMessageBox.information(
                    self,
                    "Tạo bệnh án",
                    "Lưu hồ sơ bệnh án thành công.",
                )

                self.symptoms_input.clear()
                self.diagnosis_input.clear()
                self.treatment_input.clear()

                self.load_data()

            else:
                QMessageBox.warning(
                    self,
                    "Tạo bệnh án",
                    result["message"],
                )

        finally:
            self.create_button.setEnabled(True)
