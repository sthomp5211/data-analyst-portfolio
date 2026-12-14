# Redraw the portfolio figure from the saved estimates without refitting the models.
args <- commandArgs(trailingOnly = TRUE)
stopifnot(length(args) == 2L)
adjusted <- read.csv(args[1])

income_labels <- c("Below 200%" = "Under 2× the poverty threshold",
                   "200%-399%" = "2× to under 4× the poverty threshold",
                   "400% or higher" = "4× the poverty threshold or more")
coverage_colors <- c("Any private" = "#275B91", "Public only" = "#24715D",
                     "Uninsured" = "#A85323")
stopifnot(nrow(adjusted) == 9L, !anyDuplicated(adjusted[c("income", "insurance")]),
          setequal(adjusted$income, names(income_labels)),
          setequal(adjusted$insurance, names(coverage_colors)),
          all(adjusted$spending_low <= adjusted$spending),
          all(adjusted$spending <= adjusted$spending_high))

navy <- "#17354A"
muted <- "#425766"
dollars <- function(values) paste0("$", formatC(values, format = "f", digits = 0, big.mark = ","))
ticks <- pretty(c(0, adjusted$spending_high))
x_max <- max(ticks)
left <- -.29 * x_max
right <- 1.17 * x_max

png(args[2], width = 1480, height = 950, res = 160, bg = "white")
par(mai = c(.60, .29, .79, .29), family = "sans", xaxs = "i", yaxs = "i",
    col.axis = muted, col.lab = navy, mgp = c(2.3, .52, 0))
plot.new()
plot.window(xlim = c(left - .03 * x_max, right + .025 * x_max), ylim = c(.45, 12.9))
segments(ticks, .45, ticks, 12.35, col = "#E5EBF0")
axis(1, at = ticks, labels = dollars(ticks), col = "#9DABB6", tck = -.015, cex.axis = .90)
text(right, 12.68, "Estimate", adj = 1, font = 2, col = muted, cex = .86)

for (group in seq_along(income_labels)) {
  heading_y <- 12 - (group - 1) * 4
  interval_y <- heading_y - seq_along(coverage_colors)
  rows <- adjusted[adjusted$income == names(income_labels)[group], ]
  rows <- rows[match(names(coverage_colors), rows$insurance), ]
  tone <- unname(coverage_colors[rows$insurance])

  rect(left - .03 * x_max, heading_y - .34, right + .025 * x_max, heading_y + .34,
       col = "#EDF3F7", border = NA)
  text(left, heading_y, unname(income_labels[group]), adj = 0, font = 2, col = navy, cex = 1.03)
  text(left + .03 * x_max, interval_y, rows$insurance, adj = 0, col = navy, cex = .96)
  segments(rows$spending_low, interval_y, rows$spending_high, interval_y, col = tone, lwd = 2.5)
  points(rows$spending, interval_y, pch = 19, col = tone, cex = 1.12)
  text(right, interval_y, dollars(rows$spending), adj = 1, col = navy, cex = .93)
}

mtext("Out-of-pocket medical spending by coverage", side = 3, line = 2.55, adj = 0,
      font = 2, cex = 1.42, col = navy)
mtext("Family income relative to the poverty threshold  ·  2023 MEPS adults  ·  95% confidence intervals",
      side = 3, line = 1.22, adj = 0, cex = .89, col = muted)
mtext("Adjusted annual spending per adult (2023 dollars)", side = 1, line = 1.76,
      cex = .95, col = navy)
invisible(dev.off())
