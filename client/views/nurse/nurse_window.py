from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QMainWindow,QWidget,QHBoxLayout,QVBoxLayout,QLabel,
    QPushButton,QFrame,QTableWidget,QTableWidgetItem,QHeaderView,QMessageBox,
    QDialog,QFormLayout,QComboBox,QLineEdit,QTextEdit,QDialogButtonBox)

STYLE = """
QMainWindow,QWidget{font-family:'Segoe UI';font-size:14px;color:#203047;background:#f4f7fb;}
QFrame#Sidebar{background:#15263e;} QLabel#Brand{font-size:22px;font-weight:700;color:white;padding:18px;}
QLabel#PageTitle{font-size:25px;font-weight:700;color:#172b4d;} QLabel#SubTitle{color:#718096;}
QFrame#Panel{background:white;border:1px solid #e2e8f0;border-radius:12px;}
QPushButton{background:#2764d8;color:white;border:0;border-radius:7px;padding:9px 14px;font-weight:600;}
QPushButton#Nav{text-align:left;padding:13px 16px;border:0;border-radius:8px;color:#dce6f4;background:transparent;font-weight:600;}
QPushButton#Nav:hover{background:#2b4566;color:white;}
QLineEdit,QComboBox,QTextEdit{background:white;border:1px solid #d6dfeb;border-radius:6px;padding:8px;}
QTableWidget{background:white;border:0;gridline-color:#edf1f6;selection-background-color:#dbeafe;selection-color:#17345b;}
QHeaderView::section{background:#f0f4f9;color:#52657e;padding:10px;border:0;font-weight:700;}
"""

class NurseWindow(QMainWindow):
    def __init__(self, controller, user_data=None, logout_callback=None):
        super().__init__()
        self.controller, self.user_data = controller, (user_data or {})
        self.logout_callback = logout_callback
        self.setWindowTitle("Dental Care | Y tá - MOD-04")
        self.resize(1250, 780); self.setMinimumSize(950, 620); self.setStyleSheet(STYLE)

        base=QWidget(); self.setCentralWidget(base); root=QHBoxLayout(base)
        root.setContentsMargins(0,0,0,0); root.setSpacing(0)
        side=QFrame(); side.setObjectName("Sidebar"); side.setFixedWidth(230)
        sl=QVBoxLayout(side); sl.setContentsMargins(12,15,12,15)
        brand=QLabel("DENTAL CARE\nCLINIC SYSTEM"); brand.setObjectName("Brand"); sl.addWidget(brand)
        actor=QLabel("Màn hình Y tá\nMOD-04"); actor.setStyleSheet("color:#c5d2e4;padding:12px;"); sl.addWidget(actor)
        sl.addStretch()
        name=self.user_data.get("full_name") or self.user_data.get("username") or "Y tá"
        user=QLabel(f"Đăng nhập: {name}\nVai trò: Y tá"); user.setStyleSheet("color:#c5d2e4;padding:12px;"); sl.addWidget(user)
        logout=QPushButton("Đăng xuất"); logout.setObjectName("Nav"); logout.clicked.connect(self.logout_requested); sl.addWidget(logout)
        root.addWidget(side)

        content=QWidget(); cv=QVBoxLayout(content); cv.setContentsMargins(28,24,28,24); cv.setSpacing(18)
        top=QHBoxLayout(); titlebox=QVBoxLayout()
        title=QLabel("Chuẩn bị khám"); title.setObjectName("PageTitle")
        sub=QLabel("Danh sách ca đã tiếp nhận / chờ chuẩn bị khám"); sub.setObjectName("SubTitle")
        titlebox.addWidget(title); titlebox.addWidget(sub); top.addLayout(titlebox); top.addStretch()
        refresh=QPushButton("↻ Làm mới"); refresh.clicked.connect(self.load_nurse_queue); top.addWidget(refresh); cv.addLayout(top)

        panel=QFrame(); panel.setObjectName("Panel"); pl=QVBoxLayout(panel); pl.setContentsMargins(18,16,18,16)
        self.table=QTableWidget(0,7)
        self.table.setHorizontalHeaderLabels(["Mã ca","Bệnh nhân","Dịch vụ","Giờ khám","Bác sĩ","Trạng thái chuẩn bị","Ghi chú ban đầu"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False); self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QTableWidget.SelectRows); self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        pl.addWidget(self.table,1)
        buttons=QHBoxLayout(); buttons.addStretch()
        save=QPushButton("Ghi nhận thông tin ban đầu"); save.clicked.connect(self.save_intake_dialog)
        buttons.addWidget(save); pl.addLayout(buttons); cv.addWidget(panel,1); root.addWidget(content,1)
        self.load_nurse_queue()

    def notify(self, result):
        if not result.get("success"):
            QMessageBox.warning(self,"Không thực hiện được",result.get("message","Có lỗi")); return False
        return True

    def load_nurse_queue(self):
        result=self.controller.nurse_queue()
        if not self.notify(result): return
        fields=["appointment_code","patient_name","service_name","appointment_datetime","doctor_name","preparation_status","initial_note"]
        self.table.setRowCount(0)
        for data in result.get("data",[]) or []:
            row=self.table.rowCount(); self.table.insertRow(row)
            for col,key in enumerate(fields):
                val=data.get(key,""); item=QTableWidgetItem(str(val if val is not None else ""))
                item.setData(Qt.UserRole,data); self.table.setItem(row,col,item)

    def save_intake_dialog(self):
        row=self.table.currentRow()
        if row<0:
            QMessageBox.information(self,"Chọn ca khám","Chọn ca khám trong danh sách trước."); return
        item=self.table.item(row,0); data=item.data(Qt.UserRole) if item else None
        if not data: return
        dlg=QDialog(self); dlg.setWindowTitle("Ghi nhận thông tin ban đầu"); form=QFormLayout(dlg)
        status=QComboBox(); status.addItems(["NOT_STARTED","PREPARING","READY"])
        temp=QLineEdit(); temp.setPlaceholderText("Ví dụ: 36.8 (không bắt buộc)")
        bp=QLineEdit(); bp.setPlaceholderText("Ví dụ: 120/80 (không bắt buộc)")
        note=QTextEdit(); note.setPlaceholderText("Triệu chứng người bệnh cung cấp, lưu ý hỗ trợ..."); note.setMinimumHeight(120)
        form.addRow("Trạng thái chuẩn bị",status); form.addRow("Nhiệt độ (°C)",temp)
        form.addRow("Huyết áp",bp); form.addRow("Thông tin ban đầu *",note)
        bb=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel)
        bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject); form.addRow(bb)
        if dlg.exec()!=QDialog.Accepted: return
        initial=note.toPlainText().strip()
        if not initial:
            QMessageBox.warning(self,"Thiếu thông tin","Thông tin ban đầu bắt buộc theo kiểm tra của server."); return
        payload={"preparation_status":status.currentText(),"temperature":temp.text().strip(),
                 "blood_pressure":bp.text().strip(),"initial_note":initial}
        result=self.controller.save_intake(data["appointment_id"],payload)
        if self.notify(result): self.load_nurse_queue()

    def logout_requested(self):
        if QMessageBox.question(self,"Đăng xuất","Bạn muốn đăng xuất?")==QMessageBox.Yes:
            if self.logout_callback: self.logout_callback()
            self.close()
