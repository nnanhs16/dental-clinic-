"""Giao diện quản lý Dental Clinic TCP Socket Server.

Chạy từ thư mục gốc dự án:
    python -m server.server_monitor

Giao diện khởi chạy/dừng server bằng QProcess, theo dõi log, phân loại SQL,
cảnh báo/lỗi và xuất nhật ký TXT/JSON.
"""

import sys
import os
import re
import json
import codecs
from pathlib import Path
from datetime import datetime

from PySide6.QtCore import QProcess, QProcessEnvironment, Qt
from PySide6.QtGui import QTextCursor, QColor, QTextCharFormat
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QTabWidget,
    QTableWidget,
    QTableWidgetItem,
    QFileDialog,
    QMessageBox,
    QFrame,
    QHeaderView,
    QLineEdit,
    QCheckBox,
    QSplitter,
)


class ServerWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("DENTAL CLINIC — SERVER MONITOR")
        self.resize(1320, 850)
        self.setMinimumSize(1050, 680)

        self.project_dir = str(Path(__file__).resolve().parent.parent)
        self.server_process = QProcess(self)
        self.server_process.setWorkingDirectory(self.project_dir)
        self.server_process.setProcessChannelMode(QProcess.MergedChannels)

        env = QProcessEnvironment.systemEnvironment()
        env.insert("PYTHONUTF8", "1")
        env.insert("PYTHONUNBUFFERED", "1")
        self.server_process.setProcessEnvironment(env)

        self.decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self.all_logs = []
        self.sql_logs = []
        self.error_logs = []
        self.processed_packets = 0
        self.error_count = 0
        self.warning_count = 0
        self.client_sessions = {}
        self.last_activity = "Chưa có hoạt động"

        self.server_process.readyReadStandardOutput.connect(self.read_server_output)
        self.server_process.started.connect(self.server_started)
        self.server_process.finished.connect(self.server_finished)
        self.server_process.errorOccurred.connect(self.server_error)

        self.build_ui()
        self.apply_style()
        self.update_status(False)

    # ---------------- UI ----------------

    def build_ui(self):
        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(18, 14, 18, 16)
        root_layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel("DENTAL CLINIC  /  SERVER MONITOR")
        title.setObjectName("mainTitle")
        subtitle = QLabel("Bảng điều khiển giám sát TCP Socket Server")
        subtitle.setObjectName("subtitle")
        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch()

        self.status_badge = QLabel("● SERVER ĐANG DỪNG")
        self.status_badge.setObjectName("statusStopped")
        self.status_badge.setAlignment(Qt.AlignCenter)
        header.addWidget(self.status_badge)
        root_layout.addLayout(header)

        # Summary cards
        cards = QGridLayout()
        cards.setSpacing(10)
        self.port_value = self.make_card(cards, 0, "CỔNG TCP/IP", "0.0.0.0:5000", "portValue")
        self.clients_value = self.make_card(cards, 1, "CLIENT ĐANG ĐĂNG NHẬP", "0 kết nối", "clientsValue")
        self.packets_value = self.make_card(cards, 2, "GÓI TIN ĐÃ XỬ LÝ", "0 gói", "packetsValue")
        self.errors_value = self.make_card(cards, 3, "CẢNH BÁO / LỖI", "0 / 0", "errorsValue")
        root_layout.addLayout(cards)

        # Controls
        controls = QHBoxLayout()
        self.start_button = QPushButton("▶  BẬT SERVER")
        self.start_button.setObjectName("startButton")
        self.stop_button = QPushButton("■  TẮT SERVER")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setEnabled(False)
        self.clear_button = QPushButton("⌫  Xóa nhật ký")
        self.export_button = QPushButton("⇩  Xuất nhật ký")
        self.auto_scroll = QCheckBox("Tự cuộn")
        self.auto_scroll.setChecked(True)
        self.filter_input = QLineEdit()
        self.filter_input.setPlaceholderText("Lọc nội dung nhật ký...")
        self.filter_input.setMaximumWidth(240)

        controls.addWidget(self.start_button)
        controls.addWidget(self.stop_button)
        controls.addWidget(self.clear_button)
        controls.addWidget(self.export_button)
        controls.addStretch()
        controls.addWidget(self.auto_scroll)
        controls.addWidget(self.filter_input)
        root_layout.addLayout(controls)

        # Client table
        client_frame = QFrame()
        client_frame.setObjectName("panel")
        client_layout = QVBoxLayout(client_frame)
        client_layout.setContentsMargins(12, 10, 12, 12)
        client_header = QHBoxLayout()
        client_title = QLabel("●  CLIENT ĐANG ĐĂNG NHẬP")
        client_title.setObjectName("sectionTitle")
        self.client_count_label = QLabel("0 kết nối")
        self.client_count_label.setObjectName("muted")
        client_header.addWidget(client_title)
        client_header.addStretch()
        client_header.addWidget(self.client_count_label)
        client_layout.addLayout(client_header)

        self.client_table = QTableWidget(0, 5)
        self.client_table.setHorizontalHeaderLabels(
            ["Địa chỉ IP", "Cổng", "Tài khoản", "Vai trò", "Trạng thái phiên"]
        )
        self.client_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.client_table.verticalHeader().setVisible(False)
        self.client_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.client_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.client_table.setAlternatingRowColors(True)
        self.client_table.setMaximumHeight(145)
        client_layout.addWidget(self.client_table)
        root_layout.addWidget(client_frame)

        # Logs panel and tabs
        log_frame = QFrame()
        log_frame.setObjectName("panel")
        log_layout = QVBoxLayout(log_frame)
        log_layout.setContentsMargins(10, 10, 10, 10)

        log_header = QHBoxLayout()
        log_title = QLabel("NHẬT KÝ HOẠT ĐỘNG SERVER")
        log_title.setObjectName("sectionTitle")
        self.last_activity_label = QLabel(self.last_activity)
        self.last_activity_label.setObjectName("muted")
        log_header.addWidget(log_title)
        log_header.addStretch()
        log_header.addWidget(self.last_activity_label)
        log_layout.addLayout(log_header)

        self.tabs = QTabWidget()
        self.raw_log = self.make_log_view()
        self.sql_log = self.make_log_view()
        self.error_log = self.make_log_view()
        self.tabs.addTab(self.raw_log, "▣  NHẬT KÝ GÓI TIN (0)")
        self.tabs.addTab(self.sql_log, "▤  CÁC LỆNH SQL (0)")
        self.tabs.addTab(self.error_log, "⚠  CẢNH BÁO && LỖI (0)")
        log_layout.addWidget(self.tabs)
        root_layout.addWidget(log_frame, 1)

        self.footer_label = QLabel(
            f"Project: {self.project_dir}    •    Python: {sys.executable}"
        )
        self.footer_label.setObjectName("footer")
        root_layout.addWidget(self.footer_label)

        self.setCentralWidget(root)

        self.start_button.clicked.connect(self.start_server)
        self.stop_button.clicked.connect(self.stop_server)
        self.clear_button.clicked.connect(self.clear_logs)
        self.export_button.clicked.connect(self.export_logs)
        self.filter_input.textChanged.connect(self.apply_filter)

    def make_card(self, grid, column, heading, value, value_name):
        frame = QFrame()
        frame.setObjectName("metricCard")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(14, 10, 14, 12)
        label = QLabel(heading)
        label.setObjectName("metricHeading")
        value_label = QLabel(value)
        value_label.setObjectName(value_name)
        layout.addWidget(label)
        layout.addWidget(value_label)
        grid.addWidget(frame, 0, column)
        return value_label

    @staticmethod
    def make_log_view():
        view = QTextEdit()
        view.setReadOnly(True)
        view.setLineWrapMode(QTextEdit.WidgetWidth)
        view.document().setMaximumBlockCount(5000)
        return view

    def apply_style(self):
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background: #0b1120;
                color: #dbe5f5;
                font-family: "Segoe UI";
                font-size: 10pt;
            }
            QLabel#mainTitle { color: #f4f7ff; font-size: 17pt; font-weight: 800; }
            QLabel#subtitle, QLabel#muted, QLabel#footer { color: #91a2bd; }
            QLabel#footer { font-size: 8pt; }
            QLabel#statusStopped, QLabel#statusRunning {
                padding: 9px 16px; border-radius: 5px; font-weight: 700;
            }
            QLabel#statusStopped { background: #3a1d2a; color: #ff8295; }
            QLabel#statusRunning { background: #123b35; color: #5ce0b0; }
            QFrame#metricCard, QFrame#panel {
                background: #141e31; border: 1px solid #25334d; border-radius: 7px;
            }
            QLabel#metricHeading { color: #91a2bd; font-size: 8pt; font-weight: 700; }
            QLabel#portValue, QLabel#clientsValue, QLabel#packetsValue, QLabel#errorsValue {
                color: #f1f5ff; font-size: 17pt; font-weight: 800; padding-top: 4px;
            }
            QLabel#clientsValue { color: #b7a0ff; }
            QLabel#packetsValue { color: #54ddb0; }
            QLabel#errorsValue { color: #ffd166; }
            QLabel#sectionTitle { color: #b9c8e2; font-weight: 800; }
            QPushButton {
                background: #263650; color: #dce7f7; border: 1px solid #344966;
                border-radius: 5px; padding: 9px 13px; font-weight: 600;
            }
            QPushButton:hover { background: #344966; }
            QPushButton:disabled { color: #66748b; background: #1a2639; }
            QPushButton#startButton { background: #176b59; border-color: #238b73; color: white; }
            QPushButton#startButton:hover { background: #21836d; }
            QPushButton#stopButton { background: #a92745; border-color: #c53b59; color: white; }
            QPushButton#stopButton:hover { background: #c23856; }
            QTabWidget::pane { border: 1px solid #293953; background: #0d1525; }
            QTabBar::tab {
                background: #18243a; color: #aabbd5; padding: 11px 16px;
                margin-right: 3px; font-weight: 700;
            }
            QTabBar::tab:selected { background: #263b5b; color: #ffffff; border-bottom: 2px solid #42b9e7; }
            QTextEdit {
                background: #080f1d; color: #c6d6ee; border: none;
                padding: 10px; selection-background-color: #31527b;
                font-family: Consolas, "Courier New"; font-size: 9pt;
            }
            QTableWidget {
                background: #0e1728; alternate-background-color: #131f33;
                gridline-color: #263650; border: 1px solid #293953;
            }
            QHeaderView::section {
                background: #1b2a42; color: #c4d2e8; padding: 7px;
                border: none; font-weight: 700;
            }
            QLineEdit {
                background: #111c2e; border: 1px solid #344966;
                border-radius: 4px; padding: 8px; color: #e4ecf8;
            }
            QCheckBox { color: #aabbd5; spacing: 6px; }
        """)

    # ---------------- Server process ----------------

    def start_server(self):
        if self.server_process.state() != QProcess.NotRunning:
            self.append_log("[GUI] Server hiện đang chạy.")
            return

        self.decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        self.append_log("")
        self.append_log("=" * 72)
        self.append_log("[GUI] Đang khởi động Dental Clinic Socket Server...")
        self.update_status(None)
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)

        self.server_process.setProgram(sys.executable)
        self.server_process.setArguments(["-u", "-m", "server.socket_server"])
        self.server_process.start()

    def stop_server(self):
        if self.server_process.state() == QProcess.NotRunning:
            self.update_status(False)
            return

        self.append_log("[GUI] Đang yêu cầu dừng Socket Server...")
        self.server_process.terminate()
        if not self.server_process.waitForFinished(3000):
            self.append_log("[GUI] Server không phản hồi, buộc dừng tiến trình.")
            self.server_process.kill()
            self.server_process.waitForFinished(2000)

    def server_started(self):
        self.update_status(True)
        self.append_log("[GUI] Socket Server đã khởi động.")
        self.append_log(f"[GUI] Địa chỉ bind: 0.0.0.0:{os.getenv('DENTAL_SOCKET_PORT', '5000')}")
        self.append_log(f"[GUI] Python: {sys.executable}")
        self.append_log(f"[GUI] Project: {self.project_dir}")

    def server_finished(self, exit_code, exit_status):
        self.read_server_output()
        self.update_status(False)
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.append_log(f"[GUI] Socket Server đã kết thúc (exit code: {exit_code}).")
        self.client_sessions.clear()
        self.refresh_client_table()

    def server_error(self, error):
        self.append_log(f"[PROCESS ERROR] {self.server_process.errorString()}")
        if self.server_process.state() == QProcess.NotRunning:
            self.update_status(False)
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)

    def closeEvent(self, event):
        if self.server_process.state() != QProcess.NotRunning:
            self.server_process.kill()
            self.server_process.waitForFinished(2000)
        event.accept()

    # ---------------- Log processing ----------------

    def read_server_output(self):
        data = self.server_process.readAllStandardOutput()
        if data.isEmpty():
            return
        output = self.decoder.decode(bytes(data))
        if output:
            for line in output.splitlines():
                self.process_line(line)

    def process_line(self, line):
        line = line.rstrip()
        if not line:
            self.append_log("")
            return

        # Theo dõi PHIÊN ĐĂNG NHẬP, không theo dõi vòng đời TCP ngắn.
        # Client hiện tại có thể mở socket mới cho từng request, vì vậy
        # CLIENT_DISCONNECTED không đồng nghĩa người dùng đã đăng xuất.
        for event_name in ("CLIENT_INFO", "CLIENT_LOGOUT"):
            marker = f"[{event_name}]"
            if line.startswith(marker):
                try:
                    client_data = json.loads(line[len(marker):].strip())
                    username = str(client_data.get("username") or "").strip()
                    role = str(client_data.get("role") or "Chưa xác định").strip()
                    ip = str(client_data.get("ip") or "")
                    port = str(client_data.get("port") or "")

                    if event_name == "CLIENT_INFO":
                        # Chỉ thêm người dùng đã xác thực; các yêu cầu
                        # chưa đăng nhập không tạo dòng giả trong bảng.
                        if client_data.get("authenticated") and username:
                            self.client_sessions[username] = {
                                "ip": ip,
                                "port": port,
                                "username": username,
                                "role": role,
                                "status": "ĐANG ĐĂNG NHẬP",
                            }
                            self.refresh_client_table()

                    elif event_name == "CLIENT_LOGOUT":
                        if username:
                            self.client_sessions.pop(username, None)
                            self.refresh_client_table()

                except (json.JSONDecodeError, TypeError, ValueError):
                    pass

        timestamp = datetime.now().strftime("%H:%M:%S")
        record = {"time": timestamp, "message": line}
        self.all_logs.append(record)
        self.last_activity = timestamp
        self.last_activity_label.setText(f"Hoạt động gần nhất: {timestamp}")

        upper = line.upper()
        is_sql = "[SQL]" in upper or upper.startswith(("SELECT ", "INSERT ", "UPDATE ", "DELETE ", "ALTER ", "CREATE "))
        is_error = any(token in upper for token in (
            "ERROR", "EXCEPTION", "FAILED", "THẤT BẠI", "TRACEBACK", "CẢNH BÁO", "WARNING"
        ))
        is_warning = "WARNING" in upper or "CẢNH BÁO" in upper

        if "action=" in line or "[GÓI TIN]" in upper:
            self.processed_packets += 1

        if is_sql:
            self.sql_logs.append(record)
            self.append_to_view(self.sql_log, f"[{timestamp}] {line}")
        if is_error:
            self.error_logs.append(record)
            if is_warning:
                self.warning_count += 1
            else:
                self.error_count += 1
            self.append_to_view(self.error_log, f"[{timestamp}] {line}")

        self.append_to_view(self.raw_log, f"[{timestamp}] {line}")
        self.update_metrics()
        self.tabs.setTabText(0, f"▣  NHẬT KÝ GÓI TIN ({len(self.all_logs)})")
        self.tabs.setTabText(1, f"▤  CÁC LỆNH SQL ({len(self.sql_logs)})")
        self.tabs.setTabText(2, f"⚠  CẢNH BÁO && LỖI ({len(self.error_logs)})")
        # Chỉ dựng lại khung log khi đang lọc, tránh chậm khi log dài.
        if self.filter_input.text().strip():
            self.apply_filter(self.filter_input.text())

    def append_log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        record = {"time": timestamp, "message": str(message)}
        self.all_logs.append(record)
        self.append_to_view(self.raw_log, f"[{timestamp}] {message}")
        self.tabs.setTabText(0, f"▣  NHẬT KÝ GÓI TIN ({len(self.all_logs)})")

    @staticmethod
    def append_to_view(view, text):
        view.moveCursor(QTextCursor.End)
        view.insertPlainText(text + "\n")
        if view.verticalScrollBar().isVisible():
            view.verticalScrollBar().setValue(view.verticalScrollBar().maximum())

    def apply_filter(self, text):
        # Bộ lọc áp dụng cho tab nhật ký tổng; tab SQL và lỗi vẫn giữ đầy đủ.
        query = text.strip().lower()
        self.raw_log.clear()
        for item in self.all_logs:
            message = item["message"]
            if not query or query in message.lower():
                self.raw_log.append(f'[{item["time"]}] {message}')

    def clear_logs(self):
        self.all_logs.clear()
        self.sql_logs.clear()
        self.error_logs.clear()
        self.raw_log.clear()
        self.sql_log.clear()
        self.error_log.clear()
        self.processed_packets = 0
        self.error_count = 0
        self.warning_count = 0
        self.update_metrics()
        self.tabs.setTabText(0, "▣  NHẬT KÝ GÓI TIN (0)")
        self.tabs.setTabText(1, "▤  CÁC LỆNH SQL (0)")
        self.tabs.setTabText(2, "⚠  CẢNH BÁO && LỖI (0)")

    # ---------------- Metrics and export ----------------

    def refresh_client_table(self):
        """Hiển thị IP, cổng, tài khoản và vai trò của Client đang kết nối."""
        self.client_table.setRowCount(0)

        for client in sorted(
            self.client_sessions.values(),
            key=lambda item: (item.get("ip", ""), int(item.get("port", 0) or 0))
        ):
            row = self.client_table.rowCount()
            self.client_table.insertRow(row)

            values = [
                client.get("ip", ""),
                client.get("port", ""),
                client.get("username", "Chưa đăng nhập"),
                client.get("role", "Chưa đăng nhập"),
                client.get("status", "ĐANG ĐĂNG NHẬP"),
            ]
            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.client_table.setItem(row, column, item)

        self.update_metrics()

    def update_status(self, running):
        if running is True:
            self.status_badge.setText("● SERVER ĐANG CHẠY")
            self.status_badge.setObjectName("statusRunning")
        elif running is False:
            self.status_badge.setText("● SERVER ĐANG DỪNG")
            self.status_badge.setObjectName("statusStopped")
        else:
            self.status_badge.setText("● SERVER ĐANG KHỞI ĐỘNG")
            self.status_badge.setObjectName("statusStopped")
        self.status_badge.style().unpolish(self.status_badge)
        self.status_badge.style().polish(self.status_badge)

    def update_metrics(self):
        self.clients_value.setText(f"{len(self.client_sessions)} kết nối")
        self.packets_value.setText(f"{self.processed_packets} gói")
        self.errors_value.setText(f"{self.warning_count} / {self.error_count}")
        self.client_count_label.setText(f"{len(self.client_sessions)} kết nối")

    def export_logs(self):
        path, selected_filter = QFileDialog.getSaveFileName(
            self,
            "Xuất nhật ký Server",
            f"dental_server_logs_{datetime.now():%Y%m%d_%H%M%S}.txt",
            "Text (*.txt);;JSON (*.json)"
        )
        if not path:
            return

        payload = {
            "application": "Dental Clinic TCP Socket Server",
            "exported_at": datetime.now().isoformat(timespec="seconds"),
            "summary": {
                "processed_packets": self.processed_packets,
                "warnings": self.warning_count,
                "errors": self.error_count,
                "sql_log_count": len(self.sql_logs),
            },
            "logs": self.all_logs,
            "sql_logs": self.sql_logs,
            "error_logs": self.error_logs,
        }

        try:
            if path.lower().endswith(".json") or "JSON" in selected_filter:
                if not path.lower().endswith(".json"):
                    path += ".json"
                with open(path, "w", encoding="utf-8") as file:
                    json.dump(payload, file, ensure_ascii=False, indent=2)
            else:
                if not path.lower().endswith(".txt"):
                    path += ".txt"
                with open(path, "w", encoding="utf-8") as file:
                    file.write("DENTAL CLINIC - SERVER LOG\n")
                    file.write(f"Exported: {payload['exported_at']}\n")
                    file.write(f"Packets: {self.processed_packets} | Warnings: {self.warning_count} | Errors: {self.error_count}\n\n")
                    file.write("=== ALL LOGS ===\n")
                    for item in self.all_logs:
                        file.write(f"[{item['time']}] {item['message']}\n")
                    file.write("\n=== SQL LOGS ===\n")
                    for item in self.sql_logs:
                        file.write(f"[{item['time']}] {item['message']}\n")
                    file.write("\n=== WARNINGS / ERRORS ===\n")
                    for item in self.error_logs:
                        file.write(f"[{item['time']}] {item['message']}\n")
            QMessageBox.information(self, "Xuất nhật ký", f"Đã xuất nhật ký:\n{path}")
        except OSError as exc:
            QMessageBox.critical(self, "Lỗi xuất file", str(exc))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ServerWindow()
    window.show()
    sys.exit(app.exec())
