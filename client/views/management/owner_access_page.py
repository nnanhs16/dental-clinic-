"""C2 - Chủ phòng khám gán vai trò và quyền truy cập; không quản lý vòng đời tài khoản."""
from PySide6.QtWidgets import (QHBoxLayout, QLabel, QComboBox, QCheckBox, QMessageBox,
                               QTableWidget, QVBoxLayout)
from client.views.base.base_page import BasePage
from client.views.management.ui_helpers import ROLE_LABELS, make_button, populate_table, selected_row_id, style_table

ASSIGNABLE_ROLES = ["CLINIC_MANAGER", "HR_ADMIN", "DOCTOR", "DENTAL_ASSISTANT", "RECEPTIONIST", "STAFF"]

class OwnerAccessPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__("Gán vai trò & quyền truy cập", "Chỉ phân quyền nhân viên hiện có. Không tạo, khóa hoặc ngừng tài khoản.", parent)
        self.controller = controller
        self.rows = []
        bar = QHBoxLayout()
        self.role_combo = QComboBox()
        for role in ASSIGNABLE_ROLES:
            self.role_combo.addItem(ROLE_LABELS.get(role, role), role)
        self.role_btn = make_button("Cập nhật vai trò", "primary")
        self.reload_btn = make_button("Làm mới", "secondary")
        self.role_btn.clicked.connect(self.save_role)
        self.reload_btn.clicked.connect(self.load_data)
        bar.addWidget(QLabel("Vai trò mới:")); bar.addWidget(self.role_combo); bar.addWidget(self.role_btn); bar.addStretch(); bar.addWidget(self.reload_btn)
        self.add_layout(bar)
        self.table = QTableWidget()
        style_table(self.table, ["Mã NV", "Họ tên", "Tên đăng nhập", "Phòng ban", "Vai trò", "Trạng thái"])
        self.add_content(self.table)
        self.perm_title = QLabel("Quyền truy cập nhóm chức năng của Quản lý phòng khám")
        self.add_content(self.perm_title)
        self.operations_cb = QCheckBox("Cho phép quản lý công việc vận hành")
        self.inventory_cb = QCheckBox("Cho phép quản lý vật tư và đề xuất mua sắm")
        self.add_content(self.operations_cb); self.add_content(self.inventory_cb)
        save = make_button("Lưu quyền truy cập", "success")
        save.clicked.connect(self.save_permissions)
        self.add_content(save)
        self.table.itemSelectionChanged.connect(self.load_selected_permissions)
        self.load_data()

    def load_data(self):
        res = self.controller.get_owner_permissions()
        if not res["success"]:
            QMessageBox.warning(self, "Phân quyền", res["message"]); return
        self.rows = res["data"].get("employees", [])
        populate_table(self.table, [[r.get("employee_code"), r.get("full_name"), r.get("username"), r.get("department"), ROLE_LABELS.get(r.get("role"), r.get("role")), "Đang hoạt động" if r.get("is_active") else "Ngừng hoạt động"] for r in self.rows], [r.get("employee_id") for r in self.rows])
        if self.rows:
            self.table.selectRow(0)

    def selected(self):
        row_id = selected_row_id(self.table)
        return next((r for r in self.rows if str(r.get("employee_id")) == str(row_id)), None)

    def load_selected_permissions(self):
        row = self.selected()
        if not row: return
        self.role_combo.setCurrentIndex(max(0, self.role_combo.findData(row.get("role"))))
        perms = row.get("permissions") or {}
        self.operations_cb.setChecked(perms.get("operations", True))
        self.inventory_cb.setChecked(perms.get("inventory", True))
        self.operations_cb.setEnabled(row.get("role") == "CLINIC_MANAGER")
        self.inventory_cb.setEnabled(row.get("role") == "CLINIC_MANAGER")

    def save_role(self):
        row = self.selected()
        if not row:
            QMessageBox.information(self, "Phân vai trò", "Hãy chọn nhân viên."); return
        role = self.role_combo.currentData()
        res = self.controller.assign_owner_role(row["employee_id"], role)
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"]); self.load_data()
        else: QMessageBox.warning(self, "Không thành công", res["message"])

    def save_permissions(self):
        row = self.selected()
        if not row:
            QMessageBox.information(self, "Phân quyền", "Hãy chọn nhân viên."); return
        if row.get("role") != "CLINIC_MANAGER":
            QMessageBox.information(self, "Phân quyền", "Hai nhóm quyền này áp dụng cho Quản lý phòng khám."); return
        res = self.controller.save_owner_permissions(row["user_id"], {"operations": self.operations_cb.isChecked(), "inventory": self.inventory_cb.isChecked()})
        if res["success"]:
            QMessageBox.information(self, "Thành công", res["message"]); self.load_data()
        else: QMessageBox.warning(self, "Không thành công", res["message"])
