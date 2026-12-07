"""Run pytest test suites from the command line."""

import argparse
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path


def run_tests(*test_paths: str | Path) -> int:
    """Run pytest for the given test paths and return its exit code."""
    selected_paths = tuple(str(path) for path in test_paths) or ("tests",)
    print(f"Chemins de tests exécutés : {', '.join(selected_paths)}")

    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", *selected_paths],
            check=False,
        )
    except OSError as error:
        print(f"Impossible de lancer pytest : {error}", file=sys.stderr)
        print("Résultat global : échec (pytest n'a pas pu démarrer).")
        return 1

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
