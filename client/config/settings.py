"""Cấu hình kết nối TCP Socket của Dental Clinic Client."""
import os
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parents[2] / ".env")
except ImportError:
    pass

# Khi chạy cùng máy Server: 127.0.0.1
# Khi chạy Client trên máy khác: đặt DENTAL_SERVER_HOST thành IPv4 LAN của Server.
SOCKET_HOST = os.getenv("DENTAL_SERVER_HOST", "127.0.0.1")
SOCKET_PORT = int(os.getenv("DENTAL_SERVER_PORT", "5000"))
SOCKET_TIMEOUT = float(os.getenv("DENTAL_SOCKET_TIMEOUT", "15"))
MAX_PACKET_SIZE = 8 * 1024 * 1024
