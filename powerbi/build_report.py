"""Rebuild the three analytical pages and their embedded forecast tables."""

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
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\r\n")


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
                "logicalId": str(uuid.uuid5(uuid.NAMESPACE_URL, "irish-employment-permits-forecast-" + kind)),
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
MARKET, RANKING, COUNTS, COVERAGE, PROFILES, HISTORY = (
    "annual_market",
    "ranking_validation",
    "count_validation",
    "interval_validation",
    "employer_profiles",
    "employer_history",
)
# Short axis labels retain a one-to-one mapping to the notebook's seven rules.
short_names = {
    "Logistic regression": "Logistic regression",
    "Latest annual count": "Latest annual count",
    "Recent totals": "Three-year total",
    "Recent continuity then volume": "Active years first",
    "Logistic with minimum 2 active recent years": "Logistic · 2+ years",
    "Logistic with all recent years active": "Logistic · 3 years",
    "Consistent volume": "Three-year minimum",
}
rule_label = (
    "SWITCH(ranking_validation[method], "
    + ", ".join(f'"{key}", "{value}"' for key, value in short_names.items())
    + ")"
)


# A row selection restricts the profile table. Otherwise show the highest rank in the filtered list.
def focus(field):
    return f"VAR k = MIN(employer_profiles[reliability_rank]) RETURN CALCULATE(SELECTEDVALUE({field}), employer_profiles[reliability_rank] = k)"


def for_method(method):
    return f'CALCULATE(SELECTEDVALUE(count_validation[mae]), count_validation[method]="{method}")'


measures = {
    MARKET: {
        "Recorded permits": ("SUM(annual_market[recorded_permits])", "#,0"),
        "Active keys": ("SELECTEDVALUE(annual_market[active_keys])", "#,0"),
    },
    RANKING: {
        "Successes": (
            "IF(HASONEVALUE(ranking_validation[method]), CALCULATE(SUM(ranking_validation[both_active]), ranking_validation[omit_2019] = FALSE()))",
            "0",
        )
    },
    COUNTS: {
        "Three-year mean": (for_method("Three-year mean"), "0.00"),
        "Latest count": (for_method("Latest year"), "0.00"),
    },
    COVERAGE: {
        "Before rounding": ("SELECTEDVALUE(interval_validation[observed_coverage])", "0%"),
        "After rounding": ("SELECTEDVALUE(interval_validation[observed_coverage_published])", "0%"),
    },
    PROFILES: {
        "Employer in focus": (focus("employer_profiles[employer]"), None),
        "Range labels": (
            'VAR k = MIN(employer_profiles[reliability_rank]) RETURN CONCATENATEX(FILTER(employer_profiles, employer_profiles[reliability_rank] = k), "Mean   " & FORMAT(employer_profiles[estimate_2027],"0.0") & "          2027    " & employer_profiles[low_2027] & " – " & employer_profiles[high_2027] & "            2028     " & employer_profiles[low_2028] & " – " & employer_profiles[high_2028])',
            None,
        ),
    },
    HISTORY: {
        "Observed permits": (focus("employer_history[recorded_permits]"), "#,0"),
        "Lower bound": (focus("employer_history[lower]"), "#,0"),
        "Point estimate": (focus("employer_history[estimate]"), "#,0.0"),
        "Upper bound": (focus("employer_history[upper]"), "#,0"),
        "Below estimate": ("IF(NOT ISBLANK([Point estimate]), [Point estimate] - [Lower bound])", "#,0.0"),
        "Above estimate": ("IF(NOT ISBLANK([Point estimate]), [Upper bound] - [Point estimate])", "#,0.0"),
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
    for name, (expression, fmt) in measures.get(table, {}).items():
        lines.append(f"\tmeasure '{name}' = {expression}")
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        lines.append("")
    if table == RANKING:
        lines.extend(["\tcolumn 'Rule' = " + rule_label, "\t\tdataType: string", "\t\tsummarizeBy: none", ""])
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


# Native Power BI visuals. The declaration order is also the keyboard reading order.
cashmere, espresso, blue, ink, paper = "#DFD3C3", "#3B261C", "#6495ED", "#111111", "#FCFAF6"
locations = {}


def lit(v):
    if isinstance(v, str):
        v = "'" + v.replace("'", "''") + "'"
    elif isinstance(v, bool):
        v = str(v).lower()
    else:
        v = str(v) + "D"
    return {"expr": {"Literal": {"Value": v}}}


def fill(colour):
    return {"solid": {"color": lit(colour)}}


def props(**kwargs):
    return [{"properties": {k: (v if isinstance(v, dict) else lit(v)) for k, v in kwargs.items()}}]


def field(t, key):
    kind = "Measure" if key in measures.get(t, {}) else "Column"
    return {kind: {"Expression": {"SourceRef": {"Entity": t}}, "Property": key}}


def bind(t, key, label=None, axis=False):
    ref = {"field": field(t, key), "queryRef": t + "." + key, "nativeQueryRef": label or key}
    if label:
        ref["displayName"] = label
    if axis:
        ref["active"] = True
    return ref


def visual(page, tag, kind, box, query=None, title=None, objects=None, sort=None, bg=None):
    x, y, width, height = box
    order = len(locations[page])
    for left, top, w, h in locations[page]:
        assert x + width <= left or left + w <= x or y + height <= top or top + h <= y, tag
    locations[page].append(box)
    name = uid(tag)
    obj = {"visualType": kind, "drillFilterOtherVisuals": True}
    container = {}
    if kind not in {"textbox", "card"}:
        bg = paper
    if bg:
        container["background"] = props(show=True, color=fill(bg), transparency=0)
    if title:
        container["title"] = props(show=True, text=title, fontSize=14, bold=True, fontColor=fill(ink))
    if kind == "barChart":
        container["visualTooltip"] = props(show=False)
    if container:
        obj["visualContainerObjects"] = container
    if objects:
        obj["objects"] = objects
    if query:
        obj["query"] = {"queryState": {k: {"projections": v} for k, v in query.items()}}
        if sort:
            obj["query"]["sortDefinition"] = {
                "sort": [{"field": sort[0], "direction": sort[1]}],
                "isDefaultSort": False,
            }
    dump(
        d / "pages" / page / "visuals" / name / "visual.json",
        {
            "$schema": schema("visualContainer", "2.7.0"),
            "name": name,
            "position": {"x": x, "y": y, "width": width, "height": height, "z": order, "tabOrder": order},
            "visual": obj,
        },
    )


def text(page, tag, box, items, bg=None):
    paragraphs = [
        {
            "textRuns": [
                {
                    "value": value,
                    "textStyle": {
                        "fontFamily": "Segoe UI",
                        "fontSize": f"{size}pt",
                        "fontWeight": "bold" if bold else "normal",
                        "color": color,
                    },
                }
            ]
        }
        for value, size, color, bold in items
    ]
    visual(
        page, tag, "textbox", box, bg=bg, objects={"general": [{"properties": {"paragraphs": paragraphs}}]}
    )


def note(page, tag, box, value, size=13, color=ink, bg=None):
    text(page, tag, box, [(value, size, color, False)], bg)


def page(tag, name, heading, subtitle):
    key = uid(tag)
    locations[key] = []
    # A highlight leaves the previous employer's bar underneath the new interval.
    interactions = []
    if tag == "forecast":
        interactions = [
            {"source": uid("forecast_table"), "target": uid(v), "type": "DataFilter"}
            for v in ("history_chart", "ranges", "focus", "endpoints")
        ]
    # Selecting one year should not erase the other years or the separate forecast window.
    for a, b in {"market": [("permits", "employers")], "forecast": [("history_chart", "ranges")]}.get(
        tag, []
    ):
        interactions.extend(
            {"source": uid(src), "target": uid(dst), "type": "NoFilter"} for src, dst in [(a, b), (b, a)]
        )
    dump(
        d / "pages" / key / "page.json",
        {
            "$schema": schema("page", "2.0.0"),
            "name": key,
            "displayName": name,
            "displayOption": "FitToPage",
            "visualInteractions": interactions,
            "objects": {"background": props(color=fill(cashmere), transparency=0)},
            "height": 720,
            "width": 1280,
        },
    )
    text(
        key,
        tag + "_title",
        (0, 0, 1280, 65),
        [(f"  {len(locations):02}    {heading}", 23, paper, True)],
        espresso,
    )
    note(key, tag + "_summary", (22, 70, 1236, 50), subtitle, 14, ink)
    return key


def chart(pg, tag, kind, box, title, t, axis, series, colors, ceiling=None, precision=None, descending=False):
    values = [bind(t, k) for k in series]
    query = {"Category": [bind(t, axis, axis.capitalize(), True)], "Y": values}
    y = {"fontSize": 11, "showAxisTitle": False, "start": 0, "labelColor": fill(ink)}
    if ceiling:
        y["end"] = ceiling
    obj = {
        "valueAxis": props(**y),
        "categoryAxis": props(
            maximumSize=40,
            fontSize=11,
            showAxisTitle=False,
            axisType="Categorical" if kind != "lineChart" else "Continuous",
            labelColor=fill(ink),
        ),
        "legend": props(
            show=len(series) > 1 and kind != "barChart", position="Top", fontSize=11, labelColor=fill(ink)
        ),
        "dataPoint": [
            {"properties": {"fill": fill(color)}, "selector": {"metadata": v["queryRef"]}}
            for v, color in zip(values, colors, strict=True)
        ],
    }
    if len(series) == 1:
        obj["dataPoint"] += props(defaultColor=fill(colors[0]))
    if precision is not None:
        obj["labels"] = props(
            show=True,
            fontSize=11,
            labelDisplayUnits=1,
            labelPrecision=precision,
            labelPosition="OutsideEnd",
            color=fill(ink),
        )
    if kind == "lineChart":
        obj["lineStyles"] = props(strokeWidth=3, showMarker=True, markerSize=6)
    sort = (field(t, series[0]), "Descending") if descending else (field(t, axis), "Ascending")
    visual(pg, tag, kind, box, query, title, obj, sort)


def card(pg, tag, box, key, size, bg=None):
    visual(
        pg,
        tag,
        "card",
        box,
        {"Values": [bind(PROFILES, key)]},
        objects={
            "categoryLabels": props(show=False),
            "labels": props(fontSize=size, color=fill(ink), labelDisplayUnits=1),
        },
        bg=bg,
    )


market_page = page(
    "market",
    "Market overview",
    "Irish employment permits fell in 2025",
    "Active employer keys rose as permit volumes fell. A key groups matching names and can differ from a legal entity.",
)
for i, (label, value, detail) in enumerate(
    [
        ("2025   /   RECORDED PERMITS", "31,044", "Down 21.2% from 39,390 in 2024"),
        ("2025   /   ACTIVE EMPLOYER KEYS", "8,330", "Up 3.4% from 8,057 in 2024"),
        ("2025   /   FORECAST TOP 50 SHARE", "16.7%", "5,184 of 31,044 permits in 2025"),
    ]
):
    text(
        market_page,
        "metric" + str(i),
        (24 + i * 415, 122, 399, 123),
        [(label, 12, espresso, True), (value, 26, ink, True), (detail, 12, ink, False)],
        paper,
    )
chart(
    market_page,
    "permits",
    "clusteredColumnChart",
    (24, 267, 605, 326),
    "Recorded permits by year",
    MARKET,
    "year",
    ["Recorded permits"],
    [espresso],
    44000,
)
chart(
    market_page,
    "employers",
    "lineChart",
    (650, 267, 606, 326),
    "Employer keys with at least one permit",
    MARKET,
    "year",
    ["Active keys"],
    [blue],
    9500,
)
text(
    market_page,
    "quality",
    (24, 612, 605, 95),
    [
        ("2019 is incomplete", 13, espresso, True),
        (
            "August is missing from the company listing. The extract records 14,858 permits against 16,383 officially.",
            12,
            ink,
            False,
        ),
    ],
)
text(
    market_page,
    "context",
    (650, 612, 606, 95),
    [
        ("Why the share matters", 13, espresso, True),
        (
            "Most permits fall outside the forecast list. Provide rights information through community groups as well.",
            12,
            ink,
            False,
        ),
    ],
)

tests = page(
    "validation",
    "Model evaluation",
    "Logistic regression led by one case in 150",
    "Each rule selected 50 keys at three cutoffs. A success means permits in both later years, two and three years ahead.",
)
chart(
    tests,
    "ranking_methods",
    "clusteredBarChart",
    (24, 126, 610, 358),
    "Selections active in both years  /  150",
    RANKING,
    "Rule",
    ["Successes"],
    [espresso],
    150,
    0,
    True,
)
text(
    tests,
    "numeric_check",
    (24, 502, 610, 89),
    [
        ("Almost tied, different shortlists", 14, espresso, True),
        (
            "The two leading rules share 35 of 50 keys on the current lists. The 150 past logistic selections cover 85 distinct keys.",
            12,
            ink,
            False,
        ),
    ],
    paper,
)
note(
    tests,
    "validation_note",
    (24, 610, 610, 93),
    "Omitting 2019 left the leading totals unchanged. These tests helped choose the rule. Check it again on new data.",
    12,
    ink,
)
chart(
    tests,
    "count_methods",
    "clusteredColumnChart",
    (645, 126, 611, 203),
    "Mean absolute error by cutoff  /  permits",
    COUNTS,
    "origin",
    ["Three-year mean", "Latest count"],
    [espresso, blue],
    170,
    2,
)
# Keep the original visual ID when rebuilding an existing checkout.
note(
    tests,
    "market_chart",
    (645, 337, 611, 82),
    "The mean won only at the 2022 cutoff. Pooled error (300 cases) was 67.83 permits for the mean and 86.78 for the latest count.",
    13,
    ink,
    paper,
)
chart(
    tests,
    "interval_coverage",
    "clusteredColumnChart",
    (645, 431, 611, 191),
    "Range coverage by years ahead  /  2022 cutoff",
    COVERAGE,
    "horizon",
    ["Before rounding", "After rounding"],
    [espresso, blue],
    1,
    0,
)
note(
    tests,
    "weak",
    (645, 634, 611, 82),
    "Rounding added one case in 50 at each horizon. Half the third-year counts still fell outside the range.",
    12,
    espresso,
)

top = page(
    "forecast",
    "Top 50 forecasts",
    "Employer history and planning ranges for 2027–28",
    "Select a row to update both charts. Click a heading to sort. By default the charts show the highest rank in the filtered list.",
)
visual(
    top,
    "filter",
    "slicer",
    (24, 125, 583, 85),
    {"Values": [bind(PROFILES, "employer", "Find an employer", True)]},
    objects={
        "data": props(mode="Dropdown"),
        "selection": props(singleSelect=False, selectAllCheckboxEnabled=False),
        "header": props(show=True, textSize=12, fontColor=fill(ink)),
    },
)
visual(
    top,
    "forecast_table",
    "tableEx",
    (24, 220, 590, 412),
    {
        "Values": [
            bind(PROFILES, key, label)
            for key, label in [
                ("reliability_rank", "Rank"),
                ("employer", "Employer"),
                ("permits_2023", "2023"),
                ("permits_2024", "2024"),
                ("permits_2025", "2025"),
                ("estimate_2027", "Mean"),
            ]
        ]
    },
    "Annual permits and 2023–25 mean",
    {
        "total": props(totals=False),
        "columnHeaders": props(fontSize=11, bold=True, fontColor=fill(ink)),
        "values": props(fontSize=11),
        "grid": props(rowPadding=3, outlineColor=fill(espresso)),
    },
    (field(PROFILES, "reliability_rank"), "Ascending"),
)
note(
    top,
    "forecast_note",
    (24, 645, 590, 65),
    "Rank reflects evidence of continued permit activity. It cannot establish hiring or sponsorship chances.",
    12,
    ink,
)
card(top, "focus", (634, 125, 622, 63), "Employer in focus", 17, paper)
chart(
    top,
    "history_chart",
    "lineChart",
    (634, 197, 622, 198),
    "Recorded permits  /  2009–2025",
    HISTORY,
    "year",
    ["Observed permits"],
    [espresso],
)
chart(
    top,
    "ranges",
    "barChart",
    (634, 402, 622, 168),
    "Planning ranges from past errors  /  permits",
    HISTORY,
    "year",
    ["Lower bound", "Below estimate", "Above estimate"],
    [paper, espresso, blue],
)
card(top, "endpoints", (634, 571, 622, 49), "Range labels", 14)
note(
    top,
    "explain",
    (634, 625, 622, 83),
    "Bars span each range and change colour at the mean. August 2019 is missing. There is no 2026 forecast.",
    12,
    ink,
    paper,
)
dump(
    d / "pages" / "pages.json",
    {
        "$schema": schema("pagesMetadata", "1.0.0"),
        "pageOrder": list(locations),
        "activePageName": market_page,
    },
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
                    assert (table, c) == (RANKING, "Rule") or c in (
                        measures[table] if kind == "Measure" else tables[table]
                    ), (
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
assert len(history) == 950 and {r["company_key"] for r in history} == {r["company_key"] for r in profiles}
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
counts = load("count_validation")
for label, values in [("Three-year mean", [42.87, 88.01, 72.62]), ("Latest year", [42.22, 80.65, 137.47])]:
    assert [float(x["mae"]) for x in counts if x["method"] == label and int(x["n"]) == 100] == values
assert sum(int(x["permits_2025"]) for x in profiles) == 5184
assert [(int(x["recorded_permits"]), int(x["active_keys"])) for x in market[-2:]] == [
    (39390, 8057),
    (31044, 8330),
]
assert {int(x["year"]) for x in history} == set(range(2009, 2026)) | {2027, 2028}
assert {x["method"] for x in rankings} == set(short_names)
assert len(list(d.rglob("visual.json"))) == sum(map(len, locations.values()))
# Decode the generated partitions to check that Desktop will read the same CSV bytes.
for table, digest in files.items():
    text = (m / "tables" / f"{table}.tmdl").read_text(encoding="utf-8")
    snapshot = text.split("Snapshot = Text.Combine({", 1)[1].split("}),", 1)[0]
    chunks = json.loads("[" + snapshot + "]")
    assert hashlib.sha256(base64.b64decode("".join(chunks), validate=True)).hexdigest() == digest
dump(
    root / "validation.json",
    {
        "checks": "Generated layout, measure bindings and embedded CSVs. Desktop checks are in README.md.",
        "pages": {page: len(items) for page, items in locations.items()},
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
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
print("Built three pages and verified seven embedded CSV files.")
