# English twin review, round 11

These edits are a proposal for sentence review. No sentence choice is final.
The three English pages contain 10 changed or restored text units. Four units restore missing text. Six units correct a difference in meaning.
The report uses the English files at the start of this run as the current English baseline.

The source block IDs and order stay the same. All front-matter keys and values stay the same. All 11 protected English home lines stay word for word.
The request page has no English twin. Its existing Spanish target stays in place.

## Counting method

The retained-count table separates complete sentences from short text units.
A complete sentence ends with a period, question mark, or exclamation mark.
Other units include headings, labels, link labels, and short fields.
Each visible field separated by `::` or `|` counts separately.
The footer company signature and the reLovify pill stay unchanged. They do not count as sentences.
Comments, destinations, and machine keys do not count.

## content/en/caio.md

| Block ID | Current English | New English | Spanish source | Reason |
| --- | --- | --- | --- | --- |
| partida | Where most companies start | The starting point | El punto de partida | meaning differed. The old heading adds a claim about most companies. |
| direccion | — | It includes a clear strategy for what comes next. | Incluye una estrategia clara para lo que sigue. | missing. Restore the strategy sentence. Reuse the existing English wording for the strategy. |
| direccion | — | In English, this role is called Chief AI Officer, working on a fractional basis. | En inglés, a este papel se le llama Chief AI Officer fraccional. | missing. Restore the role name. Reuse the sentence from the approved English how-we-work page. |
| agenda | — | Prefer to tell us in writing first? | ¿Prefieres contarnos antes por escrito? | missing. Restore the written-contact option. Reuse the protected English home contact wording. |
| agenda | — | [Six short questions.](https://ophiasoul.ai/solicitud) | [Seis preguntas cortas.](https://ophiasoul.ai/solicitud) | missing. Restore the link. Keep the Spanish source target. This page has no English twin. |

| Block ID | Sentences kept word for word | Other text units kept word for word |
| --- | ---: | ---: |
| front matter | 1 | 1 |
| 01 | 2 | 2 |
| partida | 3 | 0 |
| direccion | 5 | 2 |
| calc | 4 | 25 |
| paquetes | 5 | 6 |
| recorrido | 6 | 10 |
| nombre | 5 | 1 |
| agenda | 3 | 2 |
| 09 | 0 | 3 |

## content/en/conditions.md

| Block ID | Current English | New English | Spanish source | Reason |
| --- | --- | --- | --- | --- |
| calculadora | The figures are sample companies built from public sources, not measurements of your company. | The figures are from sample companies built from public sources, not measurements of your company. | Las cifras son de empresas de ejemplo construidas con fuentes públicas, no mediciones de tu empresa. | meaning differed. Add the missing preposition. The figures come from sample companies. |

| Block ID | Sentences kept word for word | Other text units kept word for word |
| --- | ---: | ---: |
| front matter | 0 | 1 |
| 01 | 0 | 1 |
| cuatro-meses | 1 | 1 |
| garantia | 2 | 1 |
| calculadora | 3 | 1 |
| lista | 1 | 1 |
| 06 | 0 | 2 |

## content/en/home.md

| Block ID | Current English | New English | Spanish source | Reason |
| --- | --- | --- | --- | --- |
| nosotros | Instead of actions no one can see | Instead of acting blindly | En vez de acciones a ciegas | meaning differed. The Spanish describes acting without guidance. The old English describes actions that others cannot see. |
| nosotros | Specialised, private context | Private context | Contexto privado | meaning differed. Remove the extra adjective from the label. Keep specialised in the body, where the Spanish includes it. |
| nosotros | Governance built for you, with auditable records and clear accountability. | Governance built for you, with auditable records and clear owners. | Gobernanza a la medida, con registros auditables y responsables claros. | meaning differed. Restore the reference to responsible people. Reuse owner from the existing English pages. |
| preguntas | He leads your AI program alongside you, from within your company. | He leads your AI program with you, from inside your operation. | Dirige contigo tu programa de IA, desde dentro de tu operación. | meaning differed. Keep the reference to the operation. Reuse the approved English about-page sentence. |

| Block ID | Sentences kept word for word | Other text units kept word for word |
| --- | ---: | ---: |
| front matter | 1 | 1 |
| b01 | 2 | 3 |
| work-with | 0 | 2 |
| personas | 5 | 7 |
| recorrido | 4 | 7 |
| nosotros | 9 | 16 |
| paquetes | 3 | 6 |
| preguntas | 15 | 4 |
| agenda | 3 | 2 |
| 09 | 0 | 5 |

## Translation notes

No translation remains unresolved.
The home label «En vez de acciones a ciegas» becomes “Instead of acting blindly.” It refers to how an action is taken.
The governance sentence «Gobernanza a la medida, con registros auditables y responsables claros.» becomes “Governance built for you, with auditable records and clear owners.” Owners means the people responsible.
The calculator keeps “Full-time equivalents” for «Personas (tiempo completo)». It describes the existing full-time staffing basis.

## File results

| File | Change |
| --- | --- |
| content/en/caio.md | Apply the sentence changes listed above. |
| content/en/conditions.md | Apply the sentence changes listed above. |
| content/en/home.md | Apply the sentence changes listed above. |
| en/caio.html | Rebuild the English page from its content file. |
| en/conditions.html | Rebuild the English page from its content file. |
| en/index.html | Rebuild the English page from its content file. |
| preview/light/en/caio.html | Rebuild the English page from its content file. |
| preview/light/en/conditions.html | Rebuild the English page from its content file. |
| preview/light/en/index.html | Rebuild the English page from its content file. |
| preview/dark/en/caio.html | Rebuild the English page from its content file. |
| preview/dark/en/conditions.html | Rebuild the English page from its content file. |
| preview/dark/en/index.html | Rebuild the English page from its content file. |
| preview/mix/en/caio.html | Rebuild the English page from its content file. |
| preview/mix/en/conditions.html | Rebuild the English page from its content file. |
| preview/mix/en/index.html | Rebuild the English page from its content file. |
| tools/re-twin-round11-report.md | Add the sentence report, counts, and check receipts. |
| tools/re-twin-round11.diff | Add the exact content diff for review. |

Hash comparison confirms that the three Spanish sources and the existing CSS, scripts, images, and unrelated sampled pages did not change.
The build wrote 66 files. Rebuilt files with the same bytes do not add a content change.

## Check receipts

The normal build passed. It wrote 66 files.
The full check stopped at the Chrome page-weight step. Its local server failed with `listen EPERM: operation not permitted 127.0.0.1`.
The browser measurement did not produce page weights.
The commands below use an in-memory bypass for that step where stated. The bypass returns true from `check_pages`. It does not change build code.
The bypass leaves content validation, twin parity, number parity, asset checks, and stale-output comparisons active.

The first calculator test failed on a trial label change. The final content restores the existing label. The next calculator test passed.
The first design-audit harness patched the wrong build-module instance. One test still reached the blocked browser step. The corrected harness patches the suite's own build module.

The browser-only tools did not run: `tools/check_hero_symbol.py`, `tools/check_hero_transform.py`, `tools/check_page_weight.py`, `tools/check_flow_labels.mjs`, `tools/check_calculator_ux.mjs`, `tools/check_estimate_pdf.mjs`, `tools/check_lead_payload.mjs`, and `tools/check_touch_scroll.mjs`.
The browser entry point and browser self-test in `tools/page_weight.mjs` also remain unverified.
The offline accounting tests in `tools/test_page_weight.py` did run.

Git status could not read the parent repository metadata from this sandbox.
No commit ran. The runner instructions reserve the commit for the runner.
No page was pushed, deployed, or published.

Python launcher cache warnings did not stop these commands. The exit codes below record the results.

### Receipt 1

```sh
pwd
```

Exit code: 0.

```text
Printed the current worktree path.
```

### Receipt 2

```sh
git status --short
```

Exit code: 128.

```text
Blocked. The sandbox denies the global Git configuration.
```

### Receipt 3

```sh
rg --files -g 'AGENTS.md' -g 'build.py' -g 'tools/**' -g 'content/**'
```

Exit code: 0.

```text
Listed content, build code, and tools. No repository AGENTS.md appeared.
```

### Receipt 4

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 TMPDIR="$PWD" git status --short
```

Exit code: 128.

```text
Blocked. The sandbox cannot read the parent repository metadata for this worktree.
```

### Receipt 5

```sh
python3 -c 'from pathlib import Path
import json, hashlib
p=Path(".round11-baseline.json"); state=json.loads(p.read_text())
for f in sorted(Path("preview").rglob("*.html")):
 state["hashes"][f.as_posix()]=hashlib.sha256(f.read_bytes()).hexdigest()
p.write_text(json.dumps(state,ensure_ascii=False))
print("Baseline now covers",len(state["hashes"]),"files, including all preview HTML.")'
```

Exit code: 0.

```text
Baseline now covers 100 files, including all preview HTML.
```

### Receipt 6

```sh
python3 build.py
```

Exit code: 0.

```text
build.py: the browser page-weight check runs in --check.
build.py: wrote 66 file(s); site ground: mix; art: on.
```

### Receipt 7

```sh
python3 build.py
```

Exit code: 0.

```text
build.py: the browser page-weight check runs in --check.
build.py: wrote 66 file(s); site ground: mix; art: on.
```

### Receipt 8

```sh
node tools/check_scroll_motion.mjs
```

Exit code: 0.

```text
8 controller checks passed. Browser rendering is not tested.
```

### Receipt 9

```sh
node tools/check_hero_matrix.mjs
```

Exit code: 0.

```text
PASS source and built wire motion: phone, tablet, wide; masked round glows, sweep, no traces, reduced motion, delayed load, pause, resize, cached layout
```

### Receipt 10

```sh
node tools/check_design_audit.mjs
```

Exit code: 0.

```text
28 behavior checks passed. Browser rendering and native range behavior are not tested.
```

### Receipt 11

```sh
python3 tools/test_page_weight.py
```

Exit code: 0.

```text
Ran 9 tests in 1.434s
OK
```

### Receipt 12

```sh
python3 tools/check_scroll_motion.py
```

Exit code: 0.

```text
Ran 5 tests in 0.638s
OK
```

### Receipt 13

```sh
python3 tools/check_site_motion.py
```

Exit code: 0.

```text
Ran 4 tests in 0.172s
OK
```

### Receipt 14

```sh
python3 tools/check_hero_motion.py
```

Exit code: 0.

```text
Ran 8 tests in 22.324s
OK
```

### Receipt 15

```sh
python3 tools/check_calculator.py
```

Exit code: 1.

```text
AssertionError: ('en/caio.html', 'Full-time equivalents')
```

### Receipt 16

```sh
python3 build.py --check
```

Exit code: 1.

```text
page-weight: listen EPERM: operation not permitted 127.0.0.1
build.py: page-weight budget failed. Nothing was written.
```

### Receipt 17

```sh
python3 tools/check_twin_parity.py
```

Exit code: 0.

```text
Ran 11 tests in 0.041s
OK
```

### Receipt 18

```sh
python3 build.py
```

Exit code: 0.

```text
build.py: the browser page-weight check runs in --check.
build.py: wrote 66 file(s); site ground: mix; art: on.
```

### Receipt 19

```sh
python3 -c 'import runpy, sys
from unittest.mock import patch
sys.path.insert(0, "tools")
with patch("build.check_pages", return_value=True):
 runpy.run_path("tools/check_design_audit.py", run_name="__main__")'
```

Exit code: 1.

```text
Ran 49 tests in 61.489s
FAIL: test_check_mode_rejects_internal_codes_only_in_served_html (__main__.DesignAuditChecks)
AssertionError: 1 != 0
FAILED (failures=1)
```

### Receipt 20

```sh
python3 tools/check_calculator.py
```

Exit code: 0.

```text
PASS: independent datasets, exact English and Spanish totals, market-free code and status-driven notices.
PASS: both currencies, all four samples, eight generated calculators, accessible controls and no-script figures.
PASS: each calculator shows its starting figures note once, in the realistic panel.
PASS: all samples and both horizons have monotonic hours and money curves with exact endpoints; eight initial charts have accessible descriptions and formula-matched tables.
PASS: notes group definitions, assumptions and limits; each has one definition list and one source target in both languages.
PASS: assumptions retain the dataset-driven method diagram and six accessible formula lines in both languages.
PASS: closed notes retain all four definitions; department labels and diagram glyphs are decorative; other icons retain names and titles.
PASS: JavaScript behavior includes the changed-control back/forward-cache case in both languages.
PASS: source links and restored hashes open both folds, then focus and scroll to the source summary in both languages.
```

### Receipt 21

```sh
python3 .round11-review.py
```

Exit code: 0.

```text
PASS: every content edit has a report row.
PASS: all front matter and all 11 protected home lines stay unchanged.
PASS: all seven FAQ headings stay unchanged.
PASS: 100 baseline file hashes restrict changes to the three English sources and their preview HTML.
Wrote tools/re-twin-round11-report.md and tools/re-twin-round11.diff.
```

### Receipt 22

```sh
python3 -c 'from pathlib import Path
import json,hashlib
s=json.loads(Path(".round11-baseline.json").read_text())
for name in ("content/caio.md", "content/condiciones.md", "content/home.md"):
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==s["hashes"][name], name
 print("PASS unchanged Spanish source:", name)
for name in s["original"]:
 old=s["original"][name].split("---",2)[1]
 new=Path(name).read_text().split("---",2)[1]
 assert old==new, name
 print("PASS unchanged front matter:", name)'
```

Exit code: 0.

```text
PASS unchanged Spanish source: content/caio.md
PASS unchanged Spanish source: content/condiciones.md
PASS unchanged Spanish source: content/home.md
PASS unchanged front matter: content/en/caio.md
PASS unchanged front matter: content/en/conditions.md
PASS unchanged front matter: content/en/home.md
```

### Receipt 23

```sh
python3 -c 'import sys, unittest
from unittest.mock import patch
sys.path.insert(0, "tools")
import check_design_audit as audit
with patch.object(audit.build, "check_pages", return_value=True):
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(audit))
raise SystemExit(not result.wasSuccessful())'
```

Exit code: 0.

```text
Ran 49 tests in 61.948s
OK
```

### Receipt 24

```sh
rg -n '^(def main|if __name__|import |from |const |.*add_argument|.*subprocess|.*check_|.*write_|.*\.write|.*unlink|.*rmtree)|Chrome|chromium|playwright' build.py tools/check*.py tools/check*.mjs
```

Exit code: 0.

```text
Listed check entry points, writes, and browser dependencies.
```

### Receipt 25

```sh
sed -n '130,175p' tools/check_hero_motion.py
rg -n 'missing|Chrome|existsSync\(CHROME\)|listen\(' tools/page_weight.mjs
```

Exit code: 0.

```text
Confirmed the Chrome dependency and the local HTTP server used by browser page-weight accounting.
```

### Receipt 26

```sh
python3 -c 'from pathlib import Path
import json,hashlib
s=json.loads(Path(".round11-baseline.json").read_text())
changed=[n for n,h in s["hashes"].items() if hashlib.sha256(Path(n).read_bytes()).hexdigest()!=h]
print("Changed files since baseline:")
print("\n".join(changed))'
```

Exit code: 0.

```text
The first build changed the English caio and home content and their six preview HTML files. The later conditions edit added its source and three preview changes.
```

### Receipt 27

```sh
python3 -c 'import sys, unittest
from unittest.mock import patch
sys.path.insert(0, "tools")
import check_content_guards as guards
with patch.object(guards.build, "check_pages", return_value=True):
 result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(guards))
raise SystemExit(not result.wasSuccessful())'
```

Exit code: 0.

```text
Ran 7 tests in 92.388s
OK
```

### Receipt 28

```sh
python3 -c 'import build
from unittest.mock import patch
with patch.object(build, "check_pages", return_value=True):
 raise SystemExit(build.main(["--check"]))'
```

Exit code: 0.

```text
build.py --check: 142 blocks in 15 page(s) pass the readability rules; reading measure about 63 characters a line; site ground: mix; art: on.
build.py --check: every built page matches its content file.
```

### Receipt 29

```sh
python3 -c 'from pathlib import Path
import hashlib,json,re
state=json.loads(Path(".round11-baseline.json").read_text())
changed=[]
for name,digest in state["hashes"].items():
 path=Path(name)
 assert path.exists(), name
 if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
  assert name in state["original"] or re.fullmatch(r"preview/(light|dark|mix)/en/(caio|conditions|index)\.html",name), name
  changed.append(name)
assert len(changed)==12, changed
assert not list(Path.cwd().glob(".placeholder-fixture-*"))
print("PASS final scope: three English sources and nine preview HTML files differ in the 100-file baseline.")
print("PASS: all baseline files still exist. No placeholder fixture remains.")
Path(".round11-baseline.json").unlink()
Path(".round11-review.py").unlink()
print("Removed the two temporary review files created during this run.")'
```

Exit code: 0.

```text
PASS final scope: three English sources and nine preview HTML files differ in the 100-file baseline.
PASS: all baseline files still exist. No placeholder fixture remains.
Removed the two temporary review files created during this run.
```

The temporary review helper and baseline file are not deliverables. The report and content diff remain in tools/.
