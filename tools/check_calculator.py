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
KEYS = ("technicalHours", "technicalValue", "savedHours", "savedValue", "annualValue")

root = Path(__file__).resolve().parents[1]
datasets = {
    lang: json.loads((root / "content/data" / f"calculator-{locale}.json").read_text())
    for lang, locale in (("es", "es-MX"), ("en", "en-US"))
}
EXPECTED_BY_LANG = {}
for lang, dataset in datasets.items():
    assert dataset["locale"] == ("es-MX" if lang == "es" else "en-US")
    assert dataset["currency"] == ("MXN" if lang == "es" else "USD")
    assert dataset["status"] == "final"
    assert dataset["showBoundaryOnCards"] is (lang == "en")
    assert dataset["hoursPerMonth"] > 0 and dataset["hoursBasis"]
    assert [d["key"] for d in dataset["departments"]] == list(build.CALC_DEPARTMENT_KEYS)
    assert [s["key"] for s in dataset["segments"]] == list(EXPECTED)
    assert len(dataset["sources"]) == (27 if lang == "es" else 20)
    assert "PLACEHOLDER" not in json.dumps(dataset) and "placeholderNote" not in dataset
    EXPECTED_BY_LANG[lang] = {}
    print(f'{dataset["locale"]} | Repetitive h/month | Technical {dataset["currency"]}/month | Saved h/month | Saved {dataset["currency"]}/month | Saved {dataset["currency"]}/year')
    for segment in dataset["segments"]:
        key = segment["key"]
        assert segment["label"] and segment["boundary"]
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
        if status == "placeholder":
            assert rendered.index(changed["placeholderNotice"]) < rendered.index('class="dash-head"')
    for show_boundary in (True, False):
        changed["showBoundaryOnCards"] = show_boundary
        with patch.object(build, "load_calculator_data", return_value=changed):
            rendered = build.render_calculator(items, "", lang)
        assert rendered.count('class="company-boundary"') == (4 if show_boundary else 0)
    changed["showBoundaryOnCards"] = True
    changed["segments"][0].pop("boundary")
    with patch.object(build, "load_calculator_data", return_value=changed):
        rendered = build.render_calculator(items, "", lang)
    assert rendered.count('class="company-boundary"') == 3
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
        calculator = source.split('<div class="calc dash sample-calc"', 1)[1].split('<dl class="sr-only exact-results">', 1)
        controls_source = calculator[0]
        visible = controls_source + calculator[1].split('</section>', 1)[0]
        parsed = Calculator('<div class="calc dash sample-calc"' + visible)
        # Dataset assumptions retain their source precision.
        # Emitted money, hours, controls and proportional bars must not contain float noise.
        figures = re.sub(r'data-model="[^"]*"', '', controls_source + calculator[1].split('</dl>', 1)[0])
        figures = re.sub(r'data-cost="[^"]*"', '', figures)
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
            for note in datasets[lang]["sourceNotes"].values():
                if isinstance(note, str):
                    assert note not in html.unescape(source)
        boundaries = [a for tag, a in parsed.nodes if "company-boundary" in a.get("class", "").split()]
        assert len(boundaries) == (4 if lang == "en" else 0), prefix + filename
        for segment in datasets[lang]["segments"]:
            boundary = (f'<span class="company-boundary">{html.escape(segment["boundary"])}</span>'
                        if datasets[lang]["showBoundaryOnCards"] else "")
            staff = build.calculator_number(datasets[lang]["companies"][segment["key"]]["staff"])
            unit = "people" if lang == "en" else "personas"
            assert f'<b>{html.escape(segment["label"])}</b><span>{staff} {unit}</span>{boundary}' in visible
        results = next(a for tag, a in parsed.nodes if a.get("id") == "calculator-results")
        assert results["tabindex"] == "0" and results["role"] == "region"
        assert results["aria-label"] == ("Results" if lang == "en" else "Resultados")
        placeholder = datasets[lang]["status"] == "placeholder"
        assert ("data-calculator-placeholder" in visible) == placeholder
        assert ("Placeholder figures. United States data is in preparation." in visible) == placeholder
        hidden = calculator[1].split('</dl>', 1)[0]
        assert not re.search(r'\d+\.\d+', hidden), (filename, "fractional screen-reader result")
        assert visible.index('id="calculator-results"') < visible.index('class="department-controls"')
        for name in ("people", "cost"):
            assert visible.count(f'id="hint-{name}"') == 1
            assert visible.count(f'aria-describedby="hint-{name}"') == 7
        assert not any(tag == "table" for tag, a in parsed.nodes), filename
        assert not any(a.get("type") in ("number", "tel") for tag, a in parsed.nodes), filename
        assert 'cur-switch' not in visible and 'name="moneda"' not in visible, filename
        assert 'data-cur="' + currency + '"' in visible, filename
        text = re.sub(r'data-model="[^"]*"', '', controls_source)
        text = re.sub(r'<p class="small calc-rate">.*?</p>', '', text)
        other = "MXN" if lang == "en" else "USD"
        assert other not in html.unescape(text), filename
        for key, value in zip(KEYS, expected):
            shown = build.calculator_number(value) + " h" if key.endswith("Hours") else "$" + build.calculator_number(value)
            assert f'id="r-{key}">{shown}</dd>' in visible, (filename, key)
        assert len([a for tag, a in parsed.nodes if a.get("class") == "department-card"]) == 7
        assert len([a for tag, a in parsed.nodes if a.get("role") == "radiogroup"]) == 1
        controls = [a for tag, a in parsed.nodes if tag in ("input", "button")]
        assert len(controls) == 39
        assert all(a.get("autocomplete") == "off" and "disabled" in a for a in controls)
        for control in controls:
            if control.get("type") == "range":
                assert control.get("aria-valuetext") and control.get("aria-labelledby") and control.get("aria-describedby")
        assert 'class="headline-results" aria-live="polite"' in visible
        assert len(re.findall(r'id="share-bar-\d" style="width:[\d.]+%"', visible)) == 7
        assert len(re.findall(r'id="exact-(?:total-)?[\w-]+"', calculator[1].split('</dl>', 1)[0])) == 33
        sources_id = "sources" if lang == "en" else "fuentes"
        sources = source.split(f'<details class="fold" id="{sources_id}">', 1)[1].split('</details>', 1)[0]
        assert sources.count('<li>') == len(datasets[lang]["sources"])
        target = r'conditions(?:\.html)?#calculator' if lang == "en" else r'condiciones(?:\.html)?#calculadora'
        assert re.search(f'href="{target}"', source), filename
        # The live team-hours caption stays under the meter; notes share one final block.
        caption = "Team office hours a month" if lang == "en" else "Horas de oficina del equipo al mes"
        team_hours = math.fsum(datasets[lang]["companies"]["mid"]["people"]) * datasets[lang]["hoursPerMonth"]
        assert (f'</meter><p class="technical-caption">{caption}: '
                f'<span id="team-hours">{build.calculator_number(team_hours)} h</span></p></div>') in visible, filename
        team_paths = [path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == "team-hours"]
        assert len(team_paths) == 1 and any("technical" in a.get("class", "").split() for _, a in team_paths[0]), filename
        assert 'class="result-currency"' not in visible, filename
        assert f'<dt>{"Value a month" if lang == "en" else "Valor al mes"} ({currency})</dt>' in visible, filename
        is_notes = lambda path: any("calculator-notes" in a.get("class", "").split() for _, a in path)
        notes = [(tag, a) for tag, a in parsed.nodes if "calculator-notes" in a.get("class", "").split()]
        assert len(notes) == 1
        note_ids = {"mid-definition", "micro-limit", "hint-people", "hint-cost", "realistic-note",
                    "technical-note", "hours-basis", "calculator-rate", "browser-note",
                    "calculator-disclaimer", "calculator-conditions", sources_id}
        for note_id in note_ids:
            matches = [path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == note_id]
            assert len(matches) == 1 and is_notes(matches[0]), (filename, note_id)
        inside = " ".join("".join(t for t, path in parsed.text if is_notes(path)).split())
        outside = " ".join("".join(t for t, path in parsed.text if not is_notes(path)).split())
        assert caption in outside and caption not in inside, filename
        for key in ("midDefinition", "microLimit", "realisticNote", "technicalNote", "hoursBasis", "rateLine", "noteUnderCalculator"):
            note_text = " ".join(datasets[lang][key].split())
            assert note_text in inside and note_text not in outside, (filename, key)
        for phrase in ("Office staff in this area, not the front line.", "Salary plus benefits and payroll taxes, per hour.",
                       "Your changes stay in your browser.") if lang == "en" else (
                       "Personal de oficina en esta área, sin la primera línea.", "Sueldo más prestaciones e impuestos sobre nómina, por hora.",
                       "Tus cambios se quedan en tu navegador."):
            assert phrase in inside and phrase not in outside, (filename, phrase)
        notes_index = next(i for i, (_, a) in enumerate(parsed.nodes) if a.get("class") == "calculator-notes")
        assert parsed.paths[notes_index][-1][1].get("class") == "department-controls", filename
        assert all(is_notes(path) for path in parsed.paths[notes_index + 1:]), filename
        assert 'id="company-sample" class="sr-only"' in visible
        assert 'id="segment-label" class="sr-only"' in visible
        assert 'class="calculator-legend"' in visible
        assert ('Technically automatable (ceiling)' if lang == "en" else 'Técnicamente automatizable (techo)') in outside
        # Every calculator SVG exposes its full name and native tooltip.
        icons = [a for tag, a in parsed.nodes if tag == "svg"]
        assert len(icons) == 54, (filename, len(icons))
        for icon in icons:
            assert icon.get("role") == "img" and icon.get("aria-label", "").strip()
            assert "aria-hidden" not in icon
            assert any(t == icon["aria-label"] and path[-1][0] == "title" and path[-2][1] is icon
                       for t, path in parsed.text if len(path) > 1), (filename, icon)
        for index in range(7):
            assert f'id="value-f-people-{index}" for="f-people-{index}">{datasets[lang]["companies"]["mid"]["people"][index]:g}</output>' in visible
            assert re.search(f'id="value-f-cost-{index}"[^>]*>\\$[\\d,.]+/h</output>', visible)
print("PASS: both currencies, all four samples, eight generated calculators, accessible controls and no-script figures.")
print("PASS: every footnote is inside the final notes block; all 54 calculator icons have names and titles.")

# This runs the actual site script against controls changed without input/change events.
subprocess.run(["node", "tools/check_design_audit.mjs"], cwd=root, check=True)
print("PASS: JavaScript behavior includes the changed-control back/forward-cache case in both languages.")
