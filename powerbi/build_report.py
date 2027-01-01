"""Rebuild the two Desktop pages and their embedded forecast tables."""

import base64
import csv
import hashlib
import json
import uuid
from pathlib import Path

root = Path(__file__).resolve().parent
outputs = root.parent / "outputs"
r = root / "Permits.Report"
d = r / "definition"
s = root / "Permits.SemanticModel"
m = s / "definition"
URL = "https://developer.microsoft.com/json-schemas/fabric/"


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\r\n"
    )


def out(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\r\n")


def schema(name, version):
    return URL + "item/report/definition/" + name + "/" + version + "/schema.json"


def uid(name):
    return hashlib.sha256(name.encode()).hexdigest()[:20]


dump(
    root / "Permits.pbip",
    {
        "$schema": URL + "pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": "Permits.Report"}}],
        "settings": {"enableAutoRecovery": True},
    },
)
dump(
    s / "definition.pbism",
    {
        "$schema": URL + "item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2",
        "settings": {"qnaEnabled": False},
    },
)
dump(
    r / "definition.pbir",
    {
        "$schema": URL + "item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../Permits.SemanticModel"}},
    },
)
dump(d / "version.json", {"$schema": schema("versionMetadata", "1.0.0"), "version": "2.0.0"})
dump(d / "report.json", {"$schema": schema("report", "3.0.0"), "themeCollection": {}})
out(root / ".gitignore", ".pbi/\n**/.pbi/\n*.pbix\n")
for folder, kind in [(r, "Report"), (s, "SemanticModel")]:
    dump(
        folder / ".platform",
        {
            "$schema": URL + "gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": kind, "displayName": "Irish Employment Permits Forecast"},
            "config": {
                "version": "2.0",
                "logicalId": str(
                    uuid.uuid5(uuid.NAMESPACE_URL, "irish-employment-permits-forecast-" + kind)
                ),
            },
        },
    )
tables = {
    "employer_profiles": {
        "reliability_rank": "int64",
        "employer": "string",
        "company_key": "string",
        "ranking_score": "double",
        "permits_2023": "int64",
        "permits_2024": "int64",
        "permits_2025": "int64",
        "recent_total": "int64",
        "minimum_recent": "int64",
        "active_recent": "int64",
        "active_history": "int64",
        "gap": "int64",
        "continuity_evidence": "string",
        "estimate_2027": "double",
        "low_2027": "int64",
        "high_2027": "int64",
        "estimate_2028": "double",
        "low_2028": "int64",
        "high_2028": "int64",
    },
    "employer_history": {
        "company_key": "string",
        "year": "int64",
        "recorded_permits": "double",
        "period": "string",
        "estimate": "double",
        "lower": "double",
        "upper": "double",
    },
    "annual_market": {
        "year": "int64",
        "recorded_permits": "int64",
        "active_keys": "int64",
        "official_total": "int64",
        "unallocated_gap": "int64",
    },
    "ranking_validation": {
        "omit_2019": "boolean",
        "origin": "int64",
        "method": "string",
        "selected": "int64",
        "both_active": "int64",
        "quiet_year_median": "double",
        "quiet_year_total": "int64",
    },
    "count_validation": {"origin": "int64", "method": "string", "mae": "double", "n": "int64"},
    "interval_validation": {
        "horizon": "int64",
        "observed_coverage": "double",
        "n": "int64",
        "radius_from_earlier_origins": "double",
        "calibration_n_known_at_2022": "int64",
        "radius_all": "double",
        "observed_coverage_published": "double",
    },
    "numerical_sensitivity": {
        "origin": "int64",
        "primary_tol": "double",
        "tighter_tol": "double",
        "top50_overlap": "int64",
        "same_order": "boolean",
        "latest_annual_top50_overlap": "int64",
    },
}
measures = {
    "employer_profiles": {
        "2027 plan and range": 'IF(HASONEVALUE(employer_profiles[company_key]), FORMAT(SELECTEDVALUE(employer_profiles[estimate_2027]), "0.0") & " [" & FORMAT(SELECTEDVALUE(employer_profiles[low_2027]), "#,0") & "-" & FORMAT(SELECTEDVALUE(employer_profiles[high_2027]), "#,0") & "]")',
        "2028 plan and range": 'IF(HASONEVALUE(employer_profiles[company_key]), FORMAT(SELECTEDVALUE(employer_profiles[estimate_2028]), "0.0") & " [" & FORMAT(SELECTEDVALUE(employer_profiles[low_2028]), "#,0") & "-" & FORMAT(SELECTEDVALUE(employer_profiles[high_2028]), "#,0") & "]")',
    },
    "employer_history": {
        "Observed permits": "IF(HASONEVALUE(employer_profiles[company_key]), SUM(employer_history[recorded_permits]))",
        "Planning estimate": "IF(HASONEVALUE(employer_profiles[company_key]), SUM(employer_history[estimate]))",
    },
    "annual_market": {"Recorded permits": "SUM(annual_market[recorded_permits])"},
    "ranking_validation": {
        "Base successes": "CALCULATE(SUM(ranking_validation[both_active]), ranking_validation[omit_2019] = FALSE())",
        "Omit 2019 successes": "CALCULATE(SUM(ranking_validation[both_active]), ranking_validation[omit_2019] = TRUE())",
    },
}

type_m = {
    "int64": "Int64.Type",
    "double": "type number",
    "string": "type text",
    "boolean": "type logical",
}
out(m / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
out(
    m / "model.tmdl",
    "model Model\n\tculture: en-US\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-US\n\n"
    + "\n".join("ref table " + t for t in tables)
    + "\n",
)
# An empty folder parameter uses the original CSV bytes embedded in each table.
out(
    m / "expressions.tmdl",
    'expression OutputsFolder = "" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=false]\n\tlineageTag: '
    + str(uuid.uuid5(uuid.NAMESPACE_URL, "permits-outputs-folder"))
    + "\n",
)
for table, cols in tables.items():
    file = outputs / (table + ".csv")
    with file.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        assert next(reader) == list(cols), table
    data = base64.b64encode(file.read_bytes()).decode()
    lines = [f"table {table}", f"\tlineageTag: {uuid.uuid5(uuid.NAMESPACE_URL, table)}", ""]
    for col, typ in cols.items():
        lines.extend(
            [
                f"\tcolumn {col}",
                f"\t\tdataType: {typ}",
                f"\t\tsourceColumn: {col}",
                f"\t\tlineageTag: {uuid.uuid5(uuid.NAMESPACE_URL, table + '.' + col)}",
                "\t\tsummarizeBy: none",
            ]
        )
        if col in ("company_key", "ranking_score"):
            lines.append("\t\tisHidden")

        if typ == "double":
            lines.append(
                "\t\tformatString: "
                + (
                    "0.0%"
                    if col in ("observed_coverage", "observed_coverage_published")
                    else ("0.00" if col == "mae" else "0.0")
                )
            )
        lines.append("")
    for name, expr in measures.get(table, {}).items():
        lines.extend(
            [f"\tmeasure '{name}' = {expr}", ""]
            if name.endswith("plan and range")
            else [
                f"\tmeasure '{name}' = {expr}",
                (
                    "\t\tformatString: #,0.0"
                    if name == "Planning estimate"
                    else "\t\tformatString: #,0"
                ),
                "",
            ]
        )
    typed = ", ".join('{"' + col + '", ' + type_m[typ] + "}" for col, typ in cols.items())
    # Split the snapshot to keep individual TMDL lines short.
    chunks = [data[i : i + 1000] for i in range(0, len(data), 1000)]
    lines.extend(
        [
            f"\tpartition {table} = m",
            "\t\tmode: import",
            "\t\tsource =",
            "\t\t\t\tlet",
            "\t\t\t\t    Snapshot = Text.Combine({",
        ]
    )
    lines.extend(
        '\t\t\t\t        "' + chunk + '"' + ("," if i < len(chunks) - 1 else "")
        for i, chunk in enumerate(chunks)
    )
    # Preserve missing observations when converting CSV text to numbers.
    lines.extend(
        [
            "\t\t\t\t    }),",
            f'\t\t\t\t    Raw = if OutputsFolder = null or OutputsFolder = "" then Binary.FromText(Snapshot, BinaryEncoding.Base64) else File.Contents(OutputsFolder & "\\{table}.csv"),',
            f'\t\t\t\t    Csv = Csv.Document(Raw, [Delimiter=",", Columns={len(cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
            "\t\t\t\t    Headers = Table.PromoteHeaders(Csv, [PromoteAllScalars=true]),",
            '\t\t\t\t    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),',
            f'\t\t\t\t    Types = Table.TransformColumnTypes(Nulls, {{{typed}}}, "en-US")',
            "\t\t\t\tin",
            "\t\t\t\t    Types",
            "",
        ]
    )
    out(m / "tables" / f"{table}.tmdl", "\n".join(lines))
out(
    m / "relationships.tmdl",
    f"relationship {uuid.uuid5(uuid.NAMESPACE_URL, 'permits-forecast-history-relationship')}\n\tfromColumn: employer_history.company_key\n\ttoColumn: employer_profiles.company_key\n",
)


# PBIR pages
def col(t, c):
    return {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}


def measure(t, c):
    return {"Measure": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}


def projection(t, c, label=None, kind="c", active=False):
    v = {
        "field": measure(t, c) if kind == "m" else col(t, c),
        "queryRef": t + "." + c,
        "nativeQueryRef": label or c,
    }
    if label:
        v["displayName"] = label
    if active:
        v["active"] = True
    return v


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def page(tag, name):
    n = uid(tag)
    path = d / "pages" / n
    dump(
        path / "page.json",
        {
            "$schema": schema("page", "2.0.0"),
            "name": n,
            "displayName": name,
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
        },
    )
    return path, n


def visual(
    page, tag, kind, x, y, w, h, query=None, title=None, tbox=None, sort=None, direction="Ascending"
):
    n = uid(tag)
    obj = {"visualType": kind, "drillFilterOtherVisuals": True}
    if query:
        obj["query"] = {"queryState": {k: {"projections": v} for k, v in query.items()}}
        if sort:
            obj["query"]["sortDefinition"] = {
                "sort": [{"field": sort, "direction": direction}],
                "isDefaultSort": False,
            }
    if title:
        title_style = {
            "show": lit("true"),
            "text": lit("'" + title.replace("'", "''") + "'"),
            "fontSize": lit("14D"),
            "bold": lit("true"),
            "fontColor": {"solid": {"color": lit("'#13304B'")}},
        }
        obj["visualContainerObjects"] = {"title": [{"properties": title_style}]}
    if kind == "tableEx":
        # The same employer can be selected by several rules. A grand total would count it repeatedly.
        pt = "12D" if tag == "forecast_table" else "11D"
        obj["objects"] = {
            "total": [{"properties": {"totals": lit("false")}}],
            "columnHeaders": [
                {
                    "properties": {
                        "fontSize": lit(pt),
                        "bold": lit("true"),
                        "fontColor": {"solid": {"color": lit("'#13304B'")}},
                    }
                }
            ],
            "values": [{"properties": {"fontSize": lit(pt)}}],
            "grid": [{"properties": {"rowPadding": lit("1D")}}],
        }
    if kind == "lineChart":
        obj["objects"] = {
            axis: [{"properties": {"fontSize": lit("11D"), "showAxisTitle": lit("false")}}]
            for axis in ["categoryAxis", "valueAxis"]
        }
        obj["objects"]["legend"] = [{"properties": {"fontSize": lit("11D")}}]
    if tbox:
        val, size = tbox
        obj["objects"] = {
            "general": [
                {
                    "properties": {
                        "paragraphs": [
                            {
                                "textRuns": [
                                    {
                                        "value": val,
                                        "textStyle": {
                                            "fontSize": str(size) + "pt",
                                            "color": "#13304B",
                                            "fontWeight": "bold" if size > 16 else "normal",
                                        },
                                    }
                                ]
                            }
                        ]
                    }
                }
            ]
        }
    dump(
        page / "visuals" / n / "visual.json",
        {
            "$schema": schema("visualContainer", "2.7.0"),
            "name": n,
            "position": {
                "x": x,
                "y": y,
                "width": w,
                "height": h,
                "z": int(y * 10 + x),
                "tabOrder": int(y * 10 + x),
            },
            "visual": obj,
        },
    )


p1, id1 = page("forecast", "Top 50 forecast")
p2, id2 = page("validation", "Market and tests")
dump(
    d / "pages" / "pages.json",
    {"$schema": schema("pagesMetadata", "1.0.0"), "pageOrder": [id1, id2], "activePageName": id1},
)
P = projection
visual(
    p1,
    "forecast_title",
    "textbox",
    20,
    2,
    1240,
    59,
    tbox=("Which employers may record permits in both 2027 and 2028?", 21),
)
visual(
    p1,
    "forecast_summary",
    "textbox",
    20,
    61,
    1240,
    48,
    tbox=(
        "Select one row to see its history. Rank reflects continued permit activity across all permit types. It cannot predict hiring or sponsorship.",
        13,
    ),
)
visual(
    p1,
    "forecast_table",
    "tableEx",
    20,
    112,
    1240,
    325,
    {
        "Values": [
            P("employer_profiles", "reliability_rank", "Rank"),
            P("employer_profiles", "employer", "Employer"),
            P("employer_profiles", "permits_2023", "2023"),
            P("employer_profiles", "permits_2024", "2024"),
            P("employer_profiles", "permits_2025", "2025"),
            P("employer_profiles", "active_recent", "Active / 3"),
            P("employer_profiles", "2027 plan and range", "2027 [range]", "m"),
            P("employer_profiles", "2028 plan and range", "2028 [range]", "m"),
        ]
    },
    title="Top 50    |    Recorded permits and annual estimates [scenario range]",
    sort=col("employer_profiles", "reliability_rank"),
)
visual(
    p1,
    "history_chart",
    "lineChart",
    20,
    452,
    764,
    250,
    {
        "Category": [P("employer_history", "year", "Year", active=True)],
        "Y": [
            P("employer_history", "Observed permits", "Observed", "m"),
            P("employer_history", "Planning estimate", "Planning estimate", "m"),
        ],
    },
    title="Selected employer    |    Recorded permits and estimates",
    sort=col("employer_history", "year"),
)
visual(
    p1,
    "forecast_note",
    "textbox",
    801,
    452,
    454,
    254,
    tbox=(
        "Active / 3 counts years with permits in 2023–25. The mean over those three years gives both estimates. The chart skips 2026.\n\nBrackets show ranges based on past errors. Only 25 of 50 third-year counts fell inside the rounded test range. Avoid using it as a staffing target.",
        13,
    ),
)
visual(
    p2,
    "validation_title",
    "textbox",
    20,
    2,
    1240,
    59,
    tbox=("How well did the forecasts perform?", 21),
)
visual(
    p2,
    "validation_summary",
    "textbox",
    20,
    61,
    1240,
    66,
    tbox=(
        "Each rule selected 50 keys in 2018, 2020 and 2022. Logistic regression led the latest count by one case across 150 selections. Both identified 40 of 50 in the last test.",
        14,
    ),
)
visual(
    p2,
    "market_chart",
    "lineChart",
    20,
    132,
    574,
    246,
    {
        "Category": [P("annual_market", "year", "Year", active=True)],
        "Y": [P("annual_market", "Recorded permits", "Recorded permits", "m")],
    },
    title="Irish permits by year    |    August 2019 missing",
    sort=col("annual_market", "year"),
)
visual(
    p2,
    "ranking_methods",
    "tableEx",
    612,
    132,
    648,
    246,
    {
        "Values": [
            P("ranking_validation", "method", "Ranking rule"),
            P("ranking_validation", "Base successes", "Base / 150", "m"),
            P("ranking_validation", "Omit 2019 successes", "Omit 2019", "m"),
        ]
    },
    title="Selections with permits in both later years",
    sort=measure("ranking_validation", "Base successes"),
    direction="Descending",
)
visual(
    p2,
    "count_methods",
    "tableEx",
    20,
    385,
    574,
    214,
    {
        "Values": [
            P("count_validation", "origin", "Cutoff"),
            P("count_validation", "method", "Method"),
            P("count_validation", "mae", "Error"),
            P("count_validation", "n", "Cases"),
        ]
    },
    title="Mean absolute error in permits by cutoff",
    sort=col("count_validation", "origin"),
)
visual(
    p2,
    "interval_coverage",
    "tableEx",
    612,
    570,
    648,
    140,
    {
        "Values": [
            P("interval_validation", "horizon", "Years"),
            P("interval_validation", "observed_coverage", "Before rounding"),
            P("interval_validation", "observed_coverage_published", "Rounded"),
            P("interval_validation", "n", "Cases"),
        ]
    },
    title="Coverage at the 2022 cutoff",
    sort=col("interval_validation", "horizon"),
)
visual(
    p2,
    "numeric_check",
    "tableEx",
    612,
    385,
    648,
    180,
    {
        "Values": [
            P("numerical_sensitivity", "origin", "Cutoff"),
            P("numerical_sensitivity", "top50_overlap", "Tighter fit"),
            P("numerical_sensitivity", "same_order", "Same order?"),
            P("numerical_sensitivity", "latest_annual_top50_overlap", "Latest count"),
        ]
    },
    title="Shared keys out of 50 when the ranking changes",
    sort=col("numerical_sensitivity", "origin"),
)
visual(
    p2,
    "validation_note",
    "textbox",
    20,
    601,
    574,
    111,
    tbox=(
        "The three-year mean won only the 2022 test. That was enough to lower the average error across 300 forecasts from 86.78 to 67.83 permits.",
        13,
    ),
)
for path in d.rglob("*.json"):
    data = json.loads(path.read_text(encoding="utf-8"))
    if path.name == "visual.json":
        pos = data["position"]
        assert 0 <= pos["x"] and pos["x"] + pos["width"] <= 1280
        assert 0 <= pos["y"] and pos["y"] + pos["height"] <= 720
        q = data["visual"].get("query", {}).get("queryState", {})
        for role in q.values():
            for proj in role["projections"]:
                for kind, field in proj["field"].items():
                    table = field["Expression"]["SourceRef"]["Entity"]
                    c = field["Property"]
                    assert c in (measures[table] if kind == "Measure" else tables[table]), (
                        table,
                        c,
                    )
files = {t: hashlib.sha256((outputs / (t + ".csv")).read_bytes()).hexdigest() for t in tables}


def load(t):
    with (outputs / (t + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


profiles = load("employer_profiles")
history = load("employer_history")
rankings = load("ranking_validation")
intervals = load("interval_validation")
numerical = load("numerical_sensitivity")
market = load("annual_market")
assert len(profiles) == 50 and len({r["company_key"] for r in profiles}) == 50
assert sorted(int(r["reliability_rank"]) for r in profiles) == list(range(1, 51))
assert len(history) == 950 and {r["company_key"] for r in history} == {
    r["company_key"] for r in profiles
}
assert len({(r["company_key"], r["year"]) for r in history}) == 950 and len(market) == 17
for r in profiles:
    for y in (2027, 2028):
        assert float(r[f"low_{y}"]) <= float(r[f"estimate_{y}"]) <= float(r[f"high_{y}"])
assert len(rankings) == 42
assert [float(x["observed_coverage"]) for x in intervals] == [0.8, 0.48]
assert [float(x["observed_coverage_published"]) for x in intervals] == [0.82, 0.5]
assert [int(x["top50_overlap"]) for x in numerical] == [50, 50, 49, 48]
for method, expected in [
    ("Recent totals", 121),
    ("Latest annual count", 125),
    ("Logistic regression", 126),
]:
    assert (
        sum(
            int(x["both_active"])
            for x in rankings
            if x["method"] == method and x["omit_2019"].lower() == "false"
        )
        == expected
    )
assert (
    sum(
        int(x["both_active"])
        for x in rankings
        if x["method"] == "Recent totals" and x["omit_2019"].lower() == "true"
    )
    == 120
)
# Decode the generated partitions to check that Desktop will read the same CSV bytes.
for table, digest in files.items():
    text = (m / "tables" / f"{table}.tmdl").read_text(encoding="utf-8")
    snapshot = text.split("Snapshot = Text.Combine({", 1)[1].split("}),", 1)[0]
    chunks = json.loads("[" + snapshot + "]")
    assert hashlib.sha256(base64.b64decode("".join(chunks), validate=True)).hexdigest() == digest
dump(
    root / "validation.json",
    {
        "checks": "Generated source and embedded CSVs. See README for the separate Desktop test.",
        "rows": {t: len(load(t)) for t in tables},
        "verified": {
            "unique_profile_keys": True,
            "complete_history_keys": True,
            "planning_bounds": True,
            "projection_bindings": True,
            "embedded_csv_sha256": files,
        },
    },
)
print("Built two pages and verified seven embedded CSV files.")
