"""Create a real NURSE account using the server's password hash format."""
from getpass import getpass
from datetime import datetime

from server.database import get_connection
from server.socket_handler import _hash_password


def main():
    username = input("Nurse username [nurse01]: ").strip() or "nurse01"
    full_name = input("Full name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone (optional): ").strip() or None
    password = getpass("Password (minimum 8 characters): ")
    confirm = getpass("Confirm password: ")

    if not full_name or not email:
        print("Full name and email are required.")
        return
    if len(password) < 8:
        print("Password must contain at least 8 characters.")
        return
    if password != confirm:
        print("Passwords do not match.")
        return

    parts = full_name.split()
    first_name = parts[-1]
    last_name = " ".join(parts[:-1])
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    password_hash = _hash_password(password)

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM users WHERE username=%s OR email=%s",
                (username, email)
            )
            if cursor.fetchone():
                print("Username or email already exists.")
                return

            cursor.execute(
                """INSERT INTO users
                (password,last_login,is_superuser,username,first_name,last_name,email,
                 is_staff,is_active,date_joined,role,phone_number,created_at,updated_at)
                VALUES (%s,NULL,0,%s,%s,%s,%s,0,1,%s,'NURSE',%s,%s,%s)""",
                (password_hash, username, first_name, last_name, email,
                 now, phone, now, now)
            )
        conn.commit()

    print(f"Created active NURSE account: {username}")


if __name__ == "__main__":
    main()
