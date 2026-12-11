# Home icons: Lucide lines and one entry animation

The change replaces all 15 home icons on both languages.
The pages use the supplied Lucide 0.460.0 geometry.
Each SVG uses a 24-unit viewBox and a 1.5-unit stroke.
Each shape has `pathLength="1"`.
The privacy filter keeps its supplied polygon.

| Location | Home item | Lucide name |
| --- | --- | --- |
| Tile | Evidence / Evidencia | file-search |
| Tile | Records / Registros y artefactos | files |
| Tile | Privacy filters / Filtros de privacidad | filter |
| Tile | Open models / Modelos abiertos | box |
| Tile | Session hygiene / Higiene de sesiones | square-terminal |
| Tile | Private context / Contexto privado | folder-lock |
| Tile | Governance / Gobernanza | network |
| Tile | AI speed / Velocidad de IA | zap |
| Tile | Judgment / Criterio y autenticidad | scale |
| Outcome, personas, b-time | Recover time / Recupera tiempo | timer-reset |
| Outcome, personas, b-flow | Working / Funcionando | workflow |
| Outcome, personas, b-log | In your name / A tu nombre | badge-check |
| Process, recorrido | Blueprint / Anteproyecto | drafting-compass |
| Process, recorrido | Build / Construcción | hammer |
| Process, recorrido | Production / En producción | circle-check |

All lines use `var(--icon-gold)`.
All icons keep the two metal drop shadows.
Both light and dark grounds resolve gold to `#B79A56`.
Both grounds resolve tint to `#D8C58D` and shade to `#75602F`.
The icons have no fill layer or blue detail.

The section observer adds `icons-ready` before it observes a section.
It adds `icons-enter` on the first viewport entry.
It then stops observing that section.
The draw takes 700 ms.
It uses `cubic-bezier(0.23, 1, 0.32, 1)`.
The dash pattern is `1 1`.
The dash offset changes from 1 to 0.
Opacity reaches 1 during the first 10 percent.
The animation keeps opacity at 0 during each icon's delay.
Desktop delays advance by 50 ms.
Phone delays advance by 35 ms.
The last tile starts at 400 ms on desktop and 280 ms on phone.
Tile delay selectors use `data-tag`.
The inserted phone explanation row cannot change their order.

Reduced motion uses a 200 ms opacity fade.
It does not animate dash offset.
Icons remain complete without JavaScript.
Screen-only animation rules do not affect print.
Print now includes the process icons.
Tiles keep their 48 px desktop and 40 px phone icons.
Process icons stay at 34 px inside the 66 px screen boxes.
Outcome SVG boxes keep the previous 8:5 size ratio.
Their Lucide geometry keeps its square proportions inside those boxes.

The change removes the old icon fill, blue accent, ink and cut rules.
It removes the non-scaling stroke rule for these icons.
It removes `icon-sweep`, `icon-stamp`, and `capability-select`.
It removes the fan, drip, lift, blink, close, light, flicker, tip, tick and confirm motions.
It removes the old outcome demo artwork and its unused motion rules.
Those rules used `hours-return`, `process-run`, `approval-arrive`, and `record-write`.
It removes the unused outcome animation observer.
It removes the tile motion class and its 580 ms cleanup timer.
It removes the tile and outcome hover lifts.
Tile colours, warm washes, selection and shadows remain.
The historical round 13 preview file remains unchanged.

| File | Change |
| --- | --- |
| `build.py` | Stores the 15 supplied Lucide drawings. Emits the new SVG wrapper. Normalizes every shape length. Updates the outcome count guard for the removed demo class. |
| `src/site.css` | Adds draw and fade rules. Adds group delays. Keeps icon sizes and gold shadows. Removes old artwork styles and icon interaction motions. Includes process icons in print. |
| `src/site.js` | Uses one section observer for draws and reduced-motion fades. Removes the old outcome observer and selection motion timer. |
| `assets/site.css` | Rebuilds the served styles from the source. |
| `assets/site.js` | Rebuilds the served script from the source. |
| `assets/vendor/lucide-LICENSE.txt` | Adds the exact supplied ISC licence text. |
| `index.html` | Rebuilds the 15 Spanish home icons. |
| `en/index.html` | Rebuilds the 15 English home icons. |
| `preview/light/index.html` | Rebuilds the Spanish light preview icons. |
| `preview/light/en/index.html` | Rebuilds the English light preview icons. |
| `preview/dark/index.html` | Rebuilds the Spanish dark preview icons. |
| `preview/dark/en/index.html` | Rebuilds the English dark preview icons. |
| `preview/mix/index.html` | Rebuilds the Spanish mixed-ground preview icons. |
| `preview/mix/en/index.html` | Rebuilds the English mixed-ground preview icons. |
| `tools/check_design_audit.py` | Replaces obsolete artwork assertions with exact geometry hashes and the new motion, colour, size and print contracts. |
| `tools/check_site_motion.py` | Replaces the old animation whitelist with the new draw and fade names. Updates the reduced-motion contract. |
| `tools/check_scroll_motion.mjs` | Checks stationary selection, the removed timer, one icon observer and reduced-motion entry. |
| `tools/home-icons-round14-report.md` | Records the implementation and the icon map. |
| `tools/home-icons-round14-receipts.md` | Records exact check commands and results. |

The following checks changed:

- `build.check_home_html`: keeps the count of three outcome icons with the new class.
- `DesignAuditChecks.test_home_icons_share_accents_geometry_and_complete_rest_states`: replaces its obsolete contract with three checks.
- `DesignAuditChecks.test_home_icons_use_exact_lucide_geometry_and_complete_rest_states`: checks all 15 exact drawings and both twins on every ground.
- `DesignAuditChecks.test_home_icons_draw_once_with_fade_and_no_hover_motion`: checks draw properties, fade properties, delay bounds and stationary interaction.
- `DesignAuditChecks.test_home_icon_sizes_and_gold_tokens_preserve_round13_surfaces`: checks sizes, inherited dark-ground metal values, warm washes and print.
- `DesignAuditChecks.test_outcome_controls_and_icon_grid_keep_content_without_scripts`: checks the required 1.5 stroke width.
- `SiteMotionChecks.test_art_and_functional_sequences_restore_only_requested_motion`: checks the exact remaining animation set and the reduced-motion fade.
- The controller check `all nine tags select one pressed button and its full explanation`: checks that selection does not add a motion class or timer.
- The controller check `rays draw after load and idle, cap DPR and debounce resize at every required width`: removes the expected 580 ms icon timer from its timer count.
- The controller check `outcome buttons toggle panels without a second icon motion controller`: replaces the retired outcome sequence check.
- The controller check `home icons draw or fade once on entry and stay complete without observers`: checks both motion preferences.

The offline checks verify the new icon contracts.
The receipt file records browser-dependent failures and skips separately.
The sandbox blocks the local server required by browser checks.
It reports `listen EPERM: operation not permitted 127.0.0.1`.
Actual phone and desktop transfer totals remain unverified.
Rendered motion, visual appearance and print layout remain unverified in a browser.
No budget limit or production assertion was reduced.

The source content and request page did not change.
The build retained the floating process panel and the phone process boxes.
No tracked file was deleted, renamed or moved.
No external service was contacted.
No commit, push, deployment or publication command ran.
The runner must create the commit.
