"""Check that the published tables and portfolio outputs agree."""
import csv
import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "docs" / "assets"


def read(name):
    with (ASSETS / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


meps = read("meps-adjusted.csv")
assert len(meps) == 9 and len({(row["insurance"], row["income"]) for row in meps}) == 9
for row in meps:
    for metric in ("probability", "spending"):
        assert 0 <= float(row[f"{metric}_low"]) <= float(row[metric]) <= float(row[f"{metric}_high"])
    assert float(row["probability_high"]) <= 1
assert 0 < float(read("meps-hypothesis-test.csv")[0]["p_value"]) < 1
assert sum(int(row["n"]) for row in read("meps-calibration.csv")) == int(read("meps-sample.csv")[0]["analytic_adults"])

food = read("food-access-dallas.csv")
counts = {row["screen"]: int(row["tract_count"]) for row in read("food-access-counts.csv")}
assert len(food) == len({row["tract"] for row in food}) == sum(counts.values())
for category, count in counts.items():
    assert count == sum(row["screen"] == category for row in food)

cms = read("medicaid-state-month.csv")
stats = json.loads((ASSETS / "medicaid-quality.json").read_text())
assert len(cms) == len({(row["state"], row["month"]) for row in cms}) == stats["reporting_rows"]
assert sum(row["final_report"] != "Y" for row in cms) == stats["nonfinal_rows"]
assert stats["reconciled_all_rows"]
for row in read("medicaid-enrollment-comparison.csv"):
    latest = next(item for item in cms if item["state"] == row["state"] and item["month"] == row["month_latest"])
    assert float(latest["enrollment"]) == float(row["enrollment_latest"])

for artifact in ("meps-adjusted-spending.png", "healthcare-policy-brief.pdf",
                 "food-access-map.png", "food-access-map.html",
                 "medicaid-dashboard.png", "medicaid-dashboard.html"):
    assert (ASSETS / artifact).stat().st_size > 1_000, artifact
print("Verified MEPS intervals and sample counts, food-access counts, CMS rows, and all six presentation assets.")
