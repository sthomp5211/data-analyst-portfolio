"""Render the written policy brief from the pinned MEPS outputs (requires reportlab)."""
from pathlib import Path
import csv

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

assets = Path(__file__).resolve().parents[2] / "docs" / "assets"


def rows(filename):
    with (assets / filename).open(newline="") as file:
        return list(csv.DictReader(file))


navy = colors.HexColor("#17354a")
muted = colors.HexColor("#425766")
styles = getSampleStyleSheet()
styles["Heading1"].textColor = navy
styles["Heading2"].textColor = navy
styles.add(ParagraphStyle("Brief body", fontName="Helvetica", fontSize=11, leading=16, spaceAfter=8, textColor=navy))
styles.add(ParagraphStyle("Brief title", fontName="Helvetica-Bold", fontSize=29, leading=34, spaceAfter=13, textColor=navy))
styles.add(ParagraphStyle("Brief note", fontName="Helvetica", fontSize=9, leading=13, spaceAfter=10, textColor=muted))
story = []


def paragraph(value, style="Brief body"):
    story.append(Paragraph(value, styles[style]))


test = rows("meps-hypothesis-test.csv")[0]
sample = rows("meps-sample.csv")[0]
adjusted = rows("meps-adjusted.csv")
sensitivity = rows("meps-sensitivity.csv")
spending = lambda value: f"${float(value):,.0f}"
income_rows = adjusted[:3]

paragraph("POLICY RESEARCH BRIEF  |  2023 MEDICAL EXPENDITURE PANEL SURVEY", "Brief note")
paragraph("Who pays out of pocket for medical care?", "Brief title")
paragraph(f"Across {int(sample['analytic_adults']):,} adults in the 2023 MEPS survey, "
          f"{float(sample['zero_spending_share']):.1%} had zero out-of-pocket medical payments. "
          "Spending and the probability of making a payment varied across groups. "
          "Low or zero out-of-pocket spending is compatible with effective coverage, limited need, or forgone care.")
story.append(Image(str(assets / "meps-adjusted-spending.png"), width=474, height=474 * 1010 / 1480))
paragraph("Estimates adjust for age, sex and region. "
          "Lines show 95% confidence intervals. Estimates for uninsured adults were especially uncertain in the two higher-income groups. Spending excludes insurance premiums.", "Brief note")
paragraph("A separate test asked whether the link between insurance and paying anything out of pocket varied by income. That test was inconclusive "
          f"(survey-adjusted Wald F({test['numerator_df']}, {test['denominator_df']}) = {float(test['F']):.2f}, "
          f"p = {float(test['p_value']):.3f}).", "Brief note")
paragraph("Implication for policy reporting", "Heading2")
paragraph("Pair spending measures with direct measures of delayed or forgone care before drawing conclusions about affordability. "
          "Report uncertainty and avoid ranking groups with wide intervals.")

story.append(PageBreak())
paragraph("METHODS AND INTERPRETATION", "Brief note")
paragraph("How to read the estimates", "Brief title")
paragraph("Example estimates for adults with family income under twice the poverty threshold", "Heading2")
table_data = [["Coverage", "Any spending", "Annual spending (95% CI)"]]
for row in income_rows:
    table_data.append([row["insurance"], f"{float(row['probability']):.1%}",
                       f"{spending(row['spending'])} ({spending(row['spending_low'])} to {spending(row['spending_high'])})"])
table = Table(table_data, colWidths=[120, 112, 242])
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), navy), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 8), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#eaf1f5"), colors.white]),
]))
story.extend([table, Spacer(1, 9)])
paragraph("Model and survey design", "Heading2")
paragraph("A survey-weighted logistic model estimated whether an adult paid anything out of pocket. "
          "A Gamma model estimated the amount among those with positive payments. The two quantities were multiplied "
          "within covariate patterns and then averaged using the survey weights. A stratified jackknife refitted both "
          "models to reflect sampling uncertainty in the adjusted results.")
paragraph("What the model checks found", "Heading2")
most_uncertain = adjusted[-1]
paragraph(f"The estimate for higher-income uninsured adults was {spending(most_uncertain['spending'])}, "
          f"with a wide interval of {spending(most_uncertain['spending_low'])} to {spending(most_uncertain['spending_high'])}. "
          f"Capping positive spending at the weighted 99th percentile moved that estimate to "
          f"{spending(sensitivity[-1]['capped_99th'])}. A lognormal sensitivity model produced higher estimates "
          "across all nine groups, making the precise dollar amounts sensitive to the spending model.")
paragraph("Limits and next analysis", "Heading2")
paragraph("The analysis uses one survey year and adjusts for age band, sex as coded in MEPS, and region. "
          "Health needs, benefit design, and changes in insurance coverage could also help explain the differences. "
          "A follow-up should measure unmet care directly and compare patterns across multiple years before making policy claims.")
paragraph('Source: <link href="https://meps.ahrq.gov/data_stats/download_data_files_detail.jsp?cboPufNumber=HC-251" '
          'color="#275b9b">AHRQ MEPS HC-251, 2023 Full-Year Consolidated Data File</link>. '
          "Independent portfolio analysis.", "Brief note")


def footer(canvas, doc):
    canvas.setFont("Helvetica", 9)
    canvas.setFillColor(muted)
    label = "Back to portfolio"
    canvas.setFillColor(colors.HexColor("#275b9b"))
    canvas.drawString(63, 32, label)
    label_end = 63 + canvas.stringWidth(label, "Helvetica", 9)
    canvas.line(63, 30, label_end, 30)
    canvas.linkURL("https://sthomp5211.github.io/data-analyst-portfolio/#healthcare",
                   (63, 29, label_end, 42), relative=0)
    canvas.setFillColor(muted)
    canvas.drawRightString(549, 32, f"{doc.page} / 2")


SimpleDocTemplate(str(assets / "healthcare-policy-brief.pdf"), pagesize=letter, leftMargin=63, rightMargin=63,
                  topMargin=45, bottomMargin=51, title="Who pays out of pocket for medical care?").build(
                      story, onFirstPage=footer, onLaterPages=footer)
