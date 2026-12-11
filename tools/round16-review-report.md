# Round 16 report

GR-186 · Ophiasoul site design-audit fixes, pages and hero

The changes stay in this worktree.
The build generates the HTML.
The runner must create the commit.
No tracked file was deleted, renamed, or moved.
No dependency was added.
No outside service was contacted.

## Items 1 to 10

1. `build.py` gives all 11 steps on each request page the existing `float-card` class. It gives each form shell the existing `middle-band` class. `src/site.css` centres headings and questions. It uses the shared type tokens and responsive card spacing. The build removes the old dark intro treatment.
2. `build.py` adds decorative gear, wire, canvas, and memory layers behind each form. `src/site.css` limits their combined opacity to 18 percent. Opaque cards separate them from the fields. The layers ignore pointer input. The wire uses the existing wire mask. The gear uses the existing transparent 220 px image. `src/site.js` reuses the hero renderer and its visibility and reduced-motion controls. It observes step size changes. Reduced motion keeps the art still.
3. Both forms keep their inline scripts, configuration, and control markup. The preservation check compares them with the original hashes and control tags. The request contract check passes in both languages. It covers field constraints, six questions, validation gates, payload fields, consent, successful submission, and fallback states. The changes retain labels, focus targets, live counters, error announcements, review controls, and the local-storage note.
4. `content/aviso-de-privacidad.md` now uses `privacidad@ophiasoul.ai` at all four contact links. Each built Spanish notice has eight address occurrences and four matching `mailto:` targets. It has no English privacy address. Each English notice keeps eight `privacy@ophiasoul.ai` occurrences and four matching `mailto:` targets.
5. `build.py` gives every privacy middle section the existing floating card and band classes. `src/site.css` centres section headings and removes the old section rules. The clauses keep their wording. The address change is the only Markdown edit.
6. Both conditions pages use the same floating sections and centred headings. The build preserves the existing anchor IDs and text.
7. `build.py` marks three conditions notes per page. `src/site.css` sets them to the shared 14 px caption step and muted card ink. It separates them from the main lines with 24 px of space.
8. Both methodology pages use the shared floating cards, bands, centred headings, and type scale. Their content files remain unchanged.
9. The phone carousel rule explicitly disabled animation and hid its pause button. That rule now applies only under reduced motion. Normal phone layouts keep the existing loop and pause button. The controller measures the natural row immediately. It measures again after fonts settle and on resize. It no longer waits for fonts to start. Hover no longer stops the loop. Keyboard focus, explicit pause, offscreen pause, and reduced motion retain their controls. Offline controller checks pass. Browser playback remains unverified here.
10. `tools/check_carousel_autoplay.mjs` discovers all 61 built pages with carousels. It checks every carousel at 375 px and 1440 px. It scrolls each carousel into view. It requires a running CSS animation within two seconds. It also checks advancing animation time, the pause button, resume, re-entry, and reduced motion. It uses the existing browser harness, which blocks outside requests. This sandbox lacks `PLAYWRIGHT_CORE`. Claude must run the browser check in the configured browser environment.

## Source files

| File | Change |
| --- | --- |
| `content/aviso-de-privacidad.md` | Change the four Spanish privacy links and their targets. |
| `build.py` | Generate floating document sections, smaller conditions notes, form card classes, and form art. Transform the existing standalone forms in place. Preserve their configuration and scripts. |
| `src/site.css` | Reuse the shared card and band surfaces. Style document headings, conditions notes, form spacing, and quiet art. Enable phone autoplay except under reduced motion. Remove hover pause. |
| `src/site.js` | Start logo measurement before fonts settle. Include request art in visibility controls. Use the gear box when a form has no hero mark. Resize the canvas when a step changes size. |
| `tools/check_design_audit.py` | Scope the old phone static-layout assertions to reduced motion. |
| `tools/check_design_audit.mjs` | Require immediate carousel measurement. Keep the font, speed, resize, and observer checks. |
| `tools/check_scroll_motion.mjs` | Require immediate measurement. Update the art fixture selector. |
| `tools/check_request_twin.mjs` | Match the exact new step class in the form fixture. |
| `tools/check_hero_matrix.mjs` | Add form scenes without a hero mark. Check step resize, visibility, and reduced motion in source and generated code. |
| `tools/check_round16.py` | Add exact privacy-address, floating-layout, conditions-note, and request-art checks. |
| `tools/check_carousel_autoplay.mjs` | Add the browser check for every built carousel. |
| `tools/round16-review-report.md` | Record the changes, assertions, results, and limits. |

## Generated files

The build writes 67 outputs.
The following outputs carry the requested page or shared carousel changes.
The remaining HTML outputs keep their existing page structure.

| File | Change |
| --- | --- |
| `assets/site.css` | Generate the shared styles from `src/site.css`. |
| `assets/site.js` | Generate the shared controllers from `src/site.js`. |
| `solicitud.html` | Generate the Spanish form layout, art, and shared carousel styles. |
| `en/request.html` | Generate the English form layout, art, and shared carousel styles. |
| `aviso-de-privacidad.html` | Generate Spanish floating sections and privacy links. |
| `en/privacy-notice.html` | Generate English floating sections. Keep the English privacy links. |
| `condiciones.html` | Generate Spanish floating sections and smaller notes. |
| `en/conditions.html` | Generate English floating sections and smaller notes. |
| `explicacion-consultoria.html` | Generate Spanish floating sections. |
| `en/how-we-work.html` | Generate English floating sections. |
| `preview/light/aviso-de-privacidad.html` | Generate the Spanish privacy light preview. |
| `preview/dark/aviso-de-privacidad.html` | Generate the Spanish privacy dark preview. |
| `preview/mix/aviso-de-privacidad.html` | Generate the Spanish privacy mix preview. |
| `preview/light/en/privacy-notice.html` | Generate the English privacy light preview. |
| `preview/dark/en/privacy-notice.html` | Generate the English privacy dark preview. |
| `preview/mix/en/privacy-notice.html` | Generate the English privacy mix preview. |
| `preview/light/condiciones.html` | Generate the Spanish conditions light preview. |
| `preview/dark/condiciones.html` | Generate the Spanish conditions dark preview. |
| `preview/mix/condiciones.html` | Generate the Spanish conditions mix preview. |
| `preview/light/en/conditions.html` | Generate the English conditions light preview. |
| `preview/dark/en/conditions.html` | Generate the English conditions dark preview. |
| `preview/mix/en/conditions.html` | Generate the English conditions mix preview. |
| `preview/light/explicacion-consultoria.html` | Generate the Spanish methodology light preview. |
| `preview/dark/explicacion-consultoria.html` | Generate the Spanish methodology dark preview. |
| `preview/mix/explicacion-consultoria.html` | Generate the Spanish methodology mix preview. |
| `preview/light/en/how-we-work.html` | Generate the English methodology light preview. |
| `preview/dark/en/how-we-work.html` | Generate the English methodology dark preview. |
| `preview/mix/en/how-we-work.html` | Generate the English methodology mix preview. |
| `404.html` | Refresh only the shared carousel styles. |
| `cuestionario-clickfocus.html` | Refresh only the shared carousel styles. |
| `questionnaire-joe-sampson.html` | Refresh only the shared carousel styles. |

## Assertion changes

| Check | Old assertion | New assertion |
| --- | --- | --- |
| Python design audit, phone carousel | Require static scrolling, no animation, hidden duplicate row, and hidden pause button at all phone widths. | Require those same assertions only at phone widths under reduced motion. Keep the exact icon sizes and wrapping assertions. The browser check requires autoplay and a visible button at normal phone widths. |
| JS design audit, logo startup | Require no measured duration before the fonts promise resolves. | Require the exact row width divided by 32 before the promise resolves. Keep the same font remeasurement, resize, and offscreen checks. |
| JS scroll motion, logo startup | Require an undefined duration before fonts settle. | Require the exact initial width divided by 32. Keep pause-button and observer assertions. |
| JS scroll motion, art fixture | Return the hero for `.slide.layered`. | Return the hero for the exact controller selector `.slide.layered, .intake-art`. Keep every existing motion assertion. |
| Request twin fixture | Match `<section class="step"...>`. | Match `<section class="step float-card"...>`. Keep every field, validation, payload, and fallback assertion. |
| Hero matrix fixtures | Cover home scenes with a visible sheen or image. | Keep those scenes. Add form scenes with neither element. Require the gear fallback, a resize observer, still reduced motion, and visibility pause. |
| Privacy addresses | No exact language-specific occurrence check. | Require eight approved address occurrences and four approved mail targets in each source and every theme. Forbid the other language's address. |
| Document and request layouts | No round 16 contract. | Require every document middle card, three conditions notes, all 11 floating form steps, one decorative art wrapper, the shared band, accessibility hooks, and the exact shared wire mask. Forbid the obsolete dark form treatment. |
| Browser autoplay | No check for each built page. | Require a running animation within two seconds on every carousel at both widths. Require time advancement, pause, resume, re-entry, and no animation under reduced motion. |

No other assertion was loosened.

## Validation receipts

The direct browser checks keep their blocked results.
The offline wrappers replace only the browser page-weight call for their process.
They do not change the page-weight rule or its assertions.

| Exact command | Result |
| --- | --- |
| `python3 build.py` | PASS. Each completed build wrote 67 outputs. |
| `python3 build.py --check` | BLOCKED. Exit 1. The sandbox rejects the local browser server with `listen EPERM: operation not permitted 127.0.0.1`. |
| `python3 tools/check_page_weight.py` | BLOCKED. Exit 1. The same local-server restriction prevents browser response accounting. |
| `python3 tools/check_calculator.py` | PASS. Both datasets, all four samples, eight calculators, accessible controls, source links, restored state, and 29 nested JS behavior checks. |
| `python3 tools/check_scroll_motion.py` | PASS. Five tests. |
| `python3 tools/check_site_motion.py` | PASS. Four tests. |
| `python3 tools/check_hero_motion.py` | PASS. Eight tests. |
| `python3 tools/check_twin_parity.py` | PASS. Eleven tests. |
| `python3 tools/test_page_weight.py` | PASS. Nine response-accounting tests. This does not measure browser page weight. |
| `python3 tools/check_round16.py` | PASS. Three tests after the rebuild. |
| `node tools/check_design_audit.mjs` | PASS. 29 behavior checks. |
| `node tools/check_scroll_motion.mjs` | PASS. Nine controller checks. |
| `node tools/check_hero_matrix.mjs` | PASS. Source and generated canvas fixtures. The added form scenes pass at phone, tablet, and wide sizes. |
| `node tools/check_request_twin.mjs` | PASS. Both forms retain the field contract, six questions, 18 payload fields, validation, and fallback behavior. All request calls use stubs. |
| `node tools/check_estimate_pdf.mjs --offline` | PASS. Four PDFs. Each has one Letter page, embedded fonts, complete items, and a link annotation. |
| `node --check src/site.js` | PASS. Exit 0. |
| `node --check assets/site.js` | PASS. Exit 0. |
| `node --check tools/check_carousel_autoplay.mjs` | PASS. Exit 0. |
| `node tools/check_carousel_autoplay.mjs` | BLOCKED. It discovers 61 built pages. It exits 1 because `PLAYWRIGHT_CORE` is unset. An initial version also hit `spawnSync python3 EPERM`. Discovery now uses JavaScript without a subprocess. |
| `python3 tools/.round16-tmp/check_scope.py` | PASS. Fourteen protected Markdown files, two about-page main bodies, and both forms' inline scripts, configuration, and control tags match the saved baseline. |
| `python3 tools/.round16-tmp/run_checks.py` | Run the listed offline commands in sequence. One intermediate layout test used stale HTML. One generated-output fixture overlapped a rebuild. The final rebuilt layout passes all three tests. The isolated design suite passes all 55 tests. |
| `python3 tools/.round16-tmp/final_checks.py` | PASS for the final build, layout, generated assets, source consistency, and preservation. The direct browser commands retain the blocked results listed above. |
| `git status --short` | BLOCKED. Git cannot read the configured global file in this sandbox. |
| `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short` | BLOCKED. Git cannot read this worktree's parent repository metadata. No git write command ran. |

Exact isolated design command:

```sh
python3 -c 'import sys,unittest; from unittest.mock import patch; sys.path.insert(0,"tools"); import check_design_audit as suite; test=unittest.defaultTestLoader.loadTestsFromModule(suite); checker=patch.object(suite.build,"check_pages",return_value=True); checker.start(); result=unittest.TextTestRunner(verbosity=2).run(test); checker.stop(); sys.exit(not result.wasSuccessful())'
```

Result: PASS. All 55 tests pass in the isolated run.

Exact isolated content-guard command:

```sh
python3 -c 'import sys,unittest; from unittest.mock import patch; sys.path.insert(0,"tools"); import check_content_guards as suite; test=unittest.defaultTestLoader.loadTestsFromModule(suite); checker=patch.object(suite.build,"check_pages",return_value=True); checker.start(); result=unittest.TextTestRunner(verbosity=2).run(test); checker.stop(); sys.exit(not result.wasSuccessful())'
```

Result: PASS. All eight tests pass.

Exact source-to-output command:

```sh
python3 -c 'import sys,build; from unittest.mock import patch; checker=patch.object(build,"check_pages",return_value=True); checker.start(); result=build.main(["--check"]); checker.stop(); sys.exit(result)'
```

Result: PASS. Exit 0. The source and generated outputs match. The browser call alone uses the offline stub.

Exact final generated-asset and carousel-style command:

```sh
python3 -c 'import sys,unittest; sys.path.insert(0,"tools"); import check_design_audit as suite; test=unittest.TestSuite([suite.DesignAuditChecks("test_editorial_assets_match_comment_free_served_copies"),suite.DesignAuditChecks("test_named_strip_and_ivory_panel_contrast_and_layout_rules")]); result=unittest.TextTestRunner(verbosity=2).run(test); sys.exit(not result.wasSuccessful())'
```

Result: PASS. Both tests pass after the final art asset choice.

The scope helper compared saved hashes and field tags with the final files.
The temporary helpers and baseline were removed after these checks.
The permanent checks remain in `tools/`.

Exact final asset-size command:

```sh
python3 -c 'from pathlib import Path
import gzip
for name in ("assets/site.css","assets/site.js","assets/art-gears-dark-220.webp","assets/hero-r71-wire.png"):
 p=Path(name); print(name,"bytes",p.stat().st_size,"gzip_bytes",len(gzip.compress(p.read_bytes(),compresslevel=9)))'
```

| File | Bytes | Gzip bytes |
| --- | ---: | ---: |
| `assets/site.css` | 93,055 | 18,887 |
| `assets/site.js` | 67,078 | 18,756 |
| `assets/art-gears-dark-220.webp` | 36,680 | 36,713 |
| `assets/hero-r71-wire.png` | 19,894 | 19,138 |

Result: PASS. The two existing form art files total 56,574 bytes before transport.
This file inventory does not establish a browser page-weight pass.

The earlier size comparisons used these exact commands:

```sh
python3 -c 'from pathlib import Path
import gzip,json
names=["assets/site.css","assets/site.js","assets/art-gears-light.webp","assets/hero-r71-600.webp","assets/hero-r71-wire.png"]
print(json.dumps({name:{"bytes":(p:=Path(name)).stat().st_size,"gzip_bytes":len(gzip.compress(p.read_bytes(),compresslevel=9))} for name in names},indent=2))'
```

Result: Exit 0. The full light gear image has 207,862 bytes.
The 600 px WebP has 76,746 bytes.
The wire PNG has 19,894 bytes.

```sh
python3 -c 'from pathlib import Path
import gzip,json
names=["assets/site.css","assets/site.js","assets/art-gears-light-450.webp","assets/hero-r71-600.avif","assets/hero-r71-600.webp","assets/hero-r71-wire.png"]
print(json.dumps({name:{"bytes":(p:=Path(name)).stat().st_size,"gzip_bytes":len(gzip.compress(p.read_bytes(),compresslevel=9))} for name in names},indent=2))'
```

Result: Exit 0. The 450 px light gear image has 179,704 bytes.
The AVIF has 128,551 bytes.
The final form uses neither image.

```sh
python3 -c 'from pathlib import Path
for p in sorted(Path("assets").glob("*gears*")): print(p.name,p.stat().st_size)
for p in sorted(Path("assets").glob("img-1e10bae4b7*")): print(p.name,p.stat().st_size)
'
```

Result: Exit 0. The 220 px gear WebP has 36,680 bytes.
The corresponding gear AVIF has 32,775 bytes.
The existing header mark WebP has 60,392 bytes.

## Remaining work

Claude must run `node tools/check_carousel_autoplay.mjs` with the existing browser environment.
Claude must run `python3 build.py --check` and `python3 tools/check_page_weight.py` where the local browser server can run.
This run does not establish a browser page-weight pass.
Browser review must check the form at phone and desktop widths.
Clipped fields, visible art over fields, lost focus, or an idle visible carousel would fail that review.
The runner must create the commit.
Nothing was pushed, deployed, published, or sent.
