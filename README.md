# NetGuard – Network Security Monitoring and Analysis System

## 1. Project Overview

NetGuard is a Python-based network security monitoring and analysis system developed using Flask.

It monitors network interfaces, captures IP packet metadata, stores packet information in an SQLite database, analyzes traffic patterns, and generates security alerts using predefined detection rules.

The system provides a web-based interface for monitoring network activity, examining captured packets, managing security alerts, and generating downloadable PDF security reports.

## 2. Features

- **Network Interface Monitoring:** Displays available network interfaces, IPv4 addresses, and MAC addresses.
- **Network Statistics:** Displays system-wide bytes and packets sent and received.
- **Packet Capture:** Captures IPv4 packets using Scapy.
- **Packet History:** Stores packet metadata in an SQLite database.
- **Traffic Analysis:** Identifies configured traffic patterns, including FTP/Telnet port usage and repeated destination traffic.
- **Security Alerts:** Generates alerts based on predefined detection rules.
- **Alert Management:** Supports searching, filtering, viewing details, and updating alert statuses.
- **Dashboard:** Displays network statistics, interfaces, device information, and alert statistics.
- **CSV Export:** Exports packet records and filtered security alert records.
- **PDF Reports:** Generates downloadable security monitoring reports.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.14.10 | Main programming language |
| Flask | Web application framework |
| Scapy | Network packet capture |
| SQLite | Database |
| psutil | Network interface and statistics monitoring |
| HTML | Web page structure |
| CSS | User interface styling |
| JavaScript | Dashboard and packet monitoring functionality |
| ReportLab | PDF report generation |
| python-dotenv | Environment variable configuration |

## 4. Project Structure

```text
Network-Security-Monitor/
│
├── app/
│   ├── database/
│   │   ├── db.py
│   │   └── network_monitor.db
│   │
│   ├── modules/
│   │   ├── alert_manager.py
│   │   ├── network_monitor.py
│   │   ├── packet_monitor.py
│   │   ├── report_generator.py
│   │   └── traffic_analyzer.py
│   │
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   ├── js/
│   │   │   ├── dashboard.js
│   │   │   └── packet_monitor.js
│   │   ├── alerts.html
│   │   └── reports.html
│   │
│   ├── templates/
│   │   ├── index.html
│   │   └── packets.html
│   │
│   ├── __init__.py
│   └── routes.py
│
├── docs/
│   └── NetGuard_Final_Project_Report.docx
│
├── screenshots/
│   └── Project screenshots
│
├── tests/
│   ├── manual/
│   │   ├── test_monitor.py
│   │   └── test_packet_monitor.py
│   │
│   └── unit/
│       ├── test_alert_manager.py
│       └── test_traffic_analyzer.py
│
├── config.py
├── requirements.txt
├── run.py
├── README.md
└── .gitignore
```

The virtual environment (`venv/`), `.env` file, Python cache files, and other locally generated files are excluded from version control where configured in `.gitignore`.

## 5. Installation and Setup

### Prerequisites

- Python 3
- pip
- Git
- Windows or another supported Python environment

### Step 1: Clone the repository

```bash
git clone https://github.com/RobiBisht/Network-Security-Monitor.git
cd Network-Security-Monitor
```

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
python -m pip install -r requirements.txt
```

### Step 5: Configure environment variables

Generate a random secret key:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Create a `.env` file in the project root directory and add:

```text
SECRET_KEY=PASTE_YOUR_GENERATED_SECRET_HERE
```

Keep this file private. Do not upload it to GitHub or share its contents.

### Step 6: Run the application

```bash
python run.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## 6. Main Application Modules

| Module | Responsibility |
|---|---|
| network_monitor.py | Retrieves network interfaces and system-wide network statistics |
| packet_monitor.py | Captures packets and extracts metadata |
| traffic_analyzer.py | Analyzes packet records using predefined detection rules |
| alert_manager.py | Creates, retrieves, and updates security alerts |
| report_generator.py | Generates PDF security reports |
| routes.py | Defines Flask web pages and API endpoints |
| db.py | Initializes and manages SQLite database connections |

## 7. Traffic Detection Rules

NetGuard currently implements two predefined detection rules.

### 7.1 Unencrypted Service Detection

Checks for packets using:

- Port 21 – commonly associated with FTP.
- Port 23 – commonly associated with Telnet.

A Medium-severity finding is generated when matching packets are observed.

This is port-based detection. It does not independently verify whether a connection is encrypted or whether the activity is malicious.

### 7.2 Repeated Destination Detection

Groups captured packets by destination IP address and destination port.

A Low-severity finding is generated when at least 8 matching packets are identified.

Repeated traffic can be normal network activity and does not independently prove malicious behavior.

## 8. Main Application Pages and API Endpoints

### Web Pages

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Network monitoring dashboard |
| GET | `/packets` | Packet monitoring interface |
| GET | `/alerts` | Security alert management |
| GET | `/reports` | Security reports interface |

### API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/packets` | Capture and store packet metadata |
| GET | `/api/packets/history` | Retrieve stored packet history |
| GET | `/api/packets/analyze` | Analyze stored packet records |
| GET | `/api/alerts` | Retrieve security alerts |
| POST | `/api/alerts/<alert_id>/status` | Update alert status |
| GET | `/api/alerts/statistics` | Retrieve alert statistics |
| GET | `/api/reports/security` | Generate and download PDF report |

## 9. Testing

The project includes automated unit tests and manual functional test scripts.

### Automated Unit Tests

Run the unit tests from the project root:

```cmd
python -m unittest discover -s tests\unit -v
```

The unit tests cover:

- Traffic analysis functionality.
- Security alert management functionality.

### Manual Functional Tests

Network monitoring:

```cmd
python tests\manual\test_monitor.py
```

Packet capture:

```cmd
python tests\manual\test_packet_monitor.py
```

Packet capture may require elevated permissions depending on the operating system and network interface.

### Verified Test Results

The following results were obtained during project testing:

- Traffic analyzer: 6 tests passed.
- Alert manager: 6 tests passed.
- Total automated unit tests: 12 passed.
- Failed tests: 0.
- Network monitoring functions executed successfully.
- Packet capture successfully captured 10 IP packets in a manual test.
- Main application pages returned HTTP 200 responses.
- PDF security report generation was tested successfully.

## 10. Security Considerations and Limitations

- Packet capture should only be performed on networks and devices for which the operator has authorization.
- The packet monitoring module stores selected packet metadata rather than packet payload contents.
- The current packet monitoring module processes IPv4 packets.
- Network statistics are system-wide and are not separated by individual application.
- Detection rules are predefined and do not constitute a complete intrusion detection system.
- FTP and Telnet detection is based on commonly associated port numbers.
- Repeated destination traffic may represent legitimate network activity.
- PDF reports are generated using saved security alerts rather than performing a fresh packet capture.
- The application is configured for local development and is not intended to be an internet-facing production server.
- The project is an educational network security monitoring system and is not a replacement for enterprise-grade security solutions.

## 11. Future Enhancements

- Additional traffic detection rules.
- IP reputation and threat intelligence integration.
- Real-time alert notifications.
- Improved traffic visualization.
- User authentication and role-based access control.
- Additional report formats and analytics.
- IPv6 packet monitoring.

## 12. Project Documentation

The project documentation and supporting evidence are available in the repository:

- `docs/NetGuard_Final_Project_Report.docx` – Final academic project report.
- `screenshots/` – Application interface and testing screenshots.
- `tests/` – Automated unit tests and manual functional test scripts.

## 13. Project Purpose

This project demonstrates the practical implementation of network monitoring, packet capture, traffic analysis, security alert management, database integration, and PDF report generation using Python and Flask.

**Project Name:** NetGuard

**Project Type:** Academic Cyber Security Project