# Irish Employment Permits — Forecast Edition website

**Status: local review candidate, not published by this generator.** The standalone `index.html` includes the 2009–2025 permit data reconciliation, ranking/count model methods and backtests, numerical sensitivity, 2027–2028 Top 50 point estimates and scenario ranges, and derived histories of the selected employer keys. The study ends at the Top 50. Future job-market research is described in prose only.

Run `python website/build_website.py` from the Forecast Edition project. The generator accepts exactly eight forecast output CSV schemas, including the 19-column employer profile and ranked employer history. Its manifest verifies row counts and SHA-256 of each input. No raw employer workbook, career/role/skill outputs, job-posting links, or private data are embedded. The generator writes only `index.html` and `source_manifest.json`.

`index.html` is the only deployable page. It works offline, without libraries, external requests or service credentials. The access phrase BI&A is deliberately a bypassable client-side entry prompt, not confidential authentication. Only the session unlock flag is stored. The verified Google Forms respondent URL is optional and opens separately. No name or email is captured or submitted by the page. The form's private editor and responses are not embedded.

Research repository: https://github.com/NelsonBaroi/irish-employment-permits-forecast

The existing portfolio apex uses GitHub Pages at https://nbaroi.com/ and the proposed literal research subdomain is https://permits.nbaroi.com/. Deploy only the reviewed standalone page to the existing research-site repository, keeping the portfolio apex and unrelated DNS unchanged. Use the unapplied link patch only if needed. No deployment occurs during generation or testing.

Browser acceptance: `node website/test_website.cjs` with local Playwright and Chromium (set PLAYWRIGHT_MODULE, CHROME_PATH and PERMITS_QA_DIR if needed). Verify gate, optional guestbook link, annual charts, forecast table, history drill-through, filtered CSV, all 50 employer records, no embedded post-forecast result data, and no remote requests at desktop, tablet and mobile widths. See `validation.json` for current run.
