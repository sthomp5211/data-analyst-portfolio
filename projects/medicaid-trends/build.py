"""Load a pinned CMS release into SQLite, validate it, and build a shareable dashboard."""
import argparse
import csv
import json
import pathlib
import sqlite3

import pandas as pd
from plotly import graph_objects as go
from plotly.subplots import make_subplots

STATES = {"TX", "FL", "CA", "NY"}
START, END = "2023-01", "2026-08"
METRICS = {
    "applications": "New Applications Submitted to Medicaid and CHIP Agencies",
    "determinations": "Total Medicaid and CHIP Determinations",
    "enrollment": "Total Medicaid and CHIP Enrollment",
}
COLORS = {"TX": "#325daa", "FL": "#a34c12", "CA": "#22785a", "NY": "#84376a"}


def count(value):
    if not value.strip():
        return None
    number = int(value.replace(",", ""))
    if number < 0:
        raise ValueError(f"Unexpected negative count {value!r}")
    return number


def extract(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            state, period = row["State Abbreviation"], row["Reporting Period"]
            if state not in STATES or len(period) != 6:
                continue
            month = f"{period[:4]}-{period[4:]}"
            if not START <= month <= END:
                continue
            metrics = []
            for label in METRICS.values():
                metrics.extend((count(row[label]), row[label + " - footnotes"] or None))
            yield (state, month + "-01", row["State Expanded Medicaid"],
                   row["Preliminary or Updated"], row["Final Report"], *metrics)


def build(source, out):
    raw = list(extract(source))
    with sqlite3.connect(":memory:") as db:
        db.execute("""CREATE TABLE source (state TEXT, month TEXT, expansion TEXT,
            version TEXT, final_report TEXT, applications INTEGER, application_note TEXT,
            determinations INTEGER, determination_note TEXT, enrollment INTEGER, enrollment_note TEXT)""")
        db.executemany("INSERT INTO source VALUES (?,?,?,?,?,?,?,?,?,?,?)", raw)
        ties = db.execute("""SELECT state, month FROM source GROUP BY state, month, version, final_report
                            HAVING COUNT(*) > 1""").fetchall()
        assert not ties, f"Ambiguous source rows: {ties}"
        db.executescript(pathlib.Path(__file__).with_name("transform.sql").read_text())
        data = pd.read_sql_query("SELECT * FROM monthly_trends ORDER BY state, month", db)
    expected = {(state, date.date().isoformat()) for state in STATES for date in pd.date_range(START, END, freq="MS")}
    assert expected == set(zip(data.state, data.month)), "Missing or unexpected state-month"
    preferred = {}
    for state, month, expansion, version, final, applications, app_note, determinations, det_note, enrollment, enr_note in sorted(
        raw, key=lambda row: (row[4] != "Y", row[3] != "U")
    ):
        preferred.setdefault((state, month), [applications, determinations, enrollment])
    for row in data.itertuples():
        actual = [getattr(row, key) for key in METRICS]
        assert [None if pd.isna(value) else value for value in actual] == preferred[row.state, row.month]
    assert data.groupby("state").enrollment_index.first().eq(100).all()
    data.to_csv(out / "medicaid-state-month.csv", index=False)
    baseline = data.groupby("state", as_index=False).first()[["state", "month", "enrollment"]]
    latest = data.groupby("state", as_index=False).last()[["state", "month", "enrollment", "enrollment_index"]]
    comparison = baseline.merge(latest, on="state", suffixes=("_baseline", "_latest"))
    comparison.to_csv(out / "medicaid-enrollment-comparison.csv", index=False)
    report = {"source_records_in_scope": len(raw), "reporting_rows": len(data), "state_month_coverage": len(expected),
              "null_counts": {key: int(data[key].isna().sum()) for key in METRICS},
              "nonfinal_rows": int(data.final_report.ne("Y").sum()), "reconciled_all_rows": True}
    (out / "medicaid-quality.json").write_text(json.dumps(report, indent=2) + "\n")
    dashboard(data, out)
    print(comparison.to_string(index=False))
    print(json.dumps(report))


def dashboard(data, out):
    specs = [
        ("enrollment_index", "Enrollment index (Jan 2023 = 100)"),
        ("enrollment", "Total Medicaid and CHIP enrollment"),
        ("applications", "New applications to state agencies"),
        ("determinations", "Eligibility determinations"),
    ]
    fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.075,
                        subplot_titles=[title for _, title in specs])
    for position, (metric, title) in enumerate(specs, start=1):
        for state, group in data.groupby("state"):
            fig.add_trace(go.Scatter(x=group.month, y=group[metric], name=state,
                                    legendgroup=state, showlegend=position == 1,
                                    line={"width": 2.6 if state == "TX" else 1.8, "color": COLORS[state]},
                                    connectgaps=False,
                                    hovertemplate="%{x|%b %Y}<br>%{y:,.2f}<extra>%{fullData.name}</extra>" if position == 1 else "%{x|%b %Y}<br>%{y:,.0f}<extra>%{fullData.name}</extra>"),
                          row=position, col=1)
    fig.update_xaxes(type="date")
    fig.add_hline(y=100, line_dash="dot", line_color="#6a7989", row=1, col=1)
    fig.update_layout(template="plotly_white", height=890,
                      legend={"orientation": "h", "groupclick": "togglegroup", "y": 1.09},
                      margin={"l": 62, "r": 24, "t": 82, "b": 45})
    chart = fig.to_html(full_html=False, include_plotlyjs="cdn", div_id="medicaid-series",
                        config={"displaylogo": False, "responsive": True})
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Medicaid and CHIP enrollment and workload | Shaleia Thompson</title>
  <link rel="stylesheet" href="portfolio.css?v=case-studies-20261214">
</head>
<body>
<main class="wrap">
  <nav class="breadcrumb links" aria-label="Portfolio navigation">
    <a href="../#medicaid">Back to portfolio</a>
    <a href="../medicaid-brief.html">Read the project brief</a>
  </nav>
  <article class="brief">
    <h1>Medicaid and CHIP enrollment and workload</h1>
    <p class="lead">Texas, Florida, California, and New York from January 2023 to August 2026.</p>
    <p>Use the legend to show or hide a state in all four charts. Hover or tap for monthly values. The August 2026 figures are preliminary.</p>
    <p class="finding"><strong>Application reporting note.</strong> New York’s submitted application count is zero across this extract. Verify reporting scope before comparing New York’s application volume with other states.</p>
    {chart}
    <p><a href="medicaid-state-month.csv">Download the reporting data</a></p>
  </article>
  <footer class="footer"><a href="../#medicaid">Back to portfolio</a></footer>
</main>
</body>
</html>
"""
    (out / "medicaid-dashboard.html").write_text(
        "\n".join(line.rstrip() for line in page.splitlines()) + "\n", encoding="utf-8",
    )

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(9, 4.7), layout="constrained")
    for state, group in data.groupby("state"):
        ax.plot(pd.to_datetime(group.month), group.enrollment_index, color=COLORS[state], label=state, lw=2.6 if state == "TX" else 1.7)
    ax.axhline(100, color="#9aa5af", linewidth=1, ls="--")
    ax.set_title("Medicaid and CHIP enrollment compared with January 2023", loc="left", fontweight="bold")
    ax.set_ylabel("Index (January 2023 = 100)")
    ax.legend(frameon=False, ncol=4)
    ax.spines[["right", "top"]].set_visible(False)
    ax.grid(axis="y", alpha=0.24)
    fig.savefig(out / "medicaid-dashboard.png", dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("csv", type=pathlib.Path)
    parser.add_argument("output", type=pathlib.Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    build(args.csv, args.output)
