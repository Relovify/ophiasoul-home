# Home icons, round 13

This change is a preview proposal.
The runner must make the commit.
No push, deployment, or outside service call ran.

Open `tools/home-icons-round13-preview.html` for the interactive comparison.
It shows all 15 icons on light and dark grounds.
It uses the built stylesheet and the same SVG markup as the home pages.
It supports hover, keyboard focus, tile selection, and reduced motion.
The complete pages remain at `preview/light/index.html` and `preview/dark/en/index.html`.
The preview sheet has not been inspected in a browser.

## Icon changes

Each drawing has a warm filled body and a gold outline.
Each drawing has one functional blue detail.
The blue detail uses the full link colour on each ground.
The new motions run once per interaction.
The existing entry drawing still runs once per section.

| Icon | What it shows | Filled shape | Blue detail | Interaction motion |
| --- | --- | --- | --- | --- |
| Evidence | Document and magnifier | Document | Magnifier lens | Lens sweeps and returns in 500 ms. |
| Records and artifacts | Two pages | Both pages | Large check mark | Front page fans and returns in 500 ms. |
| Privacy filters | Funnel and lock | Funnel and drop | Lock body | One drop falls into place in 500 ms. |
| Open models | Openable box | Box and lid | Approval stamp on the right face | Lid lifts and returns in 500 ms. Stamp presses once. |
| Session hygiene | Terminal window | Window | Terminal prompt and cursor | Cursor blinks once in 480 ms. |
| Private context | Locked folder | Folder | Lock body | Shackle closes in 500 ms. |
| Governance | Connected tree | Three child nodes | Root node | Child nodes light in order. The sequence ends at 520 ms. |
| AI speed | Fast document | Document behind the bolt | Lightning bolt | Bolt flickers once in 500 ms. |
| Judgment and authenticity | Balance scale | Both pans | Balance beam | Scale tips and settles in 560 ms. |
| Win back time | Person and clock | Person's head and clock face | Clock hand | Hand advances and returns in 500 ms. |
| Running | Three connected process boxes | All three boxes | Approval check in the middle box | Check draws in 500 ms. |
| In your name | Recorded document | Document | Approval stamp | Stamp presses into place in 500 ms. |
| Before | Operating blueprint document | Document | Approval check | Check draws in 500 ms. |
| Months 2 and 3 | Build box | Box and lid | Approval stamp on the right face | Lid lifts and stamp presses in 500 ms. |
| From month 4 | Production approval seal | Round seal | Large check mark | Check draws in 500 ms. |

## Size, colour, and state

Capability SVGs use a 48 px canvas on desktop.
They use a 40 px canvas below 620 px.
Tiles have more padding and an 8 px corner radius.
Tiles use a 6% warm wash.
Hover, focus, and selection use a 12% wash and the existing float shadow.
The selection motion class clears after 580 ms.
The pressed state keeps the wash, underline, and explanation.
This lets a later hover or selection play the subject motion again.

Light body fills use `rgba(183, 154, 86, .20)`.
Dark body fills use `rgba(216, 197, 141, .22)`.
Light blue uses `#3F4FF0`.
Dark blue uses `#6B77FF`.
Gold edges keep the existing highlight and shadow filters.
No font or external asset was added.

Outcome drawings keep their existing size.
Process drawings use a 34 px canvas inside the existing 66 px metal outline.
The existing mobile rule puts each box to the left of its phase.
The checks now require visible process boxes on phones.
The new fills, tile surfaces, sizes, and motions apply only on screen.
Reduced motion disables all new animations.
Every icon remains complete at rest and without JavaScript.
Print keeps the light ground and outline treatment.

## Files changed

| File | Change |
| --- | --- |
| `build.py` | Replaced the 15 home SVG drawings. Kept one generator for both languages. |
| `src/site.css` | Added fills, ground tokens, larger tile padding, float shadows, icon sizes, and subject motions. |
| `assets/site.css` | Rebuilt the served stylesheet. |
| `src/site.js` | Cleared the temporary selection motion class after 580 ms. |
| `assets/site.js` | Rebuilt the served script. |
| `tools/check_design_audit.py` | Added strict checks for body fills, meaningful accents, sizes, mobile boxes, ground tokens, and finite motions. |
| `tools/check_site_motion.py` | Added the exact 12 permitted subject motion names to the existing allowlist. |
| `tools/check_scroll_motion.mjs` | Checked selection cleanup and replay. Kept the exact resize timer assertion with the additional selection timer. |
| `index.html` | Rebuilt the Spanish home icons. |
| `en/index.html` | Rebuilt the English home icons. |
| `preview/light/index.html` | Rebuilt the Spanish light preview. |
| `preview/light/en/index.html` | Rebuilt the English light preview. |
| `preview/dark/index.html` | Rebuilt the Spanish dark preview. |
| `preview/dark/en/index.html` | Rebuilt the English dark preview. |
| `preview/mix/index.html` | Rebuilt the Spanish mixed preview. |
| `preview/mix/en/index.html` | Rebuilt the English mixed preview. |
| `tools/home-icons-round13-preview.html` | Added the internal interactive comparison. |
| `tools/home-icons-round13-report.md` | Added this report. |
| `tools/home-icons-round13-receipts.md` | Recorded exact check commands and results. |

No content source changed.
The prior picks and request pages remain unchanged.
The floating process panel remains in place.
No baseline file was deleted, moved, or renamed.

## Validation limits

The build passed.
The offline icon contract and controller checks passed.
See `tools/home-icons-round13-receipts.md` for each command and result.

The browser check cannot start its local server in this sandbox.
It reports `listen EPERM: operation not permitted 127.0.0.1`.
This also blocks two integration tests that call the same browser check.
No assertion was removed or weakened to hide this restriction.
The phone and desktop transfer budgets remain unverified in a browser.
A browser preview and measured transfer totals remain for review.
Git cannot read this worktree's external metadata from the sandbox.
The file hash inventory found no missing baseline file.

The visual failure mode is that a filled detail can read too heavily at phone size.
Review the 40 px drawings on both grounds before accepting the proposal.
Check the terminal prompt, filter lock, and balance beam first.
The local preview supports this review without an outside service.
