The calculator change is ready for review.

The work remains in this worktree:

`/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-170-20261203t190134z-87d6`

All generated HTML came from `build.py`.
No files were deleted or renamed.
No network calls, publication or git writes were used.

The initial and final SHA-256 snapshots show 31 changed or new implementation files.
This report is the 32nd file.
The snapshots show no missing files.
The protected content, generated legal pages and questionnaire files retain their original hashes.
The build kept the existing `mix` site setting and `art: on`.
The calculator uses the existing light reading section.

| File | Change |
|---|---|
| `assets/site.css` | Style the department table and separate readouts. Stack department rows below 700 px. Keep number inputs and selectors at least 44 px high. |
| `assets/site.js` | Calculate department hours and values. Reset rows by segment. Convert MXN and USD at 18.9643. Validate edits. Keep the existing count and reduced-motion rules. |
| `build.py` | Add the four sample companies. Compute default totals. Render seven department rows and separate first-year and technical readouts. Pass data to JavaScript. Support source-fold anchors. |
| `caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `calculator-change-report.md` | Record every changed file, check receipts and limits. |
| `content/caio.md` | Replace the Spanish calculator copy. Add the sample labels, definition, public-data note and all 27 sources. Keep the conditions link. |
| `content/en/caio.md` | Replace the English calculator copy. Add the sample labels, definition, public-data note and all 27 sources. Keep the conditions link. |
| `content/en/home.md` | Add the supplied English company-size definition after the first target-company mention. |
| `content/explicacion-consultoria.md` | Add the supplied Spanish company-size definition after the first target-company mention. |
| `content/home.md` | Add the supplied Spanish company-size definition after the first target-company mention. |
| `en/caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `en/index.html` | Regenerate the page with the company-size definition from content. |
| `explicacion-consultoria.html` | Regenerate the page with the company-size definition from content. |
| `index.html` | Regenerate the page with the company-size definition from content. |
| `preview/dark/caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `preview/dark/en/caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `preview/dark/en/index.html` | Regenerate the page with the company-size definition from content. |
| `preview/dark/explicacion-consultoria.html` | Regenerate the page with the company-size definition from content. |
| `preview/dark/index.html` | Regenerate the page with the company-size definition from content. |
| `preview/light/caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `preview/light/en/caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `preview/light/en/index.html` | Regenerate the page with the company-size definition from content. |
| `preview/light/explicacion-consultoria.html` | Regenerate the page with the company-size definition from content. |
| `preview/light/index.html` | Regenerate the page with the company-size definition from content. |
| `preview/mix/caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `preview/mix/en/caio.html` | Regenerate the calculator, default figures, public-data note and sources from content. |
| `preview/mix/en/index.html` | Regenerate the page with the company-size definition from content. |
| `preview/mix/explicacion-consultoria.html` | Regenerate the page with the company-size definition from content. |
| `preview/mix/index.html` | Regenerate the page with the company-size definition from content. |
| `tools/check_calculator.py` | Add an independent arithmetic check. Read sample data from build.py. Print and assert all four expected totals. |
| `tools/check_design_audit.mjs` | Update the offline form adapter and calculator checks. Check segments, currencies, edits, invalid values and existing count behavior. |
| `tools/check_design_audit.py` | Update the default HTML and arithmetic checks for the new calculator. |

The final arithmetic output is:

| Segment | Repetitive h/month | Technical MXN/month | Saved h/month | Saved MXN/month | Saved MXN/year |
|---|---:|---:|---:|---:|---:|
| Micro | 473 | 57,053 | 75 | 9,624 | 115,493 |
| Small | 939 | 168,656 | 150 | 28,675 | 344,099 |
| Mid-market | 7,378 | 1,243,317 | 1,203 | 204,135 | 2,449,624 |
| Enterprise | 60,500 | 12,266,145 | 9,843 | 2,014,641 | 24,175,687 |

The shell used this environment prefix for the commands shown as `python3`:

```sh
export PATH=/opt/homebrew/bin:$PATH
```

| Exact check command | Result |
|---|---|
| `python3 build.py` | Final exit 0. Wrote 42 files. The first run exited 1 for six block-number errors. The errors were corrected. Three later builds passed. |
| `python3 build.py --check` | Final exit 0. All 90 blocks in 10 pages pass. Every generated file matches its source. An earlier run also passed before the source list moved into a fold. |
| `python3 tools/check_calculator.py` | Exit 0 on all three runs. All four sample totals equal the brief. |
| `python3 tools/check_design_audit.py` | Final exit 0. All 8 tests pass. The first run found eight source-section screen-map failures. The source list now uses a fold in the original calculator block. Both later runs passed. |
| `node tools/check_design_audit.mjs` | Final exit 0. All 17 behavior checks pass. The first run found one incorrect intermediate animation expectation in the test. The corrected expectation uses unrounded hours. Both later runs passed. |
| `node --check assets/site.js` | Exit 0. JavaScript syntax passes. |
| `node tools/check_scroll_motion.mjs` | Exit 0. All 6 scroll behavior checks pass. |
| `grep -rn "20 MXN\|= 20\b" assets content` | Exit 1 on both runs. No matches. |

The browser logic checks use an offline DOM adapter.
They do not test CSS rendering or the native validation popup.

The following exact discovery commands located the old calculator, public copy and test tools.
Read-only `sed`, `cat` and directory listings supplied implementation context.

```sh
rg --files -g 'AGENTS.md' -g '*README*' -g '*test*' -g 'build.py' -g 'site.js' -g 'site.css' -g 'caio.md' -g 'home.md' -g 'explicacion-consultoria.md'
```

Exit 0. Found the build, asset and content paths used in this change.

```sh
rg -n 'calc|calculator|20 MXN|= 20\b|mediana|mid-sized|mid-market' build.py assets/site.js assets/site.css content/caio.md content/en/caio.md content/home.md content/en/home.md content/explicacion-consultoria.md
```

Exit 0. Found the process calculator, old rate, render code and target-company mentions.

```sh
rg -n '20|calcul|horas|hours|48|error' content/condiciones.md content/en/conditions.md
```

Exit 0. Found the protected calculator notes and their 48-week assumptions.

```sh
rg --files tools
```

Exit 0. Found the existing offline design and motion checks.

```sh
rg --files -g 'package*.json' -g '*lock*'
```

Exit 1. No package manifests or lock files matched.

```sh
rg -n -- '--font-|\.wide|\.wrap|body \{|box-sizing|\[hidden\]' assets/site.css
```

Exit 0. Found the font tokens, page width, sizing and hidden-element rules.

```sh
rg -n -i 'medianas?|mid-sized|mid-market' content --glob '*.md'
```

Exit 0. The target-company mentions occur in the five changed content files.
Each page has the supplied definition.
Source titles also contain these terms.

The following exact check printed the initial arithmetic table:

```sh
/opt/homebrew/bin/python3 -c 'import build; print("Segment | Repetitive h | Technical MXN | Saved h | Saved MXN/month | Saved MXN/year"); [print(key, *(build.calculator_number(build.calculator_totals(c["people"], c["costs"])[k]) for k in ("technicalHours", "technicalValue", "savedHours", "savedValue", "annualValue")), sep=" | ") for key,c in build.CALC_COMPANIES.items()]'
```

Exit 0. Its four rows equal the final table above.

The following exact check resolved the intermediate motion-test values:

```sh
/opt/homebrew/bin/python3 -c 'import build; c=build.CALC_COMPANIES["mid"]; n=c["people"].copy(); n[0]=30; a=build.calculator_totals(c["people"],c["costs"]); b=build.calculator_totals(n,c["costs"]); print(a["savedHours"],b["savedHours"],a["savedHours"]+(b["savedHours"]-a["savedHours"])*0.875,b["savedValue"])'
```

Exit 0. Output: `1203.0480000000002 1408.1130000000003 1382.4798750000002 278984.097`.

The following exact command checked browser-test packages:

```sh
node -e 'for (const name of ["playwright", "puppeteer", "@playwright/test"]) { try { console.log(name + ": " + import.meta.resolve(name)); } catch { console.log(name + ": unavailable"); } }'
```

Exit 0. All three packages were unavailable.
`command -v node` found `/opt/homebrew/bin/node`.
`command -v chromium` and `command -v google-chrome` found no command.
`command -v python3` found `/usr/bin/python3` before the PATH prefix was applied.

The following exact command tried local Chrome without external name resolution:

```sh
/opt/homebrew/bin/python3 -c 'import subprocess,tempfile; from pathlib import Path; root=Path.cwd(); browser="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; profile=tempfile.TemporaryDirectory(dir=root,prefix=".calculator-browser-"); result=subprocess.run([browser,"--headless=new","--no-sandbox","--disable-gpu","--disable-background-networking","--disable-component-update","--disable-sync","--no-first-run","--no-default-browser-check","--host-resolver-rules=MAP * ~NOTFOUND","--user-data-dir="+profile.name,"--dump-dom","about:blank"],capture_output=True,text=True,timeout=20); print("Local Chrome probe: exit",result.returncode,"; blank DOM returned:","<html>" in result.stdout); profile.cleanup()'
```

The probe wrapper exited 0.
Chrome exited `-6`.
Chrome returned no DOM.
The temporary browser profile was removed.
The rendered 320 px layout remains unverified.
The CSS uses stacked cards below 700 px and inputs at least 44 px high.

The following exact command checked all source links and input counts:

```sh
/opt/homebrew/bin/python3 -c 'from pathlib import Path
from html.parser import HTMLParser
import json,re
expected=json.loads("[[\"Acuerdo por el que se establece la estratificación de las micro, pequeñas y medianas empresas. Secretaría de Economía, DOF, 2009.\",\"https://dof.gob.mx/nota_detalle_popup.php?codigo=5096849\"],[\"Comunicado de prensa 79/25, Censos Económicos 2024, resultados definitivos. INEGI, 2025.\",\"https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2025/ce/CE2024_def.pdf\"],[\"Censos Económicos 2024, presentación de resultados definitivos. INEGI, 2025.\",\"https://www.inegi.org.mx/contenidos/programas/ce/2024/doc/ce2024_presenta.pdf\"],[\"Censos Económicos 2024, resumen de resultados oportunos, cifras preliminares (table RONACE24_04). INEGI, 2025.\",\"https://www.inegi.org.mx/contenidos/programas/ce/2024/doc/889463921837.pdf\"],[\"Comunicado 71/25, Estadísticas a propósito del Día de las mipymes. INEGI, 2025.\",\"https://www.inegi.org.mx/contenidos/saladeprensa/aproposito/2025/EAP_MIPYMES_25.pdf\"],[\"Micro, pymes y grandes empresas, infografía CE2024. INEGI, 2025.\",\"https://www.inegi.org.mx/contenidos/programas/ce/2024/doc/rd_infmpmg_ce24.pdf\"],[\"SAIC histórico, documento metodológico CE2024 (definition of J000A Remuneraciones). INEGI, 2025.\",\"https://inegi.org.mx/contenidos/app/saic/saic_historico_metodologico_ce2024.pdf\"],[\"Ley Federal del Trabajo, last reform DOF 14-05-2026. Cámara de Diputados, 2026.\",\"https://www.diputados.gob.mx/LeyesBiblio/pdf/LFT.pdf\"],[\"Ley del Seguro Social, last reform DOF 15-01-2026. Cámara de Diputados, 2026.\",\"https://www.diputados.gob.mx/LeyesBiblio/pdf/LSS.pdf\"],[\"Ley del INFONAVIT, last reform DOF 21-02-2025. Cámara de Diputados, 2025.\",\"https://www.diputados.gob.mx/LeyesBiblio/pdf/LIFNVT.pdf\"],[\"Comunicado 1/26, Unidad de Medida y Actualización 2026. INEGI, 2026.\",\"https://www.inegi.org.mx/contenidos/saladeprensa/boletines/2026/uma/uma2026.pdf\"],[\"Resolución del Consejo de Representantes de la CONASAMI, salarios mínimos 2026. DOF, 2025.\",\"https://dof.gob.mx/nota_detalle_popup.php?codigo=5775534\"],[\"Boletín 583/2026, Puestos de trabajo afiliados al IMSS, octubre 2026. IMSS, 2026.\",\"https://www.imss.gob.mx/node/112977\"],[\"Aspectos relevantes cesantía y vejez (2023–2030 employer CEAV table). BDO México, 2024.\",\"https://www.bdomexico.com/getmedia/4c374b01-0e04-4493-86a1-4a4b86da5c65/Aspectos_Relevantes_Cesantia_Vejez_Paola_Segundo_Navarro_2024.pdf\"],[\"Tasas del ISN por entidad federativa 2026. El Contribuyente, 2026.\",\"https://www.elcontribuyente.mx/impuesto-sobre-nominas/\"],[\"Incremento al Impuesto sobre Nómina en la CDMX para 2025. Forvis Mazars México, 2025.\",\"https://www.forvismazars.com/mx/es/insights/forvis-mazars-en-mexico-lideres-de-opinion/tax-alert/incremento-al-impuesto-sobre-nomina-en-cdmx-2025\"],[\"Guía Salarial Buk 2026. Buk México, 2026.\",\"https://info.buk.mx/hubfs/2023/Descargable/Research%20-%20Estudios/Guia-Salarialbuk_2026_20_abril.pdf\"],[\"Sueldos de Servicio al cliente en México. Indeed México, updated 22 Nov 2026.\",\"https://mx.indeed.com/career/agente-de-servicio-al-cliente/salaries\"],[\"Tipo de cambio para solventar obligaciones denominadas en dólares (FIX), daily series. Banco de México, 2025–2026.\",\"https://www.banxico.org.mx/tipcamb/tipCamMIAction.do?idioma=sp\"],[\"2025 CHRO Benchmarking data brief. SHRM, 2025.\",\"https://www.shrm.org/content/dam/en/shrm/topics-tools/research/chro-benchmarking-data-brief.pdf\"],[\"Metric of the month: finance FTEs per $1B in revenue (APQC data). CFO.com, 2019.\",\"https://www.cfo.com/news/metric-of-the-month-finance-ftes-per-1b-in-revenue/658277/\"],[\"OEWS featured data, major occupational groups as a percentage of total employment, May 2024. US Bureau of Labor Statistics, 2025.\",\"https://www.bls.gov/oes/current/featured_data.htm\"],[\"Generative AI and Jobs: A Refined Global Index of Occupational Exposure, ILO Working Paper 140. ILO, 2025.\",\"https://www.ilo.org/sites/default/files/2025-05/WP140_web.pdf\"],[\"The Impact of Generative AI on Work Productivity. Federal Reserve Bank of St. Louis, 2025.\",\"https://www.stlouisfed.org/on-the-economy/2025/feb/impact-generative-ai-work-productivity\"],[\"Does generative AI save time at work? FRED Blog, Federal Reserve Bank of St. Louis, 2026.\",\"https://fred.stlouisfed.org/blog/2026/08/does-generative-ai-save-time-at-work/\"],[\"Large Language Models, Small Labor Market Effects (BFI WP 2025-56). Humlum and Vestergaard, University of Chicago BFI, 2025.\",\"https://bfi.uchicago.edu/wp-content/uploads/2025/04/BFI_WP_2025-56-3.pdf\"],[\"Generative AI at Work (NBER w31161). Brynjolfsson, Li and Raymond, NBER, 2023.\",\"https://www.nber.org/papers/w31161\"]]")
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
        self.href=None
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.href=dict(attrs).get("href")
            self.title=""
    def handle_data(self,data):
        if self.href is not None:
            self.title+=data
    def handle_endtag(self,tag):
        if tag=="a" and self.href is not None:
            self.links.append([self.title,self.href])
            self.href=None
for filename,anchor in (("caio.html","fuentes"),("en/caio.html","sources")):
    source=Path(filename).read_text()
    fold=re.search(r'\''<details class="fold" id="'\''+anchor+r'\''">(.*?)</details>'\'',source,re.S)[1]
    parser=Links()
    parser.feed(fold)
    assert parser.links==expected,filename
    assert '\''href="#'\''+anchor+'\''"'\'' in source,filename
    assert len(re.findall(r'\''class="num (?:people|cost)-input"'\'',source))==14,filename
    print(filename+": all 27 source titles and URLs match the brief; source anchor exists; 14 number inputs exist.")
'
```

Exit 0.
Both pages contain all 27 exact source titles and URLs.
Both source anchors exist.
Each calculator contains 14 number inputs.

The following exact command captured the initial and final file hashes:

```sh
/opt/homebrew/bin/python3 -c 'import hashlib,json; from pathlib import Path; print(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts}))'
```

Exit 0.
The initial snapshot covered 103 files.
A JavaScript comparison returned `missing: []` and `protectedUnchanged: true`.
An earlier snapshot attempt used a shell here-document and could not create its temporary file.
Another attempt used the system Python launcher and added launcher errors before the JSON.
The successful snapshots used the explicit Homebrew interpreter shown above.

The following read-only git checks failed:

```sh
git status --short
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

The first command could not read the global git configuration.
The second command could not access the worktree metadata outside this directory.
The file list uses the before-and-after hashes.

Two protected source files still describe a 48-week year and a 40-hour week:

- `content/condiciones.md`
- `content/en/conditions.md`

Their generated pages retain the same text.
The new calculator uses 195.3 hours per person per month.
Those protected notes therefore do not describe the new arithmetic.
They were not edited.

