
from app.modules.packet_monitor import capture_packets


print("Starting packet monitoring...")
print("Capture duration: maximum 15 seconds")
print("Packet limit: 10")
print("-" * 50)

try:
    packets = capture_packets(packet_count=10, timeout=15)

    if packets:
        print("\nCAPTURED PACKETS\n")

        for number, packet in enumerate(packets, start=1):
            print(f"Packet {number}")
            for key, value in packet.items():
                print(f"  {key}: {value}")
            print("-" * 40)

    else:
        print("No IP packets captured.")

except PermissionError:
    print("Permission denied. Run the terminal as Administrator.")

except Exception as error:
    print(f"Monitoring error: {error}")
