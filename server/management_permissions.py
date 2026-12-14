"""Owner-delegated controls within the clinic manager role."""
GROUPS = {
    "operations": frozenset({
        "mgmt_operations_overview", "mgmt_tasks", "mgmt_create_task",
        "mgmt_update_task", "mgmt_delete_task",
    }),
    "inventory": frozenset({
        "mgmt_supplies", "mgmt_create_supply", "mgmt_update_supply",
        "mgmt_adjust_supply_stock", "mgmt_purchase_requests",
        "mgmt_create_purchase_request", "mgmt_review_purchase_request",
    }),
}
GROUP_BY_ACTION = {action: group for group, actions in GROUPS.items() for action in actions}


def overrides(cursor, user_id):
    cursor.execute("SELECT permission_code,allowed FROM management_permissions WHERE user_id=%s", (user_id,))
    return {row["permission_code"]: bool(row["allowed"]) for row in cursor.fetchall()}


def check(cursor, user, action):
    group = GROUP_BY_ACTION.get(action)
    if user["role"] == "CLINIC_MANAGER" and group and not overrides(cursor, user["id"]).get(group, True):
        raise PermissionError("Chủ phòng khám đã thu hồi quyền cho nhóm chức năng này.")
