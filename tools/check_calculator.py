#!/usr/bin/env python3
"""Check both currencies, generated controls, no-script results and restored browser state."""
import sys
import math
import html
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build

EXPECTED = {
    "micro": (473, 57053, 75, 9624, 115493),
    "small": (939, 168656, 150, 28675, 344099),
    "mid": (7378, 1243317, 1203, 204135, 2449624),
    "enterprise": (60500, 12266145, 9843, 2014641, 24175687),
}
EXPECTED_EN = {
    "micro": (379, 15090, 60, 2429, 29151),
    "small": (887, 35313, 142, 5718, 68620),
    "mid": (4160, 193680, 679, 31925, 383098),
    "enterprise": (134668, 7820496, 21910, 1286024, 15432287),
}
DISPLAY = {
    "es": {"micro": ("75 h", "MXN 9.6 mil"), "small": ("150 h", "MXN 29 mil"),
           "mid": ("1,200 h", "MXN 200 mil"), "enterprise": ("9,800 h", "MXN 2 millones")},
    "en": {"micro": ("60 h", "USD 2.4K"), "small": ("140 h", "USD 5.7K"),
           "mid": ("680 h", "USD 32K"), "enterprise": ("22,000 h", "USD 1.3M")},
}
KEYS = ("technicalHours", "technicalValue", "savedHours", "savedValue", "annualValue")
EXPECTED_TOKENS = {
    "en": [[("people", "5–10"), ("money", "—")], [("people", "10–50"), ("money", "—")],
           [("people", "—"), ("money", "$5M–$100M")], [("people", "—"), ("money", ">$100M")]],
    "es": [[("people", "≤10"), ("money", "≤$4 M")], [("people", "11–50"), ("money", "$4–95 M")],
           [("people", "—"), ("money", "$95–1,900 M")], [("people", "—"), ("money", ">$1,900 M")]],
}

root = Path(__file__).resolve().parents[1]
datasets = {
    lang: json.loads((root / "content/data" / f"calculator-{locale}.json").read_text())
    for lang, locale in (("es", "es-MX"), ("en", "en-US"))
}
EXPECTED_BY_LANG = {}


def independent_path(month, horizon, realistic, ceiling):
    if month <= 12:
        return realistic * (2 * month / 12 - (month / 12) ** 2)
    fraction = (month - 12) / (horizon - 12)
    return realistic + (ceiling - realistic) * fraction ** 2 * (3 - 2 * fraction)


for lang, dataset in datasets.items():
    assert dataset["locale"] == ("es-MX" if lang == "es" else "en-US")
    assert dataset["currency"] == ("MXN" if lang == "es" else "USD")
    assert dataset["status"] == "final"
    assert dataset["showBoundaryOnCards"] is (lang == "en")
    assert ("segmentSource" in dataset) is (lang == "es")
    assert dataset["hoursPerMonth"] > 0 and dataset["hoursBasis"]
    assert [d["key"] for d in dataset["departments"]] == list(build.CALC_DEPARTMENT_KEYS)
    assert [s["key"] for s in dataset["segments"]] == list(EXPECTED)
    assert [[(t["icon"], t["text"]) for t in s["tokens"]] for s in dataset["segments"]] == EXPECTED_TOKENS[lang]
    assert len(dataset["sources"]) == (27 if lang == "es" else 20)
    assert "PLACEHOLDER" not in json.dumps(dataset) and "placeholderNote" not in dataset
    EXPECTED_BY_LANG[lang] = {}
    print(f'{dataset["locale"]} | Repetitive h/month | Technical {dataset["currency"]}/month | Saved h/month | Saved {dataset["currency"]}/month | Saved {dataset["currency"]}/year')
    for segment in dataset["segments"]:
        key = segment["key"]
        assert segment["label"] and segment["boundary"]
        if lang == "es":
            assert "Definición de trabajo del ejemplo" not in segment["boundary"]
        company = dataset["companies"][key]
        assert len(company["people"]) == len(company["costPerHour"]) == 7
        assert isinstance(company["sales"], (int, float)) and company["salesText"]
        repetitive = [n * dataset["hoursPerMonth"] * d["automationScore"]
                      for n, d in zip(company["people"], dataset["departments"])]
        saved = [n * dataset["hoursPerMonth"] * d["firstYearRate"]
                 for n, d in zip(company["people"], dataset["departments"])]
        technical_value = math.fsum(h * c for h, c in zip(repetitive, company["costPerHour"]))
        saved_value = math.fsum(h * c for h, c in zip(saved, company["costPerHour"]))
        values = (math.fsum(repetitive), technical_value, math.fsum(saved), saved_value, saved_value * 12)
        rounded = tuple(int(build.calculator_number(value).replace(",", "")) for value in values)
        EXPECTED_BY_LANG[lang][key] = rounded
        assert rounded == (EXPECTED if lang == "es" else EXPECTED_EN)[key], (lang, key, rounded)
        actual = build.calculator_totals(company["people"], company["costPerHour"], dataset)
        assert all(math.isclose(actual[field], value, rel_tol=1e-12) for field, value in zip(KEYS, values)), key
        assert build.calculator_headline(actual["savedHours"], dataset) == DISPLAY[lang][key][0]
        assert build.calculator_headline(actual["savedValue"], dataset, True) == DISPLAY[lang][key][1]
        for field in KEYS:
            attrs = build.calculator_figure_attrs(actual[field], dataset, not field.endswith("Hours"))
            assert f'data-exact="{int(build.calculator_number(actual[field]).replace(",", ""))}"' in attrs
            assert ("exact:" if lang == "en" else "exacto:") in attrs
        for horizon in (18, 24):
            for first, ceiling in (("savedHours", "technicalHours"), ("savedValue", "technicalValue")):
                # Check every tenth of a month, including both joins and endpoints.
                series = [independent_path(m / 10, horizon, actual[first], actual[ceiling])
                          for m in range(horizon * 10 + 1)]
                assert series[0] == 0, (lang, key, horizon, first)
                assert math.isclose(series[120], actual[first]), (lang, key, horizon, first)
                assert math.isclose(series[-1], actual[ceiling]), (lang, key, horizon, first)
                assert all(a <= b for a, b in zip(series, series[1:])), (lang, key, horizon, first)
                assert all(math.isclose(build.calculator_path_value(m / 10, horizon, actual[first], actual[ceiling]),
                                        value, abs_tol=1e-8) for m, value in enumerate(series))
        assert math.fsum(company["people"]) + company["frontline"] == company["staff"], key
        print(key, *(f"{value:,}" for value in rounded), sep=" | ")

# Code must not carry market assumptions, display names or source URLs.
import ast
for filename in ("build.py", "assets/site.js"):
    code = (root / filename).read_text()
    for dataset in datasets.values():
        assert str(dataset["hoursPerMonth"]) not in code, filename
        for source in dataset["sources"]:
            assert source["url"] not in code, (filename, source["url"])
        for segment in dataset["segments"]:
            assert f'"{segment["label"]}"' not in code and f"'{segment['label']}'" not in code
        for department in dataset["departments"]:
            for field in ("automationScore", "firstYearRate"):
                assert not re.search(r"(?<![\w.])" + re.escape(str(department[field])) + r"(?![\w.])", code), (filename, field)
    assert not re.search(r"MXN_PER_USD|18\.9643|salesMxn|data-mxn|model\.rate|CALC_COMPANIES", code), filename
    if filename == "build.py":
        tree = ast.parse(code)
        totals_function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "calculator_totals")
        numeric_literals = {n.value for n in ast.walk(totals_function) if isinstance(n, ast.Constant) and isinstance(n.value, (int, float))}
        assert numeric_literals == {12}, numeric_literals

# A different hours basis and rates must drive the same arithmetic independently.
from copy import deepcopy
from unittest.mock import patch
for lang, dataset in datasets.items():
    with patch.object(Path, "read_text", autospec=True, return_value=json.dumps(dataset)) as read:
        assert build.load_calculator_data(lang) == dataset
        read.assert_called_once_with(build.calculator_data_path(lang), encoding="utf-8")
    changed = deepcopy(dataset)
    changed["hoursPerMonth"] = 100
    for department in changed["departments"]:
        department.update(automationScore=0.5, firstYearRate=0.25)
    totals = build.calculator_totals([1] * 7, [2] * 7, changed)
    assert tuple(totals[k] for k in KEYS) == (350, 700, 175, 350, 4200)
    items = [{"type": "calc-label", "id": key, "text": key} for key in build.CALC_LABELS]
    for status in ("final", "placeholder"):
        changed["status"] = status
        changed["placeholderNotice"] = "Placeholder figures. United States data is in preparation."
        with patch.object(build, "load_calculator_data", return_value=changed):
            rendered = build.render_calculator(items, "", lang)
        assert ("data-calculator-placeholder" in rendered) == (status == "placeholder")
        changed_diagram = rendered.split('<figure class="method-diagram">', 1)[1].split('</figure>', 1)[0]
        assert '>× 100 h<' in changed_diagram and '>× 25%<' in changed_diagram
        assert f'>× 50–50% ({"ILO" if lang == "en" else "OIT"} ' in changed_diagram
        if status == "placeholder":
            assert rendered.index(changed["placeholderNotice"]) < rendered.index('class="dash-head"')
    for show_boundary in (True, False):
        changed["showBoundaryOnCards"] = show_boundary
        with patch.object(build, "load_calculator_data", return_value=changed):
            rendered = build.render_calculator(items, "", lang)
        assert 'class="company-boundary"' not in rendered
        assert rendered.count('class="company-tokens"') == 4
    changed["segments"][0]["tokens"] = [{"icon": "money", "text": '<test & "token">'}]
    changed["segments"][0]["boundary"] = '<full & "definition">'
    changed["segmentSource"] = '<source & "citation">'
    with patch.object(build, "load_calculator_data", return_value=changed):
        rendered = build.render_calculator(items, "", lang)
    assert '<span>&lt;test &amp; &quot;token&quot;&gt;</span>' in rendered
    assert 'title="&lt;full &amp; &quot;definition&quot;&gt;"' in rendered
    assert '<span class="sr-only">&lt;full &amp; &quot;definition&quot;&gt;</span>' in rendered
    assert '<p class="segment-source">&lt;source &amp; &quot;citation&quot;&gt;</p>' in rendered
print("PASS: independent datasets, exact English and Spanish totals, market-free code and status-driven notices.")

class Calculator(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.nodes = []
        self.paths = []
        self.stack = []
        self.text = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        node = (tag, dict(attrs))
        self.nodes.append(node)
        self.paths.append(tuple(self.stack))
        if tag not in ("input", "img", "br", "meta", "link", "hr"):
            self.stack.append(node)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.text.append((data, tuple(self.stack)))

root = Path(__file__).resolve().parents[1]
for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
    for lang, filename, currency, expected in (
        ("es", "caio.html", "MXN", EXPECTED_BY_LANG["es"]["mid"]),
        ("en", "en/caio.html", "USD", EXPECTED_BY_LANG["en"]["mid"]),
    ):
        source = (root / (prefix + filename)).read_text()
        department_labels = {it["id"]: it["text"] for page in build.load_pages(None)
                             if page["meta"]["lang"] == lang
                             for block in page["blocks"] for it in block["items"] if it["type"] == "calc-label"}
        calculator = source.split('<div class="calc dash sample-calc"', 1)[1].split('<dl class="sr-only exact-results">', 1)
        controls_source = calculator[0]
        visible = controls_source + '<dl class="sr-only exact-results">' + calculator[1].split('</section>', 1)[0]
        parsed = Calculator('<div class="calc dash sample-calc"' + visible)
        # Dataset assumptions retain their source precision.
        # Emitted money, hours, controls and proportional bars must not contain float noise.
        figures = re.sub(r'data-model="[^"]*"', '', controls_source + calculator[1].split('</dl>', 1)[0])
        figures = re.sub(r'data-cost="[^"]*"', '', figures)
        figures = re.sub(r'(?:min|max)="[^"]*"', '', figures)
        figures = re.sub(r'<p class="small calc-rate">.*?</p>', '', figures)
        assert not re.search(r'\d+\.\d{3,}', figures), (prefix + filename, "excess figure precision")
        model_attr = next(a["data-model"] for tag, a in Calculator(source).nodes if "data-model" in a)
        model = json.loads(model_attr)
        assert model["companies"] == datasets[lang]["companies"]
        assert model["departments"] == datasets[lang]["departments"]
        assert model["hoursPerMonth"] == datasets[lang]["hoursPerMonth"]
        assert model["currency"] == currency and "rate" not in model
        assert model["showBoundaryOnCards"] is (lang == "en")
        assert "sourceNotes" not in model
        if lang == "en":
            visible_text = " ".join(text for text, path in Calculator(source).text
                                    if not any(tag in ("script", "style") or "hidden" in attrs
                                               or attrs.get("aria-hidden") == "true"
                                               or "sr-only" in attrs.get("class", "").split()
                                               for tag, attrs in path))
            for boundary in ("5 to 10 people.", "10 to 50 people.",
                             "USD 5 million to 100 million in annual revenue.",
                             "Over USD 100 million in annual revenue."):
                assert boundary in visible_text, (prefix + filename, boundary)
            for old_band in ("Fewer than 10 employees", "10 to 99 employees",
                             "$10 million to $1 billion", "$10M–$1B", "Over $1 billion"):
                assert old_band not in visible_text, (prefix + filename, old_band)
            assert datasets[lang]["midDefinition"] == "Middle market means USD 5 million to 100 million in annual revenue."
            assert not any(tag == "p" and "mid-focus" in attrs.get("class", "").split()
                           for tag, attrs in Calculator(source).nodes), prefix + filename
            for note in datasets[lang]["sourceNotes"].values():
                if isinstance(note, str):
                    assert note not in html.unescape(source)
        boundaries = [a for tag, a in parsed.nodes if "company-boundary" in a.get("class", "").split()]
        assert not boundaries, prefix + filename
        summary = visible.split('<div class="company-summary">', 1)[1].split('</div>', 1)[0]
        summary_glyphs = re.findall(r'<svg\b[^>]*>(.*?)</svg>', summary)
        token_glyphs = dict(zip(("people", "money"),
                               (re.sub(r'<title>.*?</title>', '', svg) for svg in summary_glyphs[:2])))
        definitions = visible.split('<dl class="calculator-definitions">', 1)[1].split('</dl>', 1)[0]
        assert definitions.count('class="segment-definition"') == 4
        for segment in datasets[lang]["segments"]:
            card = next(card for card in re.findall(r'<div class="company-option">(.*?)</div>', visible)
                        if f'id="segment-{segment["key"]}"' in card)
            boundary = html.escape(segment["boundary"])
            button = next(a for tag, a in Calculator(card).nodes if tag == "button" and a.get("data-segment") == segment["key"])
            assert button["title"] == segment["boundary"]
            assert button["aria-pressed"] == str(segment["key"] == "mid").lower()
            assert ("is-chosen" in button["class"].split()) == (segment["key"] == "mid")
            assert f'<b>{html.escape(segment["label"])}</b>' in card
            assert f'<span class="sr-only">{boundary}</span>' in card
            assert '<span class="company-tokens" aria-hidden="true">' in card
            assert f'<dt>{html.escape(segment["label"])}:</dt> <dd>{boundary}</dd>' in definitions
            tokens = re.findall(r'<span class="company-token" data-icon="([^"]+)">'
                                r'(<svg\b[^>]*>.*?</svg>)<span>(.*?)</span></span>', card)
            assert [(icon, html.unescape(text)) for icon, svg, text in tokens] == [
                (t["icon"], t["text"]) for t in segment["tokens"]]
            for icon, svg, text in tokens:
                assert icon in ("people", "money") and 'aria-hidden="true"' in svg
                assert svg.split('>', 1)[1].removesuffix('</svg>') == token_glyphs[icon]
        results = next(a for tag, a in parsed.nodes if a.get("id") == "calculator-results")
        assert results["tabindex"] == "0" and results["role"] == "region"
        assert results["aria-label"] == ("Results" if lang == "en" else "Resultados")
        placeholder = datasets[lang]["status"] == "placeholder"
        assert ("data-calculator-placeholder" in visible) == placeholder
        assert ("Placeholder figures. United States data is in preparation." in visible) == placeholder
        hidden = calculator[1].split('</dl>', 1)[0]
        assert not re.search(r'\d+\.\d+', hidden), (filename, "fractional screen-reader result")
        order = ['class="company-picker"', 'class="department-controls"', 'id="calculator-results"',
                 'id="calculator-path"', 'class="fold calculator-notes']
        assert [visible.index(marker) for marker in order] == sorted(visible.index(marker) for marker in order)
        for name in ("people", "cost"):
            assert visible.count(f'id="hint-{name}"') == 1
            assert visible.count(f'aria-describedby="hint-{name}"') == 14
        assert len([a for tag, a in parsed.nodes if tag == "table"]) == 2, filename
        assert len([a for tag, a in parsed.nodes if a.get("type") == "number"]) == 14, filename
        assert 'cur-switch' not in visible and 'name="moneda"' not in visible, filename
        assert 'data-cur="' + currency + '"' in visible, filename
        text = re.sub(r'data-model="[^"]*"', '', controls_source)
        text = re.sub(r'<p class="small calc-rate">.*?</p>', '', text)
        other = "MXN" if lang == "en" else "USD"
        assert other not in html.unescape(text), filename
        for key, value in zip(KEYS, expected):
            attrs = next(a for _, a in parsed.nodes if a.get("id") == "r-" + key)
            assert int(attrs["data-exact"]) == value, (filename, key)
            shown = build.calculator_headline(value, datasets[lang], not key.endswith("Hours"))
            assert re.search(r'id="r-' + key + r'"[^>]*>' + re.escape(shown) + r'</dd>', visible), (filename, key)
            assert ("exact:" if lang == "en" else "exacto:") in attrs["aria-label"]
        assert len([a for tag, a in parsed.nodes if a.get("class") == "department-card"]) == 7
        assert len([a for tag, a in parsed.nodes if a.get("role") == "group" and a.get("aria-labelledby") == "segment-label"]) == 1
        controls = [a for tag, a in parsed.nodes if tag in ("input", "button")]
        assert len(controls) == 73
        model_controls = [a for a in controls if not re.match(r"^(?:estimate-|choose-|toggle-)", a.get("id", ""))]
        assert len(model_controls) == 55
        assert all(a.get("autocomplete") == "off" and "disabled" in a for a in model_controls)
        for key, completion in (("email", "email"), ("first_name", "given-name"), ("last_name", "family-name"), ("company_name", "organization")):
            assert next(a for a in controls if a.get("id") == "estimate-" + key)["autocomplete"] == completion
        for control in controls:
            if control.get("type") == "range":
                assert control.get("aria-valuetext") and control.get("aria-labelledby") and control.get("aria-describedby")
        assert [a["id"] for _, a in parsed.nodes if "aria-live" in a] == ["estimate-status", "calculator-status"]
        assert len(re.findall(r'id="share-bar-\d" style="width:[\d.]+%"', visible)) == 7
        assert len(re.findall(r'id="exact-(?:total-)?[\w-]+"', calculator[1].split('</dl>', 1)[0])) == 33
        sources_id = "sources" if lang == "en" else "fuentes"
        sources = source.split(f'<details class="fold" id="{sources_id}">', 1)[1].split('</details>', 1)[0]
        assert len(re.findall(r'<li(?: lang="en")?>', sources)) == len(datasets[lang]["sources"])
        target = r'conditions(?:\.html)?#calculadora' if lang == "en" else r'condiciones(?:\.html)?#calculadora'
        assert re.search(f'href="{target}"', source), filename
        # The live team-hours caption stays under the meter; notes share one final block.
        caption = "Team office hours a month" if lang == "en" else "Horas de oficina del equipo al mes"
        team_hours = math.fsum(datasets[lang]["companies"]["mid"]["people"]) * datasets[lang]["hoursPerMonth"]
        assert (f'<div class="technical-scale"><span>0 h</span><div>'
                f'<span id="team-hours">{build.calculator_number(team_hours)} h</span>'
                f'<p class="technical-caption">{caption}</p></div></div>') in visible, filename
        team_paths = [path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == "team-hours"]
        assert len(team_paths) == 1 and any("technical" in a.get("class", "").split() for _, a in team_paths[0]), filename
        assert 'class="result-currency"' not in visible, filename
        assert f'<dt>{"Value a month" if lang == "en" else "Valor al mes"} ({currency})</dt>' in visible, filename
        is_notes = lambda path: any("calculator-notes" in a.get("class", "").split() for _, a in path)
        notes = [(tag, a) for tag, a in parsed.nodes if "calculator-notes" in a.get("class", "").split()]
        assert len(notes) == 1
        notes_tag, notes_attrs = notes[0]
        assert notes_tag == "details" and "open" not in notes_attrs
        assert {"fold", "calculator-notes-fold"} <= set(notes_attrs["class"].split())
        assert "role" not in notes_attrs and "aria-labelledby" not in notes_attrs
        notes_summary = "Notes and sources" if lang == "en" else "Notas y fuentes"
        assert f'<summary>{notes_summary}</summary>' in visible
        definition_lists = [(tag, a) for (tag, a), path in zip(parsed.nodes, parsed.paths)
                            if tag == "dl" and is_notes(path)]
        assert definition_lists == [("dl", {"class": "calculator-definitions"})], filename
        definition_nodes = [(tag, a) for (tag, a), path in zip(parsed.nodes, parsed.paths)
                            if any(attrs.get("class") == "calculator-definitions" for _, attrs in path)
                            and tag in ("dt", "dd")]
        term_count = sum(tag == "dt" for tag, _ in definition_nodes)
        assert term_count >= 4, filename
        assert [tag for tag, _ in definition_nodes] == ["dt", "dd"] * term_count, filename
        for term in (department_labels["people"], department_labels["cost"],
                     department_labels["technical"], department_labels["realistic"]):
            assert f'<dt>{html.escape(term)}:</dt>' in definitions, (filename, term)
        headings = ["Definitions", "Assumptions", "Limits"] if lang == "en" else ["Definiciones", "Supuestos", "Límites"]
        assert [t for t, path in parsed.text if is_notes(path) and path[-1][0] == "h4"] == headings, filename
        heading_positions = [visible.index(f'<h4>{heading}</h4>') for heading in headings]
        assert heading_positions[0] < visible.index('<dl class="calculator-definitions">') < heading_positions[1]
        for marker in ('class="automation-scores"', 'class="method-diagram"'):
            assert heading_positions[1] < visible.index(marker) < heading_positions[2], (filename, marker)
        # The source fold is the only target or link to its fragment inside the notes.
        source_targets = [(tag, a) for (tag, a), path in zip(parsed.nodes, parsed.paths)
                          if is_notes(path) and (a.get("id") == sources_id or a.get("href") == "#" + sources_id)]
        assert source_targets == [("details", {"class": "fold", "id": sources_id})], filename
        assert sum(a.get("id") == sources_id for _, a in parsed.nodes) == 1, filename
        conditions_paths = [path for (tag, a), path in zip(parsed.nodes, parsed.paths)
                            if tag == "a" and re.fullmatch(target, a.get("href", ""))]
        assert len(conditions_paths) == 1, filename
        # the conditions link is a footnote on its own line, right under the gross-value note
        assert conditions_paths[0][-1] == ("p", {"class": "conditions-link"}), filename
        gross_note = visible.split('<p class="gross-value-note">', 1)[1].split('</p>', 1)[0]
        assert re.search(r'\S.*\.$', gross_note) and "<a " not in gross_note, filename
        footnote = visible.split('<p class="gross-value-note">', 1)[1].split('</p>', 1)[1]
        assert re.match(r'<p class="conditions-link"><a href="' + target + r'">'
                        + ("See the calculator conditions" if lang == "en" else re.escape("Consulta las condiciones."))
                        + r'</a></p>', footnote), filename
        assert heading_positions[2] < visible.index('id="calculator-disclaimer"')
        assert 'id="calculator-conditions"' not in source
        starting_note = html.escape(datasets[lang]["startingFiguresNote"])
        starting_paragraph = f'<p class="starting-figures">{starting_note}</p>'
        page_text = "".join(text for text, _ in Calculator(source).text)
        assert page_text.count(datasets[lang]["startingFiguresNote"]) == 1, (prefix + filename, "starting figures count")
        assert starting_paragraph in visible, filename
        starting_paths = [path for (tag, attrs), path in zip(parsed.nodes, parsed.paths)
                          if tag == "p" and attrs.get("class") == "starting-figures"]
        assert len(starting_paths) == 1, filename
        assert not any(tag == "details" or "hidden" in attrs for tag, attrs in starting_paths[0]), filename
        assert starting_paths[0][-1][0] == "div"
        assert {"estimate", "realistic"} <= set(starting_paths[0][-1][1].get("class", "").split()), filename
        # The chart follows the results as a direct calculator child, with no-script data.
        chart_path = next(path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == "path-svg")
        assert chart_path[-1][1]["id"] == "path-plot"
        assert chart_path[-3][1]["class"] == "estimate possible-path"
        assert chart_path[-4][1]["class"] == "calc dash sample-calc"
        assert not any(a.get("id") == "calculator-results" for _, a in chart_path), filename
        calculator_children = [(tag, a) for (tag, a), path in zip(parsed.nodes, parsed.paths)
                               if path and path[-1][1].get("class") == "calc dash sample-calc"]
        results_child = next(i for i, (_, a) in enumerate(calculator_children) if a.get("class") == "calculator-workspace")
        assert calculator_children[results_child + 1][1].get("class") == "estimate-download", filename
        assert calculator_children[results_child + 2][1].get("class") == "estimate possible-path", filename
        by_id = {a["id"]: a for _, a in parsed.nodes if "id" in a}
        chart = by_id["path-svg"]
        assert chart["role"] == "img"
        assert chart["viewbox"] == "0 0 240 160" and chart["preserveaspectratio"] == "none"
        assert chart["aria-labelledby"].split() == ["path-title", "path-description"]
        assert all(target in by_id for target in chart["aria-labelledby"].split())
        assert by_id["path-chart"]["tabindex"] == "0"
        assert "hidden" in by_id["path-horizon"]
        assert "checked" in by_id["path-horizon-24"] and "checked" not in by_id["path-horizon-18"]
        description = ''.join(text for text, path in parsed.text if path and path[-1][1].get("id") == "path-description")
        initial_company = datasets[lang]["companies"]["mid"]
        initial = build.calculator_totals(initial_company["people"], initial_company["costPerHour"], datasets[lang])
        for field in ("savedHours", "technicalHours", "savedValue", "technicalValue"):
            assert build.calculator_number(initial[field]) in description, (filename, field)
        assert "24" in description
        readout = re.search(r'<div id="path-readout" class="path-readout">(.*?</dl>)</div>', visible)[1]
        assert readout == build.calculator_path_readout(datasets[lang], 12, initial["savedHours"], initial["savedValue"]), filename
        for month in (6, 12, 18, 24):
            assert f'data-month="{month}"' in visible
            h = independent_path(month, 24, initial["savedHours"], initial["technicalHours"])
            v = independent_path(month, 24, initial["savedValue"], initial["technicalValue"])
            assert f'{build.calculator_number(h)} h; {build.calculator_number(v)} {currency}.' in description
        assert visible.index('class="path-caption"') > visible.index('id="path-readout"')
        assert by_id["path-marker"]["style"] == (
            f'left:{(10 + 220 * 12 / 24) / 240 * 100:.2f}%;'
            f'top:{(140 - 120 * initial["savedHours"] / initial["technicalHours"]) / 160 * 100:.2f}%'), filename
        assert page_text.count(datasets[lang]["pathCaption"]) == 1, filename
        panel_text = ''.join(text for text, path in parsed.text
                             if any(a.get("class") == "estimate possible-path" for _, a in path))
        assert not re.search(r"audit|auditoría", panel_text, re.I), filename
        table_source = visible.split('<table id="path-table" class="sr-only">', 1)[1].split('</table>', 1)[0]
        assert f'<caption>{html.escape(datasets[lang]["pathTitle"])}</caption>' in table_source
        rows = re.findall(r'<tr data-month="(\d+)"><th scope="row">\d+</th><td>(.*?)</td><td>(.*?)</td></tr>', table_source)
        assert [int(month) for month, _, _ in rows] == [0, 6, 12, 18, 24], filename
        for month, hours, value in rows:
            assert hours == build.calculator_number(independent_path(int(month), 24, initial["savedHours"], initial["technicalHours"]))
            assert value == "$" + build.calculator_number(independent_path(int(month), 24, initial["savedValue"], initial["technicalValue"]))
        # Evaluate the SVG's quadratic and cubic Bezier segments independently.
        coordinates = [float(n) for n in re.findall(r"[\d.]+", by_id["path-curve"]["d"])]
        assert len(coordinates) == 12
        points = list(zip(coordinates[::2], coordinates[1::2]))
        assert points[0] == (10, 140) and points[-1] == (230, 20)
        for month in range(25):
            if month <= 12:
                t = month / 12
                weights = ((1 - t) ** 2, 2 * t * (1 - t), t ** 2)
                segment = points[:3]
            else:
                t = (month - 12) / 12
                weights = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t ** 2 * (1 - t), t ** 3)
                segment = points[2:]
            x, y = (sum(weight * point[axis] for weight, point in zip(weights, segment)) for axis in (0, 1))
            assert math.isclose(x, 10 + 220 * month / 24, abs_tol=0.01)
            target_hours = independent_path(month, 24, initial["savedHours"], initial["technicalHours"])
            assert math.isclose(y, 140 - 120 * target_hours / initial["technicalHours"], abs_tol=0.01)
        # Check the diagram independently against the JSON, including its text alternative.
        diagram_nodes = [(tag, a, path) for (tag, a), path in zip(parsed.nodes, parsed.paths)
                         if "method-diagram" in a.get("class", "").split()]
        assert len(diagram_nodes) == 1, filename
        diagram_tag, _, diagram_path = diagram_nodes[0]
        assert diagram_tag == "figure" and is_notes(diagram_path), filename
        assert diagram_path[-1][1].get("class") == "note-section float-card", filename
        assert diagram_path[-2][1].get("class") == "fold-body", filename
        diagram = Calculator(re.search(r'<figure class="method-diagram">.*?</figure>', visible, re.S)[0])
        figcaption = "How the calculator works" if lang == "en" else "Cómo calcula la calculadora"
        assert f'<figcaption>{figcaption}</figcaption>' in visible
        data = datasets[lang]
        hours_parameter = f'{data["hoursPerMonth"]:,g}'
        distinct_rates = sorted({d["firstYearRate"] for d in data["departments"]})
        rate_parameter = (f"{distinct_rates[0] * 100:g}% ({distinct_rates[-1] * 100:g}%" +
                          (" for customer service)" if lang == "en" else " en atención al cliente)"))
        scores = [d["automationScore"] for d in data["departments"]]
        source_year = re.search(r"(\d{4})", data["technicalNote"])[1]
        range_parameter = f'{min(scores) * 100:g}–{max(scores) * 100:g}% ({"ILO" if lang == "en" else "OIT"} {source_year})'
        visual = lambda path: any("method-visual" in a.get("class", "").split() for _, a in path)
        assert [a for tag, a in diagram.nodes if a.get("class") == "method-visual"] == [
            {"class": "method-visual", "aria-hidden": "true"}]
        visual_text = [text for text, path in diagram.text if visual(path)]
        for parameter in (hours_parameter + " h", rate_parameter, range_parameter):
            assert visual_text.count("× " + parameter) == 1, (filename, parameter)
        visual_rows = [a for tag, a in diagram.nodes if "method-row" in a.get("class", "").split()]
        assert len(visual_rows) == 4, filename
        row_text = [[text for text, path in diagram.text if any(attrs is row for _, attrs in path)]
                    for row in visual_rows]
        team_label = "Team hours" if lang == "en" else "Horas del equipo"
        saved_label = "Saved" if lang == "en" else "Ahorradas"
        month_label = "$ a month" if lang == "en" else "$ al mes"
        year_label = department_labels["year-value"] + ", " + currency
        ceiling_label = "technical ceiling" if lang == "en" else "techo técnico"
        repetitive_label = department_labels["technical"]
        technical_label = "Technical $ a month" if lang == "en" else "$ técnico al mes"
        assert row_text == [
            [department_labels["people"], "× " + hours_parameter + " h", "=", team_label],
            [team_label, "× " + rate_parameter, "=", saved_label],
            [saved_label, "×", department_labels["cost"], "=", month_label, "× 12", "=", year_label],
            [team_label, "× " + range_parameter, "=", repetitive_label,
             "×", department_labels["cost"], "=", technical_label],
        ], (filename, row_text)
        for (_, a), path in zip(diagram.nodes, diagram.paths):
            if "method-step" in a.get("class", "").split():
                assert visual(path), filename
                assert any("method-row" in attrs.get("class", "").split() for _, attrs in path)
            if a.get("class") == "method-operator":
                assert not any("method-step" in attrs.get("class", "").split() for _, attrs in path)
        cost_name = department_labels["cost"]
        cost_steps = [a for _, a in diagram.nodes if a.get("class") == "method-step" and "aria-label" in a]
        assert len(cost_steps) == 2 and all(a["aria-label"] == cost_name for a in cost_steps)
        assert [a for tag, a in diagram.nodes if tag == "ol"] == [{"class": "sr-only"}]
        formula_items = [path for (tag, _), path in zip(diagram.nodes, diagram.paths) if tag == "li"]
        assert len(formula_items) == 6
        assert all(path[-1] == ("ol", {"class": "sr-only"}) and not visual(path) for path in formula_items)
        lines = re.findall(r'<li>(.*?)</li>', html.unescape(re.search(
            r'<ol class="sr-only">(.*?)</ol>', visible, re.S)[1]))
        assert hours_parameter in lines[0] and range_parameter in lines[1] and rate_parameter in lines[3]
        assert cost_name.lower() in lines[2] and cost_name.lower() in lines[4] and "12" in lines[5]
        team_words = "team hours multiplied by" if lang == "en" else "horas del equipo multiplicadas por"
        assert team_words in lines[1] and "× " + rate_parameter in lines[3], filename
        assert 'id="mid-definition"' not in visible
        note_ids = {"micro-limit", "hint-people", "hint-cost", "realistic-note",
                    "technical-note", "hours-basis", "calculator-rate", "browser-note",
                    "calculator-disclaimer", sources_id}
        for note_id in note_ids:
            matches = [path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == note_id]
            assert len(matches) == 1 and is_notes(matches[0]), (filename, note_id)
        inside = " ".join("".join(t for t, path in parsed.text if is_notes(path)).split())
        outside = " ".join("".join(t for t, path in parsed.text if not is_notes(path)).split())
        assert caption in outside and caption not in inside, filename
        for key in ("microLimit", "realisticNote", "technicalNote", "hoursBasis", "rateLine", "noteUnderCalculator"):
            note_text = " ".join(datasets[lang][key].split())
            assert note_text in inside and note_text not in outside, (filename, key)
        definition_items = [path for (tag, a), path in zip(parsed.nodes, parsed.paths)
                            if tag == "div" and a.get("class") == "segment-definition"]
        assert len(definition_items) == 4 and all(is_notes(path) for path in definition_items)
        source_paragraphs = [path for (tag, a), path in zip(parsed.nodes, parsed.paths)
                             if tag == "p" and "segment-source" in a.get("class", "").split()]
        if lang == "es":
            segment_source = datasets[lang]["segmentSource"]
            assert len(source_paragraphs) == 1 and is_notes(source_paragraphs[0]), filename
            assert inside.count(segment_source) == 1 and segment_source not in outside, filename
            assert f'</dl><p class="segment-source">{html.escape(segment_source)}</p>' in visible, filename
        else:
            assert not source_paragraphs, filename
        for phrase in ("Office staff in this area, not the front line.", "Salary plus benefits and payroll taxes, per hour.",
                       "Your estimate stays in your browser until you request the PDF using your work email; then we receive your estimate and contact details.") if lang == "en" else (
                       "Personal de oficina en esta área, sin la primera línea.", "Sueldo más prestaciones e impuestos sobre nómina, por hora.",
                       "Tu estimación se queda en tu navegador hasta que pides el PDF con tu correo de trabajo; entonces recibimos tu estimación y tus datos de contacto."):
            assert phrase in inside and phrase not in outside, (filename, phrase)
        notes_index = next(i for i, (_, a) in enumerate(parsed.nodes) if "calculator-notes" in a.get("class", "").split())
        assert parsed.paths[notes_index][-1][1].get("class") == "calc dash sample-calc", filename
        assert not any(a.get("class") == "department-controls" for _, a in parsed.paths[notes_index]), filename
        assert any(a.get("class") == "sr-only exact-results" for _, a in calculator_children), filename
        assert all(is_notes(path) for (_, a), path in zip(parsed.nodes, parsed.paths)
                   if a.get("class") == "method-diagram" or a.get("id") == sources_id), filename
        assert all(is_notes(path) for path in parsed.paths[notes_index + 1:]), filename
        assert 'id="company-sample" class="sr-only"' in visible
        assert 'id="segment-label" class="sr-only"' in visible
        assert 'calculator-legend' not in visible
        short_labels = [department_labels["people"], department_labels["cost"], department_labels["technical"],
                        "Saved" if lang == "en" else "Ahorradas", "$ a month" if lang == "en" else "$ al mes"]
        for card in re.findall(r'<article class="department-card"[^>]*>(.*?)</article>', visible):
            glyphs = re.findall(r'(<svg\b[^>]*>.*?</svg>)<span class="metric-label" aria-hidden="true">(.*?)</span>', card)
            assert [html.unescape(text) for _, text in glyphs] == short_labels[2:] + short_labels, filename
            assert all('aria-hidden="true"' in icon for icon, _ in glyphs), filename
        for index in range(7):
            for name in ("people", "cost"):
                field = next(a for _, a in parsed.nodes if a.get("id") == f"value-f-{name}-{index}")
                assert field["type"] == "number" and field["data-range"] == f"f-{name}-{index}"
                assert field["aria-labelledby"] and field["aria-describedby"] and field["data-step"]
        required = ([ "Monthly level at month 12", "Annualized value at month 12, USD",
                      "Full-time equivalents", "Loaded cost/h", "Automatable (ceiling)",
                      "Gross value of released capacity, before implementation and operating costs; not guaranteed cash savings.",
                      "Turn on a department and add staff.", "0.5 means one person half-time." ] if lang == "en" else
                    [ "Nivel mensual al mes 12", "Valor anualizado al mes 12, MXN",
                      "Personas (tiempo completo)", "Costo/h con prestaciones", "Automatizable (techo)",
                      "Valor bruto de la capacidad liberada, antes de costos de implementación y operación; no es un ahorro garantizado.",
                      "Activa un área y añade personal.", "0.5 es una persona a medio tiempo." ])
        for phrase in required:
            assert phrase in html.unescape(visible), (filename, phrase)
        assert visible.count('class="gross-value-note"') == 1
        gross_notes = [path for (tag, a), path in zip(parsed.nodes, parsed.paths)
                       if tag == "p" and a.get("class") == "gross-value-note"]
        assert len(gross_notes) == 1 and all(not is_notes(path) for path in gross_notes), filename
        assert all(not any(tag == "details" or "hidden" in a for tag, a in path) for path in gross_notes), filename
        gross_text = required[5]
        assert gross_note == gross_text, filename
        assert any("realistic" in a.get("class", "").split() for _, a in gross_notes[0]), filename
        visible_text = " ".join("".join(t for t, path in Calculator(source).text
                                      if not any(tag in ("script", "style") for tag, _ in path)).split())
        statements = ([gross_text,
                       "a written proposal or a written reason not to continue",
                       "If, for reasons on our side, your business process is not running in production in 4 months, you are not billed for the following month."]
                      if lang == "en" else [gross_text,
                       "una propuesta por escrito o una razón por escrito para no continuar",
                       "Si por causas nuestras tu proceso de negocio no está funcionando en producción en 4 meses, el mes siguiente no se te factura.",
                       "Mediana: " + datasets[lang]["segments"][2]["boundary"]])
        for statement in statements:
            assert visible_text.count(statement) == 1, (prefix + filename, statement)
        assert ("By mid-sized we mean" if lang == "en" else "Por empresa mediana entendemos") not in visible_text
        package_text = source.split('class="package-cards"', 1)[1].split('</section>', 1)[0]
        assert ("Running means that the agreed process" if lang == "en" else "Funcionando significa que el proceso acordado") in package_text
        assert len(re.findall(r'<tr><th scope="row">', visible)) == 7
        for d in datasets[lang]["departments"]:
            assert f'<td>{d["automationScore"]:g}</td>' in visible
        if lang == "es":
            for annotation in ("last reform", "definition of", "employer CEAV table", "updated", "daily series"):
                assert annotation not in html.unescape(re.sub(r'data-model="[^"]*"', '', visible))
            for src in datasets[lang]["sources"]:
                if src.get("lang") == "en":
                    assert '<li lang="en">' + '<a' in visible
js = (root / "assets/site.js").read_text()
assert "calculatorVisible && !resultsVisible" in js
assert "summaryObserver.observe(el('calculator-results'))" in js
assert "summary-showing" in js
assert "input.value.trim() !== ''" in js and "if (!valid) { return; }" in js
print("PASS: both currencies, all four samples, eight generated calculators, accessible controls and no-script figures.")
print("PASS: each calculator shows its starting figures note once, in the realistic panel.")
print("PASS: all samples and both horizons have monotonic hours and money curves with exact endpoints; eight initial charts have accessible descriptions and formula-matched tables.")
print("PASS: notes group definitions, assumptions and limits; each has one definition list and one source target in both languages.")
print("PASS: assumptions retain the dataset-driven method diagram and six accessible formula lines in both languages.")
print("PASS: closed notes retain all four definitions; department labels and diagram glyphs are decorative; other icons retain names and titles.")

# Run the actual site script for restored controls and source links outside the notes.
# The behavior fixture checks clicks, hash changes and restored hashes in both languages.
subprocess.run(["node", "tools/check_design_audit.mjs"], cwd=root, check=True)
print("PASS: JavaScript behavior includes the changed-control back/forward-cache case in both languages.")
print("PASS: source links and restored hashes open both folds, then focus and scroll to the source summary in both languages.")
