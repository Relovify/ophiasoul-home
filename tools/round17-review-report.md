# Round 17 report

GR-186 · Ophiasoul site design-audit fixes, pages and hero

The changes stay in this worktree.
The runner must create the commit.
No file was published or sent.
No dependency was added.
No tracked file was deleted, renamed, or moved.

## Items 1 to 6

1. Home and CAIO use the same outlined package button in both languages and all three previews. Each priced button has a name span and a smaller price span. The quote button has one centred line. All buttons use an 80 px height and the full card width. Each border includes its card accent and the existing metallic rim gradient. Equal grid rows give the cards equal heights. Automatic top margins place the actions at the card bottoms. The offline checks cover all 16 package surfaces. Browser measurements of wrapping, height, and alignment remain unverified.
2. Each collapsed area now has the same definition-list structure and metric glyphs as its open readout. Three labels sit above three figures. The shared readout style centres them on the card field. The controller updates each figure separately. It does not join the summary with middle dots. The contract covers all seven areas on all eight calculators. The behavior check covers all four company samples and an excluded area in both languages.
3. The possible-path readout now has three separate items: month, hours, and monthly value. Each item has a label above its figure. The items centre and wrap as a group. The capacity-value caption remains visible. The controller updates the three figures separately. The existing exact-value attributes remain on the hours and value. The check retains the existing sample, horizon, pointer, keyboard, zero-total, and marker assertions.
4. The market note remains inside the calculator container. It now has centred text, internal padding, card background, muted ink, and the shared caption size. The exact Spanish and English sentences remain unchanged. The offline contract checks both sentences and their calculator parent.
5. The English home FAQ now reads: “Small business: 10–50 people · Middle market: USD 5M–100M annual revenue · Enterprise: over USD 100M.” The renderer uses the existing headcount and money tokens in the English dataset. It adds no figures. The Spanish renderer keeps its existing format. The new check requires the exact English sentence on all four home outputs. It forbids “not specified” in every built page.
6. The round 16 report left carousel playback, browser page weight, and form layout for browser review. The inherited offline form, privacy, document, carousel-controller, and motion contracts pass. They did not expose another offline defect to fix. Carousel playback remains unverified because `PLAYWRIGHT_CORE` is unset. Both required browser weight commands fail when the sandbox rejects the local server. Form clipping, art over fields, focus visibility, and phone or desktop playback still need browser review. This report does not claim a visual pass.

The visual review fails if package text overflows, button heights differ, or card actions fail to align within a row.
It also fails if a readout loses a figure or the footnote leaves the calculator field.

## Source and check files

| File | Change |
| --- | --- |
| `build.py` | Generate the shared package markup, collapsed metric lists, separate path figures, and the dataset-based English FAQ sentence. |
| `content/data/calculator-es-MX.json` | Replace the joined path template with its existing Spanish capacity-value caption. |
| `content/data/calculator-en-US.json` | Replace the joined path template with its existing English capacity-value caption. Keep all company figures. |
| `src/site.css` | Set equal package rows and button shapes. Add each card accent to the outlined border. Centre the collapsed metrics, path items, and market footnote. |
| `src/site.js` | Update collapsed metrics and path figures by their individual IDs. Keep the existing calculation and chart behavior. |
| `tools/check_calculator.py` | Match the new path container. Require the exact added collapsed glyph sequence. |
| `tools/check_design_audit.py` | Match the path container and the exact package labels without separator dots. Require the shared outlined package class. |
| `tools/check_design_audit.mjs` | Check the three live path figures and their exact values. Add live collapsed-summary checks in both languages. |
| `tools/check_round17.py` | Add five offline contracts for items 1 to 5. |
| `tools/round17-review-report.md` | Record items 1 to 6, changed assertions, changed files, and command receipts. |

## Built files

| File | Change |
| --- | --- |
| `assets/site.css` | Generate the shared styles from `src/site.css`. |
| `assets/site.js` | Generate the shared controller from `src/site.js`. |
| `index.html` | Generate Spanish package buttons. Keep the Spanish FAQ format. |
| `en/index.html` | Generate English package buttons and the exact FAQ sentence. |
| `caio.html` | Generate Spanish package buttons, collapsed metrics, path items, and the shorter data caption. |
| `en/caio.html` | Generate English package buttons, collapsed metrics, path items, and the shorter data caption. |
| `preview/light/index.html` | Generate the Spanish home light preview. |
| `preview/light/en/index.html` | Generate the English home light preview. |
| `preview/light/caio.html` | Generate the Spanish CAIO light preview. |
| `preview/light/en/caio.html` | Generate the English CAIO light preview. |
| `preview/dark/index.html` | Generate the Spanish home dark preview. |
| `preview/dark/en/index.html` | Generate the English home dark preview. |
| `preview/dark/caio.html` | Generate the Spanish CAIO dark preview. |
| `preview/dark/en/caio.html` | Generate the English CAIO dark preview. |
| `preview/mix/index.html` | Generate the Spanish home mix preview. |
| `preview/mix/en/index.html` | Generate the English home mix preview. |
| `preview/mix/caio.html` | Generate the Spanish CAIO mix preview. |
| `preview/mix/en/caio.html` | Generate the English CAIO mix preview. |

The build writes 67 outputs.
Only the 18 built files above changed bytes.
The source snapshot started after the first generator, controller, and dataset edits.
The generated-file comparison started before the build.
Git status could not read the parent repository metadata.

## Every changed assertion

| Check | Old | New |
| --- | --- | --- |
| Calculator path container | Match `<p id="path-readout" class="path-readout">(.*?)</p>`. | Match `<div id="path-readout" class="path-readout">(.*?</dl>)</div>`. Keep exact equality with the generated readout. |
| Calculator metric glyphs | Require `[people, cost, ceiling, saved, money]` in each area. | Require `[ceiling, saved, money, people, cost, ceiling, saved, money]`. The first three belong to the new collapsed readout. Keep every decorative-icon assertion. |
| Python design path fallback | Require the exact fallback inside a paragraph. | Require the exact fallback inside a div. Keep month 12, both horizons, and marker coordinates. |
| Python design package labels | Require the name and price joined by ` · `. | Require the same exact names and prices separated by a space in text content. The markup places them on separate lines. Keep the exact quote labels. |
| Python design package classes | No shared-class assertion. | Require exactly `cta cta-outline package-button` on each package action. |
| JavaScript path readout | Compare one joined text template after each interaction. | Compare the month, compact hours, and compact value separately. Also require the exact `data-exact` values for hours and money. Keep all existing interactions and marker checks. |
| JavaScript collapsed summaries | No direct live-figure parity check. | Require every summary figure to equal its open figure for all four samples in each language. Excluding an area must produce `0 h`, `0 h`, and `$0`. |
| New package contract | None. | Require all 16 surfaces, exact shared classes, one name span, the exact price span or no price span for quotes, 80 px button height, smaller price text, equal grid rows, bottom action margins, and all three accents. |
| New collapsed-area contract | None. | Require seven hidden definition lists on each calculator. Require three labels and figures, matching open values, label-before-figure order, and no middle dots. Forbid the old joined-summary update. |
| New path contract | None. | Require the exact three dataset labels, figure IDs, initial month, capacity caption, centred responsive items, card background, and no middle dots. |
| New market-note contract | None. | Require one exact language-specific note inside each calculator. Require centred caption text, muted ink, and internal padding. |
| New FAQ contract | None. | Require the exact requested English sentence. Forbid “not specified” in all built pages. |

No other persistent assertion changed.
The first calculator run failed because its old glyph count did not include the new collapsed metrics.
The updated exact count passes.
The offline wrappers replace only the browser weight call for their process.
They do not change the budget or any persistent assertion.

## Validation receipts

The following receipts include successful checks and blocked attempts.
Apple tool-launcher cache warnings did not stop the successful Python commands.
The direct browser failures remain failures.

The browser-only layout, touch, lead-payload, hero-symbol, and hero-transform checks did not run.
They require a browser environment.
The PDF check ran only in its offline mode.
These limits also apply to the remaining round 16 visual review.


The build passes.
The offline source-to-output check passes.
The nine Python unit suites pass 108 tests in total.
The calculator check also passes its dataset and generated-page contracts.
The JavaScript design check passes 31 behavior checks.
The remaining browser results stay blocked.

Receipt 1.

```sh
pwd && git status --short && rg --files -g 'AGENTS.md' -g '*round16*' -g 'build.py' -g 'tools/**' -g 'content/data/calculator-en-US.json'
```

BLOCKED. Exit 128. Git could not read its global configuration. The chained file search did not run.

Receipt 2.

```sh
rg --files -g 'AGENTS.md' -g '*round16*' -g 'build.py' -g 'tools/**' -g 'content/data/calculator-en-US.json'
```

PASS. Exit 0. Listed the build, calculator dataset, checks, and prior reports. Found no AGENTS.md.

Receipt 3.

```sh
GIT_CONFIG_GLOBAL=/dev/null git status --short
```

BLOCKED. Exit 128. Git could not read this worktree's parent repository metadata.

Receipt 4.

```sh
cat tools/round16-review-report.md tools/check_round16.py
```

Exit 0. Read the prior report and three contracts.

Receipt 5.

```sh
rg -n 'paquetes|package|not specified|annual sales|Valor ilustrativo|Automatizable|Modelo de México|middle|join\(' build.py
```

Exit 0. Located package, calculator, and FAQ renderers.

Receipt 6.

```sh
ls -la && cat content/data/calculator-en-US.json
```

Exit 0. Listed worktree and read the public calculator dataset.

Receipt 7.

```sh
sed -n '1760,1995p' build.py
```

Exit 0. Source inspection; see report findings.

Receipt 8.

```sh
sed -n '2017,2036p' build.py && sed -n '2115,2135p' build.py
```

Exit 0. Source inspection; see report findings.

Receipt 9.

```sh
rg -n 'package-card|package-cards|department-summary|path-readout|market-note|calculator-market|summary-figures' src/site.css src/site.js build.py tools
```

Exit 0. Source inspection; see report findings.

Receipt 10.

```sh
rg -n 'packages|paquetes|Dirección Operativa|Operational|Cotizar|Quote' content/index.md content/caio.md content/en/index.md content/en/caio.md
```

Exit 2. The two content/index.md paths do not exist. The search found the CAIO package lines. Later inspection used content/home.md and content/en/home.md.

Receipt 11.

```sh
sed -n '1,130p' tools/check_design_audit.py && cat tools/check_page_weight.py
```

Exit 0. Source inspection; see report findings.

Receipt 12.

```sh
sed -n '1590,1672p' build.py && sed -n '1950,1982p' build.py && rg -n 'def render_cta' build.py
```

Exit 0. Inspected renderer, CSS, or existing assertion.

Receipt 13.

```sh
sed -n '442,507p' src/site.js && sed -n '607,643p' src/site.js
```

Exit 0. Inspected renderer, CSS, or existing assertion.

Receipt 14.

```sh
sed -n '1250,1312p' src/site.css && sed -n '1358,1435p' src/site.css && rg -n 'cta-outline|cta-label|\.cta ' src/site.css
```

Exit 0. Inspected renderer, CSS, or existing assertion.

Receipt 15.

```sh
sed -n '390,424p' tools/check_calculator.py && sed -n '488,531p' tools/check_design_audit.py && sed -n '614,672p' tools/check_design_audit.py && sed -n '308,346p' tools/check_design_audit.mjs
```

Exit 0. Inspected renderer, CSS, or existing assertion.

Receipt 16.

```sh
rg -n 'company_sizes|not specified|Annual sales|pathReadout|path-readout|department-summary|summary-' tools/check* && rg -n 'package:' content/home.md content/en/home.md content/caio.md content/en/caio.md && sed -n '1,100p' tools/check_calculator_ux.mjs
```

Exit 0. Inspected renderer, CSS, or existing assertion.

Receipt 17.

```sh
sed -n '1533,1548p' build.py; sed -n '1583,1594p' build.py; sed -n '1290,1312p' src/site.css; sed -n '1363,1378p' src/site.css; sed -n '1423,1436p' src/site.css; rg -n 'cta-outline|cta-label|\.cta ' src/site.css; sed -n '400,415p' tools/check_calculator.py; sed -n '500,525p' tools/check_design_audit.py
```

Exit 0. Read exact CTA, readout, style, and assertion definitions.

Receipt 18.

```sh
sed -n '355,375p' src/site.css
```

Exit 0. Read style constraints and test entry points.

Receipt 19.

```sh
rg -n 'department-readout|\.calc.dash.sample-calc|pathTemplate|pathReadout|__main__|check_pages' src/site.css src/site.js build.py tools/check_calculator.py tools/check_content_guards.py
```

Exit 0. Read style constraints and test entry points.

Receipt 20.

```sh
sed -n '130,161p' tools/check_calculator_ux.mjs && sed -n '1,98p' tools/check_design_audit.mjs && sed -n '1,130p' tools/check_flow_labels.mjs
```

Exit 0. Read style constraints and test entry points.

Receipt 21.

```sh
rg -n 'withBrowser|playwright|--offline|__main__|unittest.main|subprocess.run' tools/*.py tools/*.mjs
```

Exit 0. Read style constraints and test entry points.

Receipt 22.

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib,json
root=Path.cwd()
base={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts}
Path('/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261211T192641Z-code-codex-gr-186-20261211t192641z-1b17/tmp/round17-baseline.json').write_text(json.dumps(base))
print('Saved baseline file hashes in the permitted run folder.')
PY
```

BLOCKED. Exit 1. The shell could not create the here-document temporary file. The hash script did not run.

Receipt 23.

```sh
python3 -c 'from pathlib import Path
import hashlib,json
root=Path.cwd()
base={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}
Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261211T192641Z-code-codex-gr-186-20261211t192641z-1b17/tmp/round17-baseline.json").write_text(json.dumps(base))
print("Saved file hashes before rebuilding generated outputs.")
'
```

PASS. Exit 0. Saved file hashes before rebuilding generated outputs.

Receipt 24.

```sh
sed -n '140,210p' tools/check_design_audit.mjs && cat tools/check_hero_symbol.py && cat tools/check_hero_transform.py
```

Exit 0. Read fixture event API and SVG check entry points.

Receipt 25.

```sh
python3 build.py
```

PASS. Exit 0. Wrote 67 outputs.

Receipt 26.

```sh
python3 tools/check_round17.py
```

PASS. Exit 0. All 5 tests pass.

Receipt 27.

```sh
node tools/check_design_audit.mjs
```

PASS. Exit 0. All 31 offline behavior checks pass.

Receipt 28.

```sh
python3 tools/check_calculator.py
```

FAIL. Exit 1. The exact old glyph assertion at line 553 expected five glyphs. The new collapsed readout adds three glyphs. The later run passes with the exact eight-glyph sequence.

Receipt 29.

```sh
sed -n '528,601p' tools/check_calculator.py
```

Exit 0. Inspected failing glyph assertion and remaining offline test requirements.

Receipt 30.

```sh
sed -n '1170,1305p' tools/check_design_audit.py && cat tools/check_content_guards.py
```

Exit 0. Inspected failing glyph assertion and remaining offline test requirements.

Receipt 31.

```sh
rg -n '^def |^class |assert|ArgumentParser' tools/hero_geometry.py tools/hero_wire.py
```

Exit 0. Inspected failing glyph assertion and remaining offline test requirements.

Receipt 32.

```sh
python3 build.py --check
```

BLOCKED. Exit 1. The browser weight step failed with listen EPERM: operation not permitted 127.0.0.1.

Receipt 33.

```sh
python3 tools/check_page_weight.py
```

BLOCKED. Exit 1. The local browser server failed with listen EPERM: operation not permitted 127.0.0.1.

Receipt 34.

```sh
python3 tools/check_calculator.py
```

PASS. Exit 0. Both datasets, all four samples, eight generated calculators, accessibility and no-script contracts, chart endpoints, notes, sources, and 31 nested behavior checks pass.

Receipt 35.

```sh
python3 tools/check_scroll_motion.py
```

PASS. Exit 0. All 5 tests pass.

Receipt 36.

```sh
python3 tools/check_site_motion.py
```

PASS. Exit 0. All 4 tests pass.

Receipt 37.

```sh
python3 tools/check_hero_motion.py
```

PASS. Exit 0. All 8 tests pass.

Receipt 38.

```sh
python3 tools/check_twin_parity.py
```

PASS. Exit 0. All 11 tests pass.

Receipt 39.

```sh
python3 tools/test_page_weight.py
```

PASS. Exit 0. All 9 tests pass.

Receipt 40.

```sh
python3 tools/check_round16.py
```

PASS. Exit 0. All 3 tests pass.

Receipt 41.

```sh
node tools/check_scroll_motion.mjs
```

PASS. Exit 0. All nine controller checks pass.

Receipt 42.

```sh
node tools/check_hero_matrix.mjs
```

PASS. Exit 0. Source and generated wire fixtures pass at phone, tablet, and wide sizes. These are offline fixtures.

Receipt 43.

```sh
node tools/check_request_twin.mjs
```

PASS. Exit 0. Both form contracts, six questions, 18 payload fields, validation, and fallback checks pass. Requests use stubs.

Receipt 44.

```sh
node tools/check_estimate_pdf.mjs --offline
```

PASS. Exit 0. Four PDFs pass. Each has embedded fonts, one Letter page, complete source items, and a link annotation.

Receipt 45.

```sh
node --check src/site.js
```

PASS. Exit 0. JavaScript syntax passes.

Receipt 46.

```sh
node --check assets/site.js
```

PASS. Exit 0. JavaScript syntax passes.

Receipt 47.

```sh
node tools/check_carousel_autoplay.mjs
```

BLOCKED. Exit 1. Discovered 61 built carousel pages. PLAYWRIGHT_CORE is unset.

Receipt 48.

```sh
python3 tools/check_design_audit.py
```

BLOCKED IN PART. Exit 1. Passed 54 of 55 tests. The remaining test expected a clean build check, but the browser weight gate failed with listen EPERM.

Receipt 49.

```sh
python3 -c 'from pathlib import Path
import hashlib,json
root=Path.cwd()
base=json.loads(Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261211T192641Z-code-codex-gr-186-20261211t192641z-1b17/tmp/round17-baseline.json").read_text())
changed=[]
for name,old in base.items():
 p=root/name
 if not p.exists(): raise SystemExit("Missing baseline path: "+name)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=old: changed.append(name)
print("\n".join(changed))
print("No baseline path was removed.")
'
```

PASS. Exit 0. Listed 22 changed baseline paths. No baseline path was removed.

Receipt 50.

```sh
python3 -c 'import sys,unittest; from unittest.mock import patch; sys.path.insert(0,"tools"); import check_content_guards as suite; test=unittest.defaultTestLoader.loadTestsFromModule(suite); checker=patch.object(suite.build,"check_pages",return_value=True); checker.start(); result=unittest.TextTestRunner(verbosity=2).run(test); checker.stop(); sys.exit(not result.wasSuccessful())'
```

PASS. Exit 0. All eight tests pass. Only the browser weight call uses a process-local stub.

Receipt 51.

```sh
rg -n 'check_pages|build.main|write_text|NamedTemporary' tools/check_design_audit.py
```

Exit 0. Confirmed the failed design assertion calls the browser weight gate.

Receipt 52.

```sh
python3 -c 'import sys,unittest; from unittest.mock import patch; sys.path.insert(0,"tools"); import check_design_audit as suite; test=unittest.defaultTestLoader.loadTestsFromModule(suite); checker=patch.object(suite.build,"check_pages",return_value=True); checker.start(); result=unittest.TextTestRunner(verbosity=2).run(test); checker.stop(); sys.exit(not result.wasSuccessful())'
```

PASS. Exit 0. All 55 tests pass. Only the browser weight call uses a process-local stub.

Receipt 53.

```sh
python3 -c 'import sys,build; from unittest.mock import patch; checker=patch.object(build,"check_pages",return_value=True); checker.start(); result=build.main(["--check"]); checker.stop(); sys.exit(result)'
```

PASS. Exit 0. All 142 blocks in 15 content pages pass readability checks. Every built page matches its content. Only the browser weight call uses a process-local stub.

Receipt 54.

```sh
python3 -c 'from pathlib import Path
import hashlib,json
root=Path.cwd()
base=json.loads(Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261211T192641Z-code-codex-gr-186-20261211t192641z-1b17/tmp/round17-baseline.json").read_text())
changed=set()
for name,old in base.items():
 p=root/name
 assert p.exists(), "Missing baseline path: "+name
 if hashlib.sha256(p.read_bytes()).hexdigest()!=old: changed.add(name)
expected=set(["caio.html","index.html","tools/check_design_audit.py","tools/check_design_audit.mjs","tools/check_calculator.py","preview/mix/caio.html","preview/mix/index.html","preview/mix/en/caio.html","preview/mix/en/index.html","preview/light/caio.html","preview/light/index.html","preview/light/en/caio.html","preview/light/en/index.html","preview/dark/caio.html","preview/dark/index.html","preview/dark/en/caio.html","preview/dark/en/index.html","en/caio.html","en/index.html","assets/site.css","assets/site.js","src/site.css"])
assert changed==expected, sorted(changed^expected)
current={str(p.relative_to(root)) for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}
assert current-set(base)=={"tools/check_round17.py","tools/round17-review-report.md"}, sorted(current-set(base))
print("PASS: no baseline path was removed; exactly 22 baseline paths changed; exactly two report/check files were added.")
print("Four source paths changed before this baseline: build.py, src/site.js, and the two calculator datasets.")
print("Eighteen built outputs changed: sixteen HTML files and two shared assets.")
'
```

PASS. Exit 0. No baseline file was removed. Exactly 22 baseline paths changed. Exactly two check/report files were added. Four source paths changed before the baseline. Eighteen built outputs changed.

