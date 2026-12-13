# Case study review checklist

Each repository case study follows the same flow: decision and audience, data inventory, analysis protocol, data quality checks, results, limitations, deliverable, then reproduction instructions. Reviewers can inspect the preview without installing tools.

## Before changing an analysis

- Specify the unit of analysis, source version and scope. Record the decision the output should help make.
- Document metric definitions and exclusion rules before adjusting filters or models. Keep a copy of the results for the pinned release.
- Run the project-specific checks and `python verify.py`. Rerender plots and read written claims against the new outputs.
- Keep credentials, private data and person-level working files out of Git. Publish sources and aggregate outputs.
- Separate findings from planned evaluation. Label sensitivity analysis, imprecision, and preliminary data where they affect decisions.
