import sys
from types import SimpleNamespace
from unittest.mock import patch

from runner.test_runner import run_tests


def test_run_tests_returns_nonzero_exit_code_when_pytest_fails():
    with patch(
        "runner.test_runner.subprocess.run",
        return_value=SimpleNamespace(returncode=5),
    ) as mocked_run:
        exit_code = run_tests("tests")

    assert exit_code == 5
    mocked_run.assert_called_once_with(
        [sys.executable, "-m", "pytest", "tests"],
        check=False,
    )
