# TaskFlow AI

## Project Overview

TaskFlow AI is an AI-assisted task management application designed to help managers distribute tasks more effectively and reduce uneven employee workloads.

The application evaluates employee availability, experience, assigned workload, task difficulty, priority, and deadlines to support informed assignment decisions. The Streamlit dashboard displays deadlines, workload summaries, and fairness metrics. Managers can review Gemini-generated recommendations, evaluate proposed changes, and approve assignments through the FastAPI backend, which stores records in SQLite.

AI recommendations are subject to backend validation and manager approval. The application does not automatically apply AI-generated assignments without approval.



## Features

- Create and update employee and task records.
- Manage employee availability, experience levels, and active or inactive status.
- Track active and completed tasks.
- Review assigned workload, available capacity, and upcoming deadlines.
- Identify overdue tasks and deadline capacity conflicts.
- View workload and fairness indicators.
- Generate AI-assisted assignment recommendations using Gemini.
- Review individual assignment impact and combined selected changes before approval.
- Apply or undo proposed recommendations before saving changes.
- Validate proposed assignments against employee eligibility, experience, and deadline capacity requirements.
- Revalidate and save approved assignments using atomic database transactions.
- Maintain an audit log of approved AI assignment changes.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python 3.12 | Application logic, calculations, and automated tests |
| FastAPI | Backend REST API and request validation |
| Pydantic | Data models and input validation |
| SQLite | Employee, task, assignment, and audit log storage |
| Streamlit | Manager interface and dashboard |
| Google Gemini | AI-assisted assignment recommendations |
| unittest | Automated unit and integration testing |
| Coverage.py | Code coverage measurement |
| Ruff | Automated code linting |
| Bandit | Static security analysis |
| pip-audit | Dependency vulnerability scanning |
| GitHub Actions | Automated integration, deployment, and distribution workflows |

## Repository structure

| Location | Contents |
| --- | --- |
| `backend/` | API endpoints, database operations, workload calculations, assignment validation, fairness metrics, and Gemini integration |
| `frontend/` | Streamlit interface and shared API client |
| `tests/` | Automated unit, integration, frontend, and regression tests |
| `benchmarks/` | Performance benchmark scripts |
| `docs/` |  Application guides, technical documentation, diagrams, reports, and supporting evidence |
| `.github/workflows/` | GitHub Actions CI/CD workflow configuration |
| `setup.py` | Installation, dependency setup, database initialization, and optional sample data |
| `run.py` | Startup, service readiness checks, browser launch, and shutdown |
| `requirements.txt` | Pinned backend, frontend, and test dependencies |
| `ruff.toml` | Project-specific linting configuration |

## Quick Start

### Prerequisites

- Python 3.12.x
- Internet access to install dependencies.
- Internet access and a Gemini API key to generate AI recommendations.

SQLite is included with Python. Employee management, task management, and workload views work without a Gemini API key.

### 1. Check Python and set up the Application

Open a terminal in the project root, where `setup.py`, `run.py`, and `requirements.txt` are located.

**macOS and Linux**

```sh
python3.12 --version
python3.12 setup.py
```

**Windows PowerShell**

```powershell
py -3.12 --version
py -3.12 setup.py
```

Setup creates or reuses `.venv`, installs `requirements.txt`, runs database initialization, and copies `backend/.env.example` to `backend/.env` if the environment file does not already exist. An existing `backend/.env` is preserved.

For optional sample employees and tasks, use the seeded setup command instead:

```sh
# macOS and Linux
python3.12 setup.py --seed
```

```powershell
# Windows PowerShell
py -3.12 setup.py --seed
```

Setup and startup use the project virtual environment directly; activation is not required. If `.venv` was created with another Python version, see the [installation troubleshooting guide](docs/INSTALLATION_GUIDE.md#troubleshooting) before reusing it.

### 2. Configure Gemini

To enable AI recommendations, obtain a Gemini API key using the [Gemini API key guide](https://ai.google.dev/gemini-api/docs/api-key).

Edit `backend/.env` and set:

```dotenv
GEMINI_API_KEY=your_key_here
```

Keep this file local. Do not add your API key to `backend/.env.example`. This file is a template tracked in version control. Recommendation generation sends employee, task, and workload information to Gemini. Use sample records for demonstrations. 

### 3. Start the application

**macOS and Linux**

```sh
python3.12 run.py
```

**Windows PowerShell**

```powershell
py -3.12 run.py
```

The launcher starts FastAPI and Streamlit on localhost, checks service readiness, and attempts to open the application in a browser.

- Application: http://127.0.0.1:8501
- API health check: http://127.0.0.1:8000/health
- Interactive API documentation: http://127.0.0.1:8000/docs

If the browser does not open automatically, open the application URL manually. Keep the launcher terminal open and press **Ctrl+C** there to stop both services.

For manual installation, separate service startup, and troubleshooting, see the [Installation Guide](docs/INSTALLATION_GUIDE.md).

### Try the application

1. Open **Employees**, select **Add Employee**, and save a sample employee with 40 available hours per week.
2. Open **Tasks**, select **Add Task**, and create an **Easy** task estimated at 2 hours. Choose a deadline at least one week in the future and leave it **Unassigned**.
3. Refresh the page and confirm that both records remain available.
4. Open the **Dashboard** and review employee counts, active task counts, workload summaries, and warnings.
5. With Gemini configured, select **Generate AI Recommendations**.
6. Review each recommendation and its **Assignment Impact**.
7. Select **Apply** on a valid recommendation to stage it for review.
8. Review **Selected Changes**, then select **Approve Selected Changes** when enabled.
9. Open **Tasks** and confirm that **Assigned To** shows the approved employee.

Selecting **Apply** stages a proposed change. Final manager approval saves the assignment.

AI-generated recommendations may vary between requests. If no recommendations are generated, review the existing employee and task records or try another sample scenario.

For detailed instructions and application screenshots, see the [User Manual](docs/USER_MANUAL.md).

## Documentation

### Application Guides

- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [User Manual](docs/USER_MANUAL.md)

### Technical Documentation

- [API Endpoint Reference](docs/API_ENDPOINT_REFERENCE.md)
- [System Architecture Diagram](docs/diagrams/taskflowai-architecture.png)
- [Entity Relationship Diagram](docs/diagrams/taskflowai-erd.png)

### Testing and Delivery

- [Testing Guide](docs/TESTING_GUIDE.md)
- [End-to-End Testing Report](docs/reports/END_TO_END_TESTING_REPORT.pdf)
- [Performance Testing Report](docs/reports/PERFORMANCE_REPORT.md)
- [CI/CD Guide](docs/CI_CD_GUIDE.md)
- [Automated Tests](tests/)
- [CI/CD Workflows](.github/workflows/)
- [Performance Benchmark Scripts](benchmarks/)

### Team Collaboration

- [Collaboration Guide](docs/COLLABORATION_GUIDE.md)

Additional supporting evidence is available in the [docs directory](docs/).

## Security and limitations

TaskFlow AI is a locally hosted prototype intended for demonstration and testing.

- The application does not include user authentication or role-based access controls.
- The launcher binds FastAPI and Streamlit to `127.0.0.1`.
- Keep API keys, `backend/.env`, and local databases out of version control and distribution packages.
- Backend input validation, parameterized SQL queries, and secure error handling help protect application data.
- SQLite database file permissions are restricted on POSIX systems. Database encryption is not implemented.
- Gemini recommendation generation requires internet access and a valid API key.
- Recommendation generation sends employee, task, and workload information to an external AI service. Use sample data for testing.
- AI-generated recommendations are subject to backend validation and manager approval.
- Selected assignments are revalidated before approval and saved using atomic database transactions.
- Approved AI assignment changes are recorded in an audit log.
- Fairness metrics evaluate current workload distribution rather than historical assignment patterns.
- Recorded performance measurements describe local tests with sample data.

## Team Contributions

TaskFlow AI was developed as a team project for CMSC 495 at the University of Maryland Global Campus.

- **Mariah Higgins:** System architecture, database development, backend development, workload and fairness calculations, dashboard development, AI integration, security, automated testing, CI/CD, final documentation revisions, and final integration.
- **Tasia Alexander:** Interface design and development, API integration, AI integration, security safeguards, application testing, and testing documentation.
- **London Lee:** API endpoint development, initial documentation drafts, and Alpha dependency setup.

See the [Collaboration Guide](docs/COLLABORATION_GUIDE.md) for examples of team collaboration and peer review.