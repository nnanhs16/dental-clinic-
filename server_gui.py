import sys
import codecs
from pathlib import Path

from PySide6.QtCore import QProcess, QProcessEnvironment
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
)


class ServerWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Dental Clinic - Socket Server")
        self.resize(950, 600)

        # ==========================================
        # SERVER PROCESS
        # ==========================================

        self.project_dir = str(
            Path(__file__).resolve().parent
        )

        self.server_process = QProcess(self)

        self.server_process.setWorkingDirectory(
            self.project_dir
        )

        # Gộp stdout và stderr vào cùng một luồng.
        self.server_process.setProcessChannelMode(
            QProcess.MergedChannels
        )

        # Thiết lập môi trường Python.
        process_environment = (
            QProcessEnvironment.systemEnvironment()
        )

        process_environment.insert(
            "PYTHONUTF8", "1"
        )

        process_environment.insert(
            "PYTHONUNBUFFERED", "1"
        )

        self.server_process.setProcessEnvironment(
            process_environment
        )

        # Decoder UTF-8 xử lý dữ liệu chia thành nhiều chunk.
        self.utf8_decoder = codecs.getincrementaldecoder(
            "utf-8"
        )(errors="replace")

        # Kết nối signal của QProcess.
        self.server_process.readyReadStandardOutput.connect(
            self.read_server_output
        )

        self.server_process.started.connect(
            self.server_started
        )

        self.server_process.finished.connect(
            self.server_finished
        )

        self.server_process.errorOccurred.connect(
            self.server_error
        )

        # ==========================================
        # STATUS
        # ==========================================

        self.status_label = QLabel(
            "Server: Chưa khởi động"
        )

        # ==========================================
        # BUTTONS
        # ==========================================

        self.start_button = QPushButton(
            "Khởi động Server"
        )

        self.stop_button = QPushButton(
            "Dừng Server"
        )

        self.clear_button = QPushButton(
            "Xóa Log"
        )

        self.stop_button.setEnabled(False)

        # ==========================================
        # LOG BOX
        # ==========================================

        self.log_box = QTextEdit()

        self.log_box.setReadOnly(True)

        self.log_box.setLineWrapMode(
            QTextEdit.NoWrap
        )

        # ==========================================
        # BUTTON LAYOUT
        # ==========================================

        button_layout = QHBoxLayout()

        button_layout.addWidget(
            self.start_button
        )

        button_layout.addWidget(
            self.stop_button
        )

        button_layout.addWidget(
            self.clear_button
        )

        # ==========================================
        # MAIN LAYOUT
        # ==========================================

        layout = QVBoxLayout()

        layout.addWidget(
            self.status_label
        )

        layout.addLayout(
            button_layout
        )

        layout.addWidget(
            self.log_box
        )

        central_widget = QWidget()

        central_widget.setLayout(
            layout
        )

        self.setCentralWidget(
            central_widget
        )

        # ==========================================
        # BUTTON EVENTS
        # ==========================================

        self.start_button.clicked.connect(
            self.start_server
        )

        self.stop_button.clicked.connect(
            self.stop_server
        )

        self.clear_button.clicked.connect(
            self.clear_logs
        )

    # ==============================================
    # APPEND LOG
    # ==============================================

    def append_log(self, message):
        self.log_box.moveCursor(
            QTextCursor.End
        )

        self.log_box.append(
            str(message)
        )

        self.log_box.moveCursor(
            QTextCursor.End
        )

    # ==============================================
    # CLEAR LOG
    # ==============================================

    def clear_logs(self):
        self.log_box.clear()

    # ==============================================
    # START SERVER
    # ==============================================

    def start_server(self):
        if (
            self.server_process.state()
            != QProcess.NotRunning
        ):
            self.append_log(
                "[GUI] Server đang chạy."
            )
            return

        # Reset decoder mỗi lần khởi động.
        self.utf8_decoder = codecs.getincrementaldecoder(
            "utf-8"
        )(errors="replace")

        self.append_log("")
        self.append_log("=" * 60)
        self.append_log(
            "[GUI] Đang khởi động Socket Server..."
        )

        self.status_label.setText(
            "Server: Đang khởi động..."
        )

        self.start_button.setEnabled(
            False
        )

        self.stop_button.setEnabled(
            True
        )

        # Chạy server.socket_server bằng Python hiện tại.
        self.server_process.setProgram(
            sys.executable
        )

        self.server_process.setArguments([
            "-u",
            "-m",
            "server.socket_server"
        ])

        self.server_process.start()

    # ==============================================
    # SERVER STARTED
    # ==============================================

    def server_started(self):
        self.status_label.setText(
            "Server: Đang hoạt động"
        )

        self.append_log(
            "[GUI] Socket Server đã khởi động."
        )

        self.append_log(
            f"[GUI] Python: {sys.executable}"
        )

        self.append_log(
            f"[GUI] Project: {self.project_dir}"
        )

    # ==============================================
    # READ SERVER OUTPUT
    # ==============================================

    def read_server_output(self):
        data = self.server_process.readAllStandardOutput()

        if data.isEmpty():
            return

        raw_bytes = bytes(data)

        output = self.utf8_decoder.decode(
            raw_bytes
        )

        if output:
            self.log_box.moveCursor(
                QTextCursor.End
            )

            self.log_box.insertPlainText(
                output
            )

            self.log_box.moveCursor(
                QTextCursor.End
            )

    # ==============================================
    # PROCESS ERROR
    # ==============================================

    def server_error(self, error):
        error_message = (
            self.server_process.errorString()
        )

        self.append_log(
            f"[PROCESS ERROR] {error_message}"
        )

        if (
            self.server_process.state()
            == QProcess.NotRunning
        ):
            self.status_label.setText(
                "Server: Không thể khởi động"
            )

            self.start_button.setEnabled(
                True
            )

            self.stop_button.setEnabled(
                False
            )

    # ==============================================
    # SERVER FINISHED
    # ==============================================

    def server_finished(
        self,
        exit_code,
        exit_status
    ):
        # Đọc nốt output còn lại trước khi kết thúc.
        self.read_server_output()

        self.status_label.setText(
            "Server: Đã dừng"
        )

        self.start_button.setEnabled(
            True
        )

        self.stop_button.setEnabled(
            False
        )

        self.append_log(
            "[GUI] Socket Server đã kết thúc."
        )

        self.append_log(
            f"[GUI] Exit code: {exit_code}"
        )

    # ==============================================
    # STOP SERVER
    # ==============================================

    def stop_server(self):
        if (
            self.server_process.state()
            == QProcess.NotRunning
        ):
            self.status_label.setText(
                "Server: Đã dừng"
            )

            self.start_button.setEnabled(
                True
            )

            self.stop_button.setEnabled(
                False
            )

            return

        self.append_log(
            "[GUI] Đang yêu cầu dừng Server..."
        )

        self.server_process.terminate()

        if not self.server_process.waitForFinished(
            3000
        ):
            self.append_log(
                "[GUI] Server không phản hồi, "
                "đang buộc dừng..."
            )

            self.server_process.kill()

            self.server_process.waitForFinished(
                2000
            )

        self.read_server_output()

        self.status_label.setText(
            "Server: Đã dừng"
        )

        self.start_button.setEnabled(
            True
        )

        self.stop_button.setEnabled(
            False
        )

    # ==============================================
    # CLOSE WINDOW
    # ==============================================

    def closeEvent(self, event):
        if (
            self.server_process.state()
            != QProcess.NotRunning
        ):
            self.append_log(
                "[GUI] Đang đóng Socket Server..."
            )

            self.server_process.kill()

            self.server_process.waitForFinished(
                2000
            )

        event.accept()


# ==============================================
# MAIN
# ==============================================

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = ServerWindow()

    window.show()

    sys.exit(
        app.exec()
    )
