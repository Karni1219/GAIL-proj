"""
traffic_logger.py
Traffic Logger module.

Uses psutil to read per-interface network I/O counters (bytes/packets
sent and received) and stores periodic snapshots in the traffic_logs
table. In a real per-device deployment, each logged row would be
associated with a specific device_id (resolved from the source IP of
captured packets via scapy sniffing). For this demonstration we log
system-level interface traffic and associate it with the first device
record so the schema and reporting logic can be fully exercised.
"""

import psutil
import time
from datetime import datetime

from db import get_connection


def get_default_device_id(cur):
    cur.execute("SELECT id FROM devices ORDER BY id LIMIT 1")
    row = cur.fetchone()
    return row["id"] if row else None


def log_traffic_once():
    conn = get_connection()
    cur = conn.cursor()

    device_id = get_default_device_id(cur)
    if device_id is None:
        print("[TrafficLogger] No devices found in DB. Run scanner.py first.")
        conn.close()
        return

    stats = psutil.net_io_counters(pernic=True)
    for iface, data in stats.items():
        cur.execute(
            """
            INSERT INTO traffic_logs
                (device_id, bytes_sent, bytes_recv, packets_sent, packets_recv, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                device_id,
                data.bytes_sent,
                data.bytes_recv,
                data.packets_sent,
                data.packets_recv,
                datetime.now(),
            ),
        )
        print(f"[TrafficLogger] {iface}: sent={data.bytes_sent}B recv={data.bytes_recv}B "
              f"pkts_sent={data.packets_sent} pkts_recv={data.packets_recv}")

    conn.commit()
    conn.close()


def run_logger(interval_seconds=10, iterations=3):
    """Run the logger in a short loop (demo mode)."""
    print(f"[TrafficLogger] Starting traffic logging every {interval_seconds}s "
          f"for {iterations} iteration(s)...")
    for i in range(iterations):
        print(f"\n[TrafficLogger] Snapshot {i + 1}/{iterations} at {datetime.now()}")
        log_traffic_once()
        if i < iterations - 1:
            time.sleep(interval_seconds)
    print("[TrafficLogger] Done.")


if __name__ == "__main__":
    run_logger(interval_seconds=5, iterations=3)
