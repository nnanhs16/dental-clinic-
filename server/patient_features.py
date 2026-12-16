"""Nghiep vu bo sung rieng cho tai khoan benh nhan: OTP, thong bao, diem thuong."""
import hashlib
import os
import secrets
import smtplib
import ssl
from datetime import datetime, timedelta
from email.message import EmailMessage
from urllib.parse import urlencode
from urllib.request import Request, urlopen


def _hash_otp(code, salt):
    return hashlib.sha256((salt + code).encode("utf-8")).hexdigest()


def _send_email(to_email, subject, body):
    host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    port = int(os.getenv("SMTP_PORT", "587"))
    username = os.getenv("SMTP_USERNAME", "")
    password = os.getenv("SMTP_PASSWORD", "")
    sender = os.getenv("SMTP_FROM", username)
    if not username or not password or not sender:
        raise RuntimeError("Chua cau hinh SMTP_USERNAME/SMTP_PASSWORD/SMTP_FROM trong .env")
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = to_email
    msg.set_content(body)
    with smtplib.SMTP(host, port, timeout=20) as smtp:
        smtp.starttls(context=ssl.create_default_context())
        smtp.login(username, password)
        smtp.send_message(msg)


def send_appointment_confirmation(to_email, patient_name, appointment_id, service_name, doctor_name, appointment_datetime, reason):
    """Gui email xac nhan da tiep nhan yeu cau dat lich."""
    if not to_email:
        raise ValueError("Tai khoan benh nhan chua cap nhat email.")

    try:
        appointment_text = appointment_datetime.strftime("%d/%m/%Y %H:%M")
    except AttributeError:
        appointment_text = str(appointment_datetime)

    body = (
        f"Xin chao {patient_name or 'Quy khach'},\n\n"
        f"Dental Clinic da tiep nhan yeu cau dat lich cua ban.\n\n"
        f"Ma lich hen: #{appointment_id}\n"
        f"Dich vu: {service_name}\n"
        f"Bac si: {doctor_name or 'Dang cap nhat'}\n"
        f"Thoi gian: {appointment_text}\n"
        f"Ly do kham: {reason}\n"
        f"Trang thai: Dang cho xac nhan (PENDING)\n\n"
        "Luu y: Email nay xac nhan he thong da tiep nhan yeu cau, "
        "khong phai thong bao lich da duoc bac si xac nhan.\n\n"
        "Tran trong,\nDental Clinic"
    )
    _send_email(to_email, f"Dental Clinic - Xac nhan tiep nhan lich hen #{appointment_id}", body)


def _send_sms(to_phone, body):
    sid = os.getenv("TWILIO_ACCOUNT_SID", "")
    token = os.getenv("TWILIO_AUTH_TOKEN", "")
    from_phone = os.getenv("TWILIO_FROM_NUMBER", "")
    if not sid or not token or not from_phone:
        raise RuntimeError("Chua cau hinh TWILIO_ACCOUNT_SID/TWILIO_AUTH_TOKEN/TWILIO_FROM_NUMBER trong .env")
    import base64
    url = f"https://api.twilio.com/2010-04-01/Accounts/{sid}/Messages.json"
    payload = urlencode({"To": to_phone, "From": from_phone, "Body": body}).encode()
    auth = base64.b64encode(f"{sid}:{token}".encode()).decode()
    req = Request(url, data=payload, headers={"Authorization": f"Basic {auth}"})
    # Chuyen so Viet Nam dang 0xxxxxxxxx sang dinh dang E.164 neu can.
    if to_phone.startswith("0"):
        to_phone = "+84" + to_phone[1:]
        payload = urlencode({"To": to_phone, "From": from_phone, "Body": body}).encode()
        req = Request(url, data=payload, headers={"Authorization": f"Basic {auth}"})
    with urlopen(req, timeout=20) as response:
        if response.status not in (200, 201):
            raise RuntimeError("Twilio khong chap nhan gui SMS.")


def issue_otp(cursor, user_id, channel, purpose, destination):
    channel = channel.upper()
    if channel not in ("EMAIL", "SMS"):
        return False, "Kenh xac minh khong hop le."
    if not destination:
        return False, "Tai khoan chua co thong tin lien he."
    cursor.execute("SELECT id FROM patient_otp_codes WHERE user_id=%s AND purpose=%s AND used_at IS NULL AND expires_at>NOW()", (user_id, purpose))
    if cursor.fetchone():
        return False, "Ma OTP vua duoc gui. Vui long doi het hieu luc truoc khi gui lai."
    code = f"{secrets.randbelow(1000000):06d}"
    salt = secrets.token_hex(16)
    digest = _hash_otp(code, salt)
    cursor.execute("INSERT INTO patient_otp_codes(user_id,channel,purpose,code_hash,salt,expires_at,created_at) VALUES(%s,%s,%s,%s,%s,DATE_ADD(NOW(),INTERVAL 5 MINUTE),NOW())", (user_id, channel, purpose, digest, salt))
    message = f"Ma xac minh Dental Care cua ban la {code}. Ma co hieu luc trong 5 phut. Khong chia se ma nay voi bat ky ai."
    try:
        if channel == "EMAIL":
            _send_email(destination, "Ma OTP Dental Care", message)
        else:
            _send_sms(destination, message)
    except Exception as exc:
        cursor.execute("DELETE FROM patient_otp_codes WHERE user_id=%s AND purpose=%s AND code_hash=%s", (user_id, purpose, digest))
        print(f"[OTP DELIVERY ERROR] {exc}")
        return False, str(exc)
    return True, f"Da gui ma OTP den {destination}. Ma het han sau 5 phut."


def verify_otp(cursor, user_id, purpose, code, channel=None):
    if channel:
        cursor.execute(
            "SELECT id,code_hash,salt FROM patient_otp_codes "
            "WHERE user_id=%s AND purpose=%s AND channel=%s "
            "AND used_at IS NULL AND expires_at>NOW() ORDER BY id DESC LIMIT 1",
            (user_id, purpose, str(channel).upper()),
        )
    else:
        cursor.execute(
            "SELECT id,code_hash,salt FROM patient_otp_codes "
            "WHERE user_id=%s AND purpose=%s AND used_at IS NULL "
            "AND expires_at>NOW() ORDER BY id DESC LIMIT 1",
            (user_id, purpose),
        )
    row = cursor.fetchone()
    if not row or _hash_otp(str(code).strip(), row["salt"]) != row["code_hash"]:
        return False
    cursor.execute("UPDATE patient_otp_codes SET used_at=NOW() WHERE id=%s", (row["id"],))
    return True


def tier_for_points(points):
    if points >= 1000:
        return "VANG"
    if points >= 500:
        return "BAC"
    return "DONG"


def refresh_reminders(cursor, patient_id):
    cursor.execute("""SELECT id,service_name,appointment_datetime FROM appointments
        WHERE patient_id=%s AND UPPER(status) IN ('PENDING','CONFIRMED')
        AND appointment_datetime BETWEEN NOW() AND DATE_ADD(NOW(),INTERVAL 24 HOUR)""", (patient_id,))
    for appt in cursor.fetchall():
        cursor.execute("SELECT id FROM patient_notifications WHERE patient_id=%s AND notification_key=%s", (patient_id, f"REMINDER-{appt['id']}"))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO patient_notifications(patient_id,notification_key,title,content,created_at) VALUES(%s,%s,%s,%s,NOW())", (patient_id, f"REMINDER-{appt['id']}", "Nhac lich kham", f"Ban co lich {appt['service_name']} vao {appt['appointment_datetime']}."))
