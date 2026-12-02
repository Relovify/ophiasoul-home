Implemented the Ophiasoul home hero motion in the current worktree.

| File | Change |
| --- | --- |
| `assets/site.css` | Added the masked highlight sweep and the reduced-motion reset. Documented the motion in a CSS comment. |
| `build.py` | Added one aria-hidden overlay span to home hero markup. Kept the image attributes unchanged. |
| `index.html` | Regenerated the Spanish home page with one overlay span. |
| `en/index.html` | Regenerated the English home page with one overlay span. |
| `preview/light/index.html` | Regenerated the light Spanish home preview with one overlay span. |
| `preview/light/en/index.html` | Regenerated the light English home preview with one overlay span. |
| `preview/dark/index.html` | Regenerated the dark Spanish home preview with one overlay span. |
| `preview/dark/en/index.html` | Regenerated the dark English home preview with one overlay span. |
| `preview/mix/index.html` | Regenerated the mixed-ground Spanish home preview with one overlay span. |
| `preview/mix/en/index.html` | Regenerated the mixed-ground English home preview with one overlay span. |
| `hero-motion-report.md` | Added this file-by-file report and the exact check commands. |

The content files did not need text changes. The template supplies the decorative mask layer. The build rewrote 42 outputs. Only the 8 home HTML files changed their contents. No existing file was deleted, renamed, or moved.

The fixed mask selector is `.slide.cover .mark-sheen`. It uses the existing transparent glyph asset. The moving selector is `.slide.cover .mark-sheen::after`. The keyframe name is `hero-metal-sweep`. The declaration is `animation: hero-metal-sweep 8s ease-in-out infinite alternate`. The delay is 0 seconds. There is no entrance animation to wait for. Each sweep takes 8 seconds. A forward and reverse pair takes 16 seconds.

The keyframes change only `transform`. They move the soft gradient from `translateX(-100%)` to `translateX(100%)`. The highlight peak alpha is 0.18. Only this moving pseudo-element has `will-change: transform`. The base image, layout dimensions, gears, halo, and seasonal CTA icon keep their original values. No JavaScript changed. No dependency was added.

The overlay defaults to `display: none`. It appears only for screen media with `prefers-reduced-motion: no-preference` and CSS mask support. Print and unsupported mask implementations keep the overlay hidden. Under `@media (prefers-reduced-motion: reduce)`, these selectors receive `animation: none; transition: none`: `.slide.cover`, `.slide.cover::before`, `.slide.cover::after`, `.slide.cover *`, `.slide.cover *::before`, and `.slide.cover *::after`. The existing reduced-motion CTA transform reset remains in place.

All check commands and results follow. Python commands emitted macOS cache and file-event diagnostics because those operating-system locations are outside the sandbox. The build, build check, audit tests, and successful hash snapshots still exited 0. No access change was requested.

1. Result: Exit 0. The command identified the current worktree.

```sh
pwd
```

2. Result: Exit 128. Git could not read its global configuration. The macOS command wrapper also reported denied cache writes.

```sh
git status --short
```

3. Result: Exit 0. The inventory contained the Ophiasoul source, generated pages, assets, and offline checks.

```sh
rg --files -g '!**/.git/**' -g '!**/.env*' -g '!**/*lock*' -g '!**/*.svg' -g '!**/*.png' -g '!**/*.jpg' -g '!**/*.jpeg' -g '!**/*.webp' -g '!**/*.woff*' -g '!**/*.mp4' -g '!**/*.ico' -g '!**/*.pdf' -g '!**/*.avif'
```

4. Result: Exit 128. Git could not open the worktree metadata outside the permitted directory.

```sh
GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_OPTIONAL_LOCKS=0 /Library/Developer/CommandLineTools/usr/bin/git status --short
```

5. Result: Exit 0. The source had no hero entrance animation. The CSS included the static gears, glyph, CTA, seasonal icon, and reduced-motion rules.

```sh
rg -n 'hero|glyph|gear|keyframes|animation|transition|reduced-motion|poinsettia|will-change' assets/site.css assets/site.js content/home.md content/en/home.md
```

6. Result: Exit 0. The results identified the page template, build output staging, build check, and existing offline audits.

```sh
rg -n 'argparse|check|def |content|assets|write|subprocess|http|import|playwright' build.py tools/check_design_audit.py tools/check_design_audit.mjs
```

7. Result: Exit 0. The selected CSS showed the CTA states, seasonal icon, art layers, glyph halo, desktop sizing, reduced-motion rules, and print rules.

```sh
sed -n '260,322p;465,520p;535,610p' assets/site.css
```

8. Result: Exit 0. The selected source showed the hero markup, output planning, validation, and local build writes.

```sh
sed -n '1016,1077p;1211,1225p;1340,1395p' build.py
```

9. Result: Exit 1. No asset filename matched these patterns. The template uses hashed image filenames.

```sh
rg --files assets -g '*mark*' -g '*glyph*' -g '*ophia*'
```

10. Result: The command did not produce a usable snapshot. The orchestration wrapper reported a JSON parse error after shell diagnostics. The shell could not create the here-document temporary file.

```sh
python3 - <<'PY'
import hashlib, json
from pathlib import Path
files = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('.').rglob('*') if p.is_file() and '.git' not in p.parts}
print(json.dumps(files))
PY
```

11. Result: Exit 0. The results identified the transparent 480 px and 240 px glyph assets. They also showed responsive glyph sizes and the existing scroll handler.

```sh
rg -n 'MARK(_SM)? =|\.mark|\.cover-mark|animation|requestAnimationFrame|animate\(' build.py assets/site.css assets/site.js
```

12. Result: Exit 0. Output: playwright: unavailable. Output: puppeteer: unavailable.

```sh
node -e "for (const name of ['playwright','puppeteer']) {try {console.log(name + ': ' + require.resolve(name))} catch {console.log(name + ': unavailable')}}"
```

13. Result: The command ran twice before edits. Both runs exited 0. The first output parser failed because macOS wrapper diagnostics preceded the JSON. The second parser extracted the JSON line. It captured hashes for 94 local files. It did not read file contents into the report.

```sh
python3 -c 'import hashlib,json; from pathlib import Path; print(json.dumps({str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts}))'
```

14. Result: Exit 0. The selected source showed the cover grid and the shared glyph dimensions.

```sh
sed -n '324,350p' assets/site.css
```

15. Result: The command ran twice. Both runs exited 0. Each run wrote 42 files. The final build includes the overlay only on home pages. Ground: mix. Art: on.

```sh
python3 build.py
```

16. Result: The command ran twice. Both runs exited 0. The final run passed 90 blocks in 10 pages. The reading measure was about 63 characters per line. Every built page matched its content file.

```sh
python3 build.py --check
```

17. Result: The command ran twice. Both runs exited 0. Each run passed all 5 tests. The final run took 0.205 seconds. The tests cover metadata, keyboard targets, calculator fallback, calculator arithmetic, and the footer.

```sh
python3 -B tools/check_design_audit.py
```

18. Result: The command ran twice. Both runs exited 0. The orchestration wrapper compared the resulting hashes with the baseline. The first comparison found overlays on all 40 generated pages. The final comparison found exactly 8 overlays on the 8 home pages. Each changed page contained one overlay. Removing that span restored each original page hash. The final comparison found 10 changed existing files, no new files, and no missing files. The report file was added after this comparison.

```sh
python3 -c 'import hashlib,json; from pathlib import Path; overlay = "<span class=\"mark mark-sheen\" aria-hidden=\"true\"></span>"; files = {str(p): {"hash": hashlib.sha256(p.read_bytes()).hexdigest(), "without_overlay": hashlib.sha256(p.read_text().replace(overlay, "").encode()).hexdigest() if p.suffix == ".html" else None, "overlays": p.read_text().count(overlay) if p.suffix == ".html" else 0} for p in Path(".").rglob("*") if p.is_file() and ".git" not in p.parts}; print(json.dumps(files))'
```

19. Result: Exit 0. The results showed one hero animation declaration, one keyframe name, will-change only on the moving pseudo-element, the reduced-motion reset, and the home-only template insertion.

```sh
rg -n 'mark-sheen|hero-metal-sweep|prefers-reduced-motion|animation:|will-change:|hero_sheen' assets/site.css build.py
```

Browser rendering remains unverified. The available Node environment has no Playwright or Puppeteer package. No dependency was installed. Visual sweep strength, rendered clipping, browser reduced-motion behavior, and LCP or CLS measurements still need a browser check. A visible highlight outside the glyph or any base-image movement would fail the visual check. Any hero animation or transition with reduced motion enabled would fail that check.

GPSoul and Octasoul were not changed. Their source is not present in this worktree. Git status and diff were unavailable because the Git metadata was outside the permitted directory. The local hash comparison supplied the file-change check. No write command ran in Git. The runner must create the commit. No network operation ran.

