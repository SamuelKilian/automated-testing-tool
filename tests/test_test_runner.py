import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from runner.test_runner import main, run_tests


def simulate_pytest_report(
    contents: str,
    returncode: int,
    report_paths: list[Path],
):
    """Write a simulated report to pytest's temporary report path."""

    def run(command: list[str], check: bool) -> SimpleNamespace:
        report_argument = next(
            argument for argument in command if argument.startswith("--junitxml=")
        )
        report_path = Path(report_argument.split("=", 1)[1])
        report_paths.append(report_path)
        report_path.write_text(contents, encoding="utf-8")
        return SimpleNamespace(returncode=returncode)

    return run


def test_run_tests_analyzes_report_and_prints_summary(capsys, tmp_path):
    report_paths = []
    html_report = tmp_path / "custom-report.html"
    report_xml = """\
<testsuite tests="3" failures="0" errors="0" skipped="1" time="1.25">
  <testcase name="passed_one" />
  <testcase name="passed_two" />
  <testcase name="skipped"><skipped /></testcase>
</testsuite>
"""
    with patch(
        "runner.test_runner.subprocess.run",
        side_effect=simulate_pytest_report(report_xml, 0, report_paths),
    ) as mocked_run:
        exit_code = run_tests("tests", html_report_path=html_report)

    assert exit_code == 0
    assert html_report.is_file()
    mocked_run.assert_called_once()
    command = mocked_run.call_args.args[0]
    assert command[:4] == [sys.executable, "-m", "pytest", "tests"]
    assert command[-1].startswith("--junitxml=")
    assert mocked_run.call_args.kwargs == {"check": False}
    assert len(report_paths) == 1
    assert not report_paths[0].exists()

    output = capsys.readouterr().out
    assert "Chemins de tests exécutés : tests" in output
    assert "Tests réussis : 2" in output
    assert "Tests échoués : 0" in output
    assert "Tests ignorés : 1" in output
    assert "Erreurs : 0" in output
    assert "Durée totale : 1.25 s" in output
    assert "Taux de réussite : 100.00%" in output
    assert "Résultat global : succès" in output


def test_run_tests_preserves_pytest_failure_exit_code(capsys, tmp_path):
    report_paths = []
    html_report = tmp_path / "failed-report.html"
    report_xml = """\
<testsuite tests="2" failures="1" errors="1" skipped="0" time="0.5">
  <testcase name="failed"><failure /></testcase>
  <testcase name="error"><error /></testcase>
</testsuite>
"""
    with patch(
        "runner.test_runner.subprocess.run",
        side_effect=simulate_pytest_report(report_xml, 5, report_paths),
    ):
        exit_code = run_tests("tests", html_report_path=html_report)

    assert exit_code == 5
    assert html_report.is_file()
    assert not report_paths[0].exists()
    output = capsys.readouterr().out
    assert "Tests échoués : 1" in output
    assert "Erreurs : 1" in output
    assert "Résultat global : échec des tests (code de sortie : 5)." in output


def test_run_tests_returns_nonzero_when_report_cannot_be_analyzed(capsys, tmp_path):
    report_paths = []
    html_report = tmp_path / "invalid-report.html"
    with patch(
        "runner.test_runner.subprocess.run",
        side_effect=simulate_pytest_report("<testsuite>", 0, report_paths),
    ):
        exit_code = run_tests("tests", html_report_path=html_report)

    assert exit_code == 1
    assert not html_report.exists()
    assert not report_paths[0].exists()
    output = capsys.readouterr()
    assert "rapport XML invalide ou incomplet" in output.out
    assert "Unable to read" in output.err


def test_run_tests_returns_nonzero_when_html_report_cannot_be_written(
    capsys,
    tmp_path,
):
    report_paths = []
    report_xml = (
        '<testsuite tests="1" failures="0" errors="0" skipped="0" time="0.1">'
        "<testcase name='passed' /></testsuite>"
    )
    with (
        patch(
            "runner.test_runner.subprocess.run",
            side_effect=simulate_pytest_report(report_xml, 0, report_paths),
        ),
        patch(
            "runner.test_runner.generate_html_report",
            side_effect=OSError("disk full"),
        ),
    ):
        exit_code = run_tests(
            "tests",
            html_report_path=tmp_path / "report.html",
        )

    assert exit_code == 1
    assert not report_paths[0].exists()
    output = capsys.readouterr()
    assert "rapport HTML non généré" in output.out
    assert "disk full" in output.err


def test_main_uses_defaults_when_no_arguments_are_given(capsys, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    report_paths = []
    report_xml = (
        '<testsuite tests="1" failures="0" errors="0" skipped="0" time="0.1">'
        "<testcase name='passed' /></testsuite>"
    )
    with patch(
        "runner.test_runner.subprocess.run",
        side_effect=simulate_pytest_report(report_xml, 0, report_paths),
    ) as mocked_run:
        exit_code = main([])

    assert exit_code == 0
    assert (tmp_path / "test-report.html").is_file()
    mocked_run.assert_called_once()
    assert mocked_run.call_args.args[0][3] == "tests"
    assert not report_paths[0].exists()
    output = capsys.readouterr().out
    assert "Chemins de tests exécutés : tests" in output
    assert "Résultat global : succès" in output


def test_main_uses_yaml_configuration_by_default(capsys, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        """\
test_paths:
  - tests/configured
report:
  output: reports/configured-report.html
execution:
  verbose: true
""",
        encoding="utf-8",
    )
    report_paths = []
    report_xml = (
        '<testsuite tests="1" failures="0" errors="0" skipped="0" time="0.1">'
        "<testcase name='passed' /></testsuite>"
    )
    with patch(
        "runner.test_runner.subprocess.run",
        side_effect=simulate_pytest_report(report_xml, 0, report_paths),
    ) as mocked_run:
        exit_code = main([])

    assert exit_code == 0
    assert (tmp_path / "reports" / "configured-report.html").is_file()
    command = mocked_run.call_args.args[0]
    assert command[3] == "tests/configured"
    assert "-v" in command
    assert not report_paths[0].exists()


def test_main_reports_invalid_configuration_without_running_pytest(
    capsys,
    monkeypatch,
    tmp_path,
):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config.yaml").write_text("test_paths: [tests\n", encoding="utf-8")

    with patch("runner.test_runner.subprocess.run") as mocked_run:
        exit_code = main([])

    assert exit_code == 1
    mocked_run.assert_not_called()
    assert "Configuration invalide" in capsys.readouterr().err


def test_main_cli_overrides_configured_paths_and_report(capsys, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config.yaml").write_text(
        """\
test_paths:
  - tests/configured
report:
  output: reports/configured-report.html
execution:
  verbose: false
""",
        encoding="utf-8",
    )
    test_paths = ["tests/unit", "tests/integration"]
    report_paths = []
    html_report = tmp_path / "reports" / "custom-report.html"
    report_xml = (
        '<testsuite tests="1" failures="0" errors="0" skipped="0" time="0.1">'
        "<testcase name='passed' /></testsuite>"
    )
    with patch(
        "runner.test_runner.subprocess.run",
        side_effect=simulate_pytest_report(report_xml, 0, report_paths),
    ) as mocked_run:
        exit_code = main(["--html-report", str(html_report), *test_paths])

    assert exit_code == 0
    assert html_report.is_file()
    mocked_run.assert_called_once()
    command = mocked_run.call_args.args[0]
    assert command[3:5] == test_paths
    assert "-v" not in command
    assert command[-1].startswith("--junitxml=")
    assert not report_paths[0].exists()
    output = capsys.readouterr().out
    assert f"Chemins de tests exécutés : {', '.join(test_paths)}" in output
    assert "Résultat global : succès" in output
