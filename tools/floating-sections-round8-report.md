# Floating document sections: round 8

The change adds 20 floating blocks across ten document sources.
The build updates 40 document HTML files.
The change keeps all page text unchanged.
All nine required tools checks pass.
Seven extra browser suites cannot complete in this sandbox.

## Block choices

The table lists every source block in order.
The marker [float] identifies a floating block.
The table includes the footer ids.

| Page | Blocks |
| --- | --- |
| aviso-de-privacidad.html | b01, responsable, datos [float], finalidades, terceros [float], proyectos, conservacion, limitar, arco [float], revocar, autoridad, cookies, cambios, b14 |
| condiciones.html | b01, cuatro-meses, garantia [float], calculadora, lista, b06 |
| en/privacy-notice.html | b01, responsable, datos [float], finalidades, terceros [float], proyectos, conservacion, limitar, arco [float], revocar, autoridad, cookies, cambios, b14 |
| en/conditions.html | b01, cuatro-meses, garantia [float], calculadora, lista, b06 |
| en/how-we-work.html | b01, diferencia, cambia, promesa [float], cuando, preguntas [float], b07, b08 |
| en/ai-vendor-checklist.html | b01, b02, b03, b04 [float], b05, b06, b07 [float], b08, b09, b10, agenda, b11, b13 |
| en/about.html | b01, recorrido [float], tecnologia, operacion, planta, estudiante, este-ano, formacion [float], hilo, agenda, b10, b12 |
| explicacion-consultoria.html | b01, diferencia, cambia, promesa [float], cuando, preguntas [float], b07, b08 |
| lista-de-verificacion.html | b01, b02, b03, b04 [float], b05, b06, b07 [float], b08, b09, b10, agenda, b11, b13 |
| quien-esta-detras.html | b01, recorrido [float], tecnologia, operacion, planta, estudiante, este-ano, formacion [float], hilo, agenda, b10, b12 |

Conditions floats the guarantee.
About floats the structured timeline and training list.
How we work floats the promise and questions.
The starting blocks cambia and promesa are adjacent.
The change floats promesa and preguntas to obey the no-adjacent-panels rule.
The checklist floats two separated question groups.
Privacy floats the data list, third-party lists, and rights section.
Each pair uses the same blocks.
No page floats more than about one third of its text and steps sections.

## Tokens and accent

| Token | Light and print | Dark |
| --- | --- | --- |
| --float-shadow | 0 6px 32px rgba(75, 91, 255, 0.10) | 0 2px 36px rgba(75, 91, 255, 0.16) |
| --float-accent | #4B5BFF | #4B5BFF |

The accent uses the progress drawing token colour, --step-on.
It draws a 48px by 3px line at the top-left of each panel.
The line starts 28px from the panel edge.
It starts 20px from the edge below 600px.
The panel uses --card, a 12px radius, and 28px padding.
The padding drops to 20px below 600px.
The existing reading measure and line height still apply.
Existing tokens, including --card-shadow, keep their values.
Dark panels use a faint blue glow.
Non-floating neighbours keep their hairline.
A boundary beside a floating panel has no hairline.
The change adds no motion.
Print keeps the panel background and shadow.
Print sets break-inside: avoid on the panel.
The minimum tested body contrast is 12.27:1.
The minimum tested link contrast is 4.77:1.

## File changes

| File | Change |
| --- | --- |
| build.py | Parse the bare float option. Restrict it to document text and steps blocks. Check float parity. Render the is-floating class. |
| src/site.css | Add the two float tokens, panel styles, accent, separator rules, phone padding, and print rule. |
| assets/site.css | Store the built stylesheet. |
| tools/check_design_audit.py | Add three tests for expected blocks, separation, screens exclusion, option guards, twin parity, styles, print, and contrast. |
| content/aviso-de-privacidad.md | Add float to datos, terceros, arco. |
| content/condiciones.md | Add float to garantia. |
| content/en/aviso-de-privacidad.md | Add float to datos, terceros, arco. |
| content/en/conditions.md | Add float to garantia. |
| content/en/explicacion-consultoria.md | Add float to promesa, preguntas. |
| content/en/lista-de-verificacion.md | Add float to b04, b07. |
| content/en/quien-esta-detras.md | Add float to recorrido, formacion. |
| content/explicacion-consultoria.md | Add float to promesa, preguntas. |
| content/lista-de-verificacion.md | Add float to b04, b07. |
| content/quien-esta-detras.md | Add float to recorrido, formacion. |
| aviso-de-privacidad.html | Add is-floating to the selected document sections. |
| condiciones.html | Add is-floating to the selected document sections. |
| en/about.html | Add is-floating to the selected document sections. |
| en/ai-vendor-checklist.html | Add is-floating to the selected document sections. |
| en/conditions.html | Add is-floating to the selected document sections. |
| en/how-we-work.html | Add is-floating to the selected document sections. |
| en/privacy-notice.html | Add is-floating to the selected document sections. |
| explicacion-consultoria.html | Add is-floating to the selected document sections. |
| lista-de-verificacion.html | Add is-floating to the selected document sections. |
| preview/dark/aviso-de-privacidad.html | Add is-floating to the selected document sections. |
| preview/dark/condiciones.html | Add is-floating to the selected document sections. |
| preview/dark/en/about.html | Add is-floating to the selected document sections. |
| preview/dark/en/ai-vendor-checklist.html | Add is-floating to the selected document sections. |
| preview/dark/en/conditions.html | Add is-floating to the selected document sections. |
| preview/dark/en/how-we-work.html | Add is-floating to the selected document sections. |
| preview/dark/en/privacy-notice.html | Add is-floating to the selected document sections. |
| preview/dark/explicacion-consultoria.html | Add is-floating to the selected document sections. |
| preview/dark/lista-de-verificacion.html | Add is-floating to the selected document sections. |
| preview/dark/quien-esta-detras.html | Add is-floating to the selected document sections. |
| preview/light/aviso-de-privacidad.html | Add is-floating to the selected document sections. |
| preview/light/condiciones.html | Add is-floating to the selected document sections. |
| preview/light/en/about.html | Add is-floating to the selected document sections. |
| preview/light/en/ai-vendor-checklist.html | Add is-floating to the selected document sections. |
| preview/light/en/conditions.html | Add is-floating to the selected document sections. |
| preview/light/en/how-we-work.html | Add is-floating to the selected document sections. |
| preview/light/en/privacy-notice.html | Add is-floating to the selected document sections. |
| preview/light/explicacion-consultoria.html | Add is-floating to the selected document sections. |
| preview/light/lista-de-verificacion.html | Add is-floating to the selected document sections. |
| preview/light/quien-esta-detras.html | Add is-floating to the selected document sections. |
| preview/mix/aviso-de-privacidad.html | Add is-floating to the selected document sections. |
| preview/mix/condiciones.html | Add is-floating to the selected document sections. |
| preview/mix/en/about.html | Add is-floating to the selected document sections. |
| preview/mix/en/ai-vendor-checklist.html | Add is-floating to the selected document sections. |
| preview/mix/en/conditions.html | Add is-floating to the selected document sections. |
| preview/mix/en/how-we-work.html | Add is-floating to the selected document sections. |
| preview/mix/en/privacy-notice.html | Add is-floating to the selected document sections. |
| preview/mix/explicacion-consultoria.html | Add is-floating to the selected document sections. |
| preview/mix/lista-de-verificacion.html | Add is-floating to the selected document sections. |
| preview/mix/quien-esta-detras.html | Add is-floating to the selected document sections. |
| quien-esta-detras.html | Add is-floating to the selected document sections. |
| tools/floating-sections-round8-report.md | Record file changes, block choices, tokens, check commands, and limits. |

## Build and test receipts

The table gives the exact child command and its exit code.
The sandbox also emitted Xcode temporary-cache warnings for Python commands.
These warnings did not change the passing exit codes.

| Exact command | Result |
| --- | --- |
| python3 build.py | Exit 0. Wrote 66 files. Hash comparison found 54 changed files in the allowed scope. |
| python3 build.py --check | Exit 0. 142 blocks in 15 pages pass. Every built page matches its content. |
| python3 tools/check_calculator.py | Exit 0. 37 PASS output lines. |
| node tools/check_calculator_ux.mjs | Exit 1. Playwright is unavailable. FAIL: Set PLAYWRIGHT_CORE. |
| python3 tools/check_content_guards.py | Exit 0. Ran 7 tests in 94.565s. OK. |
| node tools/check_design_audit.mjs | Exit 0. 28 PASS output lines. |
| python3 tools/check_design_audit.py | Exit 0. Ran 49 tests in 61.544s. OK. |
| node tools/check_estimate_pdf.mjs | Exit 1. Playwright is unavailable. FAIL: Set PLAYWRIGHT_CORE. |
| node tools/check_flow_labels.mjs | Exit 1. Playwright is unavailable. FAIL: Set PLAYWRIGHT_CORE. |
| node tools/check_hero_matrix.mjs | Exit 0. 1 PASS output lines. |
| python3 tools/check_hero_motion.py | Exit 0. Ran 8 tests in 20.823s. OK. |
| python3 tools/check_hero_symbol.py | Exit 1. Browser exit -6. No rendered measurement. The sandbox could not run the browser. |
| python3 tools/check_hero_transform.py | Exit 1. Browser exit -6. No rendered measurement. The sandbox could not run the browser. |
| node tools/check_lead_payload.mjs | Exit 1. Playwright is unavailable. FAIL: Set PLAYWRIGHT_CORE. |
| node tools/check_scroll_motion.mjs | Exit 0. 8 PASS output lines. |
| python3 tools/check_scroll_motion.py | Exit 0. Ran 5 tests in 0.545s. OK. |
| python3 tools/check_site_motion.py | Exit 0. Ran 4 tests in 0.127s. OK. |
| node tools/check_touch_scroll.mjs | Exit 1. Playwright is unavailable. AssertionError [ERR_ASSERTION]: Set PLAYWRIGHT_CORE to the playwright-core package path. |
| python3 tools/check_twin_parity.py | Exit 0. Ran 11 tests in 0.042s. OK. |
| node tools/check_estimate_pdf.mjs --offline | Exit 0. Four PDF cases pass in memory. Both languages pass at both horizons. No PDF file was written. |

python3 tools/check_design_audit.py measured these panel contrast ratios:

| Text | Light | Dark |
| --- | --- | --- |
| Body (--ink) | 12.27:1 | 14.12:1 |
| Secondary (--ink-2) | 5.67:1 | 9.51:1 |
| Link (--link) | 5.11:1 | 4.77:1 |

## Scope receipt

The command compares SHA-256 hashes with a snapshot taken before edits.
It also removes only the added float control before comparing source text.

```sh
python3 -c 'from pathlib import Path
import hashlib, json
import build
root = Path.cwd()
baseline_path = Path('\''/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T165424Z-code-codex-gr-170-20261210t165424z-e57b/tmp/float-baseline.json'\'')
baseline = json.loads(baseline_path.read_text())
digest = lambda data: hashlib.sha256(data).hexdigest()
changed = [name for name, old in baseline.items() if (root / name).is_file() and digest((root / name).read_bytes()) != old]
missing = [name for name in baseline if not (root / name).exists()]
assert not missing, missing
sources = list(Path('\''content'\'').glob('\''*.md'\'')) + list(Path('\''content/en'\'').glob('\''*.md'\''))
for path in sources:
    assert digest(path.read_text().replace('\'' · float'\'', '\'''\'').encode()) == baseline[path.as_posix()], path
pages = build.load_pages(None)
screens = [prefix + p['\''meta'\'']['\''output'\''] for p in pages if p['\''meta'\'']['\''layout'\''] == '\''screens'\'' for prefix in ('\'''\'', '\''preview/light/'\'', '\''preview/dark/'\'', '\''preview/mix/'\'')]
for name in screens:
    assert name not in changed, name
pdfs = [name for name in baseline if name.endswith('\''.pdf'\'')]
assert all(name not in changed for name in pdfs)
allowed = {'\''build.py'\'', '\''src/site.css'\'', '\''assets/site.css'\'', '\''tools/check_design_audit.py'\''}
for page in pages:
    if page['\''meta'\'']['\''layout'\''] == '\''document'\'':
        allowed.add(page['\''path'\''].relative_to(root).as_posix())
        allowed.update(prefix + page['\''meta'\'']['\''output'\''] for prefix in ('\'''\'', '\''preview/light/'\'', '\''preview/dark/'\'', '\''preview/mix/'\''))
assert set(changed) <= allowed, set(changed) - allowed
print('\''PASS: All '\'' + str(len(sources)) + '\'' content files keep identical text after removal of the float option.'\'')
print('\''PASS: All '\'' + str(len(screens)) + '\'' screens HTML files stay byte-identical.'\'')
print('\''PASS: All '\'' + str(len(pdfs)) + '\'' existing PDF files stay byte-identical.'\'')
print('\''PASS: No baseline file is missing. Only '\'' + str(len(changed)) + '\'' allowed files changed.'\'')
Path('\''/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T165424Z-code-codex-gr-170-20261210t165424z-e57b/tmp/float-scope-receipt.json'\'').write_text(json.dumps({'\''changed'\'': changed, '\''source_count'\'': len(sources), '\''screens_count'\'': len(screens), '\''pdf_count'\'': len(pdfs)}, indent=2))
'
```

Result: exit 0.

```text
PASS: All 15 content files keep identical text after removal of the float option.
PASS: All 16 screens HTML files stay byte-identical.
PASS: All 2 existing PDF files stay byte-identical.
PASS: No baseline file is missing. Only 54 allowed files changed.
```

## Inspection receipts

```sh
rg --files -g 'AGENTS.md' -g 'build.py' -g 'site.css' -g '*design_audit*' -g '*.md' -g 'check_*'
```

Exit 0. Found the content, builder, stylesheets, and check scripts. Found no repository AGENTS.md.

```sh
rg -n 'float|document|block|options|card-shadow|accent-line|--link|@media print|hairline' build.py src/site.css
```

Exit 0. Found the document renderer, option parser, section separators, and existing colour tokens.

```sh
rg -n '^(layout:|slug:|==)' content/*.md content/en/*.md
```

Exit 0. Found ten document sources and four screens sources. Found adjacent cambia and promesa blocks.

```sh
rg --files tools
```

Exit 0. Listed the existing tools.

```sh
rg -n 'OPTIONS|options|parse_page|def load|@media print|document.*memory|progress' build.py src/site.css tools/check_design_audit.py
```

Exit 0. Found parsing, parity, rendering, print, and progress rules.

```sh
rg -n '^\.wrap|\.split >|grid-template-columns|float|HEADER_RE|OPTION_RE' src/site.css tools/check_content_guards.py tools/check_twin_parity.py
```

Exit 0. Found the existing grid and wrapper rules.

```sh
rg -n '^\.wrap|\.split >|\.split \{' src/site.css
```

Exit 0. Found the 66rem wrapper and the desktop and print grid rules.

```sh
rg -n '^def check_twin|^def check_page|^def test|^    def test|tempfile|TemporaryDirectory' tools/check_twin_parity.py tools/check_content_guards.py build.py
```

Exit 0. Found the check entry points and fixture handling.

```sh
git status --short
```

Exit 128. Git could not read the global configuration under the sandbox limits.

```sh
env GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 TMPDIR=/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T165424Z-code-codex-gr-170-20261210t165424z-e57b/tmp git status --short
```

Exit 128. Git could not read the worktree metadata outside the current directory.

```sh
ls -d node_modules 2>/dev/null
```

Exit 1. No local node_modules directory exists.

```sh
ps -o pid,ppid,etime,comm -ax
```

Exit 127. The sandbox blocked process inspection.

## Limits and remaining work

The sandbox could not complete seven browser suites.
Five suites require the missing Playwright setup.
Two suites failed when the browser exited with code -6.
The offline checks do not prove visual layout in a browser.
The existing two PDFs were not regenerated.
Their SHA-256 hashes did not change.
The runner must make the commit.
This run did not use a Git write command.
Git could not read worktree metadata under the current access limits.
The scope receipt uses file hashes instead.

The panel choice can fail if too many sections become prominent.
The block-count and adjacency assertions detect added panels that break the selection rule.
The shadow can still appear too strong on a specific display.
A browser visual review must confirm that result.

## New-file receipt

```sh
python3 -c 'from pathlib import Path
import json
root = Path.cwd()
baseline = json.loads(Path('\''/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T165424Z-code-codex-gr-170-20261210t165424z-e57b/tmp/float-baseline.json'\'').read_text())
created = {p.relative_to(root).as_posix() for p in root.rglob('\''*'\'') if p.is_file() and '\''.git'\'' not in p.parts and '\''__pycache__'\'' not in p.parts and p.relative_to(root).as_posix() not in baseline}
assert created == {'\''tools/floating-sections-round8-report.md'\''}, created
print('\''PASS: The report is the only new file outside Python caches.'\'')
'
```

Result: exit 0.

PASS: The report is the only new file outside Python caches.
