suppressPackageStartupMessages(library(survey))

args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 2)
raw <- read.csv(args[1], colClasses = c(DUPERSID = "character"))
out <- args[2]
dir.create(out, recursive = TRUE, showWarnings = FALSE)

stopifnot(!anyDuplicated(raw$DUPERSID), all(raw$PERWT23F >= 0))
base <- subset(raw, PERWT23F > 0)
base$eligible <- with(base, AGE23X >= 18 & TOTSLF23 >= 0 &
  INSCOV23 %in% 1:3 & POVCAT23 %in% 1:5 & SEX %in% 1:2 & REGION23 %in% 1:4)
base$spent <- base$TOTSLF23 > 0
base$insurance <- factor(base$INSCOV23, 1:3, c("Any private", "Public only", "Uninsured"))
base$income <- factor(pmin(pmax(base$POVCAT23 - 2, 1), 3), 1:3,
                      c("Below 200%", "200%-399%", "400% or higher"))
base$age_band <- cut(base$AGE23X, c(17, 34, 49, 64, Inf),
                     labels = c("18-34", "35-49", "50-64", "65+"))
base$sex <- factor(base$SEX)
base$region <- factor(base$REGION23, levels = 1:4)
stopifnot(all(!is.na(base$eligible)))

design <- svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~PERWT23F,
                    data = base, nest = TRUE)
replicates <- as.svrepdesign(design, type = "JKn", mse = TRUE)
adults <- subset(design, eligible)
adult_reps <- subset(replicates, eligible)
sample <- adults$variables
cells <- with(sample, table(income, insurance))
stopifnot(min(cells) >= 30, all(with(sample[sample$spent, ], table(income, insurance)) > 0))

terms <- ~ insurance * income + age_band + sex + region
first_formula <- update(terms, spent ~ .)
second_formula <- update(terms, TOTSLF23 ~ .)
first <- svyglm(first_formula, design = adults, family = quasibinomial())
second <- svyglm(second_formula, design = subset(adults, spent), family = Gamma(link = "log"))
test <- regTermTest(first, ~ insurance:income, method = "Wald")
write.csv(data.frame(F = unname(test$Ftest), numerator_df = test$df,
  denominator_df = test$ddf, p_value = unname(test$p)), file.path(out, "meps-hypothesis-test.csv"), row.names = FALSE)

save_coefficients <- function(fit, name) {
  coefs <- as.data.frame(coef(summary(fit)))
  coefs <- cbind(term = rownames(coefs), coefs)
  write.csv(coefs, file.path(out, name), row.names = FALSE)
}
save_coefficients(first, "meps-logistic.csv")
save_coefficients(second, "meps-gamma.csv")

groups <- expand.grid(insurance = levels(sample$insurance), income = levels(sample$income),
                      stringsAsFactors = FALSE)
patterns <- unique(sample[c("age_band", "sex", "region")])
pattern_key <- function(data) do.call(paste, data[c("age_band", "sex", "region")])
group_index <- match(pattern_key(sample), pattern_key(patterns))
scenarios <- do.call(rbind, lapply(seq_len(nrow(groups)), function(i) {
  cbind(groups[rep(i, nrow(patterns)), , drop = FALSE], patterns)
}))
scenarios$insurance <- factor(scenarios$insurance, levels(sample$insurance))
scenarios$income <- factor(scenarios$income, levels(sample$income))
target_matrix <- model.matrix(terms, scenarios)
sample_matrix <- model.matrix(terms, sample)
positive <- sample$spent

# Refit both stages and reweight the covariate distribution on every jackknife replicate.
standardize <- function(weights, data) {
  weights <- weights / mean(weights)
  first_fit <- glm.fit(sample_matrix, data$spent, weights = weights, family = quasibinomial())
  second_fit <- glm.fit(sample_matrix[positive, , drop = FALSE], data$TOTSLF23[positive],
                        weights = weights[positive], family = Gamma(link = "log"))
  stopifnot(first_fit$converged, second_fit$converged)
  probability <- plogis(drop(target_matrix %*% first_fit$coefficients))
  expected <- probability * exp(drop(target_matrix %*% second_fit$coefficients))
  totals <- as.vector(rowsum(weights, group_index, reorder = TRUE))
  average <- function(x) drop(crossprod(totals, matrix(x, nrow = nrow(patterns)))) / sum(totals)
  c(average(probability), average(expected))
}
estimates <- withReplicates(adult_reps, standardize)
point <- as.numeric(coef(estimates))
se <- as.numeric(SE(estimates))
critical <- qt(0.975, df = degf(adult_reps))
n <- nrow(groups)
adjusted <- data.frame(groups, probability = point[seq_len(n)],
  probability_low = pmax(0, head(point - critical * se, n)),
  probability_high = pmin(1, head(point + critical * se, n)),
  spending = tail(point, n), spending_low = pmax(0, tail(point - critical * se, n)),
  spending_high = tail(point + critical * se, n))
stopifnot(all(is.finite(as.matrix(adjusted[, -(1:2)]))), all(adjusted$spending > 0))
write.csv(adjusted, file.path(out, "meps-adjusted.csv"), row.names = FALSE)

w <- weights(adults)
prob <- predict(first, type = "response")
pred <- as.numeric(prob) * as.numeric(predict(second, newdata = sample, type = "response"))
observed <- do.call(rbind, lapply(seq_len(n), function(i) {
  j <- sample$insurance == groups$insurance[i] & sample$income == groups$income[i]
  data.frame(groups[i, ], n = sum(j), n_positive = sum(j & positive),
    weighted_population = sum(w[j]), observed_probability = weighted.mean(sample$spent[j], w[j]),
    fitted_probability = weighted.mean(prob[j], w[j]),
    observed_spending = weighted.mean(sample$TOTSLF23[j], w[j]),
    fitted_spending = weighted.mean(pred[j], w[j]))
}))
write.csv(observed, file.path(out, "meps-calibration.csv"), row.names = FALSE)

# Sensitivity checks keep the first model fixed and vary the positive component.
positive_data <- subset(adults, spent)
log_fit <- svyglm(update(terms, log(TOTSLF23) ~ .), design = positive_data)
smearing <- weighted.mean(exp(residuals(log_fit)), weights(positive_data))
cutoff <- as.numeric(coef(svyquantile(~ TOTSLF23, positive_data, quantiles = .99, ci = FALSE)))
capped <- update(positive_data, capped = pmin(TOTSLF23, cutoff))
capped_fit <- svyglm(update(terms, capped ~ .), design = capped, family = Gamma(link = "log"))
p <- as.numeric(predict(first, newdata = scenarios, type = "response"))
avg <- function(x) drop(crossprod(as.vector(rowsum(w, group_index, reorder = TRUE)),
                                   matrix(x, nrow = nrow(patterns)))) / sum(w)
sens <- data.frame(groups, primary = adjusted$spending,
  lognormal = avg(p * exp(as.numeric(predict(log_fit, newdata = scenarios))) * smearing),
  capped_99th = avg(p * as.numeric(predict(capped_fit, newdata = scenarios, type = "response"))))
write.csv(sens, file.path(out, "meps-sensitivity.csv"), row.names = FALSE)

stats <- data.frame(raw_records = nrow(raw), positive_weight_records = nrow(base),
  analytic_adults = nrow(sample), adult_missing = sum(base$AGE23X >= 18 & !base$eligible),
  weighted_adults = sum(w), zero_spending_share = weighted.mean(!positive, w),
  positive_spending_cap = cutoff, design_df = degf(adults), jackknife_replicates = ncol(adult_reps$repweights))
write.csv(stats, file.path(out, "meps-sample.csv"), row.names = FALSE)
writeLines(capture.output(sessionInfo()), file.path(out, "meps-environment.txt"))

png(file.path(out, "meps-adjusted-spending.png"), width = 1150, height = 760, res = 125)
par(mar = c(5, 17, 4.4, 1.5), col.axis = "#334454", col.lab = "#263648",
    family = "sans", bty = "n")
pos <- rev(seq_len(n)) + rep(c(1.5, 0.75, 0), each = 3)
palette <- c("#285799", "#a25319", "#247156")
plot(adjusted$spending, pos, type = "n", xaxt = "n", yaxt = "n", ylab = "",
     xlab = "Adjusted annual out-of-pocket medical spending per adult",
     xlim = c(0, max(adjusted$spending_high) * 1.07), ylim = c(min(pos)-.7, max(pos)+.7))
axis(2, at = pos, labels = paste(adjusted$income, adjusted$insurance, sep = " | "),
     las = 1, tick = FALSE, cex.axis = .79)
ticks <- pretty(c(0, max(adjusted$spending_high)))
axis(1, at = ticks, labels = paste0("$", format(ticks, big.mark = ",", trim = TRUE)))
abline(h = c(3.9, 7.7), col = "#d8e1e8", lty = "dashed")
segments(adjusted$spending_low, pos, adjusted$spending_high, pos,
         col = rep(palette, each = 3), lwd = 2)
points(adjusted$spending, pos, pch = 19, col = rep(palette, each = 3), cex = 1.1)
mtext("Out-of-pocket spending by insurance and income", side = 3, line = 2.5, adj = 0,
      font = 2, cex = 1.15, col = "#17354a")
mtext("2023 MEPS adults · income as % of poverty · 95% confidence intervals",
      side = 3, line = 1.2, adj = 0, cex = .78)
invisible(dev.off())
print(stats)
print(test)
print(adjusted)
