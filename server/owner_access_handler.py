"""Chủ phòng khám: gán vai trò và quyền truy cập (action `mgmt_owner_*`)."""
from server import management_permissions

ASSIGNABLE_ROLES = ("CLINIC_MANAGER", "HR_ADMIN", "DOCTOR", "DENTAL_ASSISTANT", "RECEPTIONIST", "STAFF")
LOCKED_ROLES = ("SYSTEM_ADMIN", "CLINIC_OWNER", "PATIENT")


def _ok(data=None, message="Thao tác thành công."):
    return {"success": True, "data": data, "message": message}


def dispatch(cursor, action, data, user_id):
    cursor.execute("SELECT role,is_active FROM users WHERE id=%s", (user_id,))
    owner = cursor.fetchone()
    if not owner or not owner["is_active"] or owner["role"] != "CLINIC_OWNER":
        raise PermissionError("Chức năng này chỉ dành cho chủ phòng khám.")

    if action == "mgmt_owner_permissions":
        cursor.execute(
            "SELECT e.id AS employee_id,e.employee_code,e.full_name,e.department,"
            "u.id AS user_id,u.username,u.role,u.is_active "
            "FROM employees e JOIN users u ON u.id=e.user_id "
            "WHERE u.role NOT IN (%s,%s,%s) ORDER BY e.employee_code",
            LOCKED_ROLES,
        )
        employees = list(cursor.fetchall())
        for row in employees:
            row["permissions"] = management_permissions.overrides(cursor, row["user_id"])
        return _ok({"employees": employees}, "Đã tải danh sách phân quyền.")

    if action == "mgmt_owner_assign_role":
        role = str(data.get("role") or "").upper()
        if role not in ASSIGNABLE_ROLES:
            raise ValueError("Vai trò không hợp lệ.")
        cursor.execute(
            "SELECT u.id,u.role FROM employees e JOIN users u ON u.id=e.user_id WHERE e.id=%s",
            (data.get("employee_id"),),
        )
        target = cursor.fetchone()
        if not target or target["role"] in LOCKED_ROLES:
            raise ValueError("Không thể đổi vai trò của tài khoản này.")
        cursor.execute("UPDATE users SET role=%s,updated_at=NOW(6) WHERE id=%s", (role, target["id"]))
        return _ok({"id": target["id"]}, "Đã cập nhật vai trò. Nhân viên cần đăng nhập lại.")

    if action == "mgmt_owner_save_permissions":
        cursor.execute("SELECT id,role FROM users WHERE id=%s", (data.get("user_id"),))
        target = cursor.fetchone()
        if not target or target["role"] != "CLINIC_MANAGER":
            raise ValueError("Chỉ phân quyền cho Quản lý phòng khám.")
        permissions = data.get("permissions") or {}
        cursor.executemany(
            "INSERT INTO management_permissions(user_id,permission_code,allowed,changed_by) "
            "VALUES(%s,%s,%s,%s) ON DUPLICATE KEY UPDATE allowed=VALUES(allowed),"
            "changed_by=VALUES(changed_by),changed_at=NOW(6)",
            [(target["id"], group, int(bool(permissions[group])), user_id)
             for group in management_permissions.GROUPS if group in permissions],
        )
        return _ok({"id": target["id"]}, "Đã lưu quyền truy cập.")

    raise ValueError(f"Chức năng chưa được hỗ trợ: {action}")
