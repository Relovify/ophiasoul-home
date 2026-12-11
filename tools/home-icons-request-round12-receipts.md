# Round 12 check receipts

Commands below ran from the worktree root.
The check runner prepended `/opt/homebrew/bin` to `PATH`.
It set `TMPDIR` to the worktree's `.run-tmp` directory.
This environment avoids the system Python shim and keeps temporary files inside the worktree.
The two fixture suites and final freshness check explicitly mock only browser page-weight accounting.
No browser budget pass is inferred from those mocks.

Initial runs:

| Exact command | Result |
| --- | --- |
| `PATH=/opt/homebrew/bin:$PATH python3 build.py` | Exit 0. Wrote 67 files. Existing allowed long-copy notes remain. |
| `PATH=/opt/homebrew/bin:$PATH python3 build.py --check` | Exit 1 during the first concurrent fixture run. The checker detected the temporary internal-code fixture. The sequential repeat below reached browser accounting and failed because the local server cannot bind. |
| `PATH=/opt/homebrew/bin:$PATH python3 tools/check_design_audit.py` | Exit 1. Ran 49 tests before the final icon test was added. One clean-build assertion reached unavailable browser accounting. The sequential offline repeat below passes 50 tests. |
| `PATH=/opt/homebrew/bin:$PATH python3 tools/check_content_guards.py` | Exit 1. Ran 7 tests. Two clean-build assertions reached unavailable browser accounting. The sequential offline repeat below passes all 7 tests. |
| `PATH=/opt/homebrew/bin:$PATH python3 tools/check_twin_parity.py` | Exit 0. Passed 11 tests. |
| `PATH=/opt/homebrew/bin:$PATH python3 tools/check_scroll_motion.py` | Exit 0. Passed 5 tests. |
| `PATH=/opt/homebrew/bin:$PATH python3 tools/check_site_motion.py` | Exit 0. Passed 4 tests. |
| `PATH=/opt/homebrew/bin:$PATH python3 tools/check_hero_motion.py` | Exit 0. Passed 8 tests. |
| `PATH=/opt/homebrew/bin:$PATH node tools/check_design_audit.mjs` | Exit 0. Passed 28 behavior checks. |
| `PATH=/opt/homebrew/bin:$PATH node tools/check_scroll_motion.mjs` | Exit 0. Passed 8 controller checks before the new entry-motion check. The final repeat below passes 9. |
| `PATH=/opt/homebrew/bin:$PATH node tools/check_hero_matrix.mjs` | Exit 0. Passed source and built wire fixtures. The maximum reported point error was 0.19001846264150615 pixels. |
| `PATH=/opt/homebrew/bin:$PATH node tools/check_request_twin.mjs` | Exit 0 on each direct run. Passed both contracts, validation gates, stubbed success, and English fallback cases. No network request ran. |

## Final sequential checks

```sh
python3 build.py --check
```

Exit 1.

```text
build.py: note: aviso-de-privacidad.md is a legal notice (`register: legal`): the longer limits apply and nothing in it may be folded
build.py: note: caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 70 words; the most is 50; one sentence in a paragraph has 47 words; the most is 35; the block shows 167 words of running text; the most is 120; the block shows 186 words; the most is 150
build.py: note: en/aviso-de-privacidad.md is a legal notice (`register: legal`): the longer limits apply and nothing in it may be folded
build.py: note: en/caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 59 words; the most is 50; one sentence in a paragraph has 40 words; the most is 35; the block shows 131 words of running text; the most is 120
build.py: note: en/home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 40 words; the most is 35
build.py: note: en/lista-de-verificacion.md block 10 keeps longer text than the normal limits (`long=allowed`): the block shows 170 words; the most is 150
build.py: note: en/quien-esta-detras.md block 02 keeps longer text than the normal limits (`long=allowed`): the block shows 174 words; the most is 150
build.py: note: en/quien-esta-detras.md block 06 keeps longer text than the normal limits (`long=allowed`): a paragraph has 55 words; the most is 50; the first paragraph has 55 words; the most is 50
build.py: note: home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 47 words; the most is 35
build.py: note: lista-de-verificacion.md block 10 keeps longer text than the normal limits (`long=allowed`): the block shows 177 words; the most is 150
build.py: note: quien-esta-detras.md block 02 keeps longer text than the normal limits (`long=allowed`): the block shows 180 words; the most is 150
build.py: note: quien-esta-detras.md block 06 keeps longer text than the normal limits (`long=allowed`): a paragraph has 55 words; the most is 50; one sentence in a paragraph has 55 words; the most is 35; the first paragraph has 55 words; the most is 50
build.py: note: the season `christmas` shows until 2027-01-06 (content/_site.txt)
page-weight: listen EPERM: operation not permitted 127.0.0.1
build.py: page-weight budget failed. Nothing was written.
```

```sh
python3 tools/check_page_weight.py
```

Exit 1.

```text
page-weight: listen EPERM: operation not permitted 127.0.0.1
```

```sh
python3 -c 'import runpy, sys
from unittest.mock import patch
sys.path.insert(0, '"'"'tools'"'"')
import tools.check_page_weight as weight
with patch.object(weight, '"'"'check_pages'"'"', return_value=True):
    runpy.run_path('"'"'tools/check_design_audit.py'"'"', run_name='"'"'__main__'"'"')
'
```

Exit 0.

```text
Floating panel --ink contrast = 12.27:1
Floating panel --ink-2 contrast = 5.67:1
Floating panel --link contrast = 5.11:1
Floating panel --ink contrast = 14.12:1
Floating panel --ink-2 contrast = 9.51:1
Floating panel --link contrast = 4.77:1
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
en/request.html: .go:disabled contrast = 5.67:1
en/request.html: .ghost:disabled contrast = 6.18:1
en/request.html: .go:disabled contrast = 9.51:1
en/request.html: .ghost:disabled contrast = 10.58:1
cuestionario-clickfocus.html: .go:disabled contrast = 5.67:1
cuestionario-clickfocus.html: .ghost:disabled contrast = 6.18:1
cuestionario-clickfocus.html: .go:disabled contrast = 9.51:1
cuestionario-clickfocus.html: .ghost:disabled contrast = 10.58:1
questionnaire-joe-sampson.html: .go:disabled contrast = 5.67:1
questionnaire-joe-sampson.html: .ghost:disabled contrast = 6.18:1
questionnaire-joe-sampson.html: .go:disabled contrast = 9.51:1
questionnaire-joe-sampson.html: .ghost:disabled contrast = 10.58:1
test_added_closing_blocks_and_checklist_button (__main__.DesignAuditChecks.test_added_closing_blocks_and_checklist_button) ... ok
test_additional_logos_are_colourless_paths_with_cutouts (__main__.DesignAuditChecks.test_additional_logos_are_colourless_paths_with_cutouts) ... ok
test_all_generated_pages_keep_indexing_and_localized_metadata (__main__.DesignAuditChecks.test_all_generated_pages_keep_indexing_and_localized_metadata) ... ok
test_all_screen_sections_have_the_same_explicit_map_in_every_theme (__main__.DesignAuditChecks.test_all_screen_sections_have_the_same_explicit_map_in_every_theme) ... ok
test_asset_guard_rejects_comments_and_internal_codes (__main__.DesignAuditChecks.test_asset_guard_rejects_comments_and_internal_codes) ... ok
test_biography_keeps_the_ruled_facts_and_one_ranking_reference (__main__.DesignAuditChecks.test_biography_keeps_the_ruled_facts_and_one_ranking_reference) ... ok
test_built_contrasts_and_home_actions (__main__.DesignAuditChecks.test_built_contrasts_and_home_actions) ... ok
test_caio_preload_guard_rejects_mismatches (__main__.DesignAuditChecks.test_caio_preload_guard_rejects_mismatches) ... ok
test_caio_preloads_match_the_images_the_page_loads (__main__.DesignAuditChecks.test_caio_preloads_match_the_images_the_page_loads) ... ok
test_calculator_captions_sales_and_source_targets_without_javascript (__main__.DesignAuditChecks.test_calculator_captions_sales_and_source_targets_without_javascript) ... ok
test_calculator_figures_do_not_break_inside_numbers (__main__.DesignAuditChecks.test_calculator_figures_do_not_break_inside_numbers) ... ok
test_calculator_notes_use_quiet_type_and_cards_do_not_stretch (__main__.DesignAuditChecks.test_calculator_notes_use_quiet_type_and_cards_do_not_stretch) ... ok
test_calculator_starts_read_only_with_real_results (__main__.DesignAuditChecks.test_calculator_starts_read_only_with_real_results) ... ok
test_calculator_uses_dom_order_in_every_media_context (__main__.DesignAuditChecks.test_calculator_uses_dom_order_in_every_media_context) ... ok
test_check_mode_rejects_internal_codes_only_in_served_html (__main__.DesignAuditChecks.test_check_mode_rejects_internal_codes_only_in_served_html) ... ok
test_check_mode_rejects_stale_assets (__main__.DesignAuditChecks.test_check_mode_rejects_stale_assets) ... ok
test_checklist_answers_and_footer_taglines (__main__.DesignAuditChecks.test_checklist_answers_and_footer_taglines) ... ok
test_comment_tokenizer_preserves_literals_and_line_boundaries (__main__.DesignAuditChecks.test_comment_tokenizer_preserves_literals_and_line_boundaries) ... ok
test_document_floating_blocks_match_the_twins_and_never_touch (__main__.DesignAuditChecks.test_document_floating_blocks_match_the_twins_and_never_touch) ... ok
test_editorial_assets_match_comment_free_served_copies (__main__.DesignAuditChecks.test_editorial_assets_match_comment_free_served_copies) ... ok
test_every_calculator_control_disables_autocomplete (__main__.DesignAuditChecks.test_every_calculator_control_disables_autocomplete) ... ok
test_first_paint_header_has_hero_clearance (__main__.DesignAuditChecks.test_first_paint_header_has_hero_clearance) ... ok
test_float_option_rejects_other_layouts_and_preserves_twin_parity (__main__.DesignAuditChecks.test_float_option_rejects_other_layouts_and_preserves_twin_parity) ... ok
test_float_styles_use_separate_blue_tokens_and_keep_print_surfaces (__main__.DesignAuditChecks.test_float_styles_use_separate_blue_tokens_and_keep_print_surfaces) ... ok
test_footer_keeps_the_complete_legal_name (__main__.DesignAuditChecks.test_footer_keeps_the_complete_legal_name) ... ok
test_heading_keys_exist_only_in_home_hero_h1s (__main__.DesignAuditChecks.test_heading_keys_exist_only_in_home_hero_h1s) ... ok
test_hero_content_is_still_and_visible_without_scripts (__main__.DesignAuditChecks.test_hero_content_is_still_and_visible_without_scripts) ... ok
test_home_and_product_have_distinct_jobs_and_package_cards (__main__.DesignAuditChecks.test_home_and_product_have_distinct_jobs_and_package_cards) ... ok
test_home_checklist_moves_into_faq_without_pdf (__main__.DesignAuditChecks.test_home_checklist_moves_into_faq_without_pdf) ... ok
test_home_icons_share_accents_geometry_and_complete_rest_states (__main__.DesignAuditChecks.test_home_icons_share_accents_geometry_and_complete_rest_states) ... ok
test_initial_results_match_business_examples_and_zero (__main__.DesignAuditChecks.test_initial_results_match_business_examples_and_zero) ... ok
test_logo_sprite_preserves_geometry_and_all_page_references (__main__.DesignAuditChecks.test_logo_sprite_preserves_geometry_and_all_page_references) ... ok
test_method_diagram_chips_wrap_and_caption_ink_has_aa_contrast (__main__.DesignAuditChecks.test_method_diagram_chips_wrap_and_caption_ink_has_aa_contrast) ... ok
test_named_strip_and_ivory_panel_contrast_and_layout_rules (__main__.DesignAuditChecks.test_named_strip_and_ivory_panel_contrast_and_layout_rules) ... ok
test_only_home_and_product_language_pairs_are_indexed (__main__.DesignAuditChecks.test_only_home_and_product_language_pairs_are_indexed) ... ok
test_outcome_controls_and_icon_grid_keep_content_without_scripts (__main__.DesignAuditChecks.test_outcome_controls_and_icon_grid_keep_content_without_scripts) ... ok
test_path_fallback_starts_at_month_twelve_on_both_horizons (__main__.DesignAuditChecks.test_path_fallback_starts_at_month_twelve_on_both_horizons) ... ok
test_phone_company_options_are_circles_with_visually_hidden_tokens (__main__.DesignAuditChecks.test_phone_company_options_are_circles_with_visually_hidden_tokens) ... ok
test_possible_path_contrast_and_readable_labels (__main__.DesignAuditChecks.test_possible_path_contrast_and_readable_labels) ... ok
test_possible_path_desktop_grid_and_phone_order (__main__.DesignAuditChecks.test_possible_path_desktop_grid_and_phone_order) ... ok
test_product_introduction_allowance_stops_at_approved_text (__main__.DesignAuditChecks.test_product_introduction_allowance_stops_at_approved_text) ... ok
test_realistic_heading_contrast_on_both_real_ivory_pages (__main__.DesignAuditChecks.test_realistic_heading_contrast_on_both_real_ivory_pages) ... ok
test_relative_links_resolve_on_every_served_root_and_english_page (__main__.DesignAuditChecks.test_relative_links_resolve_on_every_served_root_and_english_page) ... ok
test_screen_minima_allow_growth_and_keep_sections_unclipped (__main__.DesignAuditChecks.test_screen_minima_allow_growth_and_keep_sections_unclipped) ... ok
test_season_flower_is_only_on_the_header_cta (__main__.DesignAuditChecks.test_season_flower_is_only_on_the_header_cta) ... ok
test_served_pages_do_not_use_the_retired_product_names (__main__.DesignAuditChecks.test_served_pages_do_not_use_the_retired_product_names) ... ok
test_shared_paragraph_styles_and_local_note_contrast (__main__.DesignAuditChecks.test_shared_paragraph_styles_and_local_note_contrast) ... ok
test_skip_link_precedes_header_and_targets_focusable_main (__main__.DesignAuditChecks.test_skip_link_precedes_header_and_targets_focusable_main) ... ok
test_standalone_root_clipping_and_disabled_button_contrast (__main__.DesignAuditChecks.test_standalone_root_clipping_and_disabled_button_contrast) ... ok
test_text_artwork_reservation_is_bounded (__main__.DesignAuditChecks.test_text_artwork_reservation_is_bounded) ... ok

----------------------------------------------------------------------
Ran 50 tests in 32.937s

OK
```

```sh
python3 -c 'import runpy, sys
from unittest.mock import patch
sys.path.insert(0, '"'"'tools'"'"')
import tools.check_page_weight as weight
with patch.object(weight, '"'"'check_pages'"'"', return_value=True):
    runpy.run_path('"'"'tools/check_content_guards.py'"'"', run_name='"'"'__main__'"'"')
'
```

Exit 0.

```text
test_check_mode_fails_on_fixture_placeholder_and_passes_without_it (__main__.ContentGuardChecks.test_check_mode_fails_on_fixture_placeholder_and_passes_without_it) ... ok
test_check_mode_fails_when_an_english_twin_loses_a_number (__main__.ContentGuardChecks.test_check_mode_fails_when_an_english_twin_loses_a_number) ... ok
test_current_pairs_preserve_all_numbers_without_exceptions (__main__.ContentGuardChecks.test_current_pairs_preserve_all_numbers_without_exceptions) ... ok
test_html_guard_checks_text_attributes_entities_and_all_marker_forms (__main__.ContentGuardChecks.test_html_guard_checks_text_attributes_entities_and_all_marker_forms) ... ok
test_numbers_accept_separator_changes_dates_and_link_targets (__main__.ContentGuardChecks.test_numbers_accept_separator_changes_dates_and_link_targets) ... ok
test_numbers_ignore_comment_lines_but_count_dates_and_links (__main__.ContentGuardChecks.test_numbers_ignore_comment_lines_but_count_dates_and_links) ... ok
test_written_numbers_and_unrelated_pairs_cannot_hide_missing_digits (__main__.ContentGuardChecks.test_written_numbers_and_unrelated_pairs_cannot_hide_missing_digits) ... ok

----------------------------------------------------------------------
Ran 7 tests in 48.718s

OK
```

```sh
python3 tools/check_calculator.py
```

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

```sh
python3 tools/check_hero_motion.py
```

Exit 0.

```text
test_hero_art_restored_rim_is_seven_seconds_and_reduced_motion_is_still (__main__.HeroMotionChecks.test_hero_art_restored_rim_is_seven_seconds_and_reduced_motion_is_still) ... ok
test_home_symbol_is_a_quick_subtle_shimmer_and_hidden_when_motion_is_off (__main__.HeroMotionChecks.test_home_symbol_is_a_quick_subtle_shimmer_and_hidden_when_motion_is_off) ... ok
test_light_is_masked_by_visible_surface_edges_without_drawn_traces (__main__.HeroMotionChecks.test_light_is_masked_by_visible_surface_edges_without_drawn_traces) ... ok
test_mark_pictures_keep_png_fallbacks_and_prioritize_only_the_hero (__main__.HeroMotionChecks.test_mark_pictures_keep_png_fallbacks_and_prioritize_only_the_hero) ... ok
test_matrix_geometry_comes_from_source_with_less_than_one_pixel_error (__main__.HeroMotionChecks.test_matrix_geometry_comes_from_source_with_less_than_one_pixel_error) ... ok
test_matrix_masks_glows_without_reduced_motion_light_and_shares_the_ray_lifecycle (__main__.HeroMotionChecks.test_matrix_masks_glows_without_reduced_motion_light_and_shares_the_ray_lifecycle) ... ok
test_ratified_mark_and_home_image_geometry (__main__.HeroMotionChecks.test_ratified_mark_and_home_image_geometry) ... ok
test_rays_restore_depth_and_packets_with_idle_start_and_pausing (__main__.HeroMotionChecks.test_rays_restore_depth_and_packets_with_idle_start_and_pausing) ... ok

----------------------------------------------------------------------
Ran 8 tests in 10.749s

OK
```

```sh
python3 tools/check_scroll_motion.py
```

Exit 0.

```text
ink: #EEE6D2 on #0B0B17 = 15.71:1
ink-2: #CBBE9A on #0B0B17 = 10.58:1
head-1: #EEE6D2 on #0B0B17 = 15.71:1
head-2: #D4C98F on #0B0B17 = 11.68:1
accent-text: #CBBE9A on #0B0B17 = 10.58:1
link: #6B77FF on #0B0B17 = 5.31:1
test_connector_uses_non_degenerate_user_space_gradient (__main__.ScrollMotionChecks.test_connector_uses_non_degenerate_user_space_gradient) ... ok
test_header_hidden_states_stay_screen_only (__main__.ScrollMotionChecks.test_header_hidden_states_stay_screen_only) ... ok
test_home_structure_and_no_script_fallback_in_every_theme (__main__.ScrollMotionChecks.test_home_structure_and_no_script_fallback_in_every_theme) ... ok
test_served_pages_have_no_reveals_tabs_or_tone_overlays (__main__.ScrollMotionChecks.test_served_pages_have_no_reveals_tabs_or_tone_overlays) ... ok
test_static_dark_close_uses_opaque_ground_and_aa_inks (__main__.ScrollMotionChecks.test_static_dark_close_uses_opaque_ground_and_aa_inks) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.376s

OK
```

```sh
python3 tools/check_site_motion.py
```

Exit 0.

```text
test_art_and_functional_sequences_restore_only_requested_motion (__main__.SiteMotionChecks.test_art_and_functional_sequences_restore_only_requested_motion) ... ok
test_no_js_pages_have_visible_results_and_no_reveal_gate (__main__.SiteMotionChecks.test_no_js_pages_have_visible_results_and_no_reveal_gate) ... ok
test_reduced_motion_disables_visible_header_transition (__main__.SiteMotionChecks.test_reduced_motion_disables_visible_header_transition) ... ok
test_removed_motion_has_no_dead_controllers_or_styles (__main__.SiteMotionChecks.test_removed_motion_has_no_dead_controllers_or_styles) ... ok

----------------------------------------------------------------------
Ran 4 tests in 0.087s

OK
```

```sh
python3 tools/check_twin_parity.py
```

Exit 0.

```text
...........
----------------------------------------------------------------------
Ran 11 tests in 0.026s

OK
```

```sh
python3 tools/test_page_weight.py
```

Exit 0.

```text
test_budget_constants (__main__.PageWeightTests.test_budget_constants) ... ok
test_extensionless_and_directory_requests_resolve_like_the_server (__main__.PageWeightTests.test_extensionless_and_directory_requests_resolve_like_the_server) ... ok
test_external_urls_are_listed_once_and_not_counted (__main__.PageWeightTests.test_external_urls_are_listed_once_and_not_counted) ... ok
test_gzip_level_nine_for_all_text_types_and_raw_for_other_files (__main__.PageWeightTests.test_gzip_level_nine_for_all_text_types_and_raw_for_other_files) ... ok
test_missing_and_failed_local_responses_fail (__main__.PageWeightTests.test_missing_and_failed_local_responses_fail) ... ok
test_only_observed_files_count_and_largest_three_are_reported (__main__.PageWeightTests.test_only_observed_files_count_and_largest_three_are_reported) ... ok
test_page_limits_are_inclusive_for_both_devices (__main__.PageWeightTests.test_page_limits_are_inclusive_for_both_devices) ... ok
test_phone_image_limit_is_inclusive_and_desktop_has_no_image_limit (__main__.PageWeightTests.test_phone_image_limit_is_inclusive_and_desktop_has_no_image_limit) ... ok
test_url_deduplication_ignores_fragments_but_retains_queries (__main__.PageWeightTests.test_url_deduplication_ignores_fragments_but_retains_queries) ... ok

----------------------------------------------------------------------
Ran 9 tests in 1.215s

OK
```

```sh
node tools/check_design_audit.mjs
```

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

```sh
node tools/check_scroll_motion.mjs
```

Exit 0.

```text
PASS carousel measures 32 px/s, toggles pause and preserves user pause offscreen
PASS all nine tags select one pressed button and its full explanation
PASS phone panels follow the pressed tile in reading order and sit below its two-column row
PASS the hero rim pauses offscreen and the home header stays available
PASS rays draw after load and idle, cap DPR and debounce resize at every required width
PASS rays cap at 30 fps and cancel frames offscreen, in hidden tabs and under reduced motion
PASS outcome buttons toggle panels and each viewport sequence runs once
PASS home icon strokes draw once on entry and stay complete without motion or observers
PASS served pages have no reveals, tone overlays or inline handlers
9 controller checks passed. Browser rendering is not tested.
```

```sh
node tools/check_hero_matrix.mjs
```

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

```sh
node tools/check_estimate_pdf.mjs --offline
```

Exit 0.

```text
PASS: offline es-MX, 18 months: embedded fonts, one Letter page, balanced title, complete source items, annotation; lowest text y=61.
PASS: offline es-MX, 24 months: embedded fonts, one Letter page, balanced title, complete source items, annotation; lowest text y=61.
PASS: offline en-US, 18 months: embedded fonts, one Letter page, balanced title, complete source items, annotation; lowest text y=61.
PASS: offline en-US, 24 months: embedded fonts, one Letter page, balanced title, complete source items, annotation; lowest text y=61.
```

```sh
node tools/check_request_twin.mjs
```

Exit 0.

```text
PASS form twins retain field constraints, option values, six questions, booking link, noindex and reciprocal switches
PASS es: identical 18 payload keys, page source, validation gates and stubbed successful submission
PASS en: identical 18 payload keys, page source, validation gates and stubbed successful submission
PASS English fallback handles request rejection, HTTP errors, test responses and unavailable local configuration
No network requests were made.
```

```sh
python3 -c 'import build
from unittest.mock import patch
with patch.object(build, '"'"'check_pages'"'"', return_value=True):
    raise SystemExit(build.main(['"'"'--check'"'"']))
'
```

Exit 0.

```text
build.py: note: aviso-de-privacidad.md is a legal notice (`register: legal`): the longer limits apply and nothing in it may be folded
build.py: note: caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 70 words; the most is 50; one sentence in a paragraph has 47 words; the most is 35; the block shows 167 words of running text; the most is 120; the block shows 186 words; the most is 150
build.py: note: en/aviso-de-privacidad.md is a legal notice (`register: legal`): the longer limits apply and nothing in it may be folded
build.py: note: en/caio.md block 03 keeps longer text than the normal limits (`long=allowed`): a paragraph has 59 words; the most is 50; one sentence in a paragraph has 40 words; the most is 35; the block shows 131 words of running text; the most is 120
build.py: note: en/home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 40 words; the most is 35
build.py: note: en/lista-de-verificacion.md block 10 keeps longer text than the normal limits (`long=allowed`): the block shows 170 words; the most is 150
build.py: note: en/quien-esta-detras.md block 02 keeps longer text than the normal limits (`long=allowed`): the block shows 174 words; the most is 150
build.py: note: en/quien-esta-detras.md block 06 keeps longer text than the normal limits (`long=allowed`): a paragraph has 55 words; the most is 50; the first paragraph has 55 words; the most is 50
build.py: note: home.md block 07 keeps longer text than the normal limits (`long=allowed`): one sentence in a paragraph has 47 words; the most is 35
build.py: note: lista-de-verificacion.md block 10 keeps longer text than the normal limits (`long=allowed`): the block shows 177 words; the most is 150
build.py: note: quien-esta-detras.md block 02 keeps longer text than the normal limits (`long=allowed`): the block shows 180 words; the most is 150
build.py: note: quien-esta-detras.md block 06 keeps longer text than the normal limits (`long=allowed`): a paragraph has 55 words; the most is 50; one sentence in a paragraph has 55 words; the most is 35; the first paragraph has 55 words; the most is 50
build.py: note: the season `christmas` shows until 2027-01-06 (content/_site.txt)
build.py --check: 142 blocks in 15 page(s) pass the readability rules; reading measure about 63 characters a line; site ground: mix; art: on.
build.py --check: every built page matches its content file.
```


## Source search receipts

These commands inspected local source files.
Exit 1 for the final English-content search means no old Spanish-form destination remains there.

```sh
rg --files -g 'AGENTS.md' -g 'build.py' -g '*solicitud*' -g '*request*' -g 'tools/*' -g '*home.md' -g '*.css'
```

Exit 0. Found the form, build, home sources, shared styles, and tools. No AGENTS.md appeared.

```sh
rg -n 'capability-icon|outcome-icon|process-|recorrido|float-accent|checklist|solicitud|STANDALONE|check_' src tools build.py content/en 404.html --glob '!*.json' --glob '!*.diff'
```

Exit 0. Located the icon, float, and standalone checks. The tool display truncated the long output.

```sh
rg -n 'capability|outcome|phase|float|solicitud|standalone' build.py
```

Exit 0. Located renderers, float validation, anchors, and standalone targets.

```sh
rg -n 'capability|outcome|IntersectionObserver|tag-selected' src/site.js
```

Exit 0. Located capability and outcome controllers.

```sh
rg -n 'solicitud|STANDALONE|float|Chief AI Officer' tools/check*.py tools/*.mjs content/en/*.md 404.html
```

Exit 0. Located the form links, float assertions, and selected sentence.

```sh
rg -n 'solicitud' tools/*.py tools/*.mjs
```

Exit 0. Found the three standalone-page lists in the design check.

```sh
rg -n '^def .*lang|^def .*nav|lang-on|def flag' build.py
```

Exit 0. Located inline language-switch rendering. There is no standalone language_nav helper.

```sh
rg -n 'returned-hours|process-step|record-write|capability-select|outcome-play|outcome-icon|line_icon|home-phases' tools/check* build.py
```

Exit 0. Located artwork and motion assertions.

```sh
rg -n 'phase|home-phases|float' tools/check_scroll_motion.py tools/check_design_audit.mjs
```

Exit 0. Found existing phase structure checks.

```sh
rg -n 'offline|CHROME|check_pages|subprocess' tools/check*.py
```

Exit 0. Identified browser-only tools and the browser accounting helper.

```sh
rg -n -C 2 'home-phases' src/site.css
```

Exit 0. Found the narrow-screen vertical connector rules. The added boxes now use that connector.

```sh
rg -n 'solicitud' content/en --glob '*.md'
```

Exit 1. No matches. English content now links to request.

```sh
rg --files tools -g '*.py' -g '*.mjs'
```

Exit 0. Enumerated every check and generation tool.

## Git and environment receipts

```sh
pwd && git status --short && rg --files -g 'AGENTS.md' -g 'build.py' -g '*solicitud*' -g '*request*' -g 'tools/*' -g 'content/*home*' -g 'content/en/*' -g '*style*' -g '*.css'
```

Exit 128. Git could not read its global configuration. The search after it did not run.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short
```

Exit 128. The referenced worktree metadata is outside the permitted directory.
No Git write command ran.

The first system-Python calls printed shim cache errors.
They still completed the baseline hash capture and text inspection.
Later commands used the Homebrew binaries.
The first heredoc attempts failed before Python ran.
They wrote no file.
One translation helper attempt failed because `build.language_nav` does not exist.
It wrote no English page.
The corrected helper used the existing flag drawings and completed the English page.

## Final focused checks

```sh
PATH=/opt/homebrew/bin:$PATH node tools/check_request_twin.mjs
```

Exit 0 after the final helper change and additional no-request-before-consent assertions.
Both forms passed all 18-key, validation, and stubbed submission checks.
All English request-failure, HTTP-error, test-response, and local-configuration failure cases showed the email fallback.
No network request ran.

```sh
PATH=/opt/homebrew/bin:$PATH python3 .run-tmp/verify_round12.py
```

Exit 0. All baseline files remain.
The prior report, prior diff, English Conditions, and Spanish role sources retain their hashes.
Home copy matches its baseline after reversing only the authorized float and English form-link edits.
Both English removals pass.
Both Spanish explanations remain.
The English form does not contain the endpoint literal.
The temporary audit source follows.

```python
from pathlib import Path
import hashlib, json, re

baseline = json.loads(Path('.run-tmp/round12-baseline.json').read_text())
digest = lambda source: hashlib.sha256(source.encode()).hexdigest()
assert all(Path(path).is_file() for path in baseline)
for path in ('tools/re-twin-round11-report.md', 'tools/re-twin-round11.diff', 'content/en/conditions.md'):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == baseline[path], path
for path in ('content/home.md', 'content/en/home.md'):
    text = Path(path).read_text().replace('id=recorrido · layout=stack · float', 'id=recorrido · layout=stack')
    if '/en/' in path:
        text = text.replace('Six short questions. :: request', 'Six short questions. :: ../solicitud')
    assert digest(text) == baseline[path], path
sentence = 'In English, this role is called Chief AI Officer, working on a fractional basis.'
for path in ('content/en/caio.md', 'content/en/explicacion-consultoria.md'):
    assert sentence not in Path(path).read_text()
for path in ('content/caio.md', 'content/explicacion-consultoria.md'):
    assert 'Chief AI Officer' in Path(path).read_text()
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == baseline[path]
es = Path('solicitud.html').read_text()
en = Path('en/request.html').read_text()
cfg = json.loads(re.search(r'<script type="application/json" id="cfg">(.*?)</script>', es, re.S)[1])
assert cfg['endpoint'] not in en
assert 'function requestEndpoint()' in en
assert "requestEndpoint().then" in en
print('PASS baseline files remain; prior report, prior diff, English Conditions, and Spanish role sources stay unchanged.')
print('PASS home copy matches its baseline after reversing only the authorized float and English form-link edits.')
print('PASS both English removals, both retained Spanish explanations, and endpoint reference without literal duplication.')
```

## Final file inventory

```sh
PATH=/opt/homebrew/bin:$PATH python3 -c 'from pathlib import Path
import hashlib,json
baseline=json.loads(Path('\''.run-tmp/round12-baseline.json'\'').read_text())
expected=json.loads(Path('\''.run-tmp/final-files.json'\'').read_text())
now={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('\''.'\'').rglob('\''*'\'') if p.is_file() and '\''.run-tmp'\'' not in p.parts and '\''.git'\'' not in p.parts and '\''__pycache__'\'' not in p.parts}
changed={p for p in baseline if p in now and baseline[p]!=now[p]}
added=set(now)-set(baseline)
deleted=set(baseline)-set(now)
assert not deleted
assert changed==set(expected['\''changed'\''])
assert added==set(expected['\''added'\''])|{'\''tools/home-icons-request-round12-report.md'\'','\''tools/home-icons-request-round12-receipts.md'\''}
print('\''PASS final inventory: '\''+str(len(changed))+'\'' changed files; '\''+str(len(added))+'\'' added files; 0 deleted files.'\'')
'
```

Exit 0.

```text
PASS final inventory: 30 changed files; 4 added files; 0 deleted files.
```

The inventory compared every initial file hash.
It excluded temporary audit files and Python caches.
The run removed only its own new temporary audit files after it wrote these receipts.

## Static size receipt

```sh
PATH=/opt/homebrew/bin:$PATH python3 -c 'from pathlib import Path
import gzip,re
for name in ('\''index.html'\'','\''en/index.html'\'','\''en/request.html'\'','\''assets/site.css'\'','\''assets/site.js'\''):
 data=Path(name).read_bytes()
 print(name+'\'': '\''+str(len(data))+'\'' raw bytes; '\''+str(len(gzip.compress(data,compresslevel=9)))+'\'' gzip bytes'\'')
source=Path('\''index.html'\'').read_text()
icons='\'''\''.join(re.findall(r'\''<svg class="(?:capability-icon|demo outcome-icon[^"]*|phase-icon)".*?</svg>'\'',source,re.S)).encode()
print('\''15 home icons: '\''+str(len(icons))+'\'' raw bytes; '\''+str(len(gzip.compress(icons,compresslevel=9)))+'\'' gzip bytes'\'')
'
```

Exit 0.

```text
index.html: 54319 raw bytes; 7792 gzip bytes
en/index.html: 53958 raw bytes; 7596 gzip bytes
en/request.html: 43823 raw bytes; 11742 gzip bytes
assets/site.css: 82777 raw bytes; 17094 gzip bytes
assets/site.js: 66950 raw bytes; 18694 gzip bytes
15 home icons: 6371 raw bytes; 1133 gzip bytes
```

This is a file-size measurement.
It is not a browser transfer result.
