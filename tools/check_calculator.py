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
KEYS = ("technicalHours", "technicalValue", "savedHours", "savedValue", "annualValue")

print("Segment | Repetitive h/month | Technical MXN/month | Saved h/month | Saved MXN/month | Saved MXN/year")
for segment, company in build.CALC_COMPANIES.items():
    # Apply the brief's arithmetic independently to the data used by the build.
    repetitive = [n * 195.3 * score for n, score in zip(company["people"], (0.37, 0.60, 0.49, 0.57, 0.37, 0.45, 0.47))]
    saved = [n * 195.3 * rate for n, rate in zip(company["people"], (0.07, 0.07, 0.07, 0.14, 0.07, 0.07, 0.07))]
    technical_value = sum(h * c for h, c in zip(repetitive, company["costs"]))
    saved_value = sum(h * c for h, c in zip(saved, company["costs"]))
    values = (sum(repetitive), technical_value, sum(saved), saved_value, saved_value * 12)
    rounded = tuple(int(value + 0.5) for value in values)
    assert rounded == EXPECTED[segment], (segment, rounded)
    actual = build.calculator_totals(company["people"], company["costs"])
    assert all(math.isclose(actual[key], value, rel_tol=1e-12) for key, value in zip(KEYS, values)), segment
    assert sum(company["people"]) + company["frontline"] == company["staff"], segment
    print(segment, *(f"{value:,}" for value in rounded), sep=" | ")

EXPECTED_USD = {
    "micro": (473, 3008, 75, 508, 6090),
    "small": (939, 8893, 150, 1512, 18145),
    "mid": (7378, 65561, 1203, 10764, 129170),
    "enterprise": (60500, 646802, 9843, 106233, 1274800),
}
for segment, company in build.CALC_COMPANIES.items():
    mxn = build.calculator_totals(company["people"], company["costs"])
    usd = build.calculator_totals(company["people"], company["costs"], "USD")
    assert tuple(math.floor(usd[key] + 0.5) for key in KEYS) == EXPECTED_USD[segment]
    for key in ("technicalValue", "savedValue", "annualValue"):
        assert math.isclose(usd[key], mxn[key] / build.MXN_PER_USD, rel_tol=1e-12)
    print(segment, "USD", *(build.calculator_number(usd[key]) for key in KEYS), sep=" | ")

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
        ("es", "caio.html", "MXN", EXPECTED["mid"]),
        ("en", "en/caio.html", "USD", EXPECTED_USD["mid"]),
    ):
        source = (root / (prefix + filename)).read_text()
        calculator = source.split('<div class="calc dash sample-calc"', 1)[1].split('<dl class="sr-only exact-results">', 1)
        visible = calculator[0]
        parsed = Calculator(visible)
        # Exchange-rate and department assumptions retain their source precision.
        # Emitted money, hours, controls and proportional bars must not contain float noise.
        figures = re.sub(r'data-model="[^"]*"', '', calculator[0] + calculator[1].split('</dl>', 1)[0])
        figures = re.sub(r'<p class="small calc-rate">.*?</p>', '', figures)
        assert not re.search(r'\d+\.\d{3,}', figures), (prefix + filename, "excess figure precision")
        model_attr = next(a["data-model"] for tag, a in Calculator(source).nodes if "data-model" in a)
        model = json.loads(model_attr)
        assert all(round(c["salesMxn"], 2) == c["salesMxn"] for c in model["companies"].values())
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
        assert sources.count('<li>') == 27
        target = r'conditions(?:\.html)?#calculator' if lang == "en" else r'condiciones(?:\.html)?#calculadora'
        assert re.search(f'href="{target}"', source), filename
print("PASS: both currencies, all four samples, eight generated calculators, accessible controls and no-script figures.")

# This runs the actual site script against controls changed without input/change events.
subprocess.run(["node", "tools/check_design_audit.mjs"], cwd=root, check=True)
print("PASS: JavaScript behavior includes the changed-control back/forward-cache case in both languages.")
