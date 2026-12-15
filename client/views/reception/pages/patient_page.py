# -*- coding: utf-8 -*-

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QFrame,
    QDialog,
    QFormLayout,
    QComboBox,
    QDateEdit,
)
from PySide6.QtCore import Qt, QDate



class PatientDetailDialog(QDialog):
    """Xem và chỉnh sửa thông tin hành chính bệnh nhân."""

    def __init__(self, patient, parent=None):
        super().__init__(parent)

        self.patient = patient

        self.setWindowTitle("Thông tin bệnh nhân")
        self.setMinimumWidth(500)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Mã bệnh nhân: chỉ xem
        self.patient_code = QLabel(
            str(patient.get("patient_code", ""))
        )
        form.addRow("Mã bệnh nhân:", self.patient_code)

        # Họ tên
        self.full_name = QLineEdit(
            str(patient.get("full_name") or "")
        )
        form.addRow("Họ và tên:", self.full_name)

        # Ngày sinh
        self.date_of_birth = QDateEdit()
        self.date_of_birth.setCalendarPopup(True)
        self.date_of_birth.setDisplayFormat("dd/MM/yyyy")
        self.date_of_birth.setMinimumDate(QDate(1900, 1, 1))
        self.date_of_birth.setSpecialValueText("Chưa cập nhật")

        dob = patient.get("date_of_birth")

        if dob:
            dob_string = str(dob)[:10]
            parsed_date = QDate.fromString(
                dob_string, "yyyy-MM-dd"
            )
            if parsed_date.isValid():
                self.date_of_birth.setDate(parsed_date)
            else:
                self.date_of_birth.setDate(QDate(1900, 1, 1))
        else:
            self.date_of_birth.setDate(QDate(1900, 1, 1))

        form.addRow("Ngày sinh:", self.date_of_birth)

        # Giới tính
        self.gender = QComboBox()
        self.gender.addItem("Nam", "MALE")
        self.gender.addItem("Nữ", "FEMALE")
        self.gender.addItem("Khác", "OTHER")

        gender_value = str(
            patient.get("gender") or ""
        ).upper()

        gender_index = self.gender.findData(gender_value)
        if gender_index >= 0:
            self.gender.setCurrentIndex(gender_index)

        form.addRow("Giới tính:", self.gender)

        # Số điện thoại
        self.phone = QLineEdit(
            str(patient.get("phone_number") or "")
        )
        form.addRow("Số điện thoại:", self.phone)

        # Email
        self.email = QLineEdit(
            str(patient.get("email") or "")
        )
        form.addRow("Email:", self.email)

        # Địa chỉ
        self.address = QLineEdit(
            str(patient.get("address") or "")
        )
        form.addRow("Địa chỉ:", self.address)

        # Nghề nghiệp
        self.occupation = QLineEdit(
            str(patient.get("occupation") or "")
        )
        form.addRow("Nghề nghiệp:", self.occupation)

        # Ngày khám gần nhất: chỉ xem
        last_exam = QLabel(
            str(patient.get("last_examination_date") or "Chưa khám")
        )
        form.addRow("Ngày khám gần nhất:", last_exam)

        layout.addLayout(form)

        note = QLabel(
            "Lưu ý: Mã bệnh nhân và lịch sử khám không thể chỉnh sửa."
        )
        note.setStyleSheet("color: #64748B;")
        note.setWordWrap(True)
        layout.addWidget(note)

        # Nút thao tác
        buttons = QHBoxLayout()

        close_button = QPushButton("Đóng")
        save_button = QPushButton("Lưu thay đổi")

        close_button.clicked.connect(self.reject)
        save_button.clicked.connect(self.validate_form)

        buttons.addStretch()
        buttons.addWidget(close_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

    def validate_form(self):
        import re

        full_name = self.full_name.text().strip()
        phone = self.phone.text().strip()
        email = self.email.text().strip()

        if not full_name:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Vui lòng nhập họ và tên."
            )
            return

        if not phone:
            QMessageBox.warning(
                self, "Thiếu thông tin",
                "Vui lòng nhập số điện thoại."
            )
            return

        if not (
            phone.isdigit()
            or (
                phone.startswith("+")
                and phone[1:].isdigit()
            )
        ):
            QMessageBox.warning(
                self, "Sai định dạng",
                "Số điện thoại không hợp lệ."
            )
            return

        if len(phone) > 15:
            QMessageBox.warning(
                self, "Sai định dạng",
                "Số điện thoại không được vượt quá 15 ký tự."
            )
            return

        if email and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            QMessageBox.warning(
                self, "Sai định dạng",
                "Email không hợp lệ."
            )
            return

        self.accept()

    def get_updated_data(self):
        dob = self.date_of_birth.date()

        return {
            "full_name": self.full_name.text().strip(),
            "date_of_birth": (
                dob.toString("yyyy-MM-dd")
                if dob != QDate(1900, 1, 1)
                else ""
            ),
            "gender": self.gender.currentData(),
            "phone_number": self.phone.text().strip(),
            "email": self.email.text().strip(),
            "address": self.address.text().strip(),
            "occupation": self.occupation.text().strip(),
        }

class CreatePatientDialog(QDialog):
    """Tạo hồ sơ bệnh nhân và kiểm tra trùng số điện thoại."""

    def __init__(self, patient_controller, parent=None):
        super().__init__(parent)

        self.patient_controller = patient_controller
        self.verified_phone = ""

        self.setWindowTitle("Tạo hồ sơ bệnh nhân")
        self.setMinimumWidth(480)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.full_name = QLineEdit()
        self.full_name.setPlaceholderText("Nhập họ và tên")

        self.date_of_birth = QDateEdit()
        self.date_of_birth.setCalendarPopup(True)
        self.date_of_birth.setDisplayFormat("dd/MM/yyyy")
        self.date_of_birth.setDate(QDate.currentDate())

        self.gender = QComboBox()
        self.gender.addItem("Chọn giới tính", "")
        self.gender.addItem("Nam", "MALE")
        self.gender.addItem("Nữ", "FEMALE")
        self.gender.addItem("Khác", "OTHER")

        self.phone = QLineEdit()
        self.phone.setPlaceholderText("Nhập số điện thoại")
        self.phone.textChanged.connect(self.reset_phone_verification)

        self.check_phone_button = QPushButton("Kiểm tra số điện thoại")
        self.check_phone_button.clicked.connect(self.check_phone)

        phone_layout = QHBoxLayout()
        phone_layout.addWidget(self.phone, 1)
        phone_layout.addWidget(self.check_phone_button)

        self.email = QLineEdit()
        self.email.setPlaceholderText("Nhập email")

        self.address = QLineEdit()
        self.address.setPlaceholderText("Nhập địa chỉ")

        self.occupation = QLineEdit()
        self.occupation.setPlaceholderText("Nhập nghề nghiệp")

        form.addRow("Họ và tên *:", self.full_name)
        form.addRow("Ngày sinh:", self.date_of_birth)
        form.addRow("Giới tính:", self.gender)
        form.addRow("Số điện thoại *:", phone_layout)
        form.addRow("Email:", self.email)
        form.addRow("Địa chỉ:", self.address)
        form.addRow("Nghề nghiệp:", self.occupation)

        layout.addLayout(form)

        self.status_label = QLabel(
            "Vui lòng kiểm tra số điện thoại trước khi lưu hồ sơ."
        )
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        buttons = QHBoxLayout()

        cancel_button = QPushButton("Hủy")
        self.save_button = QPushButton("Lưu hồ sơ")
        self.save_button.setEnabled(False)

        cancel_button.clicked.connect(self.reject)
        self.save_button.clicked.connect(self.validate_form)

        buttons.addStretch()
        buttons.addWidget(cancel_button)
        buttons.addWidget(self.save_button)

        layout.addLayout(buttons)

    def reset_phone_verification(self):
        self.verified_phone = ""
        self.save_button.setEnabled(False)
        self.status_label.setText(
            "Số điện thoại đã thay đổi. Vui lòng kiểm tra lại."
        )

    def check_phone(self):
        phone = self.phone.text().strip()

        if not phone:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập số điện thoại."
            )
            return

        if not (
            phone.isdigit()
            or (phone.startswith("+") and phone[1:].isdigit())
        ):
            QMessageBox.warning(
                self,
                "Sai định dạng",
                "Số điện thoại không hợp lệ."
            )
            return

        if len(phone) > 15:
            QMessageBox.warning(
                self,
                "Sai định dạng",
                "Số điện thoại không được vượt quá 15 ký tự."
            )
            return

        result = self.patient_controller.check_duplicate(phone)

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Không thể kiểm tra",
                "Không thể kiểm tra số điện thoại. Vui lòng thử lại."
            )
            return

        data = result.get("data") or {}
        matches = data.get("matches") or []

        if data.get("duplicate"):
            details = []

            for patient in matches:
                details.append(
                    f"Mã bệnh nhân: {patient.get('patient_code', '')}\n"
                    f"Họ tên: {patient.get('full_name', '')}\n"
                    f"Số điện thoại: {patient.get('phone_number', '')}\n"
                    f"Email: {patient.get('email', '')}"
                )

            QMessageBox.warning(
                self,
                "Số điện thoại đã tồn tại",
                "Số điện thoại này đã được đăng ký.\n"
                "Không thể tạo thêm tài khoản bệnh nhân.\n\n"
                + "\n\n".join(details)
                + "\n\nHãy đóng cửa sổ này và tìm hồ sơ cũ bằng số điện thoại."
            )

            self.verified_phone = ""
            self.save_button.setEnabled(False)
            return

        self.verified_phone = phone
        self.save_button.setEnabled(True)
        self.status_label.setText(
            "Số điện thoại chưa tồn tại. Bạn có thể lưu hồ sơ."
        )

        QMessageBox.information(
            self,
            "Kiểm tra thành công",
            "Không tìm thấy hồ sơ trùng số điện thoại."
        )

    def validate_form(self):
        import re

        full_name = self.full_name.text().strip()
        phone = self.phone.text().strip()
        email = self.email.text().strip()

        if not full_name:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập họ và tên bệnh nhân."
            )
            return

        if not phone:
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng nhập số điện thoại."
            )
            return

        if phone != self.verified_phone:
            QMessageBox.warning(
                self,
                "Chưa kiểm tra số điện thoại",
                "Vui lòng kiểm tra số điện thoại trước khi lưu."
            )
            self.save_button.setEnabled(False)
            return

        if self.gender.currentData() == "":
            QMessageBox.warning(
                self,
                "Thiếu thông tin",
                "Vui lòng chọn giới tính."
            )
            return

        if email and not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+", email
        ):
            QMessageBox.warning(
                self,
                "Sai định dạng",
                "Email không hợp lệ."
            )
            return

        self.accept()

    def get_data(self):
        return {
            "full_name": self.full_name.text().strip(),
            "date_of_birth": self.date_of_birth.date().toString(
                "yyyy-MM-dd"
            ),
            "gender": self.gender.currentData(),
            "phone_number": self.phone.text().strip(),
            "email": self.email.text().strip(),
            "address": self.address.text().strip(),
            "occupation": self.occupation.text().strip(),
        }

class PatientPage(QWidget):
    """Trang tra cứu hồ sơ bệnh nhân dành cho lễ tân."""

    def __init__(self, patient_controller=None):
        super().__init__()

        self.patient_controller = patient_controller
        self.patients = []

        self.setup_ui()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(16)

        title = QLabel("Hồ sơ bệnh nhân")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #172B4D;
        """)

        description = QLabel(
            "Tìm kiếm và tra cứu thông tin hồ sơ bệnh nhân."
        )
        description.setStyleSheet(
            "font-size: 13px; color: #718096;"
        )

        main_layout.addWidget(title)
        main_layout.addWidget(description)

        # KHU VỰC TÌM KIẾM
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 10px;
            }
        """)

        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(15, 15, 15, 15)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Nhập mã bệnh nhân, họ tên, số điện thoại hoặc email..."
        )
        self.search_input.returnPressed.connect(self.search_patients)

        self.search_button = QPushButton("Tìm kiếm")
        self.search_button.clicked.connect(self.search_patients)

        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.clicked.connect(self.reset_search)

        search_layout.addWidget(self.search_input, 1)
        search_layout.addWidget(self.search_button)
        search_layout.addWidget(self.refresh_button)

        main_layout.addWidget(search_frame)

        # BẢNG BỆNH NHÂN
        self.result_label = QLabel("Danh sách bệnh nhân")
        self.result_label.setStyleSheet("""
            font-size: 15px;
            font-weight: bold;
            color: #344054;
        """)
                # TIÊU ĐỀ DANH SÁCH VÀ NÚT TẠO HỒ SƠ
        list_header = QHBoxLayout()

        list_header.addWidget(self.result_label)
        list_header.addStretch()

        self.create_patient_button = QPushButton(
            "+ Tạo hồ sơ bệnh nhân"
        )

        self.create_patient_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        self.create_patient_button.setStyleSheet("""
            QPushButton {
                background-color: #2563EB;
                color: white;
                font-weight: bold;
                padding: 9px 16px;
                border: none;
                border-radius: 6px;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }
        """)

        self.create_patient_button.clicked.connect(
            self.open_create_patient_dialog
        )

        list_header.addWidget(self.create_patient_button)

        main_layout.addLayout(list_header)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Mã bệnh nhân",
            "Họ và tên",
            "Ngày sinh",
            "Giới tính",
            "Số điện thoại",
            "Email",
            "Ngày khám gần nhất",
        ])

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            5, QHeaderView.ResizeMode.Stretch
        )

        self.table.doubleClicked.connect(self.show_patient_detail)

        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                alternate-background-color: #F8FAFC;
                border: 1px solid #E5EAF0;
                gridline-color: #EDF0F4;
                color: #344054;
                selection-background-color: #DCEBFF;
                selection-color: #172B4D;
            }

            QHeaderView::section {
                background-color: #F1F5F9;
                color: #344054;
                font-weight: bold;
                padding: 10px;
                border: none;
            }

            QTableWidget::item {
                padding: 8px;
            }
        """)

        main_layout.addWidget(self.table, 1)

        # KHU VỰC THAO TÁC
        action_layout = QHBoxLayout()

        self.detail_button = QPushButton("Xem chi tiết")
        self.detail_button.clicked.connect(self.show_patient_detail)

        action_layout.addWidget(self.detail_button)
        action_layout.addStretch()

        main_layout.addLayout(action_layout)

        self.status_label = QLabel(
            "Nhập mã bệnh nhân, họ tên, số điện thoại hoặc email để tìm kiếm."
        )
        self.status_label.setStyleSheet(
            "color: #718096; font-size: 12px;"
        )

        main_layout.addWidget(self.status_label)
        # Tự động tải toàn bộ hồ sơ bệnh nhân khi mở trang
        self.search_patients()

    def search_patients(self):
        if not self.patient_controller:
            self.status_label.setText(
                "Chưa kết nối PatientController."
            )
            return

        keyword = self.search_input.text().strip()

        result = self.patient_controller.search_patients(keyword)

        if not result.get("success"):
            self.patients = []
            self.render_patients([])
            self.status_label.setText(
                "Không thể tải danh sách bệnh nhân. Vui lòng thử lại."
            )
            return

        self.patients = result.get("data", [])
        self.render_patients(self.patients)

        self.status_label.setText(
            f"Tìm thấy {len(self.patients)} hồ sơ bệnh nhân."
        )


    def render_patients(self, patients):
        self.table.setRowCount(0)

        self.result_label.setText(
            f"Danh sách bệnh nhân ({len(patients)})"
        )

        for row, patient in enumerate(patients):
            self.table.insertRow(row)

            values = [
                patient.get("patient_code", ""),
                patient.get("full_name", ""),
                patient.get("date_of_birth", ""),
                patient.get("gender", ""),
                patient.get("phone_number", ""),
                patient.get("email", ""),
                patient.get("last_examination_date") or "Chưa khám",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value or ""))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )
                self.table.setItem(row, column, item)

    def get_selected_patient(self):
        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.information(
                self,
                "Thông báo",
                "Vui lòng chọn một bệnh nhân."
            )
            return None

        row = selected_rows[0].row()

        if row >= len(self.patients):
            return None

        return self.patients[row]


    def show_patient_detail(self):
        patient = self.get_selected_patient()

        if not patient:
            return

        dialog = PatientDetailDialog(patient, self)

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        updated_data = dialog.get_updated_data()

        result = self.patient_controller.update_patient(
            patient.get("patient_id"),
            updated_data
        )

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Cập nhật thất bại",
                "Cập nhật hồ sơ bệnh nhân không thành công. Vui lòng kiểm tra lại thông tin."
            )
            return

        QMessageBox.information(
            self,
            "Thành công",
            "Cập nhật thông tin bệnh nhân thành công."
        )

        # Xóa từ khóa để tải lại toàn bộ danh sách
        self.search_input.clear()
        self.search_patients()


    def open_create_patient_dialog(self):
        dialog = CreatePatientDialog(
            self.patient_controller,
            self
        )

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        patient_data = dialog.get_data()

        result = self.patient_controller.create_patient(
            patient_data
        )

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Không thể tạo hồ sơ",
                "Tạo hồ sơ bệnh nhân không thành công. Vui lòng kiểm tra lại thông tin."
            )
            return

        QMessageBox.information(
            self,
            "Thành công",
            "Tạo hồ sơ bệnh nhân thành công."
        )

        # Tải lại danh sách bằng số điện thoại vừa tạo.
        self.search_input.setText(
            patient_data["phone_number"]
        )

        self.search_patients()

    def reset_search(self):
        self.search_input.clear()
        self.search_patients()
