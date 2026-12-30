import pytest

from runner.config_loader import ConfigError, RunnerConfig, load_config


def test_load_config_reads_valid_yaml_file(tmp_path):
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        """\
test_paths:
  - tests/unit
  - tests/integration
report:
  output: reports/custom-report.html
execution:
  verbose: true
""",
        encoding="utf-8",
    )

    config = load_config(config_path)

    assert config == RunnerConfig(
        test_paths=("tests/unit", "tests/integration"),
        report_output="reports/custom-report.html",
        verbose=True,
    )


def test_load_config_returns_defaults_when_file_is_missing(tmp_path):
    assert load_config(tmp_path / "missing.yaml") == RunnerConfig()


def test_load_config_rejects_invalid_yaml(tmp_path):
    config_path = tmp_path / "invalid.yaml"
    config_path.write_text("test_paths: [tests\n", encoding="utf-8")

    with pytest.raises(ConfigError, match="Invalid YAML"):
        load_config(config_path)


def test_load_config_rejects_missing_parameters(tmp_path):
    config_path = tmp_path / "incomplete.yaml"
    config_path.write_text(
        "test_paths:\n  - tests\nreport:\n  output: report.html\n",
        encoding="utf-8",
    )

    with pytest.raises(ConfigError, match="missing: execution"):
        load_config(config_path)


@pytest.mark.parametrize(
    ("contents", "message"),
    [
        (
            (
                "test_paths: tests\nreport:\n  output: report.html\n"
                "execution:\n  verbose: true\n"
            ),
            "'test_paths' must be a non-empty list",
        ),
        (
            (
                "test_paths:\n  - tests\nreport:\n  output: 42\n"
                "execution:\n  verbose: true\n"
            ),
            "'report.output' must be a non-empty path string",
        ),
        (
            (
                "test_paths:\n  - tests\nreport:\n  output: report.html\n"
                "execution:\n  verbose: 'true'\n"
            ),
            "'execution.verbose' must be a boolean",
        ),
    ],
)
def test_load_config_rejects_incorrect_parameter_types(
    tmp_path,
    contents,
    message,
):
    config_path = tmp_path / "incorrect.yaml"
    config_path.write_text(contents, encoding="utf-8")

    with pytest.raises(ConfigError, match=message):
        load_config(config_path)
