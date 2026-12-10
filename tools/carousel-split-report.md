# Carousel split report

GR-170 · Apply the design-audit fixes on the GPSoul, Ophiasoul and Octasoul sites.

The change is incomplete.

## Failures and missing inputs

- `python3 tools/check_design_audit.py` exits 1. It runs 46 tests. One test fails. The old assertion expects 56 logo uses on each page. The first failure reports `20 != 56` on `404.html`. The same test also expects exactly one carousel per page. No check assertion or expected list was edited.
- Five JavaScript browser checks exit 1 because `PLAYWRIGHT_CORE` is unset.
- Both Python browser checks exit 1 because the browser exits with code -6 before measurement.
- `gr-170/grok-feb-2025-logo.svg` is absent from this worktree. No Grok SVG was created. Its supplied hash was not verified. No download or network request was attempted.
- The home vendor list contains the 10 available vendors. It omits Grok. This is a remaining requirement.
- The worktree has no English About James source or `en/quien-esta-detras.html`. No English biography or translation was invented. The renderer supports the English certification heading and pause label when that page exists.
- `assets/logos/NOTICE.txt` was not changed. A completed Grok conversion is required before adding a conversion notice.
- `assets/logos/1password.svg` remains on disk. The job permits no tracked-file deletions. The existing sprite catalog also retains its symbol. No carousel renders 1Password. The current notice still describes the retained files accurately.
- Git cannot read the worktree metadata. A Git-verified diff and base revision are unavailable. No Git write command was run.

## Changes

`build.py` now stores the vendor list and issuer list as separate data.
The renderer uses the existing carousel markup for both lists.
It adds the issuer carousel after the text in the `formacion` section.
The new section ID is `certifications`.
The new heading ID is `certifications-title`.
The new Spanish heading is “Formación y certificaciones”.
The new Spanish pause label is “Pausar el carrusel de certificaciones”.
The renderer also defines the requested English heading and a separate English pause label.
The served HTML validator checks each carousel against its own list.
The existing stylesheet and JavaScript controller source were not edited.
All existing page copy remains unchanged.

`python3 build.py` ran twice.
Both runs exited 0 and wrote 50 configured outputs.
The second run placed the issuer carousel after the section's existing text wrapper.
It keeps the existing carousel width and styling.

## Rendered order

`index.html`, carousel `work-with`:
Anthropic, OpenAI, Google Gemini, GitHub, Vercel, Supabase, Cloudflare, Hetzner, Hugging Face, Ollama.

`en/index.html`, carousel `work-with`:
Anthropic, OpenAI, Google Gemini, GitHub, Vercel, Supabase, Cloudflare, Hetzner, Hugging Face, Ollama.

`quien-esta-detras.html`, carousel `certifications`, inside `formacion`:
UT Austin, Anthropic, OpenAI, Microsoft, Google, NVIDIA, Salesforce, Linux Foundation, Databricks, MongoDB, Neo4j, SAP, Hugging Face, HP, HubSpot, Kaggle, Make, LangChain, Alibaba Cloud, Semrush.

`quien-esta-detras.html`, existing footer carousel `work-with`:
Anthropic, OpenAI, Google Gemini, GitHub, Vercel, Supabase, Cloudflare, Hetzner, Hugging Face, Ollama.

`en/quien-esta-detras.html`:
Missing. No rendered order is available.

The same lists appear in all generated preview variants.
Each carousel retains two rows.
The second row remains hidden from assistive technology.

## Changed-path list

This list records the source edit, the 44 HTML outputs changed by the renderer, and this report.
Git metadata is unavailable, so this list is not a Git diff.

| Path | Change |
| --- | --- |
| `build.py` | Add separate lists. Reuse the component for certifications. Validate each list. |
| `404.html` | Use the vendor list in the existing carousel. |
| `aviso-de-privacidad.html` | Use the vendor list in the existing carousel. |
| `caio.html` | Use the vendor list in the existing carousel. |
| `condiciones.html` | Use the vendor list in the existing carousel. |
| `cuestionario-clickfocus.html` | Use the vendor list in the existing carousel. |
| `en/caio.html` | Use the vendor list in the existing carousel. |
| `en/conditions.html` | Use the vendor list in the existing carousel. |
| `en/index.html` | Use the vendor list in the existing carousel. |
| `explicacion-consultoria.html` | Use the vendor list in the existing carousel. |
| `index.html` | Use the vendor list in the existing carousel. |
| `lista-de-verificacion.html` | Use the vendor list in the existing carousel. |
| `preview/dark/aviso-de-privacidad.html` | Use the vendor list in the existing carousel. |
| `preview/dark/caio.html` | Use the vendor list in the existing carousel. |
| `preview/dark/condiciones.html` | Use the vendor list in the existing carousel. |
| `preview/dark/en/caio.html` | Use the vendor list in the existing carousel. |
| `preview/dark/en/conditions.html` | Use the vendor list in the existing carousel. |
| `preview/dark/en/index.html` | Use the vendor list in the existing carousel. |
| `preview/dark/explicacion-consultoria.html` | Use the vendor list in the existing carousel. |
| `preview/dark/index.html` | Use the vendor list in the existing carousel. |
| `preview/dark/lista-de-verificacion.html` | Use the vendor list in the existing carousel. |
| `preview/dark/quien-esta-detras.html` | Add the 20-issuer carousel inside formacion. Use the vendor list in the existing footer carousel. |
| `preview/light/aviso-de-privacidad.html` | Use the vendor list in the existing carousel. |
| `preview/light/caio.html` | Use the vendor list in the existing carousel. |
| `preview/light/condiciones.html` | Use the vendor list in the existing carousel. |
| `preview/light/en/caio.html` | Use the vendor list in the existing carousel. |
| `preview/light/en/conditions.html` | Use the vendor list in the existing carousel. |
| `preview/light/en/index.html` | Use the vendor list in the existing carousel. |
| `preview/light/explicacion-consultoria.html` | Use the vendor list in the existing carousel. |
| `preview/light/index.html` | Use the vendor list in the existing carousel. |
| `preview/light/lista-de-verificacion.html` | Use the vendor list in the existing carousel. |
| `preview/light/quien-esta-detras.html` | Add the 20-issuer carousel inside formacion. Use the vendor list in the existing footer carousel. |
| `preview/mix/aviso-de-privacidad.html` | Use the vendor list in the existing carousel. |
| `preview/mix/caio.html` | Use the vendor list in the existing carousel. |
| `preview/mix/condiciones.html` | Use the vendor list in the existing carousel. |
| `preview/mix/en/caio.html` | Use the vendor list in the existing carousel. |
| `preview/mix/en/conditions.html` | Use the vendor list in the existing carousel. |
| `preview/mix/en/index.html` | Use the vendor list in the existing carousel. |
| `preview/mix/explicacion-consultoria.html` | Use the vendor list in the existing carousel. |
| `preview/mix/index.html` | Use the vendor list in the existing carousel. |
| `preview/mix/lista-de-verificacion.html` | Use the vendor list in the existing carousel. |
| `preview/mix/quien-esta-detras.html` | Add the 20-issuer carousel inside formacion. Use the vendor list in the existing footer carousel. |
| `questionnaire-joe-sampson.html` | Use the vendor list in the existing carousel. |
| `quien-esta-detras.html` | Add the 20-issuer carousel inside formacion. Use the vendor list in the existing footer carousel. |
| `solicitud.html` | Use the vendor list in the existing carousel. |
| `tools/carousel-split-report.md` | Record files, rendered orders, limits, commands, and results. |

The build also rewrote `robots.txt`, `sitemap.xml`, `assets/site.css`, `assets/site.js`, `assets/logos.svg`, and `assets/hero-r71-wire.png`.
These are deterministic build outputs.
No source edit targeted them.
Git could not confirm whether their bytes changed.

## Check receipts

The final sequential build check passed.
The first build check ran beside the design audit.
It exited 1 while the audit's temporary `internal-code.html` fixture existed.
The final check ran after that audit finished.

| Command | Result |
| --- | --- |
| `python3 build.py` (first run) | Exit 0. Wrote 50 files. |
| `python3 build.py` (second run) | Exit 0. Wrote 50 files. |
| `python3 build.py --check` | First run. Exit 1. Detected the audit's temporary internal-code fixture. Final sequential result appears below. |
| `node tools/check_scroll_motion.mjs` | Exit 0. |
| `node tools/check_design_audit.mjs` | Exit 0. |
| `node tools/check_hero_matrix.mjs` | Exit 0. |
| `python3 tools/check_calculator.py` | Exit 0. |
| `python3 tools/check_design_audit.py` | Exit 1. |
| `python3 tools/check_hero_motion.py` | Exit 0. |
| `python3 tools/check_scroll_motion.py` | Exit 0. |
| `python3 tools/check_site_motion.py` | Exit 0. |
| `node tools/check_calculator_ux.mjs` | Exit 1. |
| `node tools/check_flow_labels.mjs` | Exit 1. |
| `node tools/check_lead_payload.mjs` | Exit 1. |
| `node tools/check_estimate_pdf.mjs` | Exit 1. |
| `node tools/check_touch_scroll.mjs` | Exit 1. |
| `python3 tools/check_hero_symbol.py` | Exit 1. |
| `python3 tools/check_hero_transform.py` | Exit 1. |
| `python3 build.py --check` (final sequential run) | Exit 0. All built pages match their content files. |

### Final build output

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-6AtffGwV' (errno=Operation not permitted)
2026-12-09 19:52:23.765 xcodebuild[67889:3546810]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-p1uzNLff' (errno=Operation not permitted)
2026-12-09 19:52:24.877 xcodebuild[67891:3546836]  DVTFilePathFSEvents: Failed to start fs event stream.
build.py: note: aviso-de-privacidad.md is a legal notice (`register: legal`): the longer limits apply and nothing in it may be folded
build.py: note: caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 70 words; the most is 50; one sentence in a paragraph has 47 words; the most is 35; the block shows 167 words of running text; the most is 120; the block shows 186 words; the most is 150
build.py: note: en/caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 59 words; the most is 50; one sentence in a paragraph has 40 words; the most is 35; the block shows 122 words of running text; the most is 120
build.py: note: en/home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 40 words; the most is 35
build.py: note: home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 47 words; the most is 35
build.py: note: lista-de-verificacion.md block 10 keeps longer text than the normal limits (`long=allowed`): the block shows 177 words; the most is 150
build.py: note: quien-esta-detras.md block 02 keeps longer text than the normal limits (`long=allowed`): the block shows 180 words; the most is 150
build.py: note: quien-esta-detras.md block 06 keeps longer text than the normal limits (`long=allowed`): a paragraph has 55 words; the most is 50; one sentence in a paragraph has 55 words; the most is 35; the first paragraph has 55 words; the most is 50
build.py: note: the season `christmas` shows until 2027-01-06 (content/_site.txt)
build.py --check: 94 blocks in 11 page(s) pass the readability rules; reading measure about 63 characters a line; site ground: mix; art: on.
build.py --check: every built page matches its content file.
```

### python3 build.py --check

Exit 1.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-TIWnAa6T' (errno=Operation not permitted)
2026-12-09 19:50:46.493 xcodebuild[67688:3544328]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-qJ87XDhH' (errno=Operation not permitted)
2026-12-09 19:50:48.316 xcodebuild[67711:3544461]  DVTFilePathFSEvents: Failed to start fs event stream.
build.py: tmp1f7e6vmx/internal-code.html contains an internal code
build.py: tmp1f7e6vmx/internal-code.html has no logo strip
build.py: tmp1f7e6vmx/internal-code.html contains an HTML comment
build.py: note: aviso-de-privacidad.md is a legal notice (`register: legal`): the longer limits apply and nothing in it may be folded
build.py: note: caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 70 words; the most is 50; one sentence in a paragraph has 47 words; the most is 35; the block shows 167 words of running text; the most is 120; the block shows 186 words; the most is 150
build.py: note: en/caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 59 words; the most is 50; one sentence in a paragraph has 40 words; the most is 35; the block shows 122 words of running text; the most is 120
build.py: note: en/home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 40 words; the most is 35
build.py: note: home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 47 words; the most is 35
build.py: note: lista-de-verificacion.md block 10 keeps longer text than the normal limits (`long=allowed`): the block shows 177 words; the most is 150
build.py: note: quien-esta-detras.md block 02 keeps longer text than the normal limits (`long=allowed`): the block shows 180 words; the most is 150
build.py: note: quien-esta-detras.md block 06 keeps longer text than the normal limits (`long=allowed`): a paragraph has 55 words; the most is 50; one sentence in a paragraph has 55 words; the most is 35; the first paragraph has 55 words; the most is 50
build.py: note: the season `christmas` shows until 2027-01-06 (content/_site.txt)
```

### node tools/check_scroll_motion.mjs

Exit 0.

```text
PASS carousel measures 32 px/s, toggles pause and preserves user pause offscreen
PASS all nine tags select one pressed button and its full explanation
PASS phone panels follow the pressed tile in reading order and sit below its two-column row
PASS the hero rim pauses offscreen and the home header stays available
PASS rays draw after load and idle, cap DPR and debounce resize at every required width
PASS rays cap at 30 fps and cancel frames offscreen, in hidden tabs and under reduced motion
PASS outcome buttons toggle panels and each viewport sequence runs once
PASS served pages have no reveals, tone overlays or inline handlers
8 controller checks passed. Browser rendering is not tested.
```

### node tools/check_design_audit.mjs

Exit 0.

```text
PASS es: touch intent preserves vertical gestures and uses horizontal, tap, bounds and currency steps
PASS es: all four samples retain exact defaults and page currency through repeated restores
PASS es: sales use only the page currency
PASS es: possible path follows samples, horizons, pointer, keyboard and zero totals
PASS es: summary follows edits and observers; hidden figures use whole localized units
PASS es: switches exclude departments, disable levers and preserve their values
PASS es: picker arrows, people buttons, cost keys and steps work without animation
PASS es: typed bounds and steps reject drafts and keep exact untouched costs; status waits for edits to stop
PASS es: persisted pageshow reads radio, switch and slider controls before recalculating
PASS es: source clicks and restored hashes open notes and sources, then focus and scroll
PASS es: printing opens nested folds and restores only folds it opened
PASS en: touch intent preserves vertical gestures and uses horizontal, tap, bounds and currency steps
PASS en: all four samples retain exact defaults and page currency through repeated restores
PASS en: sales use only the page currency
PASS en: possible path follows samples, horizons, pointer, keyboard and zero totals
PASS en: summary follows edits and observers; hidden figures use whole localized units
PASS en: switches exclude departments, disable levers and preserve their values
PASS en: picker arrows, people buttons, cost keys and steps work without animation
PASS en: typed bounds and steps reject drafts and keep exact untouched costs; status waits for edits to stop
PASS en: persisted pageshow reads radio, switch and slider controls before recalculating
PASS en: source clicks and restored hashes open notes and sources, then focus and scroll
PASS en: printing opens nested folds and restores only folds it opened
PASS calculator initialization failure leaves controls disabled
PASS header follows scrolling after successful initialization
PASS header initialization failure never enables hiding
PASS home outcome panels and capability icons use approved labels and real controls
PASS removed decorative controllers cannot opt content into hidden states
PASS named logo loops wait for fonts, keep 32 px per second on resize and pause off screen
28 behavior checks passed. Browser rendering and native range behavior are not tested.
```

### node tools/check_hero_matrix.mjs

Exit 0.

```text
{"fixture":[390,844],"name":"cross hub centre","computed":[227.4244952144937,736.4948327818998],"expected":[227.29016514105905,736.4609090909091],"error":0.13854741224358305}
{"fixture":[390,844],"name":"spoked gear hub","computed":[288.091267473748,803.9439993242006],"expected":[287.90755459831155,803.8954545454545],"error":0.19001846264150615}
{"fixture":[390,844],"name":"lower orbit dot","computed":[262.9198786328469,894.6386593830514],"expected":[262.7566552884164,894.5704545454546],"error":0.17690042407716297}
{"fixture":[1440,900],"name":"cross hub centre","computed":[1201.5973115619913,229.2493489142002],"expected":[1201.5973115619913,229.24675324675323],"error":0.002595667446968264}
{"fixture":[1440,900],"name":"spoked gear hub","computed":[1290.4139994114455,328.0556624503],"expected":[1290.4139994114455,328.0519480519481],"error":0.0037143983519172252}
{"fixture":[1440,900],"name":"lower orbit dot","computed":[1253.5628648914526,460.91430959466146],"expected":[1253.5628648914526,460.9090909090909],"error":0.005218685570582693}
PASS source and built wire motion: phone, tablet, wide; masked round glows, sweep, no traces, reduced motion, delayed load, pause, resize, cached layout
```

### python3 tools/check_calculator.py

Exit 0.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-ZUh1ZTWI' (errno=Operation not permitted)
2026-12-09 19:50:46.482 xcodebuild[67689:3544333]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-LgNa3zAQ' (errno=Operation not permitted)
2026-12-09 19:50:48.316 xcodebuild[67704:3544468]  DVTFilePathFSEvents: Failed to start fs event stream.
PASS es: touch intent preserves vertical gestures and uses horizontal, tap, bounds and currency steps
PASS es: all four samples retain exact defaults and page currency through repeated restores
PASS es: sales use only the page currency
PASS es: possible path follows samples, horizons, pointer, keyboard and zero totals
PASS es: summary follows edits and observers; hidden figures use whole localized units
PASS es: switches exclude departments, disable levers and preserve their values
PASS es: picker arrows, people buttons, cost keys and steps work without animation
PASS es: typed bounds and steps reject drafts and keep exact untouched costs; status waits for edits to stop
PASS es: persisted pageshow reads radio, switch and slider controls before recalculating
PASS es: source clicks and restored hashes open notes and sources, then focus and scroll
PASS es: printing opens nested folds and restores only folds it opened
PASS en: touch intent preserves vertical gestures and uses horizontal, tap, bounds and currency steps
PASS en: all four samples retain exact defaults and page currency through repeated restores
PASS en: sales use only the page currency
PASS en: possible path follows samples, horizons, pointer, keyboard and zero totals
PASS en: summary follows edits and observers; hidden figures use whole localized units
PASS en: switches exclude departments, disable levers and preserve their values
PASS en: picker arrows, people buttons, cost keys and steps work without animation
PASS en: typed bounds and steps reject drafts and keep exact untouched costs; status waits for edits to stop
PASS en: persisted pageshow reads radio, switch and slider controls before recalculating
PASS en: source clicks and restored hashes open notes and sources, then focus and scroll
PASS en: printing opens nested folds and restores only folds it opened
PASS calculator initialization failure leaves controls disabled
PASS header follows scrolling after successful initialization
PASS header initialization failure never enables hiding
PASS home outcome panels and capability icons use approved labels and real controls
PASS removed decorative controllers cannot opt content into hidden states
PASS named logo loops wait for fonts, keep 32 px per second on resize and pause off screen
28 behavior checks passed. Browser rendering and native range behavior are not tested.
es-MX | Repetitive h/month | Technical MXN/month | Saved h/month | Saved MXN/month | Saved MXN/year
micro | 473 | 57,053 | 75 | 9,624 | 115,493
small | 939 | 168,656 | 150 | 28,675 | 344,099
mid | 7,378 | 1,243,317 | 1,203 | 204,135 | 2,449,624
enterprise | 60,500 | 12,266,145 | 9,843 | 2,014,641 | 24,175,687
en-US | Repetitive h/month | Technical USD/month | Saved h/month | Saved USD/month | Saved USD/year
micro | 379 | 15,090 | 60 | 2,429 | 29,151
small | 887 | 35,313 | 142 | 5,718 | 68,620
mid | 4,160 | 193,680 | 679 | 31,925 | 383,098
enterprise | 134,668 | 7,820,496 | 21,910 | 1,286,024 | 15,432,287
PASS: independent datasets, exact English and Spanish totals, market-free code and status-driven notices.
PASS: both currencies, all four samples, eight generated calculators, accessible controls and no-script figures.
PASS: each calculator shows its starting figures note once, in the realistic panel.
PASS: all samples and both horizons have monotonic hours and money curves with exact endpoints; eight initial charts have accessible descriptions and formula-matched tables.
PASS: notes group definitions, assumptions and limits; each has one definition list and one source target in both languages.
PASS: assumptions retain the dataset-driven method diagram and six accessible formula lines in both languages.
PASS: closed notes retain all four definitions; department labels and diagram glyphs are decorative; other icons retain names and titles.
PASS: JavaScript behavior includes the changed-control back/forward-cache case in both languages.
PASS: source links and restored hashes open both folds, then focus and scroll to the source summary in both languages.
```

### python3 tools/check_design_audit.py

Exit 1.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-0suUoM6A' (errno=Operation not permitted)
2026-12-09 19:50:46.497 xcodebuild[67690:3544336]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-K6rQPKfg' (errno=Operation not permitted)
2026-12-09 19:50:48.315 xcodebuild[67705:3544456]  DVTFilePathFSEvents: Failed to start fs event stream.
test_added_closing_blocks_and_checklist_button (__main__.DesignAuditChecks) ... ok
test_additional_logos_are_colourless_paths_with_cutouts (__main__.DesignAuditChecks) ... ok
test_all_generated_pages_keep_indexing_and_localized_metadata (__main__.DesignAuditChecks) ... ok
test_all_screen_sections_have_the_same_explicit_map_in_every_theme (__main__.DesignAuditChecks) ... ok
test_asset_guard_rejects_comments_and_internal_codes (__main__.DesignAuditChecks) ... ok
test_biography_keeps_the_ruled_facts_and_one_ranking_reference (__main__.DesignAuditChecks) ... ok
test_built_contrasts_and_home_actions (__main__.DesignAuditChecks) ... ok
test_caio_preload_guard_rejects_mismatches (__main__.DesignAuditChecks) ... ok
test_caio_preloads_match_the_images_the_page_loads (__main__.DesignAuditChecks) ... ok
test_calculator_captions_sales_and_source_targets_without_javascript (__main__.DesignAuditChecks) ... ok
test_calculator_figures_do_not_break_inside_numbers (__main__.DesignAuditChecks) ... ok
test_calculator_notes_use_quiet_type_and_cards_do_not_stretch (__main__.DesignAuditChecks) ... ok
test_calculator_starts_read_only_with_real_results (__main__.DesignAuditChecks) ... ok
test_calculator_uses_dom_order_in_every_media_context (__main__.DesignAuditChecks) ... ok
test_check_mode_rejects_internal_codes_only_in_served_html (__main__.DesignAuditChecks) ... ok
test_check_mode_rejects_stale_assets (__main__.DesignAuditChecks) ... ok
test_checklist_answers_and_footer_taglines (__main__.DesignAuditChecks) ... ok
test_comment_tokenizer_preserves_literals_and_line_boundaries (__main__.DesignAuditChecks) ... ok
test_editorial_assets_match_comment_free_served_copies (__main__.DesignAuditChecks) ... ok
test_every_calculator_control_disables_autocomplete (__main__.DesignAuditChecks) ... ok
test_first_paint_header_has_hero_clearance (__main__.DesignAuditChecks) ... ok
test_footer_keeps_the_complete_legal_name (__main__.DesignAuditChecks) ... ok
test_heading_keys_exist_only_in_home_hero_h1s (__main__.DesignAuditChecks) ... ok
test_hero_content_is_still_and_visible_without_scripts (__main__.DesignAuditChecks) ... ok
test_home_and_product_have_distinct_jobs_and_package_cards (__main__.DesignAuditChecks) ... ok
test_home_checklist_moves_into_faq_without_pdf (__main__.DesignAuditChecks) ... ok
test_initial_results_match_business_examples_and_zero (__main__.DesignAuditChecks) ... ok
test_logo_sprite_preserves_geometry_and_all_page_references (__main__.DesignAuditChecks) ... FAIL
test_method_diagram_chips_wrap_and_caption_ink_has_aa_contrast (__main__.DesignAuditChecks) ... ok
test_named_strip_and_ivory_panel_contrast_and_layout_rules (__main__.DesignAuditChecks) ... ok
test_only_home_and_product_language_pairs_are_indexed (__main__.DesignAuditChecks) ... ok
test_outcome_controls_and_icon_grid_keep_content_without_scripts (__main__.DesignAuditChecks) ... ok
test_path_fallback_starts_at_month_twelve_on_both_horizons (__main__.DesignAuditChecks) ... ok
test_phone_company_options_are_circles_with_visually_hidden_tokens (__main__.DesignAuditChecks) ... ok
test_possible_path_contrast_and_readable_labels (__main__.DesignAuditChecks) ... ok
test_possible_path_desktop_grid_and_phone_order (__main__.DesignAuditChecks) ... ok
test_product_introduction_allowance_stops_at_approved_text (__main__.DesignAuditChecks) ... ok
test_realistic_heading_contrast_on_both_real_ivory_pages (__main__.DesignAuditChecks) ... ok
test_relative_links_resolve_on_every_served_root_and_english_page (__main__.DesignAuditChecks) ... ok
test_screen_minima_allow_growth_and_keep_sections_unclipped (__main__.DesignAuditChecks) ... ok
test_season_flower_is_only_on_the_header_cta (__main__.DesignAuditChecks) ... ok
test_served_pages_do_not_use_the_retired_product_names (__main__.DesignAuditChecks) ... ok
test_shared_paragraph_styles_and_local_note_contrast (__main__.DesignAuditChecks) ... ok
test_skip_link_precedes_header_and_targets_focusable_main (__main__.DesignAuditChecks) ... ok
test_standalone_root_clipping_and_disabled_button_contrast (__main__.DesignAuditChecks) ... ok
test_text_artwork_reservation_is_bounded (__main__.DesignAuditChecks) ... ok

======================================================================
FAIL: test_logo_sprite_preserves_geometry_and_all_page_references (__main__.DesignAuditChecks)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-170-20261210t014729z-d344/tools/check_design_audit.py", line 254, in test_logo_sprite_preserves_geometry_and_all_page_references
    self.assertEqual(len(uses), 56, path)
AssertionError: 20 != 56 : /Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-170-20261210t014729z-d344/404.html

----------------------------------------------------------------------
Ran 46 tests in 57.876s

FAILED (failures=1)
caio.html: ivory realistic h3 = 7.02:1
en/caio.html: ivory realistic h3 = 7.02:1
preview/light/caio.html: ivory realistic h3 = 7.02:1
preview/light/en/caio.html: ivory realistic h3 = 7.02:1
preview/dark/caio.html: ivory realistic h3 = 7.02:1
preview/dark/en/caio.html: ivory realistic h3 = 7.02:1
preview/mix/caio.html: ivory realistic h3 = 7.02:1
preview/mix/en/caio.html: ivory realistic h3 = 7.02:1
solicitud.html: .go:disabled contrast = 5.67:1
solicitud.html: .ghost:disabled contrast = 6.18:1
solicitud.html: .go:disabled contrast = 9.51:1
solicitud.html: .ghost:disabled contrast = 10.58:1
cuestionario-clickfocus.html: .go:disabled contrast = 5.67:1
cuestionario-clickfocus.html: .ghost:disabled contrast = 6.18:1
cuestionario-clickfocus.html: .go:disabled contrast = 9.51:1
cuestionario-clickfocus.html: .ghost:disabled contrast = 10.58:1
questionnaire-joe-sampson.html: .go:disabled contrast = 5.67:1
questionnaire-joe-sampson.html: .ghost:disabled contrast = 6.18:1
questionnaire-joe-sampson.html: .go:disabled contrast = 9.51:1
questionnaire-joe-sampson.html: .ghost:disabled contrast = 10.58:1
```

### python3 tools/check_hero_motion.py

Exit 0.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-U5KyoTXF' (errno=Operation not permitted)
2026-12-09 19:50:46.487 xcodebuild[67691:3544338]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-Yha6dKjx' (errno=Operation not permitted)
2026-12-09 19:50:48.316 xcodebuild[67710:3544462]  DVTFilePathFSEvents: Failed to start fs event stream.
test_hero_art_restored_rim_is_seven_seconds_and_reduced_motion_is_still (__main__.HeroMotionChecks) ... ok
test_home_symbol_is_a_quick_subtle_shimmer_and_hidden_when_motion_is_off (__main__.HeroMotionChecks) ... ok
test_light_is_masked_by_visible_surface_edges_without_drawn_traces (__main__.HeroMotionChecks) ... ok
test_mark_pictures_keep_png_fallbacks_and_prioritize_only_the_hero (__main__.HeroMotionChecks) ... ok
test_matrix_geometry_comes_from_source_with_less_than_one_pixel_error (__main__.HeroMotionChecks) ... ok
test_matrix_masks_glows_without_reduced_motion_light_and_shares_the_ray_lifecycle (__main__.HeroMotionChecks) ... ok
test_ratified_mark_and_home_image_geometry (__main__.HeroMotionChecks) ... ok
test_rays_restore_depth_and_packets_with_idle_start_and_pausing (__main__.HeroMotionChecks) ... ok

----------------------------------------------------------------------
Ran 8 tests in 20.916s

OK
```

### python3 tools/check_scroll_motion.py

Exit 0.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-JzBkvVxG' (errno=Operation not permitted)
2026-12-09 19:50:46.554 xcodebuild[67694:3544356]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-n03WVsX8' (errno=Operation not permitted)
2026-12-09 19:50:48.315 xcodebuild[67709:3544457]  DVTFilePathFSEvents: Failed to start fs event stream.
test_connector_uses_non_degenerate_user_space_gradient (__main__.ScrollMotionChecks) ... ok
test_header_hidden_states_stay_screen_only (__main__.ScrollMotionChecks) ... ok
test_home_structure_and_no_script_fallback_in_every_theme (__main__.ScrollMotionChecks) ... ok
test_served_pages_have_no_reveals_tabs_or_tone_overlays (__main__.ScrollMotionChecks) ... ok
test_static_dark_close_uses_opaque_ground_and_aa_inks (__main__.ScrollMotionChecks) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.532s

OK
ink: #EEE6D2 on #0B0B17 = 15.71:1
ink-2: #CBBE9A on #0B0B17 = 10.58:1
head-1: #EEE6D2 on #0B0B17 = 15.71:1
head-2: #D4C98F on #0B0B17 = 11.68:1
accent-text: #CBBE9A on #0B0B17 = 10.58:1
link: #6B77FF on #0B0B17 = 5.31:1
```

### python3 tools/check_site_motion.py

Exit 0.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-BSmaf5fT' (errno=Operation not permitted)
2026-12-09 19:50:46.521 xcodebuild[67692:3544345]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-zJqZgRX0' (errno=Operation not permitted)
2026-12-09 19:50:48.316 xcodebuild[67706:3544464]  DVTFilePathFSEvents: Failed to start fs event stream.
test_art_and_functional_sequences_restore_only_requested_motion (__main__.SiteMotionChecks) ... ok
test_no_js_pages_have_visible_results_and_no_reveal_gate (__main__.SiteMotionChecks) ... ok
test_reduced_motion_disables_visible_header_transition (__main__.SiteMotionChecks) ... ok
test_removed_motion_has_no_dead_controllers_or_styles (__main__.SiteMotionChecks) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.139s

OK
```

### node tools/check_calculator_ux.mjs

Exit 1.

```text
FAIL: Set PLAYWRIGHT_CORE.
FAIL: Set PLAYWRIGHT_CORE.
```

### node tools/check_flow_labels.mjs

Exit 1.

```text
FAIL: Set PLAYWRIGHT_CORE.
```

### node tools/check_lead_payload.mjs

Exit 1.

```text
FAIL: Set PLAYWRIGHT_CORE.
```

### node tools/check_estimate_pdf.mjs

Exit 1.

```text
FAIL: Set PLAYWRIGHT_CORE.
```

### node tools/check_touch_scroll.mjs

Exit 1.

```text
node:internal/modules/run_main:107
    triggerUncaughtException(
    ^

AssertionError [ERR_ASSERTION]: Set PLAYWRIGHT_CORE to the playwright-core package path.
    at file:///Users/jaimegsada/Code/reLovify/ophiasoul-home-agents/codex-gr-170-20261210t014729z-d344/tools/check_touch_scroll.mjs:10:1
    at ModuleJob.run (node:internal/modules/esm/module_job:569:25)
    at async node:internal/modules/esm/loader:650:26
    at async asyncRunEntryPointWithESMLoader (node:internal/modules/run_main:101:5) {
  generatedMessage: false,
  code: 'ERR_ASSERTION',
  actual: undefined,
  expected: true,
  operator: '==',
  diff: 'simple'
}

Node.js v26.7.0
```

### python3 tools/check_hero_symbol.py

Exit 1.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-nQKdndqj' (errno=Operation not permitted)
2026-12-09 19:50:46.496 xcodebuild[67693:3544349]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-eZUlSY2G' (errno=Operation not permitted)
2026-12-09 19:50:48.315 xcodebuild[67707:3544470]  DVTFilePathFSEvents: Failed to start fs event stream.
FAIL es/390x844 browser exit -6; no rendered measurement
FAIL es/768x1024 browser exit -6; no rendered measurement
FAIL es/1024x768 browser exit -6; no rendered measurement
FAIL es/1440x900 browser exit -6; no rendered measurement
FAIL es/390x844 reduced browser exit -6; no rendered measurement
FAIL es/768x1024 reduced browser exit -6; no rendered measurement
FAIL es/1024x768 reduced browser exit -6; no rendered measurement
FAIL es/1440x900 reduced browser exit -6; no rendered measurement
FAIL en/390x844 browser exit -6; no rendered measurement
FAIL en/768x1024 browser exit -6; no rendered measurement
FAIL en/1024x768 browser exit -6; no rendered measurement
FAIL en/1440x900 browser exit -6; no rendered measurement
FAIL en/390x844 reduced browser exit -6; no rendered measurement
FAIL en/768x1024 reduced browser exit -6; no rendered measurement
FAIL en/1024x768 reduced browser exit -6; no rendered measurement
FAIL en/1440x900 reduced browser exit -6; no rendered measurement
```

### python3 tools/check_hero_transform.py

Exit 1.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-oO1JTXyY' (errno=Operation not permitted)
2026-12-09 19:50:46.555 xcodebuild[67695:3544358]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-RWjUYYFs' (errno=Operation not permitted)
2026-12-09 19:50:48.315 xcodebuild[67708:3544466]  DVTFilePathFSEvents: Failed to start fs event stream.
FAIL 1440x900: browser exit -6; no rendered measurement
FAIL 390x844: browser exit -6; no rendered measurement
```

### Rendered-page verification

This command verifies available logo order, section placement, unique IDs, independent pause labels, and keyboard regions.
It does not claim that the missing Grok or English page requirements pass.

```sh
python3 -c 'from html.parser import HTMLParser
from pathlib import Path
import build

class Carousels(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sections = []
        self.strips = []
        self.current = None
        self.rows = 0
        self.ids = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if '\''id'\'' in attrs:
            self.ids.append(attrs['\''id'\''])
        if tag == '\''section'\'':
            self.sections.append(attrs.get('\''id'\''))
            if attrs.get('\''class'\'') == '\''logo-strip'\'':
                self.current = {'\''id'\'': attrs['\''id'\''], '\''parents'\'': self.sections[:-1], '\''order'\'': [], '\''labels'\'': [], '\''regions'\'': []}
                self.strips.append(self.current)
                self.rows = 0
        if self.current:
            if attrs.get('\''class'\'') == '\''logo-row'\'':
                self.rows += 1
            if '\''data-logo'\'' in attrs and self.rows == 1:
                self.current['\''order'\''].append(attrs['\''data-logo'\''])
            if attrs.get('\''class'\'') == '\''logo-toggle'\'':
                self.current['\''labels'\''].append(attrs.get('\''aria-label'\''))
                assert attrs.get('\''aria-pressed'\'') == '\''false'\''
            if attrs.get('\''class'\'') == '\''logo-clip'\'':
                self.current['\''regions'\''].append(attrs.get('\''aria-labelledby'\''))
                assert attrs.get('\''tabindex'\'') == '\''0'\'' and attrs.get('\''role'\'') == '\''region'\''
    def handle_endtag(self, tag):
        if tag == '\''section'\'':
            if self.current and self.sections[-1] == self.current['\''id'\'']:
                self.current = None
            self.sections.pop()

vendors = '\''anthropic openai googlegemini github vercel supabase cloudflare hetzner huggingface ollama'\''.split()
issuers = '\''utaustin anthropic openai microsoft google nvidia salesforce linuxfoundation databricks mongodb neo4j sap huggingface hp hubspot kaggle make langchain alibabacloud semrush'\''.split()
assert [slug for slug, _ in build.VENDOR_LOGOS] == vendors
assert [slug for slug, _ in build.CERTIFICATION_LOGOS] == issuers
outputs = [p for p in Path('\''.'\'').rglob('\''*.html'\'') if '\''tools'\'' not in p.parts and not any(part.startswith('\''.'\'') for part in p.parts)]
checked = 0
for path in outputs:
    parser = Carousels()
    parser.feed(path.read_text())
    if not parser.strips:
        continue
    assert len(parser.ids) == len(set(parser.ids)), path
    for strip in parser.strips:
        expected = issuers if strip['\''id'\''] == '\''certifications'\'' else vendors
        assert strip['\''order'\''] == expected, (path, strip)
        assert len(strip['\''labels'\'']) == 1 and strip['\''labels'\''][0]
        assert strip['\''regions'\''] == [strip['\''id'\''] + '\''-title'\'']
        if strip['\''id'\''] == '\''certifications'\'':
            assert '\''formacion'\'' in strip['\''parents'\''], path
    assert len({strip['\''labels'\''][0] for strip in parser.strips}) == len(parser.strips), path
    assert len(parser.strips) == (2 if path.name == '\''quien-esta-detras.html'\'' else 1), path
    checked += 1
print(f'\''PASS: {checked} rendered pages use the available vendor order and unique carousel IDs, labels, and keyboard regions.'\'')
print('\''PASS: all four Spanish About variants contain the 20 issuers inside formacion.'\'')
for name in ('\''index.html'\'', '\''en/index.html'\'', '\''quien-esta-detras.html'\'', '\''en/quien-esta-detras.html'\''):
    path = Path(name)
    if not path.is_file():
        print(f'\''MISSING: {name}'\'')
        continue
    parser = Carousels()
    parser.feed(path.read_text())
    for strip in parser.strips:
        print(f'\''{name} [{strip["id"]}]: '\'' + '\'', '\''.join(strip['\''order'\'']))
print('\''BLOCKED: Grok source SVG is absent. No Grok geometry or source verification was invented.'\'')'
```

Exit 0.

```text
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-yR7rOt7a' (errno=Operation not permitted)
2026-12-09 19:51:43.253 xcodebuild[67825:3545821]  DVTFilePathFSEvents: Failed to start fs event stream.
python3: error: couldn't create cache file '/var/folders/b4/wb97dpwj1fd1s8r0wz_0rq5c0000gn/T/xcrun_db-PwP6oy8J' (errno=Operation not permitted)
2026-12-09 19:51:44.382 xcodebuild[67828:3545853]  DVTFilePathFSEvents: Failed to start fs event stream.
PASS: 44 rendered pages use the available vendor order and unique carousel IDs, labels, and keyboard regions.
PASS: all four Spanish About variants contain the 20 issuers inside formacion.
index.html [work-with]: anthropic, openai, googlegemini, github, vercel, supabase, cloudflare, hetzner, huggingface, ollama
en/index.html [work-with]: anthropic, openai, googlegemini, github, vercel, supabase, cloudflare, hetzner, huggingface, ollama
quien-esta-detras.html [certifications]: utaustin, anthropic, openai, microsoft, google, nvidia, salesforce, linuxfoundation, databricks, mongodb, neo4j, sap, huggingface, hp, hubspot, kaggle, make, langchain, alibabacloud, semrush
quien-esta-detras.html [work-with]: anthropic, openai, googlegemini, github, vercel, supabase, cloudflare, hetzner, huggingface, ollama
MISSING: en/quien-esta-detras.html
BLOCKED: Grok source SVG is absent. No Grok geometry or source verification was invented.
```

The first attempt used this here-document command.
The shell rejected it before Python ran.

```sh
python3 - <<'PY'
from html.parser import HTMLParser
from pathlib import Path
import build

class Carousels(HTMLParser):
    def __init__(self):
        super().__init__()
        self.sections = []
        self.strips = []
        self.current = None
        self.rows = 0
        self.ids = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'section':
            self.sections.append(attrs.get('id'))
            if attrs.get('class') == 'logo-strip':
                self.current = {'id': attrs['id'], 'parents': self.sections[:-1], 'order': [], 'labels': [], 'regions': []}
                self.strips.append(self.current)
                self.rows = 0
        if self.current:
            if attrs.get('class') == 'logo-row':
                self.rows += 1
            if 'data-logo' in attrs and self.rows == 1:
                self.current['order'].append(attrs['data-logo'])
            if attrs.get('class') == 'logo-toggle':
                self.current['labels'].append(attrs.get('aria-label'))
                assert attrs.get('aria-pressed') == 'false'
            if attrs.get('class') == 'logo-clip':
                self.current['regions'].append(attrs.get('aria-labelledby'))
                assert attrs.get('tabindex') == '0' and attrs.get('role') == 'region'
    def handle_endtag(self, tag):
        if tag == 'section':
            if self.current and self.sections[-1] == self.current['id']:
                self.current = None
            self.sections.pop()

vendors = 'anthropic openai googlegemini github vercel supabase cloudflare hetzner huggingface ollama'.split()
issuers = 'utaustin anthropic openai microsoft google nvidia salesforce linuxfoundation databricks mongodb neo4j sap huggingface hp hubspot kaggle make langchain alibabacloud semrush'.split()
assert [slug for slug, _ in build.VENDOR_LOGOS] == vendors
assert [slug for slug, _ in build.CERTIFICATION_LOGOS] == issuers
pages = list(build.planned_outputs(build.load_pages(), 'mix', None, 'on', build.load_site()).keys()) if False else []
outputs = [p for p in Path('.').rglob('*.html') if 'tools' not in p.parts and not any(part.startswith('.') for part in p.parts)]
checked = 0
for path in outputs:
    parser = Carousels()
    parser.feed(path.read_text())
    if not parser.strips:
        continue
    assert len(parser.ids) == len(set(parser.ids)), path
    for strip in parser.strips:
        expected = issuers if strip['id'] == 'certifications' else vendors
        assert strip['order'] == expected, (path, strip)
        assert len(strip['labels']) == 1 and strip['labels'][0]
        assert strip['regions'] == [strip['id'] + '-title']
        if strip['id'] == 'certifications':
            assert 'formacion' in strip['parents'], path
    assert len({strip['labels'][0] for strip in parser.strips}) == len(parser.strips), path
    assert len(parser.strips) == (2 if path.name == 'quien-esta-detras.html' else 1), path
    checked += 1
print(f'PASS: {checked} rendered pages use the available vendor order and unique carousel IDs, labels, and keyboard regions.')
print('PASS: all four Spanish About variants contain the 20 issuers inside formacion.')
for name in ('index.html', 'en/index.html', 'quien-esta-detras.html', 'en/quien-esta-detras.html'):
    path = Path(name)
    if not path.is_file():
        print(f'MISSING: {name}')
        continue
    parser = Carousels()
    parser.feed(path.read_text())
    for strip in parser.strips:
        print(f'{name} [{strip["id"]}]: ' + ', '.join(strip['order']))
print('BLOCKED: Grok source SVG is absent. No Grok geometry or source verification was invented.')
PY
```

Exit 1.
Result: `zsh:1: can't create temp file for here document: operation not permitted`.
The quoted `python3 -c` command above then passed.

## Inspection receipts

These read-only commands inspected the implementation and available inputs.
A shell command with `;` returns the final command's status.
Git errors are recorded separately below.

```sh
pwd && rg --files -g 'build.py' -g '*quien*' -g '*grok*' -g 'NOTICE.txt' -g 'check*' -g 'AGENTS.md' -g '*logo*' -g '*1password*'
```

Exit 0. Listed the worktree and matching files. No Grok file or English biography source appeared.

```sh
git status --short && rg -n 'carousel|LOGO|logos|formacion|certificados|certificates|What we work|Con qué|1password' build.py content tools assets/logos/NOTICE.txt
```

Exit 128. Git could not read the global configuration. The rg command did not run.

```sh
rg --files gr-170 assets/logos content tools
```

Exit 2. The gr-170 directory does not exist. Other named directories were listed.

```sh
rg -n 'carousel|LOGO|logos|formacion|certificados|certificates|What we work|Con qué|1password' build.py content tools assets/logos/NOTICE.txt
```

Exit 0. Found the shared carousel, logo catalog, content block, and existing checks.

```sh
rg --files -g '*grok*' -g '*Grok*' -g '*170*' -g '*quien*' -g '*about*' -g 'package*'; sed -n '1,160p' assets/logos/NOTICE.txt; sed -n '1,50p' assets/logos/openai.svg; sed -n '1,100p' content/quien-esta-detras.md; sed -n '1,100p' content/en/conditions.md
```

Exit 0. No Grok or English About source appeared. Read the notice, SVG format, and existing content.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short; sed -n '1,150p' tools/check_design_audit.mjs; sed -n '1,100p' tools/check_scroll_motion.mjs; sed -n '1,110p' tools/check_hero_matrix.mjs
```

Final command exited 0. Git could not open the worktree metadata. Read the three JavaScript checks.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short; rg -n 'logo_strip|logo-strip|LOGOS|tempfile|def main|argparse|subprocess|node|http' build.py src/site.js tools/check*
```

Final command exited 0. Git metadata remained unavailable. Located renderer and check entry points. No external service was contacted.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

Exit 128. Git could not open the worktree metadata.

```sh
sed -n '/logo-strip:start/,/logo-strip:end/p' src/site.css; sed -n '28,66p' src/site.js; sed -n '1,105p' tools/check_flow_labels.mjs; sed -n '1,38p' tools/check_lead_payload.mjs
```

Exit 0. Confirmed the existing style, per-carousel controller state, and browser check prerequisites.

## Left for completion

Supply the approved Grok source within the worktree.
Verify its supplied SHA-256 before deriving the symbol.
Add the symbol SVG and its notice entry.
Append Grok to the vendor list.
Provide the English About James source before adding its rendered page.
Resolve the old fixed-count and single-carousel test assumptions without weakening other checks.
Run the browser checks in an environment with working browser prerequisites.
The runner handles the commit.
Nothing was pushed, deployed, published, or sent.

