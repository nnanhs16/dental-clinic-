from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QMessageBox, QHeaderView,
    QFrame, QProgressBar, QAbstractItemView, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


class BenefitsPage(QWidget):
    """Trang thông báo lịch khám và quyền lợi thành viên của bệnh nhân."""

    def __init__(self, socket_service):
        super().__init__()
        self.socket_service = socket_service
        self.notification_rows = []
        self.setObjectName("BenefitsPage")
        self.setStyleSheet("""
            QWidget#BenefitsPage { background:#F3F7FA; color:#18344D; font-family:"Segoe UI"; font-size:13px; }
            QWidget#BenefitsContent { background:transparent; }
            QLabel { background:transparent; }
            QLabel#PageTitle { color:#173B57; font-size:25px; font-weight:700; }
            QLabel#PageDescription, QLabel#Muted { color:#71869A; font-size:13px; }
            QFrame#Card { background:#FFFFFF; border:1px solid #E3EBF1; border-radius:13px; }
            QLabel#SectionTitle { color:#173B57; font-size:16px; font-weight:700; }
            QLabel#UnreadBadge { background:#FFF2E5; color:#B45309; border:1px solid #F8D9B8; border-radius:10px; padding:7px 12px; font-weight:700; }
            QPushButton { background:#168C89; color:white; border:none; border-radius:8px; padding:9px 15px; font-weight:600; }
            QPushButton:hover { background:#117875; }
            QTableWidget { background:#FFFFFF; alternate-background-color:#F7FAFC; color:#29465E; border:1px solid #E5EDF3; border-radius:8px; gridline-color:#EDF2F6; selection-background-color:#DDF3F1; selection-color:#173B57; outline:0; }
            QTableWidget::item { padding:8px 7px; border:none; border-bottom:1px solid #EDF2F6; }
            QHeaderView::section { background:#EFF5F8; color:#49657C; border:none; border-bottom:1px solid #E1EAF0; padding:10px 7px; font-weight:700; }
            QProgressBar { background:#E8F0F4; border:none; border-radius:5px; height:9px; }
            QProgressBar::chunk { background:#21A39A; border-radius:5px; }
            QScrollBar:vertical { background:#EDF2F6; width:9px; margin:2px; border-radius:4px; }
            QScrollBar::handle:vertical { background:#C6D4DE; min-height:28px; border-radius:4px; }
        """)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setWidget(self._build_content())
        outer.addWidget(self.scroll)

    def _build_content(self):
        content = QWidget()
        content.setObjectName("BenefitsContent")
        root = QVBoxLayout(content)
        root.setContentsMargins(28, 22, 28, 24)
        root.setSpacing(14)

        title = QLabel("Thông báo & quyền lợi thành viên")
        title.setObjectName("PageTitle")
        root.addWidget(title)

        description = QLabel(
            "Theo dõi xác nhận lịch khám, thay đổi lịch, nhắc lịch tái khám "
            "và điểm tích lũy của bạn."
        )
        description.setObjectName("PageDescription")
        description.setWordWrap(True)
        root.addWidget(description)

        notification_card = QFrame()
        notification_card.setObjectName("Card")
        notification_layout = QVBoxLayout(notification_card)
        notification_layout.setContentsMargins(18, 16, 18, 16)
        notification_layout.setSpacing(10)

        top = QHBoxLayout()
        section = QLabel("Thông báo lịch khám")
        section.setObjectName("SectionTitle")
        top.addWidget(section)
        top.addStretch()
        self.unread_label = QLabel("Chưa đọc: --")
        self.unread_label.setObjectName("UnreadBadge")
        top.addWidget(self.unread_label)
        self.refresh_button = QPushButton("↻  Làm mới")
        self.refresh_button.setCursor(Qt.PointingHandCursor)
        self.refresh_button.clicked.connect(self.load_data)
        top.addWidget(self.refresh_button)
        notification_layout.addLayout(top)

        hint = QLabel("Nhấn đúp vào thông báo chưa đọc để đánh dấu đã đọc.")
        hint.setObjectName("Muted")
        notification_layout.addWidget(hint)

        self.notifications = QTableWidget(0, 4)
        self.notifications.setHorizontalHeaderLabels(["Thời gian", "Tiêu đề", "Nội dung", "Trạng thái"])
        self._configure_table(self.notifications)
        nh = self.notifications.horizontalHeader()
        nh.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        nh.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        nh.setSectionResizeMode(2, QHeaderView.Stretch)
        nh.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.notifications.setMinimumHeight(190)
        self.notifications.setMaximumHeight(300)
        self.notifications.cellDoubleClicked.connect(self.mark_selected_as_read)
        notification_layout.addWidget(self.notifications)
        root.addWidget(notification_card)

        loyalty_card = QFrame()
        loyalty_card.setObjectName("Card")
        loyalty_layout = QVBoxLayout(loyalty_card)
        loyalty_layout.setContentsMargins(18, 16, 18, 16)
        loyalty_layout.setSpacing(11)

        loyalty_title = QLabel("Quyền lợi thành viên")
        loyalty_title.setObjectName("SectionTitle")
        loyalty_layout.addWidget(loyalty_title)

        stats = QHBoxLayout()
        stats.setSpacing(12)
        points_box = QFrame()
        points_box.setStyleSheet("QFrame { background:#EAF7F5; border:1px solid #D3EEEA; border-radius:10px; }")
        points_layout = QVBoxLayout(points_box)
        points_layout.setContentsMargins(15, 12, 15, 12)
        points_layout.setSpacing(5)
        points_caption = QLabel("ĐIỂM TÍCH LŨY")
        points_caption.setStyleSheet("color:#568078;font-size:11px;font-weight:700;")
        points_layout.addWidget(points_caption)
        self.points_label = QLabel("-- điểm")
        self.points_label.setStyleSheet("color:#117875;font-size:24px;font-weight:700;")
        points_layout.addWidget(self.points_label)
        points_box.setMinimumHeight(88)
        stats.addWidget(points_box, 1)

        tier_box = QFrame()
        tier_box.setStyleSheet("QFrame { background:#F2F5FA; border:1px solid #E3EAF1; border-radius:10px; }")
        tier_layout = QVBoxLayout(tier_box)
        tier_layout.setContentsMargins(15, 12, 15, 12)
        tier_layout.setSpacing(5)
        tier_caption = QLabel("HẠNG THÀNH VIÊN")
        tier_caption.setStyleSheet("color:#71869A;font-size:11px;font-weight:700;")
        tier_layout.addWidget(tier_caption)
        self.tier_label = QLabel("Đang tải...")
        self.tier_label.setStyleSheet("color:#29465E;font-size:21px;font-weight:700;")
        tier_layout.addWidget(self.tier_label)
        tier_box.setMinimumHeight(88)
        stats.addWidget(tier_box, 1)
        loyalty_layout.addLayout(stats)

        self.progress_caption = QLabel("Tiến độ lên hạng tiếp theo")
        self.progress_caption.setObjectName("Muted")
        loyalty_layout.addWidget(self.progress_caption)
        self.tier_progress = QProgressBar()
        self.tier_progress.setRange(0, 100)
        self.tier_progress.setValue(0)
        self.tier_progress.setTextVisible(False)
        loyalty_layout.addWidget(self.tier_progress)

        self.rule_label = QLabel(
            "Quy đổi: 10.000 VNĐ thanh toán = 1 điểm. "
            "Đồng: dưới 500 điểm · Bạc: 500–999 điểm · Vàng: từ 1.000 điểm."
        )
        self.rule_label.setObjectName("Muted")
        self.rule_label.setWordWrap(True)
        loyalty_layout.addWidget(self.rule_label)

        transactions_title = QLabel("Lịch sử tích điểm")
        transactions_title.setObjectName("SectionTitle")
        loyalty_layout.addWidget(transactions_title)

        self.transactions = QTableWidget(0, 4)
        self.transactions.setHorizontalHeaderLabels(["Ngày", "Số tiền", "Điểm", "Nội dung"])
        self._configure_table(self.transactions)
        th = self.transactions.horizontalHeader()
        th.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        th.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        th.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        th.setSectionResizeMode(3, QHeaderView.Stretch)
        self.transactions.setMinimumHeight(130)
        self.transactions.setMaximumHeight(230)
        loyalty_layout.addWidget(self.transactions)
        root.addWidget(loyalty_card)
        root.addStretch(1)
        return content

    @staticmethod
    def _configure_table(table):
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setSelectionMode(QAbstractItemView.SingleSelection)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.setAlternatingRowColors(True)
        table.setShowGrid(False)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(40)
        table.horizontalHeader().setHighlightSections(False)
        table.setWordWrap(False)
        table.setSortingEnabled(False)
        table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    @staticmethod
    def _is_read(value):
        return value is True or value == 1 or str(value).strip().lower() in ("1", "true", "yes")

    @staticmethod
    def _display_datetime(value):
        return "" if value is None else str(value).replace("T", " ")

    def load_data(self):
        n = self.socket_service.get_patient_notifications()
        if n.get("success"):
            rows = n.get("data") or []
            self.notification_rows = rows
            unread = sum(1 for row in rows if not self._is_read(row.get("is_read")))
            self.unread_label.setText(f"Chưa đọc: {unread}")
            self.notifications.clearSpans()
            self.notifications.setRowCount(len(rows) if rows else 1)

            if rows:
                for i, row in enumerate(rows):
                    is_read = self._is_read(row.get("is_read"))
                    values = [
                        self._display_datetime(row.get("created_at")),
                        row.get("title") or "",
                        row.get("content") or "",
                        "Đã đọc" if is_read else "Chưa đọc",
                    ]
                    for j, value in enumerate(values):
                        item = QTableWidgetItem(str(value))
                        if not is_read:
                            font = item.font()
                            font.setBold(True)
                            item.setFont(font)
                            item.setForeground(QColor("#24536B"))
                            item.setBackground(QColor("#EAF7F5"))
                        self.notifications.setItem(i, j, item)
                    self.notifications.item(i, 0).setData(Qt.UserRole, row.get("id"))
            else:
                empty = QTableWidgetItem("Bạn chưa có thông báo nào.")
                empty.setTextAlignment(Qt.AlignCenter)
                empty.setForeground(QColor("#8295A5"))
                self.notifications.setItem(0, 0, empty)
                self.notifications.setSpan(0, 0, 1, 4)
            self._fit_table_height(self.notifications, max(1, len(rows)), 40, 44, 300)
        else:
            QMessageBox.warning(self, "Không tải được thông báo", n.get("message", "Có lỗi xảy ra."))

        l = self.socket_service.get_patient_loyalty()
        if l.get("success"):
            data = l.get("data") or {}
            points = int(data.get("points") or 0)
            self.points_label.setText(f"{points:,} điểm")
            tiers = {"DONG": "Đồng", "BAC": "Bạc", "VANG": "Vàng"}
            tier_code = str(data.get("tier") or "DONG").upper()
            self.tier_label.setText(tiers.get(tier_code, data.get("tier") or "Đồng"))

            if points < 500:
                progress = min(100, int(points / 500 * 100))
                self.progress_caption.setText(f"Còn {500 - points:,} điểm để đạt hạng Bạc")
            elif points < 1000:
                progress = min(100, int((points - 500) / 500 * 100))
                self.progress_caption.setText(f"Còn {1000 - points:,} điểm để đạt hạng Vàng")
            else:
                progress = 100
                self.progress_caption.setText("Bạn đã đạt hạng Vàng cao nhất.")
            self.tier_progress.setValue(progress)

            tx = data.get("transactions") or []
            self.transactions.clearSpans()
            self.transactions.setRowCount(len(tx) if tx else 1)
            if tx:
                for i, row in enumerate(tx):
                    amount = row.get("amount") or 0
                    try:
                        amount_text = f"{float(amount):,.0f} VNĐ"
                    except (TypeError, ValueError):
                        amount_text = f"{amount} VNĐ"
                    values = [
                        self._display_datetime(row.get("created_at")),
                        amount_text, str(row.get("points") or 0),
                        row.get("description") or "",
                    ]
                    for j, value in enumerate(values):
                        self.transactions.setItem(i, j, QTableWidgetItem(str(value)))
            else:
                empty = QTableWidgetItem("Chưa có giao dịch tích điểm.")
                empty.setTextAlignment(Qt.AlignCenter)
                empty.setForeground(QColor("#8295A5"))
                self.transactions.setItem(0, 0, empty)
                self.transactions.setSpan(0, 0, 1, 4)
            self._fit_table_height(self.transactions, max(1, len(tx)), 40, 44, 230)
        else:
            QMessageBox.warning(self, "Không tải được quyền lợi", l.get("message", "Có lỗi tải dữ liệu."))

    @staticmethod
    def _fit_table_height(table, rows, row_height, header_height, maximum):
        height = min(maximum, header_height + rows * row_height + 4)
        table.setMinimumHeight(min(height, maximum))
        table.setMaximumHeight(maximum)
        table.setFixedHeight(height)

    def mark_selected_as_read(self, row, column):
        if row < 0 or row >= len(self.notification_rows):
            return
        item = self.notifications.item(row, 0)
        notification_id = item.data(Qt.UserRole) if item else None
        if not notification_id:
            return
        current = self.notification_rows[row]
        if self._is_read(current.get("is_read")):
            return
        result = self.socket_service.mark_patient_notification_read(notification_id)
        if result.get("success"):
            current["is_read"] = 1
            self.load_data()
        else:
            QMessageBox.warning(
                self, "Không cập nhật được",
                result.get("message", "Không thể đánh dấu đã đọc.")
            )
