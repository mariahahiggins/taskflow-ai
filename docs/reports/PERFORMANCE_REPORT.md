# TaskFlow AI — Performance Testing Report

## 1. Overview

Performance testing was conducted to measure the responsiveness of TaskFlow AI's backend API, workload calculations, recommendation evaluation, and AI-powered recommendation generation. The final benchmark was performed after the integration of the application's security and assignment integrity improvements.

## 2. Test environment

| Setting | Value |
| --- | --- |
| Operating system | Windows 11 (Build 26300) |
| Processor | Intel 64-bit (Family 6, Model 165, Stepping 5) |
| Installed memory | Approximately 32 GB |
| Python version | 3.12.0 |
| Test date | December 1, 2026 |
| Application revision | Based on integrated commit `2d0b648` |
| Backend | FastAPI |
| Database | SQLite |
| AI service | Google Gemini API |
| Backend URL | `http://127.0.0.1:8000` |
| Testing method | Sequential HTTP requests |

### Test dataset

| Dataset characteristic | Value |
| --- | ---: |
| Active employees | 4 |
| Inactive employees | 0 |
| Active tasks | 7 |
| Completed tasks | 0 |
| Unassigned tasks | 0 |
| Total estimated task hours | 66 |

The test database contained employees with different experience levels and available working hours, as well as tasks with varying deadlines, priorities, difficulties, and assignments.

## 3. Testing methodology

Performance testing was conducted using the project's [benchmark script](../../benchmarks/benchmark.py). The script uses Python's `urllib.request` module to send HTTP requests and `time.perf_counter()` to measure elapsed response times in milliseconds.

Each measurement includes sending the HTTP request and reading the complete response. The script records successful and failed requests and calculates the average, median, and maximum response times for successful requests.

Four endpoints were tested with 20 requests each. The live AI recommendation generation endpoint was tested with three requests to limit external API usage.

The recommendation evaluation benchmark submitted a proposed reassignment for evaluation without approving the change. No permanent assignment changes were made during benchmarking.

The recorded run evaluated task ID 6 with employee ID 4 from the local test dataset.

### Reproducing the benchmark

Start the application from the project root:

```powershell
py -3.12 run.py
```

With the application running, open a second terminal and execute:

```powershell
.\.venv\Scripts\python.exe benchmarks\benchmark.py
```

A configured Gemini API key is required to benchmark live recommendation generation. The employee and task IDs in the evaluation payload should correspond to eligible records in the current database.

## 4. Benchmark results

| Endpoint | Successful requests | Failed requests | Average (ms) | Median (ms) | Maximum (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `GET /employees` | 20/20 | 0 | 17.18 | 15.47 | 76.19 |
| `GET /tasks` | 20/20 | 0 | 5.43 | 4.37 | 26.34 |
| `GET /workloads` | 20/20 | 0 | 15.93 | 11.04 | 31.95 |
| `POST /recommendations/evaluate` | 20/20 | 0 | 14.19 | 6.48 | 32.70 |
| `POST /recommendations` | 3/3 | 0 | 1538.85 | 1611.41 | 1783.08 |

### Overall results

| Metric | Result |
| --- | ---: |
| Total requests | 83 |
| Successful requests | 83 |
| Failed requests | 0 |
| HTTP request success rate | 100% |

### Supporting evidence

![Final performance benchmark results](../evidence/performance/benchmark-results.png)

## 5. Results analysis

All 83 benchmark requests completed successfully without HTTP or connection errors.

The four endpoints that do not require external AI communication averaged less than 18 milliseconds. This demonstrates responsive employee and task retrieval, workload calculations, and recommendation evaluation under the tested conditions.

Live AI recommendation generation averaged approximately 1.54 seconds, with a maximum measured response time of approximately 1.78 seconds. This endpoint takes longer because it includes communication with the external Gemini API, recommendation generation, and backend validation.

The results indicate that TaskFlow AI provides responsive backend operations for the tested local task management environment.

## 6. Testing limitations

- Testing was performed locally using a small dataset of four employees and seven tasks.
- Requests were executed sequentially rather than concurrently.
- Only three live AI generation requests were measured to limit external API usage.
- AI response times may vary depending on network conditions, Gemini service availability, and recommendation complexity.
- Successful HTTP responses do not independently establish recommendation accuracy, fairness, or eligibility for approval.
- The benchmark measures backend API response times rather than complete browser rendering or user interaction times.

These results establish a performance baseline for the current application. Additional load, concurrency, and larger-dataset testing would be necessary to evaluate scalability.

## Related documentation

- [README](../../README.md)
- [Testing Guide](../TESTING_GUIDE.md)
- [CI/CD Guide](../CI_CD_GUIDE.md)
- [API Endpoint Reference](../API_ENDPOINT_REFERENCE.md)
- [Benchmark script](../../benchmarks/benchmark.py)