# Home symbol shimmer report

The browser check failed.
Chrome exited with code -6 in all 16 cases.
The check produced no rendered measurements.
Browser visibility and viewport geometry remain unverified.

## Changed paths

- `src/site.css`: Set the default symbol opacity to zero. Set the shimmer peak to 0.4. Hide the symbol during art pause.
- `assets/site.css`: Rebuild the served stylesheet from the source.
- `tools/check_hero_motion.py`: Replace the round 8 symbol assertions. Check peak opacity, visible time, rise time, peak time, fall time, reduced motion, and art pause.
- `tools/check_hero_symbol.py`: Update the browser samples. Check a peak at most 0.45 and visible time under 1 second. Check zero opacity under reduced motion and art pause. Compare the sheen box before and during pause. Preserve a null duration when the animation is absent.
- `tools/check_hero_matrix.mjs`: Read geometry from the built JavaScript when the command has no argument. Keep all existing assertions.
- `tools/hero-shimmer-report.md`: Add this report.

Both symbol checks quote James:
"Symbol should appear very fast and subtle, like a shimmer. If motion is off, it should not be seen".

The image keeps opacity zero and its existing alt text.
The changes do not alter the sheen box geometry, colours, mask, or position.
The 7 second cycle keeps its existing 0.6 second initial delay.
The changes do not alter the r71 art, wire light, wire anchor, CTA spark, or flower rule.

## Timing

| Keyframe | Opacity | Band translation |
| --- | --- | --- |
| 0% | 0 | -60% |
| 3% | 0.4 | -10% |
| 4% | 0.4 | 10% |
| 11% | 0 | 60% |
| 100% | 0 | 60% |

The rise takes 0.21 seconds.
The peak lasts 0.07 seconds.
The fall takes 0.49 seconds.
The visible interval is 0.77 seconds per cycle.
The symbol stays at zero opacity for the remaining 6.23 seconds.

## Required check receipts

| Exact command | Result |
| --- | --- |
| `python3 build.py` | Exit 0. Wrote 50 files. |
| `python3 build.py --check` | Exit 0. All built files match. Validated 94 blocks in 11 pages. |
| `tools/check_hero_motion.py` | Exit 126. The file is not executable. |
| `python3 tools/check_hero_motion.py` | Exit 0. All 8 tests passed. |
| `tools/check_hero_symbol.py` | Exit 126. The file is not executable. |
| `python3 tools/check_hero_symbol.py` | Exit 1 on both runs. Chrome exited with code -6 in all 16 cases per run. No rendered measurements. |
| `tools/check_design_audit.py` | Exit 126. The file is not executable. |
| `python3 tools/check_design_audit.py` | Exit 0. All 46 tests passed. |
| `node tools/check_design_audit.mjs` | Exit 0. All 28 behavior checks passed. |
| `tools/check_site_motion.py` | Exit 126. The file is not executable. |
| `python3 tools/check_site_motion.py` | Exit 0. All 4 tests passed. |
| `node tools/check_hero_matrix.mjs` | First run: exit 1 because the geometry argument was absent. Final run: exit 0. Source and built wire motion passed on phone, tablet, and wide fixtures. |

The Python launcher printed cache and file event warnings.
These warnings did not prevent the build or Python contract tests from passing.
The Python motion suite also runs the matrix check with serialized source geometry.
That nested check passed.

## Environment receipts

| Exact command | Result |
| --- | --- |
| `pwd` | Exit 0. Returned the current worktree path. |
| `git status --short` | Exit 128. Global Git configuration access was denied. |
| `env GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 TMPDIR="$PWD" git status --short` | Exit 128. The worktree metadata path was not accessible as a Git repository. |
| `python3 --version` | Exit 0. Python 3.9.6. |
| `node --version` | Exit 0. Node v26.7.0. |

No command changed Git state.
The runner must create the commit.
No command requested more access.
No command used the network.

## Inspection receipts

Each command below returned exit 0.
The output supplied the existing symbol rules, motion checks, build writes, or pause behavior.

```sh
rg -n 'mark-sheen|markSheen|0\.85|reduced-motion' --glob '*.{css,py,mjs,html}'
```

```sh
sed -n '350,430p' src/site.css; sed -n '880,965p' src/site.css; sed -n '1020,1080p' src/site.css
```

```sh
cat tools/check_hero_motion.py tools/check_hero_symbol.py
```

```sh
cat tools/check_hero_matrix.mjs; cat tools/check_site_motion.py; sed -n '1,120p' build.py; rg -n 'chrom|browser|playwright|hero-symbol|heroSymbol|hero-symbol-reveal' tools build.py src/site.css .gitignore
```

```sh
cat tools/check_hero_symbol.py
```

```sh
cat tools/check_hero_motion.py
```

```sh
rg -n 'write_text|write_bytes|copy|unlink|rmtree|git|CSS_FILE|site.min|hero-metal-sweep' build.py tools/check_design_audit.py tools/check_design_audit.mjs .gitignore
```

```sh
sed -n '2460,2555p' build.py
```

```sh
rg -n 'art-paused|art-toggle' src/site.js index.html tools/check_design_audit.py
```

```sh
sed -n '1,95p' tools/check_design_audit.py
```

```sh
sed -n '175,210p' tools/check_design_audit.py
```

```sh
sed -n '1,24p' tools/check_hero_matrix.mjs
```

## File comparison receipts

The first snapshot command failed before Python ran.
The shell could not create its here document temporary file.

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib,json
root=Path('.')
print(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts}))
PY
```

The second snapshot command returned exit 1.
The shell could not create its here document temporary file.

```sh
node - <<'JS'
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const files = {};
function walk(dir) { for (const entry of fs.readdirSync(dir, {withFileTypes:true})) { if (['.git','__pycache__'].includes(entry.name)) continue; const p = path.join(dir, entry.name); if(entry.isDirectory()) walk(p); else if(entry.isFile()) files[p] = crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex'); } }
walk('.'); console.log(JSON.stringify(files));
JS
```

The command below returned exit 0 on each run.
It recorded 173 initial files.
The first comparison found five changed files and no removed files.
This report adds the sixth changed path.
The comparison excludes Git metadata and Python caches.

```sh
node -e 'const fs = require("node:fs"), path = require("node:path"), crypto = require("node:crypto"); const files = {}; function walk(dir) { for (const entry of fs.readdirSync(dir, {withFileTypes:true})) { if ([".git","__pycache__"].includes(entry.name)) continue; const p = path.join(dir, entry.name); if(entry.isDirectory()) walk(p); else if(entry.isFile()) files[p] = crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex"); } } walk("."); console.log(JSON.stringify(files));'
```

## Remaining work

Run the browser symbol check in an environment where Chrome can start.
Compare viewport boxes with a round 8 browser baseline there.
The direct Python script commands also require executable files or a Python interpreter prefix.
The runner must create the commit.
No deployment occurred.

Workspace path:
`/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-170-20261209t230313z-a47d`

