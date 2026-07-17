# Network Device & Traffic Log Management System
**GAIL Internship Project — Karni Singh (22BCON1219)**

---

## Step 1 — Dependencies Install Karo

VS Code me Terminal kholo (Ctrl + `) aur yeh run karo:

```bash
pip install flask psutil scapy
```

---

## Step 2 — Ek-Ek Module Run Karo (Is Order Me)

### Database banao
```bash
python db.py
```
Expected output:
```
[DB] Database initialised at .../db/network.db
```

---

### Scanner chalao (devices dhundho)
```bash
python scanner.py
```
Expected output:
```
[Scanner] Reading local interfaces...
[Scanner] Scanning ARP table for known hosts...
[Scanner] 3 device(s) processed, 3 new device(s) flagged.
```

---

### Traffic Logger chalao (bandwidth record karo)
```bash
python traffic_logger.py
```
Expected output:
```
[TrafficLogger] Snapshot 1/3 at 2026-...
[TrafficLogger] eth0: sent=43138B recv=84806B pkts_sent=369 pkts_recv=385
[TrafficLogger] Done.
```

---

### Reports dekho (SQL queries)
```bash
python reports.py
```
Expected output:
```
===== Top Bandwidth Users =====
IP: 192.168.1.1   MAC: aa:bb:cc:00:11:22   Total Bytes: 420233

===== Devices currently in DB =====
ID: 1  IP: 192.168.1.1   MAC: aa:bb:cc:00:11:22   LastSeen: 2026-...

===== Pending Alerts =====
[NEW_DEVICE] Unknown device detected: aa:bb:cc:00:11:22 (192.168.1.1)
```

---

### Alert System chalao
```bash
python alert_system.py
```
Expected output:
```
🚨 ALERT [2026-...]: Unknown device detected: aa:bb:cc:00:11:22 (192.168.1.1)
🚨 ALERT [2026-...]: Unknown device detected: aa:bb:cc:00:11:23 (192.168.1.10)
🚨 ALERT [2026-...]: Unknown device detected: aa:bb:cc:00:11:24 (192.168.1.25)
```

---

### Flask Dashboard chalao
```bash
python app.py
```
Expected output:
```
* Running on http://127.0.0.1:5000
```

Browser me open karo:
- **Dashboard:** http://localhost:5000
- **Devices:**   http://localhost:5000/devices
- **Alerts:**    http://localhost:5000/alerts

Dashboard band karna ho toh terminal me **Ctrl + C** press karo.

---

## Project Structure

```
netmon_project/
├── db.py                # Database schema & connection
├── scanner.py           # Device discovery (ARP)
├── traffic_logger.py    # Bandwidth/packet logging
├── reports.py           # SQL reporting queries
├── alert_system.py      # Alert checking & acknowledgement
├── app.py               # Flask web dashboard
├── requirements.txt     # Python dependencies
├── templates/
│   ├── base.html        # Shared layout & CSS
│   ├── dashboard.html   # Main dashboard page
│   ├── devices.html     # Devices list page
│   └── alerts.html      # Alerts page
└── db/
    └── network.db       # SQLite database (auto-created)
```

---

## Note
- `db/` folder **automatically ban jaata hai** pehli baar db.py run karne par
- Agar ARP scan kaam nahi karta (permissions issue) toh scanner automatically **demo devices seed** kar deta hai — baaki sab kuch bilkul kaam karega
- Dashboard stop karne ke baad **data save rehta hai** database me — dobara app.py chalao toh wahi data dikhega
