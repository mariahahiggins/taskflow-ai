# TaskFlow AI Testing Guide and Evidence Summary

Compiled November 30, 2026, from the supplied [Alpha Testing report](<Alpha Tetsing.pdf>), the documented alpha benchmark baseline, and the configured [CI/CD workflow](../.github/workflows/tests.yml).

This document organizes existing observations and identifies evidence still needed for the final integrated application. The original manual E2E scenarios and benchmark were not rerun. A subsequent set of targeted documentation checks is recorded below; final project-suite, security-scan, installation, and live AI evidence remains separate.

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

Nineteen targeted checks passed using the supplied API, database, workload, assignment, and fairness modules with a temporary minimal SQLite fixture. The [recorded results](evidence/DOCUMENTATION_BEHAVIOR_CHECKS.json) include source SHA-256 digests because the repository commit was not supplied.

The checks covered health/database availability, record creation, employee deactivation, preserved Completed-task history, rejection of inactive assignees, reactivation behavior, batch rollback, successful assignment writes, sanitized validation errors, empty approval rejection, response-model compatibility, and fairness aggregation cases.

| Review environment | Version or scope |
| --- | --- |
| Python | 3.12.14 |
| FastAPI | 0.141.1 |
| Pydantic | 2.13.4 |
| Database | Temporary minimal SQLite fixture using the supplied database functions |
| Gemini | SDK replaced for import; live calls disabled |
| Project installer and full test suite | Not run by these checks |

The installed FastAPI and Pydantic versions differ from the supplied pinned application requirements. These checks support the documented behavior under the stated review conditions; repeat the required full checks in the final application environment.

The 19 targeted checks are separate from the 15 manual E2E scenarios and do not fill the blank status cells in the original PDF. They also do not establish final CI coverage, benchmark performance, security findings, live Gemini behavior, or production concurrency guarantees.

## Automated tests and coverage

The workflow is configured to discover `unittest` tests from `tests/` and collect coverage over `backend`, `frontend`, `setup`, and `run`.

After completing the [Installation Guide](INSTALLATION_GUIDE.md), run these commands from the project root.

**macOS and Linux**

```sh
.venv/bin/python -m coverage run --source=backend,frontend,setup,run -m unittest discover -s tests -v
.venv/bin/python -m coverage report -m
.venv/bin/python -m coverage html
.venv/bin/python -m coverage xml
```

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m coverage run --source=backend,frontend,setup,run -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m coverage report -m
.\.venv\Scripts\python.exe -m coverage html
.\.venv\Scripts\python.exe -m coverage xml
```

For the final run, retain the test log, total count, result, text coverage summary, `htmlcov/`, and `coverage.xml`. Record the code revision and environment with those results.

The uploaded alpha PDF contains no automated test log or coverage report. A final test count or percentage cannot be established from that PDF. The workflow source alone also does not establish a passing run.

See the [CI/CD Guide](CI_CD_GUIDE.md) for the exact workflow steps and the `coverage-report` artifact.

## Security testing evidence

The workflow is configured to run:

- `pip-audit` against `requirements.txt`.
- Bandit against `backend`, `frontend`, `setup.py`, and `run.py`.

The reports are configured for the `security-reports` artifact as `pip-audit-report.txt` and `bandit-report.txt`.

Neither scan report is included in the uploaded alpha PDF. Record the outcome of each scan from the selected workflow run, including findings, fixes, retest results, and the tested commit.

The team's Week 7 plan also calls for prompt-injection, Gemini failure, malformed-response, and backend-validation testing. The supplied PDF does not contain individual results for those cases. Retain their separate test records when provided by the testing and backend owners.

## Performance baseline

The previously supplied README records this local alpha benchmark:

| Endpoint | Requests | Average response time | Successful requests |
| --- | ---: | ---: | ---: |
| GET `/employees` | 20 | 15.81 ms | 20/20 |
| GET `/tasks` | 20 | 12.54 ms | 20/20 |
| GET `/workloads` | 20 | 21.73 ms | 20/20 |
| POST `/recommendations/evaluate` | 20 | 16.76 ms | 20/20 |
| POST `/recommendations` | 3 | 1,143.61 ms | 3/3 |

The recorded baseline has 83 successful requests from sequential testing against a local backend with sample data. It is separate from the 15 manual E2E scenarios and from automated test counts.

This baseline was carried forward from the README; it was not measured again during this documentation review. The supplied alpha PDF contains no updated benchmark measurements, and the configured CI workflow does not run the benchmark script.

### Run the benchmark

Start the application and configure Gemini. From the project root, run:

```sh
# macOS and Linux
.venv/bin/python benchmarks/benchmark.py
```

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe benchmarks\benchmark.py
```

Check that the task and employee IDs used by the script match the test database. Use sample data, and account for Gemini quota consumption when generating recommendations.

Retain the benchmark output together with the date, commit, operating system, hardware, Python version, dataset size, request counts, request pattern, Gemini model, and relevant network conditions. Report concurrency or larger-workload measurements separately if they are performed.

## Deployment and package verification

The CI workflow checks backend and Streamlit health, employee and task seed data, and a nonempty workload response. It is configured to retain `deployment-evidence` and create a `taskflow-ai-distribution` artifact after successful prerequisites.

No deployment log, workflow result, or final ZIP installation record is included in the uploaded alpha PDF. Obtain those artifacts from the final selected run and follow the clean-package verification procedure in the [CI/CD Guide](CI_CD_GUIDE.md#clean-package-installation).

## Evidence still needed

The items below distinguish incomplete source-report fields from planned tests that require their own results.

| Item | Required evidence | Follow-up owner from sprint responsibilities |
| --- | --- | --- |
| E2E-02 status | Original tester's confirmed status for the documented employee-edit result | Tasia |
| E2E-04 status | Original tester's confirmed status for the documented task-edit result | Tasia |
| E2E-15 prohibited assignment | Exact prohibited case, expected rule, attempted action, actual rejection, and proof that no invalid assignment was saved | Tasia with Mariah for backend verification |
| Final integrated E2E run | Updated matrix identifying the merged commit, test environment, results, and screenshots | Tasia |
| Automated suite | Final test log and test count | Mariah and Tasia |
| Coverage | Coverage reports for the final tested commit and source scope | Mariah |
| Dependency and source scans | pip-audit and Bandit reports with findings and dispositions | Mariah |
| AI robustness and prompt injection | Cases and outcomes for malicious task descriptions, malformed responses, failures, and timeouts | Tasia with Mariah for backend validation |
| Restart persistence and rejected batches | Before/after evidence for restart and for batches rejected without partial saves | Tasia and Mariah |
| Performance | Updated benchmark output and recorded test conditions | Tasia |
| Approval audit logging | Evidence of the sprint's requested task-change audit trail; the supplied approval path contains no audit-log insert or explicit logger call | Mariah |
| CI deployment | Final successful run and deployment-evidence artifact | Mariah |
| Distribution ZIP | Package from the intended revision and clean-install results | Team |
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
- [Original Alpha Testing report](<Alpha Tetsing.pdf>)
- [API endpoint reference](API_ENDPOINT_REFERENCE.md)
- [Workflow source](../.github/workflows/tests.yml)
