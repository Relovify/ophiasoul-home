# Calculator v8, round 2 receipts

The changes stay in this worktree.
The runner must make the commit.
No network request was made.
No tracked file was deleted or renamed.

## Changed files

- `build.py`: Move the chart after the results as a direct calculator child. Move the exact results and notes outside the department controls. Keep the sources inside the notes. Scale the SVG to the desktop plot box with its existing viewBox.
- `assets/site.css`: Keep the phone order and panel gaps. Add the full-width desktop chart row. Put the chart controls on the left. Put the plot on the right. Set the desktop plot height to 200 px. Put the notes in column 1, row 4. Keep the results column sticky. Put the realistic label below its line.
- `tools/check_calculator.py`: Check the direct chart parent and sibling order. Check the direct notes and exact-results parents. Check the nested diagram and sources. Restore the exact-results opening tag in the test parser input.
- `tools/check_design_audit.py`: Check the desktop grid, phone order, panel gaps, SVG sizing, sticky rules, and label placement.
- `caio.html`: Rebuild the Spanish calculator.
- `en/caio.html`: Rebuild the English calculator.
- `preview/light/caio.html`: Rebuild the Spanish light preview.
- `preview/light/en/caio.html`: Rebuild the English light preview.
- `preview/dark/caio.html`: Rebuild the Spanish dark preview.
- `preview/dark/en/caio.html`: Rebuild the English dark preview.
- `preview/mix/caio.html`: Rebuild the Spanish mixed preview.
- `preview/mix/en/caio.html`: Rebuild the English mixed preview.
- `calculator-v8-round-2-receipts.md`: Record commands and results.

The build wrote all 42 planned outputs.
Git could not provide a diff because it could not read the parent worktree metadata.

## Required checks

| Exact command | Result |
| --- | --- |
| `python3 -B build.py` | Exit 0. Wrote 42 files. |
| `python3 -B build.py --check` | Exit 0. All 90 blocks in 10 pages passed. Every generated page matched its content. |
| `python3 -B build.py --check --require-final` | Exit 0. All 90 blocks in 10 pages passed. Every generated page matched its content. |
| `python3 -B tools/check_calculator.py` | First run: exit 1. The parser omitted the exact-results opening tag. Final run after the parser fix: exit 0. Both currencies, all four samples, eight generated calculators, accessible descriptions, hidden tables, formulas, and notes checks passed. The nested JavaScript checks passed. |
| `node tools/check_design_audit.mjs` | Exit 0. All 24 behavior checks passed. Source clicks and restored hashes opened both folds in both languages. |
| `python3 -B tools/check_design_audit.py` | Exit 0. All 15 tests passed. |

The system Python launcher printed cache and file-event warnings.
The checks still returned the exit codes listed above.
The build printed its existing readability exceptions and season note.

The sample results stayed at these hours and money per month:

| Language | micro | small | mid | enterprise |
| --- | --- | --- | --- | --- |
| EN | 60 / $2,429 | 142 / $5,718 | 679 / $31,925 | 21,910 / $1,286,024 |
| ES | 75 / 9,624 | 150 / 28,675 | 1,203 / 204,135 | 9,843 / 2,014,641 |

## Inspection commands

Each command below returned exit 0 unless its result says otherwise.
The text searches found the named structure, styles, or checks.
The file reads returned the requested source lines.

```sh
pwd
```

Result: `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-170-20261204t015855z-6d29`.

```sh
git status --short
```

Result: Exit 128. The sandbox blocked the global Git config and system cache.

```sh
rg -n 'render_calculator_path|department-controls|calculator-notes-fold|exact-results|possible-path|openSources' build.py assets/site.css assets/site.js tools/check_calculator.py tools/check_design_audit.py tools/check_design_audit.mjs
sed -n '900,1000p' build.py
sed -n '1130,1250p' build.py
sed -n '550,715p' assets/site.css
sed -n '440,495p' assets/site.js
sed -n '1,220p' tools/check_calculator.py
sed -n '220,350p' tools/check_calculator.py
sed -n '410,480p' tools/check_calculator.py
sed -n '1,240p' tools/check_design_audit.py
sed -n '1,120p' tools/check_design_audit.mjs
rg --files -g '*playwright*' -g 'package.json' -g '*requirements*' -g '*calculator*'
```

Result: All returned exit 0. The file search found the calculator checker and the two calculator datasets.

```sh
sed -n '565,655p' assets/site.css
sed -n '665,710p' assets/site.css
sed -n '460,489p' assets/site.js
sed -n '1,65p' tools/check_calculator.py
sed -n '180,205p' tools/check_calculator.py
sed -n '235,335p' tools/check_calculator.py
sed -n '435,462p' tools/check_calculator.py
sed -n '1,75p' tools/check_design_audit.py
```

Result: All returned exit 0.

```sh
rg -n '960|dash-out|path-labels|path-level|browser|playwright' tools assets/site.js package.json
```

Result: Exit 2. The search found relevant matches. `package.json` does not exist.

```sh
rg -n '^\.calc|^\.dash|sample-calc|calculator-results|department-controls|possible-path' assets/site.css tools/check_design_audit.mjs tools/check_design_audit.py
sed -n '150,185p' tools/check_calculator.py
sed -n '390,435p' tools/check_calculator.py
```

Result: All returned exit 0.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 TMPDIR="$PWD" git status --short
```

Result: Exit 128. Git could not access the parent worktree metadata. No Git write command was run.

```sh
command -v node
command -v python3
command -v chromium
command -v google-chrome
command -v playwright
```

Result: Node resolved to `/opt/homebrew/bin/node`. Python resolved to `/usr/bin/python3`. The last three probes found no command. The combined shell call returned exit 1.

```sh
rg -n 'details\.fold|method-diagram|hashlib|sha256|site\.css|write_text|write_bytes' assets/site.css build.py tools/check_calculator.py
```

Result: Exit 0. Found the fold styles, diagram checks, stylesheet reference, and build output code.

```sh
ls -l '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' /opt/homebrew/bin/python3 /opt/homebrew/bin/git
```

Result: Exit 1. Chrome and Homebrew Python exist. Homebrew Git does not exist.

```sh
sed -n '350,370p' tools/check_calculator.py
sed -n '1735,1785p' build.py
```

Result: Both returned exit 0.

## Browser check

The first browser probe used this command:

```sh
node --input-type=module <<'JS'
import { mkdtempSync, rmSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { join } from 'node:path';
const profile = mkdtempSync(join(process.cwd(), '.calculator-browser-'));
try {
  const result = spawnSync('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', [
    '--headless', '--disable-gpu', '--disable-background-networking', '--disable-component-update',
    '--disable-sync', '--disable-extensions', '--no-first-run', '--no-default-browser-check',
    '--host-resolver-rules=MAP * ~NOTFOUND', '--user-data-dir=' + profile, '--dump-dom', 'about:blank'
  ], { encoding: 'utf8', timeout: 15000 });
  console.log(JSON.stringify({ status: result.status, signal: result.signal, error: result.error?.code,
    stdout: result.stdout?.trim(), stderr: result.stderr?.trim() }));
} finally {
  rmSync(profile, { recursive: true, force: true });
}
JS
```

Result: Exit 1. The shell could not create its temporary here-document file. Chrome did not start.

The second probe avoided the shell temporary file:

```sh
node --input-type=module -e 'import { mkdtempSync, rmSync } from "node:fs"; import { spawnSync } from "node:child_process"; import { join } from "node:path"; const profile = mkdtempSync(join(process.cwd(), ".calculator-browser-")); try { const result = spawnSync("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", ["--headless", "--disable-gpu", "--disable-background-networking", "--disable-component-update", "--disable-sync", "--disable-extensions", "--no-first-run", "--no-default-browser-check", "--host-resolver-rules=MAP * ~NOTFOUND", "--user-data-dir=" + profile, "--dump-dom", "about:blank"], { encoding: "utf8", timeout: 15000 }); console.log(JSON.stringify({ status: result.status, signal: result.signal, error: result.error?.code, stdout: result.stdout?.trim(), stderr: result.stderr?.trim() })); } finally { rmSync(profile, { recursive: true, force: true }); }'
```

Result: The Node wrapper returned exit 0. Chrome stopped with `SIGABRT`. Chrome produced no rendered output. The wrapper removed its temporary profile.

The two desktop viewport measurements remain unverified.
The checks verify CSS rules and behavior, but they cannot detect a rendered height overflow.
The remaining failure would be `scrollHeight > clientHeight` in the results at 1280×900 or 1280×800.
