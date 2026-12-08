"""Run pytest test suites from the command line."""

import argparse
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from reporting.report_generator import generate_html_report
from runner.config_loader import ConfigError, load_config
from runner.result_analyzer import ResultAnalysisError, analyze_results


def run_tests(
    *test_paths: str | Path,
    html_report_path: str | Path = "test-report.html",
    verbose: bool = False,
) -> int:
    """Run pytest, analyze its temporary JUnit report, and return its exit code."""
    selected_paths = tuple(str(path) for path in test_paths) or ("tests",)
    print(f"Chemins de tests exécutés : {', '.join(selected_paths)}")

    try:
        with tempfile.TemporaryDirectory(prefix="automated-testing-tool-") as temp_dir:
            report_path = Path(temp_dir) / "pytest-results.xml"
            try:
                command = [sys.executable, "-m", "pytest", *selected_paths]
                if verbose:
                    command.append("-v")
                command.append(f"--junitxml={report_path}")
                result = subprocess.run(command, check=False)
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
        print(
            f"Impossible de gérer le rapport XML temporaire : {error}",
            file=sys.stderr,
        )
        return 1

    try:
        generated_report_path = generate_html_report(summary, html_report_path)
    except OSError as error:
        print(f"Impossible d'écrire le rapport HTML : {error}", file=sys.stderr)
        print("Résultat global : échec (rapport HTML non généré).")
        return result.returncode or 1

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
    print(f"Rapport HTML généré : {generated_report_path}")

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
    parser = argparse.ArgumentParser(
        description="Run pytest test suites and generate an HTML report."
    )
    parser.add_argument(
        "test_paths",
        nargs="*",
        metavar="TEST_PATH",
        help="one or more test paths (defaults to tests)",
    )
    parser.add_argument(
        "--html-report",
        default=None,
        metavar="PATH",
        help="HTML report output path (overrides the configuration)",
    )
    arguments = parser.parse_args(argv)
    try:
        config = load_config()
    except ConfigError as error:
        print(f"Configuration invalide : {error}", file=sys.stderr)
        return 1

    selected_paths = arguments.test_paths or config.test_paths
    report_output = (
        arguments.html_report
        if arguments.html_report is not None
        else config.report_output
    )
    return run_tests(
        *selected_paths,
        html_report_path=report_output,
        verbose=config.verbose,
    )


if __name__ == "__main__":
    raise SystemExit(main())
