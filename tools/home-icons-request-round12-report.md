# Round 12 change report

This change is a preview proposal.
No publish, deploy, push, commit, or outside service request ran.
The runner must make the commit.
All baseline files remain in place.
No file was renamed or moved.

## A. The nine picks

The round 11 changes remain.
The selected Chief AI Officer explanation is absent from both English pages.
Both Spanish source pages retain their explanation.
Block IDs and order remain equal between twins.
The prior round 11 report remains unchanged.

Files: `content/en/caio.md`, `content/en/explicacion-consultoria.md`, `en/caio.html`, `en/how-we-work.html`.
The same two built English pages changed under `preview/light/`, `preview/dark/`, and `preview/mix/`.

## B. English request form

`en/request.html` contains the English form.
It keeps six questions, one per screen.
It keeps the contact, company, review, and confirmation screens.
It keeps the styles, field constraints, validation, consent gates, review, local storage, copy, download, and email fallback.
It keeps the booking link and noindex rule.
Its title and description use English.
The description reuses the translated introduction.
Each form links to its twin from the header.
English home and product links now open the English form.
Spanish content links keep their Spanish destination.
The standalone build, anchor map, link checks, page-weight page list, and 404 redirect list include the English form.

The private endpoint stays in `solicitud.html`.
The English form reads that configuration from the same site after validation, when the visitor sends the form.
It sends to the existing endpoint.
It adds no payload key.
If the local configuration request fails, the existing email fallback shows that the answers have not arrived.
This local configuration lookup is the only extra script step.
The offline test covers this failure.

Files: `en/request.html`, `solicitud.html`, `content/en/caio.md`, `content/en/home.md`, `build.py`, `404.html`, `tools/check_design_audit.py`, `tools/check_request_twin.mjs`.
The generated English home and product pages also changed on all three preview grounds.

### Translated strings

This table lists each distinct translated string once.
Repeated buttons and attributes use the same translation.
Brand names, company identity, vendor names, public contact addresses, and language names remain unchanged.
The Spanish language name appears only in the explicit language switch.

| Spanish | English |
| --- | --- |
| Solicitud de conversación · Ophiasoul | Conversation request · Ophiasoul |
| Saltar al contenido principal | Skip to main content |
| Idioma | Language |
| Platiquemos | Let's talk |
| Cuéntame de un proceso de negocio, | Tell me about a business process, |
| y vemos si una llamada tiene sentido. | and we can see if a call makes sense. |
| Hola. Soy Jaime, de Ophiasoul. | Hello. I'm Jaime, from Ophiasoul. |
| Antes de hablar, cuéntame de tu empresa. | Before we talk, tell me about your company. |
| Son seis preguntas sobre cómo compra tu empresa. Basta con respuestas cortas; deja en blanco las que no sepas responder. | There are six questions about how your company buys. Short answers are enough; leave blank any you cannot answer. |
| Empezar | Start |
| Qué pasa después | What happens next |
| Leo tus respuestas yo mismo y te respondo por correo, con horarios para una llamada de 30 minutos o con una respuesta por escrito. | I read your answers myself and reply by email, with times for a 30-minute call or a written response. |
| Contacto, empresa, proceso y seis preguntas. Tus respuestas se guardan en este dispositivo mientras escribes. | Contact details, company, process and six questions. Your answers are saved on this device as you type. |
| Este formulario necesita JavaScript para enviarse. Si no lo tienes activo, escríbeme tus respuestas a | This form needs JavaScript to submit. If it is not enabled, email me your answers at |
| ¿A quién le contesto? | Who should I reply to? |
| Nombre | First name |
| Apellido | Last name |
| (opcional) | (optional) |
| Correo de trabajo | Work email |
| WhatsApp o teléfono | WhatsApp or phone |
| Atrás | Back |
| Siguiente | Next |
| Tu empresa y el proceso | Your company and the process |
| Un proceso de negocio | One business process |
| El que más horas le cuesta a tu equipo. Por ejemplo: cotizaciones, reportes o seguimiento a pedidos. | The one that costs your team the most hours. For example: quotes, reports or order follow-up. |
| Empresa | Company |
| Industria o giro | Industry or business sector |
| Empleados | Employees |
| Elige un rango | Select a range |
| 1 a 50 | 1 to 50 |
| 51 a 100 | 51 to 100 |
| 101 a 500 | 101 to 500 |
| 501 a 1,000 | 501 to 1,000 |
| Más de 1,000 | More than 1,000 |
| Quién decide · Quién firma | Who decides · Who signs |
| ¿Quién firma en tu empresa un proyecto de dos semanas: tú, la dirección local o la casa matriz? ¿Y un servicio mensual por varios meses? | Who signs off on a two-week project in your company: you, local management or headquarters? And a monthly service for several months? |
| Tu respuesta | Your answer |
| 01 · Quién firma | 01 · Who signs |
| Quién decide · Presupuesto | Who decides · Budget |
| ¿Hay un monto por debajo del cual un director pueda contratar un estudio o un piloto con su presupuesto, sin orden de compra? | Is there an amount below which a director can commission a study or pilot from their budget, without a purchase order? |
| 02 · Presupuesto | 02 · Budget |
| Proveedores y pagos · Alta de proveedor | Vendors and payments · Vendor registration |
| ¿Quién da de alta a un proveedor nuevo en tu empresa: la oficina local, compras regionales o la casa matriz? | Who registers a new vendor in your company: the local office, regional procurement or headquarters? |
| 03 · Alta de proveedor | 03 · Vendor registration |
| Proveedores y pagos · Tiempo hasta el primer pago | Vendors and payments · Time to first payment |
| Para el último proveedor local que tu empresa dio de alta, ¿cuánto tiempo pasó desde «queremos trabajar contigo» hasta el primer pago? | For the last local vendor your company registered, how much time passed from “we want to work with you” to the first payment? |
| 04 · Tiempo hasta el primer pago | 04 · Time to first payment |
| Proveedores y pagos · Moneda y factura | Vendors and payments · Currency and invoice |
| ¿Tu empresa puede pagarle a un proveedor en dólares estadounidenses o necesita un CFDI en pesos de una empresa mexicana? | Can your company pay a vendor in US dollars, or does it need a CFDI invoice in pesos from a Mexican company? |
| 05 · Moneda y factura | 05 · Currency and invoice |
| TI y seguridad · Cuestionario de proveedores | IT and security · Vendor questionnaire |
| ¿Tu área de TI o de seguridad de la información revisa a cada proveedor nuevo con un cuestionario? | Does your IT or information security team review each new vendor with a questionnaire? |
| 06 · Cuestionario de proveedores | 06 · Vendor questionnaire |
| Área o puesto de TI que haría esa revisión | IT department or role that would carry out this review |
| Solo el área o el puesto, sin nombres. | Only the department or role, without names. |
| Revisar | Review |
| Revisa antes de enviar | Review before sending |
| Marca la casilla de respuesta por correo: sin ella no puedo responderte. | Select the email reply checkbox: without it I cannot reply to you. |
| Si eliges WhatsApp, agrega tu número. | If you choose WhatsApp, add your number. |
| Indica el proceso de negocio. Una línea basta. | Enter the business process. One line is enough. |
| sí | yes |
| no | no |
| Permiso para responderte | Permission to reply to you |
| Respuesta por correo | Email reply |
| Acepto que Ophiasoul me responda por correo sobre esta solicitud. | I agree that Ophiasoul may reply to me by email about this request. |
| Respuesta por WhatsApp | WhatsApp reply |
| Acepto que Ophiasoul también me escriba por WhatsApp sobre esta solicitud, al número que di. | I agree that Ophiasoul may also contact me on WhatsApp about this request, at the number I provided. |
| Para enviar, marca la casilla de respuesta por correo. Puedes revocar tu consentimiento cuando quieras escribiendo a privacy@ophiasoul.ai. | To send, select the email reply checkbox. You can withdraw your consent at any time by writing to privacy@ophiasoul.ai. |
| Enviar | Send |
| Al enviar aceptas el | By sending, you accept the |
| aviso de privacidad | privacy notice |
| . No te enviamos publicidad ni te inscribimos en listas. | . We do not send you advertising or add you to mailing lists. |
| Gracias. Ya tengo tu solicitud. | Thank you. I have your request. |
| Te respondo por correo a más tardar el siguiente día hábil, con horarios para la llamada o con una respuesta por escrito. | I will reply by email by the next business day, with times for the call or a written response. |
| Envía tu solicitud por correo | Send your request by email |
| Tus respuestas todavía no me llegan. Se abrió un correo para gtm@ophiasoul.ai: pega ahí tus respuestas y envíalo. Si no se abrió, cópialas o descárgalas con los botones de abajo. | I have not received your answers yet. An email to gtm@ophiasoul.ai has opened: paste your answers there and send it. If it did not open, copy or download them with the buttons below. |
| Copiar respuestas | Copy answers |
| Descargar una copia | Download a copy |
| Respuestas borradas de este dispositivo | Answers deleted from this device |
| Borrar mis respuestas de este dispositivo | Delete my answers from this device |
| Tu tiempo vuelve a ser tuyo. | Your time is yours again. |
| Con qué trabajamos | What we work with |
| Pausar el carrusel | Pause the carousel |
| Tu tiempo vuelve a ser tuyo. Estar presente para los tuyos. | Your time is yours again. Be there for your loved ones. |
| Aviso de privacidad | Privacy notice |
| Dirección de IA y diseño de sistemas | AI Systems Leadership and Design |
| © 2026 Ophiasoul. Todos los derechos reservados. | © 2026 Ophiasoul. All rights reserved. |
| Solicitud de conversación | Conversation request |
| Sin respuesta | No answer |
| Cambiar | Edit |
| Escribe tu nombre y un correo de trabajo válido. | Enter your name and a valid work email. |

### Payload contract

The offline check executes both payload functions and both submit paths.
The check compares the 18 serialized keys.
All option values remain identical.
The source URL uses the page that the visitor opened.
The language value changes from `es` to `en` on the English form.
Consent values remain `yes` and `no` in both payloads.
The six question fields remain inside `answers_text`.
They do not become separate top-level keys.

| Before: Spanish payload key | After: English payload key |
| --- | --- |
| `form_id` | `form_id` |
| `tags` | `tags` |
| `language` | `language` |
| `source_url` | `source_url` |
| `submitted_at` | `submitted_at` |
| `first_name` | `first_name` |
| `last_name` | `last_name` |
| `email` | `email` |
| `phone` | `phone` |
| `process_named` | `process_named` |
| `company_name` | `company_name` |
| `industry` | `industry` |
| `employees_band` | `employees_band` |
| `it_contact` | `it_contact` |
| `channel` | `channel` |
| `consent_email` | `consent_email` |
| `consent_whatsapp` | `consent_whatsapp` |
| `answers_text` | `answers_text` |

Employee option values remain: empty, `1-50`, `51-100`, `101-500`, `501-1000`, and `1001+`.
Only the displayed option text changes.

## C. Home icons and process section

Both home twins use the same 15 inline SVG drawings.
Gold remains the main stroke.
The existing gold highlight and shadow tokens give the strokes depth.
Each drawing adds one small blue detail from the link token.
Non-scaling strokes keep the rendered line weight consistent.
Capability icons grow from 52 to 58 pixels.
Outcome drawings use a taller view box and larger subjects.
Tiles lift three pixels on hover or keyboard focus when motion is allowed.
The blue detail brightens on hover or focus.
Each section draws its strokes once when it first enters view.
Reduced motion skips this draw.
Missing script or observer support leaves each icon complete.
The stroke animation has no repeated loop or retained hidden state.

Only the home process block floats.
It uses the existing float shadow and blue accent tokens.
Each phase has a metal gold outline box.
The connecting line stays horizontal on wide screens and vertical on narrow screens.
The screen-only styles preserve the prior print dots and line.
No home copy changed for this icon work.
No font, external asset, or dependency was added.

| Icon | Drawing and blue detail |
| --- | --- |
| Evidence | A document and magnifier show a blue verification check. |
| Records and artifacts | Two rounded documents carry a blue record dot. |
| Privacy filters | A funnel and lock carry a blue keyhole dot. |
| Open models | An open cube carries a blue point on its upper right edge. |
| Session hygiene | A terminal window carries a blue status dot. |
| Private context | A folder and lock carry a blue keyhole dot. |
| Governance | A responsibility tree carries a blue point in its top node. |
| AI speed | A bolt and short motion lines carry a blue leading dot. |
| Judgment and authenticity | Balanced scales carry a blue point at the pivot. |
| Win back time | A person and returning clock carry a blue point at twelve o'clock. |
| Running | Three connected boxes and a person carry a blue approval check. |
| In your name | An owned record sheet carries a blue completion dot. |
| Before | A blueprint sheet carries a blue point at its lower right corner. |
| Build | A dimensional cube carries a blue point on its upper right edge. |
| In production | A check inside a circle carries a blue point at the upper right. |

Files: `content/home.md`, `content/en/home.md`, `build.py`, `src/site.css`, `src/site.js`, `assets/site.css`, `assets/site.js`, `tools/check_design_audit.py`, `tools/check_site_motion.py`, `tools/check_scroll_motion.mjs`.
Both built home pages changed at the root and on all three preview grounds.

The 15 SVG drawings total 6,371 bytes.
Their combined gzip size is 1,133 bytes.
These figures measure the drawings only.
They do not prove the browser page-weight budget.
The browser limits remain 512,000 bytes on phone and 1,024,000 bytes on desktop.
The image limit remains 256,000 bytes on phone.
No budget or existing non-home float rule changed.

## Preview paths

- `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-186-20261211t032258z-1629/preview/light/index.html`
- `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-186-20261211t032258z-1629/preview/dark/index.html`
- `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-186-20261211t032258z-1629/preview/mix/index.html`
- `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-186-20261211t032258z-1629/preview/light/en/index.html`
- `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-186-20261211t032258z-1629/preview/dark/en/index.html`
- `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-186-20261211t032258z-1629/preview/mix/en/index.html`
- `/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-186-20261211t032258z-1629/en/request.html`

No browser screenshot was produced.
The local browser server cannot bind its port in this sandbox.
Open the built previews in a browser to review the artwork.
Submit behavior requires the normal site origin for its local configuration lookup.

## Changed files

| File | Change |
| --- | --- |
| `404.html` | Add the English request route to the redirect list. |
| `assets/site.css` | Rebuild the served stylesheet. |
| `assets/site.js` | Rebuild the served script. |
| `build.py` | Register the English form, check its anchors, preserve relative assets, allow only the home process float, and render the new icons. |
| `content/en/caio.md` | Remove the selected role explanation. Link to the English request form. |
| `content/en/explicacion-consultoria.md` | Remove the same selected role explanation. |
| `content/en/home.md` | Float the process block. Link to the English request form. |
| `content/home.md` | Float the process block. |
| `en/caio.html` | Rebuild the English product page with the selected removal and English form link. |
| `en/how-we-work.html` | Rebuild the English method page with the selected removal. |
| `en/index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `en/request.html` | Add the translated form and read the existing endpoint at submission. |
| `index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `preview/dark/en/caio.html` | Rebuild the English product page with the selected removal and English form link. |
| `preview/dark/en/how-we-work.html` | Rebuild the English method page with the selected removal. |
| `preview/dark/en/index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `preview/dark/index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `preview/light/en/caio.html` | Rebuild the English product page with the selected removal and English form link. |
| `preview/light/en/how-we-work.html` | Rebuild the English method page with the selected removal. |
| `preview/light/en/index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `preview/light/index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `preview/mix/en/caio.html` | Rebuild the English product page with the selected removal and English form link. |
| `preview/mix/en/how-we-work.html` | Rebuild the English method page with the selected removal. |
| `preview/mix/en/index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `preview/mix/index.html` | Rebuild this home twin with the new icons and floating process. The English twin also links to its form. |
| `solicitud.html` | Point the language switch to the English form. Keep the endpoint in place. |
| `src/site.css` | Add icon accents, screen-only motion and lift, and floating process boxes with a narrow-screen connector. |
| `src/site.js` | Draw icon strokes once when each home section enters view. Skip reduced motion. |
| `tools/check_design_audit.py` | Check the English form, exactly one home float, twin icon geometry, blue accents, and complete rest states. |
| `tools/check_request_twin.mjs` | Check both form contracts, validation, stubbed sending, and fallback paths without network requests. |
| `tools/check_scroll_motion.mjs` | Check first-entry drawing, observer removal, reduced motion, and missing observer support. |
| `tools/check_site_motion.py` | Add the finite icon draw to the exact motion allowlist. |
| `tools/home-icons-request-round12-report.md` | Record the translation table, payload contract, icons, file list, and limits. |
| `tools/home-icons-request-round12-receipts.md` | Record exact check commands and results. |

## Checks and limits

`python3 build.py` passed and wrote 67 build targets.
The final build freshness check passed with only the browser accounting call mocked.
The normal `python3 build.py --check` returned exit 1.
Its browser accounting server failed with `listen EPERM: operation not permitted 127.0.0.1`.
`python3 tools/check_page_weight.py` failed for the same reason.
No browser page-weight total is claimed.

All checks that can run without a browser passed.
The design and content fixture suites call the browser accounting helper internally.
Their offline runs mock only that helper.
Their other assertions remain active.
The standalone accounting unit tests run without a mock.
The check receipts contain the exact commands and outputs.

Browser-only scripts were not run: `tools/check_hero_symbol.py`, `tools/check_hero_transform.py`, `tools/check_calculator_ux.mjs`, `tools/check_flow_labels.mjs`, `tools/check_lead_payload.mjs`, and `tools/check_touch_scroll.mjs`.
The PDF check ran in its supported offline mode.
No production form submission ran.
The form test stubs every request.
Git status failed because the worktree metadata is outside the permitted directory.
The file inventory uses hashes taken before the edits.

## Remaining review

Review the light and dark home previews.
Check the outlines and blue details at phone and desktop widths.
Run the browser weight check in an environment that permits its local server.
If it exceeds a limit, reduce the changed SVG or styles before publishing a preview.
If the English form cannot load the Spanish configuration, its tested email fallback remains available.
The runner must commit the content, code, reports, and built HTML.
Preview publication and deployment remain outside this run.
