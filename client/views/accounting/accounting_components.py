
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
)
from PySide6.QtCore import Qt


class AccountingPage(QWidget):
    def __init__(self, title, subtitle):
        super().__init__()

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(5, 5, 5, 5)
        self.main_layout.setSpacing(16)

        self.setStyleSheet("""
            QWidget {
                font-family: Segoe UI;
                color: #172B4D;
            }
        """)

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #172B4D;
        """)

        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setStyleSheet("""
            font-size: 13px;
            color: #7186A5;
        """)

        self.main_layout.addWidget(self.title_label)
        self.main_layout.addWidget(self.subtitle_label)

    def add_section_title(self, title):
        label = QLabel(title)
        label.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #172B4D;
            margin-top: 8px;
        """)
        self.main_layout.addWidget(label)


class MetricCard(QFrame):
    def __init__(self, title, color):
        super().__init__()

        self.setMinimumHeight(125)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border: 1px solid #DFE7F1;
                border-left: 5px solid {color};
                border-radius: 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(17, 13, 17, 13)
        layout.setSpacing(8)

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("""
            border: none;
            color: #7186A5;
            font-size: 12px;
            font-weight: bold;
        """)

        self.value_label = QLabel("0 đ")
        self.value_label.setStyleSheet("""
            border: none;
            color: #172B4D;
            font-size: 23px;
            font-weight: bold;
        """)

        self.description_label = QLabel("")
        self.description_label.setStyleSheet("""
            border: none;
            color: #258F8A;
            font-size: 11px;
        """)

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)
        layout.addWidget(self.description_label)
        layout.addStretch()

    def set_value(self, value, description=""):
        self.value_label.setText(value)
        self.description_label.setText(description)


def create_table(headers):
    table = QTableWidget()
    table.setColumnCount(len(headers))
    table.setHorizontalHeaderLabels(headers)

    table.setEditTriggers(
        QTableWidget.EditTrigger.NoEditTriggers
    )
    table.setSelectionBehavior(
        QTableWidget.SelectionBehavior.SelectRows
    )
    table.setSelectionMode(
        QTableWidget.SelectionMode.SingleSelection
    )
    table.verticalHeader().setVisible(False)

    table.horizontalHeader().setSectionResizeMode(
        QHeaderView.ResizeMode.Stretch
    )

    table.setAlternatingRowColors(True)
    table.setStyleSheet("""
        QTableWidget {
            background-color: white;
            alternate-background-color: #F5F8FC;
            border: 1px solid #DFE7F1;
            border-radius: 8px;
            gridline-color: #E5EBF3;
            color: #172B4D;
            font-size: 12px;
        }

        QHeaderView::section {
            background-color: #EDF2F8;
            color: #294568;
            font-weight: bold;
            padding: 11px;
            border: none;
            border-bottom: 1px solid #DCE5F0;
        }

        QTableWidget::item {
            padding: 8px;
        }
    """)

    return table


def set_table_rows(table, rows):
    table.setRowCount(len(rows))

    for row_index, row in enumerate(rows):
        for col_index, value in enumerate(row):
            item = QTableWidgetItem(
                "" if value is None else str(value)
            )
            item.setTextAlignment(
                Qt.AlignmentFlag.AlignCenter
            )
            table.setItem(row_index, col_index, item)


def format_currency(value):
    try:
        amount = float(value or 0)
    except (TypeError, ValueError):
        amount = 0

    return f"{amount:,.0f} đ".replace(",", ".")
