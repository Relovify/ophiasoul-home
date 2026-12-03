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
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.nodes.append((tag, dict(attrs)))

root = Path(__file__).resolve().parents[1]
for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/"):
    for lang, filename, currency, expected in (
        ("es", "caio.html", "MXN", EXPECTED_BY_LANG["es"]["mid"]),
        ("en", "en/caio.html", "USD", EXPECTED_BY_LANG["en"]["mid"]),
    ):
        source = (root / (prefix + filename)).read_text()
        calculator = source.split('<div class="calc dash sample-calc"', 1)[1].split('<dl class="sr-only exact-results">', 1)
        visible = calculator[0]
        parsed = Calculator(visible)
        # Dataset assumptions retain their source precision.
        # Emitted money, hours, controls and proportional bars must not contain float noise.
        figures = re.sub(r'data-model="[^"]*"', '', calculator[0] + calculator[1].split('</dl>', 1)[0])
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
            assert f'<b>{html.escape(segment["label"])}</b>{boundary}' in visible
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
        text = re.sub(r'data-model="[^"]*"', '', visible)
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
print("PASS: both currencies, all four samples, eight generated calculators, accessible controls and no-script figures.")

# This runs the actual site script against controls changed without input/change events.
subprocess.run(["node", "tools/check_design_audit.mjs"], cwd=root, check=True)
print("PASS: JavaScript behavior includes the changed-control back/forward-cache case in both languages.")
