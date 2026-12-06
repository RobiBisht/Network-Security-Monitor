
import sqlite3
import unittest

from app.modules.alert_manager import (
    initialize_alert_table,
    save_alerts,
    get_alerts,
    update_alert_status
)


class TestAlertManager(unittest.TestCase):

    def setUp(self):
        self.connection = sqlite3.connect(":memory:")
        self.connection.row_factory = sqlite3.Row
        initialize_alert_table(self.connection)

    def tearDown(self):
        self.connection.close()

    def test_alert_table_creation(self):
        cursor = self.connection.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name='traffic_alerts'"
        )
        self.assertIsNotNone(cursor.fetchone())

    def test_save_alert(self):
        findings = [{
            "rule": "UNENCRYPTED_SERVICE",
            "severity": "Medium",
            "title": "FTP traffic observed",
            "description": "FTP traffic was detected.",
            "packet_count": 2,
            "recommendation": "Review the use of FTP."
        }]

        saved = save_alerts(self.connection, findings)

        self.assertEqual(saved, 1)

        alerts = get_alerts(self.connection)

        self.assertEqual(len(alerts), 1)
        self.assertEqual(alerts[0]["title"], "FTP traffic observed")
        self.assertEqual(alerts[0]["status"], "Open")

    def test_empty_alert_list(self):
        saved = save_alerts(self.connection, [])

        self.assertEqual(saved, 0)
        self.assertEqual(get_alerts(self.connection), [])

    def test_update_alert_status(self):
        findings = [{
            "rule": "REPEATED_DESTINATION",
            "severity": "Low",
            "title": "Repeated destination traffic",
            "description": "Repeated traffic detected.",
            "packet_count": 8,
            "recommendation": "Review the destination."
        }]

        save_alerts(self.connection, findings)
        alerts = get_alerts(self.connection)

        updated = update_alert_status(
            self.connection,
            alerts[0]["id"],
            "Reviewed"
        )

        self.assertTrue(updated)
        self.assertEqual(
            get_alerts(self.connection)[0]["status"],
            "Reviewed"
        )

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            update_alert_status(self.connection, 1, "Invalid")

    def test_nonexistent_alert(self):
        updated = update_alert_status(
            self.connection,
            999,
            "Resolved"
        )

        self.assertFalse(updated)


if __name__ == "__main__":
    unittest.main(verbosity=2)
