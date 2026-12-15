"""Open the dedicated recruitment client."""
from client.patient_main import main


RECRUITMENT_ROLES = frozenset({"HR_STAFF", "CLINIC_MANAGER", "CLINIC_OWNER"})


if __name__ == "__main__":
    main(allowed_roles=RECRUITMENT_ROLES, module_name="MOD-10 · Tuyển dụng")
