# Medicaid and CHIP reporting

**Audience:** Program operations and reporting leads comparing workload and enrollment across large states. Texas and Florida provide non-expansion comparisons, and California and New York provide expansion comparisons in this extract. The comparison is descriptive.

**Scope:** Four states, January 2023 through August 2026, from the November 2026 CMS release. The dashboard shows applications, determinations, absolute enrollment, and enrollment relative to each state's January 2023 baseline.

| State | Jan 2023 enrollment | Aug 2026 enrollment | Change |
|---|---:|---:|---:|
| Texas | 5,861,225 | 3,871,280 | −34.0% |
| Florida | 4,924,826 | 3,558,150 | −27.8% |
| California | 14,176,618 | 11,631,146 | −18.0% |
| New York | 7,454,133 | 6,307,493 | −15.4% |

August 2026 records were preliminary in the pinned release. New York’s agency application count is zero in all 44 months. Verify reporting scope before using that state in an application-volume comparison. Policy changes, eligibility rules, state reporting practices, and the choice of baseline may influence these comparisons. Use the drill-down and read source notes before drawing conclusions. Applications and determinations may cover different people and reporting periods. Dividing one by the other does not estimate the approval rate.

![Enrollment dashboard preview](../../docs/assets/medicaid-dashboard.png)

[Interactive dashboard](../../docs/assets/medicaid-dashboard.html) · [Metric dictionary and quality protocol](reporting-protocol.md) · [Power BI build kit](power-bi.md) · [SQL transformation](transform.sql) · [Quality results](../../docs/assets/medicaid-quality.json)

**Reproduce.** Use the root build script or run `python build.py <cms-release.csv> <output-dir>`. The CSV and HTML previews are also included for reviewers.
