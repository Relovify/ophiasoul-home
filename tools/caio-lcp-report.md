# /caio LCP port onto round 17

This is the /caio LCP change from 55b04a1, ported onto round 17 (6a86eeb).

Round 17 already serves the hero through a WebP `<picture>` with `fetchpriority="high"`. Its gears preload guard also forbade image preloads outside the dark-ground homes. A literal cherry-pick would have preloaded the PNG hero, which a WebP-capable browser never fetches, and the round 17 guard would have broken. So the port follows round 17's conventions:

- `build.py` gives /caio two preloads before the stylesheet. One is the phone gears image the CSS really selects under 620 px: `art-gears-dark-450.webp` on dark and mix grounds, `art-gears-light-450.webp` on light. The other is the WebP hero, with `imagesrcset` and `imagesizes` equal to the hero's `<source>`.
- The /caio hero adds `decoding="async"` to its existing `fetchpriority="high"`.
- CTA season art outside the cover loads lazily on /caio. The cover CTA stays eager.
- `check_caio_preload` guards all of this. `check_gears_preload` hands caio pages to it, so the build and `check_served_html` both enforce it.
- `tools/check_design_audit.py` adds two tests: all eight built caio pages match their hero source and CSS, and the guard rejects mismatched hints.

Receipts at port time: `python3 build.py` changed only the eight caio pages. `python3 build.py --check` passed. `tools/check_design_audit.py` ran 45 tests, all OK (the base ran 43, OK). `node tools/check_design_audit.mjs` passed 28 checks, as on the base. The scroll, site and hero motion checks pass, as on the base.

None of these checks measure browser LCP.
