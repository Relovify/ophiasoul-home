# Home icon check receipts: round 14

These checks ran without external service calls.
The page-weight tool tried only its required local loopback server.
The sandbox denied that server.
Python also printed system-tool cache warnings.
The exit codes below record the actual command results.

## Build and check commands

```sh
python3 build.py
```

Exit 0. The build wrote 67 files.
The build also ran its JavaScript syntax checks.
The baseline comparison below identifies the files whose bytes changed.

```sh
python3 build.py --check
```

Exit 1 in the first run. The scan found a temporary internal-code fixture from a concurrent guard test. A separate clean rerun follows below.

```sh
python3 tools/check_page_weight.py
```

Exit 1. Browser accounting could not start its local server. Result: page-weight: listen EPERM: operation not permitted 127.0.0.1. No phone or desktop transfer total was measured.

```sh
python3 tools/check_design_audit.py
```

Exit 1 on the first run. It ran 52 tests. It reported 2 failures. One failure reached the unavailable browser accounting boundary. The other came from a new icon assertion that also matched the calculator's dashed line. The corrected icon check passes in the isolated run below.

```sh
python3 tools/check_scroll_motion.py
```

Exit 0. All 5 tests passed.

```sh
python3 tools/check_site_motion.py
```

Exit 0. All 4 tests passed.

```sh
python3 tools/check_twin_parity.py
```

Exit 0. All 11 tests passed.

```sh
python3 tools/check_content_guards.py
```

Exit 1 on the first run. Six tests passed. The browser-dependent test produced two assertion failures when it expected the unavailable full build check to pass. That run overlapped temporary fixtures from the design audit.

```sh
python3 tools/check_hero_motion.py
```

Exit 0. All 8 tests passed.

```sh
python3 tools/test_page_weight.py
```

Exit 0. All 9 accounting unit tests passed. These tests do not measure a rendered page.

```sh
python3 tools/check_calculator.py
```

Exit 0. Both currencies, four samples and eight generated calculators passed. The nested JavaScript run passed 28 behavior checks.

```sh
node tools/check_design_audit.mjs
```

Exit 0. All 28 behavior checks passed.

```sh
node tools/check_scroll_motion.mjs
```

Exit 0. All 9 controller checks passed.

```sh
node tools/check_hero_matrix.mjs
```

Exit 0. Source and built wire-motion checks passed. The maximum printed geometry error was 0.19001846264150615 px.

```sh
node tools/check_estimate_pdf.mjs --offline
```

Exit 0. All 4 language and horizon combinations passed. Each PDF had one Letter page. The lowest text position was 61.

## Corrected icon check

```sh
python3 tools/check_design_audit.py DesignAuditChecks.test_home_icons_use_exact_lucide_geometry_and_complete_rest_states DesignAuditChecks.test_home_icons_draw_once_with_fade_and_no_hover_motion DesignAuditChecks.test_home_icon_sizes_and_gold_tokens_preserve_round13_surfaces DesignAuditChecks.test_outcome_controls_and_icon_grid_keep_content_without_scripts
```

The first run exited 1.
Three tests passed.
One new assertion also matched the unrelated calculator rule `.path-realistic-line`.
The assertion now scopes dash rules to the icon readiness selector.
The complete isolated audit below includes the corrected test.

## Sequential offline isolation

The following commands keep the original assertions.
They raise `SkipTest` only when a test reaches browser page accounting.
They do not replace browser accounting with a passing result.
They do not prove page-weight compliance.
No repository check uses this adapter in production.

```sh
python3 -c 'import sys, unittest; from unittest.mock import patch; sys.path.insert(0, "tools"); import check_design_audit as checks; suite = unittest.defaultTestLoader.loadTestsFromModule(checks); browser = unittest.SkipTest("Browser accounting requires loopback listen; sandbox denies it."); runner = unittest.TextTestRunner(verbosity=2); guard = patch.object(checks.build, "check_pages", side_effect=browser); guard.start(); result = runner.run(suite); guard.stop(); sys.exit(not result.wasSuccessful())'
```

Exit 0. Result: `Ran 52 tests` and `OK (skipped=2)`.
Fifty tests passed.
The skipped methods were `test_check_mode_rejects_internal_codes_only_in_served_html` and `test_check_mode_rejects_stale_assets`.
All new icon tests passed.

```sh
python3 -c 'import sys, unittest; from unittest.mock import patch; sys.path.insert(0, "tools"); import check_content_guards as checks; suite = unittest.defaultTestLoader.loadTestsFromModule(checks); browser = unittest.SkipTest("Browser accounting requires loopback listen; sandbox denies it."); runner = unittest.TextTestRunner(verbosity=2); guard = patch.object(checks.build, "check_pages", side_effect=browser); guard.start(); result = runner.run(suite); guard.stop(); sys.exit(not result.wasSuccessful())'
```

Exit 0. Result: `Ran 7 tests` and `OK (skipped=2)`.
Six tests passed.
The placeholder fixture method recorded two skips at browser-dependent clean-build expectations.

```sh
python3 -c 'from pathlib import Path; import build; expected = build.planned_assets(); stale = [str(p) for p, text in expected.items() if p.read_text() != text]; print("Stale generated assets:", stale); assert not stale; homes = [Path(prefix) / lang / "index.html" for prefix in (".", "preview/light", "preview/dark", "preview/mix") for lang in (".", "en")]; errors = [(str(p), build.check_home_html(p.read_text())) for p in homes]; assert all(not issues for p, issues in errors), errors; print("PASS: generated assets match source; all eight homes pass the build markup guard.")'
```

Exit 0. Result: `Stale generated assets: []`.
Result: `PASS: generated assets match source; all eight homes pass the build markup guard.`

## Clean required build check

```sh
python3 build.py --check
```

The separate clean rerun exited 1.
It reported `page-weight: listen EPERM: operation not permitted 127.0.0.1`.
It reported `build.py: page-weight budget failed. Nothing was written.`
It did not report a fixture, content or markup error.
The browser gate runs before the full built-file freshness comparison.
The separate asset and home checks above passed.

## Final runtime search

```sh
rg -n 'icon-fill|icon-accent|icon-ink|icon-cut|icon-sweep|icon-stamp|capability-select|outcome-play|tag-selected|vector-effect|class="demo' src/site.css src/site.js assets/site.css assets/site.js build.py index.html en/index.html preview/light/index.html preview/light/en/index.html preview/dark/index.html preview/dark/en/index.html preview/mix/index.html preview/mix/en/index.html
```

Exit 0. The search found 12 lines.
All matches were existing non-scaling stroke rules for calculator charts and progress drawings.
No match used a Lucide home icon selector.
The search found none of the removed artwork or motion classes in the runtime files.
The geometry tests separately reject vector-effect on the new icon rules.

## Source searches

```sh
rg --files -g 'AGENTS.md' -g '*SKILL.md' -g '*home*' -g '*design*' -g '*motion*' -g 'build.py' -g 'check*' -g 'package.json' -g '*index*'
```

Exit 0. Listed home content, outputs, build code and checks.

```sh
rg --files assets templates tools
```

Exit 2. Listed assets and tools. The templates directory does not exist.

```sh
rg -n 'icon-fill|icon-accent|icon-ink|icon-cut|icon-sweep|icon-stamp|icons-enter|capability-select|icon-gold|demo' assets templates build.py tools/check_design_audit.py tools/check_site_motion.py tools/check_scroll_motion.py
```

Exit 2. Located the old icon geometry, styles and assertions. The templates directory does not exist.

```sh
rg -n 'icon-|outcome-icon|icons-enter|demo|home-phases' src/site.css src/site.js
```

Exit 0. Located source icon styles, process layout and the observer.

```sh
rg -n 'playwright|browser|subprocess|unittest|__main__|argparse' tools/check* tools/test* build.py
```

Exit 0. Identified offline and browser-dependent entry points.

```sh
rg -n 'icon-gold|icon-body|icon-shade|icon-tint' src/site.css
```

Exit 0. Located the metal tokens and old fill token.

```sh
rg -n 'outcome-play|hours-return|process-run|approval-arrive|record-write|b-time|b-flow|b-log|gradient|capability-icon|outcome-icon|phase-icon' src/site.css
```

Exit 0. Located old outcome motion and the icon size and box rules.

```sh
rg -n '\.tag|outcome|phase-icon|icon-' src/site.css tools/check_design_audit.mjs tools/check_scroll_motion.py tools/check_hero_motion.py
```

Exit 0. Located remaining layout rules and controller test references.

```sh
rg -n 'offline|process.argv|withBrowser' tools/check_estimate_pdf.mjs
```

Exit 0. Confirmed the offline PDF check mode.

```sh
rg --files tools -g '*.py' -g '*.mjs'
```

Exit 0. Listed check programs and generators.

```sh
rg -n -A 42 -B 3 'test_check_mode_rejects_internal|test_check_mode_rejects_stale' tools/check_design_audit.py
```

Exit 0. Confirmed which guard tests call the full build check.

```sh
rg -n 'args.check|check_pages' tools/check_design_audit.py tools/check_content_guards.py
```

Exit 1. No literal matches. Both suites call build.main, which reaches browser accounting.

```sh
rg -n 'stroke-dashoffset|stroke-dasharray' src/site.css
```

Exit 0. Found the unrelated calculator dash rule and the two new icon dash rules.

```sh
rg -n 'KB|bytes|weight|PASS|FAIL|budget' tools/home-icons-round13-receipts.md tools/home-icons-round13-report.md
```

Exit 0. Confirmed that round 13 also lacked browser transfer measurements.

## Worktree checks

```sh
pwd
```

Exit 0. The command returned the current worktree path.

```sh
git status --short
```

Exit 128. The sandbox denied the global Git configuration path.
The system Git wrapper also printed cache warnings.

```sh
GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 TMPDIR="$PWD" git status --short
```

Exit 128. Git could not read the worktree metadata outside the allowed directory.
No Git write command ran.

```sh
command -v python3
command -v node
```

Exit 0. Python resolved to `/usr/bin/python3`.
Node resolved to `/opt/homebrew/bin/node`.

```sh
python3 -c 'from pathlib import Path; import hashlib, json; baseline=json.loads(Path(".round14-baseline.json").read_text()); changed=[p for p,h in baseline.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h]; print("Changed baseline files:"); print("\n".join(sorted(changed))); print("Missing baseline files:", [p for p in baseline if not Path(p).exists()])'
```

Exit 0. The check found 13 changed baseline files.
It reported `Missing baseline files: []`.
The changed files were the build module, two source files, two served assets and eight home outputs.
The request page and all other sampled built HTML files kept their original hashes.

```sh
python3 -c 'from pathlib import Path; import gzip, hashlib, json; baseline=json.loads(Path(".round14-baseline.json").read_text()); changed=sorted(p for p,h in baseline.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h); print("Changed baseline files:"); print("\n".join(changed)); print("Missing baseline files:", [p for p in baseline if not Path(p).exists()]); print("Raw and gzip-9 bytes:"); paths=["index.html", "en/index.html", "assets/site.css", "assets/site.js"]; [print(p, len(Path(p).read_bytes()), len(gzip.compress(Path(p).read_bytes(), compresslevel=9))) for p in paths]'
```

Exit 0. It returned the same changed-file list and no missing baseline files.

| File | Raw bytes | gzip-9 bytes |
| --- | ---: | ---: |
| index.html | 53,970 | 7,753 |
| en/index.html | 53,609 | 7,558 |
| assets/site.css | 83,015 | 17,134 |
| assets/site.js | 66,236 | 18,609 |

These are file sizes.
They are not observed browser transfer totals.
The private temporary hash manifest was removed after these checks.

## Limits

The browser-only layout tools did not run.
The sandbox prevents the local server used by browser accounting.
The phone 500 KB and desktop 1,000 KB budgets remain unverified.
No test or budget assertion was reduced to hide that result.

