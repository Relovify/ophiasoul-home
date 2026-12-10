# Page-weight budget report

The build gate rejects the current site.
It measures 60 pages.
57 pages exceed 500 KB.
3 pages pass.
No counted image exceeds 250 KB.
No referenced local file is missing.

The heaviest page is `solicitud.html`.
Its first-load weight is 1,867,174 bytes (1,823.41 KB).
Its margin under 500 KB is -1,355,174 bytes (-1,323.41 KB).
It exceeds the budget by 1,323.41 KB.
No positive margin exists.

## Files changed

- `build.py` imports the shared measurement and report functions. It exposes all HTML build targets. Both build modes enforce the budget before the write stage. A `--page` build still measures all 60 targets.
- `tools/check_page_weight.py` adds the measurement, fixed budgets, per-page output, and temporary self-test. It uses the Python standard library.
- `tools/test_page_weight.py` adds 10 offline regression tests.
- `tools/page-weight-report.md` records the results and command receipts.

## Measurement rule

KB means 1,024 bytes.
The page limit is 512,000 bytes.
The image limit is 256,000 raw bytes.
Text transfers use gzip level 9.
Each page counts each resolved local file once.
The checker selects the largest WebP candidate in a picture.
It skips lazy images.
It follows included CSS imports and asset URLs.
The CSS rule counts declared responsive and format alternatives in each included stylesheet.
It does not evaluate CSS selectors or media conditions.
CSS supports-condition URLs only test syntax and cause no download.
Data URLs and fragment paints add no separate transfer.
The containing HTML or CSS already includes their bytes.
The measurement is a weight model.
It is not an elapsed-time browser test.

## Per-page results

| Path | First-load KB | Bytes | Largest file | Largest KB | Result |
| --- | ---: | ---: | --- | ---: | --- |
| `404.html` | 263.56 | 269,886 | `glyph.png` | 210.80 | PASS |
| `aviso-de-privacidad.html` | 1654.40 | 1,694,108 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `caio.html` | 1667.89 | 1,707,923 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `condiciones.html` | 1650.90 | 1,690,518 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `cuestionario-clickfocus.html` | 416.08 | 426,069 | `assets/art-gears-dark.webp` | 223.28 | PASS |
| `en/about.html` | 1653.50 | 1,693,180 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `en/ai-vendor-checklist.html` | 1653.01 | 1,692,682 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `en/caio.html` | 1665.45 | 1,705,425 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `en/conditions.html` | 1650.82 | 1,690,438 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `en/how-we-work.html` | 1651.67 | 1,691,306 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `en/index.html` | 1654.29 | 1,693,990 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `en/privacy-notice.html` | 1654.31 | 1,694,015 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `explicacion-consultoria.html` | 1651.77 | 1,691,417 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `index.html` | 1654.46 | 1,694,171 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `lista-de-verificacion.html` | 1653.20 | 1,692,875 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/aviso-de-privacidad.html` | 1654.42 | 1,694,125 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/caio.html` | 1667.91 | 1,707,941 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/condiciones.html` | 1650.91 | 1,690,533 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/en/about.html` | 1653.52 | 1,693,201 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/en/ai-vendor-checklist.html` | 1653.03 | 1,692,699 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/en/caio.html` | 1665.47 | 1,705,439 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/en/conditions.html` | 1650.83 | 1,690,454 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/en/how-we-work.html` | 1651.68 | 1,691,325 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/en/index.html` | 1654.29 | 1,693,998 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/en/privacy-notice.html` | 1654.33 | 1,694,033 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/explicacion-consultoria.html` | 1651.79 | 1,691,437 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/index.html` | 1654.48 | 1,694,183 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/lista-de-verificacion.html` | 1653.21 | 1,692,891 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/dark/quien-esta-detras.html` | 1653.73 | 1,693,424 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/aviso-de-privacidad.html` | 1654.42 | 1,694,123 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/caio.html` | 1667.91 | 1,707,939 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/condiciones.html` | 1650.91 | 1,690,529 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/en/about.html` | 1653.52 | 1,693,200 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/en/ai-vendor-checklist.html` | 1653.03 | 1,692,698 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/en/caio.html` | 1665.47 | 1,705,437 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/en/conditions.html` | 1650.83 | 1,690,451 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/en/how-we-work.html` | 1651.68 | 1,691,324 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/en/index.html` | 1654.25 | 1,693,951 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/en/privacy-notice.html` | 1654.33 | 1,694,031 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/explicacion-consultoria.html` | 1651.79 | 1,691,435 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/index.html` | 1654.43 | 1,694,136 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/lista-de-verificacion.html` | 1653.21 | 1,692,890 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/light/quien-esta-detras.html` | 1653.73 | 1,693,423 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/aviso-de-privacidad.html` | 1654.42 | 1,694,123 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/caio.html` | 1667.91 | 1,707,939 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/condiciones.html` | 1650.91 | 1,690,533 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/en/about.html` | 1653.52 | 1,693,200 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/en/ai-vendor-checklist.html` | 1653.03 | 1,692,698 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/en/caio.html` | 1665.47 | 1,705,437 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/en/conditions.html` | 1650.83 | 1,690,452 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/en/how-we-work.html` | 1651.68 | 1,691,325 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/en/index.html` | 1654.29 | 1,693,998 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/en/privacy-notice.html` | 1654.33 | 1,694,032 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/explicacion-consultoria.html` | 1651.79 | 1,691,436 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/index.html` | 1654.48 | 1,694,184 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/lista-de-verificacion.html` | 1653.21 | 1,692,890 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `preview/mix/quien-esta-detras.html` | 1653.73 | 1,693,423 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `questionnaire-joe-sampson.html` | 416.84 | 426,846 | `assets/art-gears-dark.webp` | 223.28 | PASS |
| `quien-esta-detras.html` | 1653.72 | 1,693,406 | `assets/hero-r71.avif` | 233.66 | FAIL |
| `solicitud.html` | 1823.41 | 1,867,174 | `assets/hero-r71.avif` | 233.66 | FAIL |

## External resource URLs

None.
The checker found zero external resource URLs.
Navigation links and metadata URLs do not request first-load assets.

## Required checks

All nine existing tool checks passed at base.
The serial base `python3 build.py --check` also passed.
It confirmed that every built page matched its content file.

| Exact command | Base exit | Final exit | Final result |
| --- | ---: | ---: | --- |
| `python3 build.py` | Not run | 1 | 57 pages exceed 512,000 bytes. The gate prints Nothing was written. |
| `python3 build.py --check` | 0 | 1 | The same 57 pages exceed 512,000 bytes. The gate prints Nothing was written. |
| `python3 tools/check_design_audit.py` | 0 | 1 | 49 tests ran. 48 passed. One failed because it expects build.main(['--check']) to return 0 for the overweight base site. |
| `node tools/check_design_audit.mjs` | 0 | 0 | 28 behavior checks passed. |
| `node tools/check_scroll_motion.mjs` | 0 | 0 | 8 controller checks passed. |
| `node tools/check_hero_matrix.mjs` | 0 | 0 | Source and built motion checks passed for phone, tablet, and wide layouts. |
| `python3 tools/check_calculator.py` | 0 | 0 | Both datasets, all four samples, eight calculators, and 28 behavior checks passed. |
| `python3 tools/check_hero_motion.py` | 0 | 0 | 8 tests passed. |
| `python3 tools/check_scroll_motion.py` | 0 | 0 | 5 tests passed. |
| `python3 tools/check_site_motion.py` | 0 | 0 | 4 tests passed. |
| `python3 tools/check_content_guards.py` | 0 | 1 | 7 tests ran. One test produced two assertion failures. It expects clean full build checks to return 0 for the overweight base site. |
| `python3 tools/check_page_weight.py` | Not present | 1 | 60 page rows. 57 failures. 3 passes. Zero missing files. |
| `python3 tools/check_page_weight.py --self-test` | Not present | 0 | The 600 KB image fails both limits. The 100 KB first load passes. |
| `python3 tools/test_page_weight.py` | Not present | 0 | 10 regression tests passed. |
| `python3 build.py --page home` | Not run | 1 | Measures all 60 pages. Reports the same 57 failures. Writes no site files. |

The self-test measured `fail.html` at 614,441 bytes (600.04 KB).
Its image was 614,400 bytes.
The self-test measured `pass.html` at 102,441 bytes (100.04 KB).
It removed all throwaway files when it finished.

The first baseline batch ran checks in parallel.
In that batch, `python3 build.py --check`, `python3 tools/check_design_audit.py`, and `python3 tools/check_content_guards.py` each exited 1.
Their temporary HTML fixtures affected the shared site scan.
Each command then passed with exit 0 in a serial rerun before the build gate changed.
The other seven baseline commands passed in the first batch.
All final required checks ran serially.
The two final Python suite failures occur because their clean-site assertions expect a zero exit from the full build check.
The new budget rule rejects the unchanged base site.
The existing suites were not edited to suppress this failure.

## Output comparison receipt

The orchestration check compared the captured page rows from the four commands below.
It required 60 equal rows, exit 1, and the message `Nothing was written.` from each build command.
It passed.

```javascript
const lines = output => output.split("\n").filter(line => /^[^ ]+\.html \| /.test(line));
const standalone = lines(load("weightCheckStart")[0].value.output);
const checks = [...load("finalChecks").slice(0, 2), {
  cmd: "python3 build.py --page home",
  output: load("partialCheckStart").output + load("partialCheckResult").output,
  exit_code: load("partialCheckResult").exit_code
}];
for (const check of checks) {
  const rows = lines(check.output);
  if (rows.length !== 60 || JSON.stringify(rows) !== JSON.stringify(standalone) ||
      !check.output.includes("Nothing was written.") || check.exit_code !== 1)
    throw new Error("Output mismatch: " + check.cmd);
}
```

## Byte comparison receipt

Exact command:

```sh
python3 -c 'from pathlib import Path; import hashlib,json; root=Path.cwd(); base=json.loads(Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T230552Z-code-codex-gr-186-20261210t230551z-843d/tmp/page-weight-base.json").read_text()); removed=[name for name in base if not (root/name).is_file()]; changed=[name for name,digest in base.items() if (root/name).is_file() and hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest]; html=[name for name in base if name.endswith(".html")]; assert not removed, removed; assert changed==["build.py"], changed; print("PASS:",len(html),"HTML files are byte-identical to the base snapshot"); print("PASS: all base files outside build.py are byte-identical; no base files were removed"); print("Changed base files:",", ".join(changed))'
```

Result: exit 0.
All 60 HTML files match the base snapshot byte for byte.
All base files outside `build.py` match their base hashes.
No base file was removed.
The normal build rejected the pending output before it wrote a site file.

## Inspection receipts


Exact command:

```sh
pwd && git status --short && rg --files -g 'build.py' -g 'tools/*' -g 'AGENTS.md' -g '*.html' -g '.gitignore'
```

Exit 128. pwd printed the current worktree. Git could not read the global configuration. The final rg command did not run.

Exact command:

```sh
env GIT_CONFIG_GLOBAL=/dev/null TMPDIR=/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T230552Z-code-codex-gr-186-20261210t230551z-843d/tmp git status --short
```

Exit 128. Git could not read the worktree metadata outside this directory.

Exact command:

```sh
rg --files -g 'build.py' -g 'tools/*' -g 'AGENTS.md' -g '*.html' -g '.gitignore'
```

Exit 0. Listed the build script, HTML pages, tools, and ignore file.

Exact command:

```sh
sed -n '1,220p' build.py
```

Exit 0. Read the build imports and asset planning code.

Exact command:

```sh
rg -n 'def (main|build|planned)|write_|--check|check_|temp|outputs|pages|argparse' build.py
```

Exit 0. Found the output planning, checks, and final write stage.

Exact command:

```sh
tail -n 300 build.py
```

Exit 0. Read the build entry point and output staging code.

Exact command:

```sh
sed -n '1,100p' tools/check_design_audit.py && sed -n '1,100p' tools/check_design_audit.mjs && sed -n '1,100p' tools/check_scroll_motion.mjs && cat .gitignore
```

Exit 0. Read the existing offline checks and ignore rule.

Exact command:

```sh
rg -n '<(link|script|picture|source|img|base)|url\(' index.html en/index.html assets/site.css 404.html
```

Exit 0. Found HTML resource tags and CSS asset references. Tool output was truncated.

Exact command:

```sh
sed -n '2540,2685p' build.py
```

Exit 0. Confirmed that the build assembles all output before writing it.

Exact command:

```sh
sed -n '1,85p' tools/check_design_audit.mjs && sed -n '1,85p' tools/check_scroll_motion.mjs && sed -n '1,70p' tools/check_hero_matrix.mjs && cat .gitignore
```

Exit 0. Confirmed the JavaScript checks use offline adapters.

Exact command:

```sh
python3 - <<'PY'
from pathlib import Path
import re
for name in ['assets/site.css','index.html','404.html']:
 s=Path(name).read_text()
 if name.endswith('.css'):
  for v in sorted(set(re.findall(r'url\([\'\"]?([^\)\'\"]+)',s))):
   if v.startswith(('data:','#')): continue
   p=Path('assets')/v
   print(v,p.stat().st_size if p.is_file() else 'MISSING')
 else:
  from html.parser import HTMLParser
  class P(HTMLParser):
   def handle_starttag(self,t,a):
    if t in ['link','script','img','source','base']: print(t,dict(a))
  print(name);P().feed(s)
PY
```

Exit 1. The shell could not create its here-document temporary file. Python did not run.

Exact command:

```sh
rg -n 'subprocess|write_|unlink|requests|urlopen|fetch\(|https?://|TemporaryDirectory|import ' tools/check_design_audit.py tools/check_calculator.py tools/check_hero_motion.py tools/check_scroll_motion.py tools/check_site_motion.py tools/check_content_guards.py
```

Exit 0. Found offline imports, local subprocesses, and temporary fixtures.

Exact command:

```sh
python3 -c 'from pathlib import Path; import re; s=Path("assets/site.css").read_text(); paths=sorted(set(re.findall(r"url\(\s*([^)]*)\)",s))); [(print(v, (Path("assets")/v.strip(chr(34)+chr(39))).stat().st_size if (Path("assets")/v.strip(chr(34)+chr(39))).is_file() else "MISSING")) for v in paths if not v.startswith(("data:","#",chr(34)+"data:",chr(39)+"data:"))]'
```

Exit 0. Listed CSS asset sizes. The absent AVIF name occurs only in an @supports syntax probe. The checker excludes these probes by syntax.

Exact command:

```sh
python3 -c 'from pathlib import Path; import hashlib,json; root=Path.cwd(); files={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}; Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T230552Z-code-codex-gr-186-20261210t230551z-843d/tmp/page-weight-base.json").write_text(json.dumps(files)); print("Saved base hashes for",len(files),"files")'
```

Exit 0. Saved base hashes for 211 files before edits.

Exact command:

```sh
sed -n '1,100p' tools/check_content_guards.py && sed -n '640,720p' tools/check_design_audit.py && sed -n '1,28p' index.html
```

Exit 0. Found tests that create temporary HTML and tests that expect a successful full build check.

## Measurement export receipt

Exact command:

```sh
python3 -c 'from pathlib import Path; import json; from dataclasses import asdict; import build; from tools.check_page_weight import measure_pages; root=Path.cwd(); results=measure_pages(root,build.built_html_paths(build.load_pages(None))); rows=[dict(page=r.page,total=r.total,largest=r.largest,failures=r.failures,missing=sorted(r.missing),external=sorted(r.external)) for r in results]; Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T230552Z-code-codex-gr-186-20261210t230551z-843d/tmp/page-weight-results.json").write_text(json.dumps(rows)); largest=max(results,key=lambda r:r.total); print("Pages:",len(results),"; failures:",sum(bool(r.failures) for r in results),"; external resources:",len(set().union(*(r.external for r in results))),"; missing files:",sum(len(r.missing) for r in results)); print("Heaviest:",largest.page,largest.total,"bytes; margin:",512000-largest.total,"bytes")'
```

Result: exit 0.
It measured 60 pages.
It found 57 failures, zero external resource URLs, and zero missing files.
It recorded the heaviest page at 1,867,174 bytes.
Its margin is -1,355,174 bytes.

## Final scope receipt

Exact command:

```sh
python3 -c 'from pathlib import Path; import hashlib,json; root=Path.cwd(); base=json.loads(Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T230552Z-code-codex-gr-186-20261210t230551z-843d/tmp/page-weight-base.json").read_text()); current={p.relative_to(root).as_posix():p for p in root.rglob("*") if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}; added=sorted(set(current)-set(base)); removed=sorted(set(base)-set(current)); changed=sorted(n for n in base if n in current and hashlib.sha256(current[n].read_bytes()).hexdigest()!=base[n]); assert not removed, removed; assert changed==["build.py"], changed; assert added==["tools/check_page_weight.py","tools/page-weight-report.md","tools/test_page_weight.py"], added; print("PASS: only build.py changed among base files; no files were removed"); print("Added files:",", ".join(added))'
```

Result: exit 0.
Only `build.py` changed among the base files.
The three added files are under `tools/`.
No base file was removed.

## Limits and work left

The current site does not meet the new budget.
No content, CSS, image, or HTML output was changed to reduce weight.
The brief requires work to stop when an existing page exceeds the limit.
The page table names every failure.

Git could not read the worktree metadata under the configured access boundary.
The requested `git diff --stat` comparison could not run.
The hash comparison above verifies the available base snapshot instead.
No git write command ran.
The runner must create the commit.
No push, deployment, publication, network request, or outside service action ran.
