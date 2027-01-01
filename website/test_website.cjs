const assert = require("node:assert/strict"),
  fs = require("node:fs"),
  path = require("node:path"),
  os = require("node:os");
const { pathToFileURL } = require("node:url");
const { chromium } = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const shots = process.env.PERMITS_QA_DIR || fs.mkdtempSync(path.join(os.tmpdir(), "permit-forecast-qa-"));
fs.mkdirSync(shots, { recursive: true });
(async () => {
  const options = { headless: true, args: ["--disable-gpu", "--disable-dev-shm-usage"] };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  const results = [];
  try {
    for (const [w, h] of [
      [1440, 1000],
      [768, 1024],
      [390, 844],
    ]) {
      const context = await browser.newContext({ viewport: { width: w, height: h }, acceptDownloads: true });
      const page = await context.newPage();
      const errors = [],
        network = [];
      page.on("pageerror", (e) => errors.push(String(e)));
      page.on("console", (m) => {
        if (m.type() === "error") errors.push(m.text());
      });
      page.on("request", (r) => {
        if (/^https?:/.test(r.url())) network.push(r.url());
      });
      await context.route(/^https?:\/\//, (r) => r.abort());
      await page.goto(pathToFileURL(path.join(__dirname, "index.html")).href, { waitUntil: "load" });
      assert.ok(await page.locator("#access-screen").isVisible());
      assert.ok(await page.locator("#research-content").isHidden());
      assert.equal(await page.locator("#access-screen input").count(), 1);
      assert.match(
        await page.locator("#guestbook-link").getAttribute("href"),
        /^https:\/\/docs.google.com\/forms\/d\/e\/.*\/viewform$/,
      );
      await page.screenshot({ path: path.join(shots, "gate-" + w + ".png") });
      await page.locator("#access-phrase").fill("wrong");
      await page.locator("#access-form button").click();
      assert.ok(await page.locator("#research-content").isHidden());
      assert.match(await page.locator("#gate-error").innerText(), /does not match/);
      await page.locator("#access-phrase").fill("BI&A");
      await page.locator("#access-phrase").press("Enter");
      assert.ok(await page.locator("#research-content").isVisible());
      assert.ok(await page.locator("#access-screen").isHidden());
      assert.deepEqual(await page.evaluate(() => Object.keys(sessionStorage)), ["permit-research-open"]);
      const payload = await page.locator("#research-data").textContent();
      const D = JSON.parse(payload);
      assert.deepEqual(Object.keys(D).sort(), [
        "annual",
        "calibration",
        "count",
        "history",
        "interval",
        "manifest",
        "numerical",
        "profiles",
        "ranking",
      ]);
      assert.equal(D.profiles.length, 50);
      assert.equal(D.history.length, 950);
      assert.equal(D.manifest.length, 8);
      assert.ok(
        D.profiles.every(
          (x) => Object.keys(x).length === 19 && !Object.keys(x).some((k) => /role|career|skill/.test(k)),
        ),
      );
      assert.equal(await page.locator("#employer-rows tr").count(), 50);
      assert.equal(await page.locator("#ranking-bars .bar-row").count(), 7);
      assert.match(await page.locator("#metrics").innerText(), /126\/150/);
      assert.match(await page.locator("#rank-sensitivity").innerText(), /120\/150/);
      assert.match(await page.locator("#rank-sensitivity").innerText(), /125\/150/);
      const coverage = await page.locator("#coverage-cards").innerText();
      assert.match(coverage, /80%[\s\S]*Rounded: 82%/);
      assert.match(coverage, /48%[\s\S]*Rounded: 50%/);
      assert.equal(await page.locator("#annual-chart button").count(), 17);
      assert.match(await page.locator("#annual-detail").innerText(), /2025/);
      await page.locator("#annual-chart button").nth(10).click();
      assert.match(await page.locator("#annual-detail").innerText(), /2019/);
      assert.equal(
        await page.locator("#repo-link a").getAttribute("href"),
        "https://github.com/NelsonBaroi/irish-employment-permits-forecast",
      );
      assert.deepEqual(
        await page.locator("#research-content main .section").evaluateAll((els) => els.map((x) => x.id)),
        ["data", "method", "findings", "sources", "employers"],
      );
      assert.equal(
        await page.locator("#careers,#skills,#source-list,#role-grid,#tool-bars,#concept-bars").count(),
        0,
      );
      assert.equal(
        await page
          .locator("a[href*='linkedin.com/jobs'],a[href*='myworkdayjobs'],a[href*='amazon.jobs']")
          .count(),
        0,
      );
      const overflow = await page.evaluate(() => ({
        viewport: document.documentElement.clientWidth,
        body: document.documentElement.scrollWidth,
        rangeContent: document.getElementById("range-chart").scrollWidth,
        rangeWidth: document.getElementById("range-chart").clientWidth,
      }));
      assert.ok(overflow.body <= overflow.viewport + 1, JSON.stringify(overflow));
      assert.ok(overflow.rangeContent <= overflow.rangeWidth + 1, JSON.stringify(overflow));
      await page.locator("#data").scrollIntoViewIfNeeded();
      await page.screenshot({ path: path.join(shots, "data-" + w + ".png") });
      await page.locator("#employers").scrollIntoViewIfNeeded();
      await page.locator("#chart-year").selectOption("2028");
      assert.match(await page.locator("#range-subtitle").innerText(), /2028/);
      await page.locator("#activity").selectOption("3");
      const positive = D.profiles.filter((x) => +x.active_recent === 3).length;
      assert.equal(await page.locator("#employer-rows tr").count(), positive);
      await page.locator("#reset").click();
      await page.locator("#sort").selectOption("est");
      await page.locator("#search").fill("Google");
      assert.match(await page.locator("#table-count").innerText(), /^1 of 50/);
      await page.locator("#employer-rows .employer-link").first().click();
      assert.ok(await page.locator("#employer-dialog").evaluate((d) => d.open));
      assert.match(await page.locator("#dialog-title").innerText(), /Google/);
      assert.equal(await page.locator("#dialog-body .bar-row").count(), 17);
      assert.equal(await page.locator("#dialog-body a").count(), 0);
      await page.keyboard.press("Escape");
      assert.ok(!(await page.locator("#employer-dialog").evaluate((d) => d.open)));
      const downloadPromise = page.waitForEvent("download");
      await page.locator("#download").click();
      const dl = await downloadPromise;
      const csv = fs.readFileSync(await dl.path(), "utf8").trim();
      assert.equal(csv.split(/\r?\n/).length, 2);
      assert.ok(!/role_examples|career_fit|skill/.test(csv));
      await page.locator("#reset").click();
      assert.match(await page.locator("#table-count").innerText(), /^50 of 50/);
      await page.locator("#employers").scrollIntoViewIfNeeded();
      await page.screenshot({ path: path.join(shots, "employers-" + w + ".png") });
      assert.deepEqual(network, []);
      assert.deepEqual(errors, []);
      results.push({
        viewport: [w, h],
        status: "passed",
        records: 50,
        historyRows: 950,
        forecastOnlyPayload: true,
        correctGate: true,
        optionalGuestbook: true,
        forecastFilters: true,
        noPostForecastResults: true,
        networkRequests: 0,
        errors: 0,
        overflow,
      });
      await context.close();
    }
  } finally {
    await browser.close();
  }
  const report = { status: "passed", checked: "local headless Chromium; generated file:// page", results };
  fs.writeFileSync(path.join(__dirname, "validation.json"), JSON.stringify(report, null, 2) + "\n", "utf8");
  console.log(JSON.stringify(report, null, 2));
  console.log("Screenshots: " + shots);
})().catch((err) => {
  console.error(err);
  process.exitCode = 1;
});
