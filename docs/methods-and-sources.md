# Methods and sources

## Unit and coverage

The [Department of Enterprise, Tourism and Employment](https://enterprise.gov.ie/en/what-we-do/workplace-and-skills/employment-permits/statistics/) publishes annual company listings. The [field guide](../data/01%20-%20Data%20source%20and%20field%20guide.html) identifies the files, worksheets and comparison cells. See the [reuse terms](https://enterprise.gov.ie/en/re-use-of-public-service-info/). These are independent estimates.

The 33,561 rows in the frozen 2009–2025 file match the original project worksheet across all 19 fields. The 33,032 distinct name keys include 519 repeated keys. No repeated key had two positive rows in one year. Summing by key and dropping 3,750 all-zero keys preserves 264,114 permits across 29,282 active keys. Only the latest active spelling is used for display. A key need not represent a single legal entity.

The published total exceeds the extract by 1,648. The [2019 listing](https://enterprise.gov.ie/en/publications/employment-permit-statistics-2019.html) has no August block and a gap of 1,525. Smaller gaps in 2015, 2018, 2020 and 2021 remain unallocated. The [2025 total](https://enterprise.gov.ie/en/publications/employment-permit-statistics-2025.html) agrees at 31,044. [Hahn and Potter (2026, p. 82)](https://www.esri.ie/system/files/publications/RS243.pdf) count 8,328 companies against 8,330 active project keys. The [2026 release](https://enterprise.gov.ie/en/publications/employment-permit-statistics-2026.html) was partial when the study was prepared.

## Ranking and tests

At cutoff t, include keys with a positive count by t. A success requires activity in both t + 2 and t + 3. The last three calendar years supply the recent total, latest count, number of active years and change from first to last. Apply log(1 + x) to total and latest, and the same transformation to absolute change with its sign restored. Add lifetime active years and years since last activity.

For each cutoff, train on origins from 2012 to t − 3, skipping target pairs containing 2019. Fit [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html) on training rows and use [LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) with L2 regularisation, C = 1, lbfgs, tolerance 0.0001 and at most 1,000 iterations. Rank by full score then recent total. Remaining ties retain key order. The score serves only to rank. The [Brier loss](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html) covers the whole eligible pool.

Table 3 of the report and the notebook define all seven rules. Following [Hyndman and Athanasopoulos (2021, §5.10)](https://otexts.com/fpp3/tscv.html), test at earlier cutoffs using later outcomes. The 2018, 2020 and 2022 lists target 2020–21, 2022–23 and 2024–25. Each rule selects 50 keys. Logistic lists contain 85 distinct keys across 150 selections. The results informed method choice, so they cannot serve as a blind final test.

Omitting 2019 removes it from the available history, including the 2020 recent window. It removes keys seen only in 2019 by the cutoff. The pool shrinks from 14,863 to 13,849 in 2020 and from 19,391 to 18,765 in 2022. The 2018 pool is unchanged.

## Counts and ranges

Compare the three-year mean and latest count on the same logistic lists. Pool absolute errors across 300 employer-years before rounding. The mean wins only at the 2022 cutoff but reduces pooled error from 86.78 to 67.83 permits.

Use the 80th percentile of absolute errors by horizon. The 2022 test uses only outcomes known by then, with 100 errors at two years and 50 at three. The first radii of 106.4 and 69.8 cover 40 and 24 of 50 cases before rounding, then 41 and 25 after rounding. For the final ranges, use all three tests. Subtract and add the resulting radii (104.67 and 96.33 shown to two decimals) to the unrounded mean. Round each endpoint to nine decimals to remove numerical noise, then round outwards and clip the lower bound at zero.

Keep the 2025 lists fixed for evaluation against 2027–28. A 2026 cutoff would instead target 2028–29. The narrower third-year range is no evidence of greater precision.

## Files and interpretation

Six Python figures link the market trends, concentration, historical method comparisons and employer forecasts to decisions. The Power BI report has three pages: market overview, model evaluation and interactive employer forecasts.

| CSV in [outputs](../outputs/) | Unit |
|---|---|
| annual_market | Year, active keys, recorded permits, official total and difference |
| employer_profiles | Ranked key with recent counts, score, estimates and bounds |
| employer_history | Key and year, with 17 observed years and two estimates per key |
| ranking_validation | Rule, cutoff and 2019 treatment |
| count_validation | Count method and cutoff |
| interval_validation | Horizon, radii and both coverage conventions |
| model_calibration | Cutoff and 2019 treatment across eligible keys |
| numerical_sensitivity | Cutoff, overlap at tolerance 0.00000001 and overlap with latest volume |

The [UN Target 8.8 indicators](https://sdgs.un.org/goals/goal8) require injury and labour-rights evidence absent here. Permit activity can guide outreach research only. A vacancy search found no comparable longitudinal dataset. Section 8 of the report sets out how to test a separate role-level study.

OpenAI ChatGPT and Codex assisted with analysis code, charts, drafting and review. Checks included a fresh notebook run, independent calculations from the frozen input and comparison of the report and dashboard with the exports. The [execution record](notebook-validation.json) lists the package versions and hashes. The profile CSV uses LF and the other seven use CRLF to match the original files on any platform.
