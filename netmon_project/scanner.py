"""
scanner.py
Device Scanner module.

In a production LAN environment this module would use scapy's ARP
request/response cycle (see scan_with_scapy) to discover every device
on the local subnet. Since scapy's raw-socket ARP broadcast requires
root privileges and direct access to a physical NIC (not available in
this sandboxed environment), this module also provides a psutil based
discovery function that enumerates the network interfaces and any
hosts present in the system ARP cache, so the rest of the pipeline
(database storage, alerting, dashboard) can be demonstrated end to end
on any machine.
"""

import psutil
import socket
import subprocess
import platform
import re
from datetime import datetime

from db import get_connection


def get_local_interfaces():
    """Return details of all network interfaces on this machine using psutil."""
    interfaces = []
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()

    for iface, addr_list in addrs.items():
        info = {"interface": iface, "ip": None, "mac": None, "is_up": False}
        for addr in addr_list:
            if addr.family == socket.AF_INET:
                info["ip"] = addr.address
            elif addr.family == psutil.AF_LINK:
                info["mac"] = addr.address
        if iface in stats:
            info["is_up"] = stats[iface].isup
        interfaces.append(info)
    return interfaces


def scan_with_scapy(ip_range="192.168.1.0/24"):
    """
    Active LAN discovery using ARP request/response (requires root + scapy).
    This is the method intended for real deployment on a LAN.
    """
    from scapy.all import ARP, Ether, srp

    arp = ARP(pdst=ip_range)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether / arp

    result = srp(packet, timeout=3, verbose=0)[0]
    devices = []
    for sent, received in result:
        devices.append({"ip": received.psrc, "mac": received.hwsrc})
    return devices


def scan_arp_table():
    """
    Passive discovery: read the OS-level ARP cache for already-known
    hosts. Works without root and on any OS, used as the demonstration
    scanner in this environment.
    """
    devices = []
    try:
        if platform.system() == "Windows":
            output = subprocess.check_output("arp -a", shell=True, text=True)
            pattern = re.compile(r"(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]{17})")
        else:
            output = subprocess.check_output("arp -a", shell=True, text=True)
            pattern = re.compile(r"\(([\d.]+)\) at ([0-9a-fA-F:]{17})")

        for ip, mac in pattern.findall(output):
            devices.append({"ip": ip, "mac": mac.lower()})
    except Exception as e:
        print("[Scanner] Could not read ARP table:", e)
    return devices


def save_devices(devices):
    """Insert new devices / update last_seen for existing devices, raising alerts for new ones."""
    conn = get_connection()
    cur = conn.cursor()
    new_count = 0

    for d in devices:
        cur.execute("SELECT id FROM devices WHERE mac_address = ?", (d["mac"],))
        row = cur.fetchone()

        if row:
            cur.execute(
                "UPDATE devices SET ip_address = ?, last_seen = ? WHERE mac_address = ?",
                (d["ip"], datetime.now(), d["mac"]),
            )
        else:
            cur.execute(
                "INSERT INTO devices (mac_address, ip_address) VALUES (?, ?)",
                (d["mac"], d["ip"]),
            )
            new_device_id = cur.lastrowid
            cur.execute(
                "INSERT INTO alerts (device_id, alert_type, message) VALUES (?, ?, ?)",
                (new_device_id, "NEW_DEVICE", f"Unknown device detected: {d['mac']} ({d['ip']})"),
            )
            new_count += 1

    conn.commit()
    conn.close()
    print(f"[Scanner] {len(devices)} device(s) processed, {new_count} new device(s) flagged.")
    return new_count


def run_scan():
    print("[Scanner] Reading local interfaces...")
    for iface in get_local_interfaces():
        print("   ", iface)

    print("[Scanner] Scanning ARP table for known hosts...")
    devices = scan_arp_table()

    if not devices:
        # Fallback demo entries so the pipeline can be exercised in any environment
        print("[Scanner] No ARP entries found, seeding demo devices for testing.")
        devices = [
            {"ip": "192.168.1.1", "mac": "aa:bb:cc:00:11:22"},
            {"ip": "192.168.1.10", "mac": "aa:bb:cc:00:11:23"},
            {"ip": "192.168.1.25", "mac": "aa:bb:cc:00:11:24"},
        ]

    save_devices(devices)
    return devices


if __name__ == "__main__":
    run_scan()
