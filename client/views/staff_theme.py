"""Light palette for staff screens that use light Dental Care backgrounds."""
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QDialog


def staff_palette(palette):
    colors = {
        QPalette.ColorRole.Window: "#F4F6F9",
        QPalette.ColorRole.WindowText: "#334155",
        QPalette.ColorRole.Base: "#FFFFFF",
        QPalette.ColorRole.AlternateBase: "#F4F6F9",
        QPalette.ColorRole.Text: "#334155",
        QPalette.ColorRole.PlaceholderText: "#64748B",
        QPalette.ColorRole.Button: "#FFFFFF",
        QPalette.ColorRole.ButtonText: "#172B4D",
        QPalette.ColorRole.Highlight: "#DDF3F0",
        QPalette.ColorRole.HighlightedText: "#155E59",
        QPalette.ColorRole.ToolTipBase: "#FFFFFF",
        QPalette.ColorRole.ToolTipText: "#172B4D",
        QPalette.ColorRole.Link: "#1D4ED8",
        QPalette.ColorRole.LinkVisited: "#5B21B6",
    }
    for role, color in colors.items():
        palette.setColor(role, QColor(color))
    for role in (QPalette.ColorRole.WindowText, QPalette.ColorRole.Text, QPalette.ColorRole.ButtonText):
        palette.setColor(QPalette.ColorGroup.Disabled, role, QColor("#64748B"))
    return palette


def staff_dialog(parent):
    dialog = QDialog(parent)
    dialog.setPalette(staff_palette(dialog.palette()))
    return dialog
