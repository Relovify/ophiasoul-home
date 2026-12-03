# Ophiasoul approved audit round

The source changes and regeneration are complete.
The section map remains a proposal for James.
No file path was deleted or renamed.
No dependency was added.
No external service was used.

## Findings

F2 · Home heroes do not identify the offer: Added the approved service sentence below both existing lines.
Both languages use the approved text.
The addition uses normal body text.
The glyph keeps its existing size and motion.
Browser acceptance at 1280 × 800 remains open.

F9 · Offer copy exceeds the checklist budgets: Applied both approved headings and all seven timeline rows.
The Spanish body now states the strategy scope explicitly.
The English body already states leadership from within the company.
A separate paragraph keeps the written option not to continue.
The service labels, linked conditions, ownership terms and guarantee wording remain intact.
This change does not claim a 450-word page.

F18: Added a 160 ms entrance to hero text on the home and offer pages.
The text moves from 4 px below its final position.
Its opacity moves from 0.92 to 1.
The animation changes only transform and opacity.
The rule and keyframes sit inside `@media screen and (prefers-reduced-motion: no-preference)`.
The normal DOM remains visible before JavaScript.
The entrance has no script gate or delay.
It does not animate the glyph wrapper.
The existing hero-motion hash check passed.

F8: Added explicit screen assignments to every home and offer section.
The generator validates and emits each assignment.
CSS uses only minimum heights for these assignments.
Sections can grow with their content.
The map activates at a viewport width of 60em and a height of 45em.
Phones and smaller effective viewports use natural height.
The em thresholds also respond to larger browser default text sizes.
Section clipping was removed.
The existing memory-art space remains reserved.
The home closing band keeps its existing desktop minimum and motion.
Its minimum becomes zero below either map threshold.
Document-layout pages keep their reading layout.

F3 and F7: Built nothing.
No placeholder or invented evidence was added.

## Proposed section map

This map applies to Spanish and English pages in every generated theme.
One screen means `100svh` minus the outer page padding and frame borders.
Two screens mean twice that minimum.
The home closing band retains its existing `100vh` minimum.
The footer has natural height.

| Section | Desktop minimum | Reason |
| --- | --- | --- |
| Home: hero (`b01`) | One screen | Keeps both opening lines, service text and glyph in one composition. |
| Home: leadership (`direccion`) | One screen | Holds the service explanation and buyer definition; allows natural growth. |
| Home: people (`personas`) | One screen | Keeps the existing short claim without adding another empty screen. |
| Home: own operation (`nosotros`) | One screen | Keeps the existing claim while evidence waits. |
| Home: process (`recorrido`) | One screen | Holds the existing flow, three milestones and guarantee; allows natural growth. |
| Home: ownership (`nombre`) | One screen | Holds the ownership statement and memory art. |
| Home: checklist (`lista`) | One screen | Holds the checklist description and two links. |
| Home: next step (`agenda`) | One screen (`100vh`) | Preserves the existing closing band composition. |
| Offer: hero (`b01`) | One screen | Holds the shorter heading, service label, button and glyph. |
| Offer: starting point (`partida`) | One screen | Holds the two opening paragraphs. |
| Offer: leadership (`direccion`) | One screen | Holds leadership and strategy scope; allows natural growth. |
| Offer: timeline (`recorrido`) | One screen | The shorter seven-row timeline does not need a forced second screen. |
| Offer: ownership (`nombre`) | One screen | Keeps ownership, evaluations and written acceptance terms together. |
| Offer: calculator (`calc`) | Two screens | Gives the controls, dashboard, results and memory art room to grow. |
| Offer: checklist (`lista`) | One screen | Holds the checklist description and links. |
| Offer: next step (`agenda`) | One screen | Keeps the call action, guarantee and acceptance definition together. |

Reject an assignment if browser review shows clipped text, art overlap or a mostly empty added screen.
The calculator is the main spacing risk.
The added hero sentence is the main 1280 × 800 composition risk.
Offline checks do not resolve these visual risks.

## Files

| File | Change |
| --- | --- |
| `content/home.md` | Added the Spanish service sentence and eight section assignments. |
| `content/en/home.md` | Added the English service sentence and eight section assignments. |
| `content/caio.md` | Shortened the Spanish heading and timeline; retained strategy and the written exit option; added eight section assignments. |
| `content/en/caio.md` | Shortened the English heading and timeline; retained the written exit option; added eight section assignments. |
| `build.py` | Added validation and output for `screens=1` and `screens=2`. |
| `assets/site.css` | Added desktop minima and the text entrance; removed section clipping; restored natural closing-band height below the map thresholds. |
| `tools/check_design_audit.py` | Added three checks for the map, section growth and clipping, and visible screen-only entrance states. |
| `index.html` | Regenerated the Spanish home with the service sentence and section map. |
| `en/index.html` | Regenerated the English home with the service sentence and section map. |
| `caio.html` | Regenerated the Spanish offer with approved copy and the section map. |
| `en/caio.html` | Regenerated the English offer with approved copy and the section map. |
| `preview/light/index.html` | Regenerated the light Spanish home. |
| `preview/light/en/index.html` | Regenerated the light English home. |
| `preview/light/caio.html` | Regenerated the light Spanish offer. |
| `preview/light/en/caio.html` | Regenerated the light English offer. |
| `preview/dark/index.html` | Regenerated the dark Spanish home. |
| `preview/dark/en/index.html` | Regenerated the dark English home. |
| `preview/dark/caio.html` | Regenerated the dark Spanish offer. |
| `preview/dark/en/caio.html` | Regenerated the dark English offer. |
| `preview/mix/index.html` | Regenerated the mixed Spanish home. |
| `preview/mix/en/index.html` | Regenerated the mixed English home. |
| `preview/mix/caio.html` | Regenerated the mixed Spanish offer. |
| `preview/mix/en/caio.html` | Regenerated the mixed English offer. |
| `tools/audit-round-report.md` | Added this report, section map and check receipts. |

## Check receipts

| Exact command | Result |
| --- | --- |
| `python3 build.py` | Exit 0. Wrote 42 outputs. Existing readability exceptions remained in force. |
| `python3 build.py --check` | Exit 0. All 90 blocks in 10 pages passed. All generated files matched their sources. |
| `python3 tools/check_design_audit.py` | Final run: exit 0. All 8 tests passed. |
| `python3 tools/check_hero_motion.py` | Exit 0. All 5 tests passed. |
| `python3 tools/check_site_motion.py` | Exit 0. All 5 tests passed. The approved glyph-motion CSS hash matched. |
| `python3 tools/check_scroll_motion.py` | Exit 0. All 7 tests passed. The band geometry check covered 34,556 scroll samples. |
| `node tools/check_design_audit.mjs` | Exit 0. All 34 behavior checks passed. |
| `node tools/check_scroll_motion.mjs` | Exit 0. All 6 behavior checks passed. |
| `node --version` | Exit 0. Reported v26.7.0. |

The required six check commands passed 65 tests in total.
The original assertions needed no approved-copy update.
No original assertion was loosened.
The first run of the three new assertions failed because it treated the glyph mask as a section.
The next run failed because it matched `.slider` as `.slide`.
The final assertion selects the target `.slide` class exactly.
All eight design-audit tests then passed.

The following exact grep command returned exit 0:

```sh
rg -n -F -e 'Dirección Operativa de IA para empresas medianas: tu proceso con IA funcionando en 4 meses.' -e 'Fractional AI leadership for mid-sized companies, with your foundational AI process in production in four months.' index.html en/index.html preview/{light,dark,mix}/index.html preview/{light,dark,mix}/en/index.html
```

It found the sentence once in each of the eight home pages.
The Spanish main home matched at line 45.
The other seven pages matched at line 46.

The following exact browser command returned exit 134 with no rendered output:

```sh
'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' --headless --disable-gpu --disable-background-networking --disable-component-update --no-first-run --no-default-browser-check --user-data-dir="$PWD/.audit-browser-profile" --dump-dom about:blank
```

Chrome could not render even a blank page in this environment.
No browser screenshot or measured layout result is available.

`git status --short` returned exit 128 because the configured global Git file was inaccessible.
`GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null git status --short` returned exit 128 because the linked worktree metadata was inaccessible.
I could not run a Git status review.
I ran no Git write command.

The Python launcher printed denied cache-write messages.
The builds and final Python tests still completed with exit 0.
Two early source-edit attempts used shell here-documents.
The shell rejected their temporary files.
The later edit used `python3 -c` and completed.

## Still waiting on James

- F3: Choose the real workflow, evaluation or delivered interface, its redactions and caption.
- F7: Supply the same approved evidence before combining the claims.
- F8: Approve or revise the section map above.
- F2 and F8: Browser acceptance remains open at 1280 × 800, phone widths and enlarged text sizes. Chrome exited before rendering here.
