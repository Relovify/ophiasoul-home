# Carousel round 4 report

## Failures and limits

`assets/logos/1password.svg` remains on disk.
The house rules allow no tracked-file deletions.
This rule overrides the later request to remove that file.
No active source, sprite, or generated HTML references it.
The runtime search returned no matches.

Seven browser checks failed.
No browser check produced a passing layout measurement.

| Exact command | Exit | First check error |
| --- | --- | --- |
| `python3 tools/check_hero_symbol.py` | 1 | `FAIL es/390x844 browser exit -6; no rendered measurement` |
| `python3 tools/check_hero_transform.py` | 1 | `FAIL 1440x900: browser exit -6; no rendered measurement` |
| `node tools/check_calculator_ux.mjs` | 1 | `FAIL: Set PLAYWRIGHT_CORE.` |
| `node tools/check_flow_labels.mjs` | 1 | `FAIL: Set PLAYWRIGHT_CORE.` |
| `node tools/check_lead_payload.mjs` | 1 | `FAIL: Set PLAYWRIGHT_CORE.` |
| `node tools/check_estimate_pdf.mjs` | 1 | `FAIL: Set PLAYWRIGHT_CORE.` |
| `node tools/check_touch_scroll.mjs` | 1 | `AssertionError [ERR_ASSERTION]: Set PLAYWRIGHT_CORE to the playwright-core package path.` |

The Node touch check first prints `node:internal/modules/run_main:107`.
The Python launcher also prints cache-write errors under the sandbox.
Those launcher errors did not prevent the offline checks from running.

Git status could not read the linked worktree metadata.
The runner forbids Git write commands.
No commit command ran.
The runner must create the commit.

Both About pages keep `noindex`.
This matches the existing Conditions handling.
Their header language switches link the twins.
Their canonical and localized metadata use their own output paths.
The existing sitemap and head hreflang rules include only indexed home and product pairs.
About is absent from the sitemap and head hreflang tags.
I did not extend the indexing allowlist.
The brief's sitemap request remains unresolved under that existing noindex policy.

## Scope

Work item: GR-170 · Apply the design-audit fixes on the GPSoul, Ophiasoul and Octasoul sites.
Ruling: D-20261210-02 · Ophiasoul site pages stay as synchronized Spanish and English twins.
This work changes the Ophiasoul worktree.
No push, deployment, publication, or outside-service call ran.
No dependency was added.

## Source and check files

| File | Change |
| --- | --- |
| `build.py` | Build LOGOS from vendors followed by certifications absent from vendors. Restore the exact 28-symbol gate and error text. Add PENDING_TWINS and reciprocal twin checks. Compare ordered explicit and implicit block IDs, including footer blocks. Apply About carousel and closing-section rendering to both languages. Remove the Spanish About link special case. |
| `assets/logos.svg` | Rebuild 28 symbols in the new master order. Keep the source geometry. |
| `content/quien-esta-detras.md` | Add `alt: en/about.html`. |
| `content/en/quien-esta-detras.md` | Add the English About source. Keep the Spanish block kinds, IDs, and order. Translate the biography and metadata. Link back with `alt: quien-esta-detras.html`. |
| `content/en/home.md` | Link Meet Jaime to `about`. Update the Conditions guarantee anchor to the shared ID. |
| `content/en/caio.md` | Update the calculator and guarantee links to shared Conditions IDs. |
| `content/en/conditions.md` | Use the Spanish twin's block IDs. Add the English translation of the existing checklist disclaimer. Give the footer block number 06. |
| `tools/check_design_audit.py` | Update catalog, carousel, About-link, and generated-page-count expectations. Keep geometry, sprite resolution, accessibility, contrast, and no-inline-path assertions. |
| `tools/check_calculator.py` | Update the expected English Conditions calculator anchor to the shared ID. |
| `tools/check_twin_parity.py` | Add 11 regression tests. Test missing twins in both directions, reciprocal links, wrong languages, ID changes, order changes, missing blocks, implicit IDs, noindex documents, and completed pending twins. Bound the backlog to its initial three entries so it may only shrink. |

The Conditions changes are needed for the new parity check.
The Spanish Conditions page already had the checklist disclaimer.
The English page lacked that block.
The previous English IDs differed from the Spanish IDs.
Old external English Conditions fragments are not aliases.
Internal links now use the shared Spanish IDs.

## Generated HTML files

| File | Change |
| --- | --- |
| `quien-esta-detras.html` | Link the header language switch to English About. |
| `preview/light/quien-esta-detras.html` | Rebuild the Spanish About switch for the light preview. |
| `preview/dark/quien-esta-detras.html` | Rebuild the Spanish About switch for the dark preview. |
| `preview/mix/quien-esta-detras.html` | Rebuild the Spanish About switch for the mixed preview. |
| `en/about.html` | Add the English About page and both carousels. |
| `preview/light/en/about.html` | Add the English About light preview. |
| `preview/dark/en/about.html` | Add the English About dark preview. |
| `preview/mix/en/about.html` | Add the English About mixed preview. |
| `en/index.html` | Use English About and the shared guarantee anchor. |
| `preview/light/en/index.html` | Rebuild those links for the light preview. |
| `preview/dark/en/index.html` | Rebuild those links for the dark preview. |
| `preview/mix/en/index.html` | Rebuild those links for the mixed preview. |
| `en/caio.html` | Use the shared Conditions anchors. |
| `preview/light/en/caio.html` | Rebuild those anchors for the light preview. |
| `preview/dark/en/caio.html` | Rebuild those anchors for the dark preview. |
| `preview/mix/en/caio.html` | Rebuild those anchors for the mixed preview. |
| `en/conditions.html` | Rebuild the shared IDs and translated checklist block. |
| `preview/light/en/conditions.html` | Rebuild those blocks for the light preview. |
| `preview/dark/en/conditions.html` | Rebuild those blocks for the dark preview. |
| `preview/mix/en/conditions.html` | Rebuild those blocks for the mixed preview. |

## Assertions changed: old -> new

1. Build sprite gate: `!= 29` / `must contain 29 logo symbols` -> `!= 28` / `must contain 28 logo symbols`.
2. Audit master-list tail: UT Austin, OpenAI, Microsoft, Salesforce -> Make, LangChain, Alibaba Cloud, Semrush.
3. Audit page unpack: exactly one logo strip -> loop over every strip. Require exactly one vendor strip per served page. Require exactly one certifications strip on each About page. Require no certifications strip elsewhere. Reject extra strips.
4. Audit reference count: 22 for the single strip -> `2 * len(VENDOR_LOGOS)` for vendors and `2 * len(CERTIFICATION_LOGOS)` for certifications. The current counts are 22 and 40.
5. Audit reference order: `build.LOGOS * 2` -> the relevant vendor or certification catalog repeated twice.
6. Audit inline-path scope: all page logo rows -> the rows of each strip. The no-inline-path assertion still applies to every logo row.
7. Audit sprite href, fragment membership, parent SVG tag, viewBox, aria-hidden, focusable, and fill assertions: one strip -> each strip. Their expected properties stay the same.
8. Audit English home About link: Spanish biography URL with `hreflang="es" lang="es"` -> local `about` URL without those attributes. Preview URLs retain `.html`.
9. Audit metadata coverage count: 40 -> 44. The new About source adds four generated pages. Each page still receives every metadata assertion.
10. Calculator check English Conditions target: `#calculator` -> `#calculadora`.

Items 8 and 9 are expected-data updates for the new English About page.
Item 10 follows the required shared block IDs.
No existing audit test was removed.

## Generated HTML logo order

The orders below come from parsed generated HTML.
The browser checks could not confirm visual rendering.
Each strip contains two rows in the same order.
The second row carries `aria-hidden="true"`.

Vendor row:
Anthropic -> OpenAI -> Google Gemini -> GitHub -> Vercel -> Supabase -> Cloudflare -> Hetzner -> Hugging Face -> Ollama -> Grok.

Certifications row:
UT Austin -> Anthropic -> OpenAI -> Microsoft -> Google -> NVIDIA -> Salesforce -> Linux Foundation -> Databricks -> MongoDB -> Neo4j -> SAP -> Hugging Face -> HP -> HubSpot -> Kaggle -> Make -> LangChain -> Alibaba Cloud -> Semrush.

| Page | Strips in document order | References per strip |
| --- | --- | --- |
| `index.html` | Vendor row twice. | 22 |
| `en/index.html` | Vendor row twice. | 22 |
| `quien-esta-detras.html` | Certifications row twice. Vendor row twice. | 40; 22 |
| `en/about.html` | Certifications row twice. Vendor row twice. | 40; 22 |

Both About pages have this section sequence:
`b01, recorrido, tecnologia, operacion, planta, estudiante, este-ano, formacion, certifications, hilo, agenda, b10, work-with`.

## Pending twins

PENDING_TWINS uses paths relative to `content/`.

- `aviso-de-privacidad.md`
- `explicacion-consultoria.md`
- `lista-de-verificacion.md`

The set comment cites D-20261210-02 · Ophiasoul site pages stay as synchronized Spanish and English twins.
It says the set may only shrink.
The check fails if a pending page acquires a twin.
The check finds a new twin by outgoing alt, incoming alt, or matching source filename.

The standalone vendor questionnaires are outside `content/`.
They are `cuestionario-clickfocus.html` and `questionnaire-joe-sampson.html`.
Both use the existing marker `<meta name="robots" content="noindex">`.
The new check does not exempt noindex content documents.
It checks About and Conditions.

## Final passing checks

| Exact command | Result |
| --- | --- |
| `python3 build.py --check` | Exit 0. Reported 107 blocks in 12 page(s). Reported about 63 characters per line. Every built page matches its content file. |
| `python3 tools/check_design_audit.py` | Exit 0. Ran 46 tests. All passed. |
| `node tools/check_design_audit.mjs` | Exit 0. Passed 28 behavior checks. |
| `node tools/check_scroll_motion.mjs` | Exit 0. Passed 8 controller checks. |
| `node tools/check_hero_matrix.mjs` | Exit 0. Passed source and built motion fixtures. Maximum printed point error was 0.19001846264150615 pixels. |
| `python3 tools/check_calculator.py` | Exit 0. Passed both market datasets, eight generated calculators, both horizons, source targets, and JavaScript behavior. |
| `python3 tools/check_hero_motion.py` | Exit 0. Ran 8 tests. All passed. |
| `python3 tools/check_scroll_motion.py` | Exit 0. Ran 5 tests. All passed. |
| `python3 tools/check_site_motion.py` | Exit 0. Ran 4 tests. All passed. |
| `python3 tools/check_twin_parity.py` | Exit 0. Ran 11 tests. All passed. |

All check files in `tools/` were attempted.
The seven browser failures are listed first.
No browser dependency was installed.

## Report files

- `tools/carousel-round4-report.md`: this report, the changed-path list, and file-by-file changes.
- `tools/carousel-round4-receipts.md`: exact commands, including failed intermediate checks and inspection commands.
- `tools/carousel-round4-evidence.json`: parsed logo rows, reference counts, section IDs, language switches, and pending twins.

## Changed paths

The final comparison returned exit 0.
It found 24 modified files and 9 added files.
It found 0 removed files.
No tracked file was deleted, renamed, or moved.
Git metadata access was unavailable.
The list uses a hash comparison against the initial worktree snapshot.

Modified paths:

- `assets/logos.svg`
- `build.py`
- `content/en/caio.md`
- `content/en/conditions.md`
- `content/en/home.md`
- `content/quien-esta-detras.md`
- `en/caio.html`
- `en/conditions.html`
- `en/index.html`
- `preview/dark/en/caio.html`
- `preview/dark/en/conditions.html`
- `preview/dark/en/index.html`
- `preview/dark/quien-esta-detras.html`
- `preview/light/en/caio.html`
- `preview/light/en/conditions.html`
- `preview/light/en/index.html`
- `preview/light/quien-esta-detras.html`
- `preview/mix/en/caio.html`
- `preview/mix/en/conditions.html`
- `preview/mix/en/index.html`
- `preview/mix/quien-esta-detras.html`
- `quien-esta-detras.html`
- `tools/check_calculator.py`
- `tools/check_design_audit.py`

Added paths:

- `content/en/quien-esta-detras.md`
- `en/about.html`
- `preview/dark/en/about.html`
- `preview/light/en/about.html`
- `preview/mix/en/about.html`
- `tools/carousel-round4-evidence.json`
- `tools/carousel-round4-receipts.md`
- `tools/carousel-round4-report.md`
- `tools/check_twin_parity.py`
