# Data analysis portfolio

Three case studies using public data to answer a policy, program, or reporting question. Each has a written protocol, source documentation, reproducible code, and results a reviewer can inspect independently.

| Case study | Main deliverable | Skills demonstrated |
|---|---|---|
| [U.S. health care affordability](projects/healthcare-affordability/) | [Research brief](https://sthomp5211.github.io/data-analyst-portfolio/healthcare-brief.html) | R, complex survey design, logistic and Gamma regression, hypothesis testing, influence and specification sensitivity |
| [Dallas County food access](projects/texas-food-access/) | [Pilot brief and map](https://sthomp5211.github.io/data-analyst-portfolio/dallas-brief.html) · [Evaluation protocol](projects/texas-food-access/evaluation-protocol.md) | Python, spatial joins, screening sensitivity, outcome and evaluation design |
| [Medicaid and CHIP operations](projects/medicaid-trends/) | [Reporting brief and dashboard](https://sthomp5211.github.io/data-analyst-portfolio/medicaid-brief.html) · [Reporting protocol](projects/medicaid-trends/reporting-protocol.md) | SQL, revision rules, reconciliation, dashboard design, Power Query and DAX |

The [live portfolio](https://sthomp5211.github.io/data-analyst-portfolio/) introduces the decision behind each project and links to the case study, visual, and supporting materials. The [landing page](docs/index.html) and interactive HTML outputs can be served locally without a GitHub account or Power BI license. To browse locally, run `python3 -m http.server 8000 --directory docs` and open `http://localhost:8000`. The map and dashboard load browser libraries from their public CDNs.

## Reproduce the analysis

Use Python 3.9 or later with the pinned packages, R with `survey`, and a shell with `curl` and `shasum`. From the repository root:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
Rscript -e 'install.packages("survey", repos="https://cloud.r-project.org")'
./build.sh
python verify.py
```

The build stores original public files locally under `data/raw/` and checks their SHA-256 hashes before processing. The written briefs interpret the pinned outputs. Review it when changing the data or model. [Résumé-ready project entries](RESUME.md) and [design and review checklist](PORTFOLIO-CHECKLIST.md) are included.

These are independent portfolio case studies with AI-assisted drafting and implementation. The sources are attributed in the project documentation. Nothing in the projects implies endorsement by the data publishers or employment by an organization named here.
