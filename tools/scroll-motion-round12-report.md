Browser checks failed. The transform check failed at both sizes with browser exit -6. The symbol check failed in all 16 cases with browser exit -6. Neither check produced a rendered measurement. The cause of the browser abort is unknown.

Five browser checks stopped because PLAYWRIGHT_CORE is unset. Their requirements appear below. No dependency was installed. No outside service was contacted.

Changed files:

- `src/site.js`: Restored `if (!cv || !cv.getContext) return;`.
- `assets/site.js`: Rebuilt JavaScript with `build.planned_assets()`. No other generated file changed.
- `tools/check_scroll_motion.mjs`: Added Path2D and Image constructors. Added the current script URL and the URL global. The image fixture reports dimensions after a microtask and calls onload. Its decode method returns that load promise. The artwork query now returns null for the absent matrix artwork. The fixture still checks the ray canvas. The matrix check covers the artwork.
- `tools/check_hero_matrix.mjs`: Added Path2D. Completed Image properties and delayed-load height. Kept its controlled image load.
- `tools/scroll-motion-round12-report.md`: Added this report.

No assertion changed. No visible content or style changed. No dependency changed. No file was deleted, renamed, or moved.

Unfinished items:

- Kept `.codex-scroll-motion-receipts.md`. The house rule allows no deletions. It explicitly overrides the later deletion request.
- Did not commit. The runner prohibits Git write commands and will commit the changes.
- Could not inspect Git status or origin/main. Git could not access the worktree metadata. The changed-path list uses file hashes captured before editing. It excludes Python bytecode caches.
- Browser measurements remain unverified. The offline canvas checks do not measure browser layout. A browser measurement failure can still reveal a layout defect.

Exact fixture lines added or replaced follow. Each number is the resulting source line.

`tools/check_scroll_motion.mjs`:

```text
54:   hero.querySelector = selector => selector === '.art-r71' ? null : ({ offsetLeft: width / 2, offsetTop: 64, offsetWidth: 240, offsetHeight: 240, offsetParent: hero, getBoundingClientRect: () => ({ top: 128, left: width / 2, width: 240, height: 240 }) });
57:     currentScript: { src: 'file:///offline/assets/site.js' },
79:     Path2D: class { moveTo() {} lineTo() {} arc() {} closePath() {} rect() {} },
80:     Image: class {
81:       constructor() { this._src = ''; this.onload = null; this.complete = false; this.naturalWidth = 0; this.naturalHeight = 0; }
82:       get src() { return this._src; }
83:       set src(value) {
84:         this._src = value;
85:         this.ready = Promise.resolve().then(() => {
86:           this.complete = true; this.naturalWidth = 616; this.naturalHeight = 736;
87:           if (this.onload) this.onload();
88:         });
89:       }
90:       decode() { return this.ready; }
91:     },
108:   runInNewContext(script, { document: doc, window: win, URL });
```

`tools/check_hero_matrix.mjs`:

```text
69:         Path2D: class { moveTo() {} lineTo() {} arc() {} closePath() {} rect() {} },
70:         Image: class { constructor() { image = this; this.src = ''; this.onload = null; this.complete = loaded; this.naturalWidth = loaded ? 616 : 0; this.naturalHeight = loaded ? 736 : 0; } },
85:         load() { image.complete = true; image.naturalWidth = 616; image.naturalHeight = 736; image.onload(); },
```

Check receipts follow. Python commands used this exact prefix to select the installed Homebrew interpreter: `PATH="/opt/homebrew/bin:$PATH"`.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 build.py --check
```

First run: exit 1. A concurrent audit test had created tmp71ihx0_1/internal-code.html. Separate rerun: exit 0. 94 blocks in 11 pages passed. Every built page matches its content file.

```sh
node tools/check_scroll_motion.mjs
```

Exit 0. 8 controller checks passed.

```sh
node tools/check_design_audit.mjs
```

Exit 0. 28 behavior checks passed.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 tools/check_calculator.py
```

Exit 0. All calculator checks passed. Its nested Node audit passed 28 behavior checks.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 tools/check_design_audit.py
```

Exit 0. 46 tests passed.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 tools/check_hero_motion.py
```

Exit 0. 8 tests passed.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 tools/check_scroll_motion.py
```

Exit 0. 5 tests passed.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 tools/check_site_motion.py
```

Exit 0. 4 tests passed.

```sh
node tools/check_hero_matrix.mjs
```

Exit 0. Source and built fixtures passed at 390, 768, and 1440 px. They cover reduced motion, delayed load, pause, resize, and cached layout. Maximum printed landmark error: 0.19001846264150615 px.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 tools/check_hero_transform.py
```

Exit 1. Both sizes failed. Browser exit -6. No rendered measurement.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 tools/check_hero_symbol.py
```

Exit 1. All 16 cases failed. Browser exit -6. No rendered measurement. This run did not reach the known viewport assertions.

```sh
node tools/check_calculator_ux.mjs
```

Exit 1. FAIL: Set PLAYWRIGHT_CORE. Requires PLAYWRIGHT_CORE to point to an installed playwright-core package. Requires CHROMIUM_PATH to point to an installed Chromium executable.

```sh
node tools/check_estimate_pdf.mjs
```

Exit 1. FAIL: Set PLAYWRIGHT_CORE. Requires PLAYWRIGHT_CORE and CHROMIUM_PATH for browser checks. The --offline mode needs neither variable.

```sh
node tools/check_flow_labels.mjs
```

Exit 1. FAIL: Set PLAYWRIGHT_CORE. Requires PLAYWRIGHT_CORE and CHROMIUM_PATH.

```sh
node tools/check_lead_payload.mjs
```

Exit 1. FAIL: Set PLAYWRIGHT_CORE. Requires PLAYWRIGHT_CORE and CHROMIUM_PATH.

```sh
node tools/check_touch_scroll.mjs
```

Exit 1. AssertionError: Set PLAYWRIGHT_CORE to the playwright-core package path. Requires PLAYWRIGHT_CORE and CHROMIUM_PATH. Its optional argument is a local base URL. Without an argument, it serves the current files locally.

```sh
node tools/check_estimate_pdf.mjs --offline
```

Exit 0. All 4 cases passed. Both locales and both horizons passed. Lowest text y=61.

Other command receipts follow. Each command appears exactly as run. Inspection output is summarized to avoid copying repository content.

```sh
pwd
```

Exit 0. Confirmed the current worktree path.

```sh
git status --short
```

Exit 128. Global Git configuration access failed. The system launcher also emitted cache errors.

```sh
rg --files -g 'AGENTS.md' -g '*check*' -g 'build.py' -g '*receipts*' -g 'package.json' -g '*site.js'
```

Exit 0. Listed source files, build script, root receipt file, and 15 check scripts. No AGENTS.md file appeared.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 TMPDIR="$PWD" git status --short
```

Exit 128. Git could not access the worktree metadata outside this directory. No Git write command ran.

```sh
rg -n 'Path2D|new Image|window.Image|window.Path2D|idleWork|createContext|window\s*=|sandbox|process.argv|playwright|puppeteer|chrom' src/site.js tools build.py
```

Exit 0. Found the guard, image creation, fixtures, and browser prerequisites.

```sh
sed -n '1,260p' tools/check_scroll_motion.mjs
```

Exit 0. Read the scroll fixture and its assertions.

```sh
sed -n '1,200p' build.py
```

Exit 0. Read the asset build function.

```sh
sed -n '160,410p' src/site.js
```

Exit 0. Read canvas initialization and drawing code.

```sh
sed -n '1,290p' tools/check_hero_motion.py
```

Exit 0. Read hero checks.

```sh
cat tools/check_hero_matrix.mjs tools/check_hero_transform.py
```

Exit 0. Read canvas fixture and browser transform check.

```sh
rg -n 'runInNewContext|window:|Path2D|Image|check_call|subprocess|add_argument|PLAYWRIGHT|CHROMIUM|process.argv|https?://|write_assets|planned_assets|--assets' tools/check* build.py
```

Exit 0. Found VM fixtures, browser requirements, and build entry points.

```sh
ls tools
```

Exit 0. Listed tools. Found 15 check scripts.

```sh
sed -n '1,115p' tools/check_hero_matrix.mjs
```

Exit 0. Read fixture setup and assertions.

```sh
cat tools/check_calculator_ux.mjs tools/check_flow_labels.mjs tools/check_estimate_pdf.mjs tools/check_lead_payload.mjs tools/check_touch_scroll.mjs
```

Exit 0. Read browser checks. Tool output was truncated.

```sh
sed -n '1,165p' tools/check_design_audit.mjs
```

Exit 0. Read calculator fixture. It does not expose a hero canvas.

```sh
sed -n '2388,2448p' build.py; sed -n '1,145p' tools/check_hero_symbol.py
```

Exit 0. Read build validation and browser symbol check.

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib, json
root = Path('.')
print(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and '.git' not in p.parts and '__pycache__' not in p.parts}))
PY
```

The shell could not create the here-document temporary file. The session parser failed. No baseline was saved. The exit status was not retained.

```sh
python3 -c 'from pathlib import Path; import hashlib, json; print(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}))'
```

System launcher diagnostics preceded the JSON output. The session parser failed. No baseline was saved. The exit status was not retained.

```sh
command -v python3 node git; ls -l /opt/homebrew/bin/python3 /usr/local/bin/python3 /Library/Developer/CommandLineTools/usr/bin/python3 /Library/Developer/CommandLineTools/usr/bin/git
```

Exit 1. Found system Python, Homebrew Node, and system Git. Found Homebrew Python. Three other binary paths denied access.

```sh
python3 --version; node --version
```

Exit 0. Python 3.9.6 and Node v26.7.0. System Python emitted launcher cache errors.

```sh
/opt/homebrew/bin/python3 --version
```

Exit 0. Python 3.15.0.

```sh
node --input-type=module -e 'import fs from "node:fs"; import crypto from "node:crypto"; function walk(dir = ".") { return fs.readdirSync(dir, {withFileTypes:true}).flatMap(e => { if ([".git", "__pycache__"].includes(e.name)) return []; const p = dir === "." ? e.name : dir + "/" + e.name; return e.isDirectory() ? walk(p) : e.isFile() ? [[p, crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex")]] : []; }); } process.stdout.write(JSON.stringify(Object.fromEntries(walk())));'
```

Exit 0. Saved 176 file hashes in session memory.

```sh
PATH="/opt/homebrew/bin:$PATH" python3 -c 'import build; build.JS_FILE.write_text(build.planned_assets()[build.JS_FILE], encoding="utf-8")'
```

Exit 0.

```sh
sed -n '1,105p' tools/check_flow_labels.mjs
```

Exit 0.

```sh
sed -n '1,105p' tools/check_estimate_pdf.mjs
```

Exit 0.

```sh
sed -n '1,35p' tools/check_lead_payload.mjs
```

Exit 0.

```sh
rg -n 'TemporaryDirectory|NamedTemporaryFile|build.main|write_text|write_bytes|unlink' tools/check_design_audit.py
```

Exit 0. Confirmed that the Python audit creates temporary HTML under the worktree. This explained the first build failure.

```sh
node --input-type=module -e 'import fs from "node:fs"; import crypto from "node:crypto"; function walk(dir = ".") { return fs.readdirSync(dir, {withFileTypes:true}).flatMap(e => { if ([".git", "__pycache__"].includes(e.name)) return []; const p = dir === "." ? e.name : dir + "/" + e.name; return e.isDirectory() ? walk(p) : e.isFile() ? [[p, crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex")]] : []; }); } process.stdout.write(JSON.stringify(Object.fromEntries(walk())));'
```

Exit 0. {"changed":["assets/site.js","src/site.js","tools/check_hero_matrix.mjs","tools/check_scroll_motion.mjs"],"deleted":[],"added":[]}

```sh
nl -ba tools/check_scroll_motion.mjs | sed -n '50,116p'; nl -ba tools/check_hero_matrix.mjs | sed -n '64,91p'
```

Exit 0. Captured exact fixture lines.

Final changed-path receipt:

```sh
node --input-type=module -e 'import fs from "node:fs"; import crypto from "node:crypto"; function walk(dir = ".") { return fs.readdirSync(dir, {withFileTypes:true}).flatMap(e => { if ([".git", "__pycache__"].includes(e.name)) return []; const p = dir === "." ? e.name : dir + "/" + e.name; return e.isDirectory() ? walk(p) : e.isFile() ? [[p, crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex")]] : []; }); } process.stdout.write(JSON.stringify(Object.fromEntries(walk())));'
```

Exit 0. Compared file hashes with the baseline captured before editing. Modified paths: `assets/site.js`, `src/site.js`, `tools/check_hero_matrix.mjs`, `tools/check_scroll_motion.mjs`. Added path: `tools/scroll-motion-round12-report.md`. Deleted paths: none. No renamed or moved paths.
