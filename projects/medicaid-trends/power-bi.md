# Re-create the dashboard in Power BI Desktop

Use Power BI Desktop on Windows. The CSV, Power Query, DAX definitions, and field assignments below are the build kit. The working browser dashboard is generated separately and can be reviewed without Power BI.

1. Create a text parameter named `PortfolioCsv` with the absolute path to `docs/assets/medicaid-state-month.csv`. Create a blank query called **Monthly**, then paste the contents of [import.pq](import.pq) into Advanced Editor. Load the model and mark `month` as a date.
2. Create the following measures. The count measures are intended for a selected month or a monthly chart. The enrollment index requires one selected state per chart series.

```dax
Applications = SUM('Monthly'[applications])

Determinations = SUM('Monthly'[determinations])

Enrollment =
IF(HASONEVALUE('Monthly'[month]), SUM('Monthly'[enrollment]))

Enrollment index =
IF(
    HASONEVALUE('Monthly'[state]) && HASONEVALUE('Monthly'[month]),
    MAX('Monthly'[enrollment_index])
)
```

3. Add four line charts with `month` on the X axis, `state` in the legend, and one measure per chart. Use a continuous date axis, Texas as the darkest line, and subtitle the index visual **January 2023 = 100**. Put `final_report` and the applicable footnote field in the tooltip. Add state and month slicers for comparison.
4. Check January 2023 indexes equal 100 for all four states. Check Texas enrollment equals 3,871,280 in August 2026 and that the source marks the period preliminary. Clear the state selection and check that the line chart still separates the four states; check that a multi-month enrollment card stays blank. Save your `.pbix` locally.

Do not use **Publish to web** for an internal dataset without authorization. This project uses only public data.
