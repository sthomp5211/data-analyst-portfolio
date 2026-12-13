# Reporting protocol

**Grain:** One state and reporting month per record. State-month versions are retained in the release. The pipeline prefers a CMS final flag and then the updated version within the same finality level. Any tie among records with the same state, month, final flag, and version fails validation. The published dataset retains status and metric footnotes. Each release should be archived by URL and hash; never overwrite an older interpretation silently.

| Field | Meaning | Reporting rule |
|---|---|---|
| `month` | CMS reporting period | Stored as the first day of that month. |
| `applications` | New applications submitted to Medicaid and CHIP agencies | State-level agency count. Keep source footnotes. Do not add marketplace applications. |
| `determinations` | Total Medicaid and CHIP eligibility determinations as CMS reports them | Monthly workload indicator. Consult footnotes for renewals, timing and scope. |
| `enrollment` | Total Medicaid and CHIP enrollment | Snapshot. Compare across periods. Do not sum across months. |
| `enrollment_change` | Enrollment minus prior month | Blank if either count or prior calendar month is missing. |
| `enrollment_index` | Enrollment relative to January 2023 | 100 × current enrollment ÷ state baseline. |
| `version`, `final_report` | CMS preliminary/updated status and final flag | Display status alongside each period. |
| `*_note` | Metric-specific CMS footnote | Preserve verbatim in the export for interpretation. |

## Checks run

348 source records became 176 unique state-month records. All 176 selected metric rows were reconciled against the preferred records from the original CSV. Every requested state-month was present. Numeric fields were nonnegative and all three metrics were populated in scope. Four rows remained preliminary. Missing values stay distinct from zero.

**Release protocol.** Pin a new source URL and date window; record its checksum. Review revised historical values and measure notes. Rebuild and check the SQL output before refreshing reporting. Validate the latest state values, baseline selection, gaps, status and footnotes.

[CMS dataset and documentation](https://data.medicaid.gov/dataset/6165f45b-ca93-5bb5-9d06-db29c692a360)
