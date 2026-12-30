# Automated Testing Tool

A Python project focused on automated functional testing, input validation, and reliable software behavior using `pytest`.

## Overview

This project demonstrates how automated tests can be used to verify expected software behavior, detect errors, and improve software reliability.

The initial implementation focuses on a simple average-calculation function and tests its behavior under normal conditions, edge cases, and invalid inputs.

**Project status:** In development.

## Features

- Automated functional tests using `pytest`
- Verification of expected results with assertions
- Testing of positive and negative numbers
- Edge-case testing with a single input value
- Validation of invalid inputs using exception handling
- Clear test results directly in the terminal
- A minimal FastAPI `/health` endpoint

## Technologies

- **Python** — implementation of the function under test
- **pytest** — automated test execution and assertions
- **FastAPI** — HTTP API implementation
- **Uvicorn** — ASGI server for local API execution
- **HTTPX** — in-process FastAPI endpoint testing
- **PostgreSQL** — persistent incident storage
- **SQLAlchemy** — ORM and database sessions
- **psycopg2** — PostgreSQL driver
- **Git** — version control

## Project Structure

```text
automated-testing-tool/
├── src/
│   ├── calculator.py
│   └── incident_api/
│       ├── database.py
│       ├── main.py
│       ├── models.py
│       ├── schemas.py
│       └── services.py
├── tests/
│   ├── test_calculator.py
│   ├── test_incident_api.py
│   ├── test_incident_api_crud.py
│   └── test_incident_schemas.py
├── runner/
│   ├── test_runner.py
│   └── result_analyzer.py
├── reporting/
│   └── report_generator.py
├── config.yaml
├── requirements.txt
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.10 or later
- pip

### Installation

Clone the repository:

```bash
git clone https://github.com/SamuelKilian/automated-testing-tool.git
cd automated-testing-tool
```

Create and activate a virtual environment.

**Windows (PowerShell):**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### Running the Tests

Execute the test suite from the project root:

```bash
python -m pytest -v
```

The terminal displays the result of each test, including whether it passed or failed.

To run and analyze tests with the Test Runner:

```bash
python -m runner.test_runner
python -m runner.test_runner tests/unit
python -m runner.test_runner tests/unit tests/integration
python -m runner.test_runner tests/unit --html-report reports/unit-report.html
```

The Test Runner stores the JUnit XML report in a temporary directory, analyzes
it automatically, displays the result summary, and removes the XML afterward. It
also generates the HTML report configured in `config.yaml`. Command-line test
paths and `--html-report` override the corresponding configuration values.
If `config.yaml` is absent, the Runner uses `tests`, `test-report.html`, and
non-verbose execution.

The configuration file controls the test paths, HTML output, and pytest verbosity:

```yaml
test_paths:
  - tests

report:
  output: reports/test-report.html

execution:
  verbose: true
```

The report output directory is created if needed. Install PyYAML with the other
project dependencies using `python -m pip install -r requirements.txt`.

### Running the Incident API

Start the FastAPI application from the project root:

```powershell
python -m uvicorn src.incident_api.main:app --reload
```

The health endpoint is available at `http://127.0.0.1:8000/health` and returns:

```json
{"status": "healthy"}
```

The API also provides PostgreSQL-backed incident operations at `/incidents`:
create (`POST`), list and retrieve (`GET`), partial update (`PATCH`), and delete
(`DELETE`). Incident request and response models are in
`src/incident_api/schemas.py`.

For local development, set `INCIDENT_DB_PASSWORD` and start PostgreSQL:

```powershell
$env:INCIDENT_DB_PASSWORD = "your-local-password"
docker compose up -d postgres
python -m alembic upgrade head
python -m uvicorn src.incident_api.main:app --reload
```

To run the API container with PostgreSQL, set the same password and start the
API service (Compose starts PostgreSQL first and waits for its healthcheck):

```powershell
$env:INCIDENT_DB_PASSWORD = "your-local-password"
docker compose up -d --build incident-api
```

The API container runs `alembic upgrade head` before starting Uvicorn and is
available at `http://127.0.0.1:8000`.

The Jenkins Compose service shares the PostgreSQL and API network, receives
`INCIDENT_API_BASE_URL=http://incident-api:8000` and the database settings from
the host environment, waits for both services to be healthy, and runs migrations
before the test suite. Its Pipeline-from-SCM job must fetch a revision containing
these pipeline changes; uncommitted workspace changes are not visible to SCM.

The API uses `INCIDENT_DB_HOST` (`localhost` by default), `INCIDENT_DB_PORT`
(`5432`), `INCIDENT_DB_NAME` (`incident_manager`), and `INCIDENT_DB_USER`
(`incident_api`). It also accepts a complete `DATABASE_URL`. Alembic migrations
manage the schema; CRUD tests use a fresh in-memory SQLite database per test.
Generate future model-diff migrations with
`python -m alembic revision --autogenerate -m "describe change"`, then review
the generated migration before applying it with `python -m alembic upgrade head`.

Run the API endpoint test directly:

```powershell
python -m pytest tests/test_incident_api.py -v
```

For real HTTP integration tests against the running Docker API, set its base
URL and run the integration module:

```powershell
$env:INCIDENT_API_BASE_URL = "http://127.0.0.1:8000"
python -m pytest tests/test_incident_http.py -v
```

These tests are skipped when `INCIDENT_API_BASE_URL` is unset, so the regular
local test suite does not require Docker.

Incident request, update, and response data models and their validation tests
are defined in `src/incident_api/schemas.py` and
`tests/test_incident_schemas.py`.

## Test Scenarios

| Scenario | Expected Behavior |
|---|---|
| Positive numbers | Returns the correct average |
| Negative numbers | Returns the correct average |
| Single input value | Returns that value |
| Empty list | Raises a `ValueError` |

## Future Improvements

- Expand test coverage with additional edge cases and invalid inputs
- Improve test organization and reusability
- Generate more detailed test reports
- Integrate automated test execution into a CI pipeline using GitHub Actions
- Explore testing strategies for more complex software components

## Learning Objectives

- Understand the principles of automated software testing
- Write and organize test cases with `pytest`
- Validate expected behavior and error handling
- Use test results to identify regressions and improve software reliability

---

*This project is being developed as a practical exploration of automated testing and software quality assurance.*
