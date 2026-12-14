import unittest

from server.management_handler import ManagementRequestHandler
from server.socket_handler import SocketRequestHandler


class AssistantCursor:
    def __init__(self, role="DENTAL_ASSISTANT"):
        self.role = role
        self.result = None
        self.rows = []
        self.lastrowid = 32
        self.executed = []

    def execute(self, query, params=None):
        self.executed.append((query, params))
        self.result = None
        self.rows = []
        if "SELECT id, role, is_active FROM users" in query:
            self.result = {"id": 7, "role": self.role, "is_active": 1}
        elif "FROM assistant_appointment_assignments" in query:
            self.result = {"appointment_id": params[0]}

    def executemany(self, query, rows):
        self.executed.append((query, list(rows)))

    def fetchone(self):
        return self.result

    def fetchall(self):
        return self.rows


class FakeCursor:
    def __init__(self, role="CLINIC_MANAGER", current_status="PENDING"):
        self.role = role
        self.current_status = current_status
        self.result = None
        self.rows = []
        self.rowcount = 1
        self.executed = []

    def execute(self, query, params=None):
        self.executed.append((query, params))
        self.result = None
        self.rows = []
        if "SELECT id, username, first_name, last_name, role, is_active FROM users" in query:
            self.result = {
                "id": params[0],
                "username": "clinic_manager",
                "role": self.role,
                "is_active": 1,
            }
        elif "SELECT status FROM assistant_equipment_reports" in query:
            self.result = {"status": self.current_status}
        elif "SELECT status FROM assistant_supply_reports" in query:
            self.result = {"status": self.current_status}
        elif "FROM assistant_equipment_handover h" in query:
            self.rows = [
                {
                    "id": 9,
                    "assistant_id": 7,
                    "assistant_username": "assistant",
                    "appointment_id": None,
                    "handover_date": "2026-12-14",
                    "receiver_name": "manager",
                    "handover_note": None,
                    "status": "COMPLETED",
                    "confirmed_at": "2026-12-14",
                    "created_at": "2026-12-14",
                    "item_id": 22,
                    "equipment_name": "Mirror",
                    "quantity": 2,
                    "condition_status": "GOOD",
                    "item_note": None,
                },
                {
                    "id": 9,
                    "assistant_id": 7,
                    "assistant_username": "assistant",
                    "appointment_id": None,
                    "handover_date": "2026-12-14",
                    "receiver_name": "manager",
                    "handover_note": None,
                    "status": "COMPLETED",
                    "confirmed_at": "2026-12-14",
                    "created_at": "2026-12-14",
                    "item_id": 23,
                    "equipment_name": "Tray",
                    "quantity": 1,
                    "condition_status": "NEEDS_CLEANING",
                    "item_note": "Clean",
                },
            ]

    def fetchone(self):
        return self.result

    def fetchall(self):
        return self.rows


class AssistantManagementLinkTests(unittest.TestCase):
    def test_assistant_can_submit_supply_report_over_socket_dispatch(self):
        cursor = AssistantCursor()
        result = SocketRequestHandler()._dispatch(
            cursor,
            None,
            "assistant_create_supply_report",
            {
                "supply_name": "Medical gloves",
                "current_quantity": 0,
                "minimum_quantity": 5,
                "requested_quantity": 10,
                "unit": "box",
                "report_type": "OUT_OF_STOCK",
            },
            7,
        )
        self.assertTrue(result["success"])
        self.assertTrue(any(
            "INSERT INTO assistant_supply_reports" in query
            for query, _ in cursor.executed
        ))

    def test_assistant_server_rejects_empty_stock_mislabeled_as_low(self):
        result = SocketRequestHandler()._dispatch(
            AssistantCursor(),
            None,
            "assistant_create_supply_report",
            {
                "supply_name": "Medical gloves",
                "current_quantity": 0,
                "minimum_quantity": 5,
                "requested_quantity": 10,
                "unit": "box",
                "report_type": "LOW_STOCK",
            },
            7,
        )
        self.assertFalse(result["success"])
        self.assertIn("Đã hết", result["message"])

    def test_manager_socket_action_loads_assistant_equipment_reports(self):
        handler = SocketRequestHandler()
        cursor = FakeCursor()
        result = handler._dispatch(
            cursor, None, "mgmt_assistant_equipment_reports", {}, 5
        )
        self.assertTrue(result["success"])
        self.assertTrue(any(
            "FROM assistant_equipment_reports" in query
            for query, _ in cursor.executed
        ))

    def test_hr_role_cannot_review_assistant_reports(self):
        with self.assertRaises(PermissionError):
            ManagementRequestHandler().handle(
                FakeCursor(role="HR_ADMIN"),
                "mgmt_assistant_equipment_reports",
                {},
                5,
            )

    def test_manager_can_update_pending_equipment_report(self):
        cursor = FakeCursor(current_status="PENDING")
        result = ManagementRequestHandler().handle(
            cursor,
            "mgmt_update_assistant_equipment_report",
            {
                "report_id": 4,
                "status": "PROCESSING",
                "resolution_note": "Đã tiếp nhận",
            },
            5,
        )
        self.assertTrue(result["success"])
        self.assertEqual(result["data"]["status"], "PROCESSING")
        self.assertTrue(any(
            "UPDATE assistant_equipment_reports" in query
            for query, _ in cursor.executed
        ))

    def test_manager_can_finish_supply_report_for_assistant_to_review(self):
        cursor = FakeCursor()
        result = ManagementRequestHandler().handle(
            cursor,
            "mgmt_update_assistant_supply_report",
            {
                "report_id": 6,
                "status": "COMPLETED",
                "resolution_note": "Đã bổ sung vào kho",
            },
            5,
        )
        self.assertTrue(result["success"])
        self.assertEqual(result["data"]["status"], "COMPLETED")
        self.assertTrue(any(
            "UPDATE assistant_supply_reports" in query
            for query, _ in cursor.executed
        ))

    def test_manager_must_explain_report_rejection(self):
        result = ManagementRequestHandler().handle(
            FakeCursor(),
            "mgmt_update_assistant_supply_report",
            {"report_id": 6, "status": "REJECTED"},
            5,
        )
        self.assertFalse(result["success"])
        self.assertIn("lý do", result["message"])

    def test_handover_list_groups_each_item_under_its_handover(self):
        result = ManagementRequestHandler().handle(
            FakeCursor(),
            "mgmt_assistant_equipment_handovers",
            {},
            5,
        )
        self.assertTrue(result["success"])
        self.assertEqual(len(result["data"]), 1)
        self.assertEqual(
            [item["equipment_name"] for item in result["data"][0]["items"]],
            ["Mirror", "Tray"],
        )

    def test_manager_cannot_reopen_a_resolved_equipment_report(self):
        result = ManagementRequestHandler().handle(
            FakeCursor(current_status="RESOLVED"),
            "mgmt_update_assistant_equipment_report",
            {"report_id": 4, "status": "PROCESSING"},
            5,
        )
        self.assertFalse(result["success"])
        self.assertIn("Không thể chuyển", result["message"])


if __name__ == "__main__":
    unittest.main()
