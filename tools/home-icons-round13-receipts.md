# Home icons, round 13: check receipts

Commands ran in the current worktree.
The check runner set `TMPDIR` to `.job-tmp` inside this worktree.
It set `PYTHONDONTWRITEBYTECODE=1` for its child checks.
No check used an outside service.
The system Python wrapper printed cache and file-event warnings.
Those warnings did not stop the successful checks below.

## Build

| Exact command | Result |
| --- | --- |
| `python3 build.py` | Exit 0. build.py: wrote 67 file(s); site ground: mix; art: on. Run log: `build.log`. |
| `python3 build.py` | Exit 0. build.py: wrote 67 file(s); site ground: mix; art: on. Run log: `build-2.log`. |

## Tool checks

| Exact command | Result |
| --- | --- |
| `python3 build.py --check` | Exit 1. Browser budget check could not bind its local server. It reported `listen EPERM: operation not permitted 127.0.0.1`. |
| `python3 tools/check_calculator.py` | Exit 0. Calculator totals, eight built calculators, and offline behavior checks passed. |
| `python3 tools/check_content_guards.py` | Exit 1. Six tests passed. One test stopped at the blocked browser budget check. It produced two assertion failures. |
| `python3 tools/check_design_audit.py` | Exit 1. 49 of 50 tests passed. The remaining test stopped at the blocked browser budget check. The icon test passed. |
| `python3 tools/check_hero_motion.py` | Exit 0. All 8 tests passed. |
| `python3 tools/check_scroll_motion.py` | Exit 0. All 5 tests passed. |
| `python3 tools/check_site_motion.py` | Exit 0. All 4 tests passed. |
| `python3 tools/check_twin_parity.py` | Exit 0. All 11 tests passed. |
| `python3 tools/test_page_weight.py` | Exit 0. All 9 tests passed. |
| `node tools/check_design_audit.mjs` | Exit 0. All 28 behavior checks passed. |
| `node tools/check_scroll_motion.mjs` | First run: exit 1. Its resize test expected one timer. The new selection cleanup added a second timer. The revised test requires exactly one 150 ms resize timer and one 580 ms selection timer. Final run: exit 0. All 9 controller checks passed. |
| `node tools/check_request_twin.mjs` | Exit 0. Request contract, validation, consent, and stubbed send paths passed. No network request ran. |
| `node tools/check_hero_matrix.mjs` | Exit 0. Source and built wire motion checks passed at phone, tablet, and desktop sizes. |

The final `node tools/check_scroll_motion.mjs` run used the revised assertion.
It passed after the served script was rebuilt.

The focused final check ran this exact command:

```text
python3 tools/check_design_audit.py DesignAuditChecks.test_home_icons_share_accents_geometry_and_complete_rest_states DesignAuditChecks.test_outcome_controls_and_icon_grid_keep_content_without_scripts DesignAuditChecks.test_editorial_assets_match_comment_free_served_copies
```

Result: exit 0.
All three tests passed.
They checked all eight home pages, complete resting states, ground tokens, mobile process boxes, finite motions, and served asset parity.

The final full check ran this exact command:

```sh
TMPDIR="$PWD/.job-tmp" python3 build.py --check > .job-tmp/build-check-final.log 2>&1
```

Result: exit 1.
The browser budget check again reported `listen EPERM: operation not permitted 127.0.0.1`.
No browser measurement ran.
Phone 500 KB and desktop 1,000 KB transfer compliance remain unverified.
No assertion was bypassed to report a pass.

## Artifact and scope checks

| Exact command | Result |
| --- | --- |
| `python3 .job-tmp/baseline.py` | Exit 0. Recorded 212 baseline file hashes and the original compressed home and CSS sizes. |
| `python3 .job-tmp/make-preview.py` | Exit 0 on both runs. Generated all 15 icons on each ground from the actual build functions. |
| `python3 .job-tmp/inspect.py` | Exit 0 on both runs. Found no missing baseline file. Printed local asset sizes and changed paths. |
| `python3 .job-tmp/finish.py` | Exit 0. Required exactly the 16 permitted baseline file changes. Confirmed unchanged content sources and request pages. Parsed 90 preview-home SVGs as XML. Required identical icons across both languages and all three grounds. Counted 30 icons in the comparison sheet. Found no external resource link in that sheet. |

Compressed sizes use Python gzip level 9.
These are file sizes, not browser transfer measurements.

| File | Before, bytes | After, bytes | Increase, bytes |
| --- | ---: | ---: | ---: |
| `index.html` | 7,792 | 8,011 | 219 |
| `en/index.html` | 7,596 | 7,813 | 217 |
| `assets/site.css` | 17,094 | 17,754 | 660 |

The generated script is 18,733 compressed bytes.
No font, image, or other external asset was added.

The temporary `.job-tmp` helper files and raw logs were removed after this report was written.
Their check results remain in this file.

## Search and environment receipts

These commands inspected the source and available checks.
They did not change a file.

| Exact command | Result |
| --- | --- |
| `git status --short` | Failed. The sandbox denied the global Git configuration read. No Git write command ran. |
| `TMPDIR="$PWD/.job-tmp" GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 git status --short` | Failed. Git could not read the worktree metadata outside this directory. |
| `python3 --version` | Python 3.9.6. The system wrapper also printed cache warnings. |
| `node --version` | v26.7.0. |
| `rg --files -g 'AGENTS.md' -g '*home*' -g '*motion*' -g 'build.py' -g 'check*.py' -g '*.css' -g '*.html' -g '*.svg' -g '*.json' -g '*.md' \| head -160` | Listed the source, built home twins, preview grounds, and check files. |
| `rg -n 'icon\|capability\|personas\|recorrido\|phase' content/home.md content/en/home.md src/site.css tools/check_design_audit.py tools/check_site_motion.py tools/check_scroll_motion.py build.py` | Found the existing icon generator, styles, content directives, and assertions. |
| `rg --files tools` | Listed all tool files. Used this list to identify the offline checks. |
| `rg -n 'check_\|--check\|add_argument\|subprocess\|print\|@media print' build.py tools/check*.py tools/*.mjs src/site.css` | Found check entry points, browser dependencies, and print rules. The tool output was truncated. Targeted reads followed. |
| `rg --files -g '*playwright*' -g '*puppeteer*' -g 'package*' -g '*chrom*'` | No matching file in the worktree. |
| `rg -n 'tag-selected\|icons-enter\|outcome-play' src/site.js` | Found selection, icon-entry, and outcome motion hooks. |

Browser-only tools did not run separately.
The required full build check already reported the local-server restriction.
No permission expansion was requested.
