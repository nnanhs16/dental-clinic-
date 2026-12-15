"""Open the dedicated system administration client."""
from client.patient_main import main


ADMIN_ROLES = frozenset({"SYSTEM_ADMIN"})


if __name__ == "__main__":
    main(allowed_roles=ADMIN_ROLES, module_name="MOD-11 · Quản trị hệ thống")
