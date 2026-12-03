#!/usr/bin/env python3
"""Check all four samples against the brief and print their rounded MXN totals."""
import sys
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
    assert tuple(actual[key] for key in KEYS) == values, segment
    assert sum(company["people"]) + company["frontline"] == company["staff"], segment
    print(segment, *(f"{value:,}" for value in rounded), sep=" | ")
print("PASS: all four samples equal the expected totals.")
