from collections import Counter


# Ports commonly associated with unencrypted services.
UNENCRYPTED_PORTS = {
    21: "FTP",
    23: "Telnet"
}

# Number of packets to the same destination endpoint
# that triggers a repeated-traffic observation.
REPEATED_TRAFFIC_THRESHOLD = 8


def analyze_packets(packets):
    findings = []

    # Rule 1: Look for FTP or Telnet traffic.
    for port, service in UNENCRYPTED_PORTS.items():
        matching_packets = [
            packet for packet in packets
            if packet.get("source_port") == port
            or packet.get("destination_port") == port
        ]

        if matching_packets:
            findings.append({
                "rule": "UNENCRYPTED_SERVICE",
                "severity": "Medium",
                "title": f"{service} traffic observed",
                "description": (
                    f"{len(matching_packets)} captured packet(s) "
                    f"used port {port}, commonly associated with {service}."
                ),
                "packet_count": len(matching_packets),
                "recommendation": (
                    f"Review whether {service} is required. "
                    "Prefer encrypted alternatives where possible."
                )
            })

    # Rule 2: Look for repeated traffic to the same destination.
    destination_counts = Counter(
        (
            packet.get("destination_ip"),
            packet.get("destination_port")
        )
        for packet in packets
        if packet.get("destination_ip")
    )

    for (destination_ip, destination_port), count in destination_counts.items():
        if count >= REPEATED_TRAFFIC_THRESHOLD:
            findings.append({
                "rule": "REPEATED_DESTINATION",
                "severity": "Low",
                "title": "Repeated destination traffic",
                "description": (
                    f"{count} captured packets were sent to "
                    f"{destination_ip}, destination port "
                    f"{destination_port if destination_port is not None else 'unknown'}."
                ),
                "destination_ip": destination_ip,
                "destination_port": destination_port,
                "packet_count": count,
                "recommendation": (
                    "Review the destination and determine whether "
                    "this traffic pattern is expected."
                )
            })

    return {
        "status": "success",
        "packets_analyzed": len(packets),
        "total_findings": len(findings),
        "findings": findings
    }
