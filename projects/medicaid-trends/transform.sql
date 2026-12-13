CREATE TABLE monthly AS
WITH ranked AS (
    SELECT *, ROW_NUMBER() OVER (
        PARTITION BY state, month
        ORDER BY CASE WHEN final_report = 'Y' THEN 0 ELSE 1 END,
                 CASE WHEN version = 'U' THEN 0 ELSE 1 END
    ) AS priority
    FROM source
)
SELECT state, month, expansion, version, final_report,
       applications, application_note, determinations, determination_note,
       enrollment, enrollment_note
FROM ranked
WHERE priority = 1
ORDER BY state, month;
CREATE UNIQUE INDEX one_state_month ON monthly(state, month);

CREATE VIEW monthly_trends AS
SELECT *,
       CASE WHEN date(month, '-1 month') = LAG(month) OVER timeline
            THEN enrollment - LAG(enrollment) OVER timeline END AS enrollment_change,
       ROUND(100.0 * enrollment / NULLIF(FIRST_VALUE(enrollment) OVER timeline, 0), 2)
            AS enrollment_index
FROM monthly
WINDOW timeline AS (PARTITION BY state ORDER BY month);
