from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QDateEdit,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QFrame,
)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtGui import QColor, QFont


class AccountingDashboard(QWidget):
    """Trang tổng quan doanh thu kế toán."""

    filter_requested = Signal(str, str)

    def __init__(self):
        super().__init__()
        self.setObjectName("AccountingDashboard")
        self.setup_ui()
        self.set_default_dates()

    def setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(5, 5, 5, 5)
        root.setSpacing(16)

        title = QLabel("Tổng quan doanh thu")
        title.setFont(QFont("Segoe UI", 21, QFont.Weight.Bold))
        title.setStyleSheet("color: #193456;")

        description = QLabel(
            "Theo dõi doanh thu, tiền đã thu và công nợ của phòng khám."
        )
        description.setStyleSheet("color: #718096; font-size: 13px;")
        root.addWidget(title)
        root.addWidget(description)

        # Bộ lọc ngày
        filter_frame = QFrame()
        filter_frame.setObjectName("FilterFrame")
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(14, 12, 14, 12)
        filter_layout.setSpacing(10)

        filter_layout.addWidget(QLabel("Từ ngày:"))
        self.from_date = QDateEdit()
        self.from_date.setCalendarPopup(True)
        self.from_date.setDisplayFormat("dd/MM/yyyy")
        self.from_date.setMinimumWidth(130)
        filter_layout.addWidget(self.from_date)

        filter_layout.addWidget(QLabel("Đến ngày:"))
        self.to_date = QDateEdit()
        self.to_date.setCalendarPopup(True)
        self.to_date.setDisplayFormat("dd/MM/yyyy")
        self.to_date.setMinimumWidth(130)
        filter_layout.addWidget(self.to_date)

        self.filter_button = QPushButton("Lọc dữ liệu")
        self.filter_button.setObjectName("PrimaryButton")
        self.filter_button.clicked.connect(self.request_filter)
        filter_layout.addWidget(self.filter_button)

        self.today_button = QPushButton("Hôm nay")
        self.today_button.clicked.connect(self.filter_today)
        filter_layout.addWidget(self.today_button)

        self.month_button = QPushButton("Tháng này")
        self.month_button.clicked.connect(self.filter_month)
        filter_layout.addWidget(self.month_button)
        filter_layout.addStretch()
        root.addWidget(filter_frame)

        # Bốn thẻ thống kê
        cards_layout = QGridLayout()
        cards_layout.setSpacing(14)

        self.total_revenue_value = self.create_card(
            cards_layout, 0, "TỔNG GIÁ TRỊ HÓA ĐƠN", "0 đ", "#2563EB"
        )
        self.total_paid_value = self.create_card(
            cards_layout, 1, "ĐÃ THANH TOÁN THEO HÓA ĐƠN", "0 đ", "#168653"
        )
        self.total_debt_value = self.create_card(
            cards_layout, 2, "CÔNG NỢ", "0 đ", "#D97706"
        )
        self.invoice_count_value = self.create_card(
            cards_layout, 3, "SỐ LƯỢNG HÓA ĐƠN", "0", "#238F8A"
        )
        root.addLayout(cards_layout)

        # Thông tin thanh toán nhanh
        payment_frame = QFrame()
        payment_frame.setObjectName("SummaryFrame")
        payment_layout = QHBoxLayout(payment_frame)
        payment_layout.setContentsMargins(16, 12, 16, 12)

        self.payment_count_label = QLabel("Số giao dịch: 0")
        self.payment_count_label.setStyleSheet(
            "font-size: 13px; color: #334155;"
        )
        self.collected_amount_label = QLabel("Tiền thực thu: 0 đ")
        self.collected_amount_label.setStyleSheet(
            "font-size: 14px; font-weight: bold; color: #168653;"
        )
        payment_layout.addWidget(self.payment_count_label)
        payment_layout.addStretch()
        payment_layout.addWidget(self.collected_amount_label)
        root.addWidget(payment_frame)

        # Bảng giao dịch gần đây
        table_title = QLabel("Giao dịch thanh toán gần đây")
        table_title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        table_title.setStyleSheet("color: #193456;")
        root.addWidget(table_title)

        self.transaction_table = QTableWidget()
        self.transaction_table.setColumnCount(7)
        self.transaction_table.setHorizontalHeaderLabels([
            "Mã giao dịch",
            "Mã hóa đơn",
            "Tên bệnh nhân",
            "Số tiền",
            "Phương thức",
            "Thời gian",
            "Tình trạng thanh toán"
        ])
        self.transaction_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.transaction_table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.transaction_table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.transaction_table.verticalHeader().setVisible(False)
        self.transaction_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self.transaction_table.setAlternatingRowColors(True)
        self.transaction_table.setMinimumHeight(280)
        root.addWidget(self.transaction_table)

        # Thông báo trạng thái nhỏ, không bật hộp thoại che màn hình
        self.status_label = QLabel("Chọn khoảng thời gian và nhấn Lọc dữ liệu.")
        self.status_label.setStyleSheet(
            "color: #718096; font-size: 12px; padding-top: 2px;"
        )
        self.status_label.setWordWrap(True)
        root.addWidget(self.status_label)
        root.addStretch()

        self.setStyleSheet("""
            QWidget#AccountingDashboard {
                background-color: #F3F6FA;
            }
            QFrame#FilterFrame, QFrame#SummaryFrame {
                background-color: white;
                border: 1px solid #DCE4EE;
                border-radius: 10px;
            }
            QDateEdit {
                background-color: white;
                border: 1px solid #CBD5E1;
                border-radius: 6px;
                padding: 7px;
                min-height: 24px;
            }
            QPushButton {
                background-color: #E8EEF6;
                color: #193456;
                border: none;
                border-radius: 6px;
                padding: 8px 14px;
                font-weight: 600;
                min-height: 24px;
            }
            QPushButton:hover {
                background-color: #D7E4F4;
            }
            QPushButton#PrimaryButton {
                background-color: #2878E8;
                color: white;
            }
            QPushButton#PrimaryButton:hover {
                background-color: #1D63C4;
            }
            QTableWidget {
                background-color: white;
                alternate-background-color: #F7F9FC;
                border: 1px solid #DCE4EE;
                border-radius: 8px;
                gridline-color: #E5EAF1;
                color: #243B53;
                selection-background-color: #DCEAFE;
                selection-color: #193456;
            }
            QHeaderView::section {
                background-color: #EAF0F7;
                color: #193456;
                padding: 10px;
                border: none;
                border-bottom: 1px solid #DCE4EE;
                font-weight: bold;
            }
        """)

    def create_card(self, layout, column, title, value, color):
        frame = QFrame()
        frame.setObjectName("StatisticCard")
        frame.setMinimumHeight(115)
        frame.setStyleSheet("""
            QFrame#StatisticCard {
                background-color: white;
                border: 1px solid #DCE4EE;
                border-radius: 10px;
                border-top: 4px solid %s;
            }
        """ % color)

        card_layout = QVBoxLayout(frame)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setStyleSheet(
            "color: #718096; font-size: 11px; font-weight: bold;"
        )
        title_label.setWordWrap(True)

        value_label = QLabel(value)
        value_label.setStyleSheet(
            "color: #193456; font-size: 21px; font-weight: bold;"
        )

        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addStretch()
        layout.addWidget(frame, 0, column)
        return value_label

    # Bộ lọc ngày
    def set_default_dates(self):
        today = QDate.currentDate()
        self.from_date.setDate(today)
        self.to_date.setDate(today)

    def request_filter(self):
        start = self.from_date.date().toString("yyyy-MM-dd")
        end = self.to_date.date().toString("yyyy-MM-dd")
        self.filter_requested.emit(start, end)

    def load_data(self):
        self.request_filter()

    def filter_today(self):
        today = QDate.currentDate()
        self.from_date.setDate(today)
        self.to_date.setDate(today)
        self.request_filter()

    def filter_month(self):
        today = QDate.currentDate()
        first_day = QDate(today.year(), today.month(), 1)
        self.from_date.setDate(first_day)
        self.to_date.setDate(today)
        self.request_filter()

    @staticmethod
    def format_money(value):
        try:
            amount = float(value or 0)
            return f"{amount:,.0f} đ".replace(",", ".")
        except (ValueError, TypeError):
            return "0 đ"

    @staticmethod
    def format_datetime(value):
        if not value:
            return ""
        return str(value).replace("T", " ")[:19]

    
    def display_dashboard(self, data):
        self.total_revenue_value.setText(
            self.format_money(data.get("total_revenue"))
        )
        self.total_paid_value.setText(
            self.format_money(data.get("total_paid"))
        )
        self.total_debt_value.setText(
            self.format_money(data.get("total_debt"))
        )
        self.invoice_count_value.setText(
            str(data.get("invoice_count", 0))
        )
        self.payment_count_label.setText(
            f"Số giao dịch: {data.get('payment_count', 0)}"
        )
        self.collected_amount_label.setText(
            "Tiền thực thu: "
            + self.format_money(data.get("collected_amount"))
        )

        payments = data.get("recent_payments") or []
        self.transaction_table.setRowCount(len(payments))

        status_labels = {
            "PAID": "Đã thanh toán đủ",
            "PARTIAL": "Thanh toán một phần",
            "UNPAID": "Chưa thanh toán",
        }

        for row_index, payment in enumerate(payments):
            status = str(payment.get("invoice_status") or "UNPAID").upper()
            status_text = status_labels.get(status, "Không xác định")

            values = [
                payment.get("payment_code", ""),
                payment.get("invoice_code", ""),
                payment.get("patient_name", ""),
                self.format_money(payment.get("amount")),
                payment.get("payment_method", ""),
                self.format_datetime(payment.get("paid_at")),
                status_text,
            ]

            for column_index, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                # Màu trạng thái thanh toán
                if column_index == 6:
                    if status == "PAID":
                        item.setForeground(QColor("#168653"))
                    elif status == "PARTIAL":
                        item.setForeground(QColor("#D97706"))
                    elif status == "UNPAID":
                        item.setForeground(QColor("#DC2626"))

                self.transaction_table.setItem(
                    row_index, column_index, item
                )

        self.status_label.setStyleSheet(
            "color: #718096; font-size: 12px; padding-top: 2px;"
        )
        self.status_label.setText(
            f"Đã tải {len(payments)} giao dịch thanh toán gần đây."
        )


    # Trạng thái tải dữ liệu
    def set_loading(self, loading):
        self.filter_button.setEnabled(not loading)
        self.today_button.setEnabled(not loading)
        self.month_button.setEnabled(not loading)
        self.from_date.setEnabled(not loading)
        self.to_date.setEnabled(not loading)
        self.filter_button.setText(
            "Đang tải..." if loading else "Lọc dữ liệu"
        )
        if loading:
            self.status_label.setStyleSheet(
                "color: #718096; font-size: 12px; padding-top: 2px;"
            )
            self.status_label.setText(
                "Đang lấy dữ liệu từ Socket Server..."
            )

    def show_error(self, message):
        self.status_label.setStyleSheet(
            "color: #C2410C; font-size: 12px; padding-top: 2px;"
        )
        self.status_label.setText(str(message))
