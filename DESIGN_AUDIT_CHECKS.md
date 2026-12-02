# Check receipts

All commands ran in the current worktree. No network request or Git write command ran.

These receipts include successful checks, source inspections, and blocked attempts. Commands appear exactly as issued. Results omit source dumps and repeatable cache-warning noise.

The tool catalog search returned no browser tool:

```js
ALL_TOOLS.filter(x => /browser|playwright|puppeteer/.test(x.name + " " + x.description))
```

Result: an empty list.

## 1

```sh
pwd && git status --short && rg --files -g '!assets/fonts/**' -g '!*.woff*' -g '!*.png' -g '!*.jpg' -g '!*.webp' -g '!*.svg' -g '!*.pdf' -g '!*.ico'
```

Exit: 128.

Printed the current worktree path. Git could not read the global configuration. The chained file search did not run.

## 2

```sh
rg --files -g '!assets/fonts/**' -g '!*.woff*' -g '!*.png' -g '!*.jpg' -g '!*.webp' -g '!*.svg' -g '!*.pdf' -g '!*.ico'
```

Exit: 0.

Listed the generator, content files, assets, generated pages, and local tools. No DESIGN.md appeared in this file list.

## 3

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

Exit: 128.

Git could not access the parent repository metadata for this worktree. No status or diff was available.

## 4

```sh
rg -n '^def |^class |description|robots|og:|skip|footer|flag|calculator|header|<main' build.py && rg -n 'cover|\.js|bar-on|h1|h2|\.cta|\.key|layered|mask|root|label|footer|prefers-reduced|min-height' assets/site.css && rg -n 'header|bar-on|calculator|percent|100|range|Math|input' assets/site.js
```

Exit: 0.

Located the affected generator, CSS, and script rules. Confirmed early header hiding, zero calculator defaults, indexed-only metadata, mobile glyph ordering, and missing skip navigation.

## 5

```sh
sed -n '1,160p' assets/site.js && sed -n '1,335p' assets/site.css && sed -n '418,580p' assets/site.css
```

Exit: 0.

Read the script and relevant CSS. Confirmed the original icon dimensions, offsets, and focus treatment. The combined tool display truncated part of the output.

## 6

```sh
sed -n '100,160p' build.py && sed -n '412,450p' build.py && sed -n '686,740p' build.py && sed -n '865,985p' build.py && sed -n '986,1161p' build.py
```

Exit: 0.

Read generator validation, flags, calculator markup, footer, metadata, and page template. The combined tool display truncated part of the output.

## 7

```sh
python3 -B - <<'PY'
from pathlib import Path
import re
for p in sorted(Path('content').rglob('*.md')):
    if p.name == 'README.md':
        continue
    print('\n' + str(p))
    for i, line in enumerate(p.read_text().splitlines(), 1):
        if line.startswith(('title:', 'description:', '#', 'label:', 'field:', 'result:', 'currency:', '==', 'output:', 'lang:', 'layout:')) or (p.name in ('home.md', 'caio.md') and line and not line.startswith(('>>', '> ', 'ref:'))):
            line = re.sub(r'\([^)]*(?:mailto:|https?:)[^)]*\)', '(address omitted)', line)
            if '@' not in line:
                print(f'{i}: {line}')
PY
command -v node python3 chromium chromium-browser google-chrome playwright
```

Exit: 1.

The shell could not create a here-document temporary file. The content inspection did not run. Node and Python were found. No Chromium or Playwright command was found.

## 8

```sh
sed -n '108,157p' build.py && sed -n '430,447p' build.py && sed -n '686,722p' build.py
```

Exit: 0.

Read the flag colors, calculator bounds, metadata validator, and stylesheet checks.

## 9

```sh
sed -n '207,255p' assets/site.css && sed -n '285,327p' assets/site.css && sed -n '418,482p' assets/site.css && sed -n '511,577p' assets/site.css
```

Exit: 0.

Read heading, mobile, icon, art, footer, and reduced-motion rules.

## 10

```sh
export TMPDIR="$PWD"
python3 -B - <<'PY'
from pathlib import Path
import re
for p in sorted(Path('content').rglob('*.md')):
    if p.name == 'README.md':
        continue
    print('\n' + str(p))
    for i, line in enumerate(p.read_text().splitlines(), 1):
        if line.startswith(('title:', 'description:', '#', 'label:', 'field:', 'result:', 'currency:', '==', 'output:', 'lang:', 'layout:')) or (p.name in ('home.md', 'caio.md') and line and not line.startswith(('>>', '> ', 'ref:'))):
            line = re.sub(r'\([^)]*(?:mailto:|https?:)[^)]*\)', '(address omitted)', line)
            if '@' not in line:
                print(f'{i}: {line}')
PY
```

Exit: 1.

The shell could not create the here-document temporary file. Setting TMPDIR did not resolve it. This inspection did not run.

## 11

```sh
node -e 'for (const name of ["playwright", "puppeteer", "puppeteer-core", "@playwright/test"]) { try { console.log(name + ": " + require.resolve(name)) } catch (_) { console.log(name + ": unavailable") } }'
test -x '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
```

Exit: 0.

Playwright, Puppeteer, puppeteer-core, and @playwright/test were unavailable. The Chrome executable exists. No package was installed.

## 12

```sh
python3 -B -c 'from pathlib import Path
import re
for p in sorted(Path("content").rglob("*.md")):
    if p.name == "README.md":
        continue
    print("\n" + str(p))
    for i, line in enumerate(p.read_text().splitlines(), 1):
        if line.startswith(("title:", "description:", "#", "label:", "field:", "result:", "currency:", "==", "output:", "lang:", "layout:")) or (p.name in ("home.md", "caio.md") and line and not line.startswith((">>", "> ", "ref:"))):
            line = re.sub(r"\([^)]*(?:mailto:|https?:)[^)]*\)", "(address omitted)", line)
            if "@" not in line:
                print(f"{i}: {line}")
'
```

Exit: 0.

Read localized page headings, calculator assumptions, and offer text. The tool display truncated part of the output.

## 13

```sh
sed -n '1,38p' build.py && sed -n '865,886p' build.py && sed -n '1260,1348p' build.py && sed -n '350,377p' assets/site.css
```

Exit: 0.

Read generator imports, rendering, build behavior, and calculator input styles. The tool display truncated part of the output.

## 14

```sh
node --version
ls -d /opt/homebrew/bin/python* /opt/homebrew/lib/node_modules/*
```

Exit: 0.

Node reported v26.7.0. Local Python binaries were present. The global Node module directory listed npm.

## 15

```sh
python3 -B -c 'from pathlib import Path; import hashlib,json; print(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts}))'
```

Exit: 0.

Recorded SHA-256 hashes for the 92 starting files. Compared only hashes and paths in the integrity check.

## 16

```sh
python3 -B build.py
```

Exit: 0.

PASS. Wrote 42 files. The build retained the existing approved long-text exceptions. The system launcher printed cache-access warnings.

## 17

```sh
python3 -B build.py --check
```

Exit: 0.

PASS. 90 blocks in 10 source pages passed. All generated pages matched. The reading measure was about 63 characters. The system launcher printed cache-access warnings.

## 18

```sh
node --check assets/site.js
```

Exit: 0.

PASS. JavaScript syntax check returned exit 0 with no output.

## 19

```sh
node --input-type=module -e 'import {spawn} from "node:child_process"; import {mkdtempSync,rmSync} from "node:fs"; import {resolve} from "node:path"; const dir=mkdtempSync(resolve(".audit-browser-")); const p=spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",["--headless=new","--disable-background-networking","--disable-component-update","--disable-sync","--no-first-run","--no-default-browser-check","--disable-crash-reporter","--disable-breakpad","--remote-debugging-pipe","--user-data-dir="+dir],{stdio:["ignore","ignore","pipe","pipe","pipe"]}); let ok=false; p.stdio[4].on("data",b=>{if(b.toString().includes("protocolVersion")){ok=true;console.log("Chrome DevTools pipe ready");p.kill();}}); p.on("error",()=>console.log("Chrome failed to start")); p.stdio[3].on("error",()=>{}); p.on("close",code=>{clearTimeout(timer);console.log("Chrome probe: "+(ok?"PASS":"BLOCKED (exit "+code+")"));rmSync(dir,{recursive:true,force:true});process.exitCode=ok?0:1;}); const timer=setTimeout(()=>p.kill(),10000); p.stdio[3].write(JSON.stringify({id:1,method:"Browser.getVersion"})+"\0");'
```

Exit: 1.

BLOCKED. Chrome exited before the DevTools pipe returned its version. The probe returned exit 1. Its temporary profile was removed. No browser test ran.

## 20

```sh
python3 -B tools/check_design_audit.py
```

Exit: 0.

PASS. Five tests passed. They cover metadata on 40 pages, skip targets, read-only calculator defaults, legal-name preservation, and initial arithmetic. The system launcher printed cache-access warnings.

## 21

```sh
node tools/check_design_audit.mjs
```

Exit: 0.

PASS. 12 behavior checks passed. These cover both locales, percentage bounds, invalid input, recovery, zero values, currency conversion, and initialization failure. The adapter does not test browser rendering or native validation UI.

## 22

```sh
rg -n '^def calculator_initial|^def render_items|header-ready|skip-link|main-content|foot-identity|hero_line|meta.get\("output"\) in INDEXED|var validate|input.disabled|field-error|overflow-wrap: break-word|slide.cover .cover-mark|slide.cover .art-gears|slide .action|cta:hover|cta:active|flag-white|mask-solid' build.py assets/site.css assets/site.js
```

Exit: 0.

Located the final source lines cited in the triage table.

## 23

```sh
sed -n '23,58p' content/en/caio.md && sed -n '95,121p' content/en/caio.md
```

Exit: 0.

Read the English timeline, ownership section, checklist, and closing terms. The live content remained unchanged.

## 24

```sh
python3 -B build.py --check
```

Exit: 0.

PASS after the final CSS edit. 90 blocks in 10 source pages passed. Every generated page matched. The system launcher printed cache-access warnings.

## 25

```sh
python3 -B -c 'from pathlib import Path; import hashlib,json; print(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts}))'
```

Exit: 0.

PASS against the 92 starting-file hashes. Exactly 43 existing files changed: build.py, assets/site.css, assets/site.js, and 40 generated HTML pages. No starting file was removed. No unexpected file changed. All content files, images, fonts, robots.txt, and sitemap.xml retained their hashes. Three new files existed at this check: the report and the two test scripts. This receipts file was added afterward.

## 26

```sh
python3 -B -c 'from pathlib import Path
import re
css = Path("assets/site.css").read_text()
checks = {
    "content icon": r"\.cta-season \{[^}]*top: 0; right: 0; height: 44px;[^}]*transform: translate\(50%, -25%\)",
    "header icon": r"\.cta-head \.cta-season \{ transform: translate\(65%, -10%\)",
    "phone icon": r"@media \(max-width: 619px\) \{ \.cta-season \{ height: 34px;",
    "focus clearance": r"\.cta:focus-visible \.cta-season \{ visibility: hidden;",
}
for name, pattern in checks.items():
    assert re.search(pattern, css), name
count = 0
pages = [p for p in Path(".").rglob("*.html") if '\''id="main-content"'\'' in p.read_text()]
for page in pages:
    source = page.read_text()
    actions = re.findall(r'\''<a\b[^>]*class="cta(?: [^"]*)?"[^>]*>.*?</a>'\'', source, re.S)
    assert actions and all('\''class="cta-season"'\'' in action for action in actions), str(page)
    count += len(actions)
print(f"PASS: unchanged icon sizes and offsets; focus clearance retained; {count} actions retain icons across {len(pages)} generated pages.")
'
```

Exit: 0.

PASS. The original 44 px and 34 px icon heights remain. Content offsets remain 50% and -25%. Header offsets remain 65% and -10%. Focus clearance remains. All 64 actions retain icons across 40 generated pages. The system launcher printed cache-access warnings.

