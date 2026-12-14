"""Create example users in an isolated local demo database."""
import os

from client.config.login_roles import LOGIN_ROLES
from server.database import get_connection
from server.socket_handler import _check_password, _hash_password


DEMO_PASSWORD = "dental123"


def ensure_demo_accounts(cursor):
    cursor.execute("SELECT DATABASE() AS name")
    if not cursor.fetchone()["name"].endswith("_demo"):
        raise ValueError("Bộ tài khoản demo chỉ dùng với database có tên kết thúc bằng _demo.")
    if os.getenv("DB_HOST", "127.0.0.1") not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("Bộ tài khoản demo chỉ dùng với MariaDB trên máy hiện tại.")

    ids = {}
    for role, label, username in LOGIN_ROLES:
        cursor.execute("SELECT id,role,password,is_active,is_superuser FROM users WHERE username=%s FOR UPDATE",
                       (username,))
        account = cursor.fetchone()
        privileged = role == "SYSTEM_ADMIN"
        if account:
            if (account["role"] != role or not account["is_active"]
                    or bool(account["is_superuser"]) != privileged
                    or not _check_password(DEMO_PASSWORD, account["password"])):
                raise ValueError(f"Tài khoản {username} đã được dùng. Hãy chọn database demo mới.")
            ids[role] = account["id"]
            continue
        cursor.execute(
            "INSERT INTO users(username,email,role,is_active,password,is_staff,is_superuser,"
            "first_name,last_name,date_joined,created_at,updated_at) "
            "VALUES(%s,%s,%s,1,%s,%s,%s,%s,'',NOW(6),NOW(6),NOW(6))",
            (username, username + "@example.invalid", role, _hash_password(DEMO_PASSWORD),
             privileged, privileged, label + " demo"),
        )
        user_id = cursor.lastrowid
        ids[role] = user_id
        if role == "PATIENT":
            cursor.execute(
                "INSERT INTO patients(patient_code,full_name,date_of_birth,gender,address,occupation,"
                "created_at,updated_at,user_id) VALUES('DEMO-PATIENT','Bệnh nhân demo',NULL,'','','',NOW(6),NOW(6),%s)",
                (user_id,),
            )
    return ids


def main():
    with get_connection() as connection, connection.cursor() as cursor:
        ensure_demo_accounts(cursor)
        connection.commit()
    print("Đã tạo hoặc kiểm tra các tài khoản demo. Mật khẩu chung: dental123")
    for _, label, username in LOGIN_ROLES:
        print(f"{label}: {username}")


if __name__ == "__main__":
    main()
