# Carousel round 3 report

## Failures and limits

`python3 build.py --check` failed with exit 1.
The existing served-HTML guard requires 29 sprite symbols.
The rebuilt sprite has 28 symbols.
The brief forbids changing check assertions.

`python3 tools/check_design_audit.py` failed with exit 1.
It ran 46 tests and reported 3 failures:

- `test_check_mode_rejects_internal_codes_only_in_served_html`: the served-HTML guard reports `assets/logos.svg must contain 29 logo symbols`.
- `test_logo_sprite_preserves_geometry_and_all_page_references`: the old catalog-order assertion expects `logo-googlegemini` where the vendor carousel uses `logo-openai`.
- `test_named_strip_and_ivory_panel_contrast_and_layout_rules`: the old final-four assertion excludes Grok and includes UT Austin.

The assertions for a 28-entry catalog and a 28-symbol sprite passed before those later failures.
No check assertion changed.

`assets/logos/1password.svg` remains in place.
The house rules permit no tracked-file deletions.
No tracked file was deleted, renamed, or moved to another path.

Git status could not read the worktree metadata under the configured access limits.
No Git write command ran.
The runner must create the commit.

## Files changed

- `build.py`: removed the unused slug and accessible name from `LOGOS`.
- `assets/logos.svg`: rebuilt the sprite without the unused symbol.
- `assets/logos/NOTICE.txt`: removed the name from the active sprite list. Updated the counts to 23 Simple Icons and 28 total sprite symbols. Kept a source and licence note for the retained unused SVG.
- `tools/carousel-round3-report.md`: added this report.

## Required receipts

| Exact command | Result |
| --- | --- |
| `python3 build.py` | Exit 0. Wrote 50 files. A hash comparison found a content change only in `assets/logos.svg` during the rebuild. |
| `python3 build.py --check` | Exit 1. `assets/logos.svg must contain 29 logo symbols`. |
| `python3 tools/check_design_audit.py` | Exit 1. Ran 46 tests in 34.706 seconds. Reported the 3 failures above. |
| `node tools/check_design_audit.mjs` | Exit 0. Passed 28 behavior checks. |
| `node tools/check_scroll_motion.mjs` | Exit 0. Passed 8 controller checks. |
| `rg -n -i --hidden --glob '!.git' '1password' .` | Exit 0 before edits. Matched the catalog, sprite, source SVG, notice, and historical report. No page matched. |
| `rg -n -i --hidden --glob '!.git' '1password' .` | Exit 0 after rebuilding. Matched the retained source SVG and 4 historical report lines. |
| `rg -n -i --hidden --no-ignore --glob '!.git' '1password' .` | Exit 0 after rebuilding. Matched `assets/logos/1password.svg:1` and `tools/carousel-split-report.md:16,765,771,783`. No runtime reference remained. |
| `rg -n -i --hidden --no-ignore --glob '!.git' --glob '*.html' '1password' .` | Exit 1. No matches in any built HTML file. |

The repository searches above ran before this report was added.
This report also contains the search term as audit data.
The Node checks do not test browser rendering.
The Python launcher printed cache-write errors under the sandbox.
The commands still ran and returned the exit codes listed above.

## Inspection receipts

| Exact command | Result |
| --- | --- |
| `pwd && git status --short && rg --files -g 'AGENTS.md' -g 'build.py' -g '*sprite*' -g 'NOTICE.txt' -g '*design_audit*' -g '*scroll_motion*'` | Exit 128. Printed the current worktree path. Git could not access its global configuration. The chained file search did not run. |
| `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null git status --short` | Exit 128. Git could not access the linked worktree metadata. |
| `rg --files -g 'AGENTS.md' -g 'build.py' -g '*sprite*' -g 'NOTICE.txt' -g '*design_audit*' -g '*scroll_motion*'` | Exit 0. Found the build script, two notice files, and four audit or motion check files. Found no AGENTS.md file. |
| `sed -n '1,300p' build.py` | Exit 0. Read the sprite generator, logo catalog, carousel catalogs, and asset checks. |
| `cat assets/logos/NOTICE.txt && rg -n 'sprite\|logos.svg\|LOGO\|symbol\|1password\|28\|29' tools/check_design_audit.py tools/check_design_audit.mjs && tail -n 180 build.py` | Exit 0. Read the notice, relevant assertions, and rebuild logic. |
| `sed -n '1,200p' tools/check_scroll_motion.mjs && sed -n '1,160p' tools/check_design_audit.mjs && rg --files --hidden -g '!.git' -g '*AGENTS*' -g 'package*.json' -g '*report*'` | Exit 0. Read offline Node checks. Found prior reports. Found no AGENTS or package files. |
| `tail -n 155 build.py` | Exit 0. Read rebuild validation and file output logic. |
| `rg -n -C 4 'sprite\|symbols\|logos.svg\|28\|29' tools/check_design_audit.py` | Exit 0. Found the 28-entry assertions and older order assertions. |
| `rg -n 'unlink\|rmtree\|rename\|replace\\(\|write_text\|mkdir\|subprocess\|tempfile' build.py` | Exit 0. Located output and temporary-file operations. |
| `sed -n '1,145p' tools/check_design_audit.py && sed -n '340,470p' tools/check_design_audit.py` | Exit 0. Read test setup and related page checks. |
| `rg -n -C 4 '29 logo\|len\\(symbols\\)\|logo symbols\|test_check_mode\|TemporaryDirectory' build.py tools/check_design_audit.py` | Exit 0. Confirmed the hardcoded 29-symbol guard and temporary test fixtures. |

The table escapes pipe characters for Markdown rendering.
Use the following literal patterns for the four affected `rg` commands:

```text
sprite|logos.svg|LOGO|symbol|1password|28|29
sprite|symbols|logos.svg|28|29
unlink|rmtree|rename|replace\(|write_text|mkdir|subprocess|tempfile
29 logo|len\(symbols\)|logo symbols|test_check_mode|TemporaryDirectory
```

## File comparison receipts

An initial `python3` snapshot command used a shell here-document.
The shell returned exit 1 before Python ran.
It could not create the temporary here-document file.

The replacement command was:

```sh
python3 -c 'from pathlib import Path; import hashlib,json; root=Path.cwd(); snapshot={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file() and ".git" not in p.relative_to(root).parts and "__pycache__" not in p.parts}; Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T020253Z-code-codex-gr-170-20261210t020253z-7332/tmp/round3-before-build.json").write_text(json.dumps(snapshot)); print(f"Snapshot saved: {len(snapshot)} files.")'
```

It returned exit 0 and saved hashes for 180 files after the two source edits and before the rebuild.

The comparison command was:

```sh
python3 -c 'from pathlib import Path; import hashlib,json; root=Path.cwd(); before=json.loads(Path("/Users/jaimegsada/.claude/fleet/runs/codex-lane/20261210T020253Z-code-codex-gr-170-20261210t020253z-7332/tmp/round3-before-build.json").read_text()); after={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob("*") if p.is_file() and ".git" not in p.relative_to(root).parts and "__pycache__" not in p.parts}; print("Changed during rebuild:"); print("\n".join(p for p in sorted(before.keys() & after.keys()) if before[p]!=after[p]) or "none"); print("Removed:", sorted(before.keys()-after.keys())); print("Added:", sorted(after.keys()-before.keys()))'
```

It returned exit 0 with this result:

```text
Changed during rebuild:
assets/logos.svg
Removed: []
Added: []
```
