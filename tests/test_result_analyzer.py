import pytest

from runner.result_analyzer import (
    ResultAnalysisError,
    ResultSummary,
    analyze_results,
)


def write_report(tmp_path, contents):
    """Write XML contents to a temporary JUnit report file."""
    report_path = tmp_path / "report.xml"
    report_path.write_text(contents, encoding="utf-8")
    return report_path


def test_analyze_results_counts_passed_failed_and_skipped_tests(tmp_path):
    report_path = write_report(
        tmp_path,
        """\
<testsuites>
  <testsuite tests="4" failures="1" errors="0" skipped="1" time="2.5">
    <testcase name="passed_one" />
    <testcase name="passed_two" />
    <testcase name="failed"><failure /></testcase>
    <testcase name="skipped"><skipped /></testcase>
  </testsuite>
</testsuites>
""",
    )

    summary = analyze_results(report_path)

    assert summary == ResultSummary(
        passed=2,
        failed=1,
        skipped=1,
        errors=0,
        duration=2.5,
        success_rate=pytest.approx(200 / 3),
    )


def test_analyze_results_counts_errors(tmp_path):
    report_path = write_report(
        tmp_path,
        """\
<testsuite tests="3" failures="0" errors="1" skipped="0" time="0.75">
  <testcase name="passed_one" />
  <testcase name="passed_two" />
  <testcase name="collection_error"><error /></testcase>
</testsuite>
""",
    )

    summary = analyze_results(report_path)

    assert summary.passed == 2
    assert summary.errors == 1
    assert summary.success_rate == pytest.approx(200 / 3)
    assert summary.duration == 0.75


def test_analyze_results_returns_none_rate_when_all_tests_are_skipped(tmp_path):
    report_path = write_report(
        tmp_path,
        '<testsuite tests="1" failures="0" errors="0" skipped="1" time="0.1" />',
    )

    summary = analyze_results(report_path)

    assert summary.passed == 0
    assert summary.success_rate is None


def test_analyze_results_raises_for_missing_report(tmp_path):
    with pytest.raises(ResultAnalysisError, match="Unable to read"):
        analyze_results(tmp_path / "missing.xml")


def test_analyze_results_raises_for_invalid_xml(tmp_path):
    report_path = write_report(tmp_path, "<testsuite>")

    with pytest.raises(ResultAnalysisError, match="Unable to read"):
        analyze_results(report_path)


def test_analyze_results_raises_for_incomplete_report(tmp_path):
    report_path = write_report(tmp_path, "<testsuite tests='1' />")

    with pytest.raises(ResultAnalysisError, match="missing 'failures'"):
        analyze_results(report_path)
