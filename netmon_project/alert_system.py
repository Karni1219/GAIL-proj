"""
alert_system.py
Alert System module.

Periodically checks for unacknowledged alerts raised by the scanner
(e.g. new/unknown device connections) and notifies the administrator.
In this demonstration, notification is via console output; the same
function can be extended to send an email, a Telegram message, or a
desktop notification.
"""

from datetime import datetime
from db import get_connection


def check_new_device_alerts():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, a.message, a.timestamp, d.ip_address, d.mac_address
        FROM alerts a
        LEFT JOIN devices d ON a.device_id = d.id
        WHERE a.acknowledged = 0
        ORDER BY a.timestamp DESC
    """)
    alerts = cur.fetchall()

    if not alerts:
        print(f"[AlertSystem] No pending alerts at {datetime.now()}.")
    else:
        for a in alerts:
            print(f"\U0001F6A8 ALERT [{a['timestamp']}]: {a['message']}")

    conn.close()
    return alerts


def acknowledge_alert(alert_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE alerts SET acknowledged = 1 WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()
    print(f"[AlertSystem] Alert {alert_id} acknowledged.")


def mark_device_known(device_id):
    """Mark a device as known/trusted so future alerts are not raised for it."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE devices SET is_known = 1 WHERE id = ?", (device_id,))
    conn.commit()
    conn.close()
    print(f"[AlertSystem] Device {device_id} marked as known/trusted.")


if __name__ == "__main__":
    check_new_device_alerts()
