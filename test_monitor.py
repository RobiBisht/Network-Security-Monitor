from app.modules.network_monitor import (
    get_network_interfaces,
    get_network_statistics
)

print("NETWORK INTERFACES")

for interface in get_network_interfaces():
    print(interface)


print("\nNETWORK STATISTICS")

print(get_network_statistics())