# TaskFlow AI Installation Guide

This guide covers installation, optional sample data, Gemini configuration, startup, shutdown, and common installation problems on macOS, Linux, and Windows PowerShell.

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

If the project already has a `.venv` directory, check its Python version before setup. The script reuses an existing virtual environment without checking its interpreter version. See [troubleshooting](#troubleshooting) if that environment was created with another Python version.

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
2. Creates `.venv` if its expected Python executable does not exist.
3. Installs the packages in `requirements.txt` using the virtual environment's Python.
4. Runs `backend.init_db` using that environment to initialize SQLite.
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

Sample tasks may contain fixed deadlines. Before demonstrating a new recommendation, create or update a sample task with a future deadline.

## 3. Configure Gemini

### Configuration file

After successful automatic setup, open `backend/.env` in a plain-text or code editor. Set the Gemini key:

```dotenv
GEMINI_API_KEY=your_key_here
```

Replace `your_key_here` with the key for your Gemini account. See the [Gemini API key guide](https://ai.google.dev/gemini-api/docs/api-key).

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

Keep screenshots and test outcomes with the team's testing evidence. An unperformed check should remain marked as pending.

### Run automated tests

From the project root after setup:

**macOS and Linux**

```sh
.venv/bin/python -m unittest discover -s tests -v
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The existing README describes the tests as using temporary databases and mocked Gemini responses, allowing them to run without live application services or a Gemini key.

Coverage is included in `requirements.txt`. To collect a local coverage result:

**macOS and Linux**

```sh
.venv/bin/python -m coverage run -m unittest discover -s tests -v
.venv/bin/python -m coverage report -m
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m coverage run -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m coverage report -m
```

Local coverage can differ from CI if the workflow uses different source filters or coverage options. Use the workflow configuration when reproducing the reported CI percentage.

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

## Troubleshooting

| Symptom | Action |
| --- | --- |
| `python3.12` or `py -3.12` is unavailable | Install Python 3.12 and open a new terminal. Confirm the version before setup. |
| Setup reports `TaskFlow AI requires Python 3.12` | Invoke setup with the explicit Python 3.12 command. A Python 3.13 interpreter is rejected. |
| `.venv` uses a different Python version | Follow the existing-environment procedure below. Running setup with Python 3.12 does not replace an existing environment automatically. |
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

### Existing environment created with another Python version

`setup.py` checks the interpreter running setup, then reuses `.venv` if its Python executable exists. It does not check the version of that existing executable.

If the project environment was created with another version:

1. Stop the application and close terminals using that virtual environment.
2. Move the existing `.venv` directory to a backup location outside the repository.
3. Keep `backend/taskflow.db` and `backend/.env` in place.
4. Open a new terminal in the project root and run setup with Python 3.12.
5. Check the newly created environment's version before starting the application.

This replaces the Python environment while keeping local application records and configuration files in their existing locations.

## Related files

- [README](../README.md)
- [API endpoint reference](API_ENDPOINT_REFERENCE.md)
- [Installation script](../setup.py)
- [Startup script](../run.py)
- [Dependency requirements](../requirements.txt)
