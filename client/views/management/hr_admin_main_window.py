"""Giao diện riêng MOD-09 Hành chính - Nhân sự (Socket TCP, dùng ManagementController)."""
import base64, json, os
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QMainWindow,QWidget,QHBoxLayout,QVBoxLayout,QLabel,QPushButton,
    QStackedWidget,QTableWidget,QTableWidgetItem,QLineEdit,QComboBox,QMessageBox,QDialog,
    QFormLayout,QDialogButtonBox,QTextEdit,QFileDialog,QDateEdit)
from PySide6.QtCore import QDate
from client.views.management.ui_helpers import make_button, populate_table, style_table

class _Page(QWidget):
    def __init__(self,title,desc=''):
        super().__init__(); l=QVBoxLayout(self); l.setContentsMargins(24,20,24,18); l.setSpacing(12)
        h=QLabel(title); h.setStyleSheet('font-size:22px;font-weight:700;color:#172B4D'); l.addWidget(h)
        if desc:
            d=QLabel(desc); d.setWordWrap(True); d.setStyleSheet('color:#64748B'); l.addWidget(d)
        self.body=QVBoxLayout(); l.addLayout(self.body,1)
    def notify(self,res,title='Thông báo'):
        if res.get('success'): QMessageBox.information(self,title,res.get('message','Thành công'))
        else: QMessageBox.warning(self,title,res.get('message','Thao tác thất bại'))

class ProfilePage(_Page):
    def __init__(self,c,user):
        super().__init__('H1 · Thông tin cá nhân','Xem và cập nhật thông tin hồ sơ của tài khoản đang đăng nhập.'); self.c=c; self.user=user; self.emp=None
        self.form=QFormLayout(); self.name=QLineEdit(); self.phone=QLineEdit(); self.email=QLineEdit(); self.address=QTextEdit(); self.address.setMaximumHeight(75)
        self.code=QLineEdit(); self.department=QLineEdit(); self.position=QLineEdit(); self.contract=QLineEdit(); self.status=QLineEdit()
        for w in (self.code,self.department,self.position,self.contract,self.status): w.setReadOnly(True)
        for label,w in [('Mã nhân viên (không chỉnh sửa)',self.code),('Phòng ban (không chỉnh sửa)',self.department),('Chức vụ (không chỉnh sửa)',self.position),('Loại hợp đồng (không chỉnh sửa)',self.contract),('Trạng thái (không chỉnh sửa)',self.status),('Họ và tên',self.name),('Số điện thoại',self.phone),('Email',self.email),('Địa chỉ',self.address)]: self.form.addRow(label,w)
        self.body.addLayout(self.form); b=make_button('Lưu thông tin cá nhân','primary'); b.clicked.connect(self.save); self.body.addWidget(b); self.body.addStretch(); self.load_data()
    def load_data(self):
        r=self.c.get_employees(); rows=r.get('data') or []; self.emp=next((x for x in rows if int(x.get('user_id') or 0)==int(self.user.get('id') or 0)),None)
        if not self.emp: QMessageBox.warning(self,'Thông tin cá nhân','Chưa tìm thấy hồ sơ nhân viên liên kết với tài khoản. Hãy kiểm tra bảng employees.'); return
        self.code.setText(self.emp.get('employee_code') or ''); self.department.setText(self.emp.get('department') or ''); self.position.setText(self.emp.get('position_title') or ''); self.contract.setText(self.emp.get('employment_type') or ''); self.status.setText(self.emp.get('contract_status') or '')
        self.name.setText(self.emp.get('full_name') or ''); self.phone.setText(self.emp.get('phone_number') or ''); self.email.setText(self.emp.get('email') or ''); self.address.setPlainText(self.emp.get('address') or '')
    def save(self):
        if not self.emp: return
        data={k:self.emp.get(k) for k in ('employee_id','role','department','position_title','employment_type','contract_status','hire_date','base_salary')}
        data.update({'employee_id':self.emp['id'],'full_name':self.name.text().strip(),'phone_number':self.phone.text().strip(),'email':self.email.text().strip(),'address':self.address.toPlainText().strip()})
        self.notify(self.c.update_employee(data),'Cập nhật hồ sơ'); self.load_data()

class EmployeesPage(_Page):
    def __init__(self,c):
        super().__init__('H2 · Hồ sơ nhân sự','Tra cứu hồ sơ nhân viên theo phạm vi quyền được cấp.'); self.c=c
        bar=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText('Tìm mã nhân viên, họ tên, tài khoản...'); b=make_button('Tìm kiếm','secondary'); b.clicked.connect(self.load_data); bar.addWidget(self.search,1); bar.addWidget(b); self.body.addLayout(bar)
        self.table=QTableWidget(); style_table(self.table,['Mã NV','Họ tên','Phòng ban','Chức vụ','Loại HĐ','Trạng thái','Điện thoại','Email']); self.table.cellDoubleClicked.connect(self.show_detail); self.body.addWidget(self.table); self.load_data()
    def load_data(self):
        r=self.c.get_employees({'search':self.search.text().strip()}); rows=r.get('data') or []; self.rows=rows
        populate_table(self.table,[[x.get('employee_code'),x.get('full_name'),x.get('department'),x.get('position_title'),x.get('employment_type'),x.get('contract_status'),x.get('phone_number'),x.get('email')] for x in rows])
    def show_detail(self, row, column):
        if row < 0 or row >= len(self.rows): return
        x=self.rows[row]
        dlg=QDialog(self); dlg.setWindowTitle('Hồ sơ nhân viên · Chỉ xem'); dlg.resize(520,420)
        form=QFormLayout(dlg)
        fields=[('Mã nhân viên','employee_code'),('Họ và tên','full_name'),('Phòng ban','department'),('Chức vụ','position_title'),('Loại hợp đồng','employment_type'),('Trạng thái hợp đồng','contract_status'),('Ngày vào làm','hire_date'),('Số điện thoại','phone_number'),('Email','email')]
        for label,key in fields:
            value=QLineEdit(str(x.get(key) or '')); value.setReadOnly(True); form.addRow(label,value)
        buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Close); buttons.rejected.connect(dlg.reject); buttons.accepted.connect(dlg.accept); form.addRow(buttons); dlg.exec()

class SchedulePage(_Page):
    def __init__(self,c,user=None):
        super().__init__('H3 · Lịch làm việc & ngày nghỉ','Mặc định hiển thị lịch của bản thân. Có thể chọn nhân viên khác để xem lịch ở chế độ chỉ đọc.'); self.c=c; self.user=user or {}; self.employee_rows=[]
        bar=QHBoxLayout(); self.employee=QComboBox(); self.date=QDateEdit(); self.date.setCalendarPopup(True); self.date.setDisplayFormat('yyyy-MM-dd'); self.date.setDate(QDate.currentDate()); b=make_button('Xem lịch','secondary'); b.clicked.connect(self.load_data); allb=make_button('Tất cả ngày','secondary'); allb.clicked.connect(lambda:self.load_all_dates()); bar.addWidget(QLabel('Nhân viên:')); bar.addWidget(self.employee,1); bar.addWidget(QLabel('Ngày:')); bar.addWidget(self.date); bar.addWidget(b); bar.addWidget(allb); self.body.addLayout(bar)
        self.table=QTableWidget(); style_table(self.table,['Ngày','Mã NV','Nhân viên','Phòng ban','Ca','Bắt đầu','Kết thúc','Khu vực','Trạng thái','Ghi chú']); self.body.addWidget(self.table)
        self.load_employees(); self.load_data()
    def load_employees(self):
        r=self.c.get_employees(); self.employee_rows=r.get('data') or []; self.employee.clear()
        own_user_id=int(self.user.get('id') or 0); own=None
        for x in self.employee_rows:
            if int(x.get('user_id') or 0)==own_user_id: own=x; break
        if own:
            self.employee.addItem(f"{own.get('employee_code')} · {own.get('full_name')} (Tôi)",own.get('id'))
        for x in self.employee_rows:
            if own and x.get('id')==own.get('id'): continue
            self.employee.addItem(f"{x.get('employee_code')} · {x.get('full_name')}",x.get('id'))
    def load_all_dates(self):
        self.load_data(all_dates=True)
    def load_data(self, all_dates=False):
        filters={'employee_id':self.employee.currentData()}
        if not all_dates: filters['work_date']=self.date.date().toString('yyyy-MM-dd')
        r=self.c.get_work_schedules(filters); rows=r.get('data') or []
        populate_table(self.table,[[x.get('work_date'),x.get('employee_code'),x.get('employee_name'),x.get('department'),x.get('shift_name'),x.get('start_time'),x.get('end_time'),x.get('room_or_area'),x.get('status'),x.get('note')] for x in rows])

class TasksPage(_Page):
    def __init__(self,c):
        super().__init__('H4 · Thông báo & công việc','Theo dõi thông báo nội bộ và danh sách công việc được giao; cập nhật trạng thái công việc.'); self.c=c
        bar=QHBoxLayout(); self.filter=QComboBox(); self.filter.addItem('Tất cả trạng thái','');
        for v,t in [('PENDING','Chờ xử lý'),('IN_PROGRESS','Đang thực hiện'),('COMPLETED','Hoàn thành')]: self.filter.addItem(t,v)
        b=make_button('Làm mới','secondary'); b.clicked.connect(self.load_data); u=make_button('Cập nhật trạng thái','primary'); u.clicked.connect(self.update_status); bar.addWidget(self.filter); bar.addWidget(b); bar.addWidget(u); bar.addStretch(); self.body.addLayout(bar)
        self.table=QTableWidget(); style_table(self.table,['ID','Công việc','Người giao','Người nhận','Ưu tiên','Hạn hoàn thành','Trạng thái','Mô tả']); self.body.addWidget(self.table)
        self.ann=QTableWidget(); style_table(self.ann,['Thông báo','Phân loại','Đối tượng','Ngày đăng','Nội dung']); self.body.addWidget(QLabel('Thông báo nội bộ')); self.body.addWidget(self.ann); self.load_data()
    def load_data(self):
        r=self.c.get_tasks({'status':self.filter.currentData() or ''}); self.tasks=r.get('data') or []; populate_table(self.table,[[x.get('id'),x.get('title'),x.get('creator_username'),x.get('assignee_name'),x.get('priority'),x.get('due_date'),x.get('status'),x.get('description')] for x in self.tasks])
        a=self.c.get_announcements({'status':'PUBLISHED'}); rows=a.get('data') or []; populate_table(self.ann,[[x.get('title'),x.get('category'),x.get('target_role'),x.get('created_at'),x.get('content')] for x in rows])
    def update_status(self):
        row=self.table.currentRow()
        if row<0 or row>=len(self.tasks): QMessageBox.information(self,'Công việc','Chọn công việc cần cập nhật.'); return
        x=self.tasks[row]; dlg=QDialog(self); dlg.setWindowTitle('Cập nhật trạng thái công việc'); lay=QVBoxLayout(dlg); combo=QComboBox()
        for v,t in [('PENDING','Chờ xử lý'),('IN_PROGRESS','Đang thực hiện'),('COMPLETED','Hoàn thành')]: combo.addItem(t,v)
        idx=combo.findData(x.get('status')); combo.setCurrentIndex(max(idx,0)); lay.addWidget(combo); buttons=QDialogButtonBox(QDialogButtonBox.StandardButton.Save|QDialogButtonBox.StandardButton.Cancel); buttons.accepted.connect(dlg.accept); buttons.rejected.connect(dlg.reject); lay.addWidget(buttons)
        if dlg.exec()==QDialog.DialogCode.Accepted:
            data=dict(x); data['task_id']=x.get('id'); data['status']=combo.currentData(); self.notify(self.c.update_task(data),'Cập nhật công việc'); self.load_data()

class DocumentsPage(_Page):
    PREFIX='MOD09_FILE::'
    def __init__(self,c):
        super().__init__('H5 · Tài liệu hành chính','Tải lên, lưu trữ, xem và tải về tài liệu. Tệp được mã hóa Base64 và lưu trong trường content của administrative_records qua Socket TCP.'); self.c=c
        bar=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText('Tìm tên tài liệu...'); s=make_button('Tìm','secondary'); s.clicked.connect(self.load_data); up=make_button('Tải tài liệu lên','primary'); up.clicked.connect(self.upload); down=make_button('Tải xuống','secondary'); down.clicked.connect(self.download); view=make_button('Xem nội dung','secondary'); view.clicked.connect(self.view); bar.addWidget(self.search,1); bar.addWidget(s); bar.addWidget(up); bar.addWidget(view); bar.addWidget(down); self.body.addLayout(bar)
        self.table=QTableWidget(); style_table(self.table,['Mã hồ sơ','Tên tài liệu','Loại','Ngày hiệu lực','Ngày tải lên']); self.body.addWidget(self.table); self.load_data()
    def load_data(self):
        r=self.c.get_admin_records({'search':self.search.text().strip()}); self.rows=[x for x in (r.get('data') or []) if str(x.get('content') or '').startswith(self.PREFIX)]
        out=[]
        for x in self.rows:
            try: meta=json.loads(x['content'][len(self.PREFIX):]); name=meta.get('filename','Tài liệu')
            except Exception: name='Tài liệu'
            out.append([x.get('record_code'),name,x.get('record_type'),x.get('effective_date'),x.get('created_at')])
        populate_table(self.table,out)
    def selected(self):
        row=self.table.currentRow(); return self.rows[row] if 0<=row<len(self.rows) else None
    def upload(self):
        path,_=QFileDialog.getOpenFileName(self,'Chọn tài liệu');
        if not path:return
        try:
            size=os.path.getsize(path)
            if size>2*1024*1024: QMessageBox.warning(self,'Tài liệu','Tệp vượt quá 2 MB.'); return
            with open(path,'rb') as f: raw=f.read()
            meta={'filename':os.path.basename(path),'mime':'application/octet-stream','data':base64.b64encode(raw).decode('ascii')}
            payload={'title':os.path.basename(path),'record_type':'OTHER','status':'ACTIVE','content':self.PREFIX+json.dumps(meta,ensure_ascii=False)}
            self.notify(self.c.create_admin_record(payload),'Tải tài liệu'); self.load_data()
        except OSError as e: QMessageBox.critical(self,'Lỗi đọc tệp',str(e))
    def download(self):
        x=self.selected()
        if not x: QMessageBox.information(self,'Tải xuống','Chọn tài liệu trước.'); return
        try:
            m=json.loads(x['content'][len(self.PREFIX):]); path,_=QFileDialog.getSaveFileName(self,'Lưu tài liệu',m.get('filename','document'))
            if path:
                with open(path,'wb') as f:f.write(base64.b64decode(m['data']))
                QMessageBox.information(self,'Thành công','Đã tải tài liệu xuống.')
        except Exception as e: QMessageBox.critical(self,'Lỗi tài liệu',str(e))
    def view(self):
        x=self.selected()
        if not x: QMessageBox.information(self,'Xem tài liệu','Chọn tài liệu trước.'); return
        try:
            m=json.loads(x['content'][len(self.PREFIX):]); raw=base64.b64decode(m['data']);
            if len(raw)>300000: QMessageBox.information(self,'Xem tài liệu','Tài liệu đã lưu. Tệp lớn nên hãy dùng Tải xuống để mở bằng ứng dụng phù hợp.'); return
            try: content=raw.decode('utf-8')
            except UnicodeDecodeError: content='Tệp nhị phân không thể xem trực tiếp. Hãy tải xuống để mở.'
            dlg=QDialog(self); dlg.setWindowTitle(m.get('filename','Tài liệu')); dlg.resize(650,450); lay=QVBoxLayout(dlg); box=QTextEdit(); box.setReadOnly(True); box.setPlainText(content); lay.addWidget(box); dlg.exec()
        except Exception as e: QMessageBox.warning(self,'Lỗi xem tài liệu',str(e))

class HRAdminMainWindow(QMainWindow):
    logout_requested=Signal()
    def __init__(self,controller,user_data=None,parent=None):
        super().__init__(parent); self.controller=controller; self.user_data=user_data or {}; self.setWindowTitle('Dental Care · Hành chính - Nhân sự'); self.resize(1320,820); self.setMinimumSize(1080,680)
        root=QWidget(); self.setCentralWidget(root); lay=QHBoxLayout(root); lay.setContentsMargins(0,0,0,0); lay.setSpacing(0)
        side=QWidget(); side.setFixedWidth(245); side.setStyleSheet('background:#172B4D'); sl=QVBoxLayout(side); sl.setContentsMargins(14,22,14,16); sl.setSpacing(7)
        brand=QLabel('DENTAL CARE\nHÀNH CHÍNH - NHÂN SỰ'); brand.setStyleSheet('color:white;font-size:16px;font-weight:bold'); sl.addWidget(brand); sl.addSpacing(20)
        self.stack=QStackedWidget(); self.buttons=[]
        specs=[('H1 · Thông tin cá nhân',ProfilePage),('H2 · Hồ sơ nhân sự',EmployeesPage),('H3 · Lịch & ngày nghỉ',SchedulePage),('H4 · Thông báo & công việc',TasksPage),('H5 · Tài liệu hành chính',DocumentsPage)]
        for i,(label,cls) in enumerate(specs):
            page=cls(controller,self.user_data) if cls in (ProfilePage, SchedulePage) else cls(controller); self.stack.addWidget(page)
            b=QPushButton(label); b.setCheckable(True); b.setMinimumHeight(42); b.setCursor(Qt.CursorShape.PointingHandCursor); b.setStyleSheet('QPushButton{color:white;text-align:left;padding:9px;border:0;border-radius:5px;background:transparent} QPushButton:checked{background:#258F8A;font-weight:bold} QPushButton:hover{background:#29466F}'); b.clicked.connect(lambda checked=False,n=i:self.switch_page(n)); self.buttons.append(b); sl.addWidget(b)
        sl.addStretch(); name=self.user_data.get('full_name') or self.user_data.get('username') or 'Nhân viên hành chính'; lab=QLabel('Đăng nhập: '+str(name)); lab.setWordWrap(True); lab.setStyleSheet('color:#CBD5E1'); sl.addWidget(lab)
        logout=QPushButton('↪ Đăng xuất'); logout.clicked.connect(self.logout_requested.emit); logout.setStyleSheet('color:white;padding:10px;text-align:left'); sl.addWidget(logout)
        lay.addWidget(side); lay.addWidget(self.stack,1); self.switch_page(0)
    def switch_page(self,i):
        self.stack.setCurrentIndex(i)
        for n,b in enumerate(self.buttons): b.setChecked(n==i)
        p=self.stack.widget(i)
        if hasattr(p,'load_data'): p.load_data()
