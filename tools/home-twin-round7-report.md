# English home translation report

GR-170 · Apply the design-audit fixes on the GPSoul, Ophiasoul and Octasoul sites.

D-20261210-02 · Ophiasoul site pages stay as synchronized Spanish and English twins.

The change stays in this worktree.
The runner must make the commit.
No file was deleted, renamed or moved.
No dependency was added.
No external service was contacted or configured.

## Source files

| File | Change |
| --- | --- |
| `content/en/home.md` | Replaced all 11 approval markers with translations of the matching Spanish text. Kept the existing contact element and its destination. |
| `content/en/explicacion-consultoria.md` | Changed one English use of `México` to `Mexico`. |
| `content/en/aviso-de-privacidad.md` | Changed two English uses of `México` to `Mexico`. One is the country at the end of the address. One is in the provider-location sentence. |
| `content/en/lista-de-verificacion.md` | Changed one English use of `México` to `Mexico` in question 7. |
| `build.py` | Added fatal checks for approval markers in planned HTML and all existing HTML. Added a fatal check for Spanish digits missing from an English twin. |
| `tools/check_content_guards.py` | Added seven fixture tests. They cover HTML text, attributes, entities, marker forms, numeric separators, dates, link targets and comment lines. They exercise `--check` with valid and invalid fixture pages. |
| `tools/check_hero_motion.py` | Changed only expected data: `[line to approve]` -> `Ophiasoul symbol`. |
| `tools/check_scroll_motion.py` | Changed only expected data: `[line to approve]` -> `Pause the carousel`. |
| `tools/check_design_audit.py` | Updated the English FAQ expectation: `By mid-sized` absent -> `By mid-sized company, we mean sales of MXN 95 to 1,900 million a year (about USD 5 to 100 million).` present. The Spanish assertion already required the sales range. |
| `tools/home-twin-round7-report.md` | Added this translation and change report. |
| `tools/home-twin-round7-receipts.md` | Added exact check commands and results. |

The English home controls supply the carousel label on other English pages.
The build regenerated these HTML files with the new text.

| File | Content change |
| --- | --- |
| `en/index.html` | Home translations. |
| `preview/light/en/index.html` | Home translations. |
| `preview/dark/en/index.html` | Home translations. |
| `preview/mix/en/index.html` | Home translations. |
| `en/how-we-work.html` | Country spelling and carousel label. |
| `preview/light/en/how-we-work.html` | Country spelling and carousel label. |
| `preview/dark/en/how-we-work.html` | Country spelling and carousel label. |
| `preview/mix/en/how-we-work.html` | Country spelling and carousel label. |
| `en/privacy-notice.html` | Country spelling and carousel label. |
| `preview/light/en/privacy-notice.html` | Country spelling and carousel label. |
| `preview/dark/en/privacy-notice.html` | Country spelling and carousel label. |
| `preview/mix/en/privacy-notice.html` | Country spelling and carousel label. |
| `en/ai-vendor-checklist.html` | Country spelling and carousel label. |
| `preview/light/en/ai-vendor-checklist.html` | Country spelling and carousel label. |
| `preview/dark/en/ai-vendor-checklist.html` | Country spelling and carousel label. |
| `preview/mix/en/ai-vendor-checklist.html` | Country spelling and carousel label. |
| `en/about.html` | Carousel label. |
| `preview/light/en/about.html` | Carousel label. |
| `preview/dark/en/about.html` | Carousel label. |
| `preview/mix/en/about.html` | Carousel label. |
| `en/caio.html` | Carousel label. |
| `preview/light/en/caio.html` | Carousel label. |
| `preview/dark/en/caio.html` | Carousel label. |
| `preview/mix/en/caio.html` | Carousel label. |
| `en/conditions.html` | Carousel label. |
| `preview/light/en/conditions.html` | Carousel label. |
| `preview/dark/en/conditions.html` | Carousel label. |
| `preview/mix/en/conditions.html` | Carousel label. |
| `questionnaire-joe-sampson.html` | Carousel label. |

The build wrote 66 files in total.
This count includes outputs that the build always rewrites.
Git status could not read the worktree metadata under the configured access limits.
The runner must confirm the final changed-file list.

## Every home replacement

Every row replaces `[line to approve]` at the stated location.
The table gives the exact old and new element text.

| Location | Old -> new |
| --- | --- |
| Mark alternative text | `mark-alt: [line to approve]` -> `mark-alt: Ophiasoul symbol` |
| Carousel pause label | `carousel-pause: [line to approve]` -> `carousel-pause: Pause the carousel` |
| FAQ heading | `## [line to approve]` -> `## Frequently asked questions` |
| FAQ question 1 | `+++ [line to approve]` -> `+++ What is AI Systems Leadership and Design?` |
| FAQ question 2 | `+++ [line to approve]` -> `+++ What size of company?` |
| FAQ answer 2 | `[line to approve]` -> `By mid-sized company, we mean sales of MXN 95 to 1,900 million a year (about USD 5 to 100 million).` |
| FAQ question 3 | `+++ [line to approve]` -> `+++ What does the AI Operating Blueprint deliver?` |
| FAQ question 4 | `+++ [line to approve]` -> `+++ What if it does not work in 4 months?` |
| FAQ question 5 | `+++ [line to approve]` -> `+++ Who owns what is built?` |
| FAQ question 6 | `+++ [line to approve] {#lista}` -> `+++ What should I ask my AI vendor? {#lista}` |
| Written contact | `contact: [line to approve] :: ../solicitud` -> `contact: Prefer to tell us in writing first? Six short questions. :: ../solicitud` |

The contact element has a Spanish counterpart in another form.
It adds no new contact claim.
Its link still resolves to the Spanish request page.
That page has no English twin in this worktree.

| `content/home.md` | `content/en/home.md` |
| --- | --- |
| `¿Prefieres contarnos antes por escrito? [Seis preguntas cortas.](solicitud)` | `contact: Prefer to tell us in writing first? Six short questions. :: ../solicitud` |

The English contact element links the whole prompt.
The Spanish paragraph links only its final sentence.
Both link to the same page.

## Complete FAQ blocks

Each table cell quotes source text.
Line breaks preserve the source structure.

| `content/home.md` | `content/en/home.md` |
| --- | --- |
| `== 07 · text · id=preguntas · layout=stack · long=allowed ==`<br>`## Preguntas frecuentes` | `== 07 · text · id=preguntas · layout=stack · long=allowed ==`<br>`## Frequently asked questions` |
| `+++ ¿Qué es la Dirección de IA y diseño de sistemas?`<br>`Jaime, como tu director de inteligencia artificial a tiempo parcial, dirige contigo tu programa de IA: operación desde dentro, gestión del cambio, entrega del despliegue gobernado, la hoja de ruta de IA y un reporte mensual de lo que está en uso y las horas que devuelve.`<br>`+++` | `+++ What is AI Systems Leadership and Design?`<br>`Jaime, as your part-time head of AI, runs your AI program with you: operations from within, change management, delivery of the governed deployment, the AI roadmap and a monthly report on what is in use and the hours it returns.`<br>`+++` |
| `+++ ¿Para qué tamaño de empresa?`<br>`Por empresa mediana entendemos ventas de MXN 95 a 1,900 millones al año (unos USD 5 a 100 millones).`<br>`+++` | `+++ What size of company?`<br>`By mid-sized company, we mean sales of MXN 95 to 1,900 million a year (about USD 5 to 100 million).`<br>`+++` |
| `+++ ¿Qué entrega el Anteproyecto?`<br>`Un proceso de negocio en dos semanas, con la línea base medida en horas y en dinero, y una propuesta por escrito o una razón por escrito para no continuar.`<br>`+++` | `+++ What does the AI Operating Blueprint deliver?`<br>`One business process in two weeks, with the baseline measured in hours and in money, and a written proposal or a written reason not to continue.`<br>`+++` |
| `+++ ¿Y si no funciona en 4 meses?`<br>`Si por causas nuestras tu proceso de negocio no está funcionando en producción en 4 meses, el mes siguiente no se te factura. [Condiciones](condiciones#garantia)`<br>`+++` | `+++ What if it does not work in 4 months?`<br>`If, for reasons on our side, your business process is not running in production in 4 months, you are not billed for the following month. [Conditions](conditions#garantia)`<br>`+++` |
| `+++ ¿De quién es lo que se construye?`<br>`Código, cuentas y datos a nombre de tu empresa, con cláusulas de salida, según los tres anexos de propiedad intelectual de cada propuesta.`<br>`+++` | `+++ Who owns what is built?`<br>`Code, accounts and data in your company's name, with exit clauses, under the three intellectual-property annexes of every proposal.`<br>`+++` |
| `+++ ¿Qué le pregunto a mi proveedor de IA? {#lista}`<br>`Las preguntas que conviene hacerle a cualquier proveedor de IA sobre los datos de tu empresa: entrenamiento, retención, ubicación, subencargados, registros y propiedad de los resultados.`<br><br>`[Ver la lista de verificación](lista-de-verificacion) · Sin costo y sin registro.`<br>`+++` | `+++ What should I ask my AI vendor? {#lista}`<br>`The questions to ask any AI vendor about your company's data: training, retention, location, subprocessors, logs and who owns the outputs.`<br><br>`[See the checklist](ai-vendor-checklist)`<br><br>`Free, with no sign-up.`<br>`+++` |
| `+++ ¿Quién está detrás?`<br>`Detrás de Ophiasoul está Jaime. Dirige contigo tu programa de IA, desde dentro de tu operación.`<br><br>`[Conoce a Jaime](quien-esta-detras)`<br>`+++` | `+++ Who's behind it`<br>`Behind Ophiasoul is Jaime.`<br><br>`He leads your AI program alongside you, from within your company.`<br><br>`[Meet Jaime](about)`<br>`+++` |

## Other meaning differences left unchanged

The comparison covers the metadata and all nine home blocks.
The table lists the remaining differences in meaning or links.
It includes narrow wording differences for review.
No row below changed in this round.

| Block | Spanish source | English source | Difference |
| --- | --- | --- | --- |
| 05 | `tag: Contexto privado :: En vez de un contexto promedio :: El contexto especializado y privado de tu empresa, a tu nombre.` | `tag: Specialised, private context :: Instead of average context :: Your company's own specialised, private context, in your name.` | The English tag label adds `Specialised`. Both descriptions already state this property. |
| 05 | `tag: Gobernanza :: En vez de cero gobernanza :: Gobernanza a la medida, con registros auditables y responsables claros.` | `tag: Governance :: Instead of no governance :: Governance built for you, with auditable records and clear accountability.` | Spanish explicitly refers to responsible people or parties. English uses abstract accountability. |
| 05 | `tag: Criterio y autenticidad :: En vez de contenido genérico de IA :: Criterio, empatía, emoción y autenticidad en las rúbricas con las que evaluamos cada resultado.` | `tag: Judgment and authenticity :: Instead of generic AI output :: Judgment, empathy, emotion and authenticity built into the rubrics we use to evaluate every result.` | English uses `output` where Spanish uses `contenido`. Output can cover more than content. |
| 07 | `Detrás de Ophiasoul está Jaime. Dirige contigo tu programa de IA, desde dentro de tu operación.` | `Behind Ophiasoul is Jaime.`<br><br>`He leads your AI program alongside you, from within your company.` | Spanish locates the work inside the operation. English locates it inside the company. |
| 09 | `[Aviso de privacidad](aviso-de-privacidad) [Condiciones](condiciones) [Dirección de IA y diseño de sistemas](caio) [Quién está detrás](quien-esta-detras) [Cómo trabajamos](explicacion-consultoria)` | `[Privacy notice](privacy-notice) [Conditions](conditions) [AI Systems Leadership and Design](caio)` | English omits the footer links to `about` and `how-we-work`. |

Blocks 01, 02, 03, 04, 06 and 08 have no other material claim, number or destination difference.
The remaining FAQ wording and paragraph breaks preserve the Spanish meaning.
English links with existing twins use the English destinations.

## Number check and allow list

All seven Spanish and English pairs pass the digit check.
No allow-list entry exists.
The code has no general exception.
The check removes comma and period separators from digit strings before comparison.
It includes metadata, dates and link targets.
It excludes block-control headers and whole `%%` comment lines.
It checks each Spanish page against its linked English twin.
It does not compare unrelated pages.
It does not prove that translated claims or currency units are correct.

## Verification limits

The exact commands and results are in `tools/home-twin-round7-receipts.md`.
`python3 build.py` passed and wrote 66 files.
The final `python3 build.py --check` passed.
All eight checks named as required in the brief passed.
The new content guard passed seven tests.
The existing twin check passed 11 tests.
The final grep returned `0` for each of the 60 HTML files.
The final country-spelling search found no `México` in `content/en/`.

Five additional browser scripts stopped because `PLAYWRIGHT_CORE` was unset.
`CHROMIUM_PATH` was also unset.
These scripts are `check_calculator_ux.mjs`, `check_flow_labels.mjs`, `check_lead_payload.mjs`, `check_estimate_pdf.mjs` and `check_touch_scroll.mjs`.
The native scripts `check_hero_symbol.py` and `check_hero_transform.py` also failed.
Their Chrome processes exited with code `-6` and produced no rendered measurements.
These seven checks did not pass.

The runner owns staging and committing the changed files.
No commit was made because the runner forbids Git write commands.
Git inspection failed because the configured filesystem boundary blocks the linked worktree metadata.
No access change was requested.
