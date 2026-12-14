# Redraw the portfolio figure from the saved estimates without refitting the models.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 2L)
adjusted <- read.csv(args[1])

income_labels <- c("Below 200%" = "Less than twice the poverty line",
                   "200%-399%" = "2 to under 4 times the poverty line",
                   "400% or higher" = "4 times the poverty line or more")
coverage_labels <- c("Any private" = "Any private insurance", "Public only" = "Public coverage only",
                     "Uninsured" = "No insurance")
coverage_colors <- c("Any private" = "#526778", "Public only" = "#107055",
                     "Uninsured" = "#A24B20")
stopifnot(nrow(adjusted) == 9L, !anyDuplicated(adjusted[c("income", "insurance")]),
          setequal(adjusted$income, names(income_labels)),
          setequal(adjusted$insurance, names(coverage_colors)),
          all(adjusted$spending_low <= adjusted$spending),
          all(adjusted$spending <= adjusted$spending_high))

navy <- "#17354A"
muted <- "#425766"
dollars <- function(values) paste0("$", formatC(values, format = "f", digits = 0, big.mark = ","))
ticks <- pretty(c(0, adjusted$spending_high), n = 3)
x_max <- max(ticks)
left <- -.40 * x_max
right <- 1.025 * x_max

png(args[2], width = 1480, height = 1010, res = 160, bg = "white")
par(mai = c(.96, .29, 1.15, .29), family = "sans", xaxs = "i", yaxs = "i",
    col.axis = muted, col.lab = navy, mgp = c(2.1, .48, 0), mex = 1)
plot.new()
plot.window(xlim = c(left, right), ylim = c(.55, 12.5))
segments(ticks, .55, ticks, 12.35, col = "#DEE6EB")
axis(1, at = ticks, labels = dollars(ticks), col = "#9DABB6", tck = -.016, cex.axis = 1.10)

for (group in seq_along(income_labels)) {
  heading_y <- 12 - (group - 1) * 4
  interval_y <- heading_y - seq_along(coverage_colors)
  rows <- adjusted[adjusted$income == names(income_labels)[group], ]
  rows <- rows[match(names(coverage_colors), rows$insurance), ]
  tone <- unname(coverage_colors[rows$insurance])

  rect(left, heading_y - .36, right, heading_y + .36, col = "#EDF3F7", border = NA)
  text(left + .028 * x_max, heading_y, unname(income_labels[group]),
       adj = 0, font = 2, col = navy, cex = 1.13)
  text(left + .055 * x_max, interval_y, unname(coverage_labels[rows$insurance]),
       adj = 0, col = navy, font = ifelse(rows$insurance == "Public only", 2, 1), cex = 1.07)
  segments(rows$spending_low, interval_y, rows$spending_high, interval_y, col = tone, lwd = 2.5)
  points(rows$spending, interval_y, pch = 19, col = tone, cex = 1.15)
  text(rows$spending, interval_y + .32, dollars(rows$spending),
       col = tone, font = 2, cex = .89)
}

mtext("Adults with public coverage only had the lowest", side = 3, line = 4.22,
      adj = 0, font = 2, cex = 1.62, col = navy)
mtext("estimated out-of-pocket spending", side = 3, line = 2.74,
      adj = 0, font = 2, cex = 1.62, col = navy)
mtext("Across all three income groups in the 2023 Medical Expenditure Panel Survey", side = 3,
      line = 1.42, adj = 0, cex = 1.08, col = muted)
mtext("Estimated annual medical spending per adult (2023 dollars)", side = 1, line = 1.75,
      cex = 1.07, col = navy)
mtext("Dollar labels show the estimates. Longer lines mean more uncertainty (95% confidence intervals).", side = 1,
      line = 3.22, adj = 0, cex = .98, col = muted)
invisible(dev.off())
