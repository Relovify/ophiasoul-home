# Calculator visual change report

The calculator uses USD on English pages.
The calculator uses MXN on Spanish pages.
The source costs and formulas remain in MXN.
The four samples match every expected total in the brief.

## Files

| File | Change |
| --- | --- |
| `build.py` | Generate the company picker, seven department cards, sliders, SVG icons, include switches, results, share bars, technical meter and exact accessible figures. Write localized mid-market results without JavaScript. Remove the unused currency content key. |
| `content/caio.md` | Add Spanish control labels, hints and the MXN note. Use the specified calculator-only definition. Remove the currency switch copy. |
| `content/en/caio.md` | Add English control labels, hints and the rate note. Use the specified calculator-only definition. Remove the currency switch copy. |
| `assets/site.css` | Add flat cards, metal rims, value bubbles, responsive grids and accessible focus targets. Set the phone calculator gutter to 16 px. Use Albert Sans 300 for headline values. |
| `assets/site.js` | Format values from the page language. Keep exact default costs. Apply slider steps after a move. Handle picker keys, people buttons and include switches. Redraw results immediately. Read restored controls on persisted `pageshow`. |
| `tools/check_calculator.py` | Check all expected MXN and USD totals. Check eight generated calculators. Check source counts, conditions links, accessible controls and no-script results. Run the JavaScript restoration checks. |
| `tools/check_design_audit.mjs` | Replace checks for removed controls. Check currency, sample resets, exact defaults, slider steps, keyboard handlers, switches, zero values and restored controls. Keep the existing header, source-link and motion checks. |
| `tools/check_design_audit.py` | Check the new generated controls, currency-specific defaults, meter and static bars. Keep the existing site checks. |
| `caio.html` | Regenerate the Spanish calculator with MXN results. |
| `en/caio.html` | Regenerate the English calculator with USD results. |
| `preview/light/caio.html` | Regenerate the Spanish light preview. |
| `preview/light/en/caio.html` | Regenerate the English light preview. |
| `preview/dark/caio.html` | Regenerate the Spanish dark preview. |
| `preview/dark/en/caio.html` | Regenerate the English dark preview. |
| `preview/mix/caio.html` | Regenerate the Spanish mix preview. |
| `preview/mix/en/caio.html` | Regenerate the English mix preview. |
| `tools/calculator-visual-report.md` | Record changes, checks and limits. |

The builder writes 42 output files per build.
The calculator change affects the eight calculator outputs listed above.
Git could not verify the changed-file list because the worktree metadata is outside the readable boundary.

## Required check receipts

| Exact command | Result |
| --- | --- |
| `python3 -B build.py` | PASS. Exit 0. Wrote 42 files. Ran twice. |
| `python3 -B build.py --check` | PASS. Exit 0. Checked 90 blocks in 10 pages. Every built page matches its content file. |
| `python3 -B tools/check_calculator.py` | PASS on the final run. Exit 0. All four samples match both currencies. All eight calculators pass markup and fallback checks. The command also runs 18 JavaScript behavior checks. The first run failed because the new conditions-link assertion did not accept preview `.html` links. The corrected assertion passes. |
| `node tools/check_design_audit.mjs` | PASS. Exit 0. All 18 behavior checks pass. Both language checks restore a changed segment, switch, people slider and cost slider without input events. |
| `python3 -B tools/check_design_audit.py` | PASS. Exit 0. All 10 tests pass. |

The Python launcher printed sandbox cache warnings.
The warnings did not stop the successful checks.
The build also printed the existing readability exceptions and season note.

## Other check and inspection receipts

These commands read source files and locate calculator code.
Each completed with exit 0 unless a result states otherwise.

```sh
pwd; git status --short; rg -n "calculator|calculadora|currency|mid.market" build.py assets/site.js assets/site.css tools/check_calculator.py
```

`pwd` returned the current worktree.
`git status --short` failed because Git could not read its global configuration.
`rg` found the calculator renderer, currency switch, number inputs and current checks.

```sh
sed -n '850,1010p' build.py; sed -n '190,365p' assets/site.js; cat tools/check_calculator.py
sed -n '430,550p' assets/site.css; cat content/caio.md; cat content/en/caio.md
cat tools/check_design_audit.mjs; cat tools/check_design_audit.py; ls tools; rg -n 'CALC_LABELS|calc-|cur-switch|dashboard|dial|dept-' build.py assets/site.css tools
cat tools/check_calculator.py; sed -n '1,235p' tools/check_design_audit.mjs; sed -n '120,164p' build.py; sed -n '543,590p' assets/site.css; sed -n '1,110p' content/en/caio.md; sed -n '1,110p' content/caio.md
sed -n '235,370p' tools/check_design_audit.mjs; sed -n '1,85p' assets/site.js; sed -n '439,510p' assets/site.css; rg -n '\.cta|sr-only|visually|--metal|--font|gutter' assets/site.css; sed -n '300,320p' build.py; sed -n '700,735p' build.py; sed -n '360,390p' assets/site.js; ls -a
sed -n '328,342p' assets/site.css; sed -n '866,895p' assets/site.css; sed -n '187,199p' assets/site.css; sed -n '270,286p' assets/site.css; sed -n '1,65p' build.py
```

The reads showed the existing sample data, formulas, table controls, motion code and audit tests.
The searches located the existing button rim, typography, focus and gutter rules.
The tool output truncated the first large batch.
The narrower reads returned the relevant code.

```sh
export TMPDIR=/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261203T201006Z-code-codex-gr-170-20261203t201005z-0f99/tmp
python3 -B build.py
```

PASS. Exit 0. Wrote 42 files.
This was the first build counted above.

```sh
export TMPDIR=/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261203T201006Z-code-codex-gr-170-20261203t201005z-0f99/tmp
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
command -v node
command -v chromium
command -v google-chrome
command -v playwright
```

The Git check failed because the external worktree metadata is not readable.
The Node command returned `/opt/homebrew/bin/node`.
The three browser commands returned no executable.
The combined shell command returned exit 1.

```sh
node -e 'for (const name of ["playwright", "puppeteer", "@playwright/test"]) { try { console.log(name + ": " + require.resolve(name)); } catch { console.log(name + ": unavailable"); } }'
```

Exit 0. All three packages are unavailable.

```sh
python3 -B -c 'from pathlib import Path; import re; s = Path("caio.html").read_text(); print(re.search(r"<section[^>]*id=\"calc\"[^>]*>.{0,100}", s)[0])'
```

PASS. Exit 0. Found the generated calculator section with `id="calc"` and `data-screens="2"`.

```sh
sed -n '1180,1270p' build.py; sed -n '240,270p' assets/site.css; sed -n '885,935p' assets/site.css; sed -n '25,115p' tools/check_calculator.py; sed -n '1030,1075p' build.py
rg -n 'hashlib|version|cache|site.js|site.css|lastmod|mtime' build.py; sed -n '1290,1355p' build.py; sed -n '1475,1555p' build.py
```

The reads confirmed the calculator wrapper, scoped gutter selector and updated checks.
The final search confirmed that generated pages use stable asset paths.

## Limits

Browser rendering was not tested.
No browser executable or browser test package was available.
Horizontal overflow at 320 px, 375 px and 1280 px remains unverified in a browser.
Native range behavior and screen-reader announcements remain unverified in a browser.
The behavior tests execute the actual script with an offline DOM adapter.
No network request, push, deployment or publication ran.
No file was deleted or renamed.
