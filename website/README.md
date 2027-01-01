# Offline forecast page

Open `index.html` locally and enter **BI&A**. The prompt runs in the browser and offers no confidentiality. The optional guestbook opens separately. The interactive page uses the eight derived CSV tables. It contains no raw source file or vacancy dataset.

Run `python website/build_website.py` from the project root to rebuild the page and [input manifest](source_manifest.json). The script checks the column names and embeds the data in `template.html`. It does not publish the page.

Run `node website/test_website.cjs` with Playwright and Chromium for the [local browser checks](validation.json). Set PLAYWRIGHT_MODULE, CHROME_PATH or PERMITS_QA_DIR if needed. The test checks the entry prompt, filters, company histories and CSV export at desktop, tablet and phone widths. It blocks remote requests and never submits the guestbook.
