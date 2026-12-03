# NetGuard – Network Security Monitoring and Analysis System

## 1. Project Overview

NetGuard is a Python-based network security monitoring and analysis system developed using Flask. It monitors network interfaces, captures network packets, stores packet information, analyzes traffic patterns, and generates security alerts based on predefined detection rules.

The system provides a web-based dashboard for viewing network information, reviewing security alerts, examining captured packets, and generating PDF security reports.

## 2. Features

- **Network Interface Monitoring:** Displays available network interfaces and their information.
- **Packet Capture:** Captures network packets using Scapy.
- **Packet History:** Stores captured packet information in an SQLite database.
- **Traffic Analysis:** Examines captured traffic for predefined suspicious patterns.
- **Security Alerts:** Generates alerts when configured detection rules identify relevant traffic patterns.
- **Alert Management:** Supports searching, filtering, reviewing, resolving, and reopening alerts.
- **Dashboard:** Displays network monitoring and alert statistics.
- **CSV Export:** Exports filtered security alert records.
- **PDF Reports:** Generates downloadable security monitoring reports.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Flask | Web application framework |
| Scapy | Network packet capture and analysis |
| SQLite | Database |
| psutil | Network interface information |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Dashboard and packet page functionality |
| ReportLab | PDF report generation |

## 4. Project Structure

```text
Network-Security-Monitor/
├── app/
│   ├── database/
│   ├── modules/
│   ├── static/
│   ├── templates/
│   ├── __init__.py
│   └── routes.py
├── docs/
├── reports/
├── screenshots/
├── config.py
├── requirements.txt
├── run.py
├── test_alert_manager.py
├── test_monitor.py
├── test_packet_monitor.py
└── test_traffic_analyzer.py
```

## 5. Installation and Setup

### Prerequisites

- Python 3
- pip
- Windows, Linux, or another supported Python environment

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Network-Security-Monitor
```

Replace `YOUR_GITHUB_REPOSITORY_URL` with your actual repository URL.

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

### Step 3: Activate the virtual environment

Windows CMD:

```cmd
venv\Scripts\activate
```

### Step 4: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the application

```bash
python run.py
```

Open the following address in your browser:

```text
http://127.0.0.1:5000
```

## 6. Main Application Modules

| Module | Responsibility |
|---|---|
| network_monitor.py | Network interface monitoring |
| packet_monitor.py | Network packet capture and history |
| traffic_analyzer.py | Traffic pattern analysis |
| alert_manager.py | Security alert management |
| report_generator.py | PDF security report generation |
| routes.py | Flask application routes |
| db.py | Database operations |

## 7. Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/dashboard` | Dashboard statistics |
| GET | `/api/packets` | Packet data |
| GET | `/api/packets/history` | Stored packet history |
| GET | `/api/packets/analyze` | Packet traffic analysis |
| GET | `/api/alerts` | Retrieve security alerts |
| GET | `/api/alerts/statistics` | Alert statistics |
| POST | `/api/alerts/<alert_id>/status` | Update alert status |
| GET | `/api/reports/security` | Download PDF security report |

## 8. Testing

The project includes separate test files for important components:

- `test_monitor.py`
- `test_packet_monitor.py`
- `test_traffic_analyzer.py`
- `test_alert_manager.py`

Run an individual test using:

```bash
python test_monitor.py
```

Replace the filename to run another test.

## 9. Security and Limitations

- Packet capture should only be performed on networks and devices for which the operator has authorization.
- Detection rules identify traffic patterns that may require investigation; an alert does not independently prove malicious activity.
- Results depend on the available network traffic and configured detection rules.
- The project is intended as an educational network security monitoring system, not a replacement for enterprise-grade security monitoring solutions.

## 10. Future Enhancements

- More advanced traffic detection rules.
- IP reputation and threat intelligence integration.
- Real-time alert notifications.
- Improved traffic visualization.
- User authentication and role-based access control.
- Additional report formats and analytics.

## 11. Project Purpose

This project demonstrates practical implementation of network monitoring, packet analysis, security alert management, database integration, and report generation using Python and Flask.

**Project Name:** NetGuard  
**Project Type:** Academic Cyber Security Project
