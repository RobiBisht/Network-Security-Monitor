
import unittest

from app.modules.traffic_analyzer import analyze_packets


def create_packet(
    protocol="TCP",
    source_port=50000,
    destination_port=443,
    destination_ip="192.0.2.10"
):
    return {
        "timestamp": "2026-12-03 20:00:00",
        "source_ip": "192.0.2.20",
        "destination_ip": destination_ip,
        "protocol": protocol,
        "source_port": source_port,
        "destination_port": destination_port,
        "packet_size": 100
    }


class TestTrafficAnalyzer(unittest.TestCase):

    def test_empty_packet_list(self):
        result = analyze_packets([])

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["packets_analyzed"], 0)
        self.assertEqual(result["total_findings"], 0)

    def test_ftp_detection(self):
        packets = [
            create_packet(destination_port=21)
        ]

        result = analyze_packets(packets)

        self.assertEqual(result["total_findings"], 1)
        self.assertEqual(
            result["findings"][0]["rule"],
            "UNENCRYPTED_SERVICE"
        )

    def test_telnet_detection(self):
        packets = [
            create_packet(destination_port=23)
        ]

        result = analyze_packets(packets)

        self.assertEqual(result["total_findings"], 1)
        self.assertIn(
            "Telnet",
            result["findings"][0]["title"]
        )

    def test_repeated_destination_detection(self):
        packets = [
            create_packet()
            for _ in range(8)
        ]

        result = analyze_packets(packets)

        self.assertEqual(result["total_findings"], 1)
        self.assertEqual(
            result["findings"][0]["rule"],
            "REPEATED_DESTINATION"
        )

    def test_below_repeated_threshold(self):
        packets = [
            create_packet()
            for _ in range(7)
        ]

        result = analyze_packets(packets)

        self.assertEqual(result["total_findings"], 0)

    def test_normal_traffic(self):
        packets = [
            create_packet(destination_port=443),
            create_packet(destination_port=80),
            create_packet(destination_port=53)
        ]

        result = analyze_packets(packets)

        self.assertEqual(result["total_findings"], 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
