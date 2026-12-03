# Calculator layout verification

The patch changes layout only. Arithmetic and site JavaScript remain unchanged.

## Changed files

| File | Change |
| --- | --- |
| `assets/site.css` | Give monthly savings a full row. Use Albert Sans 300 at 38.4–40 px on tested phone widths and 48–52 px on tested desktop widths. Let secondary, technical, and department figures stack. Keep individual calculator figures on one line. Keep the existing sticky rules. |
| `build.py` | Put monthly savings first. Add its hero class. |
| `tools/check_design_audit.py` | Assert nowrap, flexible rows, and hero order in all eight generated calculators. |
| `caio.html` | Regenerate the calculator markup with build.py. |
| `en/caio.html` | Regenerate the calculator markup with build.py. |
| `preview/dark/caio.html` | Regenerate the calculator markup with build.py. |
| `preview/dark/en/caio.html` | Regenerate the calculator markup with build.py. |
| `preview/light/caio.html` | Regenerate the calculator markup with build.py. |
| `preview/light/en/caio.html` | Regenerate the calculator markup with build.py. |
| `preview/mix/caio.html` | Regenerate the calculator markup with build.py. |
| `preview/mix/en/caio.html` | Regenerate the calculator markup with build.py. |
| `calculator-layout-verification.md` | Record the changed files, commands, results, and limits. |

## Required checks

| Exact command | Result |
| --- | --- |
| `python3 -B build.py` | Exit 0. Wrote 42 outputs. Only eight generated HTML files changed. |
| `python3 -B build.py --check` | Exit 0. All generated pages match. Checked 90 blocks in 10 source pages. |
| `python3 -B tools/check_calculator.py` | Exit 0. Both currencies, four samples, and eight generated calculators pass. The embedded JavaScript run passes 20 checks. |
| `node tools/check_design_audit.mjs` | Exit 0. All 20 behavior checks pass. |
| `python3 -B tools/check_design_audit.py` | Exit 0. All 11 tests pass. This includes the new CSS assertion. |

The Python launcher printed cache-write errors from xcrun. Each required Python command still completed with exit 0.

## Browser limit

The browser version command passed:

```sh
'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' --version
```

Result: Google Chrome 158.0.8127.91.

The browser launch command failed:

```sh
'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' --headless --no-sandbox --disable-gpu --disable-background-networking --disable-component-update --disable-sync --no-first-run --no-default-browser-check --user-data-dir="$PWD/.layout-check-profile" --dump-dom about:blank
```

Result: exit 134 with no output. The browser did not render a page. The command did not create its profile directory.

I could not verify actual viewport rendering, page scroll width, or sticky behavior at 320, 375, 960, and 1280 px. The existing sticky selectors remain in place. Browser verification remains open.

## Font-width checks

These checks read the shipped Albert Sans 300 WOFF metrics. They do not render HTML. The corrected check also applies the font's tabular-number substitutions.

The first command used an incorrect 239 px allowance at 1280 px. It failed at that assertion. The failure was in the width assumption:

```sh
python3 -B -c 'import struct,zlib
from pathlib import Path
data=Path("assets/font-1282c1723c.woff").read_bytes()
u16=lambda b,o:struct.unpack_from(">H",b,o)[0]
tables={}
for i in range(u16(data,12)):
    tag,offset,size,original,_=struct.unpack_from(">4sIIII",data,44+i*20)
    body=data[offset:offset+size]
    tables[tag]=zlib.decompress(body) if size<original else body
units=u16(tables[b"head"],18)
cmap=tables[b"cmap"]
offset=next(struct.unpack_from(">I",cmap,4+i*8+4)[0] for i in range(u16(cmap,2)) if struct.unpack_from(">HH",cmap,4+i*8)==(3,1))
sub=cmap[offset:]
assert u16(sub,0)==4
segments=u16(sub,6)//2
def glyph(char):
    code=ord(char)
    for i in range(segments):
        end=u16(sub,14+2*i);start=u16(sub,16+2*segments+2*i)
        if start<=code<=end:
            delta=u16(sub,16+4*segments+2*i);loc=16+6*segments+2*i;shift=u16(sub,loc)
            result=u16(sub,loc+shift+2*(code-start)) if shift else code
            return (result+delta)%65536 if result else 0
    raise AssertionError(char)
def width(value,size):
    return sum(u16(tables[b"hmtx"],4*glyph(c)) for c in value)*size/units
for value in ("$2,014,641","$106,233"):
    for viewport,available,size in ((320,262,38.4),(375,317,40),(960,239,48),(1280,239,52)):
        measured=width(value,size)
        print(f"{viewport}px {value}: {size}px type, {measured:.2f}px natural width, {available}px minimum space")
        assert measured<=available
print("PASS natural-width fit; this is not a browser layout test.")
'
```

Result: exit 1. The monthly ES figure measured 248.46 px at 52 px type. The command incorrectly compared it with 239 px at 1280 px.

The corrected command uses conservative allowances from the existing frame, wrap, padding, desktop columns, and scrollbar:

```sh
python3 -B -c 'import struct,zlib
from pathlib import Path
data=Path("assets/font-1282c1723c.woff").read_bytes()
u16=lambda b,o:struct.unpack_from(">H",b,o)[0]
tables={}
for i in range(u16(data,12)):
    tag,offset,size,original,_=struct.unpack_from(">4sIIII",data,44+i*20)
    body=data[offset:offset+size]
    tables[tag]=zlib.decompress(body) if size<original else body
units=u16(tables[b"head"],18)
cmap=tables[b"cmap"]
offset=next(struct.unpack_from(">I",cmap,4+i*8+4)[0] for i in range(u16(cmap,2)) if struct.unpack_from(">HH",cmap,4+i*8)==(3,1))
sub=cmap[offset:]
assert u16(sub,0)==4
segments=u16(sub,6)//2
def glyph(char):
    code=ord(char)
    for i in range(segments):
        end=u16(sub,14+2*i);start=u16(sub,16+2*segments+2*i)
        if start<=code<=end:
            delta=u16(sub,16+4*segments+2*i);loc=16+6*segments+2*i;shift=u16(sub,loc)
            result=u16(sub,loc+shift+2*(code-start)) if shift else code
            return (result+delta)%65536 if result else 0
    raise AssertionError(char)
def width(value,size):
    return sum(u16(tables[b"hmtx"],4*glyph(c)) for c in value)*size/units
gsub=tables[b"GSUB"]
feature=u16(gsub,6);lookup=u16(gsub,8)
for i in range(u16(gsub,feature)):
    record=feature+2+6*i
    if gsub[record:record+4]!=b"tnum": continue
    f=feature+u16(gsub,record+4)
    for j in range(u16(gsub,f+2)):
        index=u16(gsub,f+4+2*j)
        entry=lookup+u16(gsub,lookup+2+2*index)
        assert u16(gsub,entry)==1
        for k in range(u16(gsub,entry+4)):
            table=gsub[entry+u16(gsub,entry+6+2*k):]
            cover=table[u16(table,2):]
            if u16(cover,0)==1:
                covered=[u16(cover,4+2*n) for n in range(u16(cover,2))]
            else:
                covered=[]
                for n in range(u16(cover,2)):
                    start,end,_=struct.unpack_from(">HHH",cover,4+6*n)
                    covered.extend(range(start,end+1))
            mapping={g: (g+u16(table,4))%65536 if u16(table,0)==1 else u16(table,6+2*n) for n,g in enumerate(covered)}
            original_glyph=glyph
            glyph=lambda c,base=original_glyph,m=mapping:m.get(base(c),base(c))
for value in ("$2,014,641","$106,233","$24,175,687","$1,274,800"):
    for viewport,available,size in ((320,240,38.4),(375,295,40),(960,239,48),(1280,335,52)):
        size = 22 if value in ("$24,175,687","$1,274,800") else size
        measured=width(value,size)
        print(f"{viewport}px {value}: {size}px type, {measured:.2f}px natural width, {available}px minimum space")
        assert measured<=available
print("PASS natural-width fit; this is not a browser layout test.")
'
```

Result: exit 0. All 16 width assertions pass. The ES monthly figure measures 183.48 px at 320 px, 191.12 px at 375 px, 229.34 px at 960 px, and 248.46 px at 1280 px. These fit the allowances of 240, 295, 239, and 335 px. The ES and EN annual values also fit when a row stacks. These measurements do not prove that the complete page has no horizontal scroll.

## Read-only investigation receipts

The following commands completed with exit 0 unless the result states otherwise. Searches only inspected local files.


```sh
pwd
```

/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-170-20261203t203414z-e68e

```sh
git status --short
```

Exit 128. The sandbox denied global Git configuration access.

```sh
TMPDIR="$PWD" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

Exit 128. Git could not access the worktree metadata. No Git write commands ran.

```sh
rg --files -g 'AGENTS.md' -g '*calculator*' -g '*design_audit*' -g 'build.py' -g '*.css' -g '*.html' -g '*.py' -g '*.mjs'
```

Listed local calculator sources, checks, styles, and generated pages. No AGENTS.md file appeared.

```sh
rg -n 'r-savedHours|r-savedValue|r-annualValue|headline|dept.*(figure|metric)|calc-.*(stat|figure)|white-space' build.py assets/site.css tools/check_calculator.py tools/check_design_audit.py tools/check_design_audit.mjs
```

Found the equal-column layout, overflow-wrap rule, renderer, and existing assertions.

```sh
rg --files -g '*playwright*' -g '*puppeteer*' -g 'package*.json' -g '*lock*' -g '*browser*' -g '*woff*' -g '*ttf*' -g '.gitignore'
```

Found four WOFF files and .gitignore. Found no browser package files.

```sh
rg -n '\.wrap|\.dash|box-sizing|--font:|--fs-h3' assets/site.css
```

Found the wrapper width, border-box sizing, font tokens, and desktop selectors.

```sh
rg -n -- '--gutter|--page-pad|--frame-w|@media.*(width|print)' assets/site.css
```

Found frame, gutter, phone padding, and media rules.

```sh
python3 -B -c 'import importlib.util; from pathlib import Path; print({n: bool(importlib.util.find_spec(n)) for n in ("playwright", "selenium", "fontTools")}); print({p: Path(p).is_file() for p in ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Chromium.app/Contents/MacOS/Chromium")})'
```

All three Python modules are unavailable. Chrome exists. Chromium does not exist at the tested path.

```sh
node -e 'for (const n of ["playwright", "puppeteer", "@playwright/test"]) { try { console.log(n, require.resolve(n)); } catch { console.log(n, "unavailable"); } }'
```

All three Node packages are unavailable.

```sh
python3 -B -c 'from pathlib import Path; p=Path(".layout-check-profile"); print("Chrome profile exists:",p.exists()); print("Chrome profile file count:",sum(x.is_file() for x in p.rglob("*")) if p.exists() else 0)'
```

Chrome profile exists: False. File count: 0.

```sh
python3 -B -c 'import hashlib,json; from pathlib import Path; print(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(".").rglob("*") if p.is_file() and p.suffix in (".html", ".css", ".py", ".mjs", ".js", ".xml", ".txt") and ".git" not in p.parts}, sort_keys=True))'
```

Captured 62 file hashes before edits. A second successful capture found exactly the 11 source and HTML changes listed above. No baseline file was missing. An earlier identical capture completed, but its JSON parser rejected the Python launcher's preceding diagnostics.


The first module probes and hash capture used shell here-documents. Each failed with exit 1 before execution because zsh could not create its temporary file. The exact commands follow. The replacement commands above use `-c` or `-e`.

```sh
python3 -B - <<'PY'
import importlib.util
from pathlib import Path
for name in ('playwright', 'selenium', 'fontTools'):
    print(name, bool(importlib.util.find_spec(name)))
for path in ('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium'):
    print(path, Path(path).is_file())
PY
```

```sh
node - <<'JS'
for (const name of ['playwright', 'puppeteer', '@playwright/test']) {
  try { console.log(name, require.resolve(name)); } catch { console.log(name, 'unavailable'); }
}
JS
```

```sh
python3 -B - <<'PY'
import hashlib, json
from pathlib import Path
paths = [p for p in Path('.').rglob('*') if p.is_file() and (p.suffix in ('.html', '.css', '.py', '.mjs', '.js', '.xml', '.txt') or p.name == 'CNAME') and '.git' not in p.parts]
print(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}, sort_keys=True))
PY
```

The following reads inspected the relevant source. All completed with exit 0:

```sh
sed -n '1,240p' tools/check_design_audit.mjs
sed -n '1,220p' tools/check_calculator.py
sed -n '480,660p' assets/site.css
sed -n '880,1085p' build.py
sed -n '1,220p' tools/check_design_audit.py
sed -n '1,60p' assets/site.css
sed -n '1400,1630p' build.py
sed -n '80,102p' assets/site.css
sed -n '172,200p' assets/site.css
sed -n '730,780p' assets/site.css
sed -n '440,460p' assets/site.css
sed -n '910,975p' assets/site.css
sed -n '780,795p' assets/site.css
```

No tracked file was deleted, renamed, or moved by an edit. The required build replaced generated output files in place. No network request, push, deploy, publish, or message-send command ran.
