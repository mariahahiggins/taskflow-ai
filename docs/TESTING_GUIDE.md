# TaskFlow AI Testing Guide

This guide explains how to run TaskFlow AI’s automated tests, generate coverage reports, run linting and security checks, and reproduce the performance benchmark. It also summarizes the team’s manual end-to-end testing and links to the supporting evidence.

## Evidence summary

The five-page Alpha Testing report contains 15 test scenarios:

| Source status | Number of scenarios | Test IDs |
| --- | ---: | --- |
| Explicitly marked PASS | 12 | E2E-01, E2E-03, E2E-05 through E2E-14 |
| Successful actual result described; status cell blank | 2 | E2E-02, E2E-04 |
| Expected result present; actual result and status blank | 1 | E2E-15 |

The blank cells have not been converted to PASS. The original tester should complete the two missing statuses from their test records and provide a result for the prohibited-assignment scenario.

The report does not identify its test date, code revision, operating system, Python version, Gemini model, or complete test environment. Its results should be treated as the supplied alpha observations and confirmed against the final merged revision before final release claims are made.

## Manual alpha test matrix

The actual-result summaries below preserve the observations in the source PDF. Page numbers identify the relevant table rows and screenshots, including rows that continue onto another page.

| Test ID | Scenario | Expected result | Recorded actual result | Recorded status | PDF pages |
| --- | --- | --- | --- | --- | --- |
| E2E-01 | Create employee | Employee appears and remains after refresh. | Employee was created with an ID, the expected available hours and experience level, and remained after refresh. | PASS | 1 |
| E2E-02 | Edit employee | Employee changes are saved. | Employee information was edited and saved. | Status blank; successful outcome described | 1 |
| E2E-03 | Create task | Task appears and dashboard totals update. | Task was created with the expected information and dashboard totals updated. | PASS | 1-2 |
| E2E-04 | Edit task | Task changes persist. | Updated task information appeared in the task table and remained after refresh. | Status blank; successful outcome described | 2 |
| E2E-05 | Dashboard totals | Summary reflects the current records. | Dashboard showed 8 employees, 8 active tasks, 2 employees with conflicts, and 2 overdue tasks; newly created records were reflected. | PASS | 2-3 |
| E2E-06 | Upcoming deadlines | Deadlines appear in the expected order. | All 8 active tasks were displayed from earliest to latest due date. | PASS | 3 |
| E2E-07 | Capacity warnings | Relevant workload warning appears. | A warning showed 45 required hours, 40 available hours, and a 5-hour shortfall for the test employee; overdue warnings also appeared. | PASS | 3 |
| E2E-08 | Overdue handling | Original overdue label remains and capacity uses the effective Friday. | The Coding task retained its November 13, 2026 deadline. The reported capacity calculation used November 20, 2026 as the effective Friday and showed 45 outstanding hours against 40 available hours, producing a 5-hour shortage. | PASS | 3-4 |
| E2E-09 | AI generation | Suggestions and explanations display. | Suggested employee assignments, estimated hours, and explanations appeared in the frontend. | PASS | 4 |
| E2E-10 | Assignment impact | Capacity and fairness feedback appears. | Impact feedback included experience warnings for Mid-level employees receiving Hard tasks. The displayed capacity and fairness feedback reported no issues for that scenario. | PASS | 4 |
| E2E-11 | Apply and Undo | A temporary selection can be cleared. | Apply selected a recommendation and Undo reversed the selection; the report states that original database assignments remained unchanged. | PASS | 4-5 |
| E2E-12 | Approve selection | Backend saves the assignment. | An approved recommendation updated the displayed assignments; the example assigned Planning to Jason. | PASS | 5 |
| E2E-13 | Persistence | Assigned employee remains after refresh. | The selected employee remained assigned after refreshing. | PASS | 5 |
| E2E-14 | Invalid input | Invalid data is rejected with feedback. | The form prevented saving an employee with negative available hours and highlighted the value in red. | PASS | 5 |
| E2E-15 | Prohibited assignment | Approval is blocked and no invalid assignment is saved. | No actual result or supporting evidence is recorded in this row. | Pending evidence | 5 |

### Interpretation of the observations

- The dashboard counts are specific to the manual test dataset. The CI smoke tests use a separate seeded dataset with three employees and six tasks.
- Refresh persistence is documented. The PDF does not establish persistence after a full application restart.
- E2E-14 documents a frontend rejection. Direct API rejection of invalid payloads requires its own evidence.
- E2E-10 documents feedback for the tested recommendations. Broader fairness behavior and hard rejection rules require separate cases.
- E2E-11 records temporary selection behavior. Batch rejection, rollback, and concurrent or stale approvals still need specific evidence.

## Test environment record

Complete this record for the final integrated test run. Keep the original alpha PDF as supporting evidence of its own observations.

| Field | Current evidence status |
| --- | --- |
| Tester and test date | Not recorded in the supplied PDF |
| Branch, commit, and release/tag | Not recorded in the supplied PDF |
| Operating system and hardware | Not recorded in the supplied PDF |
| Python and dependency versions used for the manual run | Not recorded in the supplied PDF; current setup requires Python 3.12 |
| Database fixture and starting assignments | Partially described through individual scenarios; complete fixture not recorded |
| Application configuration | Not recorded in the supplied PDF |
| Gemini model and relevant generation settings | Not recorded in the supplied PDF |
| Browser and version | Not recorded in the supplied PDF |
| Expected and actual outcomes | Available for E2E-01 through E2E-14; missing actual result for E2E-15 |
| Screenshots | Embedded in the source PDF for the documented UI observations |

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

## Evidence still needed

The items below distinguish incomplete source-report fields from planned tests that require their own results.

| Item | Required evidence | Follow-up owner from sprint responsibilities |
| --- | --- | --- |
| E2E-02 status | Original tester's confirmed status for the documented employee-edit result | Tasia |
| E2E-04 status | Original tester's confirmed status for the documented task-edit result | Tasia |
| E2E-15 prohibited assignment | Exact prohibited case, expected rule, attempted action, actual rejection, and proof that no invalid assignment was saved | Tasia with Mariah for backend verification |
| Final integrated E2E run | Updated matrix identifying the merged commit, test environment, results, and screenshots | Tasia |
| AI robustness and prompt injection | Cases and outcomes for malicious task descriptions, malformed responses, failures, and timeouts | Tasia with Mariah for backend validation |
| Restart persistence and rejected batches | Before/after evidence for restart and for batches rejected without partial saves | Tasia and Mariah |
| Peer review | PR comments, addressed feedback, formal approvals, and screenshots | Team |

London's documentation role is to compile supplied evidence and maintain accurate links and summaries. Pending tests and missing measurements remain identified until the responsible tester supplies their results.

## Complete the prohibited-assignment case

For E2E-15, first identify the exact backend rule being tested and distinguish a blocking rule from an advisory warning.

1. Record the tested commit, environment, task ID, employee ID, and starting assignment.
2. Use a sample case that the current backend rules prohibit, such as an assignment involving an inactive employee or a completed task, after confirming the rule in the implementation.
3. Record the expected UI and API behavior for that case.
4. Attempt the prohibited action using the agreed test method and capture the actual validation response.
5. Re-read the task record and confirm that no invalid assignment was saved.
6. Record the final status and attach screenshots or a test log.

For a batch containing both valid and invalid proposals, use a separate case to verify atomic rejection against the agreed backend contract. Record all starting assignments and verify them after the rejected batch.

## Final documentation check

Before submitting the testing documentation:

- Identify the exact final code revision and any release tag.
- Resolve or explicitly explain blank status cells and missing actual results.
- Include the final coverage, scan, benchmark, deployment, and package evidence that has been supplied.
- Keep the manual, automated, benchmark, and smoke-test counts separate.
- Confirm that screenshots and logs match the described revision and sample data.
- Confirm that referenced files are committed and their links open.
- Include teammate review and approval evidence for the documentation PR.

## Related documentation

- [README](../README.md)
- [Installation Guide](INSTALLATION_GUIDE.md)
- [CI/CD Guide](CI_CD_GUIDE.md)
- [Performance Testing Report](reports/PERFORMANCE_REPORT.md)
- [Original Alpha Testing report](<Alpha Tetsing.pdf>)
- [API endpoint reference](API_ENDPOINT_REFERENCE.md)
- [Workflow source](../.github/workflows/tests.yml)
