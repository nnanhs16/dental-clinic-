from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLineEdit, QTextEdit, QComboBox,
    QMessageBox, QFormLayout, QGroupBox)

class CustomerCarePage(QWidget):
    def __init__(self, customer_care_controller=None):
        super().__init__(); self.controller=customer_care_controller; self._build_ui()
    def _build_ui(self):
        root=QVBoxLayout(self)
        title=QLabel("Chăm sóc khách hàng"); title.setStyleSheet("font-size:22px;font-weight:700;color:#172B4D")
        root.addWidget(title)
        self.patient_id=QLineEdit(); self.patient_id.setPlaceholderText("Mã bệnh nhân (patient_id)")
        self.contact_type=QComboBox(); self.contact_type.addItems(["Điện thoại", "Email", "Trực tiếp", "Khác"])
        self.content=QTextEdit(); self.content.setPlaceholderText("Nội dung trao đổi / chăm sóc..."); self.content.setMaximumHeight(75)
        self.result=QLineEdit(); self.result.setPlaceholderText("Kết quả / phản hồi (không bắt buộc)")
        form=QFormLayout(); form.addRow("Mã bệnh nhân:",self.patient_id); form.addRow("Hình thức liên hệ:",self.contact_type); form.addRow("Nội dung:",self.content); form.addRow("Kết quả:",self.result)
        group=QGroupBox("Ghi nhận liên hệ"); group.setLayout(form); root.addWidget(group)
        bar=QHBoxLayout(); self.save_btn=QPushButton("Lưu lịch sử"); self.refresh_btn=QPushButton("Tải lịch sử"); self.reviews_btn=QPushButton("Xem đánh giá")
        self.save_btn.clicked.connect(self.save_log); self.refresh_btn.clicked.connect(self.load_data); self.reviews_btn.clicked.connect(self.load_reviews)
        bar.addWidget(self.save_btn); bar.addWidget(self.refresh_btn); bar.addWidget(self.reviews_btn); bar.addStretch(); root.addLayout(bar)
        self.table=QTableWidget(0,5); self.table.setHorizontalHeaderLabels(["ID", "Mã lịch", "Loại", "Nội dung", "Thời gian"]); self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); root.addWidget(self.table)
        self.message=QLabel(""); root.addWidget(self.message)
    def load_data(self):
        result=self.controller.get_contact_logs(self.patient_id.text().strip() or None)
        self._show_rows(result, "logs")
    def load_reviews(self):
        result=self.controller.get_reviews(); self._show_rows(result, "reviews")
    def _show_rows(self, response, kind):
        if not response.get("success"):
            self.message.setText(response.get("message","Không tải được dữ liệu.")); return
        rows=response.get("data") or []; self.table.setRowCount(0)
        for i,row in enumerate(rows):
            self.table.insertRow(i)
            if kind=="reviews":
                vals=[row.get("id"), "", f"Đánh giá: {row.get('rating','')}", row.get("comment", ""), row.get("created_at", "")]
            else:
                vals=[row.get("id"), row.get("appointment_id") or "", row.get("action", ""), row.get("details", ""), row.get("created_at", "")]
            for j,v in enumerate(vals): self.table.setItem(i,j,QTableWidgetItem(str(v or "")))
        self.message.setText(f"Đã tải {len(rows)} bản ghi.")
    def save_log(self):
        result=self.controller.create_contact_log(self.patient_id.text().strip(), self.contact_type.currentText(), self.content.toPlainText(), self.result.text())
        if result.get("success"):
            QMessageBox.information(self,"Thành công","Đã lưu lịch sử chăm sóc."); self.content.clear(); self.result.clear(); self.load_data()
        else: QMessageBox.warning(self,"Không thể lưu",result.get("message","Có lỗi xảy ra."))
