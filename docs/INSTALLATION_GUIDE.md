# TaskFlow AI Installation Guide

This guide covers installation, optional sample data, Gemini configuration, startup, shutdown, database maintenance, and troubleshooting on macOS, Linux, and Windows PowerShell.

## 1. Prerequisites

### Python 3.12.x

`setup.py` explicitly requires Python **3.12.x**. Python 3.13 and other minor versions are rejected by the setup script. A `python` command that points to another version will not work for setup.

Check that Python 3.12 is available:

**macOS and Linux**

```sh
python3.12 --version
```

**Windows PowerShell**

```powershell
py -3.12 --version
```

The result should begin with `Python 3.12.`. If the command is unavailable, install Python 3.12 before proceeding.

### Project files and internet access

Obtain the repository checkout or extract the team's distribution ZIP. Open a terminal in the project root, where these items are located:

- `setup.py`
- `run.py`
- `requirements.txt`
- `backend/`, including `init_db.py`, `seed_db.py`, and `.env.example`
- `frontend/`
- `tests/`

An internet connection is required for dependency installation. A Gemini API key and internet access are needed to generate AI recommendations. Employee management, task management, and workload views work without a Gemini key.

SQLite is included with Python; a separate database server is not required.

### Dependencies

The exact dependency versions are pinned in [requirements.txt](../requirements.txt).

| Area | Packages in the requirements file |
| --- | --- |
| Backend and Gemini | `fastapi`, `uvicorn`, `pydantic`, `python-dotenv`, `google-genai` |
| Frontend | `streamlit`, `pandas`, `requests` |
| Testing and coverage | `httpx`, `httpx2`, `coverage` |

The requirements file includes `--prefer-binary`, which asks pip to prefer available binary wheels.

## 2. Automatic setup

If the project already has a `.venv` directory, the setup script checks its Python version before reusing it. If the existing virtual environment does not use Python 3.12, setup stops without automatically replacing it. See [troubleshooting](#troubleshooting) for instructions on replacing an incompatible virtual environment.

### Standard installation

Run one command from the project root:

**macOS and Linux**

```sh
python3.12 setup.py
```

**Windows PowerShell**

```powershell
py -3.12 setup.py
```

The script performs these steps in order:

1. Verifies that the interpreter running setup is Python 3.12.
2. Creates `.venv` if its expected Python executable does not exist, or verifies that the existing virtual environment uses Python 3.12.
3. Installs the packages in `requirements.txt` using the virtual environment's Python.
4. Runs `backend.init_db` using that environment to initialize SQLite without removing existing data.
5. If requested, runs `backend.seed_db` to load sample employees and tasks.
6. Copies `backend/.env.example` to `backend/.env` if `.env` does not already exist.

An existing `backend/.env` is left in place.

Successful setup prints:

```text
TaskFlow AI setup complete!
```

Setup and the launcher use `.venv` directly. You do not need to activate it for these commands.

### Installation with optional sample data

Use the seeded command instead of standard setup when sample records are wanted:

**macOS and Linux**

```sh
python3.12 setup.py --seed
```

**Windows PowerShell**

```powershell
py -3.12 setup.py --seed
```

The seeded installation creates three sample employees and six sample tasks. Task deadlines are calculated relative to the date the sample data is created.

The sample records demonstrate different employee experience levels, availability, task priorities, difficulty levels, overdue deadlines, and unassigned work.

Seeding is skipped if the database already contains employee or task records. Existing records are not overwritten or duplicated.

Sample data is optional and is intended for demonstration and testing.

## 3. Configure Gemini

### Configuration file

After successful automatic setup, open `backend/.env` in a plain-text or code editor. Set the Gemini key:

```dotenv
GEMINI_API_KEY=your_key_here
```

Replace `your_key_here` with the key for your Gemini account. See the [Gemini API key guide](https://ai.google.dev/gemini-api/docs/api-key).

Do not enter your API key in `backend/.env.example`. This file is a template tracked in version control. Enter your key in the generated `backend/.env` file instead.

Keep the file local and exclude API keys from commits, screenshots, reports, and distribution packages. Use sample records because generating recommendations sends employee, task, and workload information to Gemini.

Restart the application after changing the backend configuration.

### Environment variables

| Variable | Purpose | Configuration |
| --- | --- | --- |
| `GEMINI_API_KEY` | Enables Gemini recommendation generation | Set in `backend/.env` |
| `TASKFLOW_API_URL` | Tells the frontend where the backend is running | The launcher sets it to `http://127.0.0.1:8000` for the frontend process |

`run.py` supplies its own `TASKFLOW_API_URL` value when launching Streamlit. To use different service addresses, start the services manually with matching frontend configuration.

## 4. Start the application

Run the launcher from the project root:

**macOS and Linux**

```sh
python3.12 run.py
```

**Windows PowerShell**

```powershell
py -3.12 run.py
```

Before launching services, `run.py` checks that the virtual environment's Python executable and `backend/taskflow.db` exist. It then:

1. Starts FastAPI on `127.0.0.1:8000`.
2. Waits for an HTTP 200 response from `/health`.
3. Starts Streamlit on `127.0.0.1:8501` with the local backend URL.
4. Waits for an HTTP 200 response from Streamlit's `/_stcore/health` endpoint.
5. Prints the application URL and attempts to open a browser.
6. Monitors both service processes while the launcher remains running.

Each service readiness check has a 30-second timeout.

| Service | Address |
| --- | --- |
| Application | http://127.0.0.1:8501 |
| Backend health | http://127.0.0.1:8000/health |
| Interactive API documentation | http://127.0.0.1:8000/docs |
| Frontend health | http://127.0.0.1:8501/_stcore/health |

Successful startup prints:

```text
TaskFlow AI is running!
Application URL: http://127.0.0.1:8501
Press Ctrl+C to stop the application.
```

If automatic browser opening fails, open http://127.0.0.1:8501 manually. The launcher continues running after a browser-opening failure.

The launcher uses fixed localhost addresses and ports. It does not provide command-line port options.

## 5. Stop the application

Press **Ctrl+C** in the terminal running the launcher. The launcher attempts to stop Streamlit and FastAPI. For each process, it first requests termination, waits up to five seconds, then kills the process if necessary.

If either service stops unexpectedly, the launcher reports an error and runs cleanup for both processes.

## 6. Check the installation

### Verify the virtual environment

**macOS and Linux**

```sh
.venv/bin/python --version
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe --version
```

Confirm that the output shows Python 3.12.x.

### Verify the application

With the launcher running:

1. Open the application and confirm that the Dashboard, Employees, and Tasks screens load.
2. Create a sample employee and a sample task with a future deadline.
3. Refresh and confirm that the saved records remain available.
4. Open the API documentation and confirm that it loads.
5. If Gemini is configured, generate recommendations, review their impact, and approve a valid selected change.
6. Confirm the approved assignment in Tasks after refresh.

### Run automated tests

After installation, the automated test suite can be run to verify application functionality without starting the application services or configuring a Gemini API key.

For automated testing commands, code coverage instructions, and security checks, see the [Testing Guide](TESTING_GUIDE.md).

## 7. Manual setup and separate service startup

Use these commands when performing the installation steps individually. They invoke the virtual environment's Python directly, so activation is optional.

### Create the environment, install dependencies, and initialize SQLite

**macOS and Linux**

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m backend.init_db
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.init_db
```

For optional sample records:

```sh
# macOS and Linux
.venv/bin/python -m backend.seed_db
```

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe -m backend.seed_db
```

If `backend/.env` does not exist, copy `backend/.env.example` to that filename and configure the key as described above. Preserve an existing `.env` file.

### Start the backend in the first terminal

**macOS and Linux**

```sh
.venv/bin/python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

### Start the frontend in a second terminal

Open another terminal in the same project root.

**macOS and Linux**

```sh
.venv/bin/python -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m streamlit run frontend/app.py --server.address 127.0.0.1 --server.port 8501
```

The existing application configuration uses the local backend address. When manually changing that address, set `TASKFLOW_API_URL` in the frontend terminal to match the backend before starting Streamlit.

With separately started services, press **Ctrl+C** in each terminal to stop its service.

## 8. Database maintenance

TaskFlow AI stores application data in `backend/taskflow.db`. This database contains employee records, task records, assignments, and approved AI assignment audit records.

The database persists between application sessions. Closing or restarting the application does not remove saved records.

Stop the application before performing database maintenance.

### Initialize the database

The database initialization script creates the required tables without removing existing records. It runs automatically during setup but can also be executed separately.

**macOS and Linux**

```sh
.venv/bin/python -m backend.init_db
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m backend.init_db
```

This command can also be used to create missing tables when updating an existing installation.

### Load sample data

Sample employees and tasks can be added after installation using the seed script.

**macOS and Linux**

```sh
.venv/bin/python -m backend.seed_db
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m backend.seed_db
```

The script creates three sample employees and six sample tasks. If employee or task records already exist, seeding is skipped.

Sample records are inserted within a database transaction to prevent partially populated sample data if an insertion fails.

### Back up the database

To preserve local application data:

1. Stop the application and close any external database tools.
2. Locate `backend/taskflow.db`.
3. Copy the database file to a secure backup location outside the repository.

Keep database backups out of version control.

### Reset the database

**Warning:** Resetting the database permanently removes all employee records, task records, assignments, and assignment audit records unless a backup has been created.

Stop the application and back up any data that needs to be preserved before resetting the database.

**macOS and Linux**

```sh
.venv/bin/python -m backend.reset_db
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m backend.reset_db
```

When prompted, type `RESET` to confirm the operation. Entering any other value cancels the reset.

The reset script creates a replacement database using `schema.sql` before replacing the existing database.

Successful reset prints:

```text
TaskFlow AI database reset successfully!
```

The reset database contains the required tables but no employee, task, or audit records. To restore the demonstration dataset, run the sample data command described above.

Resetting the database does not remove the virtual environment or Gemini API configuration.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| `python3.12` or `py -3.12` is unavailable | Install Python 3.12 and open a new terminal. Confirm the version before setup. |
| Setup reports `TaskFlow AI requires Python 3.12` | Invoke setup with the explicit Python 3.12 command. A Python 3.13 interpreter is rejected. |
| `.venv` uses a different Python version | Setup rejects an existing virtual environment that does not use Python 3.12. Follow the existing environment procedure below. |
| `setup.py` cannot be found | Open the project root containing the setup and startup scripts. If they are absent, obtain the checkout or distribution containing those utilities. |
| Dependency installation fails | Read the pip error above the setup failure message. Check internet access, the Python version inside `.venv`, and the pinned requirements. |
| Setup cannot copy `.env.example` | Confirm that `backend/.env.example` is present. The template is required when creating a new `.env` file. |
| Startup reports `Run python setup.py first` | Run the platform-specific Python 3.12 setup command. The launcher could not find the environment's expected Python executable. |
| Startup reports `Database missing` | Run setup or invoke `backend.init_db` using the project environment. |
| A service exits during startup | Review that service's preceding terminal output for import, configuration, or port errors. |
| A service does not become ready | Review the service logs and confirm that the expected local port is available. The launcher waits up to 30 seconds per service. |
| Port 8000 or 8501 is already in use | Stop the previous TaskFlow instance in its original terminal, then restart the launcher. Custom ports require manual service startup. |
| The browser does not open | Open http://127.0.0.1:8501 manually. |
| Gemini reports a missing key | Check `GEMINI_API_KEY` in `backend/.env`, save the file, and restart the application. |
| The frontend cannot reach the backend | Check backend health. The launcher supplies the correct local URL; for manual startup, ensure `TASKFLOW_API_URL` matches the backend address. |
| Sample data was not added | Seeding is skipped when employee or task records already exist. Use an empty database to load the sample dataset. |
| Database reset fails | Stop the application, close external database tools, and check that `backend/schema.sql` exists and the database directory is writable. |
| Gemini cannot generate recommendations | Confirm that the API key is valid, internet access is available, and the database contains active employees and eligible active tasks. |

### Existing environment created with another Python version

`setup.py` checks both the interpreter running setup and the interpreter in an existing `.venv` directory. If the existing virtual environment does not use Python 3.12, setup stops. The script does not automatically delete or replace the incompatible environment.

If the project environment was created with another version:

1. Stop the application and close terminals using that virtual environment.
2. Move the existing `.venv` directory to a backup location outside the repository.
3. Keep `backend/taskflow.db` and `backend/.env` in place.
4. Open a new terminal in the project root and run setup with Python 3.12.
5. Check the newly created environment's version before starting the application.

This replaces the Python environment while keeping local application records and configuration files in their existing locations.

## Related files

- [README](../README.md)
- [User Manual](USER_MANUAL.md)
- [API endpoint reference](API_ENDPOINT_REFERENCE.md)
- [Testing Guide](TESTING_GUIDE.md)
- [Installation script](../setup.py)
- [Startup script](../run.py)
- [Dependency requirements](../requirements.txt)
- [Database schema](../backend/schema.sql)
