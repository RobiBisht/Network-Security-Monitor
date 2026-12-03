import psutil
import socket


def get_network_interfaces():

    interfaces = psutil.net_if_addrs()

    result = []

    for interface, addresses in interfaces.items():

        interface_data = {
            "interface": interface,
            "ip_addresses": [],
            "mac_addresses": []
        }

        for address in addresses:

            if address.family == socket.AF_INET:

                interface_data["ip_addresses"].append(
                    address.address
                )

            elif address.family == psutil.AF_LINK:

                interface_data["mac_addresses"].append(
                    address.address
                )

        result.append(interface_data)

    return result


def get_network_statistics():

    stats = psutil.net_io_counters()

    return {
        "bytes_sent": stats.bytes_sent,
        "bytes_received": stats.bytes_recv,
        "packets_sent": stats.packets_sent,
        "packets_received": stats.packets_recv
    }
