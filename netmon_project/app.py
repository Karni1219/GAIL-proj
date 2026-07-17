"""
app.py
Flask Dashboard for the Network Device & Traffic Log Management System.

Routes:
  /            - Main dashboard: device list, top bandwidth users, alerts
  /devices     - Full device table
  /alerts      - Alerts table with acknowledge action
"""

from flask import Flask, render_template, redirect, url_for

import reports
from alert_system import acknowledge_alert
from db import init_db

app = Flask(__name__)


@app.route("/")
def dashboard():
    devices = reports.all_devices()
    top_users = reports.top_bandwidth_users(5)
    alerts = reports.pending_alerts()
    total_devices = reports.device_count()
    return render_template(
        "dashboard.html",
        devices=devices,
        top_users=top_users,
        alerts=alerts,
        total_devices=total_devices,
    )


@app.route("/devices")
def devices_page():
    devices = reports.all_devices()
    return render_template("devices.html", devices=devices)


@app.route("/alerts")
def alerts_page():
    alerts = reports.pending_alerts()
    return render_template("alerts.html", alerts=alerts)


@app.route("/alerts/ack/<int:alert_id>")
def ack_alert(alert_id):
    acknowledge_alert(alert_id)
    return redirect(url_for("alerts_page"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
