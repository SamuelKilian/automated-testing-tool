"""Load and validate Test Runner configuration from YAML."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


class ConfigError(ValueError):
    """Raised when a Test Runner configuration is invalid."""


@dataclass(frozen=True)
class RunnerConfig:
    """Configuration values used by the Test Runner."""

    test_paths: tuple[str, ...] = ("tests",)
    report_output: str = "test-report.html"
    verbose: bool = False


def _validate_keys(
    values: dict[str, Any],
    required: set[str],
    section: str,
) -> None:
    """Reject missing or unknown keys in a configuration section."""
    if any(not isinstance(key, str) for key in values):
        raise ConfigError(f"Configuration keys in section '{section}' must be strings.")

    missing = required - values.keys()
    if missing:
        raise ConfigError(
            f"Configuration section '{section}' is missing: "
            f"{', '.join(sorted(missing))}."
        )

    unexpected = values.keys() - required
    if unexpected:
        raise ConfigError(
            f"Configuration section '{section}' has unknown keys: "
            f"{', '.join(sorted(unexpected))}."
        )


def load_config(config_path: str | Path = "config.yaml") -> RunnerConfig:
    """Load a YAML configuration, or return defaults if the file is absent."""
    path = Path(config_path)
    try:
        contents = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return RunnerConfig()
    except (OSError, UnicodeError) as error:
        raise ConfigError(
            f"Unable to read configuration file {path}: {error}"
        ) from error

    try:
        values = yaml.safe_load(contents)
    except yaml.YAMLError as error:
        raise ConfigError(
            f"Invalid YAML in configuration file {path}: {error}"
        ) from error

    if not isinstance(values, dict):
        raise ConfigError("Configuration must contain a YAML mapping.")

    _validate_keys(values, {"test_paths", "report", "execution"}, "root")

    test_paths = values["test_paths"]
    if (
        not isinstance(test_paths, list)
        or not test_paths
        or any(
            not isinstance(test_path, str) or not test_path.strip()
            for test_path in test_paths
        )
    ):
        raise ConfigError("'test_paths' must be a non-empty list of path strings.")

    report = values["report"]
    if not isinstance(report, dict):
        raise ConfigError("'report' must be a mapping.")
    _validate_keys(report, {"output"}, "report")
    report_output = report["output"]
    if not isinstance(report_output, str) or not report_output.strip():
        raise ConfigError("'report.output' must be a non-empty path string.")

    execution = values["execution"]
    if not isinstance(execution, dict):
        raise ConfigError("'execution' must be a mapping.")
    _validate_keys(execution, {"verbose"}, "execution")
    verbose = execution["verbose"]
    if not isinstance(verbose, bool):
        raise ConfigError("'execution.verbose' must be a boolean.")

    return RunnerConfig(
        test_paths=tuple(test_paths),
        report_output=report_output,
        verbose=verbose,
    )
