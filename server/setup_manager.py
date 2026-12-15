"""Create a clinic manager account with a password entered securely in the terminal."""

import argparse
import secrets
from datetime import date
from getpass import getpass

from server.admin_handler import policy
from server.database import get_connection
from server.management_handler import _split_full_name
from server.socket_handler import _hash_password


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--username", required=True)
    parser.add_argument("--full-name", required=True)
    parser.add_argument("--email", required=True)
    args = parser.parse_args(argv)

    username = args.username.strip()
    full_name = args.full_name.strip()
    email = args.email.strip()
    if not 4 <= len(username) <= 150:
        parser.error("Username must contain 4 to 150 characters.")
    if not full_name or len(full_name) > 100:
        parser.error("Full name must contain 1 to 100 characters.")
    if (
        len(email) > 254
        or email.count("@") != 1
        or any(char.isspace() for char in email)
        or not all(email.split("@"))
    ):
        parser.error("Email is invalid.")

    password = getpass("New password (input hidden): ")
    if password != getpass("Confirm password: "):
        parser.error("Passwords do not match.")

    first_name, last_name = _split_full_name(full_name)
    with get_connection() as connection, connection.cursor() as cursor:
        minimum = policy(cursor, "password_min_length")
        if not minimum <= len(password) <= 128:
            parser.error(f"Password must contain {minimum} to 128 characters.")

        cursor.execute("SHOW TABLES LIKE %s", ("employees",))
        if not cursor.fetchone():
            parser.error(
                "The employees table is missing. Apply "
                "database/mod07_mod09_management.sql first."
            )

        cursor.execute(
            "SELECT id FROM users WHERE username=%s OR email=%s FOR UPDATE",
            (username, email),
        )
        if cursor.fetchone():
            parser.error("Username or email is already in use.")

        employee_code = "NV" + secrets.token_hex(3).upper()
        cursor.execute(
            "SELECT id FROM employees WHERE employee_code=%s",
            (employee_code,),
        )
        while cursor.fetchone():
            employee_code = "NV" + secrets.token_hex(3).upper()

        cursor.execute(
            "INSERT INTO users(password,last_login,is_superuser,username,first_name,last_name,"
            "email,is_staff,is_active,date_joined,role,phone_number,created_at,updated_at) "
            "VALUES(%s,NULL,0,%s,%s,%s,%s,1,1,NOW(6),'CLINIC_MANAGER',NULL,NOW(6),NOW(6))",
            (_hash_password(password), username, first_name, last_name, email),
        )
        user_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO employees(user_id,employee_code,full_name,department,position_title,"
            "employment_type,contract_status,hire_date,base_salary,phone_number,email,address,"
            "admin_document_note,created_at,updated_at) "
            "VALUES(%s,%s,%s,'Quản lý','Quản lý phòng khám','FULL_TIME','ACTIVE',%s,0,NULL,"
            "%s,NULL,NULL,NOW(6),NOW(6))",
            (user_id, employee_code, full_name, date.today().isoformat(), email),
        )
        connection.commit()

    print(f"Created clinic manager account {username} (employee code {employee_code}).")


if __name__ == "__main__":
    main()
