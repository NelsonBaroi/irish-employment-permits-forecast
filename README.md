# Irish employment permits by employer, 2027–2028

Which employers may record permits in both years? Seven rules were compared using Irish company listings from 2009 to 2025. Logistic regression identified 126 continuing cases in 150 selections, just one more than the latest annual count. The two rules share 35 names in the current Top 50.

[Read the report](docs/Irish%20Employment%20Permits%20Forecast%20Research%20Report.pdf) · [Edit in Word](docs/Irish%20Employment%20Permits%20Forecast%20Research%20Report.docx) · [Inspect the notebook](employment_permits_analysis.ipynb) · [Open the shortlist](outputs/employer_profiles.csv)

The 2023–25 mean gives the same estimate for both years. In the last historical test, two- and three-year ranges covered **80% and 48%** of observed counts before rounding, or **82% and 50%** after rounding outwards. Use the ranges as scenarios. Half the third-year counts fell outside them.

## Using the evidence

[SDG 8, Target 8.8](https://sdgs.un.org/goals/goal8) concerns labour rights and safe working conditions. The 35 shared names offer a starting point for multilingual outreach. They are the rows with at least 64 permits in 2025 on this shortlist. The entire Top 50 accounted for only 16.7% of 2025 permits, so wider access matters.

The data measure neither injury rates nor labour-rights compliance. They do not establish vacancies, personal hiring chances, sponsorship or Critical Skills eligibility. The report explains why a separate search could not support vacancy forecasts.

## Review or reproduce

- Open [the Power BI project](powerbi/README.md) in Desktop and refresh. Its seven embedded tables work without the raw data. The [offline page](website/README.md) provides another way to explore the results.
- The [source guide](data/01%20-%20Data%20source%20and%20field%20guide.html) lists the annual publications and gaps. The original consolidated CSV contains name-bearing records and stays private. The public exports support review. Exact retraining requires the file specified in [the input manifest](data/manifest.json).
- With authorised access, place the original CSV in `data/`. Use Python 3.12.13 and [the reference packages](requirements.txt). Set `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS` and `MKL_NUM_THREADS` to 1 before starting Jupyter from this directory. Run all ten code cells. Six Python figures explore market trends, employer concentration, ranking validation, count errors, employer history and planning ranges, with business implications. In Colab, upload the unchanged file only if permitted.
- Compare the eight output hashes with [the execution record](docs/notebook-validation.json). See [methods and sources](docs/methods-and-sources.md) for calculation details, code references and AI disclosure.
