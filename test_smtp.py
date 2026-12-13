
import os
import smtplib
import ssl
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

host = os.getenv("SMTP_HOST", "smtp.gmail.com")
username = os.getenv("SMTP_USERNAME", "")
password = os.getenv("SMTP_PASSWORD", "")

print("SMTP HOST:", host)
print("SMTP USER:", username)
print("PASSWORD CONFIGURED:", bool(password))

# Kiểm tra cổng 587 - STARTTLS
print("\n--- TEST SMTP 587 ---")
try:
    with smtplib.SMTP(host, 587, timeout=20) as smtp:
        smtp.ehlo()
        print("1. Kết nối SMTP: OK")

        smtp.starttls(context=ssl.create_default_context())
        smtp.ehlo()
        print("2. Bắt tay TLS: OK")

        smtp.login(username, password)
        print("3. Đăng nhập Gmail: OK")

except Exception as e:
    print("LỖI 587:", type(e).__name__, str(e))

# Kiểm tra cổng 465 - SSL
print("\n--- TEST SMTP 465 ---")
try:
    with smtplib.SMTP_SSL(
        host, 465,
        timeout=20,
        context=ssl.create_default_context()
    ) as smtp:
        print("1. Kết nối SSL: OK")

        smtp.login(username, password)
        print("2. Đăng nhập Gmail: OK")

except Exception as e:
    print("LỖI 465:", type(e).__name__, str(e))
