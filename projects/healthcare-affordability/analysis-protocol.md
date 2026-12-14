# Analysis protocol for annual out-of-pocket spending

## Question and outcome

How does annual out-of-pocket medical spending differ by insurance coverage and income among U.S. adults? The population is adults ages 18 and older represented by the 2023 MEPS Household Component, a survey of the civilian noninstitutionalized population. Annual out-of-pocket payments made by the person or family are measured in 2023 dollars. Premiums and the cost of care foregone are outside this measure.

| Concept | Source | Treatment |
|---|---|---|
| Adult age | AGE23X | Age at year end. Use 18 to 34, 35 to 49, 50 to 64, and 65 or older for adjustment. |
| Coverage | INSCOV23 | Any private, public only, and uninsured. Annual classifications can obscure transitions. |
| Income | POVCAT23 | Group the source bands into below 200%, 200% to below 400%, and at least 400% of the poverty threshold. |
| Spending | TOTSLF23 | Include genuine zeros and retain dollars in the primary model. |
| Covariates | SEX and REGION23 | Use the public-file categories. Adjust for sex as coded, census region and age band. |
| Survey design | PERWT23F, VARSTR, VARPSU | Use the final person weight, variance strata and primary sampling units. Define the survey design before restricting to the adult domain. |

## Inference and diagnostics

1. Use survey-weighted logistic regression for any positive payments and Gamma regression with a log link for positive dollars, with coverage-by-income terms in both. Use a survey-adjusted joint Wald F test for the four interaction terms in the logistic model at 0.05. That test is on the model's log-odds scale.
2. Standardize each coverage and income combination to the same adult age, sex and region distribution. For each person-sized covariate pattern, multiply the fitted probability by the fitted mean positive spending, then take a survey-weighted average of those products. Refit both stages and reweight the standardization on every stratified jackknife replicate. Use design degrees of freedom for 95% confidence intervals. These are separate intervals rather than multiplicity-adjusted pairwise tests.
3. Report subgroup sample sizes and observed-versus-fitted estimates. This check is in-sample. The interaction model can reproduce subgroup spending probabilities closely by construction. It does not establish out-of-sample calibration.
4. Compare positive-dollar estimates with a lognormal model using a pooled weighted smearing factor and with a Gamma model that caps positive spending at the survey-weighted 99th percentile. Treat the pooled smearing assumption and the cap as sensitivity checks. Cap changes the spending quantity being described.
5. Interpret estimates as associations. Health status, access, plan generosity and other factors are incompletely captured. Low or zero expense can reflect any combination of benefit design, little need, or forgone care. Sparse or imprecise subgroup estimates need follow-up rather than a ranking.

[2023 MEPS documentation](https://meps.ahrq.gov/mepsweb/data_stats/download_data/pufs/h251/h251doc.shtml)
