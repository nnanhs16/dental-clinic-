from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QWidget, QVBoxLayout, QMessageBox
from PySide6.QtCore import Qt
from client.views.base.base_page import BasePage

def text_value(value):
    if isinstance(value, dict):
        return str(value.get("name") or value.get("full_name") or value.get("id") or "—")
    return "—" if value is None or value == "" else str(value)

class DashboardPage(BasePage):
    def __init__(self, controller, parent=None):
        super().__init__("Tổng quan bác sĩ", "Tổng hợp lịch hẹn và hồ sơ khám.", parent)
        self.controller = controller
        top = QHBoxLayout()
        self.app_count = QLabel("Lịch hẹn: —")
        self.record_count = QLabel("Hồ sơ: —")
        refresh = QPushButton("Làm mới")
        refresh.clicked.connect(self.load_data)
        top.addWidget(self.app_count)
        top.addWidget(self.record_count)
        top.addStretch()
        top.addWidget(refresh)
        self.add_layout(top)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Mã lịch", "Bệnh nhân", "Ngày giờ", "Trạng thái"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.add_content(self.table)
        self.load_data()

    def load_data(self):
        a = self.controller.get_appointments()
        r = self.controller.get_medical_records()
        if not a["success"]:
            QMessageBox.warning(self, "Lịch hẹn", a["message"])
            appointments = []
        else:
            appointments = a["data"]
        records = r["data"] if r["success"] else []
        self.app_count.setText(f"Lịch hẹn: {len(appointments)}")
        self.record_count.setText(f"Hồ sơ: {len(records)}")
        self.table.setRowCount(len(appointments))
        for row, item in enumerate(appointments):
            item = item if isinstance(item, dict) else {}
            vals = [item.get("id") or item.get("appointment_id"),
                    item.get("patient_name") or item.get("patient") or item.get("patient_id"),
                    item.get("appointment_datetime") or item.get("date_time") or item.get("date"),
                    item.get("status")]
            for col, value in enumerate(vals):
                self.table.setItem(row, col, QTableWidgetItem(text_value(value)))
        self.table.resizeColumnsToContents()
