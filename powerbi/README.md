# Irish employment permits in Power BI Desktop

Open [Permits.pbip](Permits.pbip) from the extracted project, then choose **Home → Refresh**. On a fresh checkout Desktop may initially show empty tables or a relationship warning. Refresh loads seven embedded CSV snapshots. No external publication is needed.

## Reading the pages

**Market overview** shows annual permit totals, active employer keys and the share attributable to the 2027–28 shortlist, with business implications and the incomplete 2019 caveat.

**Model evaluation** compares all seven ranking rules, count forecasting errors and interval coverage. The historical tests use 150 selections per ranking rule; the coverage test uses 50 cases per horizon. The winning ranking rule is only one hit ahead of the latest-volume baseline.

**Top 50 forecasts** provides an interactive ranked employer table, historical counts and separate 2027 and 2028 planning ranges. Select a row or use the employer filter; the highest-ranked available employer is the default. The unfilled distance from zero to the lower bound is not a forecast segment. Espresso shows lower bound to mean; cornflower blue shows mean to upper bound. A zero lower bound starts at the axis. The same 2023–25 mean supplies both estimates. No 2026 forecast is assigned. All permit types are combined.

## Model and refresh

The notebook runs the forecasts. Power BI displays them. The profile key filters history through one relationship. Market and validation tables are separate because they use different units. The [table definitions](Permits.SemanticModel/definition/tables/) contain the 15 DAX measures and Power Query code. The [methods](../docs/methods-and-sources.md) describe all eight exports. Only the calibration diagnostics stay outside Power BI.

Leave **OutputsFolder** empty to use embedded data. To read the same CSVs from disk, set it to the absolute outputs directory in **Transform data → Manage parameters**, apply changes and refresh. Close Desktop before running `python powerbi/build_report.py` from the project root. This regenerates the default layout and snapshots. Preserve any custom layout separately and review fixed annotations if the data change.

The [build checks](validation.json) verify field bindings, key coverage, bounds and snapshot hashes. On 1 January 2027 the embedded model refreshed in Desktop. All three pages rendered, and selecting Google and Software Labs updated historical counts, estimates and both planning ranges. The optional folder override was outside that test.

[Microsoft project format](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) · [Report definitions](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report) · [TMDL](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview)
