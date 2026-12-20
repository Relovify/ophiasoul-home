#!/usr/bin/env python3
"""The AI curve on /caio: its rows are exactly METR's 15 rows in the data file, and it shows no other time value.

Reads the built pages (Spanish, English and every preview ground) and content/data/metr-time-horizons.json.
Formatting is re-derived here, not imported from build.py, so a build mistake cannot hide itself.
"""
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import json
import math
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "content" / "data" / "metr-time-horizons.json").read_text(encoding="utf-8"))
PAGES = [prefix + lang + "caio.html" for prefix in ("", "preview/light/", "preview/dark/", "preview/mix/") for lang in ("", "en/")]
TICKS = {6: "6 min", 60: "1 h", 480: "8 h", 2400: "40 h"}


def shown(minutes, unit):
    value = minutes if unit == "min" else minutes / 60
    if unit == "h" and value < 10:
        return "%.1f" % (math.floor(value * 10 + 0.5) / 10)
    return "{:,}".format(math.floor(value + 0.5))


def unit_of(minutes):
    return "min" if minutes < 60 else "h"


class Section(HTMLParser):
    """The curve section's nodes: tag, attributes, the text directly inside, and which svg/table holds them."""
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.stack, self.nodes, self.text = [], [], []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        node = {"tag": tag, "attrs": dict(attrs), "text": "", "parents": list(self.stack)}
        self.nodes.append(node)
        if tag not in ("circle", "line", "path", "br", "img", "input", "meta", "link"):
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.nodes.append({"tag": tag, "attrs": dict(attrs), "text": "", "parents": list(self.stack)})

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if self.stack:
            self.stack[-1]["text"] += data
        self.text.append(data)


def section(page):
    source = (ROOT / page).read_text(encoding="utf-8")
    match = re.search(r'<section [^>]*\bid="curva"[^>]*>.*?</section>', source, re.S)
    assert match, f"{page}: no curva section"
    return source, match.group(0)


class AiCurveChecks(unittest.TestCase):
    def test_data_file_is_metrs_fifteen_rows_with_source_and_date(self):
        self.assertEqual(len(DATA["models"]), 15)
        self.assertEqual(DATA["publisher"], "METR")
        self.assertEqual(DATA["post_url"], "https://metr.org/blog/2026-11-20-q4-2026-capability-update/")
        self.assertTrue(DATA["data_url"].startswith("https://metr.org/assets/images/q4-2026-capability-update/"))
        self.assertRegex(DATA["fetched"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(DATA["license"], "CC BY 4.0")
        self.assertEqual([m["released"] for m in DATA["models"]], sorted(m["released"] for m in DATA["models"]))
        self.assertEqual(sum(not m["frontier"] for m in DATA["models"]), 3)

    def test_section_sits_after_the_calculator_and_before_the_packages(self):
        for page in PAGES:
            source, _ = section(page)
            ids = re.findall(r'<section [^>]*\bid="([^"]+)"', source)
            self.assertEqual(ids[ids.index("calc") + 1], "curva", page)
            self.assertEqual(ids[ids.index("curva") + 1], "paquetes", page)

    def test_both_drawings_and_the_table_hold_exactly_the_data_rows(self):
        expected = [(m["model"], m["released"], m["horizon_minutes"], m["horizon_minutes_low_95"],
                     m["horizon_minutes_high_95"], m["frontier"]) for m in DATA["models"]]
        axis_max = DATA["longest_task_minutes"]
        for page in PAGES:
            _, html = section(page)
            nodes = Section(html).nodes
            svgs = [n for n in nodes if n["tag"] == "svg" and "curve-chart" in n["attrs"].get("class", "")]
            self.assertEqual(len(svgs), 2, page)
            for svg in svgs:
                a = svg["attrs"]
                self.assertEqual(float(a["data-axis-max"]), axis_max)
                lo, x0, x1 = float(a["data-axis-min"]), float(a["data-x0"]), float(a["data-x1"])
                rows = [n for n in nodes if n["tag"] == "g" and svg in n["parents"] and "curve-row" in n["attrs"].get("class", "")]
                got = [(r["attrs"]["data-model"], r["attrs"]["data-released"], float(r["attrs"]["data-minutes"]),
                        float(r["attrs"]["data-low"]), float(r["attrs"]["data-high"]), r["attrs"]["data-frontier"] == "true")
                       for r in rows]
                self.assertEqual(got, expected, page)
                for row, m in zip(rows, DATA["models"]):
                    inside = [n for n in nodes if row in n["parents"]]
                    dot = [n for n in inside if n["tag"] == "circle"]
                    self.assertEqual(len(dot), 1)
                    self.assertEqual("curve-dot-open" in dot[0]["attrs"]["class"], not m["frontier"], m["model"])
                    want = x0 + (x1 - x0) * math.log(m["horizon_minutes"] / lo) / math.log(axis_max / lo)
                    self.assertAlmostEqual(float(dot[0]["attrs"]["cx"]), want, delta=0.06)
                    unit = unit_of(m["horizon_minutes"])
                    name = next(n for n in inside if n["tag"] == "text" and "curve-name" in n["attrs"]["class"])
                    self.assertEqual(name["text"], f'{m["model"]} · {shown(m["horizon_minutes"], unit)} {unit}')
                    past = [n for n in inside if n["tag"] == "text" and "curve-past" in n["attrs"]["class"]]
                    arrows = [n for n in inside if n["tag"] == "path" and "curve-arrow" in n["attrs"]["class"]]
                    if m["horizon_minutes_high_95"] > axis_max:
                        self.assertEqual([p["text"] for p in past], [f'{shown(m["horizon_minutes_high_95"], unit)} {unit}'])
                        self.assertEqual(len(arrows), 1)
                    else:
                        self.assertEqual((past, arrows), ([], []))
                    lines = [n for n in inside if n["tag"] == "line"]
                    left = min(float(n["attrs"]["x1"]) for n in lines)
                    want_low = x0 + (x1 - x0) * math.log(m["horizon_minutes_low_95"] / lo) / math.log(axis_max / lo)
                    self.assertAlmostEqual(left, want_low, delta=0.06)
                ticks = [n for n in nodes if svg in n["parents"] and n["tag"] == "text" and "data-minutes" in n["attrs"]]
                self.assertEqual({int(t["attrs"]["data-minutes"]): t["text"] for t in ticks}, TICKS)
            table = [n for n in nodes if n["tag"] == "tr" and "data-model" in n["attrs"]]
            self.assertEqual([t["attrs"]["data-model"] for t in table], [m["model"] for m in DATA["models"]], page)
            for tr, m in zip(table, DATA["models"]):
                unit = unit_of(m["horizon_minutes"])
                cells = [n for n in nodes if tr in n["parents"] and n["tag"] in ("td", "th")]
                times = [n for n in nodes if tr in n["parents"] and n["tag"] == "time"]
                self.assertEqual(times[0]["attrs"]["datetime"], m["released"])
                self.assertEqual(cells[2]["text"], f'{shown(m["horizon_minutes"], unit)} {unit}')
                self.assertEqual(cells[3]["text"], f'{shown(m["horizon_minutes_low_95"], unit)}–{shown(m["horizon_minutes_high_95"], unit)} {unit}')

    def test_no_number_outside_the_data_file(self):
        values = set()                                           # every time value: METR's minutes and months
        for m in DATA["models"]:
            unit = unit_of(m["horizon_minutes"])
            for key in ("horizon_minutes", "horizon_minutes_low_95", "horizon_minutes_high_95"):
                values.add(shown(m[key], unit))
        trend = DATA["frontier_trend"]
        for key in ("doubling_months", "doubling_months_low_95", "doubling_months_high_95"):
            values.add("%.1f" % (math.floor(trend[key] * 10 + 0.5) / 10))
        allowed = values | {"15"}                                # and the number of models, in the chart's label
        for m in DATA["models"]:
            allowed.update(str(int(part)) for part in m["released"].split("-"))
        allowed.update(str(int(part)) for part in DATA["published"].split("-"))
        allowed.add("4.0")                                       # CC BY 4.0, the licence in the data file
        self.assertIn("CC BY 4.0", DATA["license"])
        for page in PAGES:
            _, html = section(page)
            labels = " ".join(re.findall(r'aria-label="([^"]*)"', html))
            # the axis ticks are gridlines, not data: test_both_drawings… holds them to 6 min, 1 h, 8 h and 40 h
            week = re.findall(r'<text class="curve-tick curve-tick-note"[^>]*>([^<]*)</text>', html)
            self.assertEqual(len(week), 2, page)
            visible = re.sub(r'<text class="curve-tick[^"]*"[^>]*>[^<]*</text>', " ", html)
            visible = unescape(re.sub(r"<[^>]+>", " ", visible)) + " " + unescape(labels)
            for name in sorted((m["model"] for m in DATA["models"]), key=len, reverse=True):
                visible = visible.replace(name, " ")          # model names carry version numbers, not values
            for match in re.finditer(r"(?<![A-Za-z\d])(\d+(?:[.,]\d+)*)(%?)", visible):
                number, percent = match.groups()
                if percent:
                    self.assertIn(number, ("50", "95"), f"{page}: {number}% is not METR's horizon or interval level")
                    continue
                where = f"{page}: «{visible[max(0, match.start() - 30):match.end() + 10]}» is not from the data file"
                if re.match(r"\s?(?:min|h|hours?|horas?|months|meses)\b", visible[match.end():]):
                    self.assertIn(number, values, where)        # a time value: never a date part or a count
                else:
                    self.assertIn(number, allowed, where)

    def test_static_and_no_forecast(self):
        for page in PAGES:
            source, html = section(page)
            self.assertNotRegex(html, r"<animate|@keyframes|transition|projection|proyecci")
            # the older TH1.1-only figures (another task suite) stay off this chart; 5.9 h is also GPT-5.4's
            # combined-suite value, so the names carry the test, and the number test above holds every value
            for old in ("17.4", "Mythos", "GPT-5.2"):
                self.assertNotIn(old, html, f"{page}: {old}")
            self.assertIn('href="https://metr.org/blog/2026-11-20-q4-2026-capability-update/"', html)
            self.assertIn("CC BY 4.0", html)
            self.assertEqual(len(re.findall(r'<details class="fold curve-table-fold"', html)), 1)


if __name__ == "__main__":
    unittest.main()
