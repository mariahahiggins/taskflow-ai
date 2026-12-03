# TaskFlow AI Testing Guide

This guide explains how to run TaskFlow AI’s automated tests, generate coverage reports, run linting and security checks, and reproduce the performance benchmark. It also summarizes the team’s manual end-to-end testing and links to the supporting evidence.

## End-to-end testing

The team performed end-to-end application testing to verify employee and task management, workload calculations, AI recommendations, manager approval, data persistence, and assignment integrity.

The [End-to-End Testing Report](reports/END_TO_END_TESTING_REPORT.pdf) documents 24 test scenarios, including expected results, actual results, test statuses, and supporting screenshots.

### Results summary

| Recorded status | Number of scenarios |
| --- | ---: |
| PASS | 23 |
| Automated testing passed; manual UI testing not performed | 1 |
| Failed | 0 |
| Total | 24 |

The report combines manual application testing, database verification, and automated regression testing.

### Test matrix

| Test ID | Scenario | Recorded status |
| --- | --- | --- |
| E2E-01 | Create employee | PASS |
| E2E-02 | Edit employee | PASS |
| E2E-03 | Inactive employee status | PASS |
| E2E-04 | Create task | PASS |
| E2E-05 | Edit task | PASS |
| E2E-06 | Inactive employee excluded from task assignment | PASS |
| E2E-07 | Dashboard totals | PASS |
| E2E-08 | Upcoming deadlines | PASS |
| E2E-09 | Capacity warnings | PASS |
| E2E-10 | Overdue handling | PASS |
| E2E-11 | AI recommendation generation | PASS |
| E2E-12 | Inactive employee excluded from AI recommendations | PASS |
| E2E-13 | Assignment impact feedback | PASS |
| E2E-14 | Apply and Undo | PASS |
| E2E-15 | Approve selection | PASS |
| E2E-16 | Multiple assignment approval | PASS |
| E2E-17 | Assignment persistence after refresh | PASS |
| E2E-18 | Invalid input rejection | PASS |
| E2E-19 | Capacity-based approval restriction | PASS |
| E2E-20 | Prompt-injection protection | Automated testing passed; manual UI testing not performed |
| E2E-21 | AI failure handling | PASS |
| E2E-22 | Assignment audit logging | PASS |
| E2E-23 | Reassignment history | PASS |
| E2E-24 | Failed approval rollback | PASS |

### Results analysis

Testing verified the primary application workflows, including employee and task management, workload monitoring, AI recommendation generation, temporary recommendation selection, and manager approval.

The report documents successful single and multiple assignment approvals, persistence after refreshing the application, and prevention of approval when selected assignments introduce a blocking capacity conflict.

Database verification confirmed that approved assignment changes generated audit records containing the task ID, previous employee ID, new employee ID, and timestamp. Reassignment testing also confirmed that existing audit records were preserved.

Automated regression testing verified that assignment changes are rolled back when audit logging fails during approval.

The report also includes a bug and fix log documenting issues identified during development, their resolutions, and verification results.

### Testing scope and limitations

- Manual testing used application-specific test records and live AI recommendation generation.
- Prompt-injection safeguards and transaction rollback were verified through automated tests.
- AI failure handling was observed through the interface, while timeout and revision fallback behavior were verified through automated tests.
- Manual prompt-injection and timeout testing were not performed.
- Persistence after refreshing the application was verified; persistence after a full application restart was not separately documented.
- The report does not identify a single exact code revision or complete environment configuration for all manual observations.
- Benchmark results included in the End-to-End Testing Report represent a separate execution from the final benchmark documented in the Performance Testing Report.

Detailed expected and actual results, screenshots, database verification, and additional automated testing results are available in the [End-to-End Testing Report](reports/END_TO_END_TESTING_REPORT.pdf).

## Targeted documentation checks

During the initial documentation review, 19 targeted API, database, workload, and fairness checks were performed using a temporary SQLite database with Gemini calls disabled.

The [recorded results](evidence/DOCUMENTATION_BEHAVIOR_CHECKS.json) include the test conditions, dependency versions, and source file hashes.

These preliminary checks are separate from the project's automated test suite and final end-to-end testing.

## Automated tests and coverage

The workflow is configured to discover `unittest` tests from `tests/` and collect coverage over `backend`, `frontend`, `setup`, and `run`.

### Test coverage areas

The automated test suite is located in the `tests/` directory and covers:

- Workload calculations, deadline handling, and employee capacity.
- Fairness metrics and workload distribution.
- Assignment validation and recommendation evaluation.
- Database operations and data integrity.
- FastAPI endpoints, request validation, and error handling.
- AI integration, prompt-injection safeguards, and handling of invalid responses and service failures.
- Transactional assignment approval, rollback, and audit logging.
- Streamlit interface behavior and backend communication.
- Database initialization, seeding, and reset procedures.
- Application installation, startup, and shutdown.

### Run automated tests and generate coverage

After completing the [Installation Guide](INSTALLATION_GUIDE.md), run these commands from the project root.

**macOS and Linux**

```sh
.venv/bin/python -m coverage run --source=backend,frontend,setup,run -m unittest discover -s tests -v
.venv/bin/python -m coverage report -m --precision=2
.venv/bin/python -m coverage html
.venv/bin/python -m coverage xml
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m coverage run --source=backend,frontend,setup,run -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m coverage report -m --precision=2
.\.venv\Scripts\python.exe -m coverage html
.\.venv\Scripts\python.exe -m coverage xml
```

The coverage commands generate a terminal summary, an interactive HTML report in `htmlcov/`, and an XML report in `coverage.xml`. Open `htmlcov/index.html` in a web browser to inspect coverage by source file and identify uncovered lines.

### Automated testing results

The final automated test suite was executed locally on Windows and through GitHub Actions on Linux using Python 3.12. The final CI/CD verification was completed in [workflow run #54](https://github.com/mariahahiggins/taskflow-ai/actions/runs/46742720370) on the `main` branch at commit `2d0b648`.

| Metric | Windows (Local) | Linux (GitHub Actions) |
| --- | ---: | ---: |
| Total tests | 676 | 676 |
| Passed | 673 | 676 |
| Failures | 0 | 0 |
| Errors | 0 | 0 |
| Skipped | 3 | 0 |
| Statement coverage | 99.71% | 100% |
| Test execution time | 60.793 seconds | 39.403 seconds |

The three tests skipped on Windows verify POSIX-specific database file permissions. All three passed in the Linux CI environment.

The final Linux coverage report recorded 1,390 executable statements with zero uncovered statements across all 14 measured Python modules. HTML and XML coverage reports were generated and uploaded as GitHub Actions artifacts.

These results demonstrate successful automated verification of the application's tested functionality. Statement coverage does not guarantee that every possible execution path or real-world usage scenario has been tested.

#### Supporting evidence

**Automated test execution**

![Successful execution of all 676 automated tests](evidence/code_quality/automated-test-results.png)

**Code coverage results**

![100% statement coverage across all measured modules](evidence/code_quality/coverage-results.png)

The complete [coverage report](evidence/code_quality/coverage-report.zip) contains the HTML and XML reports generated by GitHub Actions. Extract the ZIP and open `htmlcov/index.html` to inspect coverage by source file.

See the [CI/CD Guide](CI_CD_GUIDE.md) for automated workflow execution and artifact generation.

## Code quality and linting

TaskFlow AI uses Ruff to check Python source code for coding errors, unused imports, import organization, and selected maintainability issues.

The project's linting rules, Python 3.12 target, and intentional rule exceptions are defined in [`ruff.toml`](../ruff.toml).

Run the following commands from the project root with the virtual environment active:

```sh
python -m pip install ruff==0.17.6
python -m ruff check backend frontend tests setup.py run.py
```

The CI/CD workflow also runs Ruff before executing the automated test suite.

### Linting results

Ruff completed successfully in GitHub Actions workflow run #54 on the `main` branch at commit `2d0b648`. All configured linting checks passed.

![Successful Ruff linting results](evidence/code_quality/ruff-results.png)

## Security testing

TaskFlow AI uses automated security scanning and application-level security tests to identify vulnerabilities and verify security safeguards.

### Dependency and source code scanning

- `pip-audit` checks the dependencies listed in `requirements.txt` for known vulnerabilities.
- Bandit analyzes Python source code for common security issues.

Run the following commands from the project root with the virtual environment active:

```sh
python -m pip install pip-audit bandit
python -m pip_audit -r requirements.txt
python -m bandit -r backend frontend setup.py run.py
```

The CI/CD workflow runs both security tools and retains their reports in the `security-reports` artifact as `pip-audit-report.txt` and `bandit-report.txt`.

### Application security testing

The automated test suite includes security-related tests covering:

- Invalid and prohibited API inputs.
- Sanitized API error responses.
- Database integrity and assignment eligibility.
- AI prompt-injection safeguards.
- Invalid Gemini responses and service failures.
- Revalidation of selected assignments before approval.
- Transaction rollback when assignment updates or audit logging fail.
- SQLite file permissions on supported operating systems.

Automated AI tests use mocked responses to verify application behavior without requiring live Gemini requests.

### Security testing results

The final automated security scans were completed on December 1, 2026, through GitHub Actions workflow run #54 on the `main` branch at commit `2d0b648`.

| Security check | Result |
| --- | --- |
| pip-audit dependency scan | No known vulnerabilities found |
| Bandit source code scan | No issues identified |
| Lines of code scanned | 2,879 |
| Low severity findings | 0 |
| Medium severity findings | 0 |
| High severity findings | 0 |
| Files skipped | 0 |
| Lines skipped | 0 |
| Specifically suppressed potential findings | 9 |

Bandit reported nine specifically suppressed potential findings through targeted `nosec` exceptions. These exceptions are distinct from the reported security findings.

Both security checks completed successfully. These results reflect the scope of the configured security scans and do not guarantee the absence of all security vulnerabilities.

#### Supporting evidence

**Dependency vulnerability scan**

![Successful pip-audit results](evidence/code_quality/pip-audit-results.png)

[Full pip-audit report](evidence/code_quality/pip-audit-report.txt)

**Source code security scan**

![Successful Bandit scan results](evidence/code_quality/bandit-results.png)

[Full Bandit report](evidence/code_quality/bandit-report.txt)

## Performance testing

Final performance benchmarking was completed on December 1, 2026, using the integrated application following the security and assignment integrity improvements.

Testing was performed locally on Windows 11 using Python 3.12.0 and a database containing four active employees and seven active tasks.

### Final benchmark results

| Endpoint | Successful requests | Average (ms) | Median (ms) | Maximum (ms) |
| --- | ---: | ---: | ---: | ---: |
| GET `/employees` | 20/20 | 17.18 | 15.47 | 76.19 |
| GET `/tasks` | 20/20 | 5.43 | 4.37 | 26.34 |
| GET `/workloads` | 20/20 | 15.93 | 11.04 | 31.95 |
| POST `/recommendations/evaluate` | 20/20 | 14.19 | 6.48 | 32.70 |
| POST `/recommendations` | 3/3 | 1538.85 | 1611.41 | 1783.08 |

All 83 requests completed successfully, resulting in a 100% HTTP request success rate with zero failed requests. The four endpoints that do not require external AI communication averaged less than 18 milliseconds, while live Gemini recommendation generation averaged approximately 1.54 seconds.

These measurements establish a performance baseline for the tested local environment. They do not establish performance under concurrent users or larger workloads.

Performance benchmarking is performed separately from the automated CI/CD workflow.

See the [Performance Testing Report](reports/PERFORMANCE_REPORT.md) for the complete test environment, methodology, supporting evidence, results analysis, and testing limitations.

### Run the benchmark

Start the application and configure Gemini. From the project root, run the benchmark in a separate terminal:

```sh
# macOS and Linux
.venv/bin/python benchmarks/benchmark.py
```

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe benchmarks\benchmark.py
```

Check that the task and employee IDs used by the script match the test database. Use sample data, and account for Gemini quota consumption when generating recommendations.

Retain the benchmark output together with the test conditions and application revision. Report concurrency or larger-workload measurements separately if they are performed.

## Deployment and package verification

The CI/CD workflow verifies application deployment in a temporary test environment after automated testing and security checks succeed.

Deployment verification includes:

- Installing the application using the project setup script.
- Initializing and seeding the SQLite database.
- Starting the FastAPI backend and Streamlit frontend.
- Checking backend and frontend health endpoints.
- Verifying sample employee and task records.
- Checking the workload response.
- Generating a distributable application ZIP.

Deployment logs are retained in the `deployment-evidence` artifact, and the application package is available through the `taskflow-ai-distribution` artifact.

See the [CI/CD Guide](CI_CD_GUIDE.md) for deployment procedures, workflow results, and clean-package installation verification.

## Related documentation

- [README](../README.md)
- [Installation Guide](INSTALLATION_GUIDE.md)
- [User Manual](USER_MANUAL.md)
- [CI/CD Guide](CI_CD_GUIDE.md)
- [End-to-End Testing Report](reports/END_TO_END_TESTING_REPORT.pdf)
- [Performance Testing Report](reports/PERFORMANCE_REPORT.md)
- [Collaboration Guide](COLLABORATION_GUIDE.md)
- [API Endpoint Reference](API_ENDPOINT_REFERENCE.md)
- [Workflow source](../.github/workflows/tests.yml)