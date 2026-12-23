# Power BI: Irish employment permits (Forecast Edition)

Open **Permits.pbip** in Power BI Desktop and choose Home > Refresh to populate the model. This is Git-ready enhanced PBIR + TMDL source, not a PBIX or an externally published dashboard. No paid service, premium visual, or extra Python library is needed.

## Two decision-focused pages
1. **Top 50 forecast.** Primary research: 50 employer keys ranked by a relative multi-factor logistic activity signal, not personal sponsorship probability. Annual counts for 2023-25 and both 2027/28 planning counts are shown along with each year's independent lower and upper empirical range. Recorded employment permits across permit types. Individual permit categories and occupations are unavailable. No 2026 input; no vacancy or eligibility inference. Select exactly one employer row to inspect the historical recorded activity and 2027/28 estimates in the line chart. The chart intentionally remains blank until one company key is selected. If the selection does not filter the chart, use Format > Edit interactions > Filter or an employer-name slicer.
2. **Market and tests.** Annual recorded employment permits for 2009–2025; 2019 is missing August. Seven comparison methods are displayed with base and omit-2019 totals across three held-out origins; logistic 126/150, latest year 125/150, recent totals 121/150 (omit 2019: 120). All three 40/50 in latest origin. Numeric sensitivity: top-50 overlaps across four origins 50/50/49/48 with exact order differing; current latest-volume overlap 35. Time-safe held-out empirical range coverage is 80% and 48% unrounded, 82% and 50% for the published rounded bounds, at two-/three-year horizons respectively. The ranges are not calibrated prediction intervals. Count-method mean absolute error is shown separately. Future research may link forecast employers to verifiable role requirements and skills; that work is not included in this edition.

## Data, refresh, reproducibility

Model imports seven forecast CSVs from ../outputs. Each TMDL Power Query partition embeds the exact byte snapshot; no absolute path required for first local refresh. Source hashes are recorded in validation.json. If exports change, use Home > Transform data > Manage Parameters > OutputsFolder, set the current absolute outputs directory (no filename), Close & Apply and Refresh. Empty parameter returns embedded data. Rerun `python build_report.py` from the powerbi folder after updating exports to regenerate snapshots and the default visual design (standard library only). Close Desktop first and review changes: this replaces generated file definitions, not only data. Do not use the script just to refresh a customized layout. Review the fixed headline labels if future data changes.

| Table/export stem | Grain / use |
|---|---|
| employer_profiles | 50 exact employer keys, rankings, observed counts, both estimates and four bounds |
| employer_history | 950 employer-year rows, observed records and 2027/28 estimates |
| annual_market | 17 annual recorded totals, official-total checks and unallocated discrepancies |
| ranking_validation | 42 origin/sensitivity/method combinations; report uses all seven methods and totals base vs omit-2019 |
| count_validation | Count-method MAE and n by origin |
| interval_validation | Two horizons with raw and rounded time-safe held coverage |
| numerical_sensitivity | Four tolerance overlap results and latest-annual overlap |

One active many-to-one relationship: employer_history[company_key] → employer_profiles[company_key]; profile filters historical chart. Other validation tables are disconnected due differing grain. The uncalibrated ranking_score is hidden in the report model. Model calibration diagnostics remain in the parent notebook outputs, not the dashboard. No post-forecast career, role or skill data are imported or embedded.

## Declared DAX

No statistical training or forecast calculations run in Power BI. It imports previously executed notebook results. The only seven report measures are:

```dax
2027 plan and range =
IF(HASONEVALUE(employer_profiles[company_key]),
    FORMAT(SELECTEDVALUE(employer_profiles[estimate_2027]), "0.0") & " [" &
    FORMAT(SELECTEDVALUE(employer_profiles[low_2027]), "#,0") & "-" &
    FORMAT(SELECTEDVALUE(employer_profiles[high_2027]), "#,0") & "]")

2028 plan and range =
IF(HASONEVALUE(employer_profiles[company_key]),
    FORMAT(SELECTEDVALUE(employer_profiles[estimate_2028]), "0.0") & " [" &
    FORMAT(SELECTEDVALUE(employer_profiles[low_2028]), "#,0") & "-" &
    FORMAT(SELECTEDVALUE(employer_profiles[high_2028]), "#,0") & "]")

Observed permits =
IF(HASONEVALUE(employer_profiles[company_key]), SUM(employer_history[recorded_permits]))

Planning estimate =
IF(HASONEVALUE(employer_profiles[company_key]), SUM(employer_history[estimate]))

Recorded permits = SUM(annual_market[recorded_permits])

Base successes =
CALCULATE(SUM(ranking_validation[both_active]),
    ranking_validation[omit_2019] = FALSE())

Omit 2019 successes =
CALCULATE(SUM(ranking_validation[both_active]),
    ranking_validation[omit_2019] = TRUE())
```

All M is in TMDL table definitions, generated by build_report.py. Each query uses either OutputsFolder or the embedded byte-exact Base64 CSV, parses UTF-8 CSV with CSV quote style, promotes headers, changes empty values to nulls, and applies explicit column types using en-US culture. No new external data request is required for the initial local refresh.

## Validation limits
See validation.json for native TMDL deserializer and Microsoft schema validation, exact record counts, source hashes and field-binding checks. Power BI Desktop was not reopened while the ATU account sign-in issue is unresolved. Import refresh, DAX evaluation and rendered interactions remain unverified. No credentials entered and nothing published. When login is resolved or the optional prompt dismissed, open this forecast PBIP and select Refresh. For source problems, recreate these pages with the above CSV files and seven measures using native tables, line charts and textboxes. Set report page to 1280 × 720, create the single relationship described above, and retain the distinction between recorded counts and estimates.

Microsoft references: [Power BI Desktop projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview), [PBIR report format](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report), [TMDL](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview), [Microsoft PBIP reference and minimum report shell](https://github.com/microsoft/skills-for-fabric/blob/main/skills/semantic-model-authoring/references/kb/pbip.md).
