# Irish employment permits in Power BI Desktop

Open [Permits.pbip](Permits.pbip) from the extracted project, then choose **Home → Refresh**. On a fresh checkout Desktop may initially show empty tables or a relationship warning. Refresh loads seven embedded CSV snapshots. No external publication is needed.

## Reading the pages

**Top 50 forecast** ranks employer keys by evidence of activity in both 2027 and 2028. Select a single row to populate the history chart. Clearing the selection leaves the chart blank. The 2023–25 mean gives both estimates. The ranges use separate historical errors. No value is assigned to 2026. All permit types are combined.

**Market and tests** compares seven rules. Each row represents 150 selections, with a second result excluding 2019 from the histories. Compare rows individually because lists overlap. “Tighter fit” shows how many keys remain when the solver tolerance changes from 0.0001 to 0.00000001. “Latest count” shows overlap with the latest-volume rule. The coverage table tests 50 cases per horizon at the 2022 cutoff.

## Model and refresh

The notebook runs the forecasts. Power BI displays them. The profile key filters history through one relationship. Market and validation tables are separate because they use different units. The [table definitions](Permits.SemanticModel/definition/tables/) contain the seven DAX measures and Power Query code. The [methods](../docs/methods-and-sources.md) describe all eight exports. Only the calibration diagnostics stay outside Power BI.

Leave **OutputsFolder** empty to use embedded data. To read the same CSVs from disk, set it to the absolute outputs directory in **Transform data → Manage parameters**, apply changes and refresh. Close Desktop before running `python powerbi/build_report.py` from the project root. This regenerates the default layout and snapshots. Preserve any custom layout separately and review fixed annotations if the data change.

The [build checks](validation.json) verify field bindings, key coverage, bounds and snapshot hashes. On 1 January 2027 the embedded model refreshed in Desktop. Both pages rendered and selecting an employer updated its chart. The optional folder override was outside that test.

[Microsoft project format](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview) · [Report definitions](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report) · [TMDL](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview)
