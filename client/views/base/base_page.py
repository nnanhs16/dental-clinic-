
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
)
from PySide6.QtCore import Qt


class BasePage(QWidget):
    def __init__(
        self,
        title,
        description="",
        parent=None
    ):
        super().__init__(parent)
        self.setObjectName("managementPage")
        self.setStyleSheet("""
            QWidget#managementPage {
                background-color: #F4F6F9;
                color: #334155;
            }
            QLineEdit, QComboBox, QTextEdit, QPlainTextEdit,
            QSpinBox, QDoubleSpinBox, QDateEdit, QDateTimeEdit, QTimeEdit {
                background-color: #FFFFFF;
                color: #334155;
                border: 1px solid #D5DEE8;
                border-radius: 6px;
                padding: 7px 9px;
                selection-background-color: #DDF3F0;
                selection-color: #155E59;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus,
            QPlainTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus,
            QDateEdit:focus, QDateTimeEdit:focus, QTimeEdit:focus {
                border: 1px solid #258F8A;
            }
            QLineEdit:disabled, QComboBox:disabled, QTextEdit:disabled {
                background-color: #EEF2F6;
                color: #718096;
            }
            QComboBox QAbstractItemView {
                background-color: #FFFFFF;
                color: #334155;
                selection-background-color: #DDF3F0;
                selection-color: #155E59;
                border: 1px solid #D5DEE8;
            }
            QCheckBox {
                color: #334155;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
            }
            QDialog {
                background-color: #F4F6F9;
                color: #334155;
            }
            QDialog QLabel, QMessageBox QLabel {
                color: #334155;
                background-color: transparent;
            }
            QMessageBox {
                background-color: #FFFFFF;
                color: #334155;
            }
            QDialogButtonBox QPushButton {
                min-height: 34px;
                padding: 6px 14px;
                border: 1px solid #D5DEE8;
                border-radius: 6px;
                background-color: #FFFFFF;
                color: #172B4D;
                font-weight: 600;
            }
            QDialogButtonBox QPushButton:hover {
                background-color: #E8F0FE;
            }
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(26, 22, 26, 18)
        self.main_layout.setSpacing(12)

        # ==================== PAGE HEADER ====================

        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("""
            QLabel {
                font-size: 24px;
                font-weight: 700;
                color: #172B4D;
                background: transparent;
            }
        """)

        self.description_label = QLabel(description)
        self.description_label.setWordWrap(True)
        self.description_label.setStyleSheet("""
            QLabel {
                font-size: 13px;
                color: #64748B;
                background: transparent;
            }
        """)

        self.main_layout.addWidget(self.title_label)

        if description:
            self.main_layout.addWidget(self.description_label)

        # ==================== SCROLL AREA ====================

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.scroll_area.setViewportMargins(0, 0, 0, 0)
        self.scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        self.scroll_area.setStyleSheet("""
            QScrollArea {
                background: transparent;
                border: none;
            }
            QScrollArea > QWidget > QWidget {
                background: transparent;
            }

            QScrollBar:vertical {
                background: #EDF2F7;
                width: 9px;
                border-radius: 4px;
                margin: 2px;
            }

            QScrollBar::handle:vertical {
                background: #B8C7D9;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background: #829BB8;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }

            QScrollBar:horizontal {
                background: #EDF2F7;
                height: 8px;
                border-radius: 4px;
            }

            QScrollBar::handle:horizontal {
                background: #B8C7D9;
                border-radius: 4px;
                min-width: 30px;
            }
        """)

        self.content_widget = QWidget()
        self.content_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Minimum,
        )

        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 6, 6, 14)
        self.content_layout.setSpacing(18)

        self.scroll_area.setWidget(self.content_widget)

        self.main_layout.addWidget(self.scroll_area, 1)

    # ==================== ADD CONTENT ====================

    def add_content(self, widget):
        widget.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )
        self.content_layout.addWidget(widget)

    def add_layout(self, layout):
        self.content_layout.addLayout(layout)

    def add_spacing(self, spacing=10):
        self.content_layout.addSpacing(spacing)

    def add_stretch(self):
        self.content_layout.addStretch()
