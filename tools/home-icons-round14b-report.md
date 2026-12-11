Outcome icon size fix (round 14b).

Outcome icons use 112 × 112 px on desktop and 88 × 88 px on phone.
The phone rule applies up to 619.98 px.
The three outcome icons use stroke-width="0.75" in a 24-unit viewBox.
The rendered stroke is 3.5 px on desktop and 2.75 px on phone.
The other twelve icons keep stroke-width="1.5".
The captions, copy, geometry and motion remain unchanged.

| File | Change |
| --- | --- |
| `build.py` | Set stroke-width="0.75" only for outcome icons. Keep the default at 1.5. |
| `index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `tools/check_design_audit.py` | Require outcome stroke 0.75 and other icon stroke 1.5. Require both sizes and centering. |
| `preview/mix/index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `preview/mix/en/index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `preview/light/index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `preview/light/en/index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `preview/dark/index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `preview/dark/en/index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `en/index.html` | Rebuild the home page. Change only the three outcome SVG stroke attributes. |
| `assets/site.css` | Rebuild the CSS with the same outcome size rules. |
| `src/site.css` | Set outcome icons to 112 × 112 px. Center them with automatic inline margins. Set them to 88 × 88 px at screen widths up to 619.98 px. |
| `tools/home-icons-round14b-report.md` | Add this change report and check receipts. |

Changed checks in tools/check_design_audit.py:

- `test_home_icons_use_exact_lucide_geometry_and_complete_rest_states` requires stroke 0.75 for timer-reset, workflow and badge-check. It requires 1.5 for the other twelve icons on all eight home pages.
- `test_home_icon_sizes_and_gold_tokens_preserve_round13_surfaces` requires desktop size 112 × 112 px, phone size 88 × 88 px and automatic inline margins.
- `test_outcome_controls_and_icon_grid_keep_content_without_scripts` requires stroke 0.75 for outcome icons and 1.5 for tile icons.

All other assertions remain in place.
The unchanged motion check passed.

| Exact command | Result |
| --- | --- |
| `python3 build.py` | Exit 0. Wrote 67 files. |
| `python3 tools/check_page_weight.py` | Exit 1. The browser check stopped at `listen EPERM: operation not permitted 127.0.0.1`. |
| `python3 build.py --check` | Exit 1. The browser check stopped at `listen EPERM: operation not permitted 127.0.0.1`. |
| `python3 tools/check_design_audit.py` | Exit 1. Ran 52 tests. Passed 51 tests, including all four home icon tests. One test failed when it called the blocked browser check. |
| `python3 tools/check_content_guards.py` | Exit 1. Ran 7 tests. Passed 6 tests. One test had two failures when it called the blocked browser check. |
| `python3 tools/check_calculator.py` | Exit 0. Calculator data, figures, controls, charts and offline behavior passed. |
| `python3 tools/check_twin_parity.py` | Exit 0. Passed 11 tests. |
| `python3 tools/check_scroll_motion.py` | Exit 0. Passed 5 tests. |
| `python3 tools/check_site_motion.py` | Exit 0. Passed 4 tests. |
| `python3 tools/check_hero_motion.py` | Exit 0. Passed 8 tests. |
| `python3 tools/test_page_weight.py` | Exit 0. Passed 9 tests without a browser. |
| `node tools/check_design_audit.mjs` | Exit 0. Passed 28 offline behavior checks. |
| `node tools/check_hero_matrix.mjs` | Exit 0. Source and built motion checks passed. |
| `node tools/check_request_twin.mjs` | Exit 0. Form contracts and stubbed submission checks passed. Made no network requests. |
| `node tools/check_scroll_motion.mjs` | Exit 0. Passed 9 controller checks, including one-time icon draw and reduced-motion fade. |
| `node tools/check_estimate_pdf.mjs --offline` | Exit 0. Passed four offline PDF cases. Checked both languages and both horizons. |

The failed design audit test was `test_check_mode_rejects_internal_codes_only_in_served_html`.
The failed content guard test was `test_check_mode_fails_on_fixture_placeholder_and_passes_without_it`.
Both tests call build check mode.
That mode requires the blocked local browser server.

This additional command disabled only the browser page-weight call for one process.
It did not change a repository file or test assertion.

```sh
python3 -c 'import build; from unittest.mock import patch
with patch.object(build, "check_pages", return_value=True):
    raise SystemExit(build.main(["--check"]))'
```

Result: exit 0.
All 142 blocks in 15 pages passed the readability rules.
Every built page matched its source.
This result does not verify browser rendering or page-weight budgets.

This command checked the changes against the file hashes saved before editing:

```sh
python3 -c 'from pathlib import Path
import hashlib
expected = {"index.html":"3b06495e7c009d0237dcc508a6f367b3b00ca0665a453d7657f12b20fa3f398a","preview/mix/index.html":"4610652ea2e005848691f731a64323eeae8655867bf24a0cd568c4ccd378340d","preview/mix/en/index.html":"3a23832ee7d0425155140fd75c280b75318e8eb7c578b5b9f2bebbfd9c6e4353","preview/light/index.html":"f5a22dffa5ec09777cda540e216a5af7850e3d5824576cabff1adb451064a95d","preview/light/en/index.html":"de453f116f823df8de77422926863aae65a46b989780631c3a19637a3ba862fc","preview/dark/index.html":"e085ccc4b8d4f803737349eb97faeab2712a60b6ff5cec3b3a04f8314ca65c2c","preview/dark/en/index.html":"2654d86f4be02118d4e3dcf3774e4e9e1befb5cebb7a050494309c583cc8556f","en/index.html":"c1f98be7be294aaa6b104c6b43526267004f9b36671947794c407aa498c57419","content/home.md":"3b0eed306ad19ca560576a98184d58d9318065a53e03e1f6a360daa774f7c458","content/en/home.md":"bf94cb164ad594c6726027e97425204f364e24e9ac1bec9f0a8d354289f5ab1c","src/site.js":"d385b1a5d4816a42a8225625595eeee8316b0c4563d6740d2357675571110499","assets/site.js":"08ca918e5fb56cb8641b1fd24d208c63e272e0410a8b0bbbb02da6522f073a02","src/site.css":"d25a0e565e4f298fb745f2f6cd3775a0d5c4554d1921f78a8dd2726036b3f69f","assets/site.css":"6f37b81d30efde6284cddd5be93e2188d6ed90f922f98a45eb84cd38711aa157"}
pages = ["index.html","preview/mix/index.html","preview/mix/en/index.html","preview/light/index.html","preview/light/en/index.html","preview/dark/index.html","preview/dark/en/index.html","en/index.html"]
for name in pages:
    source = Path(name).read_bytes()
    assert source.count(b'\''stroke-width="0.75"'\'') == 3, name
    restored = source.replace(b'\''stroke-width="0.75"'\'', b'\''stroke-width="1.5"'\'')
    assert hashlib.sha256(restored).hexdigest() == expected[name], name
for name in ["content/home.md","content/en/home.md","src/site.js","assets/site.js"]:
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == expected[name], name
for name in ("src/site.css", "assets/site.css"):
    source = Path(name).read_text()
    restored = source.replace(".outcome-icon { display: block; width: 112px; height: 112px; margin-inline: auto; }", ".outcome-icon { display: block; width: 100%; height: auto; aspect-ratio: 8 / 5; }").replace("  .outcome-icon { width: 88px; height: 88px; }\n", "")
    assert hashlib.sha256(restored.encode()).hexdigest() == expected[name], name
print("PASS: 24 outcome SVG stroke changes across 8 pages; all other HTML bytes match the baseline.")
print("PASS: both content files and both motion scripts match the baseline.")
print("PASS: source and built CSS contain only the requested outcome size and centering changes.")
'
```

Result: exit 0.
All eight home pages contained exactly three new 0.75 stroke attributes.
Restoring those attributes to 1.5 reproduced each original HTML hash.
Both content files and both motion scripts matched their original hashes.
Reversing only the size and centering rules reproduced both original CSS hashes.

Discovery checks:

```sh
rg --files -g 'AGENTS.md' -g '*design_audit*' -g 'build.py' -g '*home*' -g 'tools/*'
```

Exit 0. Listed build, home content and tool files. Found no AGENTS.md file.

```sh
rg -n 'outcome|timer-reset|workflow|badge-check|stroke-width|personas|lucide' content/home.md content/en/home.md tools/check_design_audit.py
```

Exit 0. Found the outcome copy and icon assertions.

```sh
rg -n 'playwright|subprocess|argparse|__main__|--check' tools/*.py tools/check*.mjs tools/page_weight.mjs
```

Exit 0. Found tool entry points and browser dependencies.

```sh
rg --files -g '*preview*' -g '*css' -g '*json' -g 'AGENTS.md'
```

Exit 0. Listed preview, CSS and data files. Found no AGENTS.md file.

```sh
rg -n 'def .*icon|stroke-width="1.5"|outcome-icon|outcome-label' build.py src/site.css
```

Exit 0. Found the shared icon renderer and outcome CSS rule.

```sh
rg -n 'check_pages|browser|shutil.which|git|write_text|unlink' build.py tools/check*.py tools/test_page_weight.py
```

Exit 0. Found browser calls and temporary test fixtures.

```sh
rg -n -- '--offline|offlinePdfCheck|process.argv' tools/check_estimate_pdf.mjs
```

Exit 0. Found the PDF check's --offline option.

```sh
python3 -c 'from pathlib import Path; names=sorted(Path("tools").glob("check*.mjs")); print("\n".join(str(p)+": "+("browser" if any(s in p.read_text() for s in ("withBrowser", "PLAYWRIGHT_CORE", "chromium.launch")) else "offline") for p in names))'
```

Result: exit 0.
Identified four offline JavaScript checks and five checks with browser code.
Ran the PDF check in its offline mode.

```sh
python3 -c 'from pathlib import Path; import hashlib,json; print(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(".").rglob("*") if p.is_file() and not p.is_symlink() and ".git" not in p.parts and "__pycache__" not in p.parts}))'
```

Result: exit 0 on all three runs.
Saved the baseline hashes.
The comparison after the build found 12 changed files and no missing files.
The final comparison found 13 changed or added files and no missing files.
The report is the only added file.

An earlier baseline attempt used this command:

```sh
python3 - <<'PY'
from pathlib import Path
import hashlib, json
root = Path('.')
print(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and not p.is_symlink() and '.git' not in p.parts and '__pycache__' not in p.parts}))
PY
```

Result: the shell could not create its heredoc temporary file.
No baseline was saved by that attempt.
The replacement command above succeeded.

```sh
python3 -c 'import sys; print(sys.version)'
node --version
```

Result: both commands exited 0.
Python reported 3.9.6.
Node reported v26.7.0.
Python printed sandbox cache warnings during several commands.

```sh
pwd && git status --short && rg --files -g 'AGENTS.md' -g '*design_audit*' -g 'build.py' -g '*home*' -g 'tools/*'
```

Result: exit 128.
The working directory was the requested worktree.
Git could not read its global configuration.
The final search in this command did not run.
The separate search above succeeded.

```sh
GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null git status --short
```

Result: exit 128.
The sandbox blocked access to the worktree Git metadata.
Used file hashes to review the changed file set.

Browser rendering and page-weight budgets remain unverified.
Browser-only checks were not run.
The local server failed before browser measurement.
No tracked files were deleted.
No Git write commands were run.
The runner must create the commit.
