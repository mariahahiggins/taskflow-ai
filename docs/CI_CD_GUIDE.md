# TaskFlow AI CI/CD Guide

This guide documents the configuration in [`.github/workflows/tests.yml`](../.github/workflows/tests.yml), supplied for review on November 30, 2026. It explains triggers, automated checks, deployment smoke tests, distribution packaging, and the evidence to retain from a workflow run.

The configuration describes what GitHub Actions is instructed to do. Test counts, coverage percentages, scan findings, and successful deployment results must be taken from the logs and artifacts of the selected run.

## Workflow overview

| Setting | Configured value |
| --- | --- |
| Workflow name | `TaskFlow AI CI/CD` |
| Workflow file | `.github/workflows/tests.yml` |
| Runner | `ubuntu-latest` for all three jobs |
| Python | `3.12` |
| Repository token permission | `contents: read` |
| Checkout action | `actions/checkout@v5` |
| Python setup action | `actions/setup-python@v6` with pip caching |
| Artifact upload action | `actions/upload-artifact@v6` |

The `test` and `security` jobs can run independently. The `deploy` job has `needs: [test, security]`, so deployment and packaging wait for both jobs to succeed.

| Job ID | Purpose | Dependency | Main output |
| --- | --- | --- | --- |
| `test` | Run the automated suite and collect coverage | None | `coverage-report` |
| `security` | Audit dependencies and scan application source | None | `security-reports` |
| `deploy` | Install, start, smoke-test, and package the application | `test` and `security` | `deployment-evidence` and `taskflow-ai-distribution` |

## Workflow triggers

The event configuration is:

```yaml
on:
  push:
  pull_request:
    branches: [main]
```

Push events have no branch, tag, or path filters. Branch and tag pushes can therefore trigger the workflow. Pull-request runs apply to PRs targeting `main`; no custom PR activity types are listed.

No `workflow_dispatch` trigger is defined for manually starting a new run. A failed existing run can be investigated and rerun using the repository's available Actions controls.

The workflow does not define repository branch-protection settings or required reviewer approvals. Capture teammate reviews and approvals in the pull request as separate contribution evidence.

## 1. Automated tests and coverage

The `test` job checks out the repository, sets up Python 3.12, upgrades pip, installs `requirements.txt`, and installs coverage.

The exact test command is:

```sh
python -m coverage run --source=backend,frontend,setup,run -m unittest discover -s tests -v
```

The coverage source selection includes `backend`, `frontend`, and the root `setup` and `run` modules. Tests are discovered from `tests/` using `unittest`.

The job then generates reports:

```sh
python -m coverage report -m
python -m coverage html
python -m coverage xml
```

The text report appears in the job log. The HTML and XML outputs are uploaded as the `coverage-report` artifact.

The YAML does not specify a numerical coverage threshold through a `--fail-under` option. Any additional coverage configuration in the repository must be checked before claiming a particular threshold is enforced.

The coverage-report generation and upload steps use normal success conditions. If the earlier test step fails, those later steps can be skipped.

### Reproduce the CI coverage command locally

Run setup first, then execute from the project root.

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

Use the same code revision and coverage settings when comparing a local percentage with CI.

## 2. Security checks

The `security` job installs `pip-audit` and Bandit on its own runner. These tools are installed by the workflow separately from the application requirements.

### Dependency audit

```sh
python -m pip_audit -r requirements.txt 2>&1 | tee pip-audit-report.txt
```

The command audits the dependency requirements and writes its output to both the log and `pip-audit-report.txt`.

### Source scan

```sh
python -m bandit -r backend frontend setup.py run.py 2>&1 | tee bandit-report.txt
```

Bandit scans the backend, frontend, and the two root utility scripts. Its step uses `if: success() || failure()` so that the source scan is attempted after earlier success or failure.

The job explicitly uses Bash. GitHub Actions applies `pipefail` for this shell setting, allowing a scanner's nonzero exit status to fail the pipeline even when its output passes through `tee`.

The security-report upload step uses `if: always()`. It attempts to retain available scan reports even after a job-step failure. A failed installation or scan can affect which files were actually produced.

Review the reports for the selected commit and record the findings and any documented fixes. A scanner's configured scope defines the evidence it provides.

## 3. Temporary test deployment

The `deploy` job is displayed as **Deploy to Test Environment**. It runs after successful test and security jobs and has a ten-minute job timeout.

### Installation

The job installs the project from the checked-out repository:

```sh
python setup.py --seed
```

This exercises the installation utility, creates the project environment, initializes SQLite, and requests sample data.

### Startup and readiness

The workflow starts the launcher in the background and captures its output:

```sh
env --default-signal=INT python -u run.py > deployment.log 2>&1 &
```

It checks that the launcher process remains alive and polls both local health endpoints:

- FastAPI: `http://127.0.0.1:8000/health`
- Streamlit: `http://127.0.0.1:8501/_stcore/health`

The polling loop allows up to 60 attempts. Each curl readiness request has a two-second timeout, with a one-second delay after an unsuccessful attempt. This is an attempt limit rather than an exact 60-second duration.

The workflow exits with failure if the launcher stops or readiness is not reached. An exit trap sends an interrupt to the launcher and waits for cleanup when the step ends.

### API smoke assertions

Once both services are ready, the workflow requests four API endpoints and validates the saved JSON responses.

| Endpoint or check | Expected result | Evidence file |
| --- | --- | --- |
| `GET /health` | Exactly `{"status": "ok"}` | `health.json` |
| `GET /employees` | Three employees named Sarah, James, and Alex | `employees.json` |
| `GET /tasks` | Six tasks, with exactly one unassigned task | `tasks.json` |
| `GET /workloads` | A nonempty dictionary | `workloads.json` |
| Streamlit health | The readiness request succeeds | `deployment.log` and job output |

These employee and task expectations depend on the seed dataset. If that dataset changes, the smoke assertions need to be reviewed alongside the change.

The deployment-evidence upload uses `if: always()`, retaining available logs and response files after success or failure.

### Deployment scope

The application runs temporarily on the GitHub-hosted runner and is stopped after the smoke-test step. This workflow does not configure a persistent application host or public application URL.

The smoke step checks service health, selected API responses, and sample data. It does not generate Gemini recommendations, exercise manager approval through the browser, or execute `benchmarks/benchmark.py`. Keep AI behavior, UI workflows, and performance results in the separate application testing evidence.

## 4. Distribution packaging

After the deployment smoke step succeeds, the workflow creates a source distribution ZIP:

```sh
mkdir -p dist
git archive \
  --format=zip \
  --prefix=taskflow-ai/ \
  --output=dist/taskflow-ai.zip \
  HEAD
```

The ZIP is uploaded under the artifact name `taskflow-ai-distribution`.

### Package contents and revision

The archive is generated from the checked-out `HEAD` tree, with `taskflow-ai/` as its top-level folder. Newly created, untracked environment files, virtual environments, and databases are not part of that Git tree.

Tracked files can be included unless archive attributes exclude them. The command itself does not inspect files for secrets or explicitly exclude database paths. Before distributing a final package, inspect its contents and confirm that local keys and databases were not committed. Git's `export-ignore` attribute can exclude designated tracked paths when configured.

A pull-request run can use GitHub's temporary merge revision. Identify the workflow event, ref, and checked-out commit when selecting a package for submission. Use a run corresponding to the intended final integrated code or agreed release tag.

### Packaging and releases

This workflow automates distribution packaging and artifact upload. It contains no step that creates a GitHub Release, attaches release assets, or assigns a release version.

Unfiltered push events can include version tags, but there is no dedicated tag-name filter or release-publishing job. Record any final tag and release page separately when the team establishes them.

### Clean package installation

The deployment job installs and tests the checkout before creating the ZIP. The YAML does not extract the finished ZIP and install it in a second clean environment.

For final release verification:

1. Download the distribution artifact for the selected final run.
2. Extract the downloaded artifact, then extract `taskflow-ai.zip` if it is inside that download.
3. Open the extracted `taskflow-ai` project folder.
4. Follow the [Installation Guide](INSTALLATION_GUIDE.md) using Python 3.12.
5. Verify application startup, persistence, and the relevant UI workflows.
6. Record the operating system, Python version, package revision, results, and screenshots.

Gemini recommendations require a locally configured key for that part of package testing.

## Artifact reference

| Artifact name | Job | Configured files | Upload condition |
| --- | --- | --- | --- |
| `coverage-report` | `test` | `htmlcov/` and `coverage.xml` | After successful preceding test/report steps |
| `security-reports` | `security` | `pip-audit-report.txt` and `bandit-report.txt` | `always()`; available files depend on completed steps |
| `deployment-evidence` | `deploy` | `deployment.log`, `health.json`, `employees.json`, `tasks.json`, `workloads.json` | `always()` once the deployment job runs |
| `taskflow-ai-distribution` | `deploy` | `dist/taskflow-ai.zip` | After successful deployment and packaging steps |

A completely successful run is configured to upload four artifacts. Inspect the selected run to confirm which artifacts exist and their contents.

## Download and inspect workflow evidence

1. Open the TaskFlow AI repository on GitHub.
2. Select **Actions**, then **TaskFlow AI CI/CD**.
3. Open the run for the branch or commit being documented.
4. Confirm its event, ref, commit, and job conclusions.
5. Read the test, security, and deployment job logs.
6. Download the available artifacts from the run's **Artifacts** section.
7. Open the HTML coverage report, scan text reports, and deployment evidence.
8. Retain the final package together with evidence identifying its run and revision.

## Evidence for the final submission

| Evidence | What to record |
| --- | --- |
| Run identity | Workflow URL, run number, date, event, ref, and tested commit |
| Automated tests | Test count and final status from the test log |
| Coverage | Percentage and source scope from the report |
| Dependency audit | Report, outcome, and any fixes tied to the tested revision |
| Source scan | Report, outcome, and any reviewed findings |
| Deployment | Health responses, smoke-test output, and deployment log |
| Distribution | Artifact name, package revision, contents inspection, and clean-install result |
| Peer review | PR link, review comments, addressed feedback, and reviewer approval |

Keep pending evidence identified as pending. Configuration review alone does not establish a passing workflow run.

The current runner configuration covers Ubuntu with Python 3.12. Document macOS and Windows installation results separately; this YAML has no operating-system matrix.

## Troubleshooting

| Symptom | Investigation |
| --- | --- |
| Test job fails | Open the first failing test or installation step and inspect the log. Reproduce the coverage command against the same revision. |
| Coverage artifact is absent | Check whether tests or report generation failed before the upload step. |
| Security job fails | Inspect pip-audit and Bandit output, including tool-installation errors and available reports. |
| Deployment is skipped | Check the conclusions of `test` and `security`; both are required. |
| Sample-data smoke assertion fails | Compare the seeded employees/tasks with the hardcoded expectations in the workflow. |
| Application fails readiness checks | Inspect `deployment.log` and the job output for service exits, missing dependencies, or database errors. |
| Distribution artifact is absent | Check deployment and package-creation results. Packaging is reached only after successful preceding steps. |
| Downloaded package lacks local sample records | Setup and seeding generate the database during installation. Inspect the package and run setup in the extracted project. |
| Actions shows a successful run but no GitHub Release page | The configured publishing output is an Actions artifact. A GitHub Release is a separate team release action. |

## Related documentation

- [README](../README.md)
- [Installation Guide](INSTALLATION_GUIDE.md)
- [Workflow source](../.github/workflows/tests.yml)
- [GitHub workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitHub workflow events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
- [Git archive documentation](https://git-scm.com/docs/git-archive)
