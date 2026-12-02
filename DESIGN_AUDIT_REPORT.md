# GR-170 · Apply the design-audit fixes on the GPSoul, Ophiasoul and Octasoul sites — Ophiasoul

Implemented 11 FIX findings. Retained three brand treatments. Left two copy proposals and four design decisions for James. No finding qualified as DROP-FIXED.

The changes remain in this worktree. No push, deployment, service request, or form submission ran.

## Triage

| Finding id | Title | Bucket | Reason |
| --- | --- | --- | --- |
| F1 | Home heroes have no primary action | DROP-BRAND | “Protect the first wonder moment” and “wonder-first” reserve the home opening for the glyph and approved lines. The house ruling waives conflicting composition gates. |
| F2 | Home heroes do not identify the offer | JAMES-COPY | Keep the ratified headline and tagline. See the current and proposed Spanish and English text below. James must approve an added service sentence. |
| F3 | Decorative branding replaces evidence of the work | JAMES-DECIDE | Keep the ratified glyph hero. James must select a real internal workflow, evaluation, or delivered interface for the supporting section. He must approve its redactions and caption. No evidence asset was supplied. |
| F4 | Calculator shows false zero results without JavaScript | FIX | `build.py:864` renders the initial totals and graphics. Inputs start disabled. The existing example label stays visible. `assets/site.js:167` enables editing only after initialization. |
| F5 | Percentage inputs silently disagree with calculations | FIX | `assets/site.js:83` checks native input validity. Percentage bounds stay at 0–100. Each field has an associated error element. Invalid values hide the results until corrected. |
| F6 | A script loading failure permanently hides navigation | FIX | `assets/site.js:27` adds `header-ready` after the controller initializes. `assets/site.css:193` hides the header only under that class. The template no longer adds an early `js` class. |
| F7 | Two consecutive screens contain only short claims | JAMES-DECIDE | Combining the claims with evidence changes the section composition and requires approved material and copy. James must select the evidence and approve the combined section. |
| F8 | Section sizing does not maintain screen boundaries | JAMES-DECIDE | A one-screen or two-screen assignment changes the marketing composition. The earlier audit leaves screen height to James. He must approve the section map, top alignment, and overflow policy. A fixed height could clip the approved copy or the memory art. |
| F9 | Offer copy exceeds the checklist budgets | JAMES-COPY | No live text changed. See the current headings and timeline text with shorter proposals below. The whole-page budget remains an owner copy task. |
| F10 | Eyebrows and action labels use tracked capitals | DROP-BRAND | The ratified light-lane eyebrow has a 48 px hairline. The type-v1 label role uses capitals and 0.08em tracking. The house ruling retains these roles. |
| F11 | Generated pages have no skip link | FIX | `build.py:1176` adds a localized first link. `build.py:1184` gives main a stable ID and programmatic focus. `assets/site.css:174` puts the focused link above the header. |
| F12 | Mobile heroes put decoration before the offer | FIX | `assets/site.css:331` puts cover text before the mark. The glyph keeps its size. The phone gears move beside the mark area at `assets/site.css:488`. Desktop composition stays intact. |
| F13 | Non-indexed pages lose descriptions and share metadata | FIX | `build.py:1134` emits metadata independently of indexing. It reuses an existing description or the existing hero line. Every previous noindex decision remains in place. |
| F14 | Display headings lack overflow protection | FIX | `assets/site.css:245` adds wrapping and a zero minimum width to display headings. Their grid containers also allow shrinking. |
| F15 | Headings split a sentence across two colors | DROP-BRAND | The gold key phrase is the ratified “Más vibra” signature. The house ruling retains it on light and dark sections. |
| F16 | Mobile primary actions remain content-width | FIX | `assets/site.css:313` makes section actions fill their phone container. Header actions retain their compact sizing. Seasonal icon size and offsets remain unchanged. |
| F17 | Buttons lack the specified hover and press movement | FIX | `assets/site.css:310` adds a 1 px hover lift. The pressed position moves down 1 px. Reduced motion removes both transforms and transitions. Focus outlines have no transition. |
| F18 | Heroes have no entrance behavior | JAMES-DECIDE | The audit requests a proposal. Proposed treatment: a 160 ms entrance from 4 px below, with opacity from 0.92 to 1. Keep the base content visible. Skip it under reduced motion. James must approve this new motion treatment. |
| F19 | Inline graphics bypass color tokens | FIX | `build.py:114` references named flag tokens. `assets/site.css:63` defines their existing colors outside theme overrides. Mask gradients use named alpha tokens. |
| F20 | Footer metadata uses a middle-dot separator | FIX | `build.py:1089` puts the brand and legal entity in separate spans. `assets/site.css:447` separates them with space. The legal name stays intact. |

## Copy proposals

These proposals are not applied to the site.

### F2 · Home heroes do not identify the offer

Spanish current text:

> Tu tiempo vuelve a ser tuyo.  
> Estar presente para los tuyos.

Spanish proposal retains both lines and adds:

> Dirección Operativa de IA para empresas medianas: tu proceso con IA funcionando en 4 meses.

English current text:

> Your time is yours again.  
> Be there for your people.

English proposal retains both lines and adds:

> Fractional AI leadership for mid-sized companies, with your foundational AI process in production in four months.

The existing offer pages support the service and delivery fact. The existing home explanation identifies the mid-sized buyer. James must approve the wording and its place in the glyph composition. Reject the addition if it crowds the glyph or hides the opening lines at 1280 × 800.

### F9 · Offer copy exceeds the checklist budgets

Spanish current heading:

> Tu proceso con IA funcionando en 4 meses, con una estrategia clara para lo que sigue.

Spanish proposed heading:

> Proceso con IA funcionando en cuatro meses.

English current heading:

> Your foundational AI process in production in four months, with embedded AI leadership.

English proposed heading:

> Foundational AI process, live in four months.

Each proposed heading has seven words. The existing service label remains. The proposals remove the strategy or embedded-leadership clause from the heading. Keep that scope in the body if James accepts the shorter heading.

Spanish current timeline:

> Antes: Anteproyecto Operativo de IA: un proceso de negocio en dos semanas, con la línea base medida en horas y en dinero, y una propuesta por escrito o una razón por escrito para no continuar.  
> Mes 1: Accesos y preparación: cuentas a nombre de tu empresa, aprobación de seguridad de tu área de TI y el conjunto de evaluación por escrito.  
> Meses 2 y 3: Construcción del despliegue gobernado, con evaluaciones y un registro exportable de cada acción automatizada.  
> Al cierre del mes 3: Memorándum de una página para tu consejo.  
> A más tardar al cierre del mes 4: En producción, con un responsable nombrado de tu lado.  
> 60 días después: Lectura de la métrica acordada.  
> Del mes 4 en adelante: Mejoras acotadas, reporte mensual, gestión del cambio y hoja de ruta.

Spanish proposed timeline:

> Antes: Anteproyecto Operativo de IA en dos semanas, con línea base y propuesta por escrito.  
> Mes 1: Accesos, seguridad y evaluaciones acordadas.  
> Meses 2 y 3: Construcción, evaluaciones y registro exportable.  
> Cierre del mes 3: Memorándum para tu consejo.  
> Cierre del mes 4: En producción, con un responsable de tu lado.  
> 60 días después: Medimos el resultado acordado.  
> Desde el mes 4: Mejoras, reporte mensual, gestión del cambio y hoja de ruta.

English current timeline:

> Before: AI Operating Blueprint: one business process in two weeks, with the baseline measured in hours and in money, and a written proposal or a written reason not to continue.  
> Month 1: Access and preparation: accounts in your company's name, security approval from your IT team and the written evaluation set.  
> Months 2 and 3: We build the governed deployment, with evaluations and an exportable log of every automated action.  
> End of month 3: A one-page memo for your board.  
> By the end of month 4 at the latest: In production, with a named owner on your side.  
> 60 days later: We read the agreed metric.  
> From month 4 on: Scoped improvements, the monthly report, change management and the roadmap.

English proposed timeline:

> Before: AI Operating Blueprint in two weeks, with a baseline and written proposal.  
> Month 1: Access, security and agreed evaluations.  
> Months 2 and 3: Build, evaluations and an exportable log.  
> End of month 3: Board memo.  
> End of month 4: In production, with an owner on your side.  
> 60 days later: Read the agreed metric.  
> From month 4: Improvements, monthly report, change management and roadmap.

These excerpts do not establish a 450-word full page. That target needs further owner-approved cuts. Keep the linked conditions and the guarantee wording intact. Reject cuts that hide ownership, acceptance criteria, or the written option not to proceed. Do not treat a shorter page as proof of a clearer offer.

## Pending design proposals

For the evidence asset, use one approved internal workflow and its real evaluation. Keep the glyph hero. Reject material that exposes private information or implies invented results.

For the combined claims section, pair the two claims with that approved artifact and a factual caption. Reject the combination if it only moves the same empty area into a larger section.

For screen sizing, select one-screen and two-screen assignments before changing section heights. Preserve natural growth on phones and at enlarged text sizes. Reject any assignment that clips text, overlaps art, or creates another mostly empty screen.

For the hero entrance, keep the normal DOM visible before script initialization. Reject the treatment if reduced motion still animates or a script failure hides the content.

## File changes

| File | Change |
| --- | --- |
| `build.py` | Render initial calculator values and read-only controls. Add error associations and skip targets. Generate localized share metadata separately from robots rules. Tokenize flags. Split the footer byline. |
| `assets/site.js` | Initialize header hiding safely. Focus the skip target. Validate calculator fields. Keep percentage bounds fixed. Enable controls only after setup. |
| `assets/site.css` | Style skip focus and errors. Protect heading wrapping. Put mobile cover text first. Widen phone actions. Add motion states and reduced-motion rules. Add graphic tokens and footer spacing. |
| `tools/check_design_audit.py` | Add five offline checks for generated pages and initial calculator values. |
| `tools/check_design_audit.mjs` | Add 12 script behavior checks with a local DOM adapter. |
| `DESIGN_AUDIT_REPORT.md` | Record triage, proposals, file changes, checks, and limits. |
| `DESIGN_AUDIT_CHECKS.md` | Record every inspection and check command with its result. |

The generator rebuilt these files from the sources:

| Generated file | Change |
| --- | --- |
| `aviso-de-privacidad.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Retain indexed metadata. |
| `condiciones.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `en/caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `en/conditions.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `en/index.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `explicacion-consultoria.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `index.html` | Add skip navigation and tokenized flags. Update footer markup. Retain indexed metadata. |
| `lista-de-verificacion.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/aviso-de-privacidad.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/condiciones.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/en/caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/en/conditions.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/en/index.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/explicacion-consultoria.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/index.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/lista-de-verificacion.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/dark/quien-esta-detras.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/aviso-de-privacidad.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/condiciones.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/en/caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/en/conditions.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/en/index.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/explicacion-consultoria.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/index.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/lista-de-verificacion.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/light/quien-esta-detras.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/aviso-de-privacidad.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/condiciones.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/en/caio.html` | Add calculator defaults, disabled controls, and error associations. Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/en/conditions.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/en/index.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/explicacion-consultoria.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/index.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/lista-de-verificacion.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `preview/mix/quien-esta-detras.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |
| `quien-esta-detras.html` | Add skip navigation and tokenized flags. Update footer markup. Add localized share metadata and retain noindex. |

The build also rewrote `robots.txt` and `sitemap.xml` with identical bytes. No content source or image asset changed. The hand-written intake, questionnaires, and error page remain outside this generator change.

## Checks and limits

| Exact command | Result |
| --- | --- |
| `python3 -B build.py` | PASS. Wrote 42 files: 40 HTML pages and two crawl files. |
| `python3 -B build.py --check` | PASS. All 90 blocks in 10 source pages pass. Every generated page matches its source. The reading measure is about 63 characters. |
| `node --check assets/site.js` | PASS. Exit 0. |
| `python3 -B tools/check_design_audit.py` | PASS. Five tests. These include all 40 generated pages. |
| `node tools/check_design_audit.mjs` | PASS. 12 behavior checks. |

The calculator example shows 192 hours per month, MXN 35,700 per month, and MXN 428,600 per year. The currency test returns USD 1,800 per month and restores the MXN values on return.

The icon check confirms the original sizes and offsets. All 64 actions retain their poinsettias across 40 generated pages. The focused action keeps its existing icon-clearance rule.

The hash check found 43 changed starting files and no removed files. It found no unrelated changes. Content files, images, fonts, and both crawl files retained their starting hashes.

The script tests reject 150 for both percentage fields. They cover empty, negative, and fractional values. They also cover slider recovery, zero values, currency conversion, and initialization failure.

The shell blocked here-document temporary files. Python commands still ran through `-c` or script files. The system Python launcher printed cache-access warnings but returned exit 0 for the completed builds and tests.

Git status could not read the worktree's parent repository metadata. No Git write command ran. File hashes provide the local scope check.

Chrome exited before opening its DevTools pipe. No browser render, first-Tab interaction, native validation-message rendering, print layout, or real reduced-motion test completed. The DOM adapter does not prove those browser behaviors.

The 320 px, 390 px, 1280 × 800, and 1440 × 900 visual checks remain unverified. Check text clipping, mobile action visibility, icon clearance, header recovery with the script blocked, and footer printing in a browser before deployment. No deployment ran.

See `DESIGN_AUDIT_CHECKS.md` for the exact discovery commands, failed attempts, and the file-integrity receipt.
