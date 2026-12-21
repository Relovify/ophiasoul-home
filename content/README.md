# Editing the Ophiasoul site

Every page of ophiasoul.ai is one text file in this folder. Edit the text file, run the build, and the page is rebuilt. Never edit the `.html` files: the next build overwrites them.

| Text file | Page |
|---|---|
| `home.md` | ophiasoul.ai (the home page) |
| `caio.md` | ophiasoul.ai/caio |
| `aviso-de-privacidad.md` | ophiasoul.ai/aviso-de-privacidad |
| `lista-de-verificacion.md` | ophiasoul.ai/lista-de-verificacion |
| `condiciones.md` | ophiasoul.ai/condiciones (every condition and disclaimer; the pages link here) |

The two questionnaire pages are hand-written HTML.

**Before you write, read [VOICE.md](VOICE.md):** how the site sounds (tú, short sentences, the first person), how a page
is laid out, and the words the build refuses. Sizes and gaps come from the tokens at the top of `src/site.css`; never set
one in a single rule.

## The one rule

**The order of the blocks in the file is the order on the page.** A block is everything from one `== 03 · text ==` line to the next.

## Rebuild

Run this after any edit:

```bash
cd ~/Code/reLovify/ophiasoul-home && python3 build.py
```

It checks the text first. If a block breaks a readability rule it writes nothing and tells you which block and why. If all is well it writes the four pages, plus a copy of each on every ground in `preview/light/`, `preview/dark/` and `preview/mix/`. Open those copies in a browser to see your change.

To check without writing anything:

```bash
cd ~/Code/reLovify/ophiasoul-home && python3 build.py --check
```

## Edit the words of a block

Change the words and rebuild. That is all.

- A blank line starts a new paragraph.
- `## ` starts the block's title. One block has one title.
- `**words**` makes the words stronger.
- `*words*` inside a title or a `! ` statement puts those words in gold: the phrase that carries the weight. Use it once, or not at all. Anywhere else the build refuses it.
- `[words](address)` is a link. For a page of this site the address is its name: `caio`, `lista-de-verificacion`, `aviso-de-privacidad`. For one block of a page, add its name: `caio#nombre`.

## Move a block

1. Cut the whole block, from its `== 03 · text ==` line down to the line before the next `==` line.
2. Paste it where you want it.
3. Renumber and rebuild:

```bash
cd ~/Code/reLovify/ophiasoul-home && python3 build.py --renumber && python3 build.py
```

The numbers are only there so you can see the order. `--renumber` rewrites them to match the places.

## Add or remove a block

To remove one, delete it and renumber. To add one, copy a block of the kind you want, change its words, and renumber.

| Kind | What it is |
|---|---|
| `cover` | The first screen: the symbol, the page's one `# ` line, and a few short lines. |
| `text` | A titled section: paragraphs, lists, subheads. |
| `note` | One or two short paragraphs with no title. |
| `steps` | A titled timeline. Each step is a line `- when :: what happens`. |
| `calculator` | The returned-hours calculator. Change the words after each colon, never the names before it. |
| `curve` | The AI curve on /caio: METR's measured time horizons, drawn by the build from `content/data/metr-time-horizons.json`. Change the words after each colon; never type a number, write a `{name}` and the build fills it from the data file. |
| `close` | The last screen: one short paragraph and the button. |
| `footer` | The legal line, links, and the reLovify chip. Always the last block. |

After the kind you may name the block, as in `== 05 · text · id=nombre ==`. The name becomes the block's address on the page (`ophiasoul.ai/caio#nombre`). Keep a space on each side of every `·`.

A `screens` page (the home page and `/caio`) must end, before its footer, in a `close` block with a button.

## The other marks

| You write | You get |
|---|---|
| `### A subhead` | A small heading inside a block. |
| `- an item` | A list with dots. |
| `1. an item` | A numbered list. |
| `- vs: before :: replacement` | One contrast card in a numbered list. Use nine consecutive lines. The build adds “En vez de” or “Instead of” by page language. |
| `package: Name :: text` | One package card with a booking button. Use three consecutive lines. |
| `package-note: text [Conditions](conditions#guarantee)` | A note in the preceding package card. |
| `answer: text` | A tinted checklist answer panel with a small check icon. |
| `legend: text` | A checklist legend in note style with the same check icon. |
| `- Term :: its meaning` | A two-column list: the term, then its meaning. |
| `> words` | A card with a gold hairline. |
| `! words` | A large line (a statement). |
| `^ words` | Small print. |
| `^? words` | Small print shown only while the booking buttons open the e-mail (`booking-url:` empty in `_site.txt`). |
| `>> [Words on the button](address)` | The button. |
| `>> [Platiquemos](booking:)` | The booking button: `booking:` is the address in `_site.txt` (`booking-url:`, or the e-mail while that is empty). |
| `>>short: Fewer words` | Right under a `>>` line: the label that button shows on screens under 400 px wide, so the label never wraps past two lines. |
| `[Link](address) [Link](address)` | In the footer, a line of links only: they sit side by side with a gap, never joined by a dot. |
| `%% a note` | A note for editors. It is never shown and never built. |
| `label: words` | The small capital line above a cover's title. |
| `+++ Label` then text then `+++` | A section the reader opens with a tap. The label always shows. Print opens them all. Use it for reference detail only, never for the point. The privacy notice may not use it. |

## The rules the build enforces

The house reading register: one idea per block, the point first, no wall of text, long material split or folded, lines of about 60 to 66 characters. In numbers:

| Rule | Limit | In the privacy notice |
|---|---|---|
| Titles in a block | exactly one (none in a `note` or `footer`) | the same |
| Words in a title | 20 | 20 |
| Words in a subhead | 35 | 45 |
| Words in the first paragraph | 50 | 60 |
| Words in any paragraph or list item | 50 | 70 |
| Words in one sentence | 35 | 60 |
| Paragraphs in a row with nothing between them | 3 | 3 |
| Words of running text a block shows | 120 | 150 |
| Words a block shows in all | 150 | 300 |
| Items in a list | 8 | 8 |
| Subheads in a block | 3 | 4 |
| Characters per line | 60 to 66, set once in `src/site.css` | the same |
| Line height of reading text | 1.65 to 1.8, set once in `src/site.css` | the same |

The limits live in one place, the `LIMITS` and `LONG_LIMITS` tables at the top of `build.py`.

**When a block is over a limit**, shorten it or split it in two. That is the fix.

**The two exceptions**, both printed by every build so they stay in sight:

- The privacy notice has `register: legal` in its settings. It gets the longer limits in the right-hand column, because a legal notice has to say everything, and it may fold nothing.
- A block that must keep its approved wording carries `long=allowed` in its header. This applies to both product introductions, both nine-card sections, the checklist's final question group, and the biography's timeline and university section. The Spanish product introduction has a 201-word prose ceiling after the moved definition. The contrast sections have exact ceilings of 173 words in Spanish and 160 in English. Other blocks keep the normal limits. Every build reports the exceptions.

## The two grounds

`_site.txt` in this folder has one line, `ground: light`, `ground: dark` or `ground: mix` (the first and last screens on obsidian, the reading screens light). It sets the pages that a deploy publishes. The previews are always built on all three. Anything printed is always light.

Light is the rule in force for every customer-facing page (D-20261113-16 · Light Ground On Every Customer-Facing Surface). The build refuses `ground: dark` and `ground: mix` until `_site.txt` also carries the id of the ruling that allows it, as a line `dark-ruling: D-YYYYMMDD-NN`.

## English pages and the language switch

English pages live in `content/en/` and are built to `en/` (`ophiasoul.ai/en/`, `ophiasoul.ai/en/caio`). Each page names its twin in the other language in its settings, as `alt: en/index.html` or `alt: index.html`. The header's ES / EN switch links to that twin; a page with no twin links to the other language's home. Links inside an English page are written from its folder: `caio` is the English /caio, `../lista-de-verificacion` is the Spanish checklist.

The English home and product pages are indexed with their Spanish twins. The build writes their `hreflang` links automatically. The English conditions page keeps `noindex`.

## The header button and the booking calendar

The header carries the call to action on every page. Its label and its label under 480 px are lines in `_site.txt` (`header-cta-es`, `header-cta-es-short`, and the same with `en`). Every booking button, the header's included, goes to one address: `booking-url:` in `_site.txt`. While that line is empty, they open the e-mail in `header-cta-es-href` / `header-cta-en-href`.

## The gears on a reading screen

`art=gears` in a `steps` or `calculator` block's header (`== 05 · steps · id=recorrido · art=gears ==`) puts the gear engraving behind that light screen too: above the text on a phone, beside it on a wide screen, never under it.

Use `tab:` for a short section tab, `flow-labels:` for three diagram labels separated by |, and `layout=stack` to put a heading above the body.

## Search engines

Only the home page and `/caio`, in Spanish and English, may be indexed (`INDEXED` at the top of `build.py`). The build also writes `robots.txt` and `sitemap.xml` at the top of the site from that list, so the sitemap names exactly the indexed pages. Each needs a `description:` line in its page settings: one sentence that is already on the page or ratified, never new marketing copy. The build writes it as the page's description and its link preview (Open Graph). Every other page, `/solicitud` included, and every preview keeps `noindex`; the build refuses to write a page that breaks this.

## Publishing

Rebuilding changes files on this computer only. Nothing goes live until the change is pushed to the `main` branch, and that needs James's approval each time.

## Conditions and disclaimers

Every condition, footnote of a promise or disclaimer lives in `condiciones.md` (English draft: `en/conditions.md`), never in a title or a main paragraph (D-20261202-12). On a page, link to it: `^ [Condiciones](condiciones#garantia)`.

## The checklist PDF

`ophiasoul-lista-de-verificacion.pdf` is the checklist page printed by headless Chrome. After any change to `lista-de-verificacion.md`:

```bash
cd ~/Code/reLovify/ophiasoul-home && python3 build.py && python3 tools/make_pdf.py
```

## The season

`season: christmas` and `season-until: 2027-01-06` in `_site.txt` show a poinsettia on every call-to-action button and the Christmas share image. `season: off` turns it off; after `season-until` the build leaves it out by itself, and the page removes icons from earlier builds at the end of that day in Mexico City. `tools/make_season.py` cuts the share image from the approved brand file.

Edit `src/site.css` and `src/site.js`. The build removes comments and writes the served copies under `assets/`. The check mode rejects stale copies and comments or internal codes in served CSS and JavaScript.
