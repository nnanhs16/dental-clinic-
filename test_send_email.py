
import os
import smtplib
import ssl
from pathlib import Path
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

host = os.getenv("SMTP_HOST")
port = int(os.getenv("SMTP_PORT", "587"))
username = os.getenv("SMTP_USERNAME")
password = os.getenv("SMTP_PASSWORD")
sender = os.getenv("SMTP_FROM") or username

receiver = input("Nhập email nhận thử: ").strip()

msg = EmailMessage()
msg["Subject"] = "Dental Clinic - Test SMTP"
msg["From"] = sender
msg["To"] = receiver
msg.set_content(
    "Xin chào! Đây là email kiểm tra SMTP "
    "từ hệ thống Dental Clinic."
)

try:
    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.ehlo()
        smtp.starttls(context=ssl.create_default_context())
        smtp.ehlo()
        smtp.login(username, password)
        smtp.send_message(msg)

    print("GUI EMAIL THANH CONG!")

except Exception as e:
    print("GUI EMAIL THAT BAI:", type(e).__name__, str(e))
