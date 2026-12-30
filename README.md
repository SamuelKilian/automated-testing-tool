# Automated Testing Tool

A Python-based testing framework designed to automate functional tests, analyze execution results, and generate structured reports. The project also includes a REST API for managing incidents and a Jenkins pipeline for continuous integration.

## Overview

The goal of this project is to explore software quality assurance through a complete automated testing workflow, from test configuration to execution, analysis and reporting.

Rather than running individual tests manually, the tool provides a reusable execution process built around `pytest`.

## Key features

- Configuration-driven automated test execution
- Functional, unit and API testing with pytest
- Input validation and edge-case testing
- Automated test result analysis
- HTML and JUnit XML reporting
- Code coverage measurement with pytest-cov
- Static code analysis with Ruff
- Incident management through a REST API
- Persistent storage with PostgreSQL
- Database schema management with Alembic
- Continuous integration with Jenkins and Docker

## Architecture

```text
Test configuration
        |
        v
    Test runner
        |
        v
      Pytest
        |
        v
 Result analysis
        |
        v
    HTML report
```

The incident management service provides a separate REST API for creating, retrieving and updating incidents.

```text
FastAPI
   |
   v
SQLAlchemy
   |
   v
PostgreSQL
```

## Tech stack

| Technology | Purpose |
|---|---|
| Python | Core implementation |
| Pytest | Automated testing |
| Pytest-cov | Code coverage |
| FastAPI | REST API |
| PostgreSQL | Data persistence |
| SQLAlchemy | Database access |
| Alembic | Database migrations |
| Ruff | Static analysis and linting |
| Jenkins | Continuous integration |
| Docker | Reproducible execution environment |
| YAML | Test configuration |

## Continuous integration

The Jenkins pipeline automates the main quality checks of the project:

1. Source code checkout
2. Dependency installation
3. Static code analysis
4. Database migrations
5. Automated test execution
6. Code coverage generation
7. Test report generation

This workflow helps detect regressions and code quality issues before changes are validated.

## Test results

Latest reported execution:

| Metric | Result |
|---|---:|
| Total tests | 67 |
| Passed | 67 |
| Failed | 0 |
| Skipped | 0 |
| Execution time | 2.10 s |
| Success rate | 100% |

Line coverage reached **100%** in the local coverage report.

These metrics measure different aspects of software quality: test success indicates that the executed checks passed, while code coverage indicates which lines were exercised.

## Getting started

### Prerequisites

- Python 3.11 or later
- Git
- PostgreSQL, if running the incident API with its database
- Docker and Jenkins, for the CI environment

### Installation

```bash
git clone https://github.com/SamuelKilian/automated-testing-tool.git
cd automated-testing-tool
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Linux or WSL:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### Running the tests

```bash
python -m pytest -v
```

### Running static analysis

```bash
ruff check .
```

### Measuring code coverage

```bash
python -m pytest --cov
```

## Testing approach

The project combines several testing techniques:

- Unit testing for isolated components
- Functional testing for expected application behavior
- Parameterized testing for multiple input scenarios
- Edge-case and invalid-input testing
- API testing for HTTP endpoints
- Database-related testing
- Regression testing through continuous integration

## Learning objectives

This project was developed to strengthen practical skills in:

- Software quality assurance
- Automated testing
- Backend development
- Database integration
- Continuous integration
- Code quality analysis
- Test coverage and reporting

---

Developed as a practical software engineering project focused on reliability, automation and maintainability.