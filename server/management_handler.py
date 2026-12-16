"""Xử lý nghiệp vụ Socket Server cho Chủ phòng khám, Quản lý và Hành chính - Nhân sự (MOD-07, MOD-08, MOD-09)."""

import base64
import hashlib
import secrets
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation

from server.admin_handler import PROTECTED_ROLES, policy
from server import management_permissions

ALL_MGMT_ROLES = {"CLINIC_OWNER", "CLINIC_MANAGER", "HR_ADMIN"}
EXECUTIVE_ROLES = {"CLINIC_OWNER", "CLINIC_MANAGER"}
ACCOUNT_ROLES = {"CLINIC_MANAGER", "HR_ADMIN"}
HR_ADMIN_STAFF_ROLES = {"ADMIN_STAFF", "STAFF"}
RESTRICTED_ROLES = {*PROTECTED_ROLES, "HR_ADMIN"}

# Các vai trò nhân viên thông thường mà Quản lý được phép tạo/cập nhật
# trong MOD-08. Tài khoản quản trị/quản lý cấp cao vẫn do MOD-11 quản lý.
VALID_EMPLOYEE_ROLES = {
    "DOCTOR",
    "NURSE",
    "DENTAL_ASSISTANT",
    "RECEPTIONIST",
    "STAFF",
}
OWNER_ASSIGNABLE_ROLES = frozenset({
    "CLINIC_MANAGER", "HR_ADMIN", "DOCTOR", "DENTAL_ASSISTANT", "RECEPTIONIST", "STAFF",
})
OWNER_MANAGED_ROLES = OWNER_ASSIGNABLE_ROLES | {"NURSE", "ADMIN_STAFF"}

VALID_EMPLOYMENT_TYPES = {"FULL_TIME", "PART_TIME", "CONTRACT"}
VALID_CONTRACT_STATUSES = {"ACTIVE", "PROBATION", "RESIGNED", "SUSPENDED"}
VALID_SHIFT_NAMES = {"MORNING", "AFTERNOON", "EVENING", "FULL_DAY"}
VALID_SCHEDULE_STATUSES = {"SCHEDULED", "IN_PROGRESS", "COMPLETED", "ABSENT", "CANCELLED"}
VALID_TASK_PRIORITIES = {"LOW", "MEDIUM", "HIGH", "URGENT"}
VALID_TASK_STATUSES = {"PENDING", "IN_PROGRESS", "COMPLETED", "CANCELLED"}
VALID_SUPPLY_STATUSES = {"AVAILABLE", "LOW_STOCK", "OUT_OF_STOCK", "DISCONTINUED"}
VALID_URGENCY_LEVELS = {"LOW", "NORMAL", "HIGH", "URGENT"}
VALID_PURCHASE_STATUSES = {"PENDING", "APPROVED", "REJECTED", "PURCHASED"}
VALID_RECORD_TYPES = {"CONTRACT", "DECISION", "LICENSE", "REGULATION", "OTHER"}
VALID_RECORD_STATUSES = {"ACTIVE", "EXPIRED", "ARCHIVED"}
VALID_ANNOUNCEMENT_CATEGORIES = {"GENERAL", "HR_POLICY", "OPERATIONS", "URGENT", "SCHEDULE"}
VALID_ANNOUNCEMENT_STATUSES = {"DRAFT", "PUBLISHED", "ARCHIVED"}


def _ok(data=None, message="Thao tác thành công."):
    return {"success": True, "data": data, "message": message}


def _fail(message, data=None):
    return {"success": False, "data": data, "message": message}


def _hash_password(password, iterations=720000):
    salt = secrets.token_urlsafe(12)[:22]
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), iterations)
    encoded = base64.b64encode(digest).decode("ascii")
    return f"pbkdf2_sha256${iterations}${salt}${encoded}"


def _now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")


def _today_bounds():
    today = date.today()
    tomorrow = today + timedelta(days=1)
    return f"{today.isoformat()} 00:00:00", f"{tomorrow.isoformat()} 00:00:00", today.isoformat()


def _split_full_name(full_name):
    parts = [p for p in str(full_name or "").strip().split() if p]
    if not parts:
        return "", ""
    if len(parts) == 1:
        return parts[0], ""
    return parts[-1], " ".join(parts[:-1])


def _parse_int(value, field_name, min_value=None, allow_none=False):
    if value is None or str(value).strip() == "":
        if allow_none:
            return None
        raise ValueError(f"Thiếu {field_name}.")
    try:
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{field_name} phải là số nguyên hợp lệ.") from exc
    if min_value is not None and parsed < min_value:
        raise ValueError(f"{field_name} phải lớn hơn hoặc bằng {min_value}.")
    return parsed


def _parse_decimal(value, field_name, min_value=Decimal("0"), default=None):
    if value is None or str(value).strip() == "":
        if default is not None:
            return default
        raise ValueError(f"Thiếu {field_name}.")
    try:
        parsed = Decimal(str(value).replace(",", "").strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field_name} phải là số hợp lệ.") from exc
    if min_value is not None and parsed < min_value:
        raise ValueError(f"{field_name} phải lớn hơn hoặc bằng {min_value}.")
    return parsed


def _parse_optional_date(value, field_name):
    if value is None or str(value).strip() == "":
        return None
    text = str(value).strip()[:10]
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError as exc:
        raise ValueError(f"{field_name} phải đúng định dạng YYYY-MM-DD.") from exc


def _parse_optional_datetime(value, field_name):
    if value is None or str(value).strip() == "":
        return None
    text = str(value).strip().replace("T", " ")
    if "+" in text:
        text = text.split("+", 1)[0]
    if text.endswith("Z"):
        text = text[:-1]
    if len(text) == 10:
        text = f"{text} 00:00:00"
    try:
        return datetime.fromisoformat(text).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError as exc:
        raise ValueError(f"{field_name} không đúng định dạng ngày giờ.") from exc


def _compute_supply_status(quantity, min_quantity, current_status=None):
    if current_status == "DISCONTINUED":
        return "DISCONTINUED"
    if quantity <= 0:
        return "OUT_OF_STOCK"
    if quantity <= min_quantity:
        return "LOW_STOCK"
    return "AVAILABLE"


def _require_management_user(cursor, user_id, allowed_roles):
    if not user_id:
        raise PermissionError("Vui lòng đăng nhập để thực hiện chức năng này.")
    cursor.execute(
        "SELECT id, username, first_name, last_name, role, is_active FROM users WHERE id=%s",
        (user_id,),
    )
    user = cursor.fetchone()
    if not user or not user.get("is_active"):
        raise PermissionError("Tài khoản không tồn tại hoặc đã bị khóa.")
    role = str(user.get("role") or "").strip().upper()
    if role not in allowed_roles:
        raise PermissionError("Tài khoản không có quyền thực hiện chức năng quản trị này.")
    return user


def _admin_staff_employee(cursor, user):
    """Hồ sơ nhân viên gắn với tài khoản hành chính đang đăng nhập."""
    cursor.execute(
        "SELECT id, department FROM employees WHERE user_id=%s LIMIT 1",
        (user["id"],),
    )
    return cursor.fetchone()



class ManagementRequestHandler:
    """Điều phối các action mgmt_* cho MOD-07, MOD-08, MOD-09."""

    def handle(self, cursor, action, data, user_id):
        handlers = {
            "mgmt_owner_permissions": ({"CLINIC_OWNER"}, self._owner_permissions),
            "mgmt_owner_assign_role": ({"CLINIC_OWNER"}, self._owner_assign_role),
            "mgmt_owner_save_permissions": ({"CLINIC_OWNER"}, self._owner_save_permissions),
            "mgmt_dashboard_overview": (ALL_MGMT_ROLES, self._dashboard_overview),
            "mgmt_employees": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._list_employees),
            "mgmt_create_employee": (ACCOUNT_ROLES, self._create_employee),
            "mgmt_update_employee": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._update_employee),
            "mgmt_delete_employee": (ACCOUNT_ROLES, self._delete_employee),
            "mgmt_work_schedules": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._list_work_schedules),
            "mgmt_create_work_schedule": (ALL_MGMT_ROLES, self._create_work_schedule),
            "mgmt_update_work_schedule": (ALL_MGMT_ROLES, self._update_work_schedule),
            "mgmt_delete_work_schedule": (ALL_MGMT_ROLES, self._delete_work_schedule),
            "mgmt_services": (ALL_MGMT_ROLES, self._list_services),
            "mgmt_create_service": (EXECUTIVE_ROLES, self._create_service),
            "mgmt_update_service": (EXECUTIVE_ROLES, self._update_service),
            "mgmt_toggle_service_status": (EXECUTIVE_ROLES, self._toggle_service_status),
            "mgmt_operations_overview": (ALL_MGMT_ROLES, self._operations_overview),
            "mgmt_tasks": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._list_tasks),
            "mgmt_create_task": (ALL_MGMT_ROLES, self._create_task),
            "mgmt_update_task": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._update_task),
            "mgmt_delete_task": (ALL_MGMT_ROLES, self._delete_task),
            "mgmt_supplies": (ALL_MGMT_ROLES, self._list_supplies),
            "mgmt_create_supply": (EXECUTIVE_ROLES, self._create_supply),
            "mgmt_update_supply": (EXECUTIVE_ROLES, self._update_supply),
            "mgmt_adjust_supply_stock": (EXECUTIVE_ROLES, self._adjust_supply_stock),
            "mgmt_purchase_requests": (ALL_MGMT_ROLES, self._list_purchase_requests),
            "mgmt_create_purchase_request": (ALL_MGMT_ROLES, self._create_purchase_request),
            "mgmt_review_purchase_request": (EXECUTIVE_ROLES, self._review_purchase_request),
            "mgmt_assistant_equipment_reports": (EXECUTIVE_ROLES, self._list_assistant_equipment_reports),
            "mgmt_update_assistant_equipment_report": (EXECUTIVE_ROLES, self._update_assistant_equipment_report),
            "mgmt_assistant_equipment_handovers": (EXECUTIVE_ROLES, self._list_assistant_equipment_handovers),
            "mgmt_assistant_supply_reports": (EXECUTIVE_ROLES, self._list_assistant_supply_reports),
            "mgmt_update_assistant_supply_report": (EXECUTIVE_ROLES, self._update_assistant_supply_report),
            "mgmt_hr_report": (ALL_MGMT_ROLES, self._hr_report),
            "mgmt_executive_report": (EXECUTIVE_ROLES, self._executive_report),
            "mgmt_admin_records": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._list_admin_records),
            "mgmt_create_admin_record": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._create_admin_record),
            "mgmt_update_admin_record": (ALL_MGMT_ROLES, self._update_admin_record),
            "mgmt_delete_admin_record": (ALL_MGMT_ROLES, self._delete_admin_record),
            # Nhân viên hành chính được xem thông báo nội bộ, không được tạo/sửa/xóa.
            "mgmt_announcements": (ALL_MGMT_ROLES | HR_ADMIN_STAFF_ROLES, self._list_announcements),
            "mgmt_create_announcement": (ALL_MGMT_ROLES, self._create_announcement),
            "mgmt_update_announcement": (ALL_MGMT_ROLES, self._update_announcement),
            "mgmt_delete_announcement": (ALL_MGMT_ROLES, self._delete_announcement),
        }

        entry = handlers.get(action)
        if not entry:
            return _fail(f"Chức năng quản trị chưa được hỗ trợ: {action}")

        allowed_roles, handler_fn = entry
        user = _require_management_user(cursor, user_id, allowed_roles)
        management_permissions.check(cursor, user, action)
        return handler_fn(cursor, data, user)

    # ==========================================================
    # 1. DASHBOARD TỔNG QUAN (MOD-07 & MOD-08)
    # ==========================================================

    def _dashboard_overview(self, cursor, data, user):
        start_today, end_today, today_str = _today_bounds()

        cursor.execute(
            "SELECT COUNT(*) AS total, "
            "SUM(CASE WHEN contract_status='ACTIVE' THEN 1 ELSE 0 END) AS active_count, "
            "SUM(CASE WHEN contract_status='PROBATION' THEN 1 ELSE 0 END) AS probation_count, "
            "SUM(CASE WHEN contract_status='RESIGNED' THEN 1 ELSE 0 END) AS resigned_count "
            "FROM employees"
        )
        emp_stats = cursor.fetchone() or {}

        cursor.execute(
            "SELECT COUNT(*) AS today_count, "
            "SUM(CASE WHEN status IN ('SCHEDULED','IN_PROGRESS') THEN 1 ELSE 0 END) AS active_today "
            "FROM work_schedules WHERE work_date=%s",
            (today_str,),
        )
        schedule_stats = cursor.fetchone() or {}

        cursor.execute(
            "SELECT COUNT(*) AS total, "
            "SUM(CASE WHEN status='PENDING' THEN 1 ELSE 0 END) AS pending_count, "
            "SUM(CASE WHEN status='CONFIRMED' THEN 1 ELSE 0 END) AS confirmed_count, "
            "SUM(CASE WHEN status='COMPLETED' THEN 1 ELSE 0 END) AS completed_count, "
            "SUM(CASE WHEN status='CANCELLED' THEN 1 ELSE 0 END) AS cancelled_count, "
            "SUM(CASE WHEN appointment_datetime >= %s AND appointment_datetime < %s THEN 1 ELSE 0 END) AS today_count "
            "FROM appointments",
            (start_today, end_today),
        )
        appt_stats = cursor.fetchone() or {}

        cursor.execute(
            "SELECT COALESCE(SUM(CASE WHEN a.status='COMPLETED' THEN COALESCE(s.price, 0) ELSE 0 END), 0) AS completed_revenue, "
            "COALESCE(SUM(CASE WHEN a.status IN ('PENDING','CONFIRMED') THEN COALESCE(s.price, 0) ELSE 0 END), 0) AS pipeline_revenue "
            "FROM appointments a LEFT JOIN services s ON s.name = a.service_name"
        )
        rev_stats = cursor.fetchone() or {}

        cursor.execute("SELECT COUNT(*) AS active_services FROM services WHERE is_active=1")
        svc_stats = cursor.fetchone() or {}

        cursor.execute(
            "SELECT a.service_name, COUNT(*) AS booking_count, "
            "SUM(CASE WHEN a.status='COMPLETED' THEN 1 ELSE 0 END) AS completed_count, "
            "COALESCE(MAX(s.price), 0) AS unit_price, "
            "COALESCE(SUM(CASE WHEN a.status='COMPLETED' THEN COALESCE(s.price, 0) ELSE 0 END), 0) AS revenue "
            "FROM appointments a LEFT JOIN services s ON s.name = a.service_name "
            "GROUP BY a.service_name ORDER BY booking_count DESC, revenue DESC LIMIT 5"
        )
        top_services = cursor.fetchall()

        cursor.execute(
            "SELECT COUNT(*) AS total_items, "
            "SUM(CASE WHEN status='LOW_STOCK' THEN 1 ELSE 0 END) AS low_stock_count, "
            "SUM(CASE WHEN status='OUT_OF_STOCK' THEN 1 ELSE 0 END) AS out_of_stock_count, "
            "COALESCE(SUM(quantity * unit_price), 0) AS inventory_value "
            "FROM supplies WHERE status <> 'DISCONTINUED'"
        )
        supply_stats = cursor.fetchone() or {}

        cursor.execute(
            "SELECT id, supply_code, name, category, unit, quantity, min_quantity, status "
            "FROM supplies WHERE status IN ('LOW_STOCK','OUT_OF_STOCK') "
            "ORDER BY quantity ASC, id ASC LIMIT 8"
        )
        low_stock_supplies = cursor.fetchall()

        cursor.execute(
            "SELECT COUNT(*) AS total_requests, "
            "SUM(CASE WHEN status='PENDING' THEN 1 ELSE 0 END) AS pending_count, "
            "SUM(CASE WHEN status='APPROVED' THEN 1 ELSE 0 END) AS approved_count, "
            "COALESCE(SUM(CASE WHEN status='PENDING' THEN total_estimated_cost ELSE 0 END), 0) AS pending_cost "
            "FROM purchase_requests"
        )
        purchase_stats = cursor.fetchone() or {}

        cursor.execute(
            "SELECT pr.id, pr.request_code, pr.item_name, pr.requested_quantity, pr.unit, "
            "pr.total_estimated_cost, pr.urgency, pr.status, u.username AS requester_username "
            "FROM purchase_requests pr JOIN users u ON u.id=pr.requested_by "
            "WHERE pr.status='PENDING' ORDER BY pr.created_at DESC LIMIT 6"
        )
        pending_purchases = cursor.fetchall()

        cursor.execute(
            "SELECT COUNT(*) AS total_tasks, "
            "SUM(CASE WHEN status='PENDING' THEN 1 ELSE 0 END) AS pending_count, "
            "SUM(CASE WHEN status='IN_PROGRESS' THEN 1 ELSE 0 END) AS in_progress_count, "
            "SUM(CASE WHEN status='COMPLETED' THEN 1 ELSE 0 END) AS completed_count "
            "FROM operational_tasks"
        )
        task_stats = cursor.fetchone() or {}

        cursor.execute(
            "SELECT t.id, t.title, t.priority, t.status, t.due_date, e.full_name AS assignee_name "
            "FROM operational_tasks t LEFT JOIN employees e ON e.id=t.assigned_to_employee_id "
            "WHERE t.status IN ('PENDING','IN_PROGRESS') "
            "ORDER BY t.created_at DESC LIMIT 8"
        )
        open_tasks = cursor.fetchall()

        cursor.execute(
            "SELECT a.id, a.title, a.category, a.target_role, a.is_pinned, a.created_at, "
            "u.username AS author_username "
            "FROM internal_announcements a JOIN users u ON u.id=a.created_by "
            "WHERE a.status='PUBLISHED' "
            "ORDER BY a.is_pinned DESC, a.created_at DESC LIMIT 5"
        )
        announcements = cursor.fetchall()

        cursor.execute("SELECT COUNT(*) AS review_count, COALESCE(AVG(rating), 0) AS avg_rating FROM reviews")
        review_stats = cursor.fetchone() or {}

        overview = {
            "employees": {
                "total": int(emp_stats.get("total") or 0),
                "active": int(emp_stats.get("active_count") or 0),
                "probation": int(emp_stats.get("probation_count") or 0),
                "resigned": int(emp_stats.get("resigned_count") or 0),
            },
            "schedules": {
                "today_count": int(schedule_stats.get("today_count") or 0),
                "active_today": int(schedule_stats.get("active_today") or 0),
            },
            "appointments": {
                "total": int(appt_stats.get("total") or 0),
                "today_count": int(appt_stats.get("today_count") or 0),
                "pending": int(appt_stats.get("pending_count") or 0),
                "confirmed": int(appt_stats.get("confirmed_count") or 0),
                "completed": int(appt_stats.get("completed_count") or 0),
                "cancelled": int(appt_stats.get("cancelled_count") or 0),
            },
            "finance": {
                "completed_revenue": float(rev_stats.get("completed_revenue") or 0),
                "pipeline_revenue": float(rev_stats.get("pipeline_revenue") or 0),
                "active_services": int(svc_stats.get("active_services") or 0),
            },
            "supplies": {
                "total_items": int(supply_stats.get("total_items") or 0),
                "low_stock": int(supply_stats.get("low_stock_count") or 0),
                "out_of_stock": int(supply_stats.get("out_of_stock_count") or 0),
                "inventory_value": float(supply_stats.get("inventory_value") or 0),
            },
            "purchase_requests": {
                "total": int(purchase_stats.get("total_requests") or 0),
                "pending": int(purchase_stats.get("pending_count") or 0),
                "approved": int(purchase_stats.get("approved_count") or 0),
                "pending_cost": float(purchase_stats.get("pending_cost") or 0),
            },
            "tasks": {
                "total": int(task_stats.get("total_tasks") or 0),
                "pending": int(task_stats.get("pending_count") or 0),
                "in_progress": int(task_stats.get("in_progress_count") or 0),
                "completed": int(task_stats.get("completed_count") or 0),
            },
            "reviews": {
                "count": int(review_stats.get("review_count") or 0),
                "average_rating": round(float(review_stats.get("avg_rating") or 0), 2),
            },
            "top_services": top_services,
            "low_stock_supplies": low_stock_supplies,
            "pending_purchases": pending_purchases,
            "open_tasks": open_tasks,
            "announcements": announcements,
        }
        return _ok(overview, "Đã tải dữ liệu tổng quan phòng khám.")

    # ==========================================================
    # 2. QUẢN LÝ NHÂN VIÊN VÀ LỊCH LÀM VIỆC
    # ==========================================================

    def _owner_permissions(self, cursor, data, user):
        roles = sorted(OWNER_MANAGED_ROLES)
        placeholders = ", ".join(["%s"] * len(roles))
        cursor.execute(
            "SELECT e.id AS employee_id,e.user_id,e.employee_code,e.full_name,e.department,"
            "u.username,u.role,u.is_active FROM employees e JOIN users u ON u.id=e.user_id "
            f"WHERE u.is_superuser=0 AND u.role IN ({placeholders}) ORDER BY e.full_name,e.id",
            roles,
        )
        employees = cursor.fetchall()
        cursor.execute("SELECT user_id,permission_code,allowed FROM management_permissions")
        grants = {(row["user_id"], row["permission_code"]): bool(row["allowed"])
                  for row in cursor.fetchall()}
        for employee in employees:
            employee["permissions"] = {
                group: grants.get((employee["user_id"], group), True)
                for group in management_permissions.GROUPS
            }
        return _ok({"employees": employees})

    def _owner_assign_role(self, cursor, data, user):
        employee_id = _parse_int(data.get("employee_id"), "Mã nhân viên", min_value=1)
        role = str(data.get("role") or "").strip().upper()
        if role not in OWNER_ASSIGNABLE_ROLES:
            raise ValueError("Vai trò không thuộc danh sách được phép gán.")
        cursor.execute(
            "SELECT u.id,u.role,u.is_superuser,u.is_active FROM employees e "
            "JOIN users u ON u.id=e.user_id WHERE e.id=%s FOR UPDATE", (employee_id,),
        )
        account = cursor.fetchone()
        if (not account or account["role"] not in OWNER_MANAGED_ROLES
                or account["is_superuser"] or not account["is_active"]):
            raise PermissionError("Chỉ có thể gán vai trò cho tài khoản nhân viên đang hoạt động.")
        cursor.execute("UPDATE users SET role=%s,updated_at=NOW(6) WHERE id=%s",
                       (role, account["id"]))
        return _ok({"id": account["id"]}, "Đã cập nhật vai trò.")

    def _owner_save_permissions(self, cursor, data, user):
        target = _parse_int(data.get("user_id"), "Mã tài khoản", min_value=1)
        grants = data.get("permissions")
        if (not isinstance(grants, dict) or not grants
                or any(group not in management_permissions.GROUPS or type(value) is not bool
                       for group, value in grants.items())):
            raise ValueError("Nhóm quyền hoặc trạng thái cấp quyền không hợp lệ.")
        cursor.execute(
            "SELECT u.id FROM users u JOIN employees e ON e.user_id=u.id "
            "WHERE u.id=%s AND u.role='CLINIC_MANAGER' AND u.is_active=1 AND u.is_superuser=0 "
            "FOR UPDATE", (target,),
        )
        if not cursor.fetchone():
            raise PermissionError("Chỉ có thể cập nhật quyền của Quản lý phòng khám đang hoạt động.")
        cursor.executemany(
            "INSERT INTO management_permissions(user_id,permission_code,allowed,changed_by) "
            "VALUES(%s,%s,%s,%s) ON DUPLICATE KEY UPDATE allowed=VALUES(allowed),changed_by=VALUES(changed_by),"
            "changed_at=NOW(6)",
            [(target, group, allowed, user["id"]) for group, allowed in grants.items()],
        )
        return _ok({"id": target}, "Đã lưu quyền truy cập.")

    def _list_employees(self, cursor, data, user):
        sql = (
            "SELECT e.id, e.user_id, e.employee_code, e.full_name, e.department, "
            "e.position_title, e.employment_type, e.contract_status, e.hire_date, "
            "e.base_salary, e.phone_number, e.email, e.address, e.admin_document_note, "
            "u.username, u.role, u.is_active "
            "FROM employees e JOIN users u ON u.id=e.user_id WHERE 1=1"
        )
        params = []
        # H2: nhân viên hành chính được tra cứu hồ sơ nhân viên khác.
        # Phạm vi dữ liệu nhạy cảm được loại bỏ bên dưới; không giới hạn cùng phòng ban.
        search = str(data.get("search") or "").strip()
        if search:
            sql += " AND (e.full_name LIKE %s OR e.employee_code LIKE %s OR u.username LIKE %s)"
            term = f"%{search}%"
            params.extend([term, term, term])
        department = str(data.get("department") or "").strip()
        if department:
            sql += " AND e.department=%s"
            params.append(department)
        contract_status = str(data.get("contract_status") or "").strip().upper()
        if contract_status:
            sql += " AND e.contract_status=%s"
            params.append(contract_status)
        sql += " ORDER BY e.id DESC"
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        if user.get("role") in HR_ADMIN_STAFF_ROLES:
            # Chỉ trả về các trường hành chính cần thiết cho H2.
            # Không tiết lộ lương, ghi chú nội bộ hoặc địa chỉ của người khác.
            for row in rows:
                row.pop("base_salary", None)
                row.pop("admin_document_note", None)
                if row.get("user_id") != user["id"]:
                    row.pop("address", None)
        return _ok(rows, "Đã tải danh sách nhân viên.")

    def _create_employee(self, cursor, data, user):
        username = str(data.get("username") or "").strip()
        password = str(data.get("password") or "")
        full_name = str(data.get("full_name") or "").strip()
        role = str(data.get("role") or "").strip().upper()
        department = str(data.get("department") or "").strip()
        position_title = str(data.get("position_title") or "").strip()
        employment_type = str(data.get("employment_type") or "FULL_TIME").strip().upper()
        contract_status = str(data.get("contract_status") or "ACTIVE").strip().upper()
        hire_date = _parse_optional_date(data.get("hire_date"), "Ngày vào làm")
        base_salary = _parse_decimal(data.get("base_salary", 0), "Lương cơ bản", Decimal("0"), Decimal("0"))
        phone_number = str(data.get("phone_number") or "").strip() or None
        email = str(data.get("email") or "").strip()
        address = str(data.get("address") or "").strip()
        admin_note = str(data.get("admin_document_note") or "").strip()
        employee_code = str(data.get("employee_code") or "").strip().upper()

        if len(username) < 4:
            return _fail("Tên đăng nhập phải có ít nhất 4 ký tự.")
        minimum = policy(cursor, "password_min_length")
        if not minimum <= len(password) <= 128:
            return _fail(f"Mật khẩu phải có từ {minimum} đến 128 ký tự.")
        if not full_name or not department or not position_title:
            return _fail("Vui lòng nhập đầy đủ họ tên, phòng ban và chức vụ.")
        if role not in VALID_EMPLOYEE_ROLES or role in RESTRICTED_ROLES:
            return _fail("Vai trò này phải được quản lý trong MOD-11.")
        if employment_type not in VALID_EMPLOYMENT_TYPES:
            return _fail("Loại hợp đồng không hợp lệ.")
        if contract_status not in VALID_CONTRACT_STATUSES:
            return _fail("Trạng thái hợp đồng không hợp lệ.")

        cursor.execute("SELECT id FROM users WHERE username=%s", (username,))
        if cursor.fetchone():
            return _fail("Tên đăng nhập đã tồn tại.")

        if not employee_code:
            employee_code = "NV" + secrets.token_hex(3).upper()
        cursor.execute("SELECT id FROM employees WHERE employee_code=%s", (employee_code,))
        if cursor.fetchone():
            return _fail("Mã nhân viên đã tồn tại.")

        first_name, last_name = _split_full_name(full_name)
        now = _now_str()
        is_staff = 1 if role in ALL_MGMT_ROLES else 0
        is_active = 0 if contract_status in {"RESIGNED", "SUSPENDED"} else 1

        cursor.execute(
            "INSERT INTO users(password, last_login, is_superuser, username, first_name, last_name, "
            "email, is_staff, is_active, date_joined, role, phone_number, created_at, updated_at) "
            "VALUES(%s, NULL, 0, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                _hash_password(password),
                username,
                first_name,
                last_name,
                email,
                is_staff,
                is_active,
                now,
                role,
                phone_number,
                now,
                now,
            ),
        )
        new_user_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO employees(user_id, employee_code, full_name, department, position_title, "
            "employment_type, contract_status, hire_date, base_salary, phone_number, email, address, "
            "admin_document_note, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                new_user_id,
                employee_code,
                full_name,
                department,
                position_title,
                employment_type,
                contract_status,
                hire_date,
                base_salary,
                phone_number,
                email or None,
                address or None,
                admin_note or None,
                now,
                now,
            ),
        )
        return _ok(
            {"id": cursor.lastrowid, "user_id": new_user_id, "employee_code": employee_code},
            "Đã thêm nhân viên mới thành công.",
        )

    def _update_employee(self, cursor, data, user):
        employee_id = _parse_int(data.get("employee_id") or data.get("id"), "Mã nhân viên", min_value=1)
        cursor.execute("SELECT * FROM employees WHERE id=%s", (employee_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy hồ sơ nhân viên.")

        full_name = str(data.get("full_name", existing["full_name"]) or "").strip()
        department = str(data.get("department", existing["department"]) or "").strip()
        position_title = str(data.get("position_title", existing["position_title"]) or "").strip()
        employment_type = str(data.get("employment_type", existing["employment_type"]) or "").strip().upper()
        contract_status = str(data.get("contract_status", existing["contract_status"]) or "").strip().upper()
        hire_date = (
            _parse_optional_date(data.get("hire_date"), "Ngày vào làm")
            if "hire_date" in data
            else existing.get("hire_date")
        )
        base_salary = (
            _parse_decimal(data.get("base_salary"), "Lương cơ bản", Decimal("0"))
            if "base_salary" in data and data.get("base_salary") not in (None, "")
            else existing.get("base_salary", Decimal("0"))
        )
        phone_number = str(data.get("phone_number", existing.get("phone_number") or "") or "").strip() or None
        email = str(data.get("email", existing.get("email") or "") or "").strip()
        address = str(data.get("address", existing.get("address") or "") or "").strip()
        admin_note = str(data.get("admin_document_note", existing.get("admin_document_note") or "") or "").strip()

        if not full_name or not department or not position_title:
            return _fail("Họ tên, phòng ban và chức vụ không được để trống.")
        if employment_type not in VALID_EMPLOYMENT_TYPES:
            return _fail("Loại hợp đồng không hợp lệ.")
        if contract_status not in VALID_CONTRACT_STATUSES:
            return _fail("Trạng thái hợp đồng không hợp lệ.")

        cursor.execute("SELECT role, is_active, is_superuser FROM users WHERE id=%s FOR UPDATE",
                       (existing["user_id"],))
        user_row = cursor.fetchone()
        if not user_row:
            return _fail("Không tìm thấy tài khoản nhân viên.")

        if user.get("role") in HR_ADMIN_STAFF_ROLES:
            if existing["user_id"] != user["id"]:
                return _fail("Nhân viên hành chính chỉ được cập nhật thông tin cá nhân của mình.")
            first_name, last_name = _split_full_name(full_name)
            now = _now_str()
            cursor.execute(
                "UPDATE employees SET full_name=%s, phone_number=%s, email=%s, address=%s, updated_at=%s WHERE id=%s",
                (full_name, phone_number, email or None, address or None, now, employee_id),
            )
            cursor.execute(
                "UPDATE users SET first_name=%s, last_name=%s, email=%s, phone_number=%s, updated_at=%s WHERE id=%s",
                (first_name, last_name, email or None, phone_number, now, user["id"]),
            )
            return _ok({"id": employee_id}, "Đã cập nhật thông tin cá nhân.")

        if not user_row or user_row["is_superuser"] or user_row["role"] in RESTRICTED_ROLES:
            return _fail("Tài khoản này phải được quản lý trong MOD-11.")
        role = str(data.get("role") or user_row.get("role") or "").strip().upper()
        if role not in VALID_EMPLOYEE_ROLES or role in RESTRICTED_ROLES:
            return _fail("Vai trò này phải được quản lý trong MOD-11.")

        if user["role"] == "CLINIC_OWNER":
            is_active = user_row["is_active"]
        elif "is_active" in data and data.get("is_active") is not None:
            is_active = 1 if bool(data.get("is_active")) else 0
        else:
            is_active = 0 if contract_status in {"RESIGNED", "SUSPENDED"} else 1

        now = _now_str()
        cursor.execute(
            "UPDATE employees SET full_name=%s, department=%s, position_title=%s, "
            "employment_type=%s, contract_status=%s, hire_date=%s, base_salary=%s, "
            "phone_number=%s, email=%s, address=%s, admin_document_note=%s, updated_at=%s WHERE id=%s",
            (
                full_name,
                department,
                position_title,
                employment_type,
                contract_status,
                hire_date,
                base_salary,
                phone_number,
                email or None,
                address or None,
                admin_note or None,
                now,
                employee_id,
            ),
        )

        first_name, last_name = _split_full_name(full_name)
        is_staff = 1 if role in ALL_MGMT_ROLES else 0
        cursor.execute(
            "UPDATE users SET first_name=%s, last_name=%s, email=%s, phone_number=%s, "
            "role=%s, is_staff=%s, is_active=%s, updated_at=%s WHERE id=%s",
            (first_name, last_name, email, phone_number, role, is_staff, is_active, now, existing["user_id"]),
        )
        return _ok({"id": employee_id}, "Cập nhật thông tin nhân viên thành công.")

    def _delete_employee(self, cursor, data, user):
        employee_id = _parse_int(data.get("employee_id") or data.get("id"), "Mã nhân viên", min_value=1)
        cursor.execute(
            "SELECT e.id,e.user_id,u.role,u.is_superuser FROM employees e "
            "JOIN users u ON u.id=e.user_id WHERE e.id=%s FOR UPDATE", (employee_id,),
        )
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy hồ sơ nhân viên.")
        if existing["user_id"] == user["id"]:
            return _fail("Không thể tự khóa tài khoản đang đăng nhập.")
        if existing["is_superuser"] or existing["role"] in RESTRICTED_ROLES:
            return _fail("Tài khoản này phải được quản lý trong MOD-11.")

        now = _now_str()
        cursor.execute(
            "UPDATE employees SET contract_status='RESIGNED', updated_at=%s WHERE id=%s",
            (now, employee_id),
        )
        cursor.execute(
            "UPDATE users SET is_active=0, updated_at=%s WHERE id=%s",
            (now, existing["user_id"]),
        )
        return _ok(None, "Đã chuyển trạng thái nhân viên sang nghỉ việc và khóa tài khoản.")

    def _list_work_schedules(self, cursor, data, user):
        sql = (
            "SELECT ws.id, ws.employee_id, ws.work_date, ws.shift_name, ws.start_time, "
            "ws.end_time, ws.room_or_area, ws.assigned_task, ws.status, ws.note, "
            "e.employee_code, e.full_name AS employee_name, e.department "
            "FROM work_schedules ws JOIN employees e ON e.id=ws.employee_id WHERE 1=1"
        )
        params = []
        if user.get("role") in HR_ADMIN_STAFF_ROLES:
            # H3: mặc định xem lịch bản thân; có thể chọn nhân viên khác để xem.
            # Endpoint này chỉ đọc, không cho phép sửa/phân công lịch.
            own_employee = _admin_staff_employee(cursor, user)
            if not own_employee:
                return _ok([], "Tài khoản chưa được liên kết hồ sơ nhân viên.")
            requested_employee_id = _parse_int(
                data.get("employee_id"), "Mã nhân viên", min_value=1, allow_none=True
            )
            selected_employee_id = requested_employee_id or own_employee["id"]
            sql += " AND ws.employee_id=%s"
            params.append(selected_employee_id)
        work_date = _parse_optional_date(data.get("work_date"), "Ngày làm việc")
        if work_date:
            sql += " AND ws.work_date=%s"
            params.append(work_date)
        if user.get("role") not in HR_ADMIN_STAFF_ROLES:
            employee_id = _parse_int(data.get("employee_id"), "Mã nhân viên", min_value=1, allow_none=True)
            if employee_id:
                sql += " AND ws.employee_id=%s"
                params.append(employee_id)
        status = str(data.get("status") or "").strip().upper()
        if status:
            sql += " AND ws.status=%s"
            params.append(status)
        sql += " ORDER BY ws.work_date DESC, ws.start_time ASC, ws.id DESC"
        cursor.execute(sql, params)
        return _ok(cursor.fetchall(), "Đã tải lịch làm việc.")

    def _create_work_schedule(self, cursor, data, user):
        employee_id = _parse_int(data.get("employee_id"), "Nhân viên", min_value=1)
        work_date = _parse_optional_date(data.get("work_date"), "Ngày làm việc")
        shift_name = str(data.get("shift_name") or "").strip().upper()
        start_time = str(data.get("start_time") or "").strip()
        end_time = str(data.get("end_time") or "").strip()
        room_or_area = str(data.get("room_or_area") or "").strip()
        assigned_task = str(data.get("assigned_task") or "").strip()
        status = str(data.get("status") or "SCHEDULED").strip().upper()
        note = str(data.get("note") or "").strip()

        if not work_date or not start_time or not end_time:
            return _fail("Vui lòng nhập đầy đủ ngày làm việc và khung giờ.")
        if shift_name not in VALID_SHIFT_NAMES:
            return _fail("Ca làm việc không hợp lệ.")
        if status not in VALID_SCHEDULE_STATUSES:
            return _fail("Trạng thái lịch làm việc không hợp lệ.")
        if start_time >= end_time:
            return _fail("Giờ kết thúc phải sau giờ bắt đầu.")

        cursor.execute("SELECT id, contract_status FROM employees WHERE id=%s", (employee_id,))
        emp = cursor.fetchone()
        if not emp:
            return _fail("Nhân viên không tồn tại.")
        if emp["contract_status"] == "RESIGNED":
            return _fail("Không thể phân công lịch cho nhân viên đã nghỉ việc.")

        cursor.execute(
            "SELECT id FROM work_schedules WHERE employee_id=%s AND work_date=%s "
            "AND shift_name=%s AND status <> 'CANCELLED'",
            (employee_id, work_date, shift_name),
        )
        if cursor.fetchone():
            return _fail("Nhân viên đã được phân công ca này trong ngày đã chọn.")

        now = _now_str()
        cursor.execute(
            "INSERT INTO work_schedules(employee_id, work_date, shift_name, start_time, end_time, "
            "room_or_area, assigned_task, status, note, created_by, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                employee_id,
                work_date,
                shift_name,
                start_time,
                end_time,
                room_or_area,
                assigned_task,
                status,
                note or None,
                user["id"],
                now,
                now,
            ),
        )
        return _ok({"id": cursor.lastrowid}, "Đã phân công lịch làm việc thành công.")

    def _update_work_schedule(self, cursor, data, user):
        schedule_id = _parse_int(data.get("schedule_id") or data.get("id"), "Mã lịch làm việc", min_value=1)
        cursor.execute("SELECT * FROM work_schedules WHERE id=%s", (schedule_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy lịch làm việc.")

        work_date = (
            _parse_optional_date(data.get("work_date"), "Ngày làm việc")
            if "work_date" in data
            else existing["work_date"]
        )
        shift_name = str(data.get("shift_name", existing["shift_name"]) or "").strip().upper()
        start_time = str(data.get("start_time", existing["start_time"]) or "").strip()
        end_time = str(data.get("end_time", existing["end_time"]) or "").strip()
        room_or_area = str(data.get("room_or_area", existing.get("room_or_area") or "") or "").strip()
        assigned_task = str(data.get("assigned_task", existing.get("assigned_task") or "") or "").strip()
        status = str(data.get("status", existing["status"]) or "").strip().upper()
        note = str(data.get("note", existing.get("note") or "") or "").strip()

        if shift_name not in VALID_SHIFT_NAMES:
            return _fail("Ca làm việc không hợp lệ.")
        if status not in VALID_SCHEDULE_STATUSES:
            return _fail("Trạng thái lịch làm việc không hợp lệ.")
        if start_time >= end_time:
            return _fail("Giờ kết thúc phải sau giờ bắt đầu.")

        cursor.execute(
            "UPDATE work_schedules SET work_date=%s, shift_name=%s, start_time=%s, end_time=%s, "
            "room_or_area=%s, assigned_task=%s, status=%s, note=%s, updated_at=%s WHERE id=%s",
            (work_date, shift_name, start_time, end_time, room_or_area, assigned_task, status, note or None, _now_str(), schedule_id),
        )
        return _ok({"id": schedule_id}, "Cập nhật lịch làm việc thành công.")

    def _delete_work_schedule(self, cursor, data, user):
        schedule_id = _parse_int(data.get("schedule_id") or data.get("id"), "Mã lịch làm việc", min_value=1)
        cursor.execute("DELETE FROM work_schedules WHERE id=%s", (schedule_id,))
        if not cursor.rowcount:
            return _fail("Không tìm thấy lịch làm việc.")
        return _ok(None, "Đã xóa lịch làm việc.")

    # ==========================================================
    # 3. QUẢN LÝ DANH MỤC DỊCH VỤ, GIÁ
    # ==========================================================

    def _list_services(self, cursor, data, user):
        sql = "SELECT id, name, category, description, price, duration, is_active, created_at, updated_at FROM services WHERE 1=1"
        params = []
        search = str(data.get("search") or "").strip()
        if search:
            sql += " AND (name LIKE %s OR description LIKE %s)"
            term = f"%{search}%"
            params.extend([term, term])
        category = str(data.get("category") or "").strip()
        if category:
            sql += " AND category=%s"
            params.append(category)
        if data.get("is_active") is not None and data.get("is_active") != "":
            sql += " AND is_active=%s"
            params.append(1 if bool(data.get("is_active")) else 0)
        sql += " ORDER BY id DESC"
        cursor.execute(sql, params)
        return _ok(cursor.fetchall(), "Đã tải danh mục dịch vụ.")

    def _create_service(self, cursor, data, user):
        name = str(data.get("name") or "").strip()
        category = str(data.get("category") or "GENERAL").strip().upper()
        description = str(data.get("description") or "").strip()
        price = _parse_decimal(data.get("price"), "Giá dịch vụ", Decimal("0"))
        duration = _parse_int(data.get("duration", 30), "Thời lượng (phút)", min_value=5)
        is_active = 1 if data.get("is_active", True) else 0

        if not name:
            return _fail("Vui lòng nhập tên dịch vụ.")
        cursor.execute("SELECT id FROM services WHERE LOWER(name)=LOWER(%s)", (name,))
        if cursor.fetchone():
            return _fail("Dịch vụ với tên này đã tồn tại.")

        now = _now_str()
        cursor.execute(
            "INSERT INTO services(name, category, description, price, duration, is_active, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s)",
            (name, category, description, price, duration, is_active, now, now),
        )
        return _ok({"id": cursor.lastrowid}, "Đã thêm dịch vụ mới.")

    def _update_service(self, cursor, data, user):
        service_id = _parse_int(data.get("service_id") or data.get("id"), "Mã dịch vụ", min_value=1)
        cursor.execute("SELECT * FROM services WHERE id=%s", (service_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy dịch vụ.")

        name = str(data.get("name", existing["name"]) or "").strip()
        category = str(data.get("category", existing["category"]) or "").strip().upper()
        description = str(data.get("description", existing.get("description") or "") or "").strip()
        price = (
            _parse_decimal(data.get("price"), "Giá dịch vụ", Decimal("0"))
            if "price" in data and data.get("price") not in (None, "")
            else existing["price"]
        )
        duration = (
            _parse_int(data.get("duration"), "Thời lượng (phút)", min_value=5)
            if "duration" in data and data.get("duration") not in (None, "")
            else existing["duration"]
        )
        is_active = (
            1 if bool(data.get("is_active")) else 0
            if "is_active" in data and data.get("is_active") is not None
            else existing["is_active"]
        )
        if not name:
            return _fail("Tên dịch vụ không được để trống.")

        cursor.execute("SELECT id FROM services WHERE LOWER(name)=LOWER(%s) AND id<>%s", (name, service_id))
        if cursor.fetchone():
            return _fail("Đã có dịch vụ khác sử dụng tên này.")

        cursor.execute(
            "UPDATE services SET name=%s, category=%s, description=%s, price=%s, duration=%s, "
            "is_active=%s, updated_at=%s WHERE id=%s",
            (name, category, description, price, duration, is_active, _now_str(), service_id),
        )
        return _ok({"id": service_id}, "Cập nhật dịch vụ và giá thành công.")

    def _toggle_service_status(self, cursor, data, user):
        service_id = _parse_int(data.get("service_id") or data.get("id"), "Mã dịch vụ", min_value=1)
        cursor.execute("SELECT id, is_active FROM services WHERE id=%s", (service_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy dịch vụ.")
        if "is_active" in data and data.get("is_active") is not None:
            new_state = 1 if bool(data.get("is_active")) else 0
        else:
            new_state = 0 if existing["is_active"] else 1
        cursor.execute(
            "UPDATE services SET is_active=%s, updated_at=%s WHERE id=%s",
            (new_state, _now_str(), service_id),
        )
        return _ok({"id": service_id, "is_active": new_state}, "Đã cập nhật trạng thái dịch vụ.")

    # ==========================================================
    # 4. THEO DÕI HOẠT ĐỘNG VÀ CÔNG VIỆC
    # ==========================================================

    def _operations_overview(self, cursor, data, user):
        cursor.execute(
            "SELECT a.id, a.service_name, a.appointment_datetime, a.status, a.reason, "
            "p.full_name AS patient_name, p.patient_code, "
            "u.username AS doctor_username, u.first_name AS doctor_first_name, u.last_name AS doctor_last_name "
            "FROM appointments a "
            "JOIN patients p ON p.id=a.patient_id "
            "JOIN users u ON u.id=a.doctor_id "
            "ORDER BY a.appointment_datetime DESC LIMIT 50"
        )
        appointments = cursor.fetchall()
        for row in appointments:
            row["doctor_name"] = " ".join(
                p for p in [row.pop("doctor_last_name", None), row.pop("doctor_first_name", None)] if p
            ).strip() or row.get("doctor_username", "")

        tasks_res = self._list_tasks(cursor, {}, user)
        prep_tasks = []
        try:
            cursor.execute(
                "SELECT id, appointment_id, assistant_id, task_name, status, note, created_at "
                "FROM assistant_preparation_tasks ORDER BY created_at DESC LIMIT 30"
            )
            prep_tasks = cursor.fetchall()
        except Exception:
            prep_tasks = []

        return _ok(
            {
                "appointments": appointments,
                "operational_tasks": tasks_res["data"],
                "assistant_preparation_tasks": prep_tasks,
            },
            "Đã tải dữ liệu theo dõi hoạt động và công việc.",
        )

    def _list_tasks(self, cursor, data, user):
        sql = (
            "SELECT t.id, t.title, t.description, t.assigned_to_employee_id, t.created_by, "
            "t.priority, t.status, t.due_date, t.created_at, t.updated_at, "
            "e.full_name AS assignee_name, e.employee_code AS assignee_code, "
            "u.username AS creator_username "
            "FROM operational_tasks t "
            "LEFT JOIN employees e ON e.id=t.assigned_to_employee_id "
            "JOIN users u ON u.id=t.created_by WHERE 1=1"
        )
        params = []
        if user.get("role") in HR_ADMIN_STAFF_ROLES:
            own_employee = _admin_staff_employee(cursor, user)
            if not own_employee:
                return _ok([], "Tài khoản chưa được liên kết hồ sơ nhân viên.")
            sql += " AND t.assigned_to_employee_id=%s"
            params.append(own_employee["id"])
        status = str(data.get("status") or "").strip().upper()
        if status:
            sql += " AND t.status=%s"
            params.append(status)
        priority = str(data.get("priority") or "").strip().upper()
        if priority:
            sql += " AND t.priority=%s"
            params.append(priority)
        assignee_id = _parse_int(data.get("assigned_to_employee_id"), "Nhân viên", min_value=1, allow_none=True)
        if assignee_id:
            sql += " AND t.assigned_to_employee_id=%s"
            params.append(assignee_id)
        search = str(data.get("search") or "").strip()
        if search:
            sql += " AND (t.title LIKE %s OR t.description LIKE %s)"
            term = f"%{search}%"
            params.extend([term, term])
        sql += " ORDER BY t.created_at DESC, t.id DESC"
        cursor.execute(sql, params)
        return _ok(cursor.fetchall(), "Đã tải danh sách công việc.")

    def _create_task(self, cursor, data, user):
        title = str(data.get("title") or "").strip()
        description = str(data.get("description") or "").strip()
        assignee_id = _parse_int(data.get("assigned_to_employee_id"), "Nhân viên phụ trách", min_value=1, allow_none=True)
        priority = str(data.get("priority") or "MEDIUM").strip().upper()
        status = str(data.get("status") or "PENDING").strip().upper()
        due_date = _parse_optional_datetime(data.get("due_date"), "Hạn hoàn thành")

        if not title:
            return _fail("Vui lòng nhập tiêu đề công việc.")
        if priority not in VALID_TASK_PRIORITIES:
            return _fail("Mức độ ưu tiên không hợp lệ.")
        if status not in VALID_TASK_STATUSES:
            return _fail("Trạng thái công việc không hợp lệ.")
        if assignee_id:
            cursor.execute("SELECT id FROM employees WHERE id=%s", (assignee_id,))
            if not cursor.fetchone():
                return _fail("Nhân viên được giao việc không tồn tại.")

        now = _now_str()
        cursor.execute(
            "INSERT INTO operational_tasks(title, description, assigned_to_employee_id, created_by, "
            "priority, status, due_date, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (title, description, assignee_id, user["id"], priority, status, due_date, now, now),
        )
        return _ok({"id": cursor.lastrowid}, "Đã tạo công việc mới.")

    def _update_task(self, cursor, data, user):
        task_id = _parse_int(data.get("task_id") or data.get("id"), "Mã công việc", min_value=1)
        cursor.execute("SELECT * FROM operational_tasks WHERE id=%s", (task_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy công việc.")

        if user.get("role") in HR_ADMIN_STAFF_ROLES:
            own_employee = _admin_staff_employee(cursor, user)
            if not own_employee or existing.get("assigned_to_employee_id") != own_employee["id"]:
                return _fail("Bạn chỉ được cập nhật trạng thái công việc được giao cho mình.")
            status = str(data.get("status", existing["status"]) or "").strip().upper()
            if status not in {"PENDING", "IN_PROGRESS", "COMPLETED"}:
                return _fail("Trạng thái công việc không hợp lệ.")
            cursor.execute(
                "UPDATE operational_tasks SET status=%s, updated_at=%s WHERE id=%s",
                (status, _now_str(), task_id),
            )
            return _ok({"id": task_id}, "Đã cập nhật trạng thái công việc.")

        title = str(data.get("title", existing["title"]) or "").strip()
        description = str(data.get("description", existing.get("description") or "") or "").strip()
        assignee_id = (
            _parse_int(data.get("assigned_to_employee_id"), "Nhân viên phụ trách", min_value=1, allow_none=True)
            if "assigned_to_employee_id" in data
            else existing.get("assigned_to_employee_id")
        )
        priority = str(data.get("priority", existing["priority"]) or "").strip().upper()
        status = str(data.get("status", existing["status"]) or "").strip().upper()
        due_date = (
            _parse_optional_datetime(data.get("due_date"), "Hạn hoàn thành")
            if "due_date" in data
            else existing.get("due_date")
        )
        if not title:
            return _fail("Tiêu đề công việc không được để trống.")
        if priority not in VALID_TASK_PRIORITIES:
            return _fail("Mức độ ưu tiên không hợp lệ.")
        if status not in VALID_TASK_STATUSES:
            return _fail("Trạng thái công việc không hợp lệ.")
        if assignee_id:
            cursor.execute("SELECT id FROM employees WHERE id=%s", (assignee_id,))
            if not cursor.fetchone():
                return _fail("Nhân viên được giao việc không tồn tại.")

        cursor.execute(
            "UPDATE operational_tasks SET title=%s, description=%s, assigned_to_employee_id=%s, "
            "priority=%s, status=%s, due_date=%s, updated_at=%s WHERE id=%s",
            (title, description, assignee_id, priority, status, due_date, _now_str(), task_id),
        )
        return _ok({"id": task_id}, "Cập nhật công việc thành công.")

    def _delete_task(self, cursor, data, user):
        task_id = _parse_int(data.get("task_id") or data.get("id"), "Mã công việc", min_value=1)
        cursor.execute("DELETE FROM operational_tasks WHERE id=%s", (task_id,))
        if not cursor.rowcount:
            return _fail("Không tìm thấy công việc.")
        return _ok(None, "Đã xóa công việc.")

    # ==========================================================
    # 5. QUẢN LÝ VẬT TƯ VÀ PHÊ DUYỆT ĐỀ XUẤT MUA SẮM
    # ==========================================================

    def _list_supplies(self, cursor, data, user):
        sql = (
            "SELECT id, supply_code, name, category, unit, quantity, min_quantity, "
            "unit_price, supplier_name, status, note, created_at, updated_at FROM supplies WHERE 1=1"
        )
        params = []
        search = str(data.get("search") or "").strip()
        if search:
            sql += " AND (name LIKE %s OR supply_code LIKE %s OR supplier_name LIKE %s)"
            term = f"%{search}%"
            params.extend([term, term, term])
        category = str(data.get("category") or "").strip()
        if category:
            sql += " AND category=%s"
            params.append(category)
        status = str(data.get("status") or "").strip().upper()
        if status:
            sql += " AND status=%s"
            params.append(status)
        sql += " ORDER BY id DESC"
        cursor.execute(sql, params)
        return _ok(cursor.fetchall(), "Đã tải danh sách vật tư.")

    def _create_supply(self, cursor, data, user):
        supply_code = str(data.get("supply_code") or "").strip().upper()
        name = str(data.get("name") or "").strip()
        category = str(data.get("category") or "Vật tư tiêu hao").strip()
        unit = str(data.get("unit") or "Cái").strip()
        quantity = _parse_int(data.get("quantity", 0), "Số lượng tồn", min_value=0)
        min_quantity = _parse_int(data.get("min_quantity", 10), "Ngưỡng tối thiểu", min_value=0)
        unit_price = _parse_decimal(data.get("unit_price", 0), "Đơn giá", Decimal("0"), Decimal("0"))
        supplier_name = str(data.get("supplier_name") or "").strip()
        note = str(data.get("note") or "").strip()
        requested_status = str(data.get("status") or "").strip().upper() or None

        if not name:
            return _fail("Vui lòng nhập tên vật tư.")
        if not supply_code:
            supply_code = "VT" + secrets.token_hex(3).upper()
        cursor.execute("SELECT id FROM supplies WHERE supply_code=%s", (supply_code,))
        if cursor.fetchone():
            return _fail("Mã vật tư đã tồn tại.")

        status = _compute_supply_status(quantity, min_quantity, requested_status)
        now = _now_str()
        cursor.execute(
            "INSERT INTO supplies(supply_code, name, category, unit, quantity, min_quantity, "
            "unit_price, supplier_name, status, note, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (
                supply_code,
                name,
                category,
                unit,
                quantity,
                min_quantity,
                unit_price,
                supplier_name,
                status,
                note or None,
                now,
                now,
            ),
        )
        return _ok({"id": cursor.lastrowid, "supply_code": supply_code, "status": status}, "Đã thêm vật tư mới.")

    def _update_supply(self, cursor, data, user):
        supply_id = _parse_int(data.get("supply_id") or data.get("id"), "Mã vật tư", min_value=1)
        cursor.execute("SELECT * FROM supplies WHERE id=%s", (supply_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy vật tư.")

        name = str(data.get("name", existing["name"]) or "").strip()
        category = str(data.get("category", existing["category"]) or "").strip()
        unit = str(data.get("unit", existing["unit"]) or "").strip()
        quantity = (
            _parse_int(data.get("quantity"), "Số lượng tồn", min_value=0)
            if "quantity" in data and data.get("quantity") not in (None, "")
            else int(existing["quantity"])
        )
        min_quantity = (
            _parse_int(data.get("min_quantity"), "Ngưỡng tối thiểu", min_value=0)
            if "min_quantity" in data and data.get("min_quantity") not in (None, "")
            else int(existing["min_quantity"])
        )
        unit_price = (
            _parse_decimal(data.get("unit_price"), "Đơn giá", Decimal("0"))
            if "unit_price" in data and data.get("unit_price") not in (None, "")
            else existing["unit_price"]
        )
        supplier_name = str(data.get("supplier_name", existing.get("supplier_name") or "") or "").strip()
        note = str(data.get("note", existing.get("note") or "") or "").strip()
        requested_status = str(data.get("status") or "").strip().upper() or None
        if requested_status and requested_status not in VALID_SUPPLY_STATUSES:
            return _fail("Trạng thái vật tư không hợp lệ.")
        if not name or not unit:
            return _fail("Tên vật tư và đơn vị tính không được để trống.")

        status = _compute_supply_status(quantity, min_quantity, requested_status)
        cursor.execute(
            "UPDATE supplies SET name=%s, category=%s, unit=%s, quantity=%s, min_quantity=%s, "
            "unit_price=%s, supplier_name=%s, status=%s, note=%s, updated_at=%s WHERE id=%s",
            (name, category, unit, quantity, min_quantity, unit_price, supplier_name, status, note or None, _now_str(), supply_id),
        )
        return _ok({"id": supply_id, "status": status}, "Cập nhật vật tư thành công.")

    def _adjust_supply_stock(self, cursor, data, user):
        supply_id = _parse_int(data.get("supply_id") or data.get("id"), "Mã vật tư", min_value=1)
        delta = _parse_int(data.get("delta"), "Số lượng điều chỉnh")
        if delta == 0:
            return _fail("Số lượng điều chỉnh phải khác 0.")

        cursor.execute("SELECT * FROM supplies WHERE id=%s", (supply_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy vật tư.")

        new_quantity = int(existing["quantity"]) + delta
        if new_quantity < 0:
            return _fail("Số lượng tồn kho sau điều chỉnh không thể âm.")

        status = _compute_supply_status(
            new_quantity,
            int(existing["min_quantity"]),
            existing["status"] if existing["status"] == "DISCONTINUED" else None,
        )
        note = str(data.get("note") or existing.get("note") or "").strip()
        cursor.execute(
            "UPDATE supplies SET quantity=%s, status=%s, note=%s, updated_at=%s WHERE id=%s",
            (new_quantity, status, note or None, _now_str(), supply_id),
        )
        return _ok({"id": supply_id, "quantity": new_quantity, "status": status}, "Đã điều chỉnh tồn kho vật tư.")

    def _list_purchase_requests(self, cursor, data, user):
        sql = (
            "SELECT pr.id, pr.request_code, pr.supply_id, pr.item_name, pr.category, pr.unit, "
            "pr.requested_quantity, pr.estimated_unit_price, pr.total_estimated_cost, pr.reason, "
            "pr.urgency, pr.status, pr.requested_by, pr.reviewed_by, pr.review_note, pr.reviewed_at, "
            "pr.created_at, pr.updated_at, "
            "req.username AS requester_username, req.first_name AS req_first, req.last_name AS req_last, "
            "rev.username AS reviewer_username, rev.first_name AS rev_first, rev.last_name AS rev_last "
            "FROM purchase_requests pr "
            "JOIN users req ON req.id=pr.requested_by "
            "LEFT JOIN users rev ON rev.id=pr.reviewed_by WHERE 1=1"
        )
        params = []
        status = str(data.get("status") or "").strip().upper()
        if status:
            sql += " AND pr.status=%s"
            params.append(status)
        urgency = str(data.get("urgency") or "").strip().upper()
        if urgency:
            sql += " AND pr.urgency=%s"
            params.append(urgency)
        search = str(data.get("search") or "").strip()
        if search:
            sql += " AND (pr.item_name LIKE %s OR pr.request_code LIKE %s)"
            term = f"%{search}%"
            params.extend([term, term])
        sql += " ORDER BY pr.created_at DESC, pr.id DESC"
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        for row in rows:
            req_name = " ".join(p for p in [row.pop("req_last", None), row.pop("req_first", None)] if p).strip()
            rev_name = " ".join(p for p in [row.pop("rev_last", None), row.pop("rev_first", None)] if p).strip()
            row["requester_name"] = req_name or row.get("requester_username", "")
            row["reviewer_name"] = rev_name or row.get("reviewer_username") or ""
        return _ok(rows, "Đã tải danh sách đề xuất mua sắm.")

    def _create_purchase_request(self, cursor, data, user):
        supply_id = _parse_int(data.get("supply_id"), "Vật tư", min_value=1, allow_none=True)
        item_name = str(data.get("item_name") or "").strip()
        category = str(data.get("category") or "Vật tư tiêu hao").strip()
        unit = str(data.get("unit") or "Cái").strip()
        requested_quantity = _parse_int(data.get("requested_quantity"), "Số lượng đề xuất", min_value=1)
        estimated_unit_price = _parse_decimal(data.get("estimated_unit_price", 0), "Đơn giá dự kiến", Decimal("0"), Decimal("0"))
        reason = str(data.get("reason") or "").strip()
        urgency = str(data.get("urgency") or "NORMAL").strip().upper()

        if supply_id:
            cursor.execute("SELECT id, name, category, unit, unit_price FROM supplies WHERE id=%s", (supply_id,))
            supply = cursor.fetchone()
            if not supply:
                return _fail("Vật tư liên kết không tồn tại.")
            if not item_name:
                item_name = supply["name"]
            if not data.get("category"):
                category = supply["category"]
            if not data.get("unit"):
                unit = supply["unit"]
            if data.get("estimated_unit_price") in (None, ""):
                estimated_unit_price = Decimal(str(supply["unit_price"] or 0))

        if not item_name or not reason:
            return _fail("Vui lòng nhập tên vật tư và lý do đề xuất mua sắm.")
        if urgency not in VALID_URGENCY_LEVELS:
            return _fail("Mức độ khẩn cấp không hợp lệ.")

        total_estimated_cost = estimated_unit_price * Decimal(requested_quantity)
        request_code = "DX" + secrets.token_hex(3).upper()
        now = _now_str()
        cursor.execute(
            "INSERT INTO purchase_requests(request_code, supply_id, item_name, category, unit, "
            "requested_quantity, estimated_unit_price, total_estimated_cost, reason, urgency, "
            "status, requested_by, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'PENDING', %s, %s, %s)",
            (
                request_code,
                supply_id,
                item_name,
                category,
                unit,
                requested_quantity,
                estimated_unit_price,
                total_estimated_cost,
                reason,
                urgency,
                user["id"],
                now,
                now,
            ),
        )
        return _ok({"id": cursor.lastrowid, "request_code": request_code}, "Đã gửi đề xuất mua sắm.")

    def _review_purchase_request(self, cursor, data, user):
        request_id = _parse_int(data.get("request_id") or data.get("id"), "Mã đề xuất", min_value=1)
        new_status = str(data.get("status") or "").strip().upper()
        review_note = str(data.get("review_note") or "").strip()

        if new_status not in {"APPROVED", "REJECTED", "PURCHASED"}:
            return _fail("Trạng thái phê duyệt không hợp lệ.")

        cursor.execute("SELECT * FROM purchase_requests WHERE id=%s", (request_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy đề xuất mua sắm.")

        current_status = existing["status"]
        valid_transitions = {
            "PENDING": {"APPROVED", "REJECTED"},
            "APPROVED": {"PURCHASED", "REJECTED"},
        }
        if new_status not in valid_transitions.get(current_status, set()):
            return _fail(f"Không thể chuyển trạng thái đề xuất từ {current_status} sang {new_status}.")

        if new_status == "REJECTED" and not review_note:
            return _fail("Vui lòng nhập lý do từ chối đề xuất mua sắm.")

        now = _now_str()
        cursor.execute(
            "UPDATE purchase_requests SET status=%s, reviewed_by=%s, review_note=%s, "
            "reviewed_at=%s, updated_at=%s WHERE id=%s",
            (new_status, user["id"], review_note or None, now, now, request_id),
        )

        # Khi đánh dấu đã mua (PURCHASED), tự động nhập kho vật tư.
        if new_status == "PURCHASED":
            qty = int(existing["requested_quantity"])
            if existing.get("supply_id"):
                cursor.execute("SELECT id, quantity, min_quantity, status FROM supplies WHERE id=%s", (existing["supply_id"],))
                supply = cursor.fetchone()
                if supply:
                    updated_qty = int(supply["quantity"]) + qty
                    supply_status = _compute_supply_status(updated_qty, int(supply["min_quantity"]))
                    cursor.execute(
                        "UPDATE supplies SET quantity=%s, status=%s, updated_at=%s WHERE id=%s",
                        (updated_qty, supply_status, now, supply["id"]),
                    )
            else:
                new_code = "VT" + secrets.token_hex(3).upper()
                supply_status = _compute_supply_status(qty, 10)
                cursor.execute(
                    "INSERT INTO supplies(supply_code, name, category, unit, quantity, min_quantity, "
                    "unit_price, supplier_name, status, note, created_at, updated_at) "
                    "VALUES(%s, %s, %s, %s, %s, 10, %s, '', %s, %s, %s, %s)",
                    (
                        new_code,
                        existing["item_name"],
                        existing["category"],
                        existing["unit"],
                        qty,
                        existing["estimated_unit_price"],
                        supply_status,
                        f"Nhập từ đề xuất {existing['request_code']}",
                        now,
                        now,
                    ),
                )

        return _ok({"id": request_id, "status": new_status}, "Đã cập nhật phê duyệt đề xuất mua sắm.")

    def _list_assistant_equipment_reports(self, cursor, data, user):
        cursor.execute(
            "SELECT r.id,r.assistant_id,u.username AS assistant_username,"
            "r.appointment_id,r.equipment_name,r.report_type,r.quantity,"
            "r.description,r.status,r.resolution_note,r.created_at,r.updated_at "
            "FROM assistant_equipment_reports r "
            "JOIN users u ON u.id=r.assistant_id "
            "ORDER BY r.created_at DESC,r.id DESC LIMIT 500"
        )
        return _ok(cursor.fetchall(), "Đã tải báo cáo dụng cụ của phụ tá.")

    def _update_assistant_equipment_report(self, cursor, data, user):
        report_id = _parse_int(data.get("report_id") or data.get("id"), "Mã báo cáo", min_value=1)
        status = str(data.get("status") or "").strip().upper()
        note = str(data.get("resolution_note") or "").strip()
        allowed_statuses = {"PENDING", "PROCESSING", "RESOLVED", "REJECTED"}
        if status not in allowed_statuses:
            return _fail("Trạng thái báo cáo dụng cụ không hợp lệ.")
        if len(note) > 2000:
            return _fail("Ghi chú xử lý không được vượt quá 2000 ký tự.")
        if status == "REJECTED" and not note:
            return _fail("Vui lòng nhập lý do từ chối báo cáo.")

        cursor.execute(
            "SELECT status FROM assistant_equipment_reports WHERE id=%s FOR UPDATE",
            (report_id,),
        )
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy báo cáo dụng cụ.")
        transitions = {
            "PENDING": {"PENDING", "PROCESSING", "RESOLVED", "REJECTED"},
            "PROCESSING": {"PROCESSING", "RESOLVED", "REJECTED"},
        }
        current_status = str(existing.get("status") or "").upper()
        if status not in transitions.get(current_status, set()):
            return _fail(f"Không thể chuyển báo cáo từ {current_status} sang {status}.")

        cursor.execute(
            "UPDATE assistant_equipment_reports SET status=%s,resolution_note=%s,"
            "updated_at=NOW() WHERE id=%s AND status=%s",
            (status, note or None, report_id, current_status),
        )
        if not cursor.rowcount:
            return _fail("Báo cáo vừa được cập nhật. Vui lòng tải lại danh sách.")
        return _ok({"id": report_id, "status": status}, "Đã cập nhật báo cáo dụng cụ.")

    def _list_assistant_equipment_handovers(self, cursor, data, user):
        cursor.execute(
            "SELECT h.id,h.assistant_id,u.username AS assistant_username,"
            "h.appointment_id,h.handover_date,h.receiver_name,h.handover_note,"
            "h.status,h.confirmed_at,h.created_at,i.id AS item_id,"
            "i.equipment_name,i.quantity,i.condition_status,i.note AS item_note "
            "FROM assistant_equipment_handover h "
            "JOIN users u ON u.id=h.assistant_id "
            "LEFT JOIN assistant_equipment_handover_items i ON i.handover_id=h.id "
            "ORDER BY h.created_at DESC,h.id DESC,i.id"
        )
        handovers = []
        by_id = {}
        for row in cursor.fetchall():
            handover_id = row["id"]
            handover = by_id.get(handover_id)
            if handover is None:
                handover = {
                    key: row.get(key)
                    for key in (
                        "id", "assistant_id", "assistant_username", "appointment_id",
                        "handover_date", "receiver_name", "handover_note", "status",
                        "confirmed_at", "created_at",
                    )
                }
                handover["items"] = []
                by_id[handover_id] = handover
                handovers.append(handover)
            if row.get("item_id") is not None:
                handover["items"].append({
                    "id": row["item_id"],
                    "equipment_name": row.get("equipment_name"),
                    "quantity": row.get("quantity"),
                    "condition_status": row.get("condition_status"),
                    "note": row.get("item_note"),
                })
        return _ok(handovers, "Đã tải lịch sử bàn giao dụng cụ.")

    def _list_assistant_supply_reports(self, cursor, data, user):
        cursor.execute(
            "SELECT r.id,r.assistant_id,u.username AS assistant_username,"
            "r.supply_name,r.current_quantity,r.minimum_quantity,"
            "r.requested_quantity,r.unit,r.report_type,r.description,"
            "r.status,r.resolution_note,r.created_at,r.updated_at "
            "FROM assistant_supply_reports r "
            "JOIN users u ON u.id=r.assistant_id "
            "ORDER BY r.created_at DESC,r.id DESC LIMIT 500"
        )
        return _ok(cursor.fetchall(), "Đã tải báo cáo vật tư của phụ tá.")

    def _update_assistant_supply_report(self, cursor, data, user):
        report_id = _parse_int(data.get("report_id") or data.get("id"), "Mã báo cáo", min_value=1)
        status = str(data.get("status") or "").strip().upper()
        note = str(data.get("resolution_note") or "").strip()
        allowed_statuses = {"PENDING", "PROCESSING", "COMPLETED", "REJECTED"}
        if status not in allowed_statuses:
            return _fail("Trạng thái báo cáo vật tư không hợp lệ.")
        if len(note) > 2000:
            return _fail("Ghi chú xử lý không được vượt quá 2000 ký tự.")
        if status == "REJECTED" and not note:
            return _fail("Vui lòng nhập lý do từ chối báo cáo.")

        cursor.execute(
            "SELECT status FROM assistant_supply_reports WHERE id=%s FOR UPDATE",
            (report_id,),
        )
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy báo cáo vật tư.")
        transitions = {
            "PENDING": {"PENDING", "PROCESSING", "COMPLETED", "REJECTED"},
            "PROCESSING": {"PROCESSING", "COMPLETED", "REJECTED"},
        }
        current_status = str(existing.get("status") or "").upper()
        if status not in transitions.get(current_status, set()):
            return _fail(f"Không thể chuyển báo cáo từ {current_status} sang {status}.")

        cursor.execute(
            "UPDATE assistant_supply_reports SET status=%s,resolution_note=%s,"
            "updated_at=NOW() WHERE id=%s AND status=%s",
            (status, note or None, report_id, current_status),
        )
        if not cursor.rowcount:
            return _fail("Báo cáo vừa được cập nhật. Vui lòng tải lại danh sách.")
        return _ok({"id": report_id, "status": status}, "Đã cập nhật báo cáo vật tư.")

    # ==========================================================
    # 6. BÁO CÁO TÌNH HÌNH NHÂN SỰ & ĐIỀU HÀNH
    # ==========================================================

    def _hr_report(self, cursor, data, user):
        cursor.execute(
            "SELECT COUNT(*) AS total_employees, "
            "SUM(CASE WHEN contract_status='ACTIVE' THEN 1 ELSE 0 END) AS active_count, "
            "SUM(CASE WHEN contract_status='PROBATION' THEN 1 ELSE 0 END) AS probation_count, "
            "SUM(CASE WHEN contract_status='RESIGNED' THEN 1 ELSE 0 END) AS resigned_count, "
            "SUM(CASE WHEN contract_status='SUSPENDED' THEN 1 ELSE 0 END) AS suspended_count, "
            "COALESCE(SUM(CASE WHEN contract_status IN ('ACTIVE','PROBATION') THEN base_salary ELSE 0 END), 0) AS total_payroll "
            "FROM employees"
        )
        summary = cursor.fetchone() or {}

        cursor.execute(
            "SELECT department, COUNT(*) AS total_count, "
            "SUM(CASE WHEN contract_status='ACTIVE' THEN 1 ELSE 0 END) AS active_count, "
            "SUM(CASE WHEN contract_status='PROBATION' THEN 1 ELSE 0 END) AS probation_count, "
            "COALESCE(SUM(CASE WHEN contract_status IN ('ACTIVE','PROBATION') THEN base_salary ELSE 0 END), 0) AS department_payroll "
            "FROM employees GROUP BY department ORDER BY total_count DESC, department ASC"
        )
        by_department = cursor.fetchall()

        cursor.execute(
            "SELECT employment_type, COUNT(*) AS total_count "
            "FROM employees GROUP BY employment_type ORDER BY total_count DESC"
        )
        by_employment_type = cursor.fetchall()

        cursor.execute(
            "SELECT e.id, e.employee_code, e.full_name, e.department, e.position_title, e.contract_status, "
            "COUNT(DISTINCT ws.id) AS total_shifts, "
            "SUM(CASE WHEN ws.status='COMPLETED' THEN 1 ELSE 0 END) AS completed_shifts, "
            "SUM(CASE WHEN ws.status='ABSENT' THEN 1 ELSE 0 END) AS absent_shifts "
            "FROM employees e LEFT JOIN work_schedules ws ON ws.employee_id=e.id "
            "GROUP BY e.id, e.employee_code, e.full_name, e.department, e.position_title, e.contract_status "
            "ORDER BY e.id ASC"
        )
        shift_rows = cursor.fetchall()

        cursor.execute(
            "SELECT assigned_to_employee_id AS employee_id, "
            "COUNT(*) AS total_tasks, "
            "SUM(CASE WHEN status='COMPLETED' THEN 1 ELSE 0 END) AS completed_tasks "
            "FROM operational_tasks WHERE assigned_to_employee_id IS NOT NULL "
            "GROUP BY assigned_to_employee_id"
        )
        task_map = {row["employee_id"]: row for row in cursor.fetchall()}

        staff_performance = []
        for row in shift_rows:
            t_info = task_map.get(row["id"], {})
            staff_performance.append(
                {
                    "employee_id": row["id"],
                    "employee_code": row["employee_code"],
                    "full_name": row["full_name"],
                    "department": row["department"],
                    "position_title": row["position_title"],
                    "contract_status": row["contract_status"],
                    "total_shifts": int(row.get("total_shifts") or 0),
                    "completed_shifts": int(row.get("completed_shifts") or 0),
                    "absent_shifts": int(row.get("absent_shifts") or 0),
                    "total_tasks": int(t_info.get("total_tasks") or 0),
                    "completed_tasks": int(t_info.get("completed_tasks") or 0),
                }
            )

        total_shifts = sum(item["total_shifts"] for item in staff_performance)
        completed_shifts = sum(item["completed_shifts"] for item in staff_performance)
        shift_completion_rate = round((completed_shifts / total_shifts) * 100, 1) if total_shifts else 0.0

        return _ok(
            {
                "summary": {
                    "total_employees": int(summary.get("total_employees") or 0),
                    "active_count": int(summary.get("active_count") or 0),
                    "probation_count": int(summary.get("probation_count") or 0),
                    "resigned_count": int(summary.get("resigned_count") or 0),
                    "suspended_count": int(summary.get("suspended_count") or 0),
                    "total_payroll": float(summary.get("total_payroll") or 0),
                    "shift_completion_rate": shift_completion_rate,
                },
                "by_department": by_department,
                "by_employment_type": by_employment_type,
                "staff_performance": staff_performance,
            },
            "Đã tạo báo cáo tình hình nhân sự.",
        )

    def _executive_report(self, cursor, data, user):
        cursor.execute(
            "SELECT a.service_name, COUNT(*) AS booking_count, "
            "SUM(CASE WHEN a.status='COMPLETED' THEN 1 ELSE 0 END) AS completed_count, "
            "SUM(CASE WHEN a.status='CANCELLED' THEN 1 ELSE 0 END) AS cancelled_count, "
            "COALESCE(MAX(s.price), 0) AS unit_price, "
            "COALESCE(SUM(CASE WHEN a.status='COMPLETED' THEN COALESCE(s.price, 0) ELSE 0 END), 0) AS estimated_revenue "
            "FROM appointments a LEFT JOIN services s ON s.name=a.service_name "
            "GROUP BY a.service_name ORDER BY estimated_revenue DESC, booking_count DESC"
        )
        service_revenue = cursor.fetchall()

        cursor.execute(
            "SELECT COUNT(*) AS total_requests, "
            "COALESCE(SUM(CASE WHEN status='PENDING' THEN total_estimated_cost ELSE 0 END), 0) AS pending_cost, "
            "COALESCE(SUM(CASE WHEN status='APPROVED' THEN total_estimated_cost ELSE 0 END), 0) AS approved_cost, "
            "COALESCE(SUM(CASE WHEN status='PURCHASED' THEN total_estimated_cost ELSE 0 END), 0) AS purchased_cost "
            "FROM purchase_requests"
        )
        procurement = cursor.fetchone() or {}

        cursor.execute(
            "SELECT COUNT(*) AS total_items, "
            "SUM(CASE WHEN status IN ('LOW_STOCK','OUT_OF_STOCK') THEN 1 ELSE 0 END) AS alert_items, "
            "COALESCE(SUM(quantity * unit_price), 0) AS inventory_value "
            "FROM supplies WHERE status <> 'DISCONTINUED'"
        )
        inventory = cursor.fetchone() or {}

        cursor.execute("SELECT COUNT(*) AS review_count, COALESCE(AVG(rating), 0) AS average_rating FROM reviews")
        reviews = cursor.fetchone() or {}

        return _ok(
            {
                "service_revenue": service_revenue,
                "procurement": {
                    "total_requests": int(procurement.get("total_requests") or 0),
                    "pending_cost": float(procurement.get("pending_cost") or 0),
                    "approved_cost": float(procurement.get("approved_cost") or 0),
                    "purchased_cost": float(procurement.get("purchased_cost") or 0),
                },
                "inventory": {
                    "total_items": int(inventory.get("total_items") or 0),
                    "alert_items": int(inventory.get("alert_items") or 0),
                    "inventory_value": float(inventory.get("inventory_value") or 0),
                },
                "reviews": {
                    "review_count": int(reviews.get("review_count") or 0),
                    "average_rating": round(float(reviews.get("average_rating") or 0), 2),
                },
            },
            "Đã tạo báo cáo điều hành chủ phòng khám.",
        )

    # ==========================================================
    # 7. QUẢN LÝ HỒ SƠ HÀNH CHÍNH & THÔNG BÁO NỘI BỘ
    # ==========================================================

    def _list_admin_records(self, cursor, data, user):
        sql = (
            "SELECT r.id, r.record_code, r.title, r.record_type, r.employee_id, "
            "r.effective_date, r.expiry_date, r.status, r.content, r.created_by, "
            "r.created_at, r.updated_at, e.full_name AS employee_name, e.employee_code, "
            "u.username AS creator_username "
            "FROM administrative_records r "
            "LEFT JOIN employees e ON e.id=r.employee_id "
            "JOIN users u ON u.id=r.created_by WHERE 1=1"
        )
        params = []
        if user.get("role") in HR_ADMIN_STAFF_ROLES:
            own_employee = _admin_staff_employee(cursor, user)
            if not own_employee:
                return _ok([], "Tài khoản chưa được liên kết hồ sơ nhân viên.")
            # Chỉ xem tài liệu do mình tải lên hoặc tài liệu gắn với hồ sơ của mình.
            sql += " AND (r.created_by=%s OR r.employee_id=%s)"
            params.extend([user["id"], own_employee["id"]])
        record_type = str(data.get("record_type") or "").strip().upper()
        if record_type:
            sql += " AND r.record_type=%s"
            params.append(record_type)
        status = str(data.get("status") or "").strip().upper()
        if status:
            sql += " AND r.status=%s"
            params.append(status)
        search = str(data.get("search") or "").strip()
        if search:
            sql += " AND (r.title LIKE %s OR r.record_code LIKE %s OR r.content LIKE %s)"
            term = f"%{search}%"
            params.extend([term, term, term])
        sql += " ORDER BY r.created_at DESC, r.id DESC"
        cursor.execute(sql, params)
        return _ok(cursor.fetchall(), "Đã tải danh sách hồ sơ hành chính.")

    def _create_admin_record(self, cursor, data, user):
        record_code = str(data.get("record_code") or "").strip().upper()
        title = str(data.get("title") or "").strip()
        record_type = str(data.get("record_type") or "OTHER").strip().upper()
        employee_id = _parse_int(data.get("employee_id"), "Nhân viên liên quan", min_value=1, allow_none=True)
        effective_date = _parse_optional_date(data.get("effective_date"), "Ngày hiệu lực")
        expiry_date = _parse_optional_date(data.get("expiry_date"), "Ngày hết hạn")
        status = str(data.get("status") or "ACTIVE").strip().upper()
        content = str(data.get("content") or "").strip()

        if not title or not content:
            return _fail("Vui lòng nhập tiêu đề và nội dung hồ sơ hành chính.")
        if record_type not in VALID_RECORD_TYPES:
            return _fail("Loại hồ sơ hành chính không hợp lệ.")
        if status not in VALID_RECORD_STATUSES:
            return _fail("Trạng thái hồ sơ không hợp lệ.")
        if effective_date and expiry_date and expiry_date < effective_date:
            return _fail("Ngày hết hạn không được trước ngày hiệu lực.")
        if employee_id:
            cursor.execute("SELECT id FROM employees WHERE id=%s", (employee_id,))
            if not cursor.fetchone():
                return _fail("Nhân viên liên quan không tồn tại.")

        if not record_code:
            record_code = "HS" + secrets.token_hex(3).upper()
        cursor.execute("SELECT id FROM administrative_records WHERE record_code=%s", (record_code,))
        if cursor.fetchone():
            return _fail("Mã hồ sơ hành chính đã tồn tại.")

        now = _now_str()
        cursor.execute(
            "INSERT INTO administrative_records(record_code, title, record_type, employee_id, "
            "effective_date, expiry_date, status, content, created_by, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (record_code, title, record_type, employee_id, effective_date, expiry_date, status, content, user["id"], now, now),
        )
        return _ok({"id": cursor.lastrowid, "record_code": record_code}, "Đã tạo hồ sơ hành chính.")

    def _update_admin_record(self, cursor, data, user):
        record_id = _parse_int(data.get("record_id") or data.get("id"), "Mã hồ sơ", min_value=1)
        cursor.execute("SELECT * FROM administrative_records WHERE id=%s", (record_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy hồ sơ hành chính.")

        title = str(data.get("title", existing["title"]) or "").strip()
        record_type = str(data.get("record_type", existing["record_type"]) or "").strip().upper()
        employee_id = (
            _parse_int(data.get("employee_id"), "Nhân viên liên quan", min_value=1, allow_none=True)
            if "employee_id" in data
            else existing.get("employee_id")
        )
        effective_date = (
            _parse_optional_date(data.get("effective_date"), "Ngày hiệu lực")
            if "effective_date" in data
            else existing.get("effective_date")
        )
        expiry_date = (
            _parse_optional_date(data.get("expiry_date"), "Ngày hết hạn")
            if "expiry_date" in data
            else existing.get("expiry_date")
        )
        status = str(data.get("status", existing["status"]) or "").strip().upper()
        content = str(data.get("content", existing["content"]) or "").strip()

        if not title or not content:
            return _fail("Tiêu đề và nội dung hồ sơ không được để trống.")
        if record_type not in VALID_RECORD_TYPES:
            return _fail("Loại hồ sơ hành chính không hợp lệ.")
        if status not in VALID_RECORD_STATUSES:
            return _fail("Trạng thái hồ sơ không hợp lệ.")
        if effective_date and expiry_date and str(expiry_date) < str(effective_date):
            return _fail("Ngày hết hạn không được trước ngày hiệu lực.")

        cursor.execute(
            "UPDATE administrative_records SET title=%s, record_type=%s, employee_id=%s, "
            "effective_date=%s, expiry_date=%s, status=%s, content=%s, updated_at=%s WHERE id=%s",
            (title, record_type, employee_id, effective_date, expiry_date, status, content, _now_str(), record_id),
        )
        return _ok({"id": record_id}, "Cập nhật hồ sơ hành chính thành công.")

    def _delete_admin_record(self, cursor, data, user):
        record_id = _parse_int(data.get("record_id") or data.get("id"), "Mã hồ sơ", min_value=1)
        cursor.execute("DELETE FROM administrative_records WHERE id=%s", (record_id,))
        if not cursor.rowcount:
            return _fail("Không tìm thấy hồ sơ hành chính.")
        return _ok(None, "Đã xóa hồ sơ hành chính.")

    def _list_announcements(self, cursor, data, user):
        sql = (
            "SELECT a.id, a.title, a.content, a.category, a.target_role, a.is_pinned, "
            "a.status, a.created_by, a.created_at, a.updated_at, "
            "u.username AS author_username, u.first_name, u.last_name "
            "FROM internal_announcements a JOIN users u ON u.id=a.created_by WHERE 1=1"
        )
        params = []
        # Nhân viên hành chính chỉ xem thông báo gửi toàn bộ hoặc riêng nhóm hành chính.
        if user.get("role") in HR_ADMIN_STAFF_ROLES:
            sql += " AND a.target_role IN ('ALL', 'ADMIN_STAFF', 'STAFF')"
        category = str(data.get("category") or "").strip().upper()
        if category:
            sql += " AND a.category=%s"
            params.append(category)
        target_role = str(data.get("target_role") or "").strip().upper()
        if target_role:
            sql += " AND a.target_role=%s"
            params.append(target_role)
        status = str(data.get("status") or "").strip().upper()
        if status:
            sql += " AND a.status=%s"
            params.append(status)
        search = str(data.get("search") or "").strip()
        if search:
            sql += " AND (a.title LIKE %s OR a.content LIKE %s)"
            term = f"%{search}%"
            params.extend([term, term])
        sql += " ORDER BY a.is_pinned DESC, a.created_at DESC, a.id DESC"
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        for row in rows:
            author_name = " ".join(p for p in [row.pop("last_name", None), row.pop("first_name", None)] if p).strip()
            row["author_name"] = author_name or row.get("author_username", "")
        return _ok(rows, "Đã tải danh sách thông báo nội bộ.")

    def _create_announcement(self, cursor, data, user):
        title = str(data.get("title") or "").strip()
        content = str(data.get("content") or "").strip()
        category = str(data.get("category") or "GENERAL").strip().upper()
        target_role = str(data.get("target_role") or "ALL").strip().upper()
        is_pinned = 1 if data.get("is_pinned") else 0
        status = str(data.get("status") or "PUBLISHED").strip().upper()

        if not title or not content:
            return _fail("Vui lòng nhập tiêu đề và nội dung thông báo.")
        if category not in VALID_ANNOUNCEMENT_CATEGORIES:
            return _fail("Phân loại thông báo không hợp lệ.")
        if status not in VALID_ANNOUNCEMENT_STATUSES:
            return _fail("Trạng thái thông báo không hợp lệ.")

        now = _now_str()
        cursor.execute(
            "INSERT INTO internal_announcements(title, content, category, target_role, "
            "is_pinned, status, created_by, created_at, updated_at) "
            "VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (title, content, category, target_role, is_pinned, status, user["id"], now, now),
        )
        return _ok({"id": cursor.lastrowid}, "Đã đăng thông báo nội bộ.")

    def _update_announcement(self, cursor, data, user):
        ann_id = _parse_int(data.get("announcement_id") or data.get("id"), "Mã thông báo", min_value=1)
        cursor.execute("SELECT * FROM internal_announcements WHERE id=%s", (ann_id,))
        existing = cursor.fetchone()
        if not existing:
            return _fail("Không tìm thấy thông báo nội bộ.")

        title = str(data.get("title", existing["title"]) or "").strip()
        content = str(data.get("content", existing["content"]) or "").strip()
        category = str(data.get("category", existing["category"]) or "").strip().upper()
        target_role = str(data.get("target_role", existing["target_role"]) or "").strip().upper()
        is_pinned = 1 if data.get("is_pinned", existing["is_pinned"]) else 0
        status = str(data.get("status", existing["status"]) or "").strip().upper()

        if not title or not content:
            return _fail("Tiêu đề và nội dung thông báo không được để trống.")
        if category not in VALID_ANNOUNCEMENT_CATEGORIES:
            return _fail("Phân loại thông báo không hợp lệ.")
        if status not in VALID_ANNOUNCEMENT_STATUSES:
            return _fail("Trạng thái thông báo không hợp lệ.")

        cursor.execute(
            "UPDATE internal_announcements SET title=%s, content=%s, category=%s, target_role=%s, "
            "is_pinned=%s, status=%s, updated_at=%s WHERE id=%s",
            (title, content, category, target_role, is_pinned, status, _now_str(), ann_id),
        )
        return _ok({"id": ann_id}, "Cập nhật thông báo nội bộ thành công.")

    def _delete_announcement(self, cursor, data, user):
        ann_id = _parse_int(data.get("announcement_id") or data.get("id"), "Mã thông báo", min_value=1)
        cursor.execute("DELETE FROM internal_announcements WHERE id=%s", (ann_id,))
        if not cursor.rowcount:
            return _fail("Không tìm thấy thông báo nội bộ.")
        return _ok(None, "Đã xóa thông báo nội bộ.")
