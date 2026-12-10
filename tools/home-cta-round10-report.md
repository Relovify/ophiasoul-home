# Home CTA copy report

The scroll behavior check failed after four passing cases.
Its fixture does not define `window.Image`.
Chrome exited with code -6 in both existing browser checks.
Chrome also exited with code -6 in both 360 px CTA checks.
Phone overflow remains unverified.
No short label was invented.

The runner must create the commit.
The run rules prohibit Git write commands.
Git could not read the worktree metadata.
No command requested more access.

James approved these strings: "Copy approved" (2026-12-10T00:06Z).

## Changed paths

| Path | Change |
| --- | --- |
| `build.py` | Use the approved section label only when `kind == "home"`. Quote James's approval in the source comment. |
| `content/en/home.md` | Set the hero and closing labels to the approved English strings. |
| `content/home.md` | Set the hero and closing labels to the approved Spanish strings. |
| `en/index.html` | Rebuild the English home labels. |
| `index.html` | Rebuild the Spanish home labels. |
| `preview/dark/en/index.html` | Rebuild the English home labels in the dark preview. |
| `preview/dark/index.html` | Rebuild the Spanish home labels in the dark preview. |
| `preview/light/en/index.html` | Rebuild the English home labels in the light preview. |
| `preview/light/index.html` | Rebuild the Spanish home labels in the light preview. |
| `preview/mix/en/index.html` | Rebuild the English home labels in the mixed preview. |
| `preview/mix/index.html` | Rebuild the Spanish home labels in the mixed preview. |
| `tools/home-cta-round10-report.md` | Record the changes, CTA inventory, check commands and limits. |

File hashes verified the changed paths.
All eight home outputs match the baseline after only the approved CTA text replacements.
All other original outputs retain their original hashes.
This includes other pages, images, CSS and JavaScript.
No original file was removed.
The header flower, hero spark, links, classes and analytics attributes remain unchanged.

No existing check pins the old home labels.
No existing assertion was changed.
The header retains its existing `has-short` class and labels.
The hero, section and closing buttons have no short labels.

## Home CTAs in page order

| Page | Order | Class | Label |
| --- | --- | --- | --- |
| `index.html` | 1 | `cta cta-head cta-outline has-short` | Platiquemos |
| `index.html` | 2 | `cta hero-cta` | Agenda tu llamada |
| `index.html` | 3 | `cta cta-outline` | Revisemos tu proceso |
| `index.html` | 4 | `cta cta-outline` | Revisemos tu proceso |
| `index.html` | 5 | `cta cta-outline` | Revisemos tu proceso |
| `index.html` | 6 | `cta` | Empieza tu primer proceso |
| `en/index.html` | 1 | `cta cta-head cta-outline has-short` | Let's talk |
| `en/index.html` | 2 | `cta hero-cta` | Book your call |
| `en/index.html` | 3 | `cta cta-outline` | Let's review your process |
| `en/index.html` | 4 | `cta cta-outline` | Let's review your process |
| `en/index.html` | 5 | `cta cta-outline` | Let's review your process |
| `en/index.html` | 6 | `cta` | Start your first process |

## Required build and regression checks

Each command used the exact prefix below.
The prefix selects the installed Python and keeps temporary files inside this worktree.

```sh
TMPDIR="$PWD/.round10-work" PATH="/opt/homebrew/bin:$PATH"
```

| Exact command after the prefix | Result |
| --- | --- |
| `python3 build.py` | Exit 0. Wrote 50 files. |
| `python3 build.py --check` | Exit 0. Validated 94 blocks in 11 pages. All built files match. |
| `python3 tools/check_hero_motion.py` | Exit 0. Passed 8 tests. This also runs the source-geometry matrix check. |
| `python3 tools/check_design_audit.py` | Exit 0. Passed 46 tests. |
| `node tools/check_design_audit.mjs` | Exit 0. Passed 28 behavior checks. |
| `python3 tools/check_site_motion.py` | Exit 0. Passed 4 tests. |
| `python3 tools/check_scroll_motion.py` | Exit 0. Passed 5 tests. |
| `node tools/check_scroll_motion.mjs` | Exit 1. Passed 4 cases, then stopped with `TypeError: window.Image is not a constructor`. |
| `node tools/check_hero_matrix.mjs` | Exit 0. Passed source and built motion fixtures. Maximum reported landmark error: 0.190019 px. |
| `python3 tools/check_hero_transform.py` | Exit 1. Chrome exited -6 at 1440x900 and 390x844. |
| `python3 tools/check_hero_symbol.py` | Exit 1. Chrome exited -6 in all 16 cases. |

The build retained the existing legal, long-text and season notes.
The report files from rounds 1 to 9 identify the regression checks above.
The unrelated scroll fixture remains unchanged.
Its files and the built JavaScript retain their original hashes.

## Additional exact check receipts

The first copy verification incorrectly required the header to have no short label.
It failed on the existing header `has-short` class.
The corrected verification applies this assertion only to the hero, section and closing buttons.
The corrected verification passed.

The browser probe checked both home pages at 360 px.
Both attempts failed before they produced measurements.
The check cannot determine whether any label overflows.

The commands below include their full inline programs.
Temporary probe files and hash data were removed after this report was written.

```sh
TMPDIR="$PWD/.round10-work" PATH="/opt/homebrew/bin:$PATH" python3 -c 'from pathlib import Path
import hashlib, json, re
baseline = {}
expected = {}
for p in Path('\''.'\'').rglob('\''*'\''):
    if not p.is_file() or any(part in ('\''.git'\'', '\''.round10-work'\'', '\''__pycache__'\'') for part in p.parts):
        continue
    name = p.as_posix()
    raw = p.read_bytes()
    if name == '\''build.py'\'':
        text = raw.decode()
        start = text.index('\''                # James approved the home labels:'\'')
        end = text.index('\''\n'\'', text.index('\''                button = render_cta(label,'\'', start))
        text = text[:start] + '\''                button = render_cta("Let\'\''s talk" if lang == "en" else "Platiquemos", BOOKING_HREF, cta_icon, " cta-outline" if kind == "home" else "")'\'' + text[end:]
        raw = text.encode()
    elif name in ('\''content/home.md'\'', '\''content/en/home.md'\''):
        text = raw.decode()
        for old, new in [('\''Agenda tu llamada'\'', '\''Platiquemos'\''), ('\''Empieza tu primer proceso'\'', '\''Platiquemos'\''), ('\''Book your call'\'', "Let'\''s talk"), ('\''Start your first process'\'', "Let'\''s talk")]:
            text = text.replace('\''>> ['\'' + old + '\''](booking:)'\'', '\''>> ['\'' + new + '\''](booking:)'\'')
        raw = text.encode()
    baseline[name] = hashlib.sha256(raw).hexdigest()
    if p.name == '\''index.html'\'':
        source = p.read_text()
        en = re.search(r'\''<html\b[^>]*lang="en"'\'', source) is not None
        old = "Let'\''s talk" if en else '\''Platiquemos'\''
        anchors = list(re.finditer(r'\''<a\b[^>]*class="[^"]*\bcta\b[^"]*"[^>]*>.*?</a>'\'', source, re.S))
        ctas = [m for m in anchors if '\''cta-head'\'' not in m[0].split('\''>'\'', 1)[0]]
        for i, m in reversed(list(enumerate(ctas))):
            label = (('\''Book your call'\'' if en else '\''Agenda tu llamada'\'') if i == 0 else
                     ('\''Start your first process'\'' if en else '\''Empieza tu primer proceso'\'') if i == len(ctas)-1 else
                     ("Let'\''s review your process" if en else '\''Revisemos tu proceso'\''))
            assert m[0].count(old) == 1, name
            source = source[:m.start()] + m[0].replace(old, label) + source[m.end():]
        expected[name] = hashlib.sha256(source.encode()).hexdigest()
Path('\''.round10-work/baseline.json'\'').write_text(json.dumps({'\''files'\'': baseline, '\''home_expected'\'': expected}, indent=2))
print('\''Saved hashes for'\'', len(baseline), '\''files and expected labels for'\'', len(expected), '\''home outputs.'\'')
'
```

Result: Exit 0.

```text
Saved hashes for 174 files and expected labels for 8 home outputs.
```

```sh
TMPDIR="$PWD/.round10-work" PATH="/opt/homebrew/bin:$PATH" python3 -c 'from pathlib import Path
import html, json, re, subprocess
root = Path('\''.'\'').resolve()
failed = False
probe = """<script>
addEventListener('\''load'\'', async () => {
 await document.fonts.ready;
 const rows = [...document.querySelectorAll('\''a.cta'\'')].map(a => {
  const b = a.getBoundingClientRect();
  const range = document.createRange(); range.selectNodeContents(a);
  const text = range.getBoundingClientRect();
  return {classes:a.className, label:a.textContent.trim(), left:b.left, right:b.right,
          overflow:a.scrollWidth > a.clientWidth || text.left < 0 || text.right > 360};
 });
 document.body.insertAdjacentHTML('\''beforeend'\'', '\''<pre id="phone-cta-result">'\'' + JSON.stringify({width:innerWidth, rows}) + '\''</pre>'\'');
});
</script>"""
for name, lang in [('\''index.html'\'', '\''es'\''), ('\''en/index.html'\'', '\''en'\'')]:
 source = (root / name).read_text()
 base = (root / name).parent.as_uri() + '\''/'\''
 source = source.replace('\''<head>'\'', '\''<head><base href="'\'' + base + '\''"><meta http-equiv="Content-Security-Policy" content="default-src file: data: \'\''unsafe-inline\'\''">'\'', 1).replace('\''</body>'\'', probe + '\''</body>'\'')
 path = root / '\''.round10-work'\'' / ('\''phone-'\'' + lang + '\''.html'\'')
 path.write_text(source)
 command = ['\''/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'\'', '\''--headless'\'', '\''--disable-gpu'\'', '\''--no-sandbox'\'', '\''--disable-background-networking'\'', '\''--disable-component-update'\'', '\''--disable-sync'\'', '\''--disable-extensions'\'', '\''--no-first-run'\'', '\''--no-default-browser-check'\'', '\''--host-resolver-rules=MAP * ~NOTFOUND'\'', '\''--force-device-scale-factor=1'\'', '\''--allow-file-access-from-files'\'', '\''--user-data-dir='\'' + str(root / '\''.round10-work'\'' / ('\''phone-profile-'\'' + lang)), '\''--window-size=360,800'\'', '\''--virtual-time-budget=5000'\'', '\''--dump-dom'\'', path.as_uri()]
 result = subprocess.run(command, capture_output=True, text=True, timeout=30)
 match = re.search(r'\''<pre id="phone-cta-result">(.*?)</pre>'\'', result.stdout, re.S)
 if result.returncode or not match:
  print('\''FAIL'\'', lang, '\''360px: browser exit'\'', result.returncode, '\''; no rendered measurement'\'')
  failed = True
 else:
  data = json.loads(html.unescape(match[1]))
  print(json.dumps(data))
  failed |= data['\''width'\''] != 360 or any(row['\''overflow'\''] for row in data['\''rows'\''])
raise SystemExit(int(failed))
'
```

Result: Exit 1.

```text
FAIL es 360px: browser exit -6 ; no rendered measurement
FAIL en 360px: browser exit -6 ; no rendered measurement
```

```sh
TMPDIR="$PWD/.round10-work" PATH="/opt/homebrew/bin:$PATH" python3 -c 'from pathlib import Path
import hashlib, html, json, re
baseline = json.loads(Path('\''.round10-work/baseline.json'\'').read_text())
files = baseline['\''files'\'']
missing = sorted(p for p in files if not Path(p).is_file())
changed = sorted(p for p, digest in files.items() if Path(p).is_file() and hashlib.sha256(Path(p).read_bytes()).hexdigest() != digest)
allowed = {'\''build.py'\'', '\''content/home.md'\'', '\''content/en/home.md'\'', *baseline['\''home_expected'\'']}
assert not missing, missing
assert set(changed) == allowed, changed
for name, digest in baseline['\''home_expected'\''].items():
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name
print('\''PASS: all 8 home outputs contain only the approved label replacements.'\'')
print('\''PASS: all other generated files, links, attributes, classes, spark, flower and images match the baseline.'\'')
print('\''PASS: no original file was deleted.'\'')
print('\''Changed paths:'\'')
print('\''\n'\''.join(changed))
ctas = {}
for name in ('\''index.html'\'', '\''en/index.html'\''):
 rows = []
 for attrs, body in re.findall(r'\''<a\b([^>]*)>(.*?)</a>'\'', Path(name).read_text(), re.S):
  classes = re.search(r'\''\bclass="([^"]*)"'\'', attrs)
  if classes and '\''cta'\'' in classes[1].split():
   label = html.unescape(re.sub(r'\''<[^>]*>'\'', '\'''\'', body)).strip()
   rows.append({'\''class'\'': classes[1], '\''label'\'': label})
   print(name, len(rows), classes[1], repr(label))
   assert '\''has-short'\'' not in classes[1].split()
   assert '\''cta-short'\'' not in body
 assert len(rows) == 6, (name, len(rows))
 ctas[name] = rows
print('\''PASS: both homes have 6 CTAs; all use full labels at every width.'\'')
Path('\''.round10-work/verification.json'\'').write_text(json.dumps({'\''changed'\'': changed, '\''ctas'\'': ctas}, indent=2))
'
```

Result: Exit 1.

```text
Traceback (most recent call last):
  File "<string>", line 26, in <module>
    assert 'has-short' not in classes[1].split()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
PASS: all 8 home outputs contain only the approved label replacements.
PASS: all other generated files, links, attributes, classes, spark, flower and images match the baseline.
PASS: no original file was deleted.
Changed paths:
build.py
content/en/home.md
content/home.md
en/index.html
index.html
preview/dark/en/index.html
preview/dark/index.html
preview/light/en/index.html
preview/light/index.html
preview/mix/en/index.html
preview/mix/index.html
index.html 1 cta cta-head cta-outline has-short 'PlatiquemosPlatiquemos'
```

```sh
TMPDIR="$PWD/.round10-work" PATH="/opt/homebrew/bin:$PATH" python3 -c 'from pathlib import Path
import hashlib, html, json, re
baseline = json.loads(Path('\''.round10-work/baseline.json'\'').read_text())
files = baseline['\''files'\'']
missing = sorted(p for p in files if not Path(p).is_file())
changed = sorted(p for p, digest in files.items() if Path(p).is_file() and hashlib.sha256(Path(p).read_bytes()).hexdigest() != digest)
allowed = {'\''build.py'\'', '\''content/home.md'\'', '\''content/en/home.md'\'', *baseline['\''home_expected'\'']}
assert not missing, missing
assert set(changed) == allowed, changed
for name, digest in baseline['\''home_expected'\''].items():
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name
print('\''PASS: all 8 home outputs contain only the approved label replacements.'\'')
print('\''PASS: all other generated files, links, attributes, classes, spark, flower and images match the baseline.'\'')
print('\''PASS: no original file was deleted.'\'')
print('\''Changed paths:'\'')
print('\''\n'\''.join(changed))
ctas = {}
for name in ('\''index.html'\'', '\''en/index.html'\''):
 rows = []
 for attrs, body in re.findall(r'\''<a\b([^>]*)>(.*?)</a>'\'', Path(name).read_text(), re.S):
  classes = re.search(r'\''\bclass="([^"]*)"'\'', attrs)
  if classes and '\''cta'\'' in classes[1].split():
   full = re.search(r'\''<span class="cta-full">(.*?)</span>'\'', body, re.S)
   label = html.unescape(re.sub(r'\''<[^>]*>'\'', '\'''\'', full[1] if full else body)).strip()
   rows.append({'\''class'\'': classes[1], '\''label'\'': label})
   print(name, len(rows), classes[1], repr(label))
   if '\''cta-head'\'' not in classes[1].split():
    assert '\''has-short'\'' not in classes[1].split()
    assert '\''cta-short'\'' not in body
 assert len(rows) == 6, (name, len(rows))
 ctas[name] = rows
print('\''PASS: both homes have 6 CTAs; hero, section and closing buttons have no short labels.'\'')
Path('\''.round10-work/verification.json'\'').write_text(json.dumps({'\''changed'\'': changed, '\''ctas'\'': ctas}, indent=2))
'
```

Result: Exit 0.

```text
PASS: all 8 home outputs contain only the approved label replacements.
PASS: all other generated files, links, attributes, classes, spark, flower and images match the baseline.
PASS: no original file was deleted.
Changed paths:
build.py
content/en/home.md
content/home.md
en/index.html
index.html
preview/dark/en/index.html
preview/dark/index.html
preview/light/en/index.html
preview/light/index.html
preview/mix/en/index.html
preview/mix/index.html
index.html 1 cta cta-head cta-outline has-short 'Platiquemos'
index.html 2 cta hero-cta 'Agenda tu llamada'
index.html 3 cta cta-outline 'Revisemos tu proceso'
index.html 4 cta cta-outline 'Revisemos tu proceso'
index.html 5 cta cta-outline 'Revisemos tu proceso'
index.html 6 cta 'Empieza tu primer proceso'
en/index.html 1 cta cta-head cta-outline has-short "Let's talk"
en/index.html 2 cta hero-cta 'Book your call'
en/index.html 3 cta cta-outline "Let's review your process"
en/index.html 4 cta cta-outline "Let's review your process"
en/index.html 5 cta cta-outline "Let's review your process"
en/index.html 6 cta 'Start your first process'
PASS: both homes have 6 CTAs; hero, section and closing buttons have no short labels.
```


## Inspection and environment receipts

```sh
pwd
```

Exit 0. Returned the current worktree path.

```sh
git status --short
```

Exit 128. Global Git configuration access was denied.

```sh
rg --files -g 'AGENTS.md' -g 'build.py' -g '*home.md' -g 'tools/**' -g '*round*' -g '*r71*'
```

Exit 0. Listed matching source, check and report paths.

```sh
sed -n '1,160p' content/home.md
```

Exit 0. Read the Spanish home source.

```sh
sed -n '1,165p' content/en/home.md
```

Exit 0. Read the English home source.

```sh
rg -n 'cta-head|hero-cta|kind == "home"|short:|Revisemos|Platiquemos|Let.s talk|Book|Agenda|proceso|process' build.py tools/check* content/*report* tools/*report*
```

Exit 0. Found the shared renderer, header renderer and prior check receipts.

```sh
ls -la; command -v -a git python3 node
```

Exit 0. Listed the worktree and installed commands.

```sh
sed -n '1,210p' tools/check_hero_symbol.py; sed -n '1,180p' tools/check_hero_motion.py; sed -n '1,180p' tools/check_hero_transform.py
```

Exit 0. Read the hero checks.

```sh
sed -n '1900,1960p' build.py; sed -n '2100,2160p' build.py; sed -n '1,70p' build.py
```

Exit 0. Read the package and header renderers and build imports.

```sh
rg -n 'Platiquemos|talk|cta-label|cta-short|hero-cta|cta-head' tools/check_design_audit.py tools/check_calculator.py tools/check_design_audit.mjs; rg -n 'Command:|python3 |node tools/|check_.*\.(py|mjs)' content/*report* tools/hero-shimmer-report.md
```

Exit 0. Found CTA assertions and prior check commands.

```sh
command -v git; command -v python3; command -v node; ls -d .[^.]*; ls /opt/homebrew/bin/git /opt/homebrew/bin/python3 '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
```

Exit 1. Found Python, Node and Chrome. The Homebrew Git path does not exist.

```sh
rg -n 'cta|talk|Platiquemos' tools/check_hero_motion.py tools/check_site_motion.py tools/check_scroll_motion.py; sed -n '1,90p' tools/check_design_audit.mjs; sed -n '1,80p' tools/check_scroll_motion.mjs; sed -n '1,80p' tools/check_touch_scroll.mjs; sed -n '1,70p' tools/check_design_audit.py
```

Exit 0. Read the CTA assertions and behavior adapters.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

Exit 128. The worktree metadata was inaccessible.

```sh
sed -n '90,150p' content/hero-wire-round7-report.txt; sed -n '380,445p' content/hero-symbol-round8-report.txt; sed -n '44,95p' tools/hero-shimmer-report.md; rg -n 'check_[a-z_]+\.(py|mjs)' content/hero-motion-round2-report.txt content/hero-matrix-round6-report.txt tools/audit-round-report.md
```

Exit 0. Identified the required checks from earlier rounds.

```sh
rg -n 'Platiquemos|Let.{0,8}talk|cta-full|cta-short|cta-outline' tools --glob 'check*'; sed -n '1960,2005p' build.py; rg -n 'unlink|rmtree|write_text|write_bytes' build.py tools/check_design_audit.py
```

Exit 0. The first search found no pinned labels. Read button rendering and build write locations.

The first hash capture used a shell here-document.
The shell returned exit 1 because its default temporary directory was unavailable.
The program did not run.
The successful hash capture used `python3 -c` with a worktree temporary directory.

Temporary-file cleanup command:

```sh
PATH="/opt/homebrew/bin:$PATH" python3 -c 'import shutil; shutil.rmtree(".round10-work"); print("Removed temporary check files.")'
```

Result: Exit 0. Removed temporary check files.
