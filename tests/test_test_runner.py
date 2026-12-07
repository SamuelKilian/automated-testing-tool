import sys
from types import SimpleNamespace
from unittest.mock import patch

from runner.test_runner import main, run_tests


def test_run_tests_returns_nonzero_exit_code_when_pytest_fails(capsys):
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
    output = capsys.readouterr().out
    assert "Chemins de tests exécutés : tests" in output
    assert "Résultat global : échec des tests (code de sortie : 5)." in output


def test_main_uses_tests_path_when_no_paths_are_given(capsys):
    with patch(
        "runner.test_runner.subprocess.run",
        return_value=SimpleNamespace(returncode=0),
    ) as mocked_run:
        exit_code = main([])

    assert exit_code == 0
    mocked_run.assert_called_once_with(
        [sys.executable, "-m", "pytest", "tests"],
        check=False,
    )
    output = capsys.readouterr().out
    assert "Chemins de tests exécutés : tests" in output
    assert "Résultat global : succès" in output


def test_main_runs_all_provided_paths_in_one_pytest_call(capsys):
    test_paths = ["tests/unit", "tests/integration"]
    with patch(
        "runner.test_runner.subprocess.run",
        return_value=SimpleNamespace(returncode=0),
    ) as mocked_run:
        exit_code = main(test_paths)

    assert exit_code == 0
    mocked_run.assert_called_once_with(
        [sys.executable, "-m", "pytest", *test_paths],
        check=False,
    )
    output = capsys.readouterr().out
    assert f"Chemins de tests exécutés : {', '.join(test_paths)}" in output
    assert "Résultat global : succès" in output
