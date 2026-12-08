"""Run pytest test suites from the command line."""

import argparse
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from runner.result_analyzer import ResultAnalysisError, analyze_results


def run_tests(*test_paths: str | Path) -> int:
    """Run pytest, analyze its temporary JUnit report, and return its exit code."""
    selected_paths = tuple(str(path) for path in test_paths) or ("tests",)
    print(f"Chemins de tests exécutés : {', '.join(selected_paths)}")

    try:
        with tempfile.TemporaryDirectory(prefix="automated-testing-tool-") as temp_dir:
            report_path = Path(temp_dir) / "pytest-results.xml"
            try:
                result = subprocess.run(
                    [
                        sys.executable,
                        "-m",
                        "pytest",
                        *selected_paths,
                        f"--junitxml={report_path}",
                    ],
                    check=False,
                )
            except OSError as error:
                print(f"Impossible de lancer pytest : {error}", file=sys.stderr)
                print("Résultat global : échec (pytest n'a pas pu démarrer).")
                return 1

            try:
                summary = analyze_results(report_path)
            except ResultAnalysisError as error:
                print(
                    f"Impossible d'analyser le rapport pytest : {error}",
                    file=sys.stderr,
                )
                print("Résultat global : échec (rapport XML invalide ou incomplet).")
                return result.returncode or 1
    except OSError as error:
        print(f"Impossible de gérer le rapport temporaire : {error}", file=sys.stderr)
        return 1

    rate = (
        f"{summary.success_rate:.2f}%"
        if summary.success_rate is not None
        else "non calculable"
    )
    print("Synthèse des résultats :")
    print(f"  Tests réussis : {summary.passed}")
    print(f"  Tests échoués : {summary.failed}")
    print(f"  Tests ignorés : {summary.skipped}")
    print(f"  Erreurs : {summary.errors}")
    print(f"  Durée totale : {summary.duration:.2f} s")
    print(f"  Taux de réussite : {rate}")

    if result.returncode == 0:
        print("Résultat global : succès (tous les tests ont réussi).")
    else:
        print(
            "Résultat global : échec des tests "
            f"(code de sortie : {result.returncode})."
        )

    return result.returncode


def main(argv: Sequence[str] | None = None) -> int:
    """Parse command-line arguments and run the selected test suites."""
    parser = argparse.ArgumentParser(description="Run pytest test suites.")
    parser.add_argument(
        "test_paths",
        nargs="*",
        metavar="TEST_PATH",
        help="one or more test paths (defaults to tests)",
    )
    arguments = parser.parse_args(argv)
    return run_tests(*arguments.test_paths)


if __name__ == "__main__":
    raise SystemExit(main())
