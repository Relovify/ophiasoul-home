# Home and AI Leadership review, round 15

The change stays in this worktree.
The build writes all HTML.
No tracked file was deleted, renamed, or moved.
No dependency was added.
No service was contacted.
No git write command was run.
The runner must create the commit.

## Items 1 to 27

1. `build.py` now renders three outcome articles without buttons or chevrons. `src/site.js` no longer closes them. `src/site.css` centres their icons, headings, and descriptions. Each article uses `float-card`.
2. `src/site.css` uses a wrapping flex row for the process caption. Each word has a maximum width and can wrap. The row keeps an 8 px horizontal gap. Browser layout from 320 px to 1920 px remains unverified.
3. `src/site.css` uses `rgba(113, 122, 184, .65)` for light progress lines and floating accents. Dark sections keep `#4B5BFF`. Link text keeps its existing contrast colours.
4. `src/site.css` rotates hero gears with the existing `gear-turn` animation at 180 seconds. The blue ring turns in reverse at 240 seconds. `src/site.js` slows the blue field clock to 45 percent and reduces its alpha. The hero canvas also has lower opacity. Rotation runs only when reduced motion is off.
5. `src/site.css` centres the home steps. A small light travels along the connector. The layout uses a horizontal connector on wide screens and vertical connectors on phones. `src/site.js` pauses the light outside the viewport and in hidden tabs. Reduced motion disables it.
6. `build.py` adds `float-card` to all nine capability tiles. `src/site.css` centres each icon and label. The approved icon drawings and selection controls stay intact.
7. All four requested content files now hold the package button labels and provisional prices. `build.py` reads the labels from each package directive. `src/site.css` gives the three floating cards gold, blue, and teal tints. The third button says “Cotizar” or “Request a quote”. Each price occurs once per content file. James must confirm the prices before deployment.
8. `content/home.md` now says “Ver Dirección de IA”. `content/en/home.md` now says “See AI Leadership”. The targets stay the same.
9. `build.py` gives each home FAQ row `float-card`. `src/site.css` removes the rules and adds space between rows.
10. Both home content files place the guarantee link in its own paragraph. `src/site.css` sets this link one type step below the answer.
11. Both home content files use “Checklist” in its own paragraph. They remove the free-access sentence. The same smaller link style applies.
12. The home content files use `{company-sizes}`. `build.py` reads the three larger segments from the matching calculator JSON. Spanish shows MXN 4–95 M, MXN 95–1,900 M, and more than MXN 1,900 M. English shows the supplied middle-market and enterprise ranges. The English small-business record has no annual-sales figure. The page states “annual sales not specified”. This part cannot show three English sales ranges without new source data.
13. Both home content files put “Preguntas” or “Questions” in its own paragraph after the writing prompt.
14. `src/site.css` reduces flags from 27 × 18 px to 18 × 12 px. The 44 × 44 px targets remain.
15. `build.py` defines each footer tagline once in `FOOTER_TAGLINES`. The Spanish line now says “Tu tiempo vuelve a ser tuyo. Para estar con los tuyos.” The English line stays the same. The build also updates standalone footers.
16. `build.py` maps existing footer labels to the five requested names in each language. It changes labels only. It preserves link targets and page headings.
17. No matching long “Ver Dirección…” body link existed in either caio source. The shared footer now uses the shorter name. `build.py` and `src/site.css` give caio middle sections soft gradients and raised divisions.
18. `src/site.css` sizes company icons to 58 percent of their circles. It centres names and tokens below the circles in every selection state.
19. `src/site.css` centres lever labels and readouts. It adds space before the numbers. Number fields use white with dark ink. Lever surrounds use a soft tinted gradient.
20. `build.py` puts each area amount and percentage in separate spans. It removes their middle dot. `src/site.css` uses separate rows, stronger amounts, and more spacing.
21. `src/site.css` gives the automatable result its own gradient and spacing. Its total-hours bar fills on entry. The area bars also fill on entry. `src/site.js` retains completed fills after exit. Reduced motion shows the complete bars immediately.
22. `build.py` uses “Mi estimación” and “My estimate”. `src/site.css` gives this button a `#3F4FF0` fill and white text. The contrast check measures 5.85:1. Hover contrast measures 7.32:1.
23. `src/site.css` centres the possible-path block. It increases the chart height from 220 px to 300 px. It enlarges milestone numbers and the live readout. It separates the smaller explanatory caption below them.
24. `build.py` splits calculator notes into floating Definitions, Assumptions, and Limits sections. `src/site.css` centres them and separates headings, definitions, and footnotes. Source links and nested folds remain functional.
25. Both caio content files use the same content-driven package format as home. The guarantee note and its Conditions link now sit below the cards in smaller text.
26. `build.py` replaces the three diagram dots and six timeline dots with distinct Lucide drawings. `src/site.css` draws them once and adds quiet travelling light. `src/site.js` observes this section for entry and visibility. Reduced motion keeps the drawings complete and stops the travelling light.
27. Both caio content files put “6 preguntas” or “6 questions” in its own paragraph.

## Source files

| File | Change |
| --- | --- |
| `content/home.md` | Spanish package prices, short link labels, compact sales directive, and separate FAQ and agenda links. |
| `content/en/home.md` | English twin of the same changes, with USD package prices. |
| `content/caio.md` | Spanish package labels and prices, plus the separate “6 preguntas” link. |
| `content/en/caio.md` | English twin with USD prices and the separate “6 questions” link. |
| `build.py` | Shared footer copy, package parsing, always-visible outcomes, dataset-driven sales, separate result cells, floating note groups, and Lucide timelines. It also builds the new section classes. |
| `src/site.css` | Reusable floating cards, gradients, centred layouts, quieter blue, larger calculator figures, and motion rules. |
| `src/site.js` | Removed outcome toggles. Added visibility controls for connectors and fills. Reduced hero blue motion. |
| `tools/check_design_audit.py` | Exact checks for the changed layout and labels. Added checks for items 10, 11, 13, 15, 16, and 22. |
| `tools/check_design_audit.mjs` | Visible-outcome checks and a new viewport lifecycle test. |
| `tools/check_content_guards.py` | Updated the numeric-loss fixture. Added a package-price-field regression test. |
| `tools/check_scroll_motion.py` | Visible-outcome assertions and exact Lucide diagram assertions. |
| `tools/check_scroll_motion.mjs` | Updated icon-section selector and assertions for removed outcome controls. |
| `tools/check_site_motion.py` | Exact animation set now includes the three connector animations. |
| `tools/check_calculator.py` | Requires the diagram's new floating parent and its original fold-body grandparent. |
| `tools/round15-review-report.md` | This report. |

The build regenerates `assets/site.css`, `assets/site.js`, and the HTML listed below.
It also writes the existing generated logo sprite, hero mask, robots file, and sitemap.
Those additional outputs have no requested design change.
The build writes 67 outputs in total.

## Assertion changes

| Check | Old assertion | New assertion |
| --- | --- | --- |
| `build.py`, home guard | Three expanded outcome buttons. | Zero outcome buttons and exactly three floating outcome articles. |
| `build.py`, number guard | Every Spanish digit string must occur in English. | The same rule applies. Only a price in the explicit package button field is excluded on the four named content pages. The currency must match the page language. Numbers in other fields still fail. The guard contains no price figures. |
| Design audit, package cards | Match `package-card`; forbid all price text. | Match `package-card float-card`; require the exact three CTA labels and prices for each language. |
| Design audit, home company size | Require the old single medium-company sentence. | Require the exact rendered sales text from the matching calculator dataset. |
| Design audit, footer tagline | Require the old Spanish tagline. | Require the new exact Spanish tagline and the unchanged English tagline. |
| Design audit, footer labels | No exact mapping check. | Check every existing footer target against the five exact labels for its language. |
| Design audit, outcomes | Require three expanded buttons. | Require zero buttons, three floating cards, source headings, and visible source descriptions. |
| Design audit, outcome focus | Require `.outcome-toggle:focus-visible, .tag:focus-visible`. | Require `.tag:focus-visible`; forbid dead outcome-toggle CSS. |
| Design audit, process caption | Three fixed grid columns, at least 8 px gap, and no wrapping. | Wrapping flex row, centred alignment, exact `4px 8px` gap, and safe word wrapping. The existing 12–14 px font assertion stays. |
| Design audit, floating accent | Require `#4B5BFF` on each theme. | Require the exact softer RGBA value on light ground. Keep the exact dark value. |
| Design audit, icon animations | Exactly two entry rules, each with the original stagger expression. | Exactly three entry rules. Keep the original home expressions. Require the exact fallback stagger expression for the new timeline icons. All stay finite. |
| Design audit, notes | Require top border and 16 px top padding. | Forbid the border. Require 20 px padding, centred text, and a 20 px group gap. |
| Design audit, path | Require 220 px chart height. | Require 300 px chart height. Keep one height rule and all existing chart and DOM-order checks. |
| Design audit, FAQ links | No exact standalone-link check. | Require each exact link label, target, paragraph, and smaller type. Forbid both removed free-access sentences. Require seven floating FAQ rows. |
| Design audit, agenda links | No exact standalone-link check. | Require each exact home and caio label in a separate paragraph after the writing prompt, in all eight twins and themes. |
| Design audit, estimate button | No exact blue-button check. | Require the exact ES/EN labels, `#3F4FF0`, white text, and AA contrast for normal and hover states. |
| JS design audit, outcomes | Require three expanded outcome controls. | Require zero controls and three floating outcome cards. Keep nine capability icons and six progress drawings. |
| JS design audit, viewport motion | No fixture. | Require observation, entry state, pause on exit, retained completed fills, hidden-tab pause, and visible-tab resume. The controller must not hide target content. |
| Content guards, lost-number fixture | Change English “MXN 95 to” to “MXN 96 to”; require missing 95. | Change English “Months 2 and 3” to “Months 2 and 9”; require missing 3. The old sentence no longer exists. |
| Content guards, price exceptions | No fixture. | A price-only content edit can pass. MXN 138,750 outside the package button field must fail, including on a home page. |
| Python scroll check, outcomes | Inspect expanded controls and their visible panels. | Require zero controls and exactly three visible, non-empty panels. |
| Python scroll check, diagram | Radius-9 circle gaps inside the same metal gradient. | 48-unit Lucide-node gaps inside that gradient. Require three group nodes, three glyphs, and one travelling-light path. |
| JS scroll check, outcomes | Click each control to open and close a panel. | Require visible panels and no click handler. Keep the assertion that no extra outcome motion controller exists. |
| JS scroll check, section lookup | Home-only recorrido selector. | The exact selector also includes the caio recorrido section. |
| Site motion, allowed names | Ten existing animation names. | The same names plus exactly `step-light`, `step-light-down`, and `flow-light`. |
| Calculator, diagram parent | Immediate parent is `fold-body`. | Immediate parent is `note-section float-card`; grandparent is `fold-body`. |

No other assertion was loosened.

## Validation receipts

Final results and exact commands follow below.

## Remaining work and failure conditions

The sandbox blocks the browser checks' local server.
The exact error is `listen EPERM: operation not permitted 127.0.0.1`.
The browser page-weight budget has no measured result.
The 320–1920 px layout and rendered motion still need browser review.
Caption overlap, clipped circles, or light that runs offscreen would fail that review.
The offline checks do not prove browser geometry.

The English small-business dataset needs an annual-sales range to complete item 12 in full.
The current page reports the missing figure explicitly.
James must confirm the provisional prices before deployment.
This run did not deploy or create a commit.


## Commands and results

The commands below name the checks themselves.
Shell redirection only captured their output.
The offline wrappers replace the browser page-weight call for that process only.
They do not change the checked files or the real page-weight gate.

| Command | Result |
| --- | --- |
| `python3 build.py` | PASS. Final build wrote 67 outputs. The first build found an icon renderer applied to another steps page. The renderer is now scoped to caio. |
| `python3 build.py --check` | BLOCKED. Exit 1. The browser server failed with `listen EPERM: operation not permitted 127.0.0.1`. |
| `python3 tools/check_page_weight.py` | BLOCKED. Exit 1. The same local-server error prevents browser response accounting. |
| `python3 tools/check_design_audit.py` | The initial direct run failed 9 assertions. It included stale assets and the blocked browser gate. The changed assertions and styles were corrected. The final isolated offline run below passes all 55 tests. |
| `python3 tools/check_calculator.py` | PASS. Both datasets, four sizes, eight generated calculators, totals, paths, controls, sources, and restored state. The first run found the intentional diagram-parent change. |
| `python3 tools/check_scroll_motion.py` | PASS. 5 tests. |
| `python3 tools/check_site_motion.py` | PASS. 4 tests. |
| `python3 tools/check_hero_motion.py` | PASS. 8 tests. This also runs the offline matrix fixture. |
| `python3 tools/check_twin_parity.py` | PASS. 11 tests. |
| `python3 tools/test_page_weight.py` | PASS. 9 response-accounting tests. These tests do not measure the site in a browser. |
| `node tools/check_design_audit.mjs` | PASS. 29 behavior checks. The first run found an unnecessary observer construction with no targets. The controller now checks target count. |
| `node tools/check_scroll_motion.mjs` | PASS. 9 controller checks. |
| `node tools/check_hero_matrix.mjs` | PASS. Source and generated canvas fixtures pass for phone, tablet, and wide layouts. |
| `node tools/check_request_twin.mjs` | PASS. Form constraints, language parity, validation gates, fallback behavior, and stubbed payloads. No network request ran. |
| `node tools/check_estimate_pdf.mjs --offline` | PASS. Four PDFs. Both languages and both horizons have one Letter page, embedded fonts, complete source items, and a link annotation. |
| `node --check src/site.js` | PASS. Exit 0. |
| `node --check assets/site.js` | PASS. Exit 0. |

The first parallel guard run exposed shared temporary-file fixtures.
The final guard suites run separately.
The temporary fixtures caused the intermediate failures.
No assertion was removed to resolve those failures.

Exact design-offline command:

```sh
python3 -c 'import sys, unittest; from unittest.mock import patch; sys.path.insert(0,"tools"); import check_design_audit as suite; test = unittest.defaultTestLoader.loadTestsFromModule(suite); checker = patch.object(suite.build,"check_pages",return_value=True); checker.start(); result = unittest.TextTestRunner(verbosity=2).run(test); checker.stop(); sys.exit(not result.wasSuccessful())'
```

Result: PASS. 55 tests.

Exact guards-offline command:

```sh
python3 -c 'import sys, unittest; from unittest.mock import patch; sys.path.insert(0,"tools"); import check_content_guards as suite; test = unittest.defaultTestLoader.loadTestsFromModule(suite); checker = patch.object(suite.build,"check_pages",return_value=True); checker.start(); result = unittest.TextTestRunner(verbosity=2).run(test); checker.stop(); sys.exit(not result.wasSuccessful())'
```

Result: PASS. 8 tests. This final run includes the content-only price-edit check.

Exact source-to-output consistency command:

```sh
python3 -c 'import sys, build; from unittest.mock import patch; checker=patch.object(build,"check_pages",return_value=True); checker.start(); result=build.main(["--check"]); checker.stop(); sys.exit(result)'
```

Result: PASS. 142 blocks pass the readability rules. Every built page matches its content file. The browser call alone was replaced for this offline check.

The direct browser checks keep their failure result.
An offline pass does not establish a page-weight pass.

Exact scope and contrast command:

```sh
python3 -c 'from pathlib import Path
import json,hashlib,re,sys
sys.path.insert(0,"tools")
from check_scroll_motion import contrast
saved=json.loads(Path(".round15-baseline.json").read_text())
changed=[]
counts=[0,0]
old_labels={"Privacidad":"Aviso de privacidad","Dirección de IA":"Dirección de IA y diseño de sistemas","Conócenos":"Quién está detrás","Metodología":"Cómo trabajamos","Privacy":"Privacy notice","AI Leadership":"AI Systems Leadership and Design","About us":"Who'\''s behind it","Methodology":"How we work"}
for name,digest in saved.items():
 p=Path(name)
 if name.startswith("content/"):
  raw=p.read_bytes(); counts[0]+=1
 else:
  body=re.search(r"<main\\b.*?</main>",p.read_text(),re.S)
  if body is None: body=re.search(r"<main\b.*?</main>",p.read_text(),re.S)
  body=body[0]
  def reverse(m):
   footer=m[0].replace("Tu tiempo vuelve a ser tuyo. Para estar con los tuyos.","Tu tiempo vuelve a ser tuyo. Estar presente para los tuyos.")
   return re.sub(r'\''(<a\b[^>]*>)([^<]+)(</a>)'\'',lambda a:a[1]+old_labels.get(a[2],a[2])+a[3],footer)
  body=re.sub(r'\''<(?:footer|div) class="foot"[\s\S]*?(?:</footer>|(?=</main>))'\'',reverse,body)
  raw=body.encode(); counts[1]+=1
 if hashlib.sha256(raw).hexdigest()!=digest: changed.append(name)
print("Protected source files:",counts[0],"; standalone main bodies:",counts[1],"; changes outside shared footers:",changed)
print("Estimate button contrast:",round(contrast("#FFFFFF","#3F4FF0"),2),":1; hover:",round(contrast("#FFFFFF","#3342D4"),2),":1")
assert not changed
'
```

Result: PASS. All 11 protected content files match their original hashes.
All 5 standalone main bodies match after reversing only the requested footer labels and tagline.
The first raw body-hash comparison flagged the three pages whose footer sits inside `main`.
The footer-aware comparison passes.
Normal button contrast is 5.85:1.
Hover contrast is 7.32:1.

Exact asset-size command:

```sh
python3 -c 'from pathlib import Path; import gzip, json; print(json.dumps({str(p):{"bytes":p.stat().st_size,"gzip_bytes":len(gzip.compress(p.read_bytes(),mtime=0))} for p in (Path("assets/site.css"),Path("assets/site.js"),Path("index.html"),Path("caio.html"))}))'
```

Result:

| File | Bytes | Gzip bytes |
| --- | ---: | ---: |
| `assets/site.css` | 90,096 | 18,451 |
| `assets/site.js` | 66,852 | 18,703 |
| `index.html` | 53,930 | 7,749 |
| `caio.html` | 140,110 | 21,913 |

These sizes exclude images and fonts.
They are not a substitute for the browser page-weight result.

Read-only git checks:

```sh
git status --short
env GIT_CONFIG_GLOBAL=/dev/null TMPDIR="$PWD" git status --short
```

Both failed.
The first could not read the global git configuration.
The second could not access the linked worktree metadata.
No git write command ran.


## Rebuilt HTML, file by file

The following 61 HTML outputs were rebuilt from the builder.
Some outputs can remain byte-identical when they have no affected shared copy.

| File | Scope |
| --- | --- |
| `aviso-de-privacidad.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/aviso-de-privacidad.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/aviso-de-privacidad.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/aviso-de-privacidad.html` | Shared header and footer. Page body copy stays unchanged. |
| `caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `preview/light/caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `preview/dark/caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `preview/mix/caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `condiciones.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/condiciones.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/condiciones.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/condiciones.html` | Shared header and footer. Page body copy stays unchanged. |
| `en/privacy-notice.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/en/privacy-notice.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/en/privacy-notice.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/en/privacy-notice.html` | Shared header and footer. Page body copy stays unchanged. |
| `en/caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `preview/light/en/caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `preview/dark/en/caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `preview/mix/en/caio.html` | Calculator, packages, sections, and timeline. Shared header and footer. |
| `en/conditions.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/en/conditions.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/en/conditions.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/en/conditions.html` | Shared header and footer. Page body copy stays unchanged. |
| `en/how-we-work.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/en/how-we-work.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/en/how-we-work.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/en/how-we-work.html` | Shared header and footer. Page body copy stays unchanged. |
| `en/index.html` | Home content and design changes. Shared header and footer. |
| `preview/light/en/index.html` | Home content and design changes. Shared header and footer. |
| `preview/dark/en/index.html` | Home content and design changes. Shared header and footer. |
| `preview/mix/en/index.html` | Home content and design changes. Shared header and footer. |
| `en/ai-vendor-checklist.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/en/ai-vendor-checklist.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/en/ai-vendor-checklist.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/en/ai-vendor-checklist.html` | Shared header and footer. Page body copy stays unchanged. |
| `en/about.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/en/about.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/en/about.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/en/about.html` | Shared header and footer. Page body copy stays unchanged. |
| `explicacion-consultoria.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/explicacion-consultoria.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/explicacion-consultoria.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/explicacion-consultoria.html` | Shared header and footer. Page body copy stays unchanged. |
| `index.html` | Home content and design changes. Shared header and footer. |
| `preview/light/index.html` | Home content and design changes. Shared header and footer. |
| `preview/dark/index.html` | Home content and design changes. Shared header and footer. |
| `preview/mix/index.html` | Home content and design changes. Shared header and footer. |
| `lista-de-verificacion.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/lista-de-verificacion.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/lista-de-verificacion.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/lista-de-verificacion.html` | Shared header and footer. Page body copy stays unchanged. |
| `quien-esta-detras.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/light/quien-esta-detras.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/dark/quien-esta-detras.html` | Shared header and footer. Page body copy stays unchanged. |
| `preview/mix/quien-esta-detras.html` | Shared header and footer. Page body copy stays unchanged. |
| `404.html` | Shared header and footer. Page body copy stays unchanged. |
| `solicitud.html` | Shared header and footer. Page body copy stays unchanged. |
| `en/request.html` | Shared header and footer. Page body copy stays unchanged. |
| `cuestionario-clickfocus.html` | Shared header and footer. Page body copy stays unchanged. |
| `questionnaire-joe-sampson.html` | Shared header and footer. Page body copy stays unchanged. |

Browser-only scripts not run: `tools/check_calculator_ux.mjs`, `tools/check_flow_labels.mjs`, `tools/check_lead_payload.mjs`, `tools/check_touch_scroll.mjs`, `tools/check_hero_symbol.py`, and `tools/check_hero_transform.py`.
The real page-weight attempt establishes the local-server block.
No access expansion was requested.

The final report integrity check passed.
It found 27 numbered items and 61 rebuilt HTML rows.
Temporary check logs and the temporary pre-edit hash baseline were removed after their results were recorded here.
