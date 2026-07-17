"""
reports.py
SQL reporting / query module.

Provides the analytical queries used by both the CLI demonstration and
the Flask dashboard: top bandwidth consumers, unknown/new devices,
offline devices, and unacknowledged alerts.
"""

from db import get_connection


def top_bandwidth_users(limit=10):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT d.ip_address, d.mac_address,
               SUM(t.bytes_sent + t.bytes_recv) AS total_bytes
        FROM traffic_logs t
        JOIN devices d ON t.device_id = d.id
        GROUP BY d.id
        ORDER BY total_bytes DESC
        LIMIT ?
    """, (limit,))
    rows = cur.fetchall()
    conn.close()
    return rows


def unknown_devices(hours=24):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"""
        SELECT * FROM devices
        WHERE is_known = 0
        AND last_seen >= datetime('now', '-{hours} hours')
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def offline_devices(minutes=5):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(f"""
        SELECT * FROM devices
        WHERE last_seen < datetime('now', '-{minutes} minutes')
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def all_devices():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM devices ORDER BY last_seen DESC")
    rows = cur.fetchall()
    conn.close()
    return rows


def pending_alerts():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.*, d.ip_address, d.mac_address
        FROM alerts a
        LEFT JOIN devices d ON a.device_id = d.id
        WHERE a.acknowledged = 0
        ORDER BY a.timestamp DESC
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def device_count():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS c FROM devices")
    c = cur.fetchone()["c"]
    conn.close()
    return c


def print_summary():
    print("\n===== Top Bandwidth Users =====")
    for r in top_bandwidth_users(5):
        print(f"IP: {r['ip_address']:15} MAC: {r['mac_address']:18} "
              f"Total Bytes: {r['total_bytes']}")

    print("\n===== Devices currently in DB =====")
    for r in all_devices():
        print(f"ID:{r['id']:3} IP:{r['ip_address']:15} MAC:{r['mac_address']:18} "
              f"LastSeen:{r['last_seen']}")

    print("\n===== Pending Alerts =====")
    for r in pending_alerts():
        print(f"[{r['alert_type']}] {r['message']} (at {r['timestamp']})")


if __name__ == "__main__":
    print_summary()
