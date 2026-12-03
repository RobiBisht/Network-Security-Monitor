
from datetime import datetime

from scapy.all import sniff, IP, TCP, UDP, ICMP


def analyze_packet(packet):
    """
    Extract basic metadata from a network packet.
    Does not store packet payload or message contents.
    """

    if IP not in packet:
        return None

    ip_layer = packet[IP]

    packet_data = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_ip": ip_layer.src,
        "destination_ip": ip_layer.dst,
        "protocol": "OTHER",
        "source_port": None,
        "destination_port": None,
        "packet_size": len(packet)
    }

    if TCP in packet:
        packet_data["protocol"] = "TCP"
        packet_data["source_port"] = packet[TCP].sport
        packet_data["destination_port"] = packet[TCP].dport

    elif UDP in packet:
        packet_data["protocol"] = "UDP"
        packet_data["source_port"] = packet[UDP].sport
        packet_data["destination_port"] = packet[UDP].dport

    elif ICMP in packet:
        packet_data["protocol"] = "ICMP"

    return packet_data


def capture_packets(packet_count=10, timeout=15, interface=None):
    """
    Capture a limited number of packets from an authorized interface.
    Returns basic packet metadata.
    """

    captured_packets = []

    def process_packet(packet):
        packet_data = analyze_packet(packet)

        if packet_data:
            captured_packets.append(packet_data)

    sniff(
        iface=interface,
        prn=process_packet,
        count=packet_count,
        timeout=timeout,
        store=False
    )

    return captured_packets
