"""Build the offline page from the eight verified forecast tables."""

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
FILES = {
    "profiles": (
        "outputs/employer_profiles.csv",
        (
            "reliability_rank",
            "employer",
            "company_key",
            "ranking_score",
            "permits_2023",
            "permits_2024",
            "permits_2025",
            "recent_total",
            "minimum_recent",
            "active_recent",
            "active_history",
            "gap",
            "continuity_evidence",
            "estimate_2027",
            "low_2027",
            "high_2027",
            "estimate_2028",
            "low_2028",
            "high_2028",
        ),
    ),
    "ranking": (
        "outputs/ranking_validation.csv",
        (
            "omit_2019",
            "origin",
            "method",
            "selected",
            "both_active",
            "quiet_year_median",
            "quiet_year_total",
        ),
    ),
    "interval": (
        "outputs/interval_validation.csv",
        (
            "horizon",
            "observed_coverage",
            "n",
            "radius_from_earlier_origins",
            "calibration_n_known_at_2022",
            "radius_all",
            "observed_coverage_published",
        ),
    ),
    "count": ("outputs/count_validation.csv", ("origin", "method", "mae", "n")),
    "annual": (
        "outputs/annual_market.csv",
        ("year", "recorded_permits", "active_keys", "official_total", "unallocated_gap"),
    ),
    "numerical": (
        "outputs/numerical_sensitivity.csv",
        (
            "origin",
            "primary_tol",
            "tighter_tol",
            "top50_overlap",
            "same_order",
            "latest_annual_top50_overlap",
        ),
    ),
    "calibration": (
        "outputs/model_calibration.csv",
        ("origin", "omit_2019", "historical_prevalence", "mean_model_score", "brier"),
    ),
    "history": (
        "outputs/employer_history.csv",
        ("company_key", "year", "recorded_permits", "period", "estimate", "lower", "upper"),
    ),
}
D = {}
manifest = []
for name, (rel, cols) in FILES.items():
    path = PROJECT / rel
    raw = path.read_bytes()
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        assert tuple(reader.fieldnames) == cols, (rel, reader.fieldnames)
        rows = [{k: x[k] for k in cols} for x in reader]
    D[name] = rows
    manifest.append(dict(path=rel, rows=len(rows), sha256=hashlib.sha256(raw).hexdigest()))
profile = D["profiles"]
keys = {x["company_key"] for x in profile}
assert len(keys) == 50 and sorted(int(x["reliability_rank"]) for x in profile) == list(range(1, 51))
assert {x["company_key"] for x in D["history"]} == keys
assert len(D["ranking"]) == 42 and len(D["history"]) == 950
assert len(D["annual"]) == 17 and len(D["interval"]) == 2
for x in profile:
    for y in (2027, 2028):
        assert 0 <= float(x[f"low_{y}"]) <= float(x[f"estimate_{y}"]) <= float(x[f"high_{y}"])
D["manifest"] = manifest
data = (
    json.dumps(D, ensure_ascii=False, separators=(",", ":"))
    .replace("<", "\\u003c")
    .replace(">", "\\u003e")
    .replace("&", "\\u0026")
)
t = (HERE / "template.html").read_text(encoding="utf-8")
assert t.count("__RESEARCH_DATA__") == 1 and "__REPO_URL__" not in t
page = t.replace("__RESEARCH_DATA__", data)
assert (
    "role_examples" not in page and "career_shortlist" not in page and "role_evidence" not in page
)
(HERE / "index.html").write_text(page, encoding="utf-8", newline="\r\n")
(HERE / "source_manifest.json").write_text(
    json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\r\n"
)
print(
    "Generated forecast-only page",
    len(page.encode("utf-8")),
    "bytes",
    {k: len(v) for k, v in D.items()},
)
