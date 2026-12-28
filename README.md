# RDRS — Ransomware Detection and Response System

## Project Overview

RDRS is a Python-based cybersecurity project designed to
detect suspicious file activity associated with ransomware
behavior and generate security alerts using rule-based
behavioral analysis.

The system monitors a controlled sandbox environment,
analyzes file entropy and system activity, calculates threat
scores, and preserves incident evidence for investigation.

The project was developed as an educational cybersecurity
internship project.

## Objectives

- Monitor file system activity in real time.
- Identify suspicious file modifications and renaming.
- Calculate Shannon entropy for readable files.
- Monitor system process activity.
- Calculate weighted threat scores.
- Generate security alerts and incident records.
- Preserve evidence without damaging original files.
- Provide a web-based security monitoring dashboard.
- Generate structured incident reports.
- Support deployment using Docker.

## Key Features

### File Monitoring
Monitors file creation, modification, deletion and movement
inside a controlled sandbox directory using Watchdog.

### Entropy Analysis
Uses Shannon entropy to identify files containing highly
random data that may resemble encrypted content.

### Process Monitoring
Collects process identifiers, CPU usage, memory consumption
and available process metadata using psutil.

### Threat Detection
Uses configurable rules and weighted indicators to determine
a threat score between 0 and 100.

### Incident Response
Generates alerts and preserves evidence by copying affected
files into a dedicated quarantine directory.

The system operates in simulation mode and does not
automatically terminate processes or delete original files.

### Security Dashboard
Provides threat scores, historical charts, file events,
process information, security alerts and incident records.

### Incident Reporting
Exports incident reports in JSON and CSV formats.

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core application development |
| FastAPI | REST API |
| Uvicorn | Application server |
| SQLite | Database |
| SQLAlchemy | Database operations |
| Watchdog | File system monitoring |
| psutil | Process monitoring |
| PyYAML | Configuration management |
| Loguru | Logging |
| HTML, CSS, JavaScript | Web dashboard |
| Pytest | Automated testing |
| Docker | Containerization |
| Docker Compose | Container deployment |
| Git | Version control |

## System Architecture

```mermaid
flowchart TD
    A[Sandbox File Activity] --> B[File Monitor]
    C[System Processes] --> D[Process Monitor]
    B --> E[Entropy Analysis]
    B --> F[Detection Engine]
    E --> F
    D --> F
    F --> G[Threat Scoring]
    G --> H[Incident Response]
    H --> I[Evidence Preservation]
    G --> J[SQLite Database]
    H --> J
    J --> K[FastAPI]
    K --> L[Web Dashboard]
    J --> M[Incident Reports]
```

## Project Structure

```text
RDRS/
├── app/
│   ├── api/
│   ├── core/
│   ├── dashboard/
│   ├── database/
│   ├── detectors/
│   ├── reports/
│   └── main.py
├── tests/
├── config.yaml
├── simulate_attack.py
├── requirements.txt
├── requirements-docker.txt
├── pytest.ini
├── Dockerfile
├── docker-compose.yml
├── docker_start.py
├── .dockerignore
├── .gitignore
└── README.md
```

Runtime data and log directories are generated locally
and excluded from version control.

## Threat Scoring Model

| Indicator | Weight |
|-----------|--------|
| Rapid file activity | 40 |
| Mass file renaming | 30 |
| High file entropy | 25 |
| CPU spike | 15 |
| Unknown process | 10 |

The combined score is capped at 100.

| Score | Threat Level |
|-------|--------------|
| 0–39 | NORMAL |
| 40–69 | WARNING |
| 70–100 | CRITICAL |

Process-based attribution is not verified in the
current implementation.

## Local Installation

### Prerequisites

- Python 3.15 was used for native Windows testing.
- Git
- Windows PowerShell or Command Prompt

### Create a virtual environment

```powershell
python -m venv .venv
```

Activate the environment in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Start the monitoring engine

```powershell
python -m app.main
```

### Start the REST API

Open a separate terminal with the virtual environment
activated.

```powershell
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

Dashboard:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

## Docker Deployment

The Docker deployment was tested using Linux containers
and Python 3.13 through Docker Desktop on Windows.

Build and start the container:

```bash
docker compose up --build -d
```

Check container status:

```bash
docker compose ps
```

View application logs:

```bash
docker compose logs rdrs
```

Dashboard:

http://127.0.0.1:8001

API documentation:

http://127.0.0.1:8001/docs

Stop the container:

```bash
docker compose down
```

Persistent Docker volumes retain the application data
and logs.

## Safe Simulation

RDRS includes a controlled simulation script that generates
dummy files and renames them within a dedicated sandbox.

It does not deploy actual ransomware.

Run locally while the monitoring engine is active:

```bash
python simulate_attack.py
```

Run inside Docker:

```bash
docker compose exec rdrs python simulate_attack.py
```

## Incident Report Generation

Local:

```bash
python -m app.reports.reporter
```

Docker:

```bash
docker compose exec rdrs python -m app.reports.reporter
```

Reports are generated in JSON and CSV formats.

## REST API

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Security dashboard |
| GET | /health | Application health |
| GET | /status | Monitoring status |
| GET | /events | File events |
| GET | /alerts | Security alerts |
| GET | /processes | Process records |
| GET | /scores | Threat score history |
| GET | /incidents | Security incidents |
| GET | /reports | Available reports |
| POST | /scan | Sandbox scan |
| POST | /settings | Update configuration |

## Automated Testing

Run tests locally:

```bash
python -m pytest tests --cov=app --cov-report=term-missing
```

Run tests inside a separate Docker container:

```bash
docker run --rm rdrs:1.0 python -m pytest tests --cov=app --cov-report=term-missing
```

## Evaluation Results

Results recorded during controlled development testing:

| Metric | Windows | Docker Linux |
|--------|---------|--------------|
| File events | 84 | 74 |
| Security alerts | 2 | 2 |
| Incidents | 1 | 1 |
| Highest score | 95/100 | 95/100 |
| Evidence files verified | 17 | 25 |
| Tests passed | 43 | 43 |
| Recorded coverage | 95% | 94% |

The Windows coverage result was recorded before the final
reporter correction. The final Docker test run recorded
43 passed tests and one warning.

Coverage refers to Python statement coverage, not
ransomware detection accuracy.

Differences in file event counts can occur because of
platform-specific file system monitoring behavior.

## Security and Ethical Considerations

- File monitoring is restricted to the configured sandbox.
- Simulation uses generated test files.
- Original files are not automatically deleted.
- Evidence is preserved through copying.
- Automatic process termination is disabled.
- The Docker dashboard is exposed only on the local host.
- Private runtime records are excluded from Git.

## Limitations

- RDRS is an educational prototype, not a replacement
  for enterprise antivirus or endpoint protection.
- Detection is based on heuristic rules.
- Legitimate high-entropy files may produce false positives.
- Process attribution is not verified.
- The Docker version monitors its isolated environment
  rather than all Windows host processes.
- Testing was performed using controlled simulations,
  not live ransomware samples.

## Future Improvements

- Improved process attribution.
- More comprehensive detection rules.
- False-positive reduction.
- Authenticated dashboard access.
- Additional platform compatibility testing.
- Expanded automated test coverage.

## Developer

Yash Thakor

Bachelor of Computer Applications (BCA)

Cybersecurity Internship Project

## Development Assistance

AI-assisted guidance was used during development,
debugging and documentation. The application was
implemented and tested in a controlled local environment.

## Disclaimer

This software is intended for educational and defensive
cybersecurity purposes only.