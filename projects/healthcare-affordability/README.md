# Who pays out of pocket for medical care?

**Finding:** In the survey-adjusted model, the test of whether the association between insurance and any out-of-pocket spending varied by income was inconclusive (Wald F(4, 142) = 2.00, p = 0.098). Adjusted spending estimates varied across groups, and estimates for uninsured adults were especially imprecise at middle and higher incomes. The estimated dollar levels were sensitive to assumptions about the positive-spending distribution.

![Adjusted annual spending with confidence intervals](../../docs/assets/meps-adjusted-spending.png)

[Two-page policy brief](../../docs/assets/healthcare-policy-brief.pdf) · [Analysis protocol](analysis-protocol.md) · [R model](model.R) · [Chart code](plot.R) · [Adjusted estimates](../../docs/assets/meps-adjusted.csv) · [Hypothesis test](../../docs/assets/meps-hypothesis-test.csv) · [Group model checks](../../docs/assets/meps-calibration.csv) · [Sensitivity results](../../docs/assets/meps-sensitivity.csv)

**Sample.** 14,768 adults, with a weighted population of about 259.7 million. An estimated 22.3% reported zero payments. The model adjusts for age band, sex as coded in MEPS, and region. The estimates describe associations in 2023. Premiums and forgone care are outside this spending measure.

**Reproduce.** The root build downloads and verifies the original ZIP, extracts the 10 analysis variables locally, fits the R models, and draws the chart. To redraw the chart from the published estimates, run `Rscript projects/healthcare-affordability/plot.R docs/assets/meps-adjusted.csv docs/assets/meps-adjusted-spending.png` from the repository root. Only aggregated output is included in this repository. See the [recorded R environment](../../docs/assets/meps-environment.txt).

[Source data and codebook](https://meps.ahrq.gov/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-251)
