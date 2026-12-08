"""Analyze pytest results from a JUnit XML report."""

import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path


class ResultAnalysisError(ValueError):
    """Raised when a JUnit XML report is unavailable or incomplete."""


@dataclass(frozen=True)
class ResultSummary:
    """Statistics parsed from a JUnit XML report."""

    passed: int
    failed: int
    skipped: int
    errors: int
    duration: float
    success_rate: float | None


def _read_integer(suite: ET.Element, attribute: str) -> int:
    """Read a non-negative integer attribute from a testsuite element."""
    value = suite.get(attribute)
    if value is None:
        raise ResultAnalysisError(
            f"JUnit XML report is incomplete: missing '{attribute}' attribute."
        )

    try:
        parsed_value = int(value)
    except ValueError as error:
        raise ResultAnalysisError(
            f"JUnit XML report has an invalid '{attribute}' value: {value!r}."
        ) from error

    if parsed_value < 0:
        raise ResultAnalysisError(
            f"JUnit XML report has a negative '{attribute}' value."
        )
    return parsed_value


def _read_duration(suite: ET.Element) -> float:
    """Read a non-negative duration attribute from a testsuite element."""
    value = suite.get("time")
    if value is None:
        raise ResultAnalysisError(
            "JUnit XML report is incomplete: missing 'time' attribute."
        )

    try:
        duration = float(value)
    except ValueError as error:
        raise ResultAnalysisError(
            f"JUnit XML report has an invalid 'time' value: {value!r}."
        ) from error

    if not math.isfinite(duration) or duration < 0:
        raise ResultAnalysisError("JUnit XML report has an invalid duration.")
    return duration


def analyze_results(report_path: str | Path) -> ResultSummary:
    """Parse a pytest JUnit XML report and return its test statistics.

    The success rate is a percentage of non-skipped tests. It is ``None``
    when the report contains no non-skipped tests.
    """
    try:
        root = ET.parse(report_path).getroot()
    except (OSError, ET.ParseError) as error:
        raise ResultAnalysisError(
            f"Unable to read JUnit XML report at {report_path!s}: {error}"
        ) from error

    if root.tag == "testsuite":
        suites = [root]
    elif root.tag == "testsuites":
        suites = list(root.iter("testsuite"))
    else:
        raise ResultAnalysisError(
            "Invalid JUnit XML report: expected a 'testsuite' or 'testsuites' root."
        )

    if not suites:
        raise ResultAnalysisError(
            "JUnit XML report is incomplete: it contains no testsuite elements."
        )

    leaf_suites = [
        suite
        for suite in suites
        if not any(child.tag == "testsuite" for child in suite)
    ]
    tests = sum(_read_integer(suite, "tests") for suite in leaf_suites)
    failed = sum(_read_integer(suite, "failures") for suite in leaf_suites)
    errors = sum(_read_integer(suite, "errors") for suite in leaf_suites)
    skipped = sum(_read_integer(suite, "skipped") for suite in leaf_suites)
    duration = sum(_read_duration(suite) for suite in leaf_suites)

    if failed + errors + skipped > tests:
        raise ResultAnalysisError(
            "JUnit XML report is incomplete: result counts exceed the test count."
        )

    passed = tests - failed - errors - skipped
    counted_tests = tests - skipped
    success_rate = passed / counted_tests * 100 if counted_tests else None

    return ResultSummary(
        passed=passed,
        failed=failed,
        skipped=skipped,
        errors=errors,
        duration=duration,
        success_rate=success_rate,
    )
