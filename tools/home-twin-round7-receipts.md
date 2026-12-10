# Check receipts

All commands ran in the current worktree.
The eight checks named as required in the brief passed.
Seven additional browser checks could not complete.
The browser checks need configured Playwright paths or a working native Chrome process.
No dependency was installed.
No access expansion was requested.

System Python emitted Xcode cache warnings under the filesystem limits.
The exit codes below are the command exit codes.
The receipts omit page dumps and address text.

## Build and test runs

### Run 1

```sh
python3 build.py
```

Exit 0. Wrote 66 files. Build passed.

### Run 2

```sh
python3 build.py --check
```

Exit 0. Passed. Output: every built page matches its content file. The check reported 142 blocks.

### Run 3

```sh
rg -n 'tempfile|Temporary|subprocess|__main__|PLAYWRIGHT|CHROMIUM|browser' tools/check*.py tools/check*.mjs
```

Exit 0. Located temporary-file use and browser prerequisites in the check scripts.

### Run 4

```sh
python3 tools/check_content_guards.py
```

Exit 0. Passed all 7 tests. The fixture failed with each marker and passed without it. Numeric loss also returned failure.

### Run 5

```sh
node tools/check_design_audit.mjs
```

Exit 0. Passed all 28 behavior checks.

### Run 6

```sh
node tools/check_scroll_motion.mjs
```

Exit 0. Passed all 8 controller checks.

### Run 7

```sh
node tools/check_hero_matrix.mjs
```

Exit 0. Passed wire-motion fixtures. Maximum reported landmark error: 0.19001846264150615 pixels.

### Run 8

```sh
python3 -c 'from pathlib import Path; print("Python executable:", __import__("sys").executable); print("Chrome installed:", Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome").is_file()); print("Browser test variables set:", {key: bool(__import__("os").environ.get(key)) for key in ("PLAYWRIGHT_CORE", "CHROMIUM_PATH")})'
```

Exit 0. Python uses the installed Xcode executable. Chrome exists. PLAYWRIGHT_CORE and CHROMIUM_PATH are unset.

### Run 9

```sh
python3 tools/check_design_audit.py
```

Exit 1. Failed one of 46 tests. The old English expectation forbade 'By mid-sized'. Updated that expectation after this run.

### Run 10

```sh
python3 tools/check_calculator.py
```

Exit 0. Passed both currency datasets, all four samples, eight generated calculators, both horizons and the nested 28 behavior checks.

### Run 11

```sh
python3 tools/check_hero_motion.py
```

Exit 0. Passed all 8 tests.

### Run 12

```sh
python3 tools/check_scroll_motion.py
```

Exit 0. Passed all 5 tests.

### Run 13

```sh
python3 tools/check_site_motion.py
```

Exit 0. Passed all 4 tests.

### Run 14

```sh
python3 tools/check_twin_parity.py
```

Exit 0. Passed all 11 tests.

### Run 15

```sh
node tools/check_calculator_ux.mjs
```

Exit 1. Blocked before browser setup. Required PLAYWRIGHT_CORE is unset. CHROMIUM_PATH is also unset.

### Run 16

```sh
node tools/check_flow_labels.mjs
```

Exit 1. Blocked before browser setup. Required PLAYWRIGHT_CORE is unset. CHROMIUM_PATH is also unset.

### Run 17

```sh
node tools/check_lead_payload.mjs
```

Exit 1. Blocked before browser setup. Required PLAYWRIGHT_CORE is unset. CHROMIUM_PATH is also unset.

### Run 18

```sh
node tools/check_estimate_pdf.mjs
```

Exit 1. Blocked before browser setup. Required PLAYWRIGHT_CORE is unset. CHROMIUM_PATH is also unset.

### Run 19

```sh
node tools/check_touch_scroll.mjs
```

Exit 1. Blocked before browser setup. Required PLAYWRIGHT_CORE is unset. CHROMIUM_PATH is also unset.

### Run 20

```sh
sed -n '467,504p' tools/check_design_audit.py
```

Exit 0. Read the stale audience-range expectation in the design test.

### Run 21

```sh
python3 tools/check_design_audit.py > .run-tmp/design-audit.log 2>&1
```

Exit 0. Passed all 46 tests after the expected-data update.

### Run 22

```sh
python3 tools/check_hero_symbol.py > .run-tmp/hero-symbol.log 2>&1
```

Exit 1. Blocked. Chrome exited -6 for all 16 viewport/language/motion cases. No rendered measurement was available.

### Run 23

```sh
python3 tools/check_hero_transform.py > .run-tmp/hero-transform.log 2>&1
```

Exit 1. Blocked. Chrome exited -6 at 1440x900 and 390x844. No rendered measurement was available.

### Run 24

```sh
python3 -c 'from pathlib import Path; import re; names=("design-audit", "hero-symbol", "hero-transform"); [(print(name + ":"), print("\n".join(re.findall(r"(?m)^(?:Ran \d+ tests.*|OK|FAILED.*|FAIL(?::| ).{0,200}|PermissionError:.{0,200}|FileNotFoundError:.{0,200})$", (Path(".run-tmp") / (name + ".log")).read_text())))) for name in names]'
```

Exit 0. Native browser logs reported Chrome exit -6. The design rerun was still active at this inspection.

### Run 25

```sh
python3 build.py --check
```

Exit 0. Passed. Output: every built page matches its content file. The check reported 142 blocks.

### Run 26

```sh
rg --files -g '*.html' -0 | xargs -0 grep -c "line to approve"
```

Exit 1. All 60 HTML files returned count 0. Exit 1 means grep found no matching line.

### Run 27

```sh
rg -l 'México' content/en
```

Exit 1. No files matched. Exit 1 means no accented country spelling remains in content/en/.

### Run 28

```sh
python3 -c 'from pathlib import Path; report=Path("tools/home-twin-round7-report.md").read_text(); sources=(Path("content/home.md"), Path("content/en/home.md")); blocks=[p.read_text().split("== 07", 1)[1].split("== 08", 1)[0] for p in sources]; missing=[line for block in blocks for line in ("== 07" + block).splitlines() if line.strip() and "`" + line + "`" not in report]; assert not missing, "FAQ report omits source lines"; assert "[line to approve]" not in sources[1].read_text(); print("Both complete FAQ blocks match the report. English home has zero approval markers.")'
```

Exit 0. Passed. Both complete FAQ blocks match the report. English home has zero approval markers.

### Run 29

```sh
python3 -c 'from pathlib import Path; import re; text=Path(".run-tmp/design-audit.log").read_text(); print("\n".join(re.findall(r"(?m)^(?:Ran \d+ tests.*|OK|FAILED.*|FAIL:.*)$", text)))'
```

Exit 0. Output: Ran 46 tests in 59.430s. OK.

## Exact HTML grep output

```text
explicacion-consultoria.html:0
404.html:0
questionnaire-joe-sampson.html:0
cuestionario-clickfocus.html:0
index.html:0
aviso-de-privacidad.html:0
solicitud.html:0
quien-esta-detras.html:0
condiciones.html:0
caio.html:0
lista-de-verificacion.html:0
en/how-we-work.html:0
en/conditions.html:0
en/privacy-notice.html:0
en/ai-vendor-checklist.html:0
en/about.html:0
en/index.html:0
en/caio.html:0
preview/dark/index.html:0
preview/dark/caio.html:0
preview/dark/condiciones.html:0
preview/dark/aviso-de-privacidad.html:0
preview/dark/lista-de-verificacion.html:0
preview/dark/quien-esta-detras.html:0
preview/dark/explicacion-consultoria.html:0
preview/light/index.html:0
preview/light/caio.html:0
preview/light/condiciones.html:0
preview/light/aviso-de-privacidad.html:0
preview/light/lista-de-verificacion.html:0
preview/light/quien-esta-detras.html:0
preview/light/explicacion-consultoria.html:0
preview/mix/explicacion-consultoria.html:0
preview/dark/en/how-we-work.html:0
preview/dark/en/conditions.html:0
preview/dark/en/privacy-notice.html:0
preview/dark/en/ai-vendor-checklist.html:0
preview/dark/en/about.html:0
preview/dark/en/index.html:0
preview/dark/en/caio.html:0
preview/light/en/caio.html:0
preview/light/en/index.html:0
preview/light/en/about.html:0
preview/mix/index.html:0
preview/mix/caio.html:0
preview/mix/condiciones.html:0
preview/mix/aviso-de-privacidad.html:0
preview/mix/lista-de-verificacion.html:0
preview/mix/quien-esta-detras.html:0
preview/light/en/how-we-work.html:0
preview/light/en/conditions.html:0
preview/light/en/privacy-notice.html:0
preview/light/en/ai-vendor-checklist.html:0
preview/mix/en/how-we-work.html:0
preview/mix/en/conditions.html:0
preview/mix/en/privacy-notice.html:0
preview/mix/en/ai-vendor-checklist.html:0
preview/mix/en/about.html:0
preview/mix/en/index.html:0
preview/mix/en/caio.html:0
```

## Initial inspection commands

### Inspection 1

```sh
pwd
```

Exit 0. Confirmed the current worktree path.

### Inspection 2

```sh
git status --short
```

Exit 128. Git could not read the global config under the configured filesystem limits.

### Inspection 3

```sh
rg --files -g 'build.py' -g '*test*' -g 'tools/*' -g 'content/**' -g 'AGENTS.md'
```

Exit 0. Listed the build script, content sources and tool files.

### Inspection 4

```sh
cat content/home.md content/en/home.md
```

Exit 0. Read both home sources. Found 11 approval markers in English.

### Inspection 5

```sh
cat build.py
```

Exit 0. Read the build source. The displayed output was truncated.

### Inspection 6

```sh
cat tools/check_twin_parity.py tools/check_design_audit.py content/en/explicacion-consultoria.md content/explicacion-consultoria.md
```

Read the twin tests, design tests and translation example. The combined display was truncated.

### Inspection 7

```sh
rg -n 'México|\[line to approve\]|check|test' content/en tools/check* .gitignore package.json
```

Located approval markers, country spellings and old test expectations. The combined display was truncated. The exit code was not retained.

### Inspection 8

```sh
rg -n '^def (check_|main|read_|parse_|load_)|TWIN|PENDING|twin|served_html' build.py
```

Exit 0. Located existing HTML checks, twin checks and build entry points.

### Inspection 9

```sh
sed -n '2100,2400p' build.py
```

Exit 0. Read rendering and output planning.

### Inspection 10

```sh
sed -n '2400,2610p' build.py
```

Exit 0. Read the build and check paths.

### Inspection 11

```sh
cat tools/check_twin_parity.py
```

Exit 0. Read all existing twin tests.

### Inspection 12

```sh
sed -n '1,100p' tools/check_flow_labels.mjs
```

Exit 0. Read browser prerequisites and local resource routing.

### Inspection 13

```sh
rg --files -g '*test*' -g '*package*' -g '*lock*' -g '.gitignore' -g '*AGENTS*' -g 'tools/check*'
```

Exit 0. Listed test scripts and ignore settings. No package manifest appeared.

### Inspection 14

```sh
sed -n '215,320p' build.py
```

Exit 0. Read carousel rendering and HTML checks.

### Inspection 15

```sh
sed -n '519,575p' build.py
```

Exit 0. Read page parsing.

### Inspection 16

```sh
sed -n '1250,1330p' build.py
```

Exit 0. Read twin parity and site checks.

### Inspection 17

```sh
sed -n '2395,2455p' build.py
```

Exit 0. Read command options and prerequisite checks.

### Inspection 18

```sh
sed -n '590,620p' tools/check_design_audit.py
```

Exit 0. Read existing check-mode fixture tests.

### Inspection 19

```sh
sed -n '1,75p' tools/check_hero_symbol.py
```

Exit 0. Read native browser test setup.

### Inspection 20

```sh
sed -n '1,75p' tools/check_hero_transform.py
```

Exit 0. Read native browser test setup.

### Inspection 21

```sh
rg -n 'contact|solicitud|México' content/en/explicacion-consultoria.md content/explicacion-consultoria.md build.py
```

Exit 0. Located contact rendering and the English country spelling.

### Inspection 22

```sh
cat .gitignore
```

Exit 0. The file contains the Python cache exclusion.

### Inspection 23

```sh
command -v git python3 node chromium google-chrome
```

Exit 1. Found git, python3 and node. Chromium and google-chrome were not on PATH.

### Inspection 24

```sh
export TMPDIR="$PWD/.run-tmp"
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

Exit 128. Git could not read the linked worktree metadata. No Git write command ran.

### Inspection 25

```sh
sed -n '286,370p' build.py
```

Exit 0. Read public HTML checks and exclusions.

### Inspection 26

```sh
python3 - <<'PY'
import re
import build
pages = build.load_pages(None)
by_output = {p['meta']['output']: p for p in pages}
for page in pages:
    if page['meta']['lang'] != 'es':
        continue
    twin = by_output[page['meta']['alt']]
    def numbers(p):
        text = '\n'.join(line for b in p['blocks'] for line in b['lines'] if not line.lstrip().startswith('%%'))
        return {re.sub(r'[,.]', '', n) for n in re.findall(r'\d+(?:[,.]\d+)*', text)}
    print(page['name'], 'Spanish:', ', '.join(sorted(numbers(page))), 'Missing:', ', '.join(sorted(numbers(page) - numbers(twin))))
PY
```

Exit 1. The shell could not create the here-document temporary file. The Python probe did not run.

### Inspection 27

```sh
export TMPDIR="$PWD/.run-tmp"
python3 - <<'PY'
import re
import build
pages = build.load_pages(None)
by_output = {p['meta']['output']: p for p in pages}
for page in pages:
    if page['meta']['lang'] != 'es':
        continue
    twin = by_output[page['meta']['alt']]
    def numbers(p):
        text = '\n'.join(line for b in p['blocks'] for line in b['lines'] if not line.lstrip().startswith('%%'))
        return {re.sub(r'[,.]', '', n) for n in re.findall(r'\d+(?:[,.]\d+)*', text)}
    print(page['name'], 'Spanish:', ', '.join(sorted(numbers(page))), 'Missing:', ', '.join(sorted(numbers(page) - numbers(twin))))
PY
```

Exit 1. The shell again could not create the here-document temporary file.

### Inspection 28

```sh
python3 -c 'import re, build; pages=build.load_pages(None); by_output={p["meta"]["output"]:p for p in pages}; numbers=lambda p: {re.sub(r"[,.]", "", n) for n in re.findall(r"\d+(?:[,.]\d+)*", "\n".join(line for b in p["blocks"] for line in b["lines"] if not line.lstrip().startswith("%%")))}; [print(p["name"], "Spanish:", sorted(numbers(p)), "Missing:", sorted(numbers(p)-numbers(by_output[p["meta"]["alt"]]))) for p in pages if p["meta"]["lang"]=="es"]'
```

Exit 0. Before translation, the home lacked 95, 1900, 5 and 100. The other six pairs lacked no digits.


