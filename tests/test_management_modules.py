"""Kiểm thử toàn diện cho phân hệ Chủ phòng khám, Quản lý và Hành chính - Nhân sự (MOD-07, MOD-08, MOD-09)."""

import os
import re
import socket
import sqlite3
import threading
import unittest
from contextlib import contextmanager
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from client.controllers.management.management_controller import ManagementController
from client.models.management.management_model import ManagementModel
from client.patient_main import PatientLoginWindow
from client.services.socket_service import SocketService
from client.views.management.admin_announcements_page import AdminRecordDialog, AnnouncementDialog
from client.views.management.employees_schedule_page import EmployeeFormDialog, ScheduleFormDialog
from client.views.management.management_main_window import ManagementMainWindow
from client.views.management.operations_tracking_page import TaskFormDialog
from client.views.management.services_catalog_page import ServiceFormDialog
from client.views.management.supplies_procurement_page import PurchaseRequestDialog, SupplyFormDialog
from server import socket_handler
from server.management_handler import _hash_password
from server.socket_server import DentalSocketServer


BASE_TABLES_SQLITE = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    password TEXT NOT NULL,
    last_login TEXT NULL,
    is_superuser INTEGER NOT NULL DEFAULT 0,
    username TEXT NOT NULL UNIQUE,
    first_name TEXT NOT NULL DEFAULT '',
    last_name TEXT NOT NULL DEFAULT '',
    email TEXT NOT NULL DEFAULT '',
    is_staff INTEGER NOT NULL DEFAULT 0,
    is_active INTEGER NOT NULL DEFAULT 1,
    date_joined TEXT NOT NULL,
    role TEXT NOT NULL,
    phone_number TEXT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_code TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    date_of_birth TEXT NULL,
    gender TEXT NOT NULL DEFAULT '',
    address TEXT NOT NULL DEFAULT '',
    occupation TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    user_id INTEGER NOT NULL UNIQUE
);

CREATE TABLE services (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    price REAL NOT NULL DEFAULT 0,
    duration INTEGER NOT NULL DEFAULT 30,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name TEXT NOT NULL,
    appointment_datetime TEXT NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    doctor_id INTEGER NOT NULL,
    patient_id INTEGER NOT NULL
);

CREATE TABLE reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rating INTEGER NOT NULL,
    comment TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    patient_id INTEGER NOT NULL,
    service_id INTEGER NOT NULL
);
"""


def _translate_mysql_to_sqlite(sql: str) -> str:
    """Chuyển đổi câu SQL MySQL đơn giản sang cú pháp tương thích SQLite cho môi trường test."""
    translated = sql.strip()
    if translated.upper().startswith("CREATE TABLE"):
        translated = re.sub(r"ENGINE=InnoDB[^;]*", "", translated, flags=re.IGNORECASE)
        translated = re.sub(r"`id`\s+BIGINT\s+NOT\s+NULL\s+AUTO_INCREMENT", "`id` INTEGER PRIMARY KEY AUTOINCREMENT", translated, flags=re.IGNORECASE)
        translated = re.sub(r",\s*PRIMARY KEY\s*\(`id`\)", "", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bBIGINT\b|\bINT\b", "INTEGER", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bDECIMAL\([^)]+\)", "REAL", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bTINYINT\(1\)", "INTEGER", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bLONGTEXT\b|\bTEXT\b|\bDATE\b|\bDATETIME\(6\)|\bVARCHAR\([^)]+\)", "TEXT", translated, flags=re.IGNORECASE)
        translated = re.sub(r",\s*UNIQUE KEY\s+`[^`]+`\s*\(([^)]+)\)", r", UNIQUE (\1)", translated, flags=re.IGNORECASE)
        translated = re.sub(r",\s*KEY\s+`[^`]+`\s*\([^)]+\)", "", translated, flags=re.IGNORECASE)
        translated = re.sub(r",\s*CONSTRAINT\s+`[^`]+`\s+FOREIGN KEY[^,)]+\)\s*REFERENCES\s+`[^`]+`\s*\([^)]+\)", "", translated, flags=re.IGNORECASE)
    translated = translated.replace("%s", "?")
    return translated


class SQLiteDictCursor:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn
        self._cursor = conn.cursor()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._cursor.close()

    def execute(self, sql, params=None):
        q = _translate_mysql_to_sqlite(sql)
        if params is None:
            self._cursor.execute(q)
        else:
            cleaned = [
                float(p) if hasattr(p, "as_tuple") else p
                for p in params
            ]
            self._cursor.execute(q, cleaned)
        return self._cursor.rowcount

    def fetchone(self):
        row = self._cursor.fetchone()
        return dict(row) if row is not None else None

    def fetchall(self):
        return [dict(r) for r in self._cursor.fetchall()]

    @property
    def lastrowid(self):
        return self._cursor.lastrowid

    @property
    def rowcount(self):
        return self._cursor.rowcount


class SQLiteConnectionAdapter:
    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self._conn.rollback()
        else:
            self._conn.commit()

    def cursor(self):
        return SQLiteDictCursor(self._conn)

    def commit(self):
        self._conn.commit()


class ManagementModuleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.db_conn = sqlite3.connect(":memory:", check_same_thread=False)
        self.db_conn.row_factory = sqlite3.Row
        self.db_lock = threading.Lock()
        self.db_conn.executescript(BASE_TABLES_SQLITE)
        self._seed_base_data()

        @contextmanager
        def fake_get_connection():
            with self.db_lock:
                yield SQLiteConnectionAdapter(self.db_conn)

        self.conn_patcher = patch.object(socket_handler, "get_connection", fake_get_connection)
        self.conn_patcher.start()

        # Tìm cổng trống ngẫu nhiên để chạy TCP Server thật
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.bind(("127.0.0.1", 0))
            self.port = probe.getsockname()[1]

        self.server = DentalSocketServer(host="127.0.0.1", port=self.port)
        self.server_thread = threading.Thread(target=self.server.start, daemon=True)
        self.server_thread.start()

        # Đợi server bind xong
        for _ in range(50):
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.2):
                    break
            except OSError:
                threading.Event().wait(0.05)

    def tearDown(self):
        self.server.stop()
        self.conn_patcher.stop()
        self.db_conn.close()

    def _seed_base_data(self):
        pw = _hash_password("12345678")
        now = "2026-12-10 08:00:00.000000"
        users = [
            (1, pw, "admin", "", "", "admin@clinic.local", 1, 1, "SYSTEM_ADMIN", "0900000000"),
            (2, pw, "patient01", "An", "Nguyen", "p1@clinic.local", 0, 1, "PATIENT", "0912345678"),
            (3, pw, "doctor01", "B", "Nguyen Van", "d1@clinic.local", 0, 1, "DOCTOR", "0911111111"),
            (4, pw, "owner01", "Hoang", "Nguyen Minh", "owner@clinic.local", 1, 1, "CLINIC_OWNER", "0901000001"),
            (5, pw, "manager01", "Anh", "Tran Lan", "manager@clinic.local", 1, 1, "CLINIC_MANAGER", "0901000002"),
            (6, pw, "hr01", "Thao", "Le Thu", "hr@clinic.local", 1, 1, "HR_ADMIN", "0901000003"),
        ]
        for uid, pass_h, uname, fname, lname, email, staff, active, role, phone in users:
            self.db_conn.execute(
                "INSERT INTO users(id, password, is_superuser, username, first_name, last_name, email, "
                "is_staff, is_active, date_joined, role, phone_number, created_at, updated_at) "
                "VALUES(?, ?, 0, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (uid, pass_h, uname, fname, lname, email, staff, active, now, role, phone, now, now),
            )
        self.db_conn.execute(
            "INSERT INTO patients(id, patient_code, full_name, gender, address, occupation, created_at, updated_at, user_id) "
            "VALUES(1, 'BN001', 'Nguyen Van An', 'MALE', 'Da Nang', 'NV', ?, ?, 2)",
            (now, now),
        )
        self.db_conn.execute(
            "INSERT INTO services(id, name, category, description, price, duration, is_active, created_at, updated_at) "
            "VALUES(1, 'Khám răng tổng quát', 'GENERAL', 'Kiểm tra răng', 150000, 30, 1, ?, ?)",
            (now, now),
        )
        self.db_conn.execute(
            "INSERT INTO appointments(id, service_name, appointment_datetime, reason, status, created_at, updated_at, doctor_id, patient_id) "
            "VALUES(1, 'Khám răng tổng quát', '2026-12-10 09:00:00', 'Đau răng', 'COMPLETED', ?, ?, 3, 1)",
            (now, now),
        )
        self.db_conn.execute(
            "INSERT INTO reviews(id, rating, comment, created_at, updated_at, patient_id, service_id) "
            "VALUES(1, 5, 'Tốt', ?, ?, 1, 1)",
            (now, now),
        )
        self.db_conn.commit()

    def _new_client(self, username=None, password=None):
        svc = SocketService()
        svc.host = "127.0.0.1"
        svc.port = self.port
        if username and password:
            res = svc.login(username, password)
            self.assertTrue(res["success"], f"Login failed for {username}: {res}")
        return svc

    def test_01_authorization_and_role_boundaries(self):
        anon = self._new_client()
        self.assertFalse(anon.get_mgmt_dashboard_overview()["success"])

        patient = self._new_client("patient01", "12345678")
        res = patient.get_mgmt_dashboard_overview()
        self.assertFalse(res["success"])
        self.assertIn("quyền", res["message"].lower())

        doctor = self._new_client("doctor01", "12345678")
        self.assertFalse(doctor.get_mgmt_employees()["success"])

        hr = self._new_client("hr01", "12345678")
        self.assertTrue(hr.get_mgmt_dashboard_overview()["success"])
        self.assertTrue(hr.get_mgmt_employees()["success"])
        # HR_ADMIN không có quyền tạo dịch vụ, thêm vật tư hay duyệt mua sắm
        self.assertFalse(hr.create_mgmt_service({"name": "Test", "price": 100000, "duration": 30})["success"])
        self.assertFalse(hr.create_mgmt_supply({"name": "Găng tay", "quantity": 10})["success"])
        self.assertFalse(hr.get_mgmt_executive_report()["success"])

    def test_02_end_to_end_management_workflows(self):
        owner = self._new_client("owner01", "12345678")
        hr = self._new_client("hr01", "12345678")
        manager = self._new_client("manager01", "12345678")

        # 1. Quản lý nhân viên (HR tạo nhân viên mới & đăng nhập thử)
        emp_res = hr.create_mgmt_employee(
            {
                "username": "assistant_new",
                "password": "password123",
                "full_name": "Nguyễn Thị Hoa",
                "role": "DENTAL_ASSISTANT",
                "department": "Phụ tá",
                "position_title": "Phụ tá nha khoa",
                "employment_type": "FULL_TIME",
                "contract_status": "ACTIVE",
                "hire_date": "2026-12-01",
                "base_salary": 11000000,
                "phone_number": "0909123456",
                "email": "hoa@clinic.local",
            }
        )
        self.assertTrue(emp_res["success"], emp_res)
        emp_id = emp_res["data"]["id"]

        # Nhân viên mới đăng nhập thành công
        new_assistant = self._new_client("assistant_new", "password123")
        self.assertEqual(new_assistant.role, "DENTAL_ASSISTANT")

        # Cập nhật nhân viên
        upd_emp = hr.update_mgmt_employee(
            {
                "employee_id": emp_id,
                "full_name": "Nguyễn Thị Hoa",
                "role": "DENTAL_ASSISTANT",
                "department": "Phụ tá",
                "position_title": "Phụ tá trưởng",
                "base_salary": 13000000,
            }
        )
        self.assertTrue(upd_emp["success"], upd_emp)

        # 2. Lịch làm việc & kiểm tra trùng ca / giờ không hợp lệ
        bad_time = hr.create_mgmt_work_schedule(
            {
                "employee_id": emp_id,
                "work_date": "2026-12-10",
                "shift_name": "MORNING",
                "start_time": "12:00",
                "end_time": "08:00",
            }
        )
        self.assertFalse(bad_time["success"])

        sched_res = hr.create_mgmt_work_schedule(
            {
                "employee_id": emp_id,
                "work_date": "2026-12-10",
                "shift_name": "MORNING",
                "start_time": "08:00",
                "end_time": "12:00",
                "room_or_area": "Phòng 01",
                "assigned_task": "Chuẩn bị dụng cụ",
            }
        )
        self.assertTrue(sched_res["success"], sched_res)
        sched_id = sched_res["data"]["id"]

        # Trùng ca cùng ngày phải bị chặn
        dup_sched = hr.create_mgmt_work_schedule(
            {
                "employee_id": emp_id,
                "work_date": "2026-12-10",
                "shift_name": "MORNING",
                "start_time": "08:00",
                "end_time": "12:00",
            }
        )
        self.assertFalse(dup_sched["success"])

        self.assertTrue(
            hr.update_mgmt_work_schedule({"schedule_id": sched_id, "status": "COMPLETED"})["success"]
        )

        # 3. Quản lý danh mục dịch vụ & giá
        svc_res = manager.create_mgmt_service(
            {
                "name": "Tẩy trắng răng Laser",
                "category": "COSMETIC",
                "price": 2000000,
                "duration": 60,
                "description": "Công nghệ ánh sáng xanh",
            }
        )
        self.assertTrue(svc_res["success"], svc_res)
        svc_id = svc_res["data"]["id"]
        self.assertFalse(
            manager.create_mgmt_service({"name": "tẩy trắng răng laser", "category": "COSMETIC", "price": 1000000})["success"]
        )
        self.assertTrue(manager.update_mgmt_service({"service_id": svc_id, "price": 2200000})["success"])
        toggle_res = manager.toggle_mgmt_service_status(svc_id)
        self.assertTrue(toggle_res["success"])
        self.assertEqual(toggle_res["data"]["is_active"], 0)

        # 4. Theo dõi hoạt động và công việc
        task_res = manager.create_mgmt_task(
            {
                "title": "Kiểm tra máy X-Quang",
                "description": "Bảo trì định kỳ cuối tuần",
                "assigned_to_employee_id": emp_id,
                "priority": "HIGH",
                "due_date": "2026-12-12 17:00:00",
            }
        )
        self.assertTrue(task_res["success"], task_res)
        task_id = task_res["data"]["id"]
        self.assertTrue(manager.update_mgmt_task({"task_id": task_id, "status": "COMPLETED"})["success"])
        ops_res = manager.get_mgmt_operations_overview()
        self.assertTrue(ops_res["success"])
        self.assertEqual(len(ops_res["data"]["appointments"]), 1)

        # 5. Quản lý vật tư & Phê duyệt đề xuất mua sắm
        sup_res = manager.create_mgmt_supply(
            {
                "supply_code": "VT100",
                "name": "Thuốc tê Lidocaine",
                "category": "Thuốc",
                "unit": "Hộp",
                "quantity": 5,
                "min_quantity": 10,
                "unit_price": 300000,
                "supplier_name": "Dược Việt",
            }
        )
        self.assertTrue(sup_res["success"], sup_res)
        self.assertEqual(sup_res["data"]["status"], "LOW_STOCK")
        sup_id = sup_res["data"]["id"]

        # Không cho phép tồn kho âm
        self.assertFalse(manager.adjust_mgmt_supply_stock(sup_id, -10)["success"])

        # HR tạo đề xuất mua sắm -> không được tự duyệt -> Owner duyệt -> Manager/Owner nhập kho
        req_res = hr.create_mgmt_purchase_request(
            {
                "supply_id": sup_id,
                "requested_quantity": 15,
                "urgency": "HIGH",
                "reason": "Bổ sung kho sắp hết",
            }
        )
        self.assertTrue(req_res["success"], req_res)
        req_id = req_res["data"]["id"]

        self.assertFalse(hr.review_mgmt_purchase_request(req_id, "APPROVED")["success"])
        self.assertTrue(owner.review_mgmt_purchase_request(req_id, "APPROVED", "Đồng ý duyệt")["success"])
        purchased = owner.review_mgmt_purchase_request(req_id, "PURCHASED", "Đã nhận đủ hàng")
        self.assertTrue(purchased["success"], purchased)

        # Kiểm tra kho tự động tăng từ 5 -> 20 và chuyển sang AVAILABLE
        supplies_after = owner.get_mgmt_supplies({"search": "VT100"})["data"]
        self.assertEqual(supplies_after[0]["quantity"], 20)
        self.assertEqual(supplies_after[0]["status"], "AVAILABLE")

        # 6. Hồ sơ hành chính & Thông báo nội bộ
        rec_res = hr.create_mgmt_admin_record(
            {
                "title": "Hợp đồng lao động Nguyễn Thị Hoa",
                "record_type": "CONTRACT",
                "employee_id": emp_id,
                "effective_date": "2026-12-01",
                "expiry_date": "2027-12-01",
                "content": "Hợp đồng 12 tháng",
            }
        )
        self.assertTrue(rec_res["success"], rec_res)
        # Hết hạn trước hiệu lực -> lỗi
        self.assertFalse(
            hr.create_mgmt_admin_record(
                {
                    "title": "Lỗi ngày",
                    "record_type": "DECISION",
                    "effective_date": "2026-12-10",
                    "expiry_date": "2026-12-01",
                    "content": "Test",
                }
            )["success"]
        )

        ann_res = hr.create_mgmt_announcement(
            {
                "title": "Thông báo lịch trực tuần tới",
                "content": "Các bộ phận kiểm tra lịch trực trên hệ thống.",
                "category": "SCHEDULE",
                "target_role": "ALL",
                "is_pinned": True,
            }
        )
        self.assertTrue(ann_res["success"], ann_res)

        # 7. Dashboard & Báo cáo
        dash = owner.get_mgmt_dashboard_overview()
        self.assertTrue(dash["success"])
        self.assertEqual(dash["data"]["finance"]["completed_revenue"], 150000.0)
        self.assertEqual(dash["data"]["employees"]["active"], 1)

        hr_rep = hr.get_mgmt_hr_report()
        self.assertTrue(hr_rep["success"])
        self.assertEqual(hr_rep["data"]["summary"]["shift_completion_rate"], 100.0)

        exec_rep = owner.get_mgmt_executive_report()
        self.assertTrue(exec_rep["success"])
        self.assertEqual(exec_rep["data"]["procurement"]["purchased_cost"], 4500000.0)

        # 8. Khóa / Nghỉ việc nhân viên
        del_emp = hr.delete_mgmt_employee(emp_id)
        self.assertTrue(del_emp["success"])
        self.assertFalse(self._new_client().login("assistant_new", "password123")["success"])

    def test_03_pyside6_ui_windows_and_pages_for_all_roles(self):
        # Seed một nhân viên & dữ liệu cơ bản qua API trước khi mở UI
        owner_sock = self._new_client("owner01", "12345678")
        owner_sock.create_mgmt_employee(
            {
                "username": "staff_ui",
                "password": "password123",
                "full_name": "Trần Văn UI",
                "role": "DOCTOR",
                "department": "Bác sĩ",
                "position_title": "Bác sĩ RHM",
                "base_salary": 25000000,
            }
        )
        owner_sock.create_mgmt_supply({"name": "Khẩu trang y tế", "quantity": 4, "min_quantity": 10, "unit_price": 50000})
        owner_sock.create_mgmt_purchase_request({"item_name": "Khẩu trang y tế", "requested_quantity": 20, "reason": "Bổ sung"})
        owner_sock.create_mgmt_announcement({"title": "Thông báo test UI", "content": "Nội dung", "is_pinned": True})

        for uname, role in [("owner01", "CLINIC_OWNER"), ("manager01", "CLINIC_MANAGER"), ("hr01", "HR_ADMIN")]:
            sock = self._new_client(uname, "12345678")
            user_data = sock.get_current_user()["data"]
            model = ManagementModel(sock)
            controller = ManagementController(model, user_data=user_data)
            win = ManagementMainWindow(controller, user_data=user_data)

            # Duyệt qua tất cả các tab/page của từng vai trò để đảm bảo không crash hoặc lỗi widget
            for idx in range(win.stack.count()):
                win.switch_page(idx)

            if role == "CLINIC_OWNER":
                self.assertEqual(win.stack.count(), 8)
            elif role == "CLINIC_MANAGER":
                self.assertEqual(win.stack.count(), 7)
            elif role == "HR_ADMIN":
                self.assertEqual(win.stack.count(), 6)

            win.close()

    def test_04_dialogs_and_login_routing(self):
        sample_emp = {
            "id": 1,
            "username": "doc1",
            "employee_code": "NV001",
            "full_name": "Bác sĩ A",
            "role": "DOCTOR",
            "department": "Bác sĩ",
            "position_title": "Bác sĩ RHM",
            "employment_type": "FULL_TIME",
            "contract_status": "ACTIVE",
            "hire_date": "2026-01-01",
            "base_salary": 20000000,
        }
        sample_sched = {
            "id": 1,
            "employee_id": 1,
            "work_date": "2026-12-10",
            "shift_name": "MORNING",
            "start_time": "08:00",
            "end_time": "12:00",
            "status": "SCHEDULED",
        }
        sample_svc = {"id": 1, "name": "Khám", "category": "GENERAL", "price": 100000, "duration": 30, "is_active": 1}
        sample_task = {"id": 1, "title": "Kiểm kho", "assigned_to_employee_id": 1, "priority": "HIGH", "status": "PENDING"}
        sample_sup = {"id": 1, "supply_code": "VT01", "name": "Găng", "category": "Tiêu hao", "unit": "Hộp", "quantity": 5, "min_quantity": 10, "unit_price": 100000}
        sample_rec = {"id": 1, "record_code": "HS01", "title": "HĐ", "record_type": "CONTRACT", "employee_id": 1, "status": "ACTIVE", "content": "ND"}
        sample_ann = {"id": 1, "title": "TB", "category": "GENERAL", "target_role": "ALL", "status": "PUBLISHED", "is_pinned": 1, "content": "ND"}

        dialogs = [
            EmployeeFormDialog(),
            EmployeeFormDialog(employee=sample_emp),
            ScheduleFormDialog([sample_emp]),
            ScheduleFormDialog([sample_emp], schedule=sample_sched),
            ServiceFormDialog(),
            ServiceFormDialog(service=sample_svc),
            TaskFormDialog([sample_emp]),
            TaskFormDialog([sample_emp], task=sample_task),
            SupplyFormDialog(),
            SupplyFormDialog(supply=sample_sup),
            PurchaseRequestDialog([sample_sup]),
            AdminRecordDialog([sample_emp]),
            AdminRecordDialog([sample_emp], record=sample_rec),
            AnnouncementDialog(),
            AnnouncementDialog(announcement=sample_ann),
        ]
        for dlg in dialogs:
            data = dlg.get_data()
            self.assertIsInstance(data, dict)
            dlg.close()

        login_win = PatientLoginWindow()
        login_win.socket_service.host = "127.0.0.1"
        login_win.socket_service.port = self.port
        for uname in ("owner01", "manager01", "hr01", "admin"):
            res = login_win.auth_controller.login(uname, "12345678")
            self.assertTrue(res["success"], res)
            login_win.open_role_window(res["user_data"])
            self.assertIsInstance(login_win.active_window, ManagementMainWindow)
            login_win.handle_logout()
            self.assertIsNone(login_win.active_window)
        login_win.close()

    def test_05_remaining_crud_and_edge_cases(self):
        owner = self._new_client("owner01", "12345678")
        hr = self._new_client("hr01", "12345678")

        emp_res = hr.create_mgmt_employee(
            {
                "username": "staff_crud",
                "password": "password123",
                "full_name": "Lê Văn Test",
                "role": "STAFF",
                "department": "Lễ tân",
                "position_title": "Lễ tân",
            }
        )
        emp_id = emp_res["data"]["id"]

        sched_id = hr.create_mgmt_work_schedule(
            {
                "employee_id": emp_id,
                "work_date": "2026-12-11",
                "shift_name": "AFTERNOON",
                "start_time": "13:30",
                "end_time": "17:30",
            }
        )["data"]["id"]
        self.assertTrue(hr.delete_mgmt_work_schedule(sched_id)["success"])

        task_id = owner.create_mgmt_task({"title": "Dọn phòng", "assigned_to_employee_id": emp_id})["data"]["id"]
        self.assertTrue(owner.delete_mgmt_task(task_id)["success"])

        rec_id = hr.create_mgmt_admin_record(
            {"title": "Quyết định", "record_type": "DECISION", "content": "Nội dung"}
        )["data"]["id"]
        self.assertTrue(hr.update_mgmt_admin_record({"record_id": rec_id, "status": "ARCHIVED"})["success"])
        self.assertTrue(hr.delete_mgmt_admin_record(rec_id)["success"])

        ann_id = hr.create_mgmt_announcement({"title": "Tin nội bộ", "content": "Chi tiết"})["data"]["id"]
        self.assertTrue(hr.update_mgmt_announcement({"announcement_id": ann_id, "is_pinned": True})["success"])
        self.assertTrue(hr.delete_mgmt_announcement(ann_id)["success"])

        # Đề xuất mua sắm vật tư mới (supply_id=None) -> từ chối thiếu lý do lỗi -> duyệt -> nhập kho tự tạo vật tư
        req_id = hr.create_mgmt_purchase_request(
            {
                "item_name": "Đèn trám Composite",
                "category": "Thiết bị",
                "unit": "Bộ",
                "requested_quantity": 2,
                "estimated_unit_price": 3500000,
                "reason": "Trang bị thêm cho ghế số 2",
            }
        )["data"]["id"]
        self.assertFalse(owner.review_mgmt_purchase_request(req_id, "REJECTED", "")["success"])
        self.assertTrue(owner.review_mgmt_purchase_request(req_id, "APPROVED", "OK")["success"])
        self.assertTrue(owner.review_mgmt_purchase_request(req_id, "PURCHASED", "Đã nhập")["success"])
        new_sup = owner.get_mgmt_supplies({"search": "Đèn trám Composite"})["data"]
        self.assertEqual(len(new_sup), 1)
        self.assertEqual(new_sup[0]["quantity"], 2)
        self.assertEqual(new_sup[0]["status"], "LOW_STOCK")
        self.assertTrue(owner.adjust_mgmt_supply_stock(new_sup[0]["id"], -2)["success"])
        after_out = owner.get_mgmt_supplies({"search": "Đèn trám Composite"})["data"][0]
        self.assertEqual(after_out["status"], "OUT_OF_STOCK")


if __name__ == "__main__":
    unittest.main(verbosity=2)
