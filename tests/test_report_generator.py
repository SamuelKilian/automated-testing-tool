from datetime import datetime
from pathlib import Path
from unittest.mock import patch

import pytest

from reporting.report_generator import generate_html_report
from runner.result_analyzer import ResultSummary


def test_generate_html_report_writes_statistics_to_requested_path(tmp_path):
    output_path = tmp_path / "nested" / "report.html"
    summary = ResultSummary(
        passed=3,
        failed=1,
        skipped=2,
        errors=1,
        duration=4.5,
        success_rate=60.0,
    )

    result_path = generate_html_report(summary, output_path)
    document = result_path.read_text(encoding="utf-8")

    assert result_path == output_path
    assert output_path.is_file()
    assert "<strong class=\"metric-value\">7</strong>" in document
    assert "<strong class=\"metric-value\">3</strong>" in document
    assert "<strong class=\"metric-value\">1</strong>" in document
    assert "<strong class=\"metric-value\">2</strong>" in document
    assert "60.00%" in document
    assert "4.50 s" in document
    assert "Généré le <time datetime=\"" in document
    assert "class=\"status failure\"" in document

    generated_value = document.split('<time datetime="', 1)[1].split('"', 1)[0]
    datetime.fromisoformat(generated_value)


@pytest.mark.parametrize(
    ("summary", "status_class", "status_text", "progress"),
    [
        (
            ResultSummary(4, 0, 0, 0, 1.0, 100.0),
            "success",
            "Réussite",
            "100.00%",
        ),
        (
            ResultSummary(2, 1, 0, 0, 1.0, 2 / 3 * 100),
            "failure",
            "Échec",
            "66.67%",
        ),
        (
            ResultSummary(0, 0, 3, 0, 0.5, None),
            "skipped",
            "Tests ignorés",
            "Non calculable",
        ),
    ],
)
def test_generate_html_report_shows_result_status(
    tmp_path,
    summary,
    status_class,
    status_text,
    progress,
):
    output_path = tmp_path / f"{status_class}.html"

    generate_html_report(summary, output_path)

    document = output_path.read_text(encoding="utf-8")
    assert f"class=\"status {status_class}\">{status_text}</span>" in document
    assert progress in document


def test_generate_html_report_raises_when_file_cannot_be_written(tmp_path):
    summary = ResultSummary(1, 0, 0, 0, 0.1, 100.0)
    output_path = tmp_path / "report.html"

    with (
        patch.object(Path, "write_text", side_effect=OSError("disk full")),
        pytest.raises(OSError, match="disk full"),
    ):
        generate_html_report(summary, output_path)
