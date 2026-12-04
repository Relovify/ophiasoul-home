# Calculator review fixes

The requested implementation is ready for review in the current worktree.
All 31 review items are done.
The seven required checks pass.
The site-motion check retains its two baseline failures.
The runner must create the commit.

## Files

| File | Change |
| --- | --- |
| `content/caio.md` | Use the requested Spanish calculator labels. |
| `content/en/caio.md` | Use the requested English labels. State the checklist language once. Remove the product name from its definition sentence. |
| `content/data/calculator-es-MX.json` | Translate source annotations. Mark English titles. Complete the circle details. Round the revenue-band labels. Clarify the exposure assumption and chart labels. |
| `content/data/calculator-en-US.json` | Complete the circle details. Clarify the exposure assumption and chart labels. |
| `build.py` | Generate controls before results. Add the two-column wrapper. Add typed fields, model notices, gross-value notes, the score table, an empty state, and one status region. Generate an HTML chart marker and grouped formula operators. |
| `assets/site.css` | Set the plot height to 220 px. Bound sticky results to the wrapper. Set touch targets to 44 px. Style the meter, cards, circles, controls, summary, and calculator numerals. |
| `assets/site.js` | Validate typed values. Synchronize fields and sliders. Use common slider bounds. Delay announcements by 500 ms. Preserve touch selection. Hide the empty chart. Observe results and calculator visibility separately. Move focused controls above the summary. |
| `tools/check_calculator.py` | Update label and structure checks. Check typed fields, localized notes, DOM order, score rows, and the single status region. Retain independent totals and curve checks. Run the behavior checks. |
| `tools/check_design_audit.py` | Check plot height, sticky containment, touch-target sizes, conditional padding, meter rules, and the single live region. |
| `tools/check_design_audit.mjs` | Update the offline DOM model. Check typed drafts, common bounds, delayed status, touch selection, summary visibility, and focus clearance. |
| `caio.html` | Rebuild the Spanish calculator page. |
| `en/caio.html` | Rebuild the English calculator page. |
| `preview/light/caio.html` | Rebuild the Spanish light preview. |
| `preview/light/en/caio.html` | Rebuild the English light preview. |
| `preview/dark/caio.html` | Rebuild the Spanish dark preview. |
| `preview/dark/en/caio.html` | Rebuild the English dark preview. |
| `preview/mix/caio.html` | Rebuild the Spanish mixed preview. |
| `preview/mix/en/caio.html` | Rebuild the English mixed preview. |
| `calculator-round-1-report.md` | Record changes, item status, test receipts, and limits. |

The full build emits 42 files.
I did not edit other content sources.
The build checks confirm that all generated pages match their sources.
Git metadata access failed, so I could not confirm the changed-file list with Git.

## Review items

| ID | Status | Reason |
| --- | --- | --- |
| CF-02 | done | Panels, annual figures, method text, hidden results, chart descriptions, and the phone summary use month-12 wording. |
| CF-36 | done | Annual figure labels use a comma before the currency. |
| CF-11 | done | People labels identify full-time equivalents. Cost labels name loaded cost. Notes explain 0.5. |
| CF-17 | done | Cards, totals, and the method use the same ceiling term. Both formula versions show the 7% and 14% rates. Chart levels use separate label and value elements. |
| CF-19 | done | Spanish annotations are translated. English source titles have language markup. |
| CF-25 | done | Each calculator identifies its market and currency. Each notice explains the language-switch reset. Hours still come from data. |
| CF-27 | done | Both result panels show the requested gross-value statement. |
| CF-26 | done | Notes list all seven scores and the existing exposure source. Notes state the model assumption. |
| CF-44 | done | Both languages state that frontline staff remain outside the calculation. |
| CF-47 | done | Visible costs use whole dollars. Untouched costs retain their exact data values for calculation. |
| CF-50 | done | The checklist introduction states the resource language once. |
| CF-51 | done | The English delivery sentence no longer repeats the product name. |
| CF-09 | done | One unconditional rule sets the plot height to 220 px. The HTML marker has fixed dimensions. SVG strokes retain their non-scaling rules. |
| CF-13 | done | Touch pointer leave preserves the last selection. Mouse and keyboard checks pass. |
| CF-23 | done | Horizon controls and the summary link have 44 px minimum heights. Horizon text is 14 px. The money and monthly unit stay together. |
| CF-43 | done | Formula operators stay with their following operands in non-breaking groups. |
| CF-14 | done | DOM order is picker, departments, results, chart, notes. |
| CF-10 | done | The desktop wrapper contains the sticky results. Chart and notes follow at full width. Notes use a 66-character reading width. |
| CF-16 | done | The phone summary requires visible calculator content and hidden results. Padding follows bar visibility. Focus checks verify clearance. |
| CF-30 | done | The calculator has no outer border or fill. |
| CF-31 | done | Cards use 16 px padding. Cards below 400 px use 12 px. |
| CF-29 | done | People buttons use teal outlines. Slider handles use lighter fills. Selected sizes and the realistic panel use solid teal. |
| CF-12 | done | Labelled number fields synchronize both ways. Invalid drafts preserve totals. People fields accept half steps. Cost fields accept whole-dollar edits. Sliders retain their cost increments. |
| CF-38 | done | Every sample uses common people bounds and common cost bounds across departments. |
| CF-15 | done | Only the status region is live. It updates 500 ms after the last change. Visual changes remain immediate. Unchanged text is not rewritten. |
| CF-54 | done | Icons beside equivalent text are hidden from assistive technology. Icon paths remain unchanged. |
| CF-39 | done | Zero staff or excluded departments show the requested instruction and hide the chart. |
| CF-08 | done | The meter remains a meter. All five requested browser pseudo-elements have styles. |
| CF-34 | done | All circles show people and revenue details. Unknown bounds use an em dash. Spanish revenue labels use 1,900 million. Small screens show one row. |
| CF-35 | done | Circle tokens have a 12 px minimum and can wrap. |
| CF-45 | done | Calculator numbers use Albert Sans with tabular numerals. |

## Final check receipts

| Exact command | Result |
| --- | --- |
| `python3 -B build.py` | Exit 0. The build emitted 42 files. All four build runs passed. |
| `python3 -B build.py --check` | Exit 0. Both runs passed. The check accepted 90 blocks in 10 pages. Every built page matches its source. |
| `python3 -B build.py --check --require-final` | Exit 0. Both runs passed. Both calculator datasets remain final. |
| `python3 -B tools/check_calculator.py` | Exit 0. Both final runs passed. The check covers eight generated calculators, exact sample totals, curve endpoints, labels, notes, controls, and 26 behavior checks. |
| `node tools/check_design_audit.mjs` | Exit 0. All 26 final behavior checks passed. |
| `python3 -B tools/check_design_audit.py` | Exit 0. Both runs passed all 15 tests. |
| `python3 -B tools/check_scroll_motion.py` | Exit 0. Both runs passed all seven tests. The model checked 34,556 scroll samples. |
| `python3 -B tools/check_hero_motion.py` | Exit 0. Both runs passed all five tests. |
| `python3 -B tools/check_site_motion.py` | Exit 1 before changes. Three tests passed and two failed. Both later runs had the same result. |

The two site-motion failures are unchanged:

- `test_no_js_pages_have_visible_results_and_no_reveal_gate`: the old assertion expects eight count-animation elements; it finds zero.
- `test_reveal_gate_reduced_motion_and_print`: the old assertion expects the removed count-animation print listener.

Earlier runs of `python3 -B tools/check_calculator.py` found four obsolete assertions during test updates.
They covered source-list language attributes, the position of the starting-figures note, an escaped icon regex, and hidden range-bound precision.
The later runs pass.
The first two runs of `node tools/check_design_audit.mjs` found the cost minimum rounding from 18.75 to 20.
The control now preserves an exact boundary value.
All later runs pass.

The platform launcher reported denied cache writes during Python and Git commands.
Python continued and returned the exit codes above.

The final calculator totals remain:

| Model | Micro | Small | Mid | Enterprise |
| --- | --- | --- | --- | --- |
| EN: hours/month, USD/month | 60 / 2,429 | 142 / 5,718 | 679 / 31,925 | 21,910 / 1,286,024 |
| ES: hours/month, MXN/month | 75 / 9,624 | 150 / 28,675 | 1,203 / 204,135 | 9,843 / 2,014,641 |

## Inspection receipts

These read-only searches located the implementation and existing checks.
Each search returned matching files or lines.

```sh
rg --files -g 'AGENTS.md' -g '*caio*' -g '*calculator*' -g '*design_audit*' -g 'build.py' -g 'site.css' -g 'site.js' -g '*motion*'
rg -n 'calculator|calc-|dash-|path-|automationScore' build.py
rg -n 'calc|dash-|path-|share-track|lever|size-' assets/site.css
rg -n 'path-plot|calc-summary|department-card|slider::|people-step|company-token|calc.dash|method-' assets/site.css
rg -n 'realistic|slider-thumb|font-data' assets/site.css
rg -n 'assets/site|hash|mtime|write_text' build.py
```

`pwd` returned the current worktree path.
`git status --short` failed because global Git configuration access was denied.
`GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git diff --stat` failed because worktree metadata was inaccessible.
No Git write command ran.

## Limits and remaining work

The runner must create the commit.
The run rules prohibit Git write commands.
Browser rendering and native browser control behavior remain untested.
The checks use static analysis and an offline DOM adapter.
A browser review can detect clipping, native input differences, or focus movement that the adapter does not model.
No file needs deletion or renaming.
No outside service was contacted.
