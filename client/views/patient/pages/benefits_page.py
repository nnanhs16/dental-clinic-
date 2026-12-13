from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QMessageBox
from PySide6.QtCore import Qt

class BenefitsPage(QWidget):
    def __init__(self, socket_service):
        super().__init__()
        self.socket_service = socket_service
        layout = QVBoxLayout(self)
        title = QLabel("Thông báo & quyền lợi thành viên")
        title.setStyleSheet("font-size:23px;font-weight:bold;color:#173B57")
        layout.addWidget(title)
        self.points_label = QLabel("Điểm tích lũy: --")
        self.points_label.setStyleSheet("font-size:18px;font-weight:bold;color:#1E6A8D")
        layout.addWidget(self.points_label)
        self.tier_label = QLabel("Hạng thành viên: --")
        layout.addWidget(self.tier_label)
        self.rule_label = QLabel("Quy đổi: 10.000 VNĐ thanh toán = 1 điểm. Đồng: dưới 500 điểm; Bạc: 500–999 điểm; Vàng: từ 1.000 điểm.")
        self.rule_label.setWordWrap(True)
        layout.addWidget(self.rule_label)
        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.clicked.connect(self.load_data)
        layout.addWidget(self.refresh_button)
        self.notifications = QTableWidget(0, 3)
        self.notifications.setHorizontalHeaderLabels(["Thời gian", "Tiêu đề", "Nội dung"])
        self.notifications.horizontalHeader().setStretchLastSection(True)
        self.notifications.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(QLabel("Thông báo lịch khám"))
        layout.addWidget(self.notifications)
        self.transactions = QTableWidget(0, 4)
        self.transactions.setHorizontalHeaderLabels(["Ngày", "Số tiền", "Điểm", "Nội dung"])
        self.transactions.horizontalHeader().setStretchLastSection(True)
        self.transactions.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(QLabel("Lịch sử tích điểm"))
        layout.addWidget(self.transactions)

    def load_data(self):
        n = self.socket_service.get_patient_notifications()
        if n.get("success"):
            rows = n.get("data") or []
            self.notifications.setRowCount(len(rows))
            for i, row in enumerate(rows):
                vals = [str(row.get("created_at") or ""), row.get("title", ""), row.get("content", "")]
                for j, value in enumerate(vals): self.notifications.setItem(i, j, QTableWidgetItem(str(value)))
        l = self.socket_service.get_patient_loyalty()
        if l.get("success"):
            data = l.get("data") or {}
            self.points_label.setText(f"Điểm tích lũy: {data.get('points', 0)}")
            tiers = {"DONG":"Đồng", "BAC":"Bạc", "VANG":"Vàng"}
            self.tier_label.setText(f"Hạng thành viên: {tiers.get(data.get('tier'), data.get('tier','Đồng'))}")
            tx = data.get("transactions") or []
            self.transactions.setRowCount(len(tx))
            for i, row in enumerate(tx):
                vals = [row.get("created_at", ""), f"{row.get('amount', 0):,} VNĐ", row.get("points", 0), row.get("description", "")]
                for j, value in enumerate(vals): self.transactions.setItem(i, j, QTableWidgetItem(str(value)))
        if not n.get("success") or not l.get("success"):
            QMessageBox.warning(self, "Không tải được dữ liệu", n.get("message") if not n.get("success") else l.get("message", "Lỗi tải dữ liệu"))
