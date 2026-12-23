# Irish employment permits: 2027–2028 Top 50 planning forecasts

A reproducible, exploratory employer-continuity analysis using the original 2009–2025 Irish employment-permit dataset. The 33,561 source rows contain 29,282 active matching keys and 264,114 recorded permits. The Top 50 are ranked by a historically evaluated continuity model, with recent three-year annual means and error-based scenarios for 2027 and 2028.

The retrospective logistic selection retained 126/150 positions with permits in both evaluation years, versus 125/150 for latest annual volume and 121/150 for recent total. The modest difference is not proof of superiority. The count method's pooled MAE is 67.83 versus 86.78 for latest annual count. Scenario ranges are not calibrated guarantees; rounded historical coverage was 82% at +2 and 50% at +3.

## Reproduce
1. Open `employment_permits_analysis.ipynb` in Google Colab or Jupyter from this project directory.
2. Run all cells; Colab prompts for the single frozen original permits CSV. The original input hash is verified. Public release does not distribute the raw name-bearing CSV: consult the [official annual data guide](data/01%20-%20Data%20source%20and%20field%20guide.html) and documented data integration; exact reproduction requires the original frozen input.
3. For local reference versions use `requirements.txt`; set one OpenMP/OpenBLAS thread. The eight exports are in `outputs/`, and exact checks in [notebook-validation](docs/notebook-validation.json).
4. Read the [methods and sources](docs/methods-and-sources.md), report and Power BI/website instructions.

## Scope
The completed study ends with the Top 50 and their estimated total permit counts, not job or individual permit chances. A future study would need credible longitudinal employer-level vacancy data to map analytics-relevant roles, derive a smaller evidence-backed shortlist, code required/desirable skills and forecast role demand only if viable. No such suitable dataset was obtained, so no career ranking or skill-frequency result is claimed here.

Historical employment permits do not prove vacancies, sponsorship or Critical Skills eligibility. Confirm individual criteria independently. Public data attribution and academic integrity rules apply.
