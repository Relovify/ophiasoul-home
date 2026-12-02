The requested change is implemented in this worktree.

`python3 build.py --check` passed. It checked 90 blocks across 10 source pages. All generated files match the build.

The build wrote 40 HTML files and 2 crawl files. The crawl files kept the same bytes.

The structural checks found 64 decorated booking buttons and 20 valid PDF links. They passed for the published pages and all three preview variants. They also passed for season off, an expired season, the cutoff date, and invalid dates.

The script checks passed for both calculator languages. They covered currency conversion, slider limits and steps, 20 currency round trips, edited USD values, and icon expiry.

The calculator uses a planning example. It does not claim a measured national average. The example assumes 120 employees, 30 process users, 8 process hours per week, and 48 working weeks per year. It assumes MXN 20,000 gross monthly pay, a 35% benefits allowance, and 173 paid hours per month. The hourly cost rounds to MXN 160. The USD rate is a fixed example of 20 MXN per USD. Actual payroll, process data, or exchange rates can produce different results.

The PDF kept SHA-256 `c59e4ae86daecc9095efb2e5095a928298667b57ef9f556fd4c3c62150f77a0a`. The supplied poinsettia and seasonal share image kept the same bytes.

Git inspection could not read the worktree metadata through the sandbox. Chrome exited with `SIGABRT` before its debugging pipe responded. Browser rendering, clipping, and visual focus behavior remain unverified. No outside service was contacted.

File changes:

| File | Change |
| --- | --- |
| `assets/site.css` | Remove band styles. Add icons at 44 px on desktop and 34 px on small screens. Keep icons outside the text padding. Hide icons on keyboard focus and in print. |
| `assets/site.js` | Remove all expired icons at the existing Mexico City cutoff. Convert cost inputs, slider limits, and slider steps at 20 MXN per USD. |
| `aviso-de-privacidad.html` | Regenerate seasonal CTA icons and booking links. |
| `build.py` | Render one decorative icon per CTA, including headers and folded content. Remove the footer band. Keep the seasonal share image and cutoff. Update the PDF reference. |
| `caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `condiciones.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `content/README.md` | Document the renamed PDF and seasonal CTA behavior. |
| `content/_site.txt` | Set the supplied booking address. Describe the CTA decoration. Keep the season switch and end date. |
| `content/caio.md` | Set the Spanish calculator example and document its assumptions. Update the PDF link. |
| `content/en/caio.md` | Set the matching English calculator example and document its assumptions. Update the PDF link. |
| `content/en/home.md` | Update the English PDF link. |
| `content/home.md` | Update the Spanish PDF link. |
| `content/lista-de-verificacion.md` | Update the checklist download link. |
| `en/caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `en/conditions.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `en/index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `explicacion-consultoria.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `lista-de-verificacion.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/dark/aviso-de-privacidad.html` | Regenerate seasonal CTA icons and booking links. |
| `preview/dark/caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `preview/dark/condiciones.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/dark/en/caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `preview/dark/en/conditions.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/dark/en/index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/dark/explicacion-consultoria.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/dark/index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/dark/lista-de-verificacion.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/dark/quien-esta-detras.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/light/aviso-de-privacidad.html` | Regenerate seasonal CTA icons and booking links. |
| `preview/light/caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `preview/light/condiciones.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/light/en/caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `preview/light/en/conditions.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/light/en/index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/light/explicacion-consultoria.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/light/index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/light/lista-de-verificacion.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/light/quien-esta-detras.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/mix/aviso-de-privacidad.html` | Regenerate seasonal CTA icons and booking links. |
| `preview/mix/caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `preview/mix/condiciones.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/mix/en/caio.html` | Regenerate seasonal CTA icons and booking links. Update calculator defaults and the PDF link. Remove the footer band. |
| `preview/mix/en/conditions.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/mix/en/index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/mix/explicacion-consultoria.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `preview/mix/index.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/mix/lista-de-verificacion.html` | Regenerate seasonal CTA icons and booking links. Update the PDF link. Remove the footer band. |
| `preview/mix/quien-esta-detras.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `quien-esta-detras.html` | Regenerate seasonal CTA icons and booking links. Remove the footer band. |
| `tools/make_pdf.py` | Use the renamed checklist PDF as the default output. Keep explicit output arguments. |
| `tools/make_season.py` | Remove obsolete band generation. Keep share-image generation. |
| `lista-de-verificacion.pdf` → `ophiasoul-lista-de-verificacion.pdf` | Rename the file without changing its bytes. |
| `assets/season-christmas-left.webp` | Delete the unused band image after checking all source and generated references. |
| `assets/season-christmas-right.webp` | Delete the unused band image after checking all source and generated references. |
| `WORK_REPORT.md` | Record the file changes, check commands, results, and blocked checks. |

`sitemap.xml` and `robots.txt` were regenerated. Their bytes did not change. The sitemap had no PDF entry to rename.

Exact command receipts follow. Results summarize command output. Python commands emitted Xcode cache and event-stream diagnostics because of the sandbox. Those diagnostics did not prevent successful build or validation commands.

Check 1.

```sh
pwd
```

Exit 0. The current directory is the worktree shown in the final response.

Check 2.

```sh
git status --short
```

Exit 128. Git could not read the global Git configuration. Xcode cache access also failed.

Check 3.

```sh
rg --files -g '!assets/**' -g '!*.pdf' -g '!*.webp' -g '!*.png' -g '!*.jpg' -g '!*.jpeg' -g '!*.svg' -g '!*.ico' -g '!*.woff*'
```

Exit 0. Listed source, generated, and utility files.

Check 4.

```sh
git ls-files 'assets/*' '*lista*' 'AGENTS.md'
```

Exit 128. Git could not read the global Git configuration. Xcode cache access also failed.

Check 5.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

Exit 128. With global and system configuration disabled, Git still could not read the worktree metadata.

Check 6.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git ls-files 'assets/*' '*lista*' 'AGENTS.md'
```

Exit 128. With global and system configuration disabled, Git still could not read the worktree metadata.

Check 7.

```sh
rg -n 'season|poinsettia|lista-de-verificacion\.pdf|calculator|calculadora|currency|exchange|booking-url|class="[^"]*(btn|button|cta)' build.py assets/site.css assets/site.js tools/make_pdf.py tools/make_season.py content
```

Exit 0. Found the band implementation, calculator fields, booking configuration, and PDF references.

Check 8.

```sh
rg -n 'season-christmas-(left|right)|lista-de-verificacion\.pdf|poinsettia' --glob '!*.html' --glob '!*.pdf' .
```

Exit 0. Found the band implementation, calculator fields, booking configuration, and PDF references.

Check 9.

```sh
sed -n '1,165p' assets/site.js
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 10.

```sh
sed -n '1,220p' assets/site.css
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 11.

```sh
sed -n '300,490p' assets/site.css
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 12.

```sh
sed -n '1,135p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 13.

```sh
sed -n '785,825p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 14.

```sh
sed -n '850,1165p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 15.

```sh
sed -n '1250,1430p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 16.

```sh
sed -n '60,87p' content/caio.md
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 17.

```sh
sed -n '60,87p' content/en/caio.md
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 18.

```sh
cat tools/make_pdf.py tools/make_season.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 19.

```sh
sed -n '15,67p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 20.

```sh
sed -n '855,945p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 21.

```sh
sed -n '945,1070p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 22.

```sh
sed -n '1170,1218p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 23.

```sh
rg -n '\.cta|focus|overflow|@media|action|\.slide ' assets/site.css
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 24.

```sh
sed -n '403,425p' assets/site.css
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 25.

```sh
rg -n 'field |data-cur|f-personas|type="(submit|button)"|class="[^"]*(cta|button|btn)' --glob '*.md' --glob '*.html' --glob '!preview/**' --glob '!index.html' --glob '!caio.html' --glob '!en/**' --glob '!lista-de-verificacion.html' --glob '!quien-esta-detras.html' --glob '!condiciones.html' --glob '!explicacion-consultoria.html' --glob '!aviso-de-privacidad.html' .
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 26.

```sh
sed -n '270,310p' assets/site.css
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 27.

```sh
sed -n '403,425p' assets/site.css
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 28.

```sh
rg -n 'focus|\.cta|@media print|CALC_FIELDS|CALC_RANGES|CURRENCIES' assets/site.css build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 29.

```sh
sed -n '1175,1207p' build.py
```

Exit 0. Read the relevant source or matched the requested code patterns.

Check 30.

```sh
python3 - <<'PY'
import hashlib, importlib.util, json, shutil
from pathlib import Path
root = Path.cwd()
files = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and '.git' not in p.parts}
print(json.dumps({'file_count': len(files), 'pdf_sha256': files.get('lista-de-verificacion.pdf'), 'poinsettia_exists': (root/'assets/poinsettia-cta.webp').is_file(), 'python': shutil.which('python3'), 'node': shutil.which('node'), 'chrome_exists': Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome').is_file(), 'playwright_python': importlib.util.find_spec('playwright') is not None}))
print('BASELINE ' + json.dumps(files))
PY
```

Exit 1. The shell could not create the temporary file for the here-document. Python did not run.

Check 31.

```sh
python3 -c 'import hashlib, importlib.util, json, shutil
from pathlib import Path
root = Path.cwd()
files = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('\''*'\'') if p.is_file() and '\''.git'\'' not in p.parts}
print(json.dumps({'\''files'\'': files, '\''tools'\'': {'\''python'\'': shutil.which('\''python3'\''), '\''node'\'': shutil.which('\''node'\''), '\''chrome_exists'\'': Path('\''/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'\'').is_file(), '\''playwright_python'\'': importlib.util.find_spec('\''playwright'\'') is not None}}))
'
```

Ran twice. Both commands exited 0. The first output parser failed on the leading Xcode diagnostics. The second parser read the JSON line. Recorded hashes for 94 files. Confirmed the PDF hash and poinsettia file. Python and Node were available. Chrome existed. Python Playwright was unavailable.

Check 32.

```sh
sed -n '136,156p' build.py
```

Exit 0. Read calculator field constraints, slider ranges, and currency codes.

Check 33.

```sh
python3 -c 'from pathlib import Path
paths = [Path('\''build.py'\''), Path('\''content/README.md'\''), *Path('\''content'\'').rglob('\''*.md'\'')]
for p in dict.fromkeys(paths):
    text = p.read_text()
    updated = text.replace('\''lista-de-verificacion.pdf'\'', '\''ophiasoul-lista-de-verificacion.pdf'\'')
    if updated != text:
        p.write_text(updated)
old = Path('\''lista-de-verificacion.pdf'\'')
new = Path('\''ophiasoul-lista-de-verificacion.pdf'\'')
assert old.is_file() and not new.exists()
old.rename(new)
print('\''Renamed the PDF and updated source references.'\'')
'
```

Exit 0. Updated PDF source references and renamed the PDF.

Check 34.

```sh
python3 build.py
```

Exit 0. Wrote 42 files. These comprise 40 HTML files, robots.txt, and sitemap.xml.

Check 35.

```sh
node --check assets/site.js
```

Exit 0. JavaScript syntax passed. This command ran again after the final source edits and also exited 0.

Check 36.

```sh
rg -n 'season-christmas-(left|right)|class="season(?: |")|(?<!ophiasoul-)lista-de-verificacion\.pdf' --pcre2 --glob '!*.pdf' .
```

Exit 1 with no output. No old band references, old band markup, or unprefixed PDF links remained.

Check 37.

```sh
node -e 'for (const name of ["playwright", "puppeteer"]) { try { console.log(name + ": " + require.resolve(name)); } catch (_) { console.log(name + ": unavailable"); } }'
```

Exit 0. Node Playwright and Puppeteer were unavailable.

Check 38.

```sh
python3 build.py --check
```

Exit 0. All 90 blocks in 10 pages passed. All generated files matched. This command ran again after the final source edits and also exited 0.

Check 39.

```sh
python3 -c 'from pathlib import Path
for name in ('\''season-christmas-left.webp'\'', '\''season-christmas-right.webp'\''):
    references = []
    for path in Path('\''.'\'').rglob('\''*'\''):
        if path.is_file() and path.suffix in {'\''.py'\'', '\''.css'\'', '\''.js'\'', '\''.html'\'', '\''.md'\'', '\''.txt'\'', '\''.xml'\'', '\''.yml'\''} and name in path.read_text():
            references.append(str(path))
    assert not references, references
    (Path('\''assets'\'') / name).unlink()
print('\''Deleted both unused band images. No source or generated file references them.'\'')
'
```

Exit 0. No source or generated text referenced either band image. Deleted only the two authorized images.

Check 40.

```sh
node -e 'const {spawn} = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");
const profile = fs.mkdtempSync(path.join(process.cwd(), ".browser-check-"));
const args = ["--headless=new", "--disable-gpu", "--disable-background-networking", "--disable-component-update", "--disable-sync", "--disable-crash-reporter", "--no-first-run", "--no-default-browser-check", "--host-resolver-rules=MAP * ~NOTFOUND", "--remote-debugging-pipe", "--user-data-dir=" + profile, "about:blank"];
const child = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", args, {stdio:["ignore", "ignore", "pipe", "pipe", "pipe"]});
let diagnostics = "";
child.stderr.on("data", x => diagnostics += x);
child.on("error", e => console.log("Chrome launch failed: " + e.code));
child.stdio[3].on("error", () => {});
child.stdio[4].on("data", x => { console.log("Chrome debugging pipe responded."); child.stdio[3].write(JSON.stringify({id:2, method:"Browser.close"}) + "\0"); });
child.on("close", (code, signal) => { clearTimeout(timer); fs.rmSync(profile, {recursive:true, force:true}); console.log("Chrome exit: " + code + "; signal: " + signal + "; diagnostic bytes: " + diagnostics.length); process.exitCode = code === 0 ? 0 : 1; });
const timer = setTimeout(() => { console.log("Chrome debugging pipe timed out."); child.kill("SIGKILL"); }, 5000);
child.stdio[3].write(JSON.stringify({id:1, method:"Browser.getVersion"}) + "\0");
'
```

Exit 1. Chrome exited with SIGABRT before its debugging pipe responded. It produced no diagnostic text. Removed the temporary browser profile.

Check 41.

```sh
python3 -c 'import hashlib, re, sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
sys.dont_write_bytecode = True
import build

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ctas = []
        self.icons = []
        self.pdfs = []
        self.current = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = a.get('\''class'\'', '\'''\'').split()
        assert '\''season'\'' not in classes, '\''Old season band'\''
        if tag == '\''a'\'' and '\''cta'\'' in classes:
            self.current = {'\''attrs'\'': a, '\''icons'\'': []}
            self.ctas.append(self.current)
        if tag == '\''img'\'' and '\''cta-season'\'' in classes:
            assert self.current is not None
            self.current['\''icons'\''].append(a)
            self.icons.append(a)
        if tag == '\''a'\'' and a.get('\''href'\'', '\'''\'').endswith('\''.pdf'\''):
            self.pdfs.append(a['\''href'\''])
    def handle_endtag(self, tag):
        if tag == '\''a'\'':
            self.current = None

site = build.parse_site()
assert build.season_on(site, date(2027, 1, 6)) == '\''christmas'\''
assert build.season_on(site, date(2027, 1, 7)) == '\'''\''
assert build.season_on(dict(site, season='\''off'\''), date(2026, 12, 2)) == '\'''\''
assert build.season_on(dict(site, **{'\''season-until'\'': '\''invalid'\''}), date(2026, 12, 2)) == '\'''\''
pages = build.load_pages(None)
files = build.planned_outputs(pages, site['\''ground'\''], None, site['\''art'\''], site)
cta_count = pdf_count = html_count = 0
expected = {'\''personas'\'': '\''30'\'', '\''horas'\'': '\''8'\'', '\''costo'\'': '\''160'\'', '\''parte'\'': '\''20'\'', '\''errores'\'': '\''40'\'', '\''costoerror'\'': '\''500'\'', '\''evitados'\'': '\''25'\''}
for path, text in files.items():
    assert path.read_text() == text, str(path)
    if path.suffix != '\''.html'\'':
        continue
    html_count += 1
    parsed = Page()
    parsed.feed(text)
    assert parsed.ctas, str(path)
    for cta in parsed.ctas:
        assert cta['\''attrs'\'']['\''href'\''] == site['\''booking-url'\''], str(path)
        assert len(cta['\''icons'\'']) == 1, str(path)
    cta_count += len(parsed.ctas)
    for icon in parsed.icons:
        assert icon['\''alt'\''] == '\'''\'' and icon['\''aria-hidden'\''] == '\''true'\''
        assert icon['\''data-until'\''] == site['\''season-until'\'']
        assert (path.parent / icon['\''src'\'']).resolve() == (Path.cwd() / '\''assets/poinsettia-cta.webp'\'')
    for pdf in parsed.pdfs:
        assert pdf.endswith('\''ophiasoul-lista-de-verificacion.pdf'\'')
        assert (path.parent / pdf).resolve().is_file(), str(path)
        pdf_count += 1
    if path.name == '\''caio.html'\'':
        for key, value in expected.items():
            for prefix in ('\''f-'\'', '\''s-'\''):
                assert re.search('\''id="'\'' + prefix + key + '\''"[^>]*value="'\'' + value + '\''"'\'', text), (path, key)
for config in (dict(site, season='\''off'\''), dict(site, **{'\''season-until'\'': '\''2000-01-01'\''})):
    for path, text in build.planned_outputs(pages, site['\''ground'\''], None, site['\''art'\''], config).items():
        assert '\''cta-season'\'' not in text and '\''season-christmas-share.jpg'\'' not in text, str(path)
assert '\''season-christmas-share.jpg'\'' in files[Path.cwd() / '\''index.html'\'']
assert '\''season-christmas-share.jpg'\'' in files[Path.cwd() / '\''en/index.html'\'']
assert hashlib.sha256(Path('\''ophiasoul-lista-de-verificacion.pdf'\'').read_bytes()).hexdigest() == '\''c59e4ae86daecc9095efb2e5095a928298667b57ef9f556fd4c3c62150f77a0a'\''
assert not Path('\''lista-de-verificacion.pdf'\'').exists()
assert not Path('\''assets/season-christmas-left.webp'\'').exists()
assert not Path('\''assets/season-christmas-right.webp'\'').exists()
for name in ('\''build.py'\'', '\''tools/make_pdf.py'\'', '\''tools/make_season.py'\''):
    compile(Path(name).read_text(), name, '\''exec'\'')
print(f'\''PASS: {html_count} HTML pages; {cta_count} decorated booking CTAs; {pdf_count} valid PDF links; ES/EN defaults; season on/off/expiry; share images; unchanged PDF SHA-256; Python syntax.'\'')
'
```

Exit 1. The test incorrectly expected a share-image meta tag on the English home page. That page already uses noindex. The implementation keeps its existing indexing behavior. Corrected the test to require seasonal share images on indexed pages.

Check 42.

```sh
python3 -c 'import hashlib, re, sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
sys.dont_write_bytecode = True
import build

class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ctas = []
        self.icons = []
        self.pdfs = []
        self.current = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = a.get('\''class'\'', '\'''\'').split()
        assert '\''season'\'' not in classes, '\''Old season band'\''
        if tag == '\''a'\'' and '\''cta'\'' in classes:
            self.current = {'\''attrs'\'': a, '\''icons'\'': []}
            self.ctas.append(self.current)
        if tag == '\''img'\'' and '\''cta-season'\'' in classes:
            assert self.current is not None
            self.current['\''icons'\''].append(a)
            self.icons.append(a)
        if tag == '\''a'\'' and a.get('\''href'\'', '\'''\'').endswith('\''.pdf'\''):
            self.pdfs.append(a['\''href'\''])
    def handle_endtag(self, tag):
        if tag == '\''a'\'':
            self.current = None

site = build.parse_site()
assert build.season_on(site, date(2027, 1, 6)) == '\''christmas'\''
assert build.season_on(site, date(2027, 1, 7)) == '\'''\''
assert build.season_on(dict(site, season='\''off'\''), date(2026, 12, 2)) == '\'''\''
assert build.season_on(dict(site, **{'\''season-until'\'': '\''invalid'\''}), date(2026, 12, 2)) == '\'''\''
pages = build.load_pages(None)
files = build.planned_outputs(pages, site['\''ground'\''], None, site['\''art'\''], site)
cta_count = pdf_count = html_count = 0
expected = {'\''personas'\'': '\''30'\'', '\''horas'\'': '\''8'\'', '\''costo'\'': '\''160'\'', '\''parte'\'': '\''20'\'', '\''errores'\'': '\''40'\'', '\''costoerror'\'': '\''500'\'', '\''evitados'\'': '\''25'\''}
for path, text in files.items():
    assert path.read_text() == text, str(path)
    if path.suffix != '\''.html'\'':
        continue
    html_count += 1
    parsed = Page()
    parsed.feed(text)
    assert parsed.ctas, str(path)
    for cta in parsed.ctas:
        assert cta['\''attrs'\'']['\''href'\''] == site['\''booking-url'\''], str(path)
        assert len(cta['\''icons'\'']) == 1, str(path)
    cta_count += len(parsed.ctas)
    for icon in parsed.icons:
        assert icon['\''alt'\''] == '\'''\'' and icon['\''aria-hidden'\''] == '\''true'\''
        assert icon['\''data-until'\''] == site['\''season-until'\'']
        assert (path.parent / icon['\''src'\'']).resolve() == (Path.cwd() / '\''assets/poinsettia-cta.webp'\'')
    for pdf in parsed.pdfs:
        assert pdf.endswith('\''ophiasoul-lista-de-verificacion.pdf'\'')
        assert (path.parent / pdf).resolve().is_file(), str(path)
        pdf_count += 1
    if path.name == '\''caio.html'\'':
        for key, value in expected.items():
            for prefix in ('\''f-'\'', '\''s-'\''):
                assert re.search('\''id="'\'' + prefix + key + '\''"[^>]*value="'\'' + value + '\''"'\'', text), (path, key)
for config in (dict(site, season='\''off'\''), dict(site, **{'\''season-until'\'': '\''2000-01-01'\''})):
    for path, text in build.planned_outputs(pages, site['\''ground'\''], None, site['\''art'\''], config).items():
        assert '\''cta-season'\'' not in text and '\''season-christmas-share.jpg'\'' not in text, str(path)
assert '\''season-christmas-share.jpg'\'' in files[Path.cwd() / '\''index.html'\'']
for output in build.INDEXED:
    assert '\''season-christmas-share.jpg'\'' in files[Path.cwd() / output], output
assert hashlib.sha256(Path('\''ophiasoul-lista-de-verificacion.pdf'\'').read_bytes()).hexdigest() == '\''c59e4ae86daecc9095efb2e5095a928298667b57ef9f556fd4c3c62150f77a0a'\''
assert not Path('\''lista-de-verificacion.pdf'\'').exists()
assert not Path('\''assets/season-christmas-left.webp'\'').exists()
assert not Path('\''assets/season-christmas-right.webp'\'').exists()
for name in ('\''build.py'\'', '\''tools/make_pdf.py'\'', '\''tools/make_season.py'\''):
    compile(Path(name).read_text(), name, '\''exec'\'')
print(f'\''PASS: {html_count} HTML pages; {cta_count} decorated booking CTAs; {pdf_count} valid PDF links; ES/EN defaults; season on/off/expiry; share images; unchanged PDF SHA-256; Python syntax.'\'')
'
```

Exit 0. Passed: 40 HTML pages, 64 decorated booking CTAs, 20 valid PDF links, matching Spanish and English defaults, season on/off/expiry, indexed-page share images, unchanged PDF SHA-256, and Python syntax.

Check 43.

```sh
node -e 'const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync("assets/site.js", "utf8");
function run(file, now) {
  const html = fs.readFileSync(file, "utf8");
  const nodes = new Map(), listeners = {}, activeIcons = [];
  function element(attrs = {}) {
    return {attrs, value: attrs.value || "", textContent: "", style: {setProperty() {}},
      get min() { return this.attrs.min; }, get max() { return this.attrs.max; }, set max(v) { this.attrs.max = v; },
      get id() { return this.attrs.id; }, get type() { return this.attrs.type; },
      classList: {contains(c) { return (attrs.class || "").split(" ").includes(c); }, toggle() {}},
      getAttribute(k) { return this.attrs[k] ?? null; }, hasAttribute(k) { return k in this.attrs; },
      setAttribute(k, v) { this.attrs[k] = v; }, matches(s) { return s === "input"; }};
  }
  function attrs(tag) { return Object.fromEntries(Array.from(tag.matchAll(/([\w-]+)="([^"]*)"/g), m => [m[1], m[2]])); }
  for (const m of html.matchAll(/<(?:input|span|figure)\b[^>]*\bid="[^"]+"[^>]*>/g)) {
    const a = attrs(m[0]); nodes.set(a.id, element(a));
  }
  const sliders = [...nodes.values()].filter(n => n.classList.contains("slider"));
  const currencyLabels = [];
  const arcs = {"#g-horas .arc": element(), "#g-errores .arc": element()};
  for (const m of html.matchAll(/<img class="cta-season"[^>]*>/g)) {
    const icon = element(attrs(m[0])); icon.parentNode = {removeChild(x) { activeIcons.splice(activeIcons.indexOf(x), 1); }}; activeIcons.push(icon);
  }
  const calcTag = html.match(/<div class="calc dash"[^>]*>/);
  const calc = calcTag ? Object.assign(element(attrs(calcTag[0])), {
    addEventListener(k, f) { listeners[k] = f; },
    querySelector(s) { return arcs[s] || null; },
    querySelectorAll(s) { return s === ".slider" ? sliders : currencyLabels; }
  }) : null;
  const root = element({lang: file.startsWith("en/") ? "en" : "es"}); root.lang = root.attrs.lang;
  const doc = {
    documentElement: root,
    querySelector(s) { return s === ".calc" ? calc : null; },
    querySelectorAll(s) { return s === ".cta-season[data-until]" ? [...activeIcons] : []; },
    getElementById(id) { return nodes.get(id) || null; }
  };
  class Clock extends Date { static now() { return now; } }
  vm.runInNewContext(source, {document:doc, window:{scrollY:0, innerHeight:900, addEventListener(){}, requestAnimationFrame(){}}, Date:Clock, Intl});
  return {nodes, sliders, activeIcons, calc, listeners};
}
const last = Date.parse("2027-01-07T05:59:59Z");
for (const file of ["caio.html", "en/caio.html"]) {
  const state = run(file, last);
  const value = id => Number(state.nodes.get(id).value);
  const result = id => Number(state.nodes.get(id).textContent.replace(/[^0-9]/g, ""));
  const change = value => state.listeners.change({target:{type:"radio", checked:true, value}});
  assert.ok(state.activeIcons.length > 1);
  assert.equal(result("r-horas"), 192);
  assert.equal(result("r-horasanio"), 2304);
  assert.equal(result("r-mes"), 35700);
  assert.equal(result("r-anio"), 428600);
  change("USD");
  assert.equal(value("f-costo"), 8);
  assert.equal(value("f-costoerror"), 25);
  assert.equal(value("s-costo"), 8);
  assert.equal(value("s-costoerror"), 25);
  assert.equal(state.nodes.get("s-costo").attrs.max, "100");
  assert.equal(state.nodes.get("s-costo").attrs.step, "0.5");
  assert.equal(result("r-horas"), 192);
  assert.equal(result("r-mes"), 1800);
  change("MXN");
  assert.equal(value("f-costo"), 160);
  assert.equal(value("f-costoerror"), 500);
  assert.equal(state.nodes.get("s-costo").attrs.max, "2000");
  assert.equal(state.nodes.get("s-costo").attrs.step, "10");
  assert.equal(result("r-mes"), 35700);
  for (let i=0; i<20; i++) { change("USD"); change("MXN"); }
  assert.equal(value("f-costo"), 160);
  change("USD");
  state.nodes.get("f-costo").value = "10";
  state.listeners.input({target:state.nodes.get("f-costo")});
  change("MXN");
  assert.equal(value("f-costo"), 200);
  assert.equal(value("s-costo"), 200);
  assert.equal(result("r-mes"), 43400);
  assert.equal(run(file, last + 1).activeIcons.length, 0);
}
assert.ok(run("condiciones.html", last).activeIcons.length);
assert.equal(run("condiciones.html", last + 1).activeIcons.length, 0);
console.log("PASS: ES/EN calculator totals; MXN/USD conversion; slider ranges and steps; 20 currency round trips; edited USD input; all icons removed after the Mexico City cutoff; pages without calculators.");
'
```

Exit 0. The Node VM checks passed for Spanish and English calculator totals, MXN/USD conversion, slider limits and steps, 20 currency round trips, edited USD input, all icon removals after the Mexico City cutoff, and pages without calculators. These checks use a DOM test double. They do not test browser layout.

Check 44.

```sh
python3 -c 'import hashlib, json
from pathlib import Path
root = Path.cwd()
files = {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('\''*'\'') if p.is_file() and '\''.git'\'' not in p.parts}
print(json.dumps(files))
'
```

Exit 0. Compared the final hashes with the initial inventory. Found 52 modified existing files. Found one renamed PDF. Only the two authorized image deletions and the old PDF path were absent. No browser test files remained. This report was then added.


