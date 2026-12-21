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
# One display rule everywhere: whole units with grouped thousands, rounded once from the unrounded model.
DISPLAY = {
    "es": {"micro": ("75", "$9,624", "$115,493"), "small": ("150", "$28,675", "$344,099"),
           "mid": ("1,203", "$204,135", "$2,449,624"), "enterprise": ("9,843", "$2,014,641", "$24,175,687")},
    "en": {"micro": ("60", "$2,429", "$29,151"), "small": ("142", "$5,718", "$68,620"),
           "mid": ("679", "$31,925", "$383,098"), "enterprise": ("21,910", "$1,286,024", "$15,432,287")},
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
        assert build.calculator_number(actual["savedHours"]) == DISPLAY[lang][key][0]
        assert build.calculator_money(actual["savedValue"]) == DISPLAY[lang][key][1]
        # The annual value comes from the unrounded monthly model, never from the rounded monthly figure.
        assert build.calculator_money(actual["annualValue"]) == DISPLAY[lang][key][2]
        assert math.isclose(actual["annualValue"], actual["savedValue"] * 12, rel_tol=1e-12)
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
        # The rendered starting figures follow the changed hours basis and rates, not anything in the code.
        changed_totals = build.calculator_totals(changed["companies"]["mid"]["people"], changed["companies"]["mid"]["costPerHour"], changed)
        assert f'id="r-savedHours" data-exact="{build.calculator_number(changed_totals["savedHours"]).replace(",", "")}">' \
               f'{build.calculator_number(changed_totals["savedHours"])}<' in rendered
        assert f'>{build.calculator_money(changed_totals["savedValue"])}<' in rendered
        if status == "placeholder":
            assert rendered.index(changed["placeholderNotice"]) < rendered.index('class="calc-size"')
    for show_boundary in (True, False):
        changed["showBoundaryOnCards"] = show_boundary
        with patch.object(build, "load_calculator_data", return_value=changed):
            rendered = build.render_calculator(items, "", lang)
        assert 'class="company-boundary"' not in rendered
        assert rendered.count('<label class="size-card') == 4 and rendered.count('class="size-detail"') == 4
    changed["segments"][0]["detail"] = '<test & "detail">'
    changed["segments"][0]["boundary"] = '<full & "definition">'
    changed["segmentSource"] = '<source & "citation">'
    with patch.object(build, "load_calculator_data", return_value=changed):
        rendered = build.render_calculator(items, "", lang)
    assert '>&lt;test &amp; &quot;detail&quot;&gt;</span>' in rendered
    assert ':</dt> <dd>&lt;full &amp; &quot;definition&quot;&gt;</dd>' in rendered
    assert '<p class="segment-source">&lt;source &amp; &quot;citation&quot;&gt;</p>' in rendered
    assert not any(key.startswith("path") for key in dataset), lang
assert not any(hasattr(build, name) for name in ("calculator_headline", "calculator_path_value", "render_calculator_path"))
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
        labels = {it["id"]: it["text"] for page in build.load_pages(None)
                  if page["meta"]["lang"] == lang
                  for block in page["blocks"] for it in block["items"] if it["type"] == "calc-label"}
        visible = '<div class="calc dash sample-calc"' + source.split('<div class="calc dash sample-calc"', 1)[1].split('</section>', 1)[0]
        parsed = Calculator(visible)
        by_id = {a["id"]: a for _, a in parsed.nodes if "id" in a}
        text_of = lambda element_id: "".join(t for t, path in parsed.text if any(a.get("id") == element_id for _, a in path))
        # Emitted money, hours, controls and proportional bars must not contain float noise.
        figures = re.sub(r'data-model="[^"]*"', '', visible)
        figures = re.sub(r'data-cost="[^"]*"', '', figures)
        figures = re.sub(r'(?:min|max)="[^"]*"', '', figures)
        figures = re.sub(r'<p id="calculator-rate">.*?</p>', '', figures)
        figures = re.sub(r'<details class="fold" id="(?:sources|fuentes)">.*?</details>', '', figures, flags=re.S)  # source titles and URLs, not figures
        assert not re.search(r'\d+\.\d{3,}', figures), (prefix + filename, "excess figure precision")
        model = json.loads(next(a["data-model"] for tag, a in parsed.nodes if "data-model" in a))
        assert model["companies"] == datasets[lang]["companies"]
        assert model["departments"] == datasets[lang]["departments"]
        assert model["hoursPerMonth"] == datasets[lang]["hoursPerMonth"]
        assert model["currency"] == currency and "rate" not in model
        assert model["showBoundaryOnCards"] is (lang == "en")
        assert "sourceNotes" not in model and model["labels"] == labels
        assert set(labels) == set(build.CALC_LABELS)
        if lang == "en":
            all_text = " ".join(t for t, path in parsed.text)
            for boundary in ("5 to 10 people.", "10 to 50 people.",
                             "USD 5 million to 100 million in annual revenue.",
                             "Over USD 100 million in annual revenue."):
                assert boundary in all_text, (prefix + filename, boundary)
            for old_band in ("Fewer than 10 employees", "10 to 99 employees",
                             "$10 million to $1 billion", "$10M–$1B", "Over $1 billion"):
                assert old_band not in all_text, (prefix + filename, old_band)
            assert datasets[lang]["midDefinition"] == "Middle market means USD 5 million to 100 million in annual revenue."
            for note in datasets[lang]["sourceNotes"].values():
                if isinstance(note, str):
                    assert note not in html.unescape(source)
        else:
            # The 95 million boundary belongs to one size only.
            assert datasets[lang]["segments"][2]["detail"].startswith("Ventas anuales: más de $95 millones")
            assert datasets[lang]["segments"][2]["boundary"].startswith("Ventas anuales: más de MXN 95 millones y hasta 1,900 millones")
            assert "más de MXN 95 millones" in datasets[lang]["midDefinition"]
        assert 'company-boundary' not in visible and 'company-option' not in visible, prefix + filename
        # Company size: four native radios as cards; only the middle one starts chosen; circles never carry the choice.
        cards = re.findall(r'<label class="size-card[^"]*" for="segment-(\w+)" data-size="\1">(.*?)</label>', visible)
        assert [key for key, _ in cards] == [s["key"] for s in datasets[lang]["segments"]], filename
        for (key, card), segment in zip(cards, datasets[lang]["segments"]):
            radio = by_id["segment-" + key]
            assert radio["type"] == "radio" and radio["name"] == "company-segment" and radio["value"] == key
            assert ("checked" in radio) == (key == "mid") and radio["aria-describedby"] == "size-detail-" + key
            assert f'<span class="size-name">{html.escape(segment["label"])}</span>' in card
            assert f'<span class="size-detail" id="size-detail-{key}">{html.escape(segment["detail"])}</span>' in card
            assert '<span class="size-circle" aria-hidden="true"></span>' in card
            assert re.search(r'<svg class="size-check"[^>]*aria-hidden="true"', card)
        assert re.findall(r'<label class="size-card( is-chosen)?"', visible) == ["", "", " is-chosen", ""]
        assert len([a for tag, a in parsed.nodes if a.get("role") == "radiogroup" and a.get("aria-labelledby") == "segment-label"]) == 1
        assert text_of("segment-label") == labels["size-heading"]
        company = datasets[lang]["companies"]["mid"]
        assert text_of("company-sample") == build.calculator_text(datasets[lang]["sampleLine"], staff=build.calculator_number(company["staff"]),
                                                                  sales=company["salesText"], frontline=build.calculator_number(company["frontline"]))
        definitions = visible.split('<dl class="calculator-definitions">', 1)[1].split('</dl>', 1)[0]
        assert definitions.count('class="segment-definition"') == 4
        for segment in datasets[lang]["segments"]:
            assert f'<dt>{html.escape(segment["label"])}:</dt> <dd>{html.escape(segment["boundary"])}</dd>' in definitions
        # The result card: heading, status, label, amount, hours, caution, sources link, annual fold, download, conditions.
        results = by_id["calculator-results"]
        assert results["tabindex"] == "0" and results["role"] == "region" and results["aria-labelledby"] == "result-title"
        assert {"estimate", "realistic", "estimate-ivory"} <= set(results["class"].split())
        placeholder = datasets[lang]["status"] == "placeholder"
        assert ("data-calculator-placeholder" in visible) == placeholder
        card = visible.split('id="calculator-results"', 1)[1].split('<div class="department-controls"', 1)[0]
        card_order = ['id="result-title"', 'class="result-status"', 'id="result-label"', 'id="r-savedValue"', 'class="result-unit"',
                      'id="r-savedHours"', 'class="gross-value-note"', 'class="result-sources"', 'class="fold result-annual"',
                      'id="r-annualValue"', 'id="estimate-open"', 'id="download-helper"', 'class="conditions-link"']
        assert [card.index(m) for m in card_order] == sorted(card.index(m) for m in card_order), filename
        assert text_of("result-title") == labels["result-heading"] and text_of("result-label") == labels["result-label"]
        assert text_of("estimate-open") == labels["download-button"] and "hidden" in by_id["estimate-open"]
        annual = next(a for tag, a in parsed.nodes if tag == "details" and "result-annual" in a.get("class", "").split())
        assert "open" not in annual
        annual_path = next(path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == "r-annualValue")
        assert any(a is annual for _, a in annual_path), filename
        method_id = "assumptions" if lang == "en" else "supuestos"
        assert f'<p class="result-sources"><a href="#{method_id}">{html.escape(labels["result-sources"])}</a></p>' in card
        gross_note = visible.split('<p class="gross-value-note">', 1)[1].split('</p>', 1)[0]
        assert html.unescape(gross_note) == labels["result-caution"] and "<a " not in gross_note, filename
        assert visible.count('class="gross-value-note"') == 1
        target = r'conditions(?:\.html)?#calculadora' if lang == "en" else r'condiciones(?:\.html)?#calculadora'
        assert re.search(r'<p class="conditions-link"><a href="' + target + r'">'
                         + ("See the calculator conditions" if lang == "en" else re.escape("Consulta las condiciones."))
                         + r'</a></p></div>', card), filename
        conditions_paths = [path for (tag, a), path in zip(parsed.nodes, parsed.paths)
                            if tag == "a" and re.fullmatch(target, a.get("href", ""))]
        assert len(conditions_paths) == 1 and conditions_paths[0][-1] == ("p", {"class": "conditions-link"}), filename
        for key, value in zip(KEYS, expected):
            attrs = by_id["r-" + key]
            assert int(attrs["data-exact"]) == value, (filename, key)
            shown = build.calculator_number(value) if key.endswith("Hours") else "$" + build.calculator_number(value)
            assert text_of("r-" + key) == shown, (filename, key)
        # Order: size, result, departments, breakdown, steps, method.
        order = ['class="calc-size"', 'id="calculator-results"', 'class="department-controls"', 'class="calc-breakdown"',
                 'class="calc-reinvest"', 'class="fold calculator-notes']
        assert [visible.index(m) for m in order] == sorted(visible.index(m) for m in order), filename
        # Seven closed departments, each with an include checkbox, two number fields and four 44 px steppers.
        departments = [(tag, a) for tag, a in parsed.nodes if a.get("class") == "department-card"]
        assert len(departments) == 7 and all(tag == "details" and "open" not in a for tag, a in departments), filename
        for index, department in enumerate(datasets[lang]["departments"]):
            include = by_id[f"include-{index}"]
            assert include["type"] == "checkbox" and "checked" in include
            for name in ("people", "cost"):
                field = by_id[f"f-{name}-{index}"]
                assert field["type"] == "number" and field["aria-describedby"] == f"help-f-{name}-{index} error-f-{name}-{index}"
                assert "hidden" in by_id[f"error-f-{name}-{index}"]
                assert field["step"] == field["data-step"] == ("1" if name == "cost" else "0.5")
                if name == "people":
                    assert float(field["min"]) == 0 and float(field["max"]) == max(company["people"]) * 3
                    assert float(field["value"]) == company["people"][index]
                else:
                    assert float(field["min"]) == math.ceil(min(company["costPerHour"]) * 0.25)
                    assert float(field["max"]) == math.floor(max(company["costPerHour"]) * 3)
                    assert float(field["data-cost"]) == company["costPerHour"][index]
                    assert int(field["value"]) == round(company["costPerHour"][index])
                nudge = (1 if lang == "en" else 5) if name == "cost" else 0.5
                for end, sign in (("down", -1), ("up", 1)):
                    button = by_id[f"f-{name}-{index}-{end}"]
                    assert float(button["data-delta"]) == sign * nudge and button["data-field"] == name and button["data-index"] == str(index)
                    assert labels[department["key"]] in html.unescape(button["aria-label"]), (filename, name, end)
        assert len([a for tag, a in parsed.nodes if tag == "table"]) == 1, filename
        assert len([a for tag, a in parsed.nodes if a.get("type") == "number"]) == 14, filename
        assert 'cur-switch' not in visible and 'name="moneda"' not in visible, filename
        assert 'data-cur="' + currency + '"' in visible, filename
        other = "MXN" if lang == "en" else "USD"
        text = re.sub(r'data-model="[^"]*"', '', visible)
        text = re.sub(r'<p id="calculator-rate">.*?</p>', '', text)
        assert other not in html.unescape(text), filename
        controls = [a for tag, a in parsed.nodes if tag in ("input", "button")]
        assert len(controls) == 60
        model_controls = [a for a in controls if not a.get("id", "").startswith("estimate-")]
        assert len(model_controls) == 53
        assert all(a.get("autocomplete") == "off" and "disabled" in a for a in model_controls)
        for key, completion in (("email", "email"), ("first_name", "given-name"), ("last_name", "family-name"), ("company_name", "organization")):
            assert next(a for a in controls if a.get("id") == "estimate-" + key)["autocomplete"] == completion
        assert not any(a.get("type") == "range" for a in controls)
        assert [a["id"] for _, a in parsed.nodes if "aria-live" in a] == ["estimate-status", "calculator-status"]
        assert len(re.findall(r'id="share-bar-\d" style="width:[\d.]+%"', visible)) == 7
        assert len(re.findall(r'id="summary-bar-\d" style="width:[\d.]+%"', visible)) == 7
        # The breakdown ranks departments by monthly value, highest first, with the value as text.
        ranked = [int(v) for v in re.findall(r'<li class="department-share" id="share-\d" data-value="(\d+)">', visible)]
        assert len(ranked) == 7 and ranked == sorted(ranked, reverse=True), filename
        # Four benefits-realization steps: the message first, then the steps, then one booking link.
        reinvest = visible.split('<div class="calc-reinvest"', 1)[1].split('</div>', 1)[0]
        steps = re.findall(r'<li><h4>(.*?)</h4><p>(.*?)</p></li>', reinvest)
        assert [html.unescape(h) for h, _ in steps] == [labels[s + "-heading"] for s in build.CALC_STEPS], filename
        assert [html.unescape(p) for _, p in steps] == [labels[s + "-body"] for s in build.CALC_STEPS], filename
        assert reinvest.index('class="reinvest-body"') < reinvest.index('class="reinvest-steps"') < reinvest.index('class="reinvest-booking"')
        assert re.search(r'<p class="reinvest-booking"><a href="[^"]+">' + re.escape(html.escape(labels["reinvest-booking"])) + '</a></p>', reinvest)
        # No path, horizon, milestones, meter, diagram or fixed summary remain.
        for gone in ('possible-path', 'path-', 'horizon', 'technical-meter', 'method-diagram', 'calc-summary', 'exact-results', 'type="range"'):
            assert gone not in visible, (filename, gone)
        # One methodology fold holds every assumption, the formula, sizes, the nested upper limit and every source.
        sources_id = "sources" if lang == "en" else "fuentes"
        sources = visible.split(f'<details class="fold" id="{sources_id}">', 1)[1].split('</details>', 1)[0]
        assert len(re.findall(r'<li(?: lang="en")?>', sources)) == len(datasets[lang]["sources"])
        is_notes = lambda path: any("calculator-notes" in a.get("class", "").split() for _, a in path)
        notes = [(tag, a) for tag, a in parsed.nodes if "calculator-notes" in a.get("class", "").split()]
        assert len(notes) == 1
        notes_tag, notes_attrs = notes[0]
        assert notes_tag == "details" and "open" not in notes_attrs and notes_attrs["id"] == method_id
        assert {"fold", "calculator-notes-fold"} <= set(notes_attrs["class"].split())
        assert f'<summary>{html.escape(labels["method-heading"])}</summary>' in visible
        limit = by_id["upper-limit"]
        assert "open" not in limit
        for note_id in ("starting-figures", "hours-basis", "realistic-note", "rounding-note", "calculator-rate", "micro-limit",
                        "technical-note", "calculator-disclaimer", "upper-limit", "r-technicalHours", "r-technicalValue", sources_id):
            matches = [path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == note_id]
            assert len(matches) == 1 and is_notes(matches[0]), (filename, note_id)
        for note_id in ("r-technicalHours", "r-technicalValue", "technical-note"):
            path = next(path for (_, a), path in zip(parsed.nodes, parsed.paths) if a.get("id") == note_id)
            assert any(a is limit for _, a in path), (filename, note_id)
        inside = " ".join("".join(t for t, path in parsed.text if is_notes(path)).split())
        outside = " ".join("".join(t for t, path in parsed.text if not is_notes(path)).split())
        for key in ("startingFiguresNote", "microLimit", "realisticNote", "technicalNote", "hoursBasis", "rateLine", "noteUnderCalculator"):
            note_text = " ".join(datasets[lang][key].split())
            assert inside.count(note_text) == 1 and note_text not in outside, (filename, key)
        assert labels["rounding"] in inside and labels["rounding"] not in outside
        formula = re.findall(r'<li>(.*?)</li>', visible.split('<ol class="calculator-formula">', 1)[1].split('</ol>', 1)[0])
        assert len(formula) == 3 and " ".join(html.unescape(f) for f in formula) == labels["formula"], filename
        definition_lists = [(tag, a) for (tag, a), path in zip(parsed.nodes, parsed.paths) if tag == "dl" and is_notes(path)]
        assert definition_lists == [("dl", {"class": "calculator-definitions"}), ("dl", {"class": "limit-figures"})], filename
        source_targets = [(tag, a) for (tag, a), path in zip(parsed.nodes, parsed.paths)
                          if is_notes(path) and (a.get("id") == sources_id or a.get("href") == "#" + sources_id)]
        assert source_targets == [("details", {"class": "fold", "id": sources_id})], filename
        assert sum(a.get("id") == sources_id for _, a in parsed.nodes) == 1, filename
        assert parsed.paths[next(i for i, (_, a) in enumerate(parsed.nodes) if "calculator-notes" in a.get("class", "").split())][-1][1].get("class") == "calc dash sample-calc"
        source_paragraphs = [path for (tag, a), path in zip(parsed.nodes, parsed.paths)
                             if tag == "p" and "segment-source" in a.get("class", "").split()]
        if lang == "es":
            segment_source = datasets[lang]["segmentSource"]
            assert len(source_paragraphs) == 1 and is_notes(source_paragraphs[0]), filename
            assert inside.count(segment_source) == 1 and segment_source not in outside, filename
            assert f'</dl><p class="segment-source">{html.escape(segment_source)}</p>' in visible, filename
        else:
            assert not source_paragraphs, filename
        # Every label from the content appears where the visitor can read it, exactly once in the markup or the model.
        for key in ("size-heading", "market-note", "result-status", "per-month", "hours-month", "annual-label", "annual-note",
                    "result-return", "departments-heading", "departments-intro", "include", "people-help", "cost-help",
                    "breakdown-heading", "breakdown-note", "reinvest-heading", "reinvest-body", "sizes-heading",
                    "limit-heading", "limit-hours", "limit-value", "scores-caption", "sources-heading",
                    "download-helper", "download-data", "consent", "submit"):
            assert html.escape(labels[key], quote=True) in visible or html.escape(labels[key], quote=False) in visible, (filename, key)
        visible_text = " ".join("".join(t for t, path in Calculator(source).text
                                      if not any(tag in ("script", "style") for tag, _ in path)).split())
        statements = ([labels["result-caution"],
                       "a written proposal or a written reason not to continue",
                       "If, for reasons on our side, your business process is not running in production in 4 months, you are not billed for the following month."]
                      if lang == "en" else [labels["result-caution"],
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
assert "input.value.trim() !== ''" in js and "if (!valid) { return; }" in js
assert "}, 400);" in js and "result-fits" in js and "labels['result-updated']" in js
for gone in ("calculatorVisible", "summaryObserver", "summary-showing", "path-horizon", "pathCaption"):
    assert gone not in js, gone
print("PASS: both currencies, all four samples, eight generated calculators, accessible controls and no-script figures.")
print("PASS: one rounding rule; the annual value comes from the unrounded monthly model.")
print("PASS: the result card leads; seven closed departments with include checkboxes and steppers; ranked bars; four steps.")
print("PASS: one closed methodology fold holds assumptions, formula, sizes, the nested upper limit and every source.")

# Run the actual site script for restored controls and source links outside the notes.
# The behavior fixture checks clicks, hash changes and restored hashes in both languages.
subprocess.run(["node", "tools/check_design_audit.mjs"], cwd=root, check=True)
print("PASS: JavaScript behavior includes the changed-control back/forward-cache case in both languages.")
print("PASS: source links and restored hashes open both folds, then focus and scroll to the source summary in both languages.")
