"""Giao diện PySide6 cho lễ tân và y tá. View không truy cập DB/Socket trực tiếp."""
from PySide6.QtCore import Qt, QDate, QDateTime
from PySide6.QtWidgets import (QMainWindow,QWidget,QHBoxLayout,QVBoxLayout,QLabel,QPushButton,QStackedWidget,
    QFrame,QLineEdit,QTableWidget,QTableWidgetItem,QHeaderView,QMessageBox,QFormLayout,QDialog,QDialogButtonBox,
    QComboBox,QDateEdit,QDateTimeEdit,QTextEdit,QDoubleSpinBox)

STYLE="""
QMainWindow,QWidget {font-family:'Segoe UI';font-size:14px;color:#203047;background:#f4f7fb;}
QFrame#Sidebar {background:#15263e;}
QLabel#Brand {font-size:22px;font-weight:700;color:#ffffff;padding:18px;}
QPushButton#Nav {text-align:left;padding:13px 16px;border:0;border-radius:8px;color:#dce6f4;background:transparent;font-weight:600;}
QPushButton#Nav:hover,QPushButton#Nav:checked {background:#2b4566;color:white;}
QLabel#PageTitle {font-size:25px;font-weight:700;color:#172b4d;}
QLabel#SubTitle {color:#718096;}
QFrame#Panel {background:white;border:1px solid #e2e8f0;border-radius:12px;}
QPushButton {background:#2764d8;color:white;border:0;border-radius:7px;padding:9px 14px;font-weight:600;}
QPushButton:hover {background:#1e50b0;}
QPushButton#Secondary {background:#e9eff8;color:#24405f;}
QLineEdit,QComboBox,QDateEdit,QDateTimeEdit,QTextEdit {background:white;border:1px solid #d6dfeb;border-radius:6px;padding:8px;}
QTableWidget {background:white;border:0;gridline-color:#edf1f6;selection-background-color:#dbeafe;selection-color:#17345b;}
QHeaderView::section {background:#f0f4f9;color:#52657e;padding:10px;border:0;font-weight:700;}
"""
class ReceptionWindow(QMainWindow):
    def __init__(self, controller, user_data=None, logout_callback=None):
        super().__init__(); self.controller=controller; self.user_data=user_data or {}; self.logout_callback=logout_callback; self.selected_appointment=None
        self.setWindowTitle("Dental Care | Lễ tân & Y tá"); self.resize(1320,820); self.setMinimumSize(1100,700); self.setStyleSheet(STYLE)
        base=QWidget(); self.setCentralWidget(base); root=QHBoxLayout(base); root.setContentsMargins(0,0,0,0); root.setSpacing(0)
        side=QFrame(); side.setObjectName("Sidebar"); side.setFixedWidth(230); sl=QVBoxLayout(side); sl.setContentsMargins(12,15,12,15)
        brand=QLabel("DENTAL CARE\n<small>CLINIC SYSTEM</small>"); brand.setObjectName("Brand"); sl.addWidget(brand)
        self.stack=QStackedWidget(); self.nav=[]
        for idx,(key,label) in enumerate([("dashboard","Tổng quan"),("patients","Hồ sơ bệnh nhân"),("appointments","Lịch hẹn & tiếp đón"),("nurse","Màn hình y tá")]):
            b=QPushButton(label); b.setObjectName("Nav"); b.setCheckable(True); b.clicked.connect(lambda checked=False,i=idx:self.navigate(i)); sl.addWidget(b); self.nav.append(b)
        sl.addStretch(); user=QLabel(f"Đăng nhập: {self.user_data.get('full_name') or self.user_data.get('username','Nhân viên')}\nLễ tân / Y tá"); user.setStyleSheet("color:#c5d2e4;padding:12px;"); sl.addWidget(user)
        logout=QPushButton("Đăng xuất"); logout.setObjectName("Nav"); logout.clicked.connect(self.logout_requested); sl.addWidget(logout)
        root.addWidget(side)
        content=QWidget(); cv=QVBoxLayout(content); cv.setContentsMargins(28,24,28,24); cv.setSpacing(18)
        top=QHBoxLayout(); titlebox=QVBoxLayout(); self.title=QLabel("Tổng quan tiếp nhận"); self.title.setObjectName("PageTitle"); subtitle=QLabel("Quản lý bệnh nhân, lịch hẹn và chuẩn bị khám"); subtitle.setObjectName("SubTitle"); titlebox.addWidget(self.title); titlebox.addWidget(subtitle); top.addLayout(titlebox); top.addStretch(); self.refresh_btn=QPushButton("↻ Làm mới"); self.refresh_btn.clicked.connect(self.refresh_current); top.addWidget(self.refresh_btn); cv.addLayout(top)
        self.pages=[self._dashboard(),self._patients(),self._appointments(),self._nurse()]
        for page in self.pages:self.stack.addWidget(page)
        cv.addWidget(self.stack); root.addWidget(content,1); self.navigate(0); self.refresh_current()
    def panel(self):
        f=QFrame(); f.setObjectName("Panel"); l=QVBoxLayout(f); l.setContentsMargins(18,16,18,16); l.setSpacing(12); return f,l
    def table(self,headers):
        t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers); t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); t.verticalHeader().setVisible(False); t.setAlternatingRowColors(True); t.setSelectionBehavior(QTableWidget.SelectRows); t.setEditTriggers(QTableWidget.NoEditTriggers); return t
    def _dashboard(self):
        w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(0,0,0,0); cards=QHBoxLayout(); self.metric_labels=[]
        for name in ["Lịch hôm nay","Chờ tiếp nhận","Đã tiếp nhận","Ca y tá chờ"]:
            f,fl=self.panel(); n=QLabel("0"); n.setStyleSheet("font-size:30px;font-weight:700;color:#2764d8;"); lab=QLabel(name); lab.setStyleSheet("color:#6b7d93;"); fl.addWidget(n);fl.addWidget(lab);cards.addWidget(f);self.metric_labels.append(n)
        l.addLayout(cards); f,fl=self.panel(); fl.addWidget(QLabel("Lịch khám sắp tới")); self.dash_table=self.table(["Mã ca","Bệnh nhân","Dịch vụ","Giờ khám","Bác sĩ","Trạng thái"]); fl.addWidget(self.dash_table);l.addWidget(f,1);return w
    def _patients(self):
        w=QWidget(); l=QVBoxLayout(w); l.setContentsMargins(0,0,0,0); f,fl=self.panel(); bar=QHBoxLayout(); self.patient_search=QLineEdit();self.patient_search.setPlaceholderText("Tìm mã hồ sơ, họ tên hoặc số điện thoại..."); btn=QPushButton("Tìm kiếm");btn.clicked.connect(self.load_patients);self.patient_search.returnPressed.connect(self.load_patients);bar.addWidget(self.patient_search,1);bar.addWidget(btn);fl.addLayout(bar)
        self.patient_table=self.table(["ID","Mã hồ sơ","Họ tên","Điện thoại","Email","Ngày sinh","Giới tính","Địa chỉ"]);fl.addWidget(self.patient_table); actions=QHBoxLayout(); add=QPushButton("+ Tạo hồ sơ bệnh nhân");add.clicked.connect(self.create_patient);edit=QPushButton("Sửa thông tin hành chính");edit.setObjectName("Secondary");edit.clicked.connect(self.edit_patient);actions.addWidget(add);actions.addStretch();actions.addWidget(edit);fl.addLayout(actions);l.addWidget(f,1);return w
    def _appointments(self):
        w=QWidget();l=QVBoxLayout(w);l.setContentsMargins(0,0,0,0);f,fl=self.panel();filters=QHBoxLayout();self.appt_date=QDateEdit(QDate.currentDate());self.appt_date.setCalendarPopup(True);self.appt_date.setDisplayFormat("yyyy-MM-dd");self.appt_status=QComboBox();self.appt_status.addItems(["Tất cả","PENDING","CONFIRMED","WAITING","CHECKED_IN","IN_PROGRESS","COMPLETED","CANCELLED","NO_SHOW"]);search=QPushButton("Lọc lịch");search.clicked.connect(self.load_appointments);filters.addWidget(QLabel("Ngày"));filters.addWidget(self.appt_date);filters.addWidget(QLabel("Trạng thái"));filters.addWidget(self.appt_status);filters.addWidget(search);filters.addStretch();fl.addLayout(filters)
        self.appt_table=self.table(["ID","Mã ca","Bệnh nhân","SĐT","Dịch vụ","Ngày giờ","Bác sĩ","Trạng thái"]);fl.addWidget(self.appt_table);buttons=QHBoxLayout();create=QPushButton("+ Tạo lịch hẹn");create.clicked.connect(self.create_appointment);confirm=QPushButton("Xác nhận lịch");confirm.setObjectName("Secondary");confirm.clicked.connect(lambda:self.set_appt_status("CONFIRMED"));check=QPushButton("Tiếp nhận / Chờ khám");check.clicked.connect(lambda:self.set_appt_status("WAITING"));noshow=QPushButton("Đánh dấu vắng");noshow.setObjectName("Secondary");noshow.clicked.connect(lambda:self.set_appt_status("NO_SHOW"));edit=QPushButton("Điều chỉnh lịch");edit.setObjectName("Secondary");edit.clicked.connect(self.edit_appointment);buttons.addWidget(create);buttons.addWidget(edit);buttons.addStretch();buttons.addWidget(confirm);buttons.addWidget(check);buttons.addWidget(noshow);fl.addLayout(buttons);l.addWidget(f,1);return w
    def _nurse(self):
        w=QWidget();l=QVBoxLayout(w);l.setContentsMargins(0,0,0,0);f,fl=self.panel();fl.addWidget(QLabel("Danh sách ca đã tiếp nhận / chờ chuẩn bị khám"));self.nurse_table=self.table(["Appointment ID","Bệnh nhân","Dịch vụ","Giờ khám","Bác sĩ","Trạng thái chuẩn bị","Ghi chú ban đầu"]);fl.addWidget(self.nurse_table);btns=QHBoxLayout();btn=QPushButton("Ghi nhận thông tin ban đầu");btn.clicked.connect(self.save_intake_dialog);btns.addStretch();btns.addWidget(btn);fl.addLayout(btns);l.addWidget(f,1);return w
    def navigate(self,index):
        self.stack.setCurrentIndex(index);self.nav[index].setChecked(True)
        for i,b in enumerate(self.nav):b.setChecked(i==index)
        self.title.setText(["Tổng quan tiếp nhận","Hồ sơ bệnh nhân","Lịch hẹn & tiếp đón","Chuẩn bị khám - Y tá"][index]);self.refresh_current()
    def refresh_current(self):
        idx=self.stack.currentIndex()
        if idx==0:self.load_dashboard()
        elif idx==1:self.load_patients()
        elif idx==2:self.load_appointments()
        else:self.load_nurse_queue()
    def notify(self,r):
        if not r.get("success"):QMessageBox.warning(self,"Không thực hiện được",r.get("message","Có lỗi"));return False
        return True
    def set_rows(self,table,rows,fields):
        table.setRowCount(0)
        for rowdata in rows or []:
            r=table.rowCount();table.insertRow(r)
            for c,key in enumerate(fields):
                val=rowdata.get(key,"");item=QTableWidgetItem(str(val if val is not None else ""));item.setData(Qt.UserRole,rowdata);table.setItem(r,c,item)
    def load_dashboard(self):
        r=self.controller.dashboard()
        if not self.notify(r):return
        d=r.get("data") or {};metrics=d.get("metrics",[])
        for i,v in enumerate(metrics):self.metric_labels[i].setText(str(v))
        self.set_rows(self.dash_table,d.get("upcoming",[]),["appointment_id","patient_name","service_name","appointment_datetime","doctor_name","status"])
    def load_patients(self):
        r=self.controller.search_patients(self.patient_search.text())
        if self.notify(r):self.set_rows(self.patient_table,r.get("data",[]),["id","patient_code","full_name","phone_number","email","date_of_birth","gender","address"])
    def selected_data(self,table):
        row=table.currentRow()
        if row<0:return None
        item=table.item(row,0);return item.data(Qt.UserRole) if item else None
    def create_patient(self):
        dlg=QDialog(self);dlg.setWindowTitle("Tạo hồ sơ bệnh nhân tại quầy");form=QFormLayout(dlg);name=QLineEdit();phone=QLineEdit();email=QLineEdit();address=QLineEdit();occupation=QLineEdit();dob=QDateEdit(QDate.currentDate().addYears(-20));dob.setCalendarPopup(True);dob.setDisplayFormat("yyyy-MM-dd");gender=QComboBox();gender.addItems(["OTHER","FEMALE","MALE"]);form.addRow("Họ tên *",name);form.addRow("Điện thoại",phone);form.addRow("Email",email);form.addRow("Ngày sinh",dob);form.addRow("Giới tính",gender);form.addRow("Địa chỉ",address);form.addRow("Nghề nghiệp",occupation);bb=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel);bb.accepted.connect(dlg.accept);bb.rejected.connect(dlg.reject);form.addRow(bb)
        if dlg.exec()!=QDialog.Accepted:return
        data={"full_name":name.text().strip(),"phone_number":phone.text().strip(),"email":email.text().strip(),"date_of_birth":dob.date().toString("yyyy-MM-dd"),"gender":gender.currentText(),"address":address.text().strip(),"occupation":occupation.text().strip()};r=self.controller.create_patient(data)
        if not self.notify(r):return
        info=r.get("data") or {};QMessageBox.information(self,"Tạo hồ sơ thành công",f"Mã hồ sơ: {info.get('patient_code')}\nTên đăng nhập: {info.get('username')}\nMật khẩu tạm: {info.get('temporary_password')}\n\nHãy cấp mật khẩu tạm cho bệnh nhân và yêu cầu đổi mật khẩu khi có chức năng đổi mật khẩu.");self.load_patients()
    def edit_patient(self):
        d=self.selected_data(self.patient_table)
        if not d:QMessageBox.information(self,"Chọn bệnh nhân","Chọn một bệnh nhân trong bảng trước.");return
        dlg=QDialog(self);dlg.setWindowTitle("Cập nhật thông tin hành chính");form=QFormLayout(dlg);name=QLineEdit(str(d.get("full_name") or ""));phone=QLineEdit(str(d.get("phone_number") or ""));email=QLineEdit(str(d.get("email") or ""));address=QLineEdit(str(d.get("address") or ""));occupation=QLineEdit(str(d.get("occupation") or ""));form.addRow("Họ tên",name);form.addRow("Điện thoại",phone);form.addRow("Email",email);form.addRow("Địa chỉ",address);form.addRow("Nghề nghiệp",occupation);buttons=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel);buttons.accepted.connect(dlg.accept);buttons.rejected.connect(dlg.reject);form.addRow(buttons)
        if dlg.exec()!=QDialog.Accepted:return
        r=self.controller.update_patient(d["id"],{"full_name":name.text().strip(),"phone_number":phone.text().strip(),"email":email.text().strip(),"address":address.text().strip(),"occupation":occupation.text().strip()})
        if self.notify(r):self.load_patients()
    def load_appointments(self):
        status=self.appt_status.currentText();status="" if status=="Tất cả" else status
        r=self.controller.appointments(self.appt_date.date().toString("yyyy-MM-dd"),self.appt_date.date().addDays(1).toString("yyyy-MM-dd"),status)
        if self.notify(r):self.set_rows(self.appt_table,r.get("data",[]),["id","appointment_code","patient_name","phone_number","service_name","appointment_datetime","doctor_name","status"])
    def create_appointment(self):
        dlg=QDialog(self);dlg.setWindowTitle("Tạo lịch hẹn");form=QFormLayout(dlg);patient=QComboBox();doctor=QComboBox();service=QComboBox()
        patient_result=self.controller.search_patients("");doctor_result=self.controller.doctors();service_result=self.controller.services()
        for row in (patient_result.get("data") or []) if patient_result.get("success") else []:patient.addItem(f"{row.get('patient_code')} - {row.get('full_name')} ({row.get('phone_number') or 'không SĐT'})",row.get("id"))
        for row in (doctor_result.get("data") or []) if doctor_result.get("success") else []:doctor.addItem(f"{row.get('full_name')} · ID {row.get('id')}",row.get("id"))
        for row in (service_result.get("data") or []) if service_result.get("success") else []:service.addItem(str(row.get("name")),row.get("name"))
        dt=QDateTimeEdit(QDateTime.currentDateTime().addDays(1));dt.setCalendarPopup(True);dt.setDisplayFormat("yyyy-MM-dd HH:mm");reason=QLineEdit();reason.setPlaceholderText("Lý do khám");form.addRow("Bệnh nhân",patient);form.addRow("Bác sĩ",doctor);form.addRow("Dịch vụ",service);form.addRow("Ngày giờ",dt);form.addRow("Lý do",reason);bb=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel);bb.accepted.connect(dlg.accept);bb.rejected.connect(dlg.reject);form.addRow(bb)
        if dlg.exec()!=QDialog.Accepted:return
        data={"patient_id":patient.currentData(),"doctor_id":doctor.currentData(),"service_name":service.currentData() or service.currentText().strip(),"appointment_datetime":dt.dateTime().toString("yyyy-MM-dd HH:mm:ss"),"reason":reason.text().strip()};r=self.controller.create_appointment(data)
        if self.notify(r):self.load_appointments()
    def edit_appointment(self):
        d=self.selected_data(self.appt_table)
        if not d:QMessageBox.information(self,"Chọn lịch hẹn","Chọn lịch hẹn trong bảng trước.");return
        dlg=QDialog(self);dlg.setWindowTitle("Điều chỉnh lịch hẹn");form=QFormLayout(dlg);dt=QDateTimeEdit(QDateTime.fromString(str(d.get("appointment_datetime") or "")[:19].replace("T"," "),"yyyy-MM-dd HH:mm:ss"));dt.setCalendarPopup(True);dt.setDisplayFormat("yyyy-MM-dd HH:mm");doctor=QComboBox();service=QLineEdit(str(d.get("service_name") or ""));reason=QLineEdit(str(d.get("reason") or ""))
        dr=self.controller.doctors()
        for row in (dr.get("data") or []) if dr.get("success") else []:doctor.addItem(f"{row.get('full_name')} · ID {row.get('id')}",row.get("id"))
        current=doctor.findData(d.get("doctor_id"));doctor.setCurrentIndex(current if current>=0 else 0)
        form.addRow("Ngày giờ",dt);form.addRow("Bác sĩ",doctor);form.addRow("Dịch vụ",service);form.addRow("Lý do",reason);bb=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel);bb.accepted.connect(dlg.accept);bb.rejected.connect(dlg.reject);form.addRow(bb)
        if dlg.exec()!=QDialog.Accepted:return
        payload={"appointment_datetime":dt.dateTime().toString("yyyy-MM-dd HH:mm:ss"),"doctor_id":doctor.currentData(),"service_name":service.text().strip(),"reason":reason.text().strip()};r=self.controller.update_appointment(d["id"],payload)
        if self.notify(r):self.load_appointments()
    def set_appt_status(self,status):
        d=self.selected_data(self.appt_table)
        if not d:QMessageBox.information(self,"Chọn lịch hẹn","Chọn lịch hẹn trong bảng trước.");return
        r=self.controller.checkin(d["id"],status)
        if self.notify(r):self.load_appointments()
    def load_nurse_queue(self):
        r=self.controller.nurse_queue()
        if self.notify(r):self.set_rows(self.nurse_table,r.get("data",[]),["appointment_id","patient_name","service_name","appointment_datetime","doctor_name","preparation_status","initial_note"])
    def save_intake_dialog(self):
        d=self.selected_data(self.nurse_table)
        if not d:QMessageBox.information(self,"Chọn ca khám","Chọn ca khám trong danh sách trước.");return
        dlg=QDialog(self);dlg.setWindowTitle("Ghi nhận thông tin ban đầu");form=QFormLayout(dlg);status=QComboBox();status.addItems(["NOT_STARTED","PREPARING","READY"]);note=QTextEdit();note.setPlaceholderText("Ghi nhận ban đầu: triệu chứng người bệnh cung cấp, lưu ý hỗ trợ...");note.setMinimumHeight(130);temp=QLineEdit();temp.setPlaceholderText("Ví dụ: 36.8");bp=QLineEdit();bp.setPlaceholderText("Ví dụ: 120/80");form.addRow("Chuẩn bị",status);form.addRow("Nhiệt độ (°C)",temp);form.addRow("Huyết áp",bp);form.addRow("Thông tin ban đầu",note);bb=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel);bb.accepted.connect(dlg.accept);bb.rejected.connect(dlg.reject);form.addRow(bb)
        if dlg.exec()!=QDialog.Accepted:return
        payload={"preparation_status":status.currentText(),"temperature":temp.text().strip(),"blood_pressure":bp.text().strip(),"initial_note":note.toPlainText().strip()};r=self.controller.save_intake(d["appointment_id"],payload)
        if self.notify(r):self.load_nurse_queue()
    def logout_requested(self):
        if QMessageBox.question(self,"Đăng xuất","Bạn muốn đăng xuất?")==QMessageBox.Yes:
            if self.logout_callback:self.logout_callback()
            self.close()
