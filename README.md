# TaskFlow AI

TaskFlow AI helps managers assign tasks based on employee availability, experience, and workload. The Streamlit dashboard displays deadlines, workload summaries, and fairness metrics. Managers can review Gemini-generated recommendations, evaluate proposed changes, and approve assignments through the FastAPI backend, which stores records in SQLite.

## Features

- Create and update employee and task records.
- Review availability, assigned workload, and upcoming deadlines.
- View workload and fairness indicators.
- Generate AI-assisted assignment recommendations using Gemini.
- Review assignment impact and selected changes before approval.
- Validate proposed assignments through the backend.
- Save approved assignments in SQLite.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python | Application logic, calculations, and automated tests |
| FastAPI | Backend API and request validation |
| SQLite | Employee, task, and assignment storage |
| Streamlit | Manager interface and dashboard |
| Google Gemini | AI-assisted assignment recommendations |
| GitHub Actions | Automated integration and distribution workflows |

## Project structure

| Location | Contents |
| --- | --- |
| `backend/` | API endpoints, database operations, workload calculations, assignment validation, fairness metrics, and Gemini integration |
| `frontend/` | Streamlit interface and shared API client |
| `tests/` | Automated unit and integration tests |
| `benchmarks/` | Performance benchmark scripts |
| `docs/` | Installation guide, API reference, and supporting documentation |
| `.github/workflows/` | GitHub Actions workflow configuration |
| `setup.py` | Installation, dependency setup, database initialization, and optional sample data |
| `run.py` | Startup, service readiness checks, browser launch, and shutdown |
| `requirements.txt` | Pinned backend, frontend, and test dependencies |

## Prerequisites

- **Python 3.12.x.** The setup script requires the Python 3.12 minor version and rejects Python 3.13 and other minor versions.
- Internet access to install dependencies.
- Internet access and a Gemini API key to generate AI recommendations.

SQLite is included with Python. Employee management, task management, and workload views work without a Gemini API key.

## Quick start

Open a terminal in the project root, where `setup.py`, `run.py`, and `requirements.txt` are located.

### 1. Check Python and set up the application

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

Keep this file local. Recommendation generation sends employee, task, and workload information to Gemini. Use sample records for demonstrations.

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

## Try the application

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

## Automated testing

After setup, run the test suite from the project root using the project virtual environment.

**macOS and Linux**

```sh
.venv/bin/python -m unittest discover -s tests -v
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The automated tests use temporary databases and mocked Gemini responses. The test suite can run without starting the application services.

Final test counts, coverage results, and security findings should be recorded with the tested commit, test date, environment, and supporting reports.

## CI/CD and distribution packages

The supplied GitHub Actions workflow runs on unfiltered push events, including branch and tag pushes, and pull requests targeting `main`. Its test and security jobs run independently; the temporary deployment and distribution packaging depend on both succeeding. It configures coverage reports, `pip-audit`, Bandit, deployment smoke tests, and four downloadable artifacts. See the [CI/CD Guide](docs/CI_CD_GUIDE.md) for the exact commands, artifact names, and release scope.

To review the workflow and its evidence:

1. Open the repository on GitHub and select **Actions**.
2. Open the workflow run for the relevant branch or commit.
3. Review job results and logs.
4. Download available coverage reports, security reports, deployment evidence, and the distribution package from **Artifacts**.

Use the distribution package produced from the final integrated code after the required checks pass. Extract the ZIP, open the extracted project root, and follow the quick start above.

The [workflow configuration](.github/workflows/) and the selected run are the sources for exact triggers, commands, artifact names, and current results.

## Performance testing

The following results are the recorded alpha benchmark baseline. They were measured using sequential requests against a local FastAPI server with a seeded SQLite database.

| Endpoint | Requests | Average response time | Successful requests |
| --- | ---: | ---: | ---: |
| GET `/employees` | 20 | 15.81 ms | 20/20 |
| GET `/tasks` | 20 | 12.54 ms | 20/20 |
| GET `/workloads` | 20 | 21.73 ms | 20/20 |
| POST `/recommendations/evaluate` | 20 | 16.76 ms | 20/20 |
| POST `/recommendations` | 3 | 1,143.61 ms | 3/3 |

All 83 requests completed successfully in that benchmark. Local backend operations averaged under 22 milliseconds. Gemini recommendation generation averaged approximately 1.14 seconds, including external API response time.

These measurements apply to the recorded local test conditions. Concurrent users, larger datasets, network conditions, and external API behavior can affect performance.

To reproduce the benchmark, start the application, configure Gemini, and run the appropriate command from the project root:

```sh
# macOS and Linux
.venv/bin/python benchmarks/benchmark.py
```

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe benchmarks\benchmark.py
```

The evaluation benchmark uses sample task and employee IDs. Update those IDs if they do not match the database. Sample tasks may have fixed deadlines; use a future deadline when testing a new recommendation.

The benchmark does not approve or persist task assignments. Gemini generation requests consume API quota.

## Security and limitations

TaskFlow AI is a locally hosted prototype intended for demonstration and testing.

- The documented alpha does not include user authentication or role-based access controls.
- The launcher binds FastAPI and Streamlit to `127.0.0.1`.
- Keep API keys, `backend/.env`, and local databases out of version control and distribution packages.
- Gemini recommendation generation requires internet access and a valid API key.
- Recommendation generation sends employee, task, and workload information to an external AI service. Use sample data for testing.
- Backend validation and manager approval are part of the assignment workflow.
- Recorded performance measurements describe local tests with sample data.

## Documentation and supporting files

- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [User Manual](docs/USER_MANUAL.md)
- [API endpoint reference](docs/API_ENDPOINT_REFERENCE.md)
- [Testing Guide](docs/TESTING_GUIDE.md)
- [CI/CD Guide](docs/CI_CD_GUIDE.md)
- [Alpha Testing report](<docs/Alpha Tetsing.pdf>)
- [Supporting documentation](docs/)
- [Automated tests](tests/)
- [CI/CD workflows](.github/workflows/)
- [Benchmark scripts](benchmarks/)
