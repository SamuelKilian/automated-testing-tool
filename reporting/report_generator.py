"""Generate a standalone HTML report from analyzed pytest results."""

import html
from datetime import datetime
from pathlib import Path

from runner.result_analyzer import ResultSummary


def generate_html_report(
    summary: ResultSummary,
    output_path: str | Path = "test-report.html",
) -> Path:
    """Write an HTML report for ``summary`` and return its path."""
    report_path = Path(output_path)
    total = summary.passed + summary.failed + summary.skipped + summary.errors
    rate = summary.success_rate
    displayed_rate = f"{rate:.2f}%" if rate is not None else "Non calculable"
    progress = min(max(rate or 0.0, 0.0), 100.0)
    generated_at = datetime.now().astimezone()
    generated_iso = generated_at.isoformat(timespec="seconds")
    generated_text = html.escape(generated_at.strftime("%Y-%m-%d %H:%M:%S %Z"))

    if summary.failed or summary.errors:
        status_class = "failure"
        status_text = "Échec"
    elif summary.passed == 0 and summary.skipped > 0:
        status_class = "skipped"
        status_text = "Tests ignorés"
    elif total == 0:
        status_class = "neutral"
        status_text = "Aucun test exécuté"
    else:
        status_class = "success"
        status_text = "Réussite"

    document = f"""\
<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Rapport des tests automatisés</title>
  <style>
    :root {{
      color-scheme: light;
      font-family: "Segoe UI", Arial, sans-serif;
      background: #f3f6fa;
      color: #172033;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; padding: 40px 20px; }}
    main {{ max-width: 900px; margin: 0 auto; }}
    .panel {{
      background: #fff;
      border: 1px solid #e1e7ef;
      border-radius: 16px;
      box-shadow: 0 12px 32px rgb(23 32 51 / 8%);
      padding: 32px;
    }}
    header {{ display: flex; justify-content: space-between; gap: 20px; }}
    h1 {{ font-size: 1.7rem; margin: 0 0 8px; }}
    .subtitle, .generated {{ color: #667085; }}
    .status {{
      align-self: flex-start;
      border-radius: 999px;
      font-weight: 700;
      padding: 8px 14px;
      white-space: nowrap;
    }}
    .success {{ color: #067647; background: #ecfdf3; }}
    .failure {{ color: #b42318; background: #fef3f2; }}
    .skipped {{ color: #9a6700; background: #fffaeb; }}
    .neutral {{ color: #475467; background: #f2f4f7; }}
    .metrics {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 14px;
      margin: 30px 0;
    }}
    .metric {{
      background: #f8fafc;
      border: 1px solid #e8edf3;
      border-radius: 12px;
      padding: 18px;
    }}
    .metric-label {{ color: #667085; font-size: .9rem; }}
    .metric-value {{ display: block; font-size: 1.65rem; font-weight: 700; margin-top: 8px; }}
    .progress-heading {{ display: flex; justify-content: space-between; margin-bottom: 10px; }}
    .progress-track {{ background: #e9eef5; border-radius: 999px; height: 12px; overflow: hidden; }}
    .progress-bar {{ background: #12b76a; border-radius: inherit; height: 100%; }}
    .generated {{ font-size: .9rem; margin-top: 28px; }}
    @media (max-width: 560px) {{
      body {{ padding: 20px 12px; }}
      .panel {{ padding: 22px; }}
      header {{ flex-direction: column; }}
    }}
  </style>
</head>
<body>
  <main>
    <section class="panel" aria-labelledby="report-title">
      <header>
        <div>
          <h1 id="report-title">Rapport des tests automatisés</h1>
          <p class="subtitle">Synthèse de la dernière exécution pytest</p>
        </div>
        <span class="status {status_class}">{status_text}</span>
      </header>
      <section class="metrics" aria-label="Statistiques des tests">
        <article class="metric">
          <span class="metric-label">Total des tests</span>
          <strong class="metric-value">{total}</strong>
        </article>
        <article class="metric">
          <span class="metric-label">Réussis</span>
          <strong class="metric-value">{summary.passed}</strong>
        </article>
        <article class="metric">
          <span class="metric-label">Échoués</span>
          <strong class="metric-value">{summary.failed}</strong>
        </article>
        <article class="metric">
          <span class="metric-label">Ignorés</span>
          <strong class="metric-value">{summary.skipped}</strong>
        </article>
        <article class="metric">
          <span class="metric-label">Erreurs</span>
          <strong class="metric-value">{summary.errors}</strong>
        </article>
        <article class="metric">
          <span class="metric-label">Durée totale</span>
          <strong class="metric-value">{summary.duration:.2f} s</strong>
        </article>
      </section>
      <section aria-label="Taux de réussite">
        <div class="progress-heading">
          <strong>Taux de réussite</strong>
          <span>{displayed_rate}</span>
        </div>
        <div
          class="progress-track"
          role="progressbar"
          aria-label="Taux de réussite"
          aria-valuemin="0"
          aria-valuemax="100"
          aria-valuenow="{progress:.2f}"
          aria-valuetext="{displayed_rate}"
        >
          <div class="progress-bar" style="width: {progress:.2f}%"></div>
        </div>
      </section>
      <p class="generated">Généré le <time datetime="{generated_iso}">{generated_text}</time></p>
    </section>
  </main>
</body>
</html>
"""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(document, encoding="utf-8")
    return report_path
