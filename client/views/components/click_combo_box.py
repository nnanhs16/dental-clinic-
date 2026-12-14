"""Open a combo-box popup after a completed left click."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox


class ClickComboBox(QComboBox):
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.setFocus(Qt.FocusReason.MouseFocusReason)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            event.accept()
            if self.rect().contains(event.position().toPoint()):
                self.showPopup()
            return
        super().mouseReleaseEvent(event)
