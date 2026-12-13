"""Tạo hoặc đổi mật khẩu quản trị gốc từ terminal trên máy chủ."""
import argparse
from getpass import getpass

from server.admin_handler import ADMIN_ROLE, policy
from server.database import get_connection
from server.socket_handler import _hash_password


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("username")
    parser.add_argument("--email", help="Bắt buộc khi tạo tài khoản mới.")
    args = parser.parse_args()
    username = args.username.strip()
    if not 4 <= len(username) <= 150:
        parser.error("Tên đăng nhập phải có 4 đến 150 ký tự.")
    if args.email and ("@" not in args.email or len(args.email) > 254):
        parser.error("Email không hợp lệ.")
    password = getpass("Mật khẩu quản trị: ")
    if password != getpass("Nhập lại mật khẩu: "):
        parser.error("Hai mật khẩu không khớp.")
    with get_connection() as connection, connection.cursor() as cursor:
        if not policy(cursor, "password_min_length") <= len(password) <= 128:
            parser.error("Mật khẩu không đạt chính sách độ dài.")
        cursor.execute("SELECT id, role, is_superuser FROM users WHERE username=%s FOR UPDATE",
                       (username,))
        account = cursor.fetchone()
        if account and (account["role"] != ADMIN_ROLE or not account["is_superuser"]):
            parser.error("Tên đăng nhập đang thuộc một tài khoản khác.")
        if account:
            cursor.execute(
                "UPDATE users SET password=%s,is_active=1,updated_at=NOW(6) WHERE id=%s",
                (_hash_password(password), account["id"]),
            )
        else:
            if not args.email:
                parser.error("Cần --email khi tạo tài khoản quản trị gốc.")
            cursor.execute(
                "INSERT INTO users(username,email,role,is_active,password,is_staff,is_superuser,"
                "first_name,last_name,date_joined,created_at,updated_at) "
                "VALUES(%s,%s,%s,1,%s,1,1,'','',NOW(6),NOW(6),NOW(6))",
                (username, args.email, ADMIN_ROLE, _hash_password(password)),
            )
        connection.commit()
    print("Đã lưu quản trị gốc. Khởi động lại Socket Server để hủy các phiên cũ.")


if __name__ == "__main__":
    main()
