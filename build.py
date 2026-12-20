#!/usr/bin/env python3
"""Build the Ophiasoul site from the hand-edited text files in content/.

    python3 build.py              check the text, then write every page
    python3 build.py --check      check only; write nothing
    python3 build.py --help       every option

The order of the blocks in a content file is the order on the page. The build
refuses to write anything while a block breaks a readability rule (the house
register, artifact protocol section 1.2): one idea per block, the point first,
no wall of text, long material split or folded, lines of about 60 to 66
characters at a line height of about 1.7. content/README.md explains how to edit.

Standard library only; runs on Python 3.9 and later.
"""
from __future__ import annotations

import argparse
from fnmatch import fnmatchcase
import html
import json
import math
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from tools.check_page_weight import check_pages

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "assets"
SITE_FILE = CONTENT / "_site.txt"
CSS_FILE = ASSETS / "site.css"
JS_FILE = ASSETS / "site.js"
SRC = ROOT / "src"
PREVIEW = ROOT / "preview"
PRIVATE_NAMES = ("James", "Maru")
STANDALONE_HTML = ("404.html", "solicitud.html", "en/request.html", "cuestionario-clickfocus.html", "questionnaire-joe-sampson.html")
STANDALONE_FORMS = STANDALONE_HTML[1:]   # the four pages with headings and text; 404 takes only the tokens
REQUEST_FORMS = {"solicitud.html": "en/request.html", "en/request.html": "solicitud.html"}   # each form and its twin
# Sizes and gaps a standalone page may not set in its own <style>: they come from the standalone-type block of
# src/site.css, so every page keeps the same headings and spacing.
STANDALONE_OWNED = {
    "h1": "font-size|font-weight|line-height|letter-spacing|margin[a-z-]*",
    "h1 span": "font-size|font-weight|line-height|letter-spacing|margin[a-z-]*",
    "h2": "font-size|font-weight|line-height|letter-spacing|margin[a-z-]*",
    "h3": "font-size|line-height|margin[a-z-]*",
    ".kicker": "font-size|font-weight|line-height|letter-spacing|margin[a-z-]*",
    "p": "margin[a-z-]*|max-width",
    ".q": "margin[a-z-]*|max-width",
    ".step p": "margin[a-z-]*|max-width",
    ".step .q": "margin[a-z-]*|max-width|font-size|font-weight",
    ".mark": "margin[a-z-]*",
    ".panel": "margin[a-z-]*|padding[a-z-]*|max-width",
    ".panel .kicker": "margin[a-z-]*",
    "label": "margin[a-z-]*",
}


def html_flag(source: str, flag: str) -> str:
    """Give <html> a bare attribute once: stamping it again on a rebuilt page leaves one copy."""
    def stamp(match):
        tag = re.sub(rf"\s{flag}(?=[\s>])", "", match[0])
        return tag[:-1] + f" {flag}>"
    return re.sub(r"<html\b[^>]*>", stamp, source, count=1)


def standalone_type_css() -> str:
    """The standalone-type block of src/site.css: the headings and gaps copied into each standalone page."""
    return re.search(r"/\* standalone-type:start \*/(.*?)/\* standalone-type:end \*/",
                     (SRC / "site.css").read_text(encoding="utf-8"), re.S)[1].strip()


def check_standalone_type(name: str, source: str) -> list[str]:
    """A standalone page takes its heading sizes and gaps from the shared block, never from its own rules."""
    errors = []
    for attrs, body in re.findall(r"<style\b([^>]*)>(.*?)</style>", source, re.S) if name in STANDALONE_FORMS else []:
        if re.search(r'\bid="(?:type-system|paragraph-system|logo-system)"', attrs):
            continue
        body = re.sub(r"@media[^{]*\{((?:[^{}]*\{[^{}]*\})*)\s*\}", r"\1", body)
        for selectors, declarations in re.findall(r"([^{}]+)\{([^{}]*)\}", body):
            for selector in (" ".join(sel.split()) for sel in selectors.split(",")):
                owned = STANDALONE_OWNED.get(selector)
                if owned:
                    for prop in re.findall(rf"(?:^|;)\s*({owned})\s*:", declarations):
                        errors.append(f"{name}: `{selector}` sets {prop} itself; it comes from the standalone-type block of src/site.css")
    if name in STANDALONE_FORMS and not re.search(r"<html\b[^>]*\bdata-standalone\b", source):
        errors.append(f"{name}: <html> lacks data-standalone, so the shared headings and gaps do not apply")
    if '<style id="type-system">' not in source:
        errors.append(f"{name}: the shared type-system style is missing; run build.py")
    return errors
FOOTER_TAGLINES = {
    "es": "Tu tiempo vuelve a ser tuyo.  Para estar presente con tu gente.",
    "en": "Your time is yours again. Be there for your loved ones.",
}
FOOTER_LABELS = {
    "Aviso de privacidad": "Privacidad", "Dirección de IA y diseño de sistemas": "Dirección de IA",
    "Quién está detrás": "Conócenos", "Cómo trabajamos": "Metodología",
    "Privacy notice": "Privacy", "AI Systems Leadership and Design": "AI Leadership",
    "Who's behind it": "About us", "Who’s behind it": "About us", "How we work": "Methodology",
}


def shared_footer(source: str, lang: str) -> str:
    def update(match):
        footer = match[0]
        footer = re.sub(r'(<p class="text-note foot-tagline">).*?(</p>)',
                        lambda m: m[1] + FOOTER_TAGLINES[lang] + m[2], footer, flags=re.S)
        return re.sub(r'(<a\b[^>]*>)([^<]+)(</a>)',
                      lambda m: m[1] + FOOTER_LABELS.get(html.unescape(m[2]), m[2]) + m[3], footer)
    return re.sub(r'<(?:footer|div) class="foot"[\s\S]*?(?:</footer>|(?=</body>))', update, source)


def strip_comments(source: str, javascript: bool = False) -> str:
    """Scan literals and comments; keep line breaks for JavaScript ASI.

    Template expressions are scanned recursively so nested literals cannot end
    a template early. A template's complete spelling is retained.
    """
    n = len(source)

    def quoted(i: int, quote: str) -> int:
        i += 1
        while i < n:
            if source[i] == "\\":
                i += 2
            elif source[i] == quote:
                return i + 1
            else:
                i += 1
        raise ValueError("Unterminated quoted literal")

    def regex_end(i: int) -> int:
        i += 1
        bracket = False
        while i < n:
            c = source[i]
            if c == "\\":
                i += 2
                continue
            if c == "[":
                bracket = True
            elif c == "]":
                bracket = False
            elif c == "/" and not bracket:
                i += 1
                while i < n and source[i].isalpha():
                    i += 1
                return i
            i += 1
        raise ValueError("Unterminated regular-expression literal")

    def template_end(i: int) -> int:
        i += 1
        while i < n:
            if source[i] == "\\":
                i += 2
            elif source[i] == "`":
                return i + 1
            elif source.startswith("${", i):
                _, i = scan(i + 2, True)
            else:
                i += 1
        raise ValueError("Unterminated template literal")

    def scan(i: int, expression: bool = False) -> tuple[str, int]:
        out = []
        previous = ""
        expect_operand = True
        pending_function = None
        parens = []
        braces = []
        while i < n:
            start = i
            c = source[i]
            if source.startswith("/*", i) or (javascript and source.startswith("//", i)):
                if source[i + 1] == "*":
                    end = source.find("*/", i + 2)
                    if end < 0:
                        raise ValueError("Unterminated block comment")
                    i = end + 2
                else:
                    i += 2
                    while i < n and source[i] not in "\r\n\u2028\u2029":
                        i += 1
                out.append(" " + "".join(ch for ch in source[start:i] if ch in "\r\n\u2028\u2029"))
                continue
            if c in "\"'":
                i = quoted(i, c)
                expect_operand = False
                previous = "literal"
            elif javascript and c == "`":
                i = template_end(i)
                expect_operand = False
                previous = "literal"
            elif javascript and c == "/" and expect_operand:
                i = regex_end(i)
                expect_operand = False
                previous = "literal"
            elif javascript and (c.isalpha() or c in "_$" or c.isdigit()):
                i += 1
                while i < n and (source[i].isalnum() or source[i] in "_$"):
                    i += 1
                word = source[start:i]
                if word == "function":
                    pending_function = previous not in {"", ";", "block-close", "{", "export", "default"}
                previous = word
                expect_operand = previous in {"return", "throw", "case", "delete", "void", "typeof", "new", "in", "of", "yield", "await", "else", "do", "instanceof"}
            elif javascript and c == "(":
                if pending_function is not None:
                    parens.append(("function", pending_function))
                    pending_function = None
                else:
                    parens.append(("control", previous in {"if", "while", "for", "with", "switch", "catch"}))
                expect_operand = True
                previous = c
                i += 1
            elif javascript and c == ")":
                kind, value = parens.pop() if parens else ("control", False)
                expect_operand = value if kind == "control" else True
                previous = ("function-expression-close" if value else "function-declaration-close") if kind == "function" else ("control-close" if value else c)
                i += 1
            elif javascript and c == "{":
                braces.append(previous in {"", ";", "block-close", "control-close", "function-declaration-close", ")", "else", "do", "try", "finally"})
                expect_operand = True
                previous = c
                i += 1
            elif javascript and c == "}":
                if expression and not braces:
                    return "".join(out), i + 1
                expect_operand = braces.pop() if braces else True
                previous = "block-close" if expect_operand else "value-close"
                i += 1
            else:
                i += 1
                if javascript and not c.isspace():
                    token = source[start:i + 1]
                    if token in {"++", "--", "=>"}:
                        i += 1
                        expect_operand = token == "=>"
                        previous = token
                    else:
                        expect_operand = c not in "] ."  # division follows a value or property
                        previous = c
            out.append(source[start:i])
        if expression:
            raise ValueError("Unterminated template expression")
        return "".join(out), i

    return scan(0)[0]


def planned_assets() -> dict[Path, str]:
    from tools.hero_geometry import serialized_geometry
    files = {ASSETS / name: strip_comments((SRC / name).read_text(encoding="utf-8"), name.endswith(".js"))
             for name in ("site.css", "site.js")}
    files[ASSETS / "site.js"] = files[ASSETS / "site.js"].replace(
        "var matrix = null;", "var matrix = " + serialized_geometry() + ";", 1)
    symbols = []
    for slug, _ in LOGOS:
        viewbox, paths = logo_drawing(slug)
        symbols.append(f'<symbol id="logo-{slug}" viewBox="{viewbox}">{paths}</symbol>')
    files[ASSETS / "logos.svg"] = '<svg xmlns="http://www.w3.org/2000/svg">\n' + "\n".join(symbols) + '\n</svg>\n'
    return files


VENDOR_LOGOS = list(zip(
    "anthropic openai googlegemini github vercel supabase cloudflare hetzner huggingface ollama grok".split(),
    ["Anthropic", "OpenAI", "Google Gemini", "GitHub", "Vercel", "Supabase", "Cloudflare", "Hetzner", "Hugging Face", "Ollama", "Grok"]))

CERTIFICATION_LOGOS = list(zip(
    "utaustin anthropic openai microsoft google nvidia salesforce linuxfoundation databricks mongodb neo4j sap huggingface hp hubspot kaggle make langchain alibabacloud semrush".split(),
    ["UT Austin", "Anthropic", "OpenAI", "Microsoft", "Google", "NVIDIA", "Salesforce", "Linux Foundation", "Databricks", "MongoDB", "Neo4j", "SAP", "Hugging Face", "HP", "HubSpot", "Kaggle", "Make", "LangChain", "Alibaba Cloud", "Semrush"]))

LOGOS = VENDOR_LOGOS + [logo for logo in CERTIFICATION_LOGOS
                        if logo[0] not in {slug for slug, _ in VENDOR_LOGOS}]


def logo_drawing(slug: str) -> tuple[str, str]:
    source = (ASSETS / "logos" / (slug + ".svg")).read_text(encoding="utf-8")
    return re.search(r'\bviewBox="([^"]+)"', source)[1], "".join(re.findall(r'<path\b[^>]*/>', source))


def logo_strip(lang: str, assets: str = "assets/", certifications: bool = False) -> str:
    logos = []
    for slug, name in CERTIFICATION_LOGOS if certifications else VENDOR_LOGOS:
        viewbox, _ = logo_drawing(slug)
        svg = (f'<svg viewBox="{viewbox}" aria-hidden="true" focusable="false" fill="currentColor">'
               f'<use href="{assets}logos.svg#logo-{slug}"/></svg>')
        logos.append(f'<span class="logo-item" data-logo="{slug}">{svg}<span class="logo-name">{html.escape(name)}</span></span>')
    row = "\n".join(logos)
    if certifications:
        strip_id = "certifications"
        heading = "Education and certifications" if lang == "en" else "Formación y certificaciones"
        pause = "Pause the certifications carousel" if lang == "en" else "Pausar el carrusel de certificaciones"
    else:
        strip_id = "work-with"
        home = parse_page(CONTENT / ("en/home.md" if lang == "en" else "home.md"))
        controls = next(b["items"] for b in home["blocks"] if b["options"].get("id") == strip_id)
        heading = html.escape(next(it["text"] for it in controls if it["type"] == "title"))
        pause = html.escape(next(it["text"] for it in controls if it["type"] == "carousel-pause"), quote=True)
    return (f'<section class="logo-strip" id="{strip_id}" aria-label="{heading}"><div class="wrap"><h2 class="label" id="{strip_id}-title">{heading}</h2></div>'
            f'<div class="logo-controls"><div class="logo-clip" tabindex="0" role="region" aria-labelledby="{strip_id}-title"><div class="logo-scroll"><div class="logo-row">\n{row}\n</div>'
            f'<div class="logo-row" aria-hidden="true">\n{row}\n</div></div></div>'
            f'<button class="logo-toggle" type="button" aria-pressed="false" aria-label="{pause}"><svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true" focusable="false"><path class="i-pause" d="M3 2v8M9 2v8" fill="none" stroke="currentColor" stroke-width="2"/><path class="i-play" d="M3 1l8 5-8 5z" fill="currentColor"/></svg></button></div></section>')


def check_served_assets(files: dict[Path, str]) -> list[str]:
    errors = []
    for notice in ("logos/NOTICE.txt", "vendor/NOTICE.txt"):
        if not (ASSETS / notice).is_file():
            errors.append(f"Missing assets/{notice}")
    for path in sorted(set(ASSETS.rglob("*")) | files.keys()):
        if path.suffix not in (".css", ".js"):
            continue
        source = files[path] if path in files else path.read_text(encoding="utf-8")
        if strip_comments(source, path.suffix == ".js") != source:
            errors.append(f"{path.relative_to(ROOT)} contains a comment")
        if path.parent == ASSETS / "vendor" and "sourceMappingURL" in source:
            errors.append(f"{path.relative_to(ROOT)} contains a source map reference")
        if re.search(r"D-\d{8}-\d+|GR-\d+|FL-\d+", source):
            errors.append(f"{path.relative_to(ROOT)} contains an internal code")
        if any(re.search(rf"\b{re.escape(name)}\b", source) for name in PRIVATE_NAMES):
            errors.append(f"{path.relative_to(ROOT)} contains a private name")
    return errors


def check_home_html(source: str) -> list[str]:
    errors = []
    expected = ["b01", "work-with", "personas", "recorrido", "nosotros", "paquetes", "preguntas", "agenda"]
    if re.findall(r'<section\b[^>]*\bid="([^"]+)"', source) != expected:
        errors.append("home section order differs from the approved structure")
    # the FAQ is counted in the page body; the header's one disclosure is the menu
    body = source.split("<main", 1)[-1].split("</main>", 1)[0]
    if len(re.findall(r'<details\b', source)) != len(re.findall(r'<details\b', body)) + 1 or '<details class="menu">' not in source:
        errors.append("home needs exactly one header menu disclosure")
    for pattern, count, name in ((r'<h1\b', 1, "h1"), (r'<details\b', 7, "FAQ items"),
                                 (r'<summary\b', 7, "FAQ summaries"), (r'<button\b[^>]*\bdata-tag=', 9, "tag buttons"),
                                 (r'<button\b[^>]*class="logo-toggle"', 1, "carousel toggle"),
                                 (r'<a\b[^>]*class="cta hero-cta"', 1, "hero CTA"),
                                 # James: "it should just be a little light spark along the rim."
                                 (r'<span class="cta-glow" aria-hidden="true"></span>', 0, "hero glow"),
                                 (r'<svg class="ml-prog"', 6, "progress drawings"),
                                 (r'<svg class="outcome-icon', 3, "outcome icons"),
                                 (r'<svg class="capability-icon"', 9, "capability icons"),
                                 (r'<button[^>]+class="outcome-toggle"', 0, "outcome controls"),
                                 (r'<article class="outcome-card float-card"', 3, "always-visible outcome cards")):
        if len(re.findall(pattern, body if name in ("FAQ items", "FAQ summaries") else source)) != count:
            errors.append(f"home needs {count} {name}")
    if 'id="tagpanel" aria-live="polite"' not in source:
        errors.append("home tag panel needs polite live updates")
    if 'class="logo-clip" tabindex="0" role="region" aria-labelledby="work-with-title"' not in source:
        errors.append("home carousel viewport needs keyboard focus and a label")
    for tag in re.findall(r'<button\b[^>]*>', source):
        if 'data-tag=' in tag or 'class="logo-toggle"' in tag:
            if not re.search(r'aria-pressed="(?:true|false)"', tag):
                errors.append("home toggle controls need aria-pressed")
    if re.search(r'section-tabs|band-ground|log-tick|log-bar|class="fill"|href="[^\"]+\.pdf', source):
        errors.append("home contains a removed feature")
    return errors


def check_html_placeholders(files: dict[Path, str]) -> list[str]:
    """Reject unfinished copy in HTML text and attributes, including entities."""
    placeholder = re.compile(
        r"\[(?:[^\[\]]*\bto\s+approve\b[^\[\]]*\]|TODO|TBD|placeholder)", re.I)
    return [f"{path.relative_to(ROOT)} contains unapproved placeholder text"
            for path, source in files.items()
            if path.suffix == ".html" and placeholder.search(html.unescape(source))]


VOICE_FILE = CONTENT / "VOICE.md"
GREETING_WORD = r"(?:Hola|Hi|Hello|Dear|Querid[oa]s?|Estimad[oa]s?)\b"
GREETING_ALONE = re.compile(GREETING_WORD + r"[^.:!?<]{0,40}[:,.!]?", re.I)   # «Hola, Manuel:» or "Hi Joe," and nothing else


def voice_words() -> list[tuple[str, str, tuple[str, ...]]]:
    """The refused words of content/VOICE.md: (word, reason, pages where it is allowed)."""
    text = VOICE_FILE.read_text(encoding="utf-8")
    section = text.split("## Words the build refuses", 1)[1]
    out = []
    for word, rest in re.findall(r"(?m)^- `([^`]+)` — (.*)$", section):
        reason, _, allowed = rest.partition(" except on ")
        out.append((word, reason.strip(), tuple(allowed.split())))
    if not out:
        sys.exit("build.py: content/VOICE.md lists no refused words")
    return out


def visible_text(source: str) -> str:
    """The words a reader sees or hears: text and alt/aria labels, without scripts, styles or markup."""
    source = re.sub(r"<(script|style)\b.*?</\1>", " ", source, flags=re.S | re.I)
    labels = " ".join(re.findall(r'\b(?:alt|aria-label|placeholder|title)="([^"]*)"', source))
    return html.unescape(re.sub(r"<[^>]+>", " ", source) + " " + labels)


def check_voice(name: str, source: str, words: list) -> list[str]:
    """The tone and letter rules of content/VOICE.md that a machine can check."""
    errors = []
    text = visible_text(source)
    for word, reason, allowed in words:
        if name in allowed:
            continue
        if re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", text, re.I):
            errors.append(f"{name} says \u201c{word}\u201d: {reason} (content/VOICE.md)")
    for paragraph in re.findall(r"<p\b[^>]*>(.*?)</p>", source, re.S):
        words_seen = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", paragraph)).split())
        if re.match(GREETING_WORD, words_seen, re.I) and not GREETING_ALONE.fullmatch(words_seen):
            errors.append(f"{name}: the greeting runs into the letter (\u201c{words_seen[:40]}\u2026\u201d); "
                          "put the greeting in a paragraph of its own (content/VOICE.md)")
    levels = [int(level) for level in re.findall(r"<h([1-6])\b", source)]
    if levels.count(1) > 1:
        errors.append(f"{name} has {levels.count(1)} h1 headings; a page has one")
    for before, after in zip(levels, levels[1:]):
        if after > before + 1:
            errors.append(f"{name} jumps from an h{before} to an h{after}; headings go in order (content/VOICE.md)")
            break
    return errors


def check_served_html() -> list[str]:
    """Check public HTML, including hand-written pages, using Pages exclusions."""
    excludes = []
    in_exclude = False
    for line in (ROOT / "_config.yml").read_text(encoding="utf-8").splitlines():
        if re.match(r"^exclude:\s*(?:#.*)?$", line):
            in_exclude = True
        elif line and not line[0].isspace() and not line.startswith("#"):
            in_exclude = False
        elif in_exclude and re.match(r"\s+-\s+", line):
            value = re.sub(r"\s+-\s+", "", line, count=1)
            value = re.split(r"\s+#", value, maxsplit=1)[0].strip().strip("\"'").strip("/")
            excludes.append(value)

    errors = []
    words = voice_words()
    sprite = ASSETS / "logos.svg"
    symbol_ids = re.findall(r'<symbol\b[^>]*\bid="([^"]+)"', sprite.read_text(encoding="utf-8")) if sprite.is_file() else []
    if len(symbol_ids) != 28 or set(symbol_ids) != {"logo-" + slug for slug, _ in LOGOS}:
        errors.append("assets/logos.svg must contain 28 logo symbols")
    for retired in ("caio-panel-compare.html", "en/caio-panel-compare.html"):
        if (ROOT / retired).exists():
            errors.append(f"{retired} must not ship")
    for path in sorted(ROOT.rglob("*.html")):
        relative = path.relative_to(ROOT)
        candidates = [relative.as_posix(), *(parent.as_posix() for parent in relative.parents)]
        if any(fnmatchcase(candidate, excluded) for candidate in candidates for excluded in excludes):
            continue
        if path.is_file():
            source = path.read_text(encoding="utf-8")
            errors.extend(check_gears_preload(path, source))
            if path.name == "index.html":
                errors.extend(f"{relative.as_posix()}: {error}" for error in check_home_html(source))
            if relative.as_posix() in STANDALONE_HTML:
                errors.extend(check_standalone_type(relative.as_posix(), source))
            errors.extend(check_voice(relative.as_posix(), source, words))
            if re.search(r"D-\d{8}-\d+|GR-\d+|FL-\d+", source):
                errors.append(f"{relative.as_posix()} contains an internal code")
            strips = re.findall(r'<section class="logo-strip".*?</section>', source, re.S)
            if not strips:
                errors.append(f"{relative.as_posix()} has no logo strip")
            for strip in strips:
                expected_logos = CERTIFICATION_LOGOS if 'id="certifications"' in strip else VENDOR_LOGOS
                for href in re.findall(r'<use\b[^>]*\bhref="([^"]+)"', strip):
                    target, _, symbol_id = href.partition("#")
                    if (path.parent / target).resolve() != sprite.resolve() or symbol_id not in symbol_ids:
                        errors.append(f"{relative.as_posix()} has an unresolved logo symbol")
                rows = re.findall(r'<div class="logo-row"([^>]*)>(.*?)</div>', strip, re.S)
                if '<title>' in strip or len(rows) != 2 or rows[0][0] or rows[1][0] != ' aria-hidden="true"':
                    errors.append(f"{relative.as_posix()} has invalid logo rows or titles")
                for _, row in rows:
                    if re.search(r'<path\b', row):
                        errors.append(f"{relative.as_posix()} contains inline logo paths")
                    items = re.findall(r'<span class="logo-item" data-logo="[a-z0-9]+">(<svg\b[^>]*>.*?</svg>)<span class="logo-name">([^<]*)</span></span>', row, re.S)
                    if ([html.unescape(name) for _, name in items] != [name for _, name in expected_logos]
                            or len(re.findall(r'<svg\b', row)) != len(expected_logos)
                            or row.count('class="logo-item"') != len(expected_logos)
                            or row.count('class="logo-name"') != len(expected_logos)):
                        errors.append(f"{relative.as_posix()} has invalid logo items or names")
                    for (slug, _), (svg, _) in zip(expected_logos, items):
                        tag = svg.split('>', 1)[0]
                        if 'fill="currentColor"' not in tag or 'aria-hidden="true"' not in tag or 'focusable="false"' not in tag or re.search(r'\s(?:role|aria-label)=', tag):
                            errors.append(f"{relative.as_posix()} has invalid decorative logo attributes")
                        hrefs = re.findall(r'<use\b[^>]*\bhref="([^"]+)"', svg)
                        expected = posixpath.relpath("assets/logos.svg", relative.parent.as_posix()) + "#logo-" + slug
                        if hrefs != [expected]:
                            errors.append(f"{relative.as_posix()} has an invalid logo reference")
            if "<!--" in source:
                errors.append(f"{relative.as_posix()} contains an HTML comment")
            if any(re.search(rf"\b{re.escape(name)}\b", source) for name in PRIVATE_NAMES):
                errors.append(f"{relative.as_posix()} contains a private name")
            if re.search(r"\son[a-z]+\s*=", source):
                errors.append(f"{relative.as_posix()} contains an inline event handler")
            for tag in ("style", "script"):
                for inline_source in re.findall(rf"<{tag}\b[^>]*>(.*?)</{tag}>", source, re.S):
                    if strip_comments(inline_source, tag == "script") != inline_source:
                        errors.append(f"{relative.as_posix()} contains an inline {tag} comment")
    return errors

GROUNDS = ("light", "dark", "mix")   # mix: the first and last screens on obsidian, the reading screens light
# The mark fills 86 % of its square, the house standard size "like Octasoul and Sophiel" (James and Maru,
# 2026-11-07T21:46Z, D-20261107-04 log), asked for this site in D-20261202-12. Cut from
# brand-assets/ophiasoul/ref/ophiasoul-glyph-metal.png (2048 px): the drawing is kept, only the margin changes.
# The files before this (img-74f46da066.png, img-06a2a52f6e.png) filled about 80 %.
MARK = "img-1e10bae4b7.png"       # ophiasoul-glyph-metal-480 at 86 % fill, transparent
MARK_NAV = "img-9a1d95c33d.png"   # the same mark at 128 px, for header and footer
MARK_NAV_WEBP = "img-9a1d95c33d.webp"
MARK_SM = "img-66d46b2fa2.png"    # the same mark at 240 px, for phones at 1x (Taste TS-OPH-26)
MARK_WEBP = "img-1e10bae4b7.webp"
MARK_SM_WEBP = "img-66d46b2fa2.webp"
CHIP = "img-68a74ac78e.png"       # relovify-glyph-metal-64, transparent
# The carousel's background art, cut out by tools/make_gears.py from the ratified A40 source
# (brand-assets/ophiasoul/inbox/ophiasoul-carousel-bg-sunburst-r2-A.png, sha256 51de2f0b0b542744…). No redraw.
GEARS = ("art-gears-light.webp", "art-gears-dark.webp", "art-gears-light-450.webp", "art-gears-dark-450.webp",
         "art-gears-dark-220.webp", "art-gears-dark-220.avif")
HERO_R71 = ("hero-r71.webp", "hero-r71.avif", "hero-r71-600.webp", "hero-r71-600.avif")
ART_VALUES = ("on", "off")
# The season decorates every CTA and keeps its share image for link previews. After `season-until` the build
# leaves both out; the page's script removes icons from pages built before the cutoff.
SEASONS = {"christmas": ("poinsettia-cta.webp", "season-christmas-share.jpg")}


def season_on(site: dict, today: "date | None" = None) -> str:
    """The season to show today, or ''. `season: off` (or no line) turns it off."""
    from datetime import date
    name = site.get("season", "off").strip()
    if name not in SEASONS:
        return ""
    until = site.get("season-until", "").strip()
    try:
        end = date.fromisoformat(until)
    except ValueError:
        return ""
    return name if (today or date.today()) <= end else ""
KINDS = ("cover", "text", "note", "steps", "calculator", "close", "footer")
NEEDS_TITLE = ("cover", "text", "steps", "calculator", "close")
LAYOUTS = ("screens", "document")
WIDE = ("steps", "calculator")   # kinds whose content runs the full width under the title

# ── readability limits (protocol §1.2). Change a number here, never per page. ──
LIMITS = {
    "title_words": 20,          # a block's title states its point; a title is not a paragraph
    "subhead_words": 35,        # a subhead (a checklist question) is one question
    "lead_words": 50,           # the first paragraph of a block
    "unit_words": 50,           # any one paragraph, list item or card paragraph: more is a wall
    "sentence_words": 35,       # one sentence
    "run_paragraphs": 3,        # paragraphs in a row with nothing between them
    "prose_words": 120,         # paragraph words a block shows before the rest must fold
    "block_words": 150,         # every word a block shows (folds not counted): about two phone screens
    "list_items": 8,            # items in one list
    "subheads": 3,              # subheads in one block
    "note_paragraphs": 2,       # a block with no title is a short note
    "word_chars": 34,           # one unbroken word: longer overflows a phone line
    "measure_min": 60,          # characters per line the stylesheet's measure must give
    "measure_max": 66,
    "line_height_min": 1.65,    # reading text: about 1.7
    "line_height_max": 1.8,
}
# The ceiling for text that is allowed to run long: a legal notice (`register: legal` in the page settings) and a
# block that keeps its live wording (`long=allowed` in its header). Both are listed by every --check.
LONG_LIMITS = {
    "subhead_words": 45,
    "lead_words": 60,
    "unit_words": 70,
    "sentence_words": 60,
    "prose_words": 150,
    "block_words": 300,         # 260 until 2026-11-29: the notice's data list gained the site-forms entry that
                                # D-20261129-02 requires, and a legal disclosure is never split under a heading of ours
    "subheads": 4,
}
REGISTERS = ("legal",)
GATES = ("interactive", "document")
META_KEYS = ("output", "lang", "title", "layout", "scope", "gate", "register", "description", "alt")
# The other language of a page (`alt:` in its settings, the output of its twin, as `en/index.html`). The header's
# language switch links to it; a page with no twin links to the other language's home. English pages live in
# content/en/ and are built to en/. The home and product pages are indexed in both languages.
LANG_HOME = {"es": "index.html", "en": "en/index.html"}
# D-20261210-02 · Ophiasoul site pages stay as synchronized Spanish and English twins.
# This set may only shrink. Remove a page as soon as its twin exists.
PENDING_TWINS = set()
LANG_NAMES = {"es": ("ES", "Español", "Idioma"), "en": ("EN", "English", "Language")}
# The language switch shows flags (James, D-20261202-12: «like a flag, so it's more visual»; the Mexican flag for
# Spanish, the American flag for English, as he asked in R2 of D-20261202-01). Drawn here, not emoji: emoji flags
# show as two letters on Windows. A 3:2 box; the name of the language is read out (visually hidden text).
FLAGS = {
    "es": ('<svg class="flag" viewBox="0 0 30 20" aria-hidden="true" focusable="false">'
           '<rect width="10" height="20" fill="var(--flag-mx-green)"/><rect x="10" width="10" height="20" fill="var(--flag-white)"/>'
           '<rect x="20" width="10" height="20" fill="var(--flag-mx-red)"/>'
           '<circle cx="15" cy="10" r="3.2" fill="var(--flag-mx-emblem)"/><path d="M12.3 11.6q2.7 2.4 5.4 0" stroke="var(--flag-mx-wreath)" '
           'stroke-width="1.1" fill="none"/></svg>'),
    "en": ('<svg class="flag" viewBox="0 0 30 20" aria-hidden="true" focusable="false">'
           '<rect width="30" height="20" fill="var(--flag-white)"/>'
           + "".join(f'<rect y="{i * 20 / 13 * 2:.3f}" width="30" height="{20 / 13:.3f}" fill="var(--flag-us-red)"/>' for i in range(7))
           + '<rect width="12" height="10.77" fill="var(--flag-us-blue)"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="0.7" fill="var(--flag-white)"/>' for y in (2.2, 5.4, 8.6) for x in (2, 5, 8, 11) if not (y == 5.4 and x == 11))
           + '</svg>'),
}
# The only pages search engines may index, and only as published (never the previews). Every other page keeps
# `noindex`, /solicitud included. An indexed page needs `description:`, one sentence already on the page or ratified.
INDEXED = ("index.html", "caio.html", "en/index.html", "en/caio.html")
SITE_URL = "https://ophiasoul.ai/"
# Stylesheet rules that set reading text: each must take its line height from the --lh-read token.
READING_RULES = ("body", ".small", "h3", ".field label", ".hint", ".res .k", ".foot")
DARK_RULING_RE = re.compile(r"^D-\d{8}-\d{2}$")

# Only UI keys live here. Each page reads its own market dataset.
CALCULATOR_LOCALES = {"es": "es-MX", "en": "en-US"}
CALC_DEPARTMENT_KEYS = ("management", "admin", "sales", "service", "operations", "hr", "it")
CALC_LABELS = ("segment", "people-unit", "cost-unit", "people-hint", "cost-hint", "include",
               "decrease", "increase", "team-hours", "department", "people", "cost", "repetitive",
               "saved", "technical", "realistic", "month-hours", "month-value", "year-value",
               *CALC_DEPARTMENT_KEYS)


def calculator_data_path(lang: str) -> Path:
    return CONTENT / "data" / f"calculator-{CALCULATOR_LOCALES[lang]}.json"


def load_calculator_data(lang: str) -> dict:
    path = calculator_data_path(lang)
    data = json.loads(path.read_text(encoding="utf-8"))
    if data["locale"] != CALCULATOR_LOCALES[lang] or data["status"] not in ("final", "placeholder"):
        raise ValueError(f"{path.relative_to(ROOT)}: invalid locale or status")
    return data

# A block header: `== 03 · text ==`, with options after the kind: `== 03 · text · id=nombre · long=allowed ==`.
# The separator (· or - or |) has a space on each side, so a name may hold a hyphen.
HEADER_RE = re.compile(r"^==\s*(\d+)\s+(?:·|-|\|)\s+([a-z]+)((?:\s+(?:·|-|\|)\s+(?:[a-z]+=[^\s·|=]+|float))*)\s*==\s*$")
OPTION_RE = re.compile(r"(?:·|-|\|)\s+([a-z]+)(?:=([^\s·|=]+))?")
OPTION_KEYS = ("id", "long", "art", "screens", "layout", "float")   # screens=1|2: desktop minimum; phones keep natural height
ID_RE = re.compile(r"^[a-z][a-z0-9-]*$")
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
KEY_RE = re.compile(r"(?<!\*)\*[^*\s][^*]*\*(?!\*)")   # *a key phrase*, not **strong**
SPECIAL_RE = re.compile(r"^(#{1,3} |- |\d+\. |>|\^\^ |\^\? |\^ |! |\+\+\+|==|%%|label:|calc |field |result |weeks:|pill:|of:|tab:|flow-labels:|mid-focus:|package:|package-note:|answer:|legend:|outcome:|phase:|tag:|mark-alt:|carousel-pause:)")


class Problem:
    def __init__(self, page: str, block: str, rule: str, message: str):
        self.page, self.block, self.rule, self.message = page, block, rule, message

    def __str__(self) -> str:
        where = (self.page if "/" in self.page else f"{self.page}.md") + (f", block {self.block}" if self.block else "")
        return f"  [{self.rule}] {where}: {self.message}"


# ───────────────────────────── parsing ─────────────────────────────

def plain(text: str) -> str:
    """The words a reader sees: links keep their text, marks are dropped."""
    text = LINK_RE.sub(lambda m: m.group(1), text)
    return text.replace("**", "").replace("*", "")


def words(text: str) -> int:
    return len(plain(text).split())


def parse_site() -> dict:
    site = {"ground": "light"}
    if SITE_FILE.exists():
        for raw in SITE_FILE.read_text(encoding="utf-8").splitlines():
            line = raw.split("#", 1)[0].strip()
            if ":" in line:
                key, value = line.split(":", 1)
                site[key.strip()] = value.strip()
    return site


def parse_page(path: Path) -> dict:
    """A content file → {'name', 'meta', 'blocks', 'errors'}; parse errors are collected, not raised."""
    name = path.stem
    lines = path.read_text(encoding="utf-8").splitlines()
    errors: list[tuple[str, str, str]] = []   # (block, rule, message)
    meta: dict[str, str] = {}
    i = 0
    if lines and lines[0].strip() == "---":
        i = 1
        while i < len(lines) and lines[i].strip() != "---":
            if ":" in lines[i]:
                key, value = lines[i].split(":", 1)
                meta[key.strip()] = value.strip()
            elif lines[i].strip():
                errors.append(("", "structure", f"line {i + 1}: a line in the page settings needs the form `name: value`"))
            i += 1
        i += 1
    else:
        errors.append(("", "structure", "the file must start with its page settings between two `---` lines"))

    blocks: list[dict] = []
    current = None
    for n in range(i, len(lines)):
        line = lines[n].rstrip()
        m = HEADER_RE.match(line)
        if m:
            options = dict((k, v.strip()) for k, v in OPTION_RE.findall(m.group(3)))
            current = {"number": m.group(1), "kind": m.group(2), "options": options, "lines": [], "line_no": n + 1}
            blocks.append(current)
        elif line.startswith("=="):
            errors.append(("", "structure", f"line {n + 1}: `{line}` is not a block header; write it like `== 03 · text ==`"))
        elif current is None:
            if line.strip():
                errors.append(("", "structure", f"line {n + 1}: text before the first block header"))
        else:
            current["lines"].append(line)

    for block in blocks:
        block["items"] = parse_body(block["lines"], block["number"], errors)
    return {"name": name, "path": path, "meta": meta, "blocks": blocks, "errors": errors}


def parse_body(lines: list[str], number: str, errors: list) -> list[dict]:
    """Block lines → a list of items, in order."""
    items: list[dict] = []
    i, n = 0, len(lines)

    def gather(start: int) -> tuple[str, int]:
        """Join a paragraph that was wrapped over several lines."""
        parts = [lines[start].strip()]
        j = start + 1
        while j < n and lines[j].strip() and not SPECIAL_RE.match(lines[j].strip()):
            parts.append(lines[j].strip())
            j += 1
        return " ".join(parts), j

    while i < n:
        line = lines[i].strip()
        if not line or line.startswith("%%"):
            i += 1   # `%%` starts a note for editors: never shown, never built
        elif line.startswith(">>short:"):
            short = line[len(">>short:"):].strip()
            if not items or items[-1]["type"] != "button":
                errors.append((number, "structure", "a `>>short:` line gives the phone label of the button on the line just above it; put it right under a `>>` line"))
            elif not short or LINK_RE.search(short):
                errors.append((number, "structure", "a `>>short:` line needs plain words, no link: `>>short: Platiquemos`"))
            else:
                items[-1]["short"] = short
            i += 1
        elif line.startswith("+++"):
            summary = line[3:].strip()
            anchor = re.search(r"\s+\{#([a-z][a-z0-9-]*)\}$", summary)
            if anchor:
                summary = summary[:anchor.start()]
            j = i + 1
            inner: list[str] = []
            while j < n and lines[j].strip() != "+++":
                inner.append(lines[j])
                j += 1
            if j >= n:
                errors.append((number, "structure", "a `+++` collapsible section is opened and never closed with a line that is only `+++`"))
            if not summary:
                errors.append((number, "structure", "a `+++` collapsible section needs its visible label on the opening line, like `+++ Reference`"))
            fold = {"type": "fold", "summary": summary, "items": parse_body(inner, number, errors)}
            if anchor:
                fold["id"] = anchor[1]
            items.append(fold)
            i = j + 1
        elif line.startswith("### "):
            text, i = gather(i)
            items.append({"type": "subhead", "text": text[4:].strip()})
        elif line.startswith("## "):
            text, i = gather(i)
            items.append({"type": "title", "level": 2, "text": text[3:].strip()})
        elif line.startswith("# "):
            text, i = gather(i)
            items.append({"type": "title", "level": 1, "text": text[2:].strip()})
        elif line.startswith("label:"):
            items.append({"type": "label", "text": line[6:].strip()})
            i += 1
        elif line.startswith(("tab:", "flow-labels:", "mid-focus:", "mark-alt:", "carousel-pause:")):
            text, i = gather(i)
            key, value = text.split(":", 1)
            items.append({"type": key, "text": value.strip()})
        elif line.startswith(("outcome: ", "phase: ", "tag: ")):
            key, value = line.split(": ", 1)
            values = value.split(" :: ")
            if len(values) not in ((3, 4) if key == "outcome" else (3,)):
                errors.append((number, "structure", f"invalid {key} directive"))
            items.append({"type": key, "values": values})
            i += 1
        elif line.startswith("contact: "):
            text, href = line[9:].split(" :: ", 1)
            items.append({"type": "contact", "text": text, "href": href})
            i += 1
        elif line.startswith("- vs: "):
            pairs = []
            while i < n and lines[i].strip().startswith("- vs: "):
                text, i = gather(i)
                before, sep, after = text[6:].partition(" :: ")
                if not sep or not before or not after:
                    errors.append((number, "structure", "a contrast needs '- vs: before :: after'"))
                pairs.append((before.strip(), after.strip()))
            items.append({"type": "contrasts", "pairs": pairs})
        elif line.startswith("package: "):
            cards = []
            while i < n and lines[i].strip().startswith(("package: ", "package-note: ")):
                text, i = gather(i)
                if text.startswith("package-note: "):
                    if not cards or cards[-1].get("note"):
                        errors.append((number, "structure", "a package note belongs after one package"))
                    else:
                        cards[-1]["note"] = text[14:].strip()
                    continue
                title, sep, body = text[9:].partition(" :: ")
                body, button_sep, button = body.partition(" :: ")
                if not sep or not title or not body:
                    errors.append((number, "structure", "a package needs 'package: name :: text'"))
                cards.append({"title": title.strip(), "text": body.strip(), "button": button.strip()})
            items.append({"type": "packages", "cards": cards})
        elif line.startswith(("answer: ", "legend: ")):
            text, i = gather(i)
            key, value = text.split(": ", 1)
            items.append({"type": "answer" if key == "answer" else "para", "text": value,
                          "style": "checklist-legend" if key == "legend" else ""})
        elif line.startswith("pill:"):
            items.append({"type": "pill", "text": line[5:].strip()})
            i += 1
        elif line.startswith("weeks:"):
            items.append({"type": "weeks", "text": line[6:].strip()})
            i += 1
        elif line.startswith("calc "):
            key, sep, text = line[5:].partition(":")
            if not sep:
                errors.append((number, "structure", "a calculator label needs `calc name: text`"))
            items.append({"type": "calc-label", "id": key.strip(), "text": text.strip()})
            i += 1
        elif line.startswith("of:"):         # the word between two numbers on a dial: `of: de` → «240 h de 960 h»
            items.append({"type": "of", "text": line[3:].strip()})
            i += 1
        elif line.startswith("field ") or line.startswith("result "):
            kind, rest = line.split(" ", 1)
            if ":" not in rest:
                errors.append((number, "structure", f"`{line}` needs the form `{kind} name: text`"))
                i += 1
                continue
            key, value = rest.split(":", 1)
            parts = [p.strip() for p in value.split("|")]
            item = {"type": kind, "id": key.strip(), "label": parts[0]}
            if kind == "field":
                item["value"] = parts[1] if len(parts) > 1 else "0"
                item["hint"] = parts[2] if len(parts) > 2 else ""
            items.append(item)
            i += 1
        elif line.startswith(">> "):
            m = LINK_RE.fullmatch(line[3:].strip())
            if not m:
                errors.append((number, "structure", f"a button line needs one link: `>> [words on the button](address)`; got `{line}`"))
            else:
                items.append({"type": "button", "text": m.group(1), "href": m.group(2)})
            i += 1
        elif line.startswith(">"):
            paras, buf = [], []
            while i < n and lines[i].strip().startswith(">"):
                inner_line = lines[i].strip()[1:].strip()
                if inner_line:
                    buf.append(inner_line)
                elif buf:
                    paras.append(" ".join(buf))
                    buf = []
                i += 1
            if buf:
                paras.append(" ".join(buf))
            items.append({"type": "card", "paras": paras})
        elif line.startswith("- ") or re.match(r"^\d+\. ", line):
            ordered = not line.startswith("- ")
            marker = re.compile(r"^\d+\. ") if ordered else re.compile(r"^- ")
            entries: list[str] = []
            while i < n and marker.match(lines[i].strip()):
                text, i = gather(i)
                entries.append(marker.sub("", text, count=1).strip())
            if not ordered and all(" :: " in e for e in entries):
                pairs = [tuple(part.strip() for part in e.split(" :: ", 1)) for e in entries]
                items.append({"type": "pairs", "pairs": pairs})
            else:
                items.append({"type": "list", "ordered": ordered, "entries": entries})
        elif line.startswith("^^ "):   # terms and legal notes: small, in the body ink (Taste TS-OPH-7)
            text, i = gather(i)
            items.append({"type": "para", "text": text[3:].strip(), "style": "terms"})
        elif line.startswith("^? "):   # small print shown only while the booking buttons open the e-mail
            text, i = gather(i)
            items.append({"type": "para", "text": text[3:].strip(), "style": "small", "mail_only": True})
        elif line.startswith("^ "):
            text, i = gather(i)
            items.append({"type": "para", "text": text[2:].strip(), "style": "small"})
        elif line.startswith("! "):
            text, i = gather(i)
            items.append({"type": "para", "text": text[2:].strip(), "style": "statement"})
        else:
            text, i = gather(i)
            items.append({"type": "para", "text": text, "style": ""})
    return items


# ───────────────────────────── checks ─────────────────────────────

def sentences(text: str) -> list[str]:
    return [s for s in re.split(r"(?<=[.!?»])\s+(?=[A-ZÁÉÍÓÚÑ¿¡«])", plain(text)) if s.strip()]


def measure_chars() -> tuple[float, str]:
    """Characters per line the stylesheet's reading measure gives, from its own two tokens."""
    css = (SRC / "site.css").read_text(encoding="utf-8")
    m_measure = re.search(r"--measure:\s*([\d.]+)rem", css)
    m_char = re.search(r"--char-em:\s*([\d.]+)", css)
    m_body = re.search(r"--fs-body:\s*([\d.]+)rem", css)
    if not (m_measure and m_char and m_body):
        return 0.0, "assets/site.css must declare --measure (rem), --char-em and --fs-body (rem)"
    chars = float(m_measure.group(1)) / (float(m_body.group(1)) * float(m_char.group(1)))
    return chars, ""


def check_text_unit(text: str, what: str, block: str, out: list, page: str, lim: dict, key_ok: bool = False) -> None:
    count = words(text)
    if count > lim["unit_words"]:
        out.append(Problem(page, block, "wall-of-text",
                           f"{what} has {count} words; the most is {lim['unit_words']}. Split it into two paragraphs or a list. It starts: «{plain(text)[:60]}…»"))
    for sentence in sentences(text):
        if len(sentence.split()) > lim["sentence_words"]:
            out.append(Problem(page, block, "wall-of-text",
                               f"one sentence in {what} has {len(sentence.split())} words; the most is {lim['sentence_words']}. It starts: «{sentence[:60]}…»"))
    for token in plain(text).split():
        if len(token) > lim["word_chars"] and "-" not in token and "/" not in token:
            out.append(Problem(page, block, "line-length",
                               f"«{token[:40]}» is {len(token)} characters with no break; it overflows a phone line"))
    if not key_ok and KEY_RE.search(text):
        out.append(Problem(page, block, "structure",
                           f"`*words*` (the gold key phrase) belongs in a title or a `! ` statement only; {what} uses it. "
                           f"For stronger words write `**words**`. It starts: «{text[:50]}…»"))


def block_ids(page: dict) -> set[str]:
    def fold_ids(items: list[dict]) -> set[str]:
        ids = set()
        for it in items:
            if it["type"] == "fold":
                if it.get("id"):
                    ids.add(it["id"])
                ids.update(fold_ids(it["items"]))
        return ids
    # a calculator block also carries `#calculator` (its start, where every calculator link lands) and
    # `#calculator-results` (its result card)
    calculator = {"calculator", "calculator-results"} if any(b["kind"] == "calculator" for b in page["blocks"]) else set()
    return {b["options"].get("id") or f"b{b['number']}" for b in page["blocks"] if b["kind"] != "footer"} | calculator | set().union(
        *(fold_ids(b["items"]) for b in page["blocks"]))


def check_page(page: dict, outputs: dict[str, str], anchors: dict[str, set], notes: list) -> list[Problem]:
    """Every readability and structure problem in one page."""
    name = page["name"]
    out = [Problem(name, b, r, m) for b, r, m in page["errors"]]
    meta = page["meta"]
    for key in ("output", "lang", "title", "layout", "scope"):
        if not meta.get(key):
            out.append(Problem(name, "", "structure", f"the page settings need `{key}:`"))
    for key in meta:
        if key not in META_KEYS:
            out.append(Problem(name, "", "structure", f"unknown page setting `{key}:`; the settings are: {', '.join(META_KEYS)}"))
    if meta.get("layout") and meta["layout"] not in LAYOUTS:
        out.append(Problem(name, "", "structure", f"`layout:` is `{meta['layout']}`; use one of: {', '.join(LAYOUTS)}"))
    if meta.get("output") and not re.match(r"^(en/)?[a-z0-9-]+\.html$", meta["output"]):
        out.append(Problem(name, "", "structure", f"`output:` is `{meta['output']}`; use small letters, digits and hyphens, ending in .html"))
    if meta.get("lang") and meta["lang"] not in LANG_HOME:
        out.append(Problem(name, "", "structure", f"`lang:` is `{meta['lang']}`; use one of: {', '.join(LANG_HOME)}"))
    elif meta.get("lang") and meta.get("output") and (meta["output"].startswith("en/") != (meta["lang"] == "en")):
        out.append(Problem(name, "", "structure", "an English page is built to en/ (`output: en/…`), and only an English page"))
    if meta.get("alt") and target_key("", meta["alt"][:-5] if meta["alt"].endswith(".html") else meta["alt"]) not in outputs:
        out.append(Problem(name, "", "structure", f"`alt:` is `{meta['alt']}`; it must be the output of another page, as en/index.html"))
    if meta.get("scope") and not re.match(r"^[a-z0-9/_-]+$", meta["scope"]):
        out.append(Problem(name, "", "structure", f"`scope:` is `{meta['scope']}`; use small letters, digits, hyphens and `/`"))
    if meta.get("gate") and meta["gate"] not in GATES:
        out.append(Problem(name, "", "structure", f"`gate:` is `{meta['gate']}`; use one of: {', '.join(GATES)}"))
    if meta.get("output") in INDEXED or meta.get("description"):
        desc = meta.get("description", "")
        if not desc:
            out.append(Problem(name, "", "structure", "this page is indexed by search engines and needs `description:`, one sentence that is already on the page or ratified"))
        elif len(sentences(desc)) != 1 or words(desc) > LIMITS["sentence_words"]:
            out.append(Problem(name, "", "structure", f"`description:` must be one sentence of at most {LIMITS['sentence_words']} words"))
    if meta.get("register") and meta["register"] not in REGISTERS:
        out.append(Problem(name, "", "structure", f"`register:` is `{meta['register']}`; the only register with its own limits is: {', '.join(REGISTERS)}"))
    legal = meta.get("register") == "legal"
    if legal:
        notes.append(f"{name}.md is a legal notice (`register: legal`): the longer limits apply and nothing in it may be folded")
    if not page["blocks"]:
        out.append(Problem(name, "", "structure", "the page has no blocks"))
        return out

    # a page that sells ends in its next step
    body = [b for b in page["blocks"] if b["kind"] != "footer"]
    if meta.get("output") in ("index.html", "en/index.html"):
        expected_ids = ["b01", "work-with", "personas", "recorrido", "nosotros", "paquetes", "preguntas", "agenda"]
        if [b["options"].get("id") for b in body] != expected_ids:
            out.append(Problem(name, "", "structure", "home sections must follow the approved eight-section order"))
        all_items = [it for b in body for it in b["items"]]
        for directive, count in (("outcome", 3), ("phase", 3), ("tag", 9), ("fold", 7), ("carousel-pause", 1), ("mark-alt", 1)):
            if sum(it["type"] == directive for it in all_items) != count:
                out.append(Problem(name, "", "structure", f"home needs {count} {directive} items"))
        if any(it["type"] == "tab" for it in all_items):
            out.append(Problem(name, "", "structure", "home must not have section tabs"))
    if meta.get("layout") == "screens" and body:
        last = body[-1]
        if last["kind"] != "close" or not any(it["type"] == "button" for it in last["items"]):
            out.append(Problem(name, last["number"], "structure",
                               "the last block before the footer must be a `close` block with a button (`>> [words](address)`): "
                               "the reader always sees what to do next"))
    seen_ids: set[str] = set()

    expected = 1
    for block in page["blocks"]:
        number, kind, items = block["number"], block["kind"], block["items"]
        if int(number) != expected or len(number) != 2:
            out.append(Problem(name, number, "structure",
                               f"this is block {expected:02d} by its place in the file, but it is numbered {number}. "
                               f"Run `python3 build.py --renumber` to renumber every block from its place."))
        expected += 1
        if kind not in KINDS:
            out.append(Problem(name, number, "structure", f"unknown block kind `{kind}`; use one of: {', '.join(KINDS)}"))
            continue
        options = block["options"]
        for key, value in options.items():
            if key not in OPTION_KEYS:
                out.append(Problem(name, number, "structure", f"unknown block option `{key}=`; the options are: {', '.join(OPTION_KEYS)}"))
            elif key == "id" and not ID_RE.match(value):
                out.append(Problem(name, number, "structure", f"`id={value}`: a block's name is small letters, digits and hyphens, starting with a letter"))
            elif key == "long" and value != "allowed":
                out.append(Problem(name, number, "structure", f"`long={value}`: the only value is `long=allowed`"))
            elif key == "art" and value != "gears":
                out.append(Problem(name, number, "structure", f"`art={value}`: the only value is `art=gears`"))
            elif key == "art" and kind not in WIDE:
                out.append(Problem(name, number, "structure", "`art=gears` is only for a `steps` or `calculator` block: their text leaves the right side free on a wide screen"))
            elif key == "screens" and (value not in ("1", "2") or meta["layout"] != "screens" or kind == "footer"):
                out.append(Problem(name, number, "structure", "`screens=1` or `screens=2` is only for a section in a screens layout"))
            elif key == "layout" and value != "stack":
                out.append(Problem(name, number, "structure", "Only layout=stack is supported"))
            elif key == "float" and (value or kind not in ("text", "steps") or
                                     (meta["layout"] != "document" and not
                                      (meta["output"] in ("index.html", "en/index.html") and
                                       meta["layout"] == "screens" and kind == "text" and options.get("id") == "recorrido"))):
                out.append(Problem(name, number, "structure", "`float` is a bare option for text or steps in a document layout"))
        if options.get("id"):
            if options["id"] in seen_ids:
                out.append(Problem(name, number, "structure", f"`id={options['id']}` names two blocks on this page; a name is used once"))
            seen_ids.add(options["id"])
        long_allowed = options.get("long") == "allowed"
        if long_allowed and legal:
            out.append(Problem(name, number, "structure", "`long=allowed` is not needed in a legal notice; remove it"))
        lim = dict(LIMITS, **LONG_LIMITS) if (legal or long_allowed) else LIMITS
        if meta.get("output") == "quien-esta-detras.html" and options.get("id") == "tecnologia":
            lim = dict(lim, sentence_words=37)
        if long_allowed and meta.get("output") == "caio.html" and options.get("id") == "direccion":
            lim = dict(lim, prose_words=167)
        if long_allowed and options.get("id") == "nosotros" and meta.get("output") in ("index.html", "en/index.html"):
            lim = dict(lim, block_words=173 if meta["lang"] == "es" else 160)
        first_problem = len(out)

        flat = list(items)
        titles = [it for it in flat if it["type"] == "title"]
        # one idea per block
        if kind in NEEDS_TITLE and len(titles) == 0:
            mark = "#" if kind == "cover" else "##"
            out.append(Problem(name, number, "one-idea", f"a `{kind}` block needs one title line (`{mark} …`): the title is the block's one idea"))
        if len(titles) > 1:
            out.append(Problem(name, number, "one-idea", f"the block has {len(titles)} titles; one block holds one idea, so give the second title its own block"))
        if kind in ("note", "footer") and titles:
            out.append(Problem(name, number, "one-idea", f"a `{kind}` block has no title; use a `text` block for a titled section"))
        if titles:
            wanted = 1 if kind == "cover" else 2
            if titles[0]["level"] != wanted:
                out.append(Problem(name, number, "structure",
                                   f"a `{kind}` block's title starts with `{'#' * wanted} ` (one page has one `#` line, on its cover)"))
        subheads = [it for it in flat if it["type"] == "subhead"]
        if len(subheads) > lim["subheads"]:
            out.append(Problem(name, number, "one-idea",
                               f"the block has {len(subheads)} subheads; the most is {lim['subheads']}. Split it into two blocks."))
        if kind == "note":
            paras = [it for it in flat if it["type"] == "para"]
            if len(paras) != len(flat) or len(paras) > lim["note_paragraphs"]:
                out.append(Problem(name, number, "one-idea",
                                   f"a `note` block is at most {lim['note_paragraphs']} short paragraphs and nothing else; give longer text a title and make it a `text` block"))

        # the point first
        content_items = [it for it in flat if it["type"] != "label"]
        if titles and content_items and content_items[0]["type"] != "title":
            out.append(Problem(name, number, "point-first", "the title must be the first line of the block: the reader meets the point first"))
        if titles and words(titles[0]["text"]) > lim["title_words"]:
            out.append(Problem(name, number, "point-first",
                               f"the title has {words(titles[0]['text'])} words; the most is {lim['title_words']}. Say the point in the title and move the rest into the text."))
        after_title = [it for it in content_items if it["type"] != "title"]
        if after_title and after_title[0]["type"] == "fold" and not (meta.get("output") in ("index.html", "en/index.html") and options.get("id") == "preguntas"):
            out.append(Problem(name, number, "point-first", "the block opens with a collapsed section; show the point first, then fold the detail"))
        if after_title and after_title[0]["type"] == "para" and words(after_title[0]["text"]) > lim["lead_words"]:
            out.append(Problem(name, number, "point-first",
                               f"the first paragraph has {words(after_title[0]['text'])} words; the most is {lim['lead_words']}. Open with the short answer."))
        for sub in subheads:
            if words(sub["text"]) > lim["subhead_words"]:
                out.append(Problem(name, number, "point-first",
                                   f"a subhead has {words(sub['text'])} words; the most is {lim['subhead_words']}. It starts: «{plain(sub['text'])[:60]}…»"))

        # no wall of text; long material folds
        prose = shown = run = 0
        longest_run = 0

        def walk(seq: list[dict], folded: bool) -> None:
            nonlocal prose, shown, run, longest_run
            for it in seq:
                t = it["type"]
                if t in ("para", "answer"):
                    check_text_unit(it["text"], "a paragraph", number, out, name, lim, key_ok=it.get("style") == "statement")
                    run += 1
                    longest_run = max(longest_run, run)
                    if not folded:
                        prose += words(it["text"])
                        shown += words(it["text"])
                    continue
                run = 0
                if t == "fold":
                    if legal:
                        out.append(Problem(name, number, "structure",
                                           f"a legal notice keeps every disclosure open: remove the `+++` section «{it['summary']}» "
                                           f"and, if the block is too long, split it into two blocks"))
                    if not it["items"]:
                        out.append(Problem(name, number, "structure", f"the collapsible section «{it['summary']}» is empty"))
                    if not folded:
                        shown += words(it["summary"])
                    walk(it["items"], True)
                    run = 0
                elif t == "list":
                    if len(it["entries"]) > lim["list_items"]:
                        out.append(Problem(name, number, "wall-of-text",
                                           f"a list has {len(it['entries'])} items; the most is {lim['list_items']}. Split it under two subheads."))
                    for entry in it["entries"]:
                        check_text_unit(entry, "a list item", number, out, name, lim)
                        if not folded:
                            shown += words(entry)
                elif t == "pairs":
                    if len(it["pairs"]) > lim["list_items"]:
                        out.append(Problem(name, number, "wall-of-text",
                                           f"a list has {len(it['pairs'])} items; the most is {lim['list_items']}. Split it under two subheads."))
                    for term, text in it["pairs"]:
                        check_text_unit(text, f"the item «{term}»", number, out, name, lim)
                        if not folded:
                            shown += words(term) + words(text)
                elif t == "card":
                    for para in it["paras"]:
                        check_text_unit(para, "a card paragraph", number, out, name, lim)
                        if not folded:
                            shown += words(para)
                elif t == "contrasts":
                    if len(it["pairs"]) != 9:
                        out.append(Problem(name, number, "structure", "the contrast list needs nine cards"))
                    for before, after in it["pairs"]:
                        check_text_unit(before, "a contrast label", number, out, name, lim)
                        check_text_unit(after, "a contrast replacement", number, out, name, lim)
                        if not folded:
                            shown += words(before) + words(after) + 2
                elif t == "packages":
                    if len(it["cards"]) != 3:
                        out.append(Problem(name, number, "structure", "the package list needs three cards"))
                    for card in it["cards"]:
                        check_text_unit(card["title"], "a package heading", number, out, name, lim)
                        check_text_unit(card["text"], "a package paragraph", number, out, name, lim)
                        if card.get("note"):
                            check_text_unit(card["note"], "a package note", number, out, name, lim)
                        if not folded:
                            shown += words(card["title"]) + words(card["text"]) + words(card.get("note", "")) + 2
                elif t in ("title", "subhead", "label"):
                    check_text_unit(it["text"], "a heading", number, out, name, lim, key_ok=t == "title")
                    if not folded:
                        shown += words(it["text"])
                elif t in ("outcome", "phase", "tag"):
                    for value in it["values"][(1 if t == "outcome" else 0):]:
                        check_text_unit(value, f"a {t} line", number, out, name, lim)
                    # Tag explanations share one selected panel. All remain readable without JS.
                    shown += words(it["values"][0]) if t == "tag" else sum(words(v) for v in it["values"][1:])
                elif t == "field":
                    shown += words(it["label"]) + words(it.get("hint", ""))
                elif t == "result":
                    shown += words(it["label"])

        walk(flat, False)
        if longest_run > lim["run_paragraphs"]:
            out.append(Problem(name, number, "wall-of-text",
                               f"{longest_run} paragraphs follow one another with nothing between them; the most is {lim['run_paragraphs']}. "
                               f"Break them with a subhead or a list, or fold the detail in a `+++` section."))
        if kind not in ("calculator", "footer"):
            remedy = ("Split the block in two; a legal notice folds nothing." if legal else
                      "Split the block in two, or keep the point and put reference detail in a collapsible section: "
                      "a `+++ Label` line, the text, then a `+++` line.")
            if prose > lim["prose_words"]:
                out.append(Problem(name, number, "fold-long-material",
                                   f"the block shows {prose} words of running text; the most is {lim['prose_words']}. {remedy}"))
            if shown > lim["block_words"]:
                out.append(Problem(name, number, "fold-long-material",
                                   f"the block shows {shown} words; the most is {lim['block_words']}. {remedy}"))

        # `long=allowed` is a visible debt, never a habit: it must be needed, and every check lists it
        if long_allowed and len(out) == first_problem:
            strict: list[Problem] = []
            trial = dict(block, options={k: v for k, v in options.items() if k != "long"})
            strict = [p for p in check_page(dict(page, blocks=[dict(trial, number="01")], errors=[], meta=dict(meta, layout="document")),
                                            outputs, anchors, [])
                      if p.rule in ("wall-of-text", "fold-long-material", "point-first", "one-idea")]
            if not strict:
                out.append(Problem(name, number, "structure", "`long=allowed` is no longer needed: the block passes the normal limits. Remove it from the header."))
            else:
                why = "; ".join(sorted({re.sub(r"(the most is \d+)\..*$", r"\1", p.message) for p in strict}))
                notes.append(f"{name}.md block {number} keeps longer text than the normal limits (`long=allowed`): {why}")

        # links and kind-specific structure
        def links(seq: list[dict]) -> list[str]:
            found: list[str] = []
            for it in seq:
                for key in ("text", "summary", "label", "hint"):
                    if key in it:
                        found += [h for _, h in LINK_RE.findall(it[key])]
                for entry in it.get("entries", []):
                    found += [h for _, h in LINK_RE.findall(entry)]
                for para in it.get("paras", []):
                    found += [h for _, h in LINK_RE.findall(para)]
                for _, text in it.get("pairs", []):
                    found += [h for _, h in LINK_RE.findall(text)]
                if it["type"] == "packages":
                    for card in it["cards"]:
                        for value in card.values():
                            found += [h for _, h in LINK_RE.findall(value)]
                if it["type"] in ("button", "contact"):
                    found.append(it["href"])
                if it["type"] == "fold":
                    found += links(it["items"])
            return found

        for href in links(flat):
            if re.match(r"^(mailto:|https://)", href) or href == BOOKING:
                continue
            if href.endswith(".pdf"):
                if not (ROOT / href).is_file():
                    out.append(Problem(name, number, "structure", f"the file `{href}` does not exist at the top of the site; make it with tools/make_pdf.py"))
                continue
            if href.startswith("#"):
                if href[1:] not in anchors.get(name, set()):
                    out.append(Problem(name, number, "structure",
                                       f"the link `{href}` points to no block of this page; its blocks are named: {', '.join(sorted(anchors.get(name, set())))}"))
                continue
            target, _, fragment = href.partition("#")
            target = target_key(posixpath.dirname(meta.get("output", "")), target)
            if href.startswith("http://"):
                out.append(Problem(name, number, "structure", f"the link `{href}` is not https"))
            elif target not in outputs:
                out.append(Problem(name, number, "structure",
                                   f"the link `{href}` points to no page of this site; pages are: {', '.join(sorted(o for o in outputs if o))}"))
            elif fragment and fragment not in anchors.get(outputs[target], set()):
                out.append(Problem(name, number, "structure",
                                   f"the link `{href}` points to no block of `{target}`; its blocks are named: {', '.join(sorted(anchors.get(outputs[target], set())))}"))
        for it in flat:
            raw = " ".join(str(v) for v in it.values() if isinstance(v, str))
            if re.search(r"<\s*/?\s*[a-zA-Z]", raw):
                out.append(Problem(name, number, "structure", "the text holds an HTML tag; content files are plain text and the marks in content/README.md"))
        if kind == "steps" and not any(it["type"] == "pairs" for it in flat):
            out.append(Problem(name, number, "structure", "a `steps` block needs its steps as `- when :: what happens` lines"))
        if kind == "calculator":
            ids = [it["id"] for it in flat if it["type"] == "calc-label"]
            if sorted(ids) != sorted(CALC_LABELS):
                out.append(Problem(name, number, "structure",
                                   f"the calculator needs each label once: {', '.join(CALC_LABELS)}"))
    return out


def css_rules(css: str) -> list[tuple[list[str], str]]:
    """The stylesheet's rules as (selectors, declarations); comments dropped, @media blocks looked into."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return [([s.strip() for s in sel.split(",")], body) for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css)]


def check_caio_preload(path: Path, source: str) -> list[str]:
    """Keep the /caio hero and phone artwork preloads matched to the images the page really loads."""
    if path.name != "caio.html":
        return []
    relative = path.relative_to(ROOT).as_posix()
    assets = posixpath.relpath(ASSETS, path.parent) + "/"
    sizes = "(min-width: 940px) 440px, 240px"
    png_srcset = f"{assets}{MARK_SM} 240w, {assets}{MARK} 480w"
    webp_srcset = f"{assets}{MARK_SM_WEBP} 240w, {assets}{MARK_WEBP} 480w"
    expected = []
    required_assets = [MARK_SM_WEBP, MARK_WEBP]
    # No phone-gears preload on /caio: at high priority it took bandwidth from the hero mark (the LCP
    # element at 375 px) and cost about 375 ms in the 2026-12-06 lab run, so the guard allows the hero only.
    expected.append(f'<link rel="preload" as="image" href="{assets}{MARK_WEBP}" type="image/webp" '
                    f'imagesrcset="{webp_srcset}" imagesizes="{sizes}" fetchpriority="high">')
    preloads = [link[0] for link in re.finditer(r"<link\b[^>]*>", source)
                if 'rel="preload"' in link[0] and 'as="image"' in link[0]]
    head = re.search(r"<head>(.*?)</head>", source, re.S)
    stylesheet = re.search(r'<link\b[^>]*rel="stylesheet"[^>]*>', source)
    if (preloads != expected or not head or not stylesheet
            or any(link not in head[1] or source.index(link) >= stylesheet.start() for link in expected)):
        return [f"{relative} needs matching hero and phone artwork preloads before the stylesheet"]
    picture = re.search(r'<div class="cover-mark"><picture><source type="image/webp"([^>]*)><img\b([^>]*class="mark"[^>]*)>', source)
    if not picture or picture[1] != f' srcset="{webp_srcset}" sizes="{sizes}"' or any(attribute not in picture[2] for attribute in (
            f'src="{assets}{MARK}"', f'srcset="{png_srcset}"', f'sizes="{sizes}"',
            'width="480"', 'height="480"', 'fetchpriority="high"', 'decoding="async"')):
        return [f"{relative} needs a hero matching its responsive preload with dimensions and high priority"]
    return [f"{relative} preloads a missing image: {asset}"
            for asset in required_assets if not (ASSETS / asset).is_file()]


def albert_sans_fonts() -> tuple[str, ...]:
    """Use the stylesheet's weight-to-asset mapping, so font renames carry through."""
    fonts = {}
    for selectors, body in css_rules((SRC / "site.css").read_text(encoding="utf-8")):
        if selectors != ["@font-face"]:
            continue
        face = dict(re.findall(r"([\w-]+)\s*:\s*([^;]+)", body))
        if face.get("font-family", "").strip().strip("\"'") != "Albert Sans":
            continue
        weight = face.get("font-weight", "").strip()
        if weight in ("300", "400", "500") and face.get("font-style", "normal").strip() == "normal":
            match = re.search(r"url\(\s*[\"']?([^\"')\s]+)", face.get("src", ""))
            if not match or weight in fonts:
                sys.exit(f"build.py: Albert Sans weight {weight} needs one font asset")
            fonts[weight] = match[1]
    if set(fonts) != {"300", "400", "500"}:
        sys.exit("build.py: Albert Sans needs font assets for weights 300, 400 and 500")
    return tuple(fonts[weight] for weight in ("300", "400", "500"))


def check_font_preloads(path: Path, source: str) -> None:
    """Refuse missing, extra, misplaced or unresolved font preloads."""
    head = re.search(r"<head>(.*?)</head>", source, re.S)
    links = list(re.finditer(r"<link\b[^>]*>", head[1] if head else ""))
    preloads = [link for link in links if 'rel="preload"' in link[0] and 'as="image"' not in link[0]]
    stylesheets = [link for link in links if 'rel="stylesheet"' in link[0]]
    assets = posixpath.relpath(ASSETS, path.parent) + "/"
    expected = {f'<link rel="preload" href="{assets}{font}" as="font" type="font/woff" crossorigin>'
                for font in albert_sans_fonts()}
    if (len(preloads) != 3 or {link[0] for link in preloads} != expected or not stylesheets
            or any(link.start() >= stylesheets[0].start() for link in preloads)):
        sys.exit(f"build.py: {path.relative_to(ROOT)} needs exactly three Albert Sans font preloads before the stylesheet")
    for link in preloads:
        href = re.search(r'href="([^"]+)"', link[0])[1]
        if not (path.parent / href).is_file():
            sys.exit(f"build.py: {path.relative_to(ROOT)} preloads a missing font: {href}")


def check_gears_preload(path: Path, source: str) -> list[str]:
    """Check the phone gears preload on dark-ground homes and forbid it elsewhere; /caio has its own pair."""
    if path.name == "caio.html":
        return check_caio_preload(path, source)
    relative = path.relative_to(ROOT).as_posix()
    homes = {prefix + language + "index.html"
             for prefix in ("", "preview/dark/", "preview/mix/")
             for language in ("", "en/")}
    needs_preload = relative in homes and bool(re.search(r'<html\b[^>]*data-ground="(?:dark|mix)"', source))
    preloads = [link for link in re.finditer(r"<link\b[^>]*>", source)
                if 'rel="preload"' in link[0] and 'as="image"' in link[0]]
    if not needs_preload:
        return [f"{relative} must not preload the phone gears image"] if preloads else []
    assets = posixpath.relpath(ASSETS, path.parent) + "/"
    href = assets + "art-gears-dark-220.avif"
    expected = (f'<link rel="preload" as="image" href="{href}" '
                'type="image/avif" media="(max-width: 619px)">')
    head = re.search(r"<head>(.*?)</head>", source, re.S)
    stylesheet = re.search(r'<link\b[^>]*rel="stylesheet"[^>]*>', source)
    if (len(preloads) != 1 or preloads[0][0] != expected or not head or not stylesheet
            or not head.start() < preloads[0].start() < stylesheet.start() < head.end()):
        return [f"{relative} needs exactly one phone gears preload before the stylesheet"]
    if not (path.parent / href).is_file():
        return [f"{relative} preloads a missing image: {href}"]
    return []


def check_css() -> list[Problem]:
    """The reading rules the stylesheet must keep: measure, line height, left-aligned text."""
    page = "assets/site.css"
    out: list[Problem] = []
    chars, error = measure_chars()
    if error:
        out.append(Problem(page, "", "line-length", error))
    elif not LIMITS["measure_min"] <= chars <= LIMITS["measure_max"]:
        out.append(Problem(page, "", "line-length",
                           f"assets/site.css sets a reading measure of about {chars:.0f} characters a line; "
                           f"it must stay between {LIMITS['measure_min']} and {LIMITS['measure_max']} (change --measure)"))
    css = (SRC / "site.css").read_text(encoding="utf-8")
    rules = css_rules(css)
    if not any(".body" in sels and re.search(r"max-width:\s*var\(--measure\)", body) for sels, body in rules):
        out.append(Problem(page, "", "line-length", "the `.body` rule must keep `max-width: var(--measure)`: it is what holds the lines to the measure"))
    m = re.search(r"--lh-read:\s*([\d.]+)", css)
    if not m:
        out.append(Problem(page, "", "line-height", "assets/site.css must declare --lh-read, the line height of reading text"))
    elif not LIMITS["line_height_min"] <= float(m.group(1)) <= LIMITS["line_height_max"]:
        out.append(Problem(page, "", "line-height",
                           f"--lh-read is {m.group(1)}; reading text keeps a line height between {LIMITS['line_height_min']} and {LIMITS['line_height_max']}"))
    for selector in READING_RULES:
        if not any(selector in sels and "var(--lh-read)" in body for sels, body in rules):
            out.append(Problem(page, "", "line-height", f"the `{selector}` rule sets reading text and must take its line height from var(--lh-read)"))
    for sels, body in rules:
        if re.search(r"text-align:\s*justify", body):
            out.append(Problem(page, "", "alignment", f"`{', '.join(sels)}` justifies its text; reading text is left-aligned, never justified"))
    return out


def check_twin_parity(pages: list[dict]) -> list[Problem]:
    """Check all content pages, including noindex documents, in both directions.

    The standalone vendor questionnaires carry noindex and have no content/
    sources. They are outside this rule, as are all other standalone HTML files.
    """
    problems = []
    by_output = {p["meta"].get("output"): p for p in pages}
    by_source = {p["path"].relative_to(CONTENT).as_posix(): p for p in pages}
    for source, page in by_source.items():
        meta = page["meta"]
        output = meta.get("output")
        twin = by_output.get(meta.get("alt"))
        opposite_source = source[3:] if source.startswith("en/") else "en/" + source
        if source in PENDING_TWINS:
            if (twin is not None or opposite_source in by_source
                    or any(p["meta"].get("alt") == output for p in pages if p is not page)):
                problems.append(Problem(page["name"], "", "twin-parity",
                                        "this page now has a twin; remove it from PENDING_TWINS"))
            continue
        expected_lang = "en" if source.startswith("en/") else "es"
        if meta.get("lang") != expected_lang:
            problems.append(Problem(page["name"], "", "twin-parity", "the source folder must match its language"))
        if twin is None:
            problems.append(Problem(page["name"], "", "twin-parity", "this page needs an English/Spanish twin linked by alt:"))
            continue
        if twin is page or twin["meta"].get("lang") != ("es" if expected_lang == "en" else "en"):
            problems.append(Problem(page["name"], "", "twin-parity", "alt: must point to the other language"))
        if twin["meta"].get("alt") != output:
            problems.append(Problem(page["name"], "", "twin-parity", "the twin must link back with alt:"))
        ids = lambda p: [b["options"].get("id") or f"b{b['number']}" for b in p["blocks"]]
        if ids(page) != ids(twin):
            problems.append(Problem(page["name"], "", "twin-parity", "the twins must have the same block ids in the same order"))
        if ["float" in b["options"] for b in page["blocks"]] != ["float" in b["options"] for b in twin["blocks"]]:
            problems.append(Problem(page["name"], "", "twin-parity", "the twins must float the same blocks"))
    return problems


def page_numbers(page: dict) -> set[str]:
    """Compare digit strings regardless of comma or period separators.

    Include metadata, dates and link targets. Block controls are not page copy.
    Ignore whole %% comment lines, including indented ones.
    """
    lines = [*page["meta"].values(), *(line for block in page["blocks"] for line in block["lines"])]
    source = "\n".join(line for line in lines if not line.lstrip().startswith("%%"))
    if page.get("name") in ("home", "caio", "en/home", "en/caio"):
        currency = "USD" if page["meta"].get("lang") == "en" else "MXN"
        # Spanish buttons show the figure as «$138,750» (James, 2026-12-14T19:28Z); «MXN + IVA» is a package note.
        currency = r"(?:MXN |\$)" if currency == "MXN" else currency + " "
        source = re.sub(r"(?m)^(package: [^\n]+ :: [^\n]+ :: [^\n]+ · )" + currency
                        + r"\d+(?:,\d{3})*(?=(?:/(?:mes|month))?(?: \+ IVA)?$)", r"\1", source)
    return {re.sub(r"[,.]", "", number) for number in re.findall(r"\d+(?:[,.]\d+)*", source)}


def check_twin_numbers(pages: list[dict]) -> list[Problem]:
    """Every Spanish digit string must also occur in its English twin."""
    problems = []
    by_output = {page["meta"].get("output"): page for page in pages}
    for page in pages:
        if page["meta"].get("lang") != "es":
            continue
        twin = by_output.get(page["meta"].get("alt"))
        if twin is None or twin["meta"].get("lang") != "en":
            continue  # check_twin_parity reports a missing or invalid twin.
        missing = page_numbers(page) - page_numbers(twin)
        if missing:
            problems.append(Problem(twin["name"], "", "twin-numbers",
                                    "missing numbers from Spanish twin: " + ", ".join(sorted(missing))))
    return problems


def page_numbers(page: dict) -> set[str]:
    """Compare digit strings regardless of comma or period separators.

    Include metadata, dates and link targets. Block controls are not page copy.
    Ignore whole %% comment lines, including indented ones.
    """
    lines = [*page["meta"].values(), *(line for block in page["blocks"] for line in block["lines"])]
    source = "\n".join(line for line in lines if not line.lstrip().startswith("%%"))
    if page.get("name") in ("home", "caio", "en/home", "en/caio"):
        currency = "USD" if page["meta"].get("lang") == "en" else "MXN"
        # Spanish buttons show the figure as «$138,750» (James, 2026-12-14T19:28Z); «MXN + IVA» is a package note.
        currency = r"(?:MXN |\$)" if currency == "MXN" else currency + " "
        source = re.sub(r"(?m)^(package: [^\n]+ :: [^\n]+ :: [^\n]+ · )" + currency
                        + r"\d+(?:,\d{3})*(?=(?:/(?:mes|month))?(?: \+ IVA)?$)", r"\1", source)
    return {re.sub(r"[,.]", "", number) for number in re.findall(r"\d+(?:[,.]\d+)*", source)}


def check_twin_numbers(pages: list[dict]) -> list[Problem]:
    """Every Spanish digit string must also occur in its English twin."""
    problems = []
    by_output = {page["meta"].get("output"): page for page in pages}
    for page in pages:
        if page["meta"].get("lang") != "es":
            continue
        twin = by_output.get(page["meta"].get("alt"))
        if twin is None or twin["meta"].get("lang") != "en":
            continue  # check_twin_parity reports a missing or invalid twin.
        missing = page_numbers(page) - page_numbers(twin)
        if missing:
            problems.append(Problem(twin["name"], "", "twin-numbers",
                                    "missing numbers from Spanish twin: " + ", ".join(sorted(missing))))
    return problems


def check_site(pages: list[dict]) -> tuple[list[Problem], list[str]]:
    """Every problem, and the notes a check always prints (text that is allowed to run long)."""
    problems: list[Problem] = []
    notes: list[str] = []
    outputs: dict[str, str] = {}
    anchors: dict[str, set] = {}
    for page in pages:
        out_path = page["meta"].get("output", page["name"] + ".html")
        outputs[target_key("", out_path[:-5])] = page["name"]
        anchors[page["name"]] = block_ids(page)
    for form in ("solicitud", "en/request"):
        if (ROOT / (form + ".html")).is_file():
            outputs[form] = form
            anchors[form] = set(re.findall(r'\bid="([^"]+)"', (ROOT / (form + ".html")).read_text()))
    for page in pages:
        problems += check_page(page, outputs, anchors, notes)
    problems += check_twin_parity(pages)
    problems += check_twin_numbers(pages)
    problems += check_css()
    return problems, notes


# ───────────────────────────── rendering ─────────────────────────────

def memory_layers(n: int = 0) -> str:
    """Ophiasoul's memory layers, from the carousel (James and Maru, 2026-11-16, option C): three faint stacked planes
    (what a context system holds now, what is recent, what is long-term) with one gold retrieval path dropping through
    them. Same geometry and seed as brand-assets/_tools/carousel_build.py memory_layers(), on its 1080 x 1350 canvas,
    cut to the bottom-left corner where the carousel puts it. Colours come from the stylesheet (.ml-*), so one drawing
    serves both grounds. Gold lines and flat dots only: no glow, no metal gradient."""
    import math
    import random
    H = 1350
    rnd = random.Random(11)
    faint: list[str] = []
    layers = []
    for k in range(3):
        ox, oy = -130 + 22 * k, H - 40 - 118 * k
        a, b = (340, -118), (150, 54)
        quad = [(ox, oy), (ox + a[0], oy + a[1]), (ox + a[0] + b[0], oy + a[1] + b[1]), (ox + b[0], oy + b[1])]
        faint.append('<polygon class="ml-plane" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in quad) + '"/>')
        nodes = [(ox + a[0] * u + b[0] * w, oy + a[1] * u + b[1] * w)
                 for u, w in ((rnd.uniform(.12, .88), rnd.uniform(.15, .85)) for _ in range(6))]
        for i in range(len(nodes)):
            j = min((j for j in range(len(nodes)) if j != i), key=lambda j: math.dist(nodes[i], nodes[j]))
            faint.append(f'<line class="ml-edge" x1="{nodes[i][0]:.1f}" y1="{nodes[i][1]:.1f}" x2="{nodes[j][0]:.1f}" y2="{nodes[j][1]:.1f}"/>')
        faint += [f'<circle class="ml-node" cx="{x:.1f}" cy="{y:.1f}" r="4"/>' for x, y in nodes]
        layers.append(nodes)
    path = [layers[2][1], layers[1][0], layers[0][1]]
    bright = [f'<line class="ml-path" x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}"/>' for a, b in zip(path, path[1:])]
    bright += [f'<circle class="ml-dot" cx="{x:.1f}" cy="{y:.1f}" r="7"/>' for x, y in path]
    return ('<svg class="memory" aria-hidden="true" focusable="false" viewBox="0 900 470 450" preserveAspectRatio="xMinYMax meet">'
            f'<defs><radialGradient id="mlf{n}" cx="0" cy="1350" r="620" gradientUnits="userSpaceOnUse">'
            '<stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".85"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="mlm{n}"><rect x="0" y="900" width="470" height="450" fill="url(#mlf{n})"/></mask></defs>'
            f'<g class="ml-faint" mask="url(#mlm{n})">{"".join(faint)}</g><g class="ml-bright">{"".join(bright)}</g></svg>')



def memory_progress(n: int, total: int) -> str:
    """The progress as the carousel draws it (brand-assets/_tools/carousel_build.py memory_layers(), James 2026-11-16,
    version 3; asked for the site by James, D-20261202-01): from the memory path's last gold dot the screens' steps run
    on across the foot of the screen, one node per screen, zigzagging up and down; the steps done (up to this screen)
    in the accent blue. The steps ahead are not drawn: the path shows only as it is walked (James, 2026-12-02T05:59Z,
    "just the blue highlight progress as it goes"). The box keeps the full width, so the done steps keep their place.
    One drawing per screen, so it never moves: nothing to animate.
    Drawn in a box stretched to the screen's width (preserveAspectRatio none); strokes and the round dots keep their
    size (non-scaling stroke). The stylesheet places the box at the last gold dot (.ml-prog)."""
    pts = [(0.0, 1.0)] + [(float(i), 2.0 if i % 2 else 0.0) for i in range(1, total + 1)]
    parts = []
    for i in range(min(n, total)):
        parts.append(f'<path class="mp-on" d="M{pts[i][0]:g} {pts[i][1]:g}L{pts[i + 1][0]:g} {pts[i + 1][1]:g}"/>')
    for i in range(1, min(n, total) + 1):
        cls = "mp-dot-now" if i == n else "mp-dot-on"
        parts.append(f'<path class="{cls}" d="M{pts[i][0]:g} {pts[i][1]:g}h0"/>')
    return (f'<svg class="ml-prog" aria-hidden="true" focusable="false" viewBox="0 0 {total} 2" preserveAspectRatio="none">'
            + "".join(parts) + "</svg>")


def inline(text: str, link_ext: str) -> str:
    """Escape, then apply the three inline marks: **strong**, *key phrase*, [link](address)."""
    out = html.escape(text, quote=False)

    def link(m: re.Match) -> str:
        label, href = m.group(1), html.unescape(m.group(2))
        if href == BOOKING:
            href = BOOKING_HREF
        elif href.endswith(".pdf") and not re.match(r"^(mailto:|https://)", href):
            # a printable file at the top of the site (as ophiasoul-lista-de-verificacion.pdf, made by tools/make_pdf.py)
            return f'<a class="file" href="{html.escape(UP + href, quote=True)}" download>{label}</a>'
        elif not re.match(r"^(mailto:|https://|#)", href):
            href = href_for(href, link_ext)
        return f'<a href="{html.escape(href, quote=True)}">{label}</a>'

    out = LINK_RE.sub(link, out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"\*([^*]+)\*", r'<span class="key">\1</span>', out)
    return out


def target_key(base_dir: str, target: str) -> str:
    """A page address as written in a page of folder `base_dir` (`caio`, `../caio`, `index`, ``) → the site-wide key
    of that page: its output path without .html, a folder's index folded to the folder (`` for the home, `en`)."""
    p = posixpath.normpath(posixpath.join(base_dir, target or "index"))
    if p in (".", "index"):
        return ""
    return p[:-len("/index")] if p.endswith("/index") else p


# `booking:` as a link address is the booking calendar: `booking-url:` in content/_site.txt, one value for the whole
# site. While that line is empty (the calendar is not set up yet) it falls back to `header-cta-<lang>-href`, the e-mail.
BOOKING = "booking:"
BOOKING_HREF = ""   # render_page sets it for the page's language
UP = ""             # the way from the page being rendered up to the top of the site ("", "../", "../../../")


def booking_href(site: dict, lang: str) -> str:
    url = site.get("booking-url", "").strip()
    if url and not re.fullmatch(r"https://[^\s\"'<>]+", url):
        sys.exit(f"build.py: `booking-url:` in content/_site.txt must be one https:// address; got `{url}`. Nothing was written.")
    return url or site.get(f"header-cta-{lang}-href", "")


LINK_DIR = ""   # the folder of the page being rendered ("" or "en"); render_page sets it, links are relative to it


def href_to(key: str, link_ext: str, from_dir: str) -> str:
    """The relative address of the page `key` from a page in `from_dir`: extensionless on the site, .html in the
    previews; a folder's home as `./`, `en/`, `../` on the site and as its index.html in the previews."""
    folder = key == "" or key == "en"
    dest = (key or ".") if folder else key
    rel = posixpath.relpath(dest, from_dir or ".")
    if folder:
        return (rel + "/index.html" if rel != "." else "index.html") if link_ext else (rel + "/" if rel != "." else "./")
    return rel + link_ext


def href_for(target: str, link_ext: str) -> str:
    """An internal page link: extensionless on the site (as today), .html in the local previews.
    `caio#nombre` keeps its block address. Written relative to the page's own folder."""
    target, sep, fragment = target.partition("#")
    return href_to(target_key(LINK_DIR, target), link_ext, LINK_DIR) + sep + fragment


def render_cta(label: str, href: str, icon: str, classes: str = "") -> str:
    return f'<a class="cta{classes}" href="{html.escape(href, quote=True)}">{label}{icon}</a>'


def calculator_totals(people: list[float], costs: list[float], dataset: dict) -> dict:
    """Sum unrounded department values in the dataset's currency."""
    rows = []
    for people_count, cost, department in zip(people, costs, dataset["departments"]):
        repetitive = people_count * dataset["hoursPerMonth"] * department["automationScore"]
        saved = people_count * dataset["hoursPerMonth"] * department["firstYearRate"]
        rows.append({"repetitive": repetitive, "saved": saved,
                     "technicalValue": repetitive * cost, "savedValue": saved * cost})
    saved_value = math.fsum(row["savedValue"] for row in rows)
    return {"rows": rows, "technicalHours": math.fsum(row["repetitive"] for row in rows),
            "technicalValue": math.fsum(row["technicalValue"] for row in rows),
            "savedHours": math.fsum(row["saved"] for row in rows), "savedValue": saved_value,
            "annualValue": saved_value * 12}


def calculator_number(value: float) -> str:
    # Both es-MX and en-US group thousands with commas.
    return f"{math.floor(round(value, 2) + 0.5):,}"



def calculator_headline(value: float, dataset: dict, monetary: bool = False) -> str:
    exact = int(calculator_number(value).replace(",", ""))
    unit = 10 ** max(0, len(str(abs(exact))) - 2)
    rounded = math.floor(exact / unit + 0.5) * unit
    if not monetary:
        return f"{rounded:,} h"
    english = dataset["currency"] == "USD"
    scale = 1_000_000 if rounded >= 1_000_000 else 1_000 if rounded >= 1_000 else 1
    amount = f"{rounded / scale:g}"
    suffix = ("M" if scale == 1_000_000 else "K" if scale == 1_000 else "") if english else (
        (" millón" if rounded == 1_000_000 else " millones") if scale == 1_000_000 else " mil" if scale == 1_000 else "")
    return dataset["currency"] + " " + amount + suffix


def calculator_figure_attrs(value: float, dataset: dict, monetary: bool = False) -> str:
    exact = calculator_number(value)
    display = calculator_headline(value, dataset, monetary)
    exact_text = exact + (" " + dataset["currency"] if monetary else " h")
    label = (f"about {display}; exact: {exact_text}" if dataset["currency"] == "USD" else
             f"aproximadamente {display}; exacto: {exact_text}")
    return f'data-exact="{exact.replace(",", "")}" aria-label="{html.escape(label, quote=True)}"'


def calculator_figure(value: float, dataset: dict, monetary: bool = False) -> str:
    return f'<span {calculator_figure_attrs(value, dataset, monetary)}>{calculator_headline(value, dataset, monetary)}</span>'


def calculator_path_readout(dataset: dict, month: int, hours: float, value: float) -> str:
    return (f'<p class="path-readout-title">{html.escape(dataset["pathReadout"])}</p>'
            f'<dl class="path-readout-items"><div><dt>{html.escape(dataset["pathMonthLabel"])}</dt>'
            f'<dd id="path-readout-month">{month}</dd></div>'
            f'<div><dt>{html.escape(dataset["pathHoursLabel"])}</dt>'
            f'<dd id="path-readout-hours" {calculator_figure_attrs(hours, dataset)}>{calculator_headline(hours, dataset)}</dd></div>'
            f'<div><dt>{html.escape(dataset["pathValueLabel"])}</dt>'
            f'<dd id="path-readout-value" {calculator_figure_attrs(value, dataset, True)}>{calculator_headline(value, dataset, True)}</dd></div></dl>')


def calculator_icon(paths: str, title: str, viewbox: str = "0 0 32 32", decorative: bool = False) -> str:
    name = html.escape(title, quote=True)
    accessible = 'aria-hidden="true"' if decorative else f'role="img" aria-label="{name}"'
    tooltip = "" if decorative else f'<title>{html.escape(title)}</title>'
    return (f'<svg viewBox="{viewbox}" {accessible} focusable="false" fill="none" '
            f'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">'
            f'{tooltip}{paths}</svg>')


def calculator_path_value(month: float, horizon: int, realistic: float, ceiling: float) -> float:
    if month <= 12:
        t = month / 12
        return realistic * (1 - (1 - t) ** 2)
    u = (month - 12) / (horizon - 12)
    return realistic + (ceiling - realistic) * (3 * u ** 2 - 2 * u ** 3)


def render_calculator_path(dataset: dict, totals: dict, horizon: int = 24) -> str:
    """Supply the complete default chart, including its no-script data alternative."""
    esc = html.escape
    number = calculator_number
    money = lambda value: "$" + number(value)
    x = lambda month: 10 + 220 * month / horizon
    y = lambda value: 140 - 120 * value / max(totals["technicalHours"], 1)
    saved_y, ceiling_y = y(totals["savedHours"]), y(totals["technicalHours"])
    curve = (f'M10,140 Q{x(6):.2f},{saved_y:.2f} {x(12):.2f},{saved_y:.2f} '
             f'C{x(12 + (horizon - 12) / 3):.2f},{saved_y:.2f} '
             f'{x(12 + 2 * (horizon - 12) / 3):.2f},{ceiling_y:.2f} 230,{ceiling_y:.2f}')
    description = dataset["pathDescription"].format(
        savedHours=number(totals["savedHours"]), savedValue=money(totals["savedValue"]),
        technicalHours=number(totals["technicalHours"]), technicalValue=money(totals["technicalValue"]),
        horizon=horizon)
    readout = calculator_path_readout(dataset, 12, totals["savedHours"], totals["savedValue"])
    markers, milestones = [], []
    ticks, rows = [], []
    for month in range(0, horizon + 1, 6):
        ticks.append(f'<span style="left:{x(month) / 240 * 100:.2f}%">{month}</span>')
        hours = calculator_path_value(month, horizon, totals["savedHours"], totals["technicalHours"])
        value = calculator_path_value(month, horizon, totals["savedValue"], totals["technicalValue"])
        if month:
            markers.append(f'<span class="path-marker path-milestone-marker" data-month="{month}" aria-hidden="true" style="left:{x(month) / 240 * 100:.2f}%;top:{y(hours) / 160 * 100:.2f}%"></span>')
            milestones.append(f'<div class="path-milestone" data-month="{month}"><span>{"Month" if dataset["currency"] == "USD" else "Mes"} {month}</span>{calculator_figure(hours, dataset)}{calculator_figure(value, dataset, True)}</div>')
            description += f' {"Month" if dataset["currency"] == "USD" else "Mes"} {month}: {number(hours)} h; {number(value)} {dataset["currency"]}.'
        rows.append(f'<tr data-month="{month}"><th scope="row">{month}</th>'
                    f'<td>{number(hours)}</td><td>{money(value)}</td></tr>')
    options = ''.join(f'<label><input id="path-horizon-{h}" name="path-horizon" type="radio" '
                      f'value="{h}" autocomplete="off" disabled{" checked" if h == horizon else ""}>'
                      f'<span>{esc(dataset["pathHorizonOption"].format(months=h))}</span></label>' for h in (18, 24))
    close = " path-labels-close" if abs(saved_y - ceiling_y) < 14 else ""
    return (f'<div id="calculator-path" class="estimate possible-path" aria-labelledby="path-title">'
            f'<h3 id="path-title">{esc(dataset["pathTitle"])}</h3>'
            f'<fieldset id="path-horizon" class="path-horizon" hidden><legend>{esc(dataset["pathHorizonLabel"])}</legend>{options}</fieldset>'
            f'<p id="path-help" class="sr-only">{esc(dataset["pathKeyboardHint"])}</p>'
            f'<div id="path-chart" class="path-chart" tabindex="0" role="group" aria-labelledby="path-title" '
            f'aria-describedby="path-help path-readout">'
            f'<div id="path-plot" class="path-plot{close}">'
            f'<svg id="path-svg" viewBox="0 0 240 160" preserveAspectRatio="none" role="img" aria-labelledby="path-title path-description">'
            f'<desc id="path-description">{esc(description)}</desc>'
            f'<path id="path-area" class="path-area" d="{curve} L230,140 Z"/>'
            f'<line id="path-realistic-line" class="path-realistic-line" x1="10" x2="230" y1="{saved_y:.2f}" y2="{saved_y:.2f}"/>'
            f'<line id="path-ceiling-line" class="path-ceiling-line" x1="10" x2="230" y1="{ceiling_y:.2f}" y2="{ceiling_y:.2f}"/>'
            f'<path id="path-curve" class="path-curve" d="{curve}"/>'
            f'</svg><span id="path-milestone-markers">{"".join(markers)}</span><span id="path-marker" class="path-marker" aria-hidden="true" style="left:{x(12) / 240 * 100:.2f}%;top:{saved_y / 160 * 100:.2f}%"></span>'
            f'<span id="path-realistic-label" class="path-level path-level-realistic" style="top:{saved_y / 160 * 100:.2f}%">'
            f'<span>{esc(dataset["pathRealisticLabel"])}</span><span id="path-realistic-value">{calculator_figure(totals["savedHours"], dataset)}</span></span>'
            f'<span id="path-ceiling-label" class="path-level path-level-ceiling" style="top:{ceiling_y / 160 * 100:.2f}%">'
            f'<span>{esc(dataset["pathCeilingLabel"])}</span><span id="path-ceiling-value">{calculator_figure(totals["technicalHours"], dataset)}</span></span></div>'
            f'<div id="path-ticks" class="path-ticks" aria-hidden="true">{"".join(ticks)}</div>'
            f'<p class="path-months" aria-hidden="true">{esc(dataset["pathMonthsWord"])}</p></div>'
            f'<div id="path-milestones" class="path-milestones">{"".join(milestones)}</div>'
            f'<div id="path-readout" class="path-readout">{readout}</div>'
            f'<p class="path-caption">{esc(dataset["pathCaption"])}</p>'
            f'<table id="path-table" class="sr-only"><caption>{esc(dataset["pathTitle"])}</caption>'
            f'<thead><tr><th scope="col">{esc(dataset["pathMonthLabel"])}</th>'
            f'<th scope="col">{esc(dataset["pathHoursLabel"])}</th><th scope="col">{esc(dataset["pathValueLabel"])}</th></tr></thead>'
            f'<tbody id="path-table-body">{"".join(rows)}</tbody></table></div>')


def render_calculator(items: list[dict], ext: str, lang: str) -> str:
    labels = {it["id"]: it["text"] for it in items if it["type"] == "calc-label"}
    dataset = load_calculator_data(lang)
    labels.update({"rate": dataset["rateLine"],
                   "realistic-note": dataset["realisticNote"], "technical-note": dataset["technicalNote"]})
    label = lambda key: html.escape(labels[key])
    currency = dataset["currency"]
    money = lambda value: "$" + calculator_number(value)
    hours = lambda value: calculator_number(round(value, 1)) + " h"
    company = dataset["companies"]["mid"]
    initial = calculator_totals(company["people"], company["costPerHour"], dataset)
    model = {key: value for key, value in dataset.items() if key != "sourceNotes"}
    model.update(peopleUnit=labels["people-unit"], costUnit=labels["cost-unit"])
    data = html.escape(json.dumps(model, ensure_ascii=False, separators=(",", ":")), quote=True)
    glyphs = {
        "people": '<circle cx="16" cy="9" r="4"/><path d="M7 28v-5a9 9 0 0 1 18 0v5"/>',
        "cost": '<path d="M16 26A11 11 0 1 1 26 13M15 8v7l-5 3"/><circle cx="23" cy="23" r="7"/><path d="M23 19v8m2-6h-3a1 1 0 0 0 0 2h2a1 1 0 0 1 0 2h-3"/>',
        "repetitive": '<path d="M6 13V7h20l-4-4M26 19v6H6l4 4M6 7l5 5m15 13-5-5"/>',
        "saved": '<path d="M7 4h16M7 28h11M9 4v5c0 4 12 10 12 14v5M21 4v5c0 4-12 10-12 14v5M21 19l3 3 5-6"/>',
        "month-value": '<ellipse cx="16" cy="9" rx="11" ry="5"/><path d="M5 9v14c0 7 22 7 22 0V9M5 16c0 7 22 7 22 0"/>',
        "frontline": '<circle cx="11" cy="9" r="4"/><path d="M3 27v-5a8 8 0 0 1 13-6M20 15l9 12m0-12-9 12"/>',
    }
    glyph = lambda key, caption, decorative=False: calculator_icon(glyphs[key], caption, decorative=decorative)
    buildings = (
        '<path d="M16 56V40h32v16M12 40l6-8h28l6 8zM12 56h40M22 56V44h10v12M38 44h5v5h-5z"/>',
        '<path d="M14 56V24h36v32M10 56h44M29 56V45h6v11M21 31h5v5h-5zm17 0h5v5h-5zM21 41h5v5h-5zm17 0h5v5h-5z"/>',
        '<path d="M15 56V12h34v44M10 56h44M28 56V45h8v11"/>'
        + ''.join(f'<path d="M{x} {y}h5"/>' for y in (20, 28, 36) for x in (22, 37)),
        '<path d="M5 56V23h15V5h25v17h14v34M2 56h60M28 56V45h9v11"/>'
        + ''.join(f'<path d="M{x} {y}h5"/>' for y in (13, 22, 31, 40) for x in (25, 36))
        + '<path d="M10 31h5m-5 9h5m35-10h4m-4 10h4"/>',
    )
    options = []
    for index, segment in enumerate(dataset["segments"]):
        key = segment["key"]
        building = calculator_icon(buildings[index], segment["label"], "0 0 64 64", decorative=True)
        boundary = html.escape(segment["boundary"], quote=True)
        tokens = ''.join(f'<span class="company-token" data-icon="{token["icon"]}">'
                         f'{glyph({"people": "people", "money": "month-value"}[token["icon"]], "", True)}'
                         f'<span>{html.escape(token["text"])}</span></span>' for token in segment["tokens"])
        options.append(f'<div class="company-option"><input type="radio" name="company-segment" '
                       f'id="segment-{key}" value="{key}"{" checked" if key == "mid" else ""} '
                       f'autocomplete="off" disabled tabindex="-1" aria-hidden="true"><button type="button" id="choose-{key}" data-segment="{key}" disabled autocomplete="off" aria-pressed="{str(key == "mid").lower()}" class="company-face{" is-chosen" if key == "mid" else ""}" title="{boundary}"><span class="company-circle" aria-hidden="true"></span>{building}'
                       f'<b>{html.escape(segment["label"])}</b><span class="company-tokens" aria-hidden="true">{tokens}</span>'
                       f'</button><span class="sr-only">{boundary}</span></div>')
    sample = dataset["sampleLine"].replace("{staff}", calculator_number(company["staff"])).replace(
        "{sales}", company["salesText"]).replace("{frontline}", calculator_number(company["frontline"]))
    frontline_label = "front line, excluded from the calculation" if lang == "en" else "de primera línea, fuera del cálculo"
    sales_label = "Sales" if lang == "en" else "Ventas"
    selected = next(segment for segment in dataset["segments"] if segment["key"] == "mid")
    selected_tokens = ''.join(
        f'<span aria-hidden="true"> · </span><span class="company-token" data-icon="{token["icon"]}">'
        f'{glyph({"people": "people", "money": "month-value"}[token["icon"]], labels["people"] if token["icon"] == "people" else sales_label)}'
        f'<span id="selected-company-{token["icon"]}">{html.escape(token["text"])}</span></span>'
        for token in selected["tokens"])
    head = (f'<div class="dash-head"><h3 id="segment-label" class="sr-only">{label("segment")}</h3>'
            f'<div class="company-picker" role="group" aria-labelledby="segment-label">{"".join(options)}</div>'
            f'<p class="company-selection"><span id="selected-company-name">{html.escape(selected["label"])}</span>{selected_tokens}</p>'
            f'<div class="company-summary"><span>{glyph("people", labels["people"])}'
            f'<span id="sample-staff">{calculator_number(company["staff"])}</span></span>'
            f'<span>{glyph("month-value", sales_label)}<span id="sample-sales">{html.escape(company["salesText"])}</span></span>'
            f'<span>{glyph("frontline", frontline_label)}<span id="sample-frontline">{calculator_number(company["frontline"])} {frontline_label}</span></span></div>'
            f'<p id="company-sample" class="sr-only">{html.escape(sample)}</p></div>')
    short_labels = {"people": labels["people"], "cost": labels["cost"], "repetitive": labels["technical"],
                    "saved": "Saved" if lang == "en" else "Ahorradas",
                    "month-value": "$ a month" if lang == "en" else "$ al mes"}
    short_label = lambda key: f'<span class="metric-label" aria-hidden="true">{short_labels[key]}</span>'

    # All market parameters come from this language's dataset.
    monthly_hours = f'{dataset["hoursPerMonth"]:,g}'
    percent = lambda value: f"{value * 100:g}%"
    rates = sorted({department["firstYearRate"] for department in dataset["departments"]})
    first_year_rates = (percent(rates[0]) + " (" + percent(rates[-1]) +
                        (" for customer service)" if lang == "en" else " en atención al cliente)")) if len(rates) > 1 else percent(rates[0])
    scores = [department["automationScore"] for department in dataset["departments"]]
    source_year = re.search(r"(\d{4})", dataset["technicalNote"]).group(1)
    automation_range = (f'{min(scores) * 100:g}–{percent(max(scores))} '
                        f'({"ILO" if lang == "en" else "OIT"} {source_year})')
    team_label = "Team hours" if lang == "en" else "Horas del equipo"
    year_label = labels["year-value"] + ", " + currency
    technical_label = "Technical $ a month" if lang == "en" else "$ técnico al mes"
    ceiling_label = labels["technical"]

    def method_step(key: str, caption: str, accessible: str = "", result: bool = False) -> str:
        name = f' aria-label="{html.escape(accessible, quote=True)}"' if accessible else ""
        classes = "method-step method-result" if result else "method-step"
        return (f'<span class="{classes}"{name}>{glyph(key, "", True)}'
                f'<span>{html.escape(caption)}</span></span>')

    def method_operator(text: str) -> str:
        return f'<span class="method-operator">{html.escape(text)}</span>'

    formula_lines = ([
        f"Per department: team hours equal people multiplied by {monthly_hours} hours per month.",
        f"{labels['technical']} hours equal team hours multiplied by {automation_range}.",
        f"Technical value a month equals automatable (ceiling) hours multiplied by {labels['cost'].lower()} ($/h).",
        f"Saved hours equal team hours × {first_year_rates}.",
        f"Value a month equals saved hours multiplied by {labels['cost'].lower()} ($/h).",
        f"{year_label} equals value a month multiplied by 12.",
    ] if lang == "en" else [
        f"Por departamento: las horas del equipo son las personas multiplicadas por {monthly_hours} horas al mes.",
        f"{labels['technical']}: horas del equipo multiplicadas por {automation_range}.",
        f"El valor técnico al mes son las horas automatizables (techo) multiplicadas por el {labels['cost'].lower()} ($/h).",
        f"Las horas ahorradas son las horas del equipo × {first_year_rates}.",
        f"El valor al mes son las horas ahorradas multiplicadas por el {labels['cost'].lower()} ($/h).",
        f"{year_label} es el valor al mes multiplicado por 12.",
    ])
    method_diagram = (
        '<figure class="method-diagram">'
        f'<figcaption>{"How the calculator works" if lang == "en" else "Cómo calcula la calculadora"}</figcaption>'
        '<div class="method-visual" aria-hidden="true">'
        f'<div class="method-row">{method_step("people", short_labels["people"])}'
        f'{method_operator("× " + monthly_hours + " h")}{method_operator("=")}'
        f'{method_step("people", team_label)}</div>'
        f'<div class="method-row method-branch method-realistic">{method_step("people", team_label)}'
        f'{method_operator("× " + first_year_rates)}{method_operator("=")}'
        f'{method_step("saved", short_labels["saved"], result=True)}</div>'
        f'<div class="method-row method-branch method-realistic">'
        f'{method_step("saved", short_labels["saved"], result=True)}{method_operator("×")}'
        f'{method_step("cost", short_labels["cost"], labels["cost"])}{method_operator("=")}'
        f'{method_step("month-value", short_labels["month-value"], result=True)}{method_operator("× 12")}'
        f'{method_operator("=")}{method_step("month-value", year_label, result=True)}</div>'
        f'<div class="method-ceiling-label">{ceiling_label.capitalize()}</div>'
        f'<div class="method-row method-branch method-ceiling">{method_step("people", team_label)}'
        f'{method_operator("× " + automation_range)}{method_operator("=")}'
        f'{method_step("repetitive", short_labels["repetitive"], result=True)}'
        f'{method_operator("×")}{method_step("cost", short_labels["cost"], labels["cost"])}'
        f'{method_operator("=")}{method_step("month-value", technical_label, result=True)}</div></div>'
        '<ol class="sr-only">' + ''.join(f'<li>{html.escape(line)}</li>' for line in formula_lines) + '</ol></figure>')

    method_diagram = re.sub(r'(<span class="method-operator">[^<]+</span>)(<span class="method-step[^>]*>.*?</svg><span>.*?</span></span>)',
                            r'<span class="method-group">\1\2</span>', method_diagram)

    icons = (
        '<path d="M16 5l9 5-9 5-9-5zM7 16l9 5 9-5M7 22l9 5 9-5"/>',
        '<rect x="6" y="7" width="20" height="20" rx="2"/><path d="M11 7V4h10v3M11 13h10M11 18h3m4 0h3M11 23h3m4 0h3"/>',
        '<path d="M5 26h22M8 22v-7m8 7V11m8 11V5M6 11l9-5 5 3 6-5"/>',
        '<path d="M6 18v-3a10 10 0 0 1 20 0v3M6 16h4v8H6zm16 0h4v8h-4zM24 24c0 3-4 4-8 4"/>',
        '<path d="M4 11l12-6 12 6-12 6zM4 11v13l12 5 12-5V11M16 17v12M10 8l12 6"/>',
        '<circle cx="12" cy="10" r="4"/><path d="M4 26v-3a8 8 0 0 1 16 0v3M22 7a4 4 0 0 1 0 8m2 4a7 7 0 0 1 4 7"/>',
        '<rect x="4" y="5" width="24" height="18" rx="2"/><path d="M12 28h8M16 23v5M12 11l-3 3 3 3m8-6 3 3-3 3"/>',
    )
    cards, bars, accessible = [], [], []
    for index, department in enumerate(dataset["departments"]):
        key = department["key"]
        row = initial["rows"][index]
        controls = []
        for name, value in (("people", company["people"][index]), ("cost", company["costPerHour"][index])):
            fid = f"f-{name}-{index}"
            is_cost = name == "cost"
            step = (0.5 if lang == "en" else 5) if is_cost else 0.5
            minimum = min(company["costPerHour"]) * 0.25 if is_cost else 0
            maximum = max(company["costPerHour"]) * 3 if is_cost else max(company["people"]) * 3
            unit = label("cost-unit" if is_cost else "people-unit")
            shown = (money(value) if is_cost else f"{value:g}")
            caption = label(name) + (f" ({currency})" if is_cost else "")
            display_value = round(value, 2) if is_cost else round(value, 1)
            canonical = f' data-cost="{company["costPerHour"][index]}" data-display="{display_value}"' if is_cost else ""
            slider = (f'<input class="slider {name}-input" id="{fid}" type="range" min="{minimum:g}" max="{maximum:g}" '
                      f'step="{"any" if is_cost else "0.5"}" data-step="{step:g}" value="{display_value}"{canonical} '
                      f'aria-labelledby="dept-{key} label-{fid}" aria-describedby="hint-{name}" '
                      f'aria-valuetext="{shown} {currency + " " if is_cost else ""}{unit}" autocomplete="off" disabled>')
            if not is_cost:
                slider = (f'<button type="button" class="people-step" data-index="{index}" data-delta="-0.5" '
                          f'aria-label="{label("decrease")} {label(key)}" autocomplete="off" disabled>−</button>{slider}'
                          f'<button type="button" class="people-step" data-index="{index}" data-delta="0.5" '
                          f'aria-label="{label("increase")} {label(key)}" autocomplete="off" disabled>+</button>')
            controls.append(f'<div class="department-lever"><div class="lever-label"><label id="label-{fid}" for="{fid}">'
                            f'{glyph(name, html.unescape(caption), True)}{short_label(name)}<span class="sr-only">{caption}</span></label>'
                            f'<div class="value-bubble"><input id="value-{fid}" type="number" data-range="{fid}" '
                            f'aria-labelledby="dept-{key} label-{fid}" aria-describedby="hint-{name}" '
                            f'min="{math.ceil(minimum) if is_cost else minimum:g}" max="{math.floor(maximum) if is_cost else maximum:g}" '
                            f'step="{1 if is_cost else step:g}" data-step="{1 if is_cost else step:g}" '
                            f'value="{round(value) if is_cost else value:g}" autocomplete="off" disabled></div>'
                            f'</div><div class="{"people-track" if not is_cost else "cost-track"}">{slider}</div></div>')
        def department_readout(prefix: str, collapsed: bool = False) -> str:
            attrs = f' id="department-summary-{index}" hidden' if collapsed else ""
            classes = "department-readout department-summary" if collapsed else "department-readout"
            return (f'<dl class="{classes}"{attrs}><div><dt>{glyph("repetitive", labels["repetitive"], True)}{short_label("repetitive")}<span class="sr-only">{label("repetitive")}</span></dt>'
                    f'<dd id="{prefix}-repetitive-{index}">{hours(row["repetitive"])}</dd></div>'
                    f'<div><dt>{glyph("saved", labels["saved"], True)}{short_label("saved")}<span class="sr-only">{label("saved")}</span></dt><dd id="{prefix}-saved-{index}">{hours(row["saved"])}</dd></div>'
                    f'<div><dt>{glyph("month-value", labels["month-value"], True)}{short_label("month-value")}<span class="sr-only">{label("month-value")} ({currency})</span></dt><dd id="{prefix}-money-{index}">{money(row["savedValue"])}</dd></div></dl>')

        cards.append(f'<article class="department-card" id="department-{index}" aria-labelledby="dept-{key}">'
                     f'<div class="department-head"><h3 id="dept-{key}"><button type="button" class="department-toggle" disabled autocomplete="off" id="toggle-{index}" aria-expanded="true" aria-controls="department-body-{index}">{calculator_icon(icons[index], labels[key], decorative=True)}{label(key)}</button></h3>'
                     f'<label class="include-toggle"><input id="include-{index}" type="checkbox" role="switch" '
                     f'aria-checked="true" aria-label="{label("include")} {label(key)}" checked autocomplete="off" disabled>'
                     f'<span aria-hidden="true"></span></label></div>{department_readout("summary", True)}<div id="department-body-{index}">{"".join(controls)}'
                     f'{department_readout("row")}</div></article>')
        share = row["savedValue"] / initial["savedValue"] * 100
        bars.append(f'<div class="department-share" id="share-{index}"><div class="share-caption"><span>{label(key)}</span>'
                    f'<span><span class="sr-only">{label("month-value")} ({currency}) </span>'
                    f'<span class="share-figures"><span id="share-money-{index}">{money(row["savedValue"])}</span><span id="share-percent-{index}">{round(share)}{"%" if lang == "en" else " %"}</span></span></span></div>'
                    f'<div class="share-track" aria-hidden="true"><span id="share-bar-{index}" style="width:{round(share, 2):.2f}%"></span></div></div>')
        for field, caption in (("repetitive", label("repetitive")), ("technicalValue", label("technical") + f" ({currency})"),
                               ("saved", label("saved")), ("savedValue", label("month-value") + f" ({currency})")):
            value = hours(row[field]) if field in ("repetitive", "saved") else money(row[field]) + f" {currency}"
            accessible.append(f'<div><dt>{label(key)}: {caption}</dt><dd id="exact-{field}-{index}">{value}</dd></div>')

    def result(key: str, caption: str, monetary: bool = False) -> str:
        value = calculator_headline(initial[key], dataset, monetary)
        classes = "headline-stat headline-stat-hero" if key == "savedValue" else "headline-stat"
        return (f'<div class="{classes}"><dt>{caption}</dt><dd id="r-{key}" {calculator_figure_attrs(initial[key], dataset, monetary)}>{value}</dd></div>')

    bars = [bars[i] for i in sorted(range(len(bars)), key=lambda i: initial["rows"][i]["savedValue"], reverse=True)]
    starting_figures = f'<p class="starting-figures">{html.escape(dataset["startingFiguresNote"])}</p>'
    realistic = (f'<div class="estimate realistic estimate-ivory" aria-labelledby="realistic-title">'
                 f'<h3 id="realistic-title">{label("realistic")}</h3>'
                 f'<dl class="headline-results">'
                 f'{result("savedValue", label("month-value") + f" ({currency})", True)}'
                 f'{result("savedHours", label("month-hours"))}'
                 f'{result("annualValue", label("year-value") + f", {currency}", True)}</dl>'
                 f'<h4 class="shares-heading">{"Where the value comes from" if lang == "en" else "De dónde sale el valor"}</h4><div class="department-shares" id="department-shares">{"".join(bars)}</div>{starting_figures}</div>')
    team_hours = round(math.fsum(company["people"]) * dataset["hoursPerMonth"], 1)
    technical_percent = round(initial["technicalHours"] / team_hours * 100) if team_hours else 0
    meter_text = (f"{technical_percent}% of the team's office hours" if lang == "en" else
                  f"{technical_percent} % de las horas de oficina del equipo")
    technical = (f'<div class="estimate technical" aria-labelledby="technical-title">'
                 f'<h3 id="technical-title">{label("technical")}</h3>'
                 f'<dl>{result("technicalHours", label("month-hours"))}'
                 f'{result("technicalValue", label("month-value") + f" ({currency})", True)}</dl>'
                 f'<div id="technical-meter" class="technical-meter" role="meter" aria-valuemin="0" aria-valuemax="{team_hours}" aria-valuenow="{round(initial["technicalHours"], 1)}" aria-valuetext="{meter_text}" aria-label="{label("technical")}"><span id="technical-fill" style="width:{initial["technicalHours"] / team_hours * 100:.2f}%"></span><span id="technical-percent">{meter_text}</span></div>'
                 f'<div class="technical-scale"><span>0 h</span><div><span id="team-hours">{calculator_number(team_hours)} h</span>'
                 f'<p class="technical-caption">{label("team-hours")}</p></div></div></div>')
    for key, caption in (("technicalHours", label("technical")), ("technicalValue", label("technical") + f" ({currency})"),
                         ("savedHours", label("saved")), ("savedValue", label("month-value") + f" ({currency})"),
                         ("annualValue", label("year-value") + f", {currency}")):
        value = hours(initial[key]) if key.endswith("Hours") else money(initial[key]) + f" {currency}"
        accessible.append(f'<div><dt>{caption}</dt><dd id="exact-total-{key}">{value}</dd></div>')
    half_time = "0.5 means one person half-time." if lang == "en" else "0.5 es una persona a medio tiempo."
    hints = ''.join(f'<div><dt>{label(name)}:</dt> <dd id="hint-{name}">{label(name + "-hint")}'
                    + (f' {half_time}' if name == "people" else '') + '</dd></div>'
                    for name in ("people", "cost"))
    sources = ''.join('<li' + (' lang="en"' if source.get("lang") == "en" else '') + '>' +
                      inline("[" + source["title"] + "](" + source["url"] + ")", ext) + '</li>'
                      for source in dataset["sources"])
    conditions = ''.join(inline(it["text"], ext) for it in items
                         if it["type"] == "para" and it["style"] in ("small", "terms"))
    definitions = ''.join(f'<div class="segment-definition"><dt>{html.escape(segment["label"])}:</dt> '
                          f'<dd>{html.escape(segment["boundary"])}</dd></div>'
                          for segment in dataset["segments"])
    segment_source = (f'<p class="segment-source">{html.escape(dataset["segmentSource"])}</p>'
                      if "segmentSource" in dataset else '')
    exposure_source = next(source for source in dataset["sources"] if "Occupational Exposure" in source["title"])
    assumption = ("Model assumption: the score is used as the share of repetitive hours that could be automated." if lang == "en" else
                  "Supuesto del modelo: la puntuación se usa como la fracción de horas repetitivas que se podría automatizar.")
    score_rows = ''.join(f'<tr><th scope="row">{label(d["key"])}</th><td>{d["automationScore"]:g}</td>'
                         f'<td lang="en">{html.escape(exposure_source["title"])}</td></tr>' for d in dataset["departments"])
    score_table = (f'<p>{assumption}</p><table class="automation-scores"><caption>'
                   f'{"Model assumptions, informed by exposure research" if lang == "en" else "Supuestos del modelo, informados por la investigación de exposición"}</caption>'
                   f'<thead><tr><th>{label("department")}</th><th>{"Score" if lang == "en" else "Puntuación"}</th>'
                   f'<th>{"Source" if lang == "en" else "Fuente"}</th></tr></thead><tbody>{score_rows}</tbody></table>')
    gross = ("Gross value of released capacity, before implementation and operating costs; not guaranteed cash savings." if lang == "en" else
             "Valor bruto de la capacidad liberada, antes de costos de implementación y operación; no es un ahorro garantizado.")
    gross_note = f'<p class="gross-value-note">{gross}</p>' + (f'<p class="conditions-link">{conditions}</p>' if conditions else "")
    realistic = realistic[:-6] + gross_note + '</div>'
    mid_focus = next((it["text"] for it in items if it["type"] == "mid-focus"), "")
    focus_note = f'<p class="mid-focus">{html.escape(mid_focus)}</p>' if mid_focus else ""
    hours_term, hours_separator, hours_definition = dataset["hoursBasis"].partition(": ")
    if not hours_separator:
        hours_term, hours_definition = labels["month-hours"], dataset["hoursBasis"]
    notes = (f'<details class="fold calculator-notes calculator-notes-fold">'
             f'<summary>{"Notes and sources" if lang == "en" else "Notas y fuentes"}</summary>'
             f'<div class="fold-body"><div class="note-section float-card"><h4>{"Definitions" if lang == "en" else "Definiciones"}</h4>'
             f'<dl class="calculator-definitions">{hints}'
             f'<div><dt>{html.escape(hours_term)}:</dt> <dd id="hours-basis">{html.escape(hours_definition)}</dd></div>'
             f'<div><dt>{label("technical")}:</dt><dd id="technical-note">{label("technical-note")}</dd></div>'
             f'<div><dt>{label("realistic")}:</dt><dd id="realistic-note">{label("realistic-note")}</dd></div>'
             f'{definitions}</dl>{segment_source}</div>'
             f'<div class="note-section float-card"><h4>{"Assumptions" if lang == "en" else "Supuestos"}</h4>'
             f'{focus_note}<p id="micro-limit" hidden>{html.escape(dataset["microLimit"])}</p>'
             f'<p id="calculator-rate">{label("rate")}</p>{score_table}{method_diagram}'
             f'<p id="browser-note">{"Your estimate stays in your browser until you request the PDF using your work email; then we receive your estimate and contact details." if lang == "en" else "Tu estimación se queda en tu navegador hasta que pides el PDF con tu correo de trabajo; entonces recibimos tu estimación y tus datos de contacto."}</p>'
             f'</div><div class="note-section float-card"><h4>{"Limits" if lang == "en" else "Límites"}</h4>'
             f'<p id="calculator-disclaimer">{inline(dataset["noteUnderCalculator"], ext)}</p>'
             f'<details class="fold" id="{html.escape(dataset["sourcesId"], quote=True)}"><summary>{html.escape(dataset["sourcesLinkLabel"])}</summary>'
             f' <div class="fold-body"><ul class="dots">{sources}</ul></div></details></div></div></details>')
    breakdown = "See the breakdown" if lang == "en" else "Ver el desglose"
    summary = (f'<div class="calc-summary" id="calc-summary" hidden><span>{label("realistic")}</span>'
               f'<strong><span class="summary-money-line"><span id="summary-money" {calculator_figure_attrs(initial["savedValue"], dataset, True)}>{calculator_headline(initial["savedValue"], dataset, True)}</span> {"a month" if lang == "en" else "al mes"}</span> · '
               f'<span id="summary-hours" {calculator_figure_attrs(initial["savedHours"], dataset)}>{calculator_headline(initial["savedHours"], dataset)}</span></strong>'
               f'<a href="#calculator-results">{breakdown}</a></div>')
    notice = ('<p class="small terms" role="note" data-calculator-placeholder>'
              'Placeholder figures. United States data is in preparation.</p>'
              if dataset["status"] == "placeholder" else "")
    market = ("U.S. model, in USD. Switching language changes the market and resets the example." if lang == "en" else
              "Modelo de México, en MXN. Cambiar de idioma cambia el mercado y reinicia el ejemplo.")
    empty = "Turn on a department and add staff." if lang == "en" else "Activa un área y añade personal."
    download_label = "My estimate" if lang == "en" else "Mi estimación"
    fields = [("email", "Work email" if lang == "en" else "Correo de trabajo", "email", "email"),
              ("first_name", "First name (optional)" if lang == "en" else "Nombre (opcional)", "text", "given-name"),
              ("last_name", "Last name (optional)" if lang == "en" else "Apellido (opcional)", "text", "family-name"),
              ("company_name", "Company (optional)" if lang == "en" else "Empresa (opcional)", "text", "organization")]
    form_fields = "".join(f'<label for="estimate-{key}">{caption}</label><input id="estimate-{key}" name="{key}" type="{kind}" autocomplete="{completion}"' +
                          (' required aria-describedby="estimate-email-error"' if key == "email" else '') + '>' for key, caption, kind, completion in fields)
    privacy = ('See how we handle your data in our <a href="privacy-notice">Privacy notice</a>.' if lang == "en" else
               'Consulta cómo tratamos tus datos en el <a href="aviso-de-privacidad">Aviso de privacidad</a>.')
    download = (f'<div class="estimate-download"><button type="button" id="estimate-open" aria-expanded="false" aria-controls="estimate-form" hidden>{download_label}</button>'
                f'<form id="estimate-form" hidden novalidate>{form_fields}<p id="estimate-email-error" class="estimate-error" hidden></p>'
                f'<label class="estimate-consent"><input type="checkbox" id="estimate-consent" name="consent_email">'
                f'{"Send me follow-up about this estimate by email." if lang == "en" else "Quiero recibir seguimiento por correo sobre esta estimación."}</label>'
                f'<p class="text-note">{privacy}</p><button type="submit" id="estimate-submit">{"Download PDF" if lang == "en" else "Descargar PDF"}</button></form>'
                '<p id="estimate-status" role="status" aria-live="polite"></p></div>')
    return (f'<div class="calc dash sample-calc" data-cur="{currency}" data-model="{data}">{notice}{head}'
            f'<div class="calculator-workspace"><div class="department-controls">'
            f'<div class="department-grid">{"".join(cards)}</div></div>'
            f'<div class="dash-out" id="calculator-results" tabindex="0" role="region" '
            f'aria-label="{"Results" if lang == "en" else "Resultados"}">'
            f'<p id="calculator-empty" hidden>{empty}</p>{realistic}{technical}</div></div>'
            f'{download}{render_calculator_path(dataset, initial)}{summary}'
            f'<p id="calculator-status" class="sr-only" role="status" aria-live="polite" aria-atomic="true"></p>'
            f'<dl class="sr-only exact-results">{"".join(accessible)}</dl>'
            f'<p class="small calculator-market">{market}</p>{notes}</div>')


CHECK_ICON = '<svg class="check-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true" focusable="false"><path d="m5 12 4 4L19 6"/></svg>'


# Lucide 0.460.0 (ISC): assets/vendor/lucide-LICENSE.txt.
LUCIDE_ICONS = {
    "file-search": '<path d="M14 2v4a2 2 0 0 0 2 2h4" /> <path d="M4.268 21a2 2 0 0 0 1.727 1H18a2 2 0 0 0 2-2V7l-5-5H6a2 2 0 0 0-2 2v3" /> <path d="m9 18-1.5-1.5" /> <circle cx="5" cy="14" r="3" />',
    "files": '<path d="M20 7h-3a2 2 0 0 1-2-2V2" /> <path d="M9 18a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h7l4 4v10a2 2 0 0 1-2 2Z" /> <path d="M3 7.6v12.8A1.6 1.6 0 0 0 4.6 22h9.8" />',
    "filter": '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3" />',
    "box": '<path d="M21 8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16Z" /> <path d="m3.3 7 8.7 5 8.7-5" /> <path d="M12 22V12" />',
    "square-terminal": '<path d="m7 11 2-2-2-2" /> <path d="M11 13h4" /> <rect width="18" height="18" x="3" y="3" rx="2" ry="2" />',
    "folder-lock": '<rect width="8" height="5" x="14" y="17" rx="1" /> <path d="M10 20H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H20a2 2 0 0 1 2 2v2.5" /> <path d="M20 17v-2a2 2 0 1 0-4 0v2" />',
    "network": '<rect x="16" y="16" width="6" height="6" rx="1" /> <rect x="2" y="16" width="6" height="6" rx="1" /> <rect x="9" y="2" width="6" height="6" rx="1" /> <path d="M5 16v-3a1 1 0 0 1 1-1h12a1 1 0 0 1 1 1v3" /> <path d="M12 12V8" />',
    "zap": '<path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z" />',
    "scale": '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" /> <path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z" /> <path d="M7 21h10" /> <path d="M12 3v18" /> <path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2" />',
    "timer-reset": '<path d="M10 2h4" /> <path d="M12 14v-4" /> <path d="M4 13a8 8 0 0 1 8-7 8 8 0 1 1-5.3 14L4 17.6" /> <path d="M9 17H4v5" />',
    "workflow": '<rect width="8" height="8" x="3" y="3" rx="2" /> <path d="M7 11v4a2 2 0 0 0 2 2h4" /> <rect width="8" height="8" x="13" y="13" rx="2" />',
    "badge-check": '<path d="M3.85 8.62a4 4 0 0 1 4.78-4.77 4 4 0 0 1 6.74 0 4 4 0 0 1 4.78 4.78 4 4 0 0 1 0 6.74 4 4 0 0 1-4.77 4.78 4 4 0 0 1-6.75 0 4 4 0 0 1-4.78-4.77 4 4 0 0 1 0-6.76Z" /> <path d="m9 12 2 2 4-4" />',
    "drafting-compass": '<path d="m12.99 6.74 1.93 3.44" /> <path d="M19.136 12a10 10 0 0 1-14.271 0" /> <path d="m21 21-2.16-3.84" /> <path d="m3 21 8.02-14.26" /> <circle cx="12" cy="5" r="2" />',
    "hammer": '<path d="m15 12-8.373 8.373a1 1 0 1 1-3-3L12 9" /> <path d="m18 15 4-4" /> <path d="m21.5 11.5-1.914-1.914A2 2 0 0 1 19 8.172V7l-2.26-2.26a6 6 0 0 0-4.202-1.756L9 2.96l.92.82A6.18 6.18 0 0 1 12 8.4V10l2 2h1.172a2 2 0 0 1 1.414.586L18.5 14.5" />',
    "circle-check": '<circle cx="12" cy="12" r="10" /> <path d="m9 12 2 2 4-4" />',
    "compass": '<path d="m16.24 7.76-1.804 5.411a2 2 0 0 1-1.265 1.265L7.76 16.24l1.804-5.411a2 2 0 0 1 1.265-1.265z" /> <circle cx="12" cy="12" r="10" />',
    "folder-key": '<circle cx="16" cy="20" r="2" /> <path d="M10 20H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H20a2 2 0 0 1 2 2v2" /> <path d="m22 14-4.5 4.5" /> <path d="m21 15 1 1" />',
    "clipboard-list": '<rect width="8" height="4" x="8" y="2" rx="1" ry="1" /> <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /> <path d="M12 11h4" /> <path d="M12 16h4" /> <path d="M8 11h.01" /> <path d="M8 16h.01" />',
    "waypoints": '<circle cx="12" cy="4.5" r="2.5" /> <path d="m10.2 6.3-3.9 3.9" /> <circle cx="4.5" cy="12" r="2.5" /> <path d="M7 12h10" /> <circle cx="19.5" cy="12" r="2.5" /> <path d="m13.8 17.7 3.9-3.9" /> <circle cx="12" cy="19.5" r="2.5" />',
    "blocks": '<rect width="7" height="7" x="14" y="3" rx="1" /> <path d="M10 21V8a1 1 0 0 0-1-1H4a1 1 0 0 0-1 1v12a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-5a1 1 0 0 0-1-1H3" />',
    "chevron-down": '<path d="m6 9 6 6 6-6" />',
    "calculator": '<rect width="16" height="20" x="4" y="2" rx="2" /> <line x1="8" x2="16" y1="6" y2="6" /> <line x1="16" x2="16" y1="14" y2="18" /> <path d="M16 10h.01" /> <path d="M12 10h.01" /> <path d="M8 10h.01" /> <path d="M12 14h.01" /> <path d="M8 14h.01" /> <path d="M12 18h.01" /> <path d="M8 18h.01" />',
}


def line_icon(name: str, drawing: str, stroke_width: str = "1.5") -> str:
    # Every primitive draws as one stroke (pathLength="1"). The rendered line weights of the icon table are set in
    # site.css as stroke widths scaled to each icon's size; vector-effect="non-scaling-stroke" is not used, because
    # in Chromium it measures the pathLength dash in screen pixels and leaves a scaled-up icon half drawn.
    drawing = re.sub(r'<(path|circle|rect|line|polygon)\b', r'<\1 pathLength="1"', drawing)
    return (f'<svg class="{name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{stroke_width}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{drawing}</svg>')


def anchor_icon(name: str, kind: str = "text") -> str:
    """A decorative gold line icon above a heading: `text` for a text card, `package` for a package card."""
    return line_icon(f"anchor-icon {kind}-icon", LUCIDE_ICONS[name])


PACKAGE_ICONS = ("clipboard-list", "waypoints", "blocks")
CALCULATOR_NAV = {"es": "Calculadora", "en": "Calculator"}
# The header menu: five links, flat, in the same order in both languages (page key, fragment, label). The logo links
# home and the call to action stays a separate button. Legal pages, request forms and questionnaires never go here.
# On the product page the first link is the current page, never the calculator fragment.
HEADER_MENU = {
    "es": (("caio", "", "Dirección de IA"), ("explicacion-consultoria", "", "Cómo trabajamos"),
           ("caio", "#calculator", CALCULATOR_NAV["es"]), ("lista-de-verificacion", "", "Lista de verificación"),
           ("quien-esta-detras", "", "Quién está detrás")),
    "en": (("en/caio", "", "AI leadership"), ("en/how-we-work", "", "How we work"),
           ("en/caio", "#calculator", CALCULATOR_NAV["en"]), ("en/ai-vendor-checklist", "", "Vendor checklist"),
           ("en/about", "", "About")),
}
HEADER_NAMES = {   # accessible names; the visible words are the button's «Menú» and the letters of each language
    "es": {"home": "Ophiasoul, inicio", "nav": "Navegación principal", "menu": "Menú principal", "button": "Menú",
           "here": "Español, idioma actual", "other": "Inglés, cambiar idioma"},
    "en": {"home": "Ophiasoul, home", "nav": "Main navigation", "menu": "Main menu", "button": "Menu",
           "here": "English, current language", "other": "Spanish, change language"},
}
MENU_ICON = line_icon("menu-icon", '<line x1="4" x2="20" y1="6" y2="6" /> <line x1="4" x2="20" y1="12" y2="12" /> '
                                   '<line x1="4" x2="20" y1="18" y2="18" />')
TEXT_ICONS = {"partida": "network", "direccion": "compass", "nombre": "folder-key"}   # caio's three text cards
CHEVRON = line_icon("fold-chevron", LUCIDE_ICONS["chevron-down"])


def split_trailing_link(text: str) -> tuple[str, str]:
    """`words [link](address)` → (`words`, `[link](address)`); a text with no trailing link → (text, "")."""
    links = list(LINK_RE.finditer(text))
    if links and links[-1].end() == len(text.rstrip()) and text[:links[-1].start()].strip():
        return text[:links[-1].start()].rstrip(), links[-1][0]
    return text, ""


def conditions_target(href: str) -> bool:
    return bool(re.match(r"(?:\.\./)?(?:condiciones|conditions)#", href))


def outcome_art(kind: str, labels: str = "") -> str:
    drawing = LUCIDE_ICONS[{"time": "timer-reset", "flow": "workflow", "log": "badge-check"}[kind]]
    art = line_icon(f"outcome-icon b-{kind}", drawing, stroke_width="0.75")
    if kind == "flow":
        art += '<ol class="process-labels">' + ''.join(f'<li>{html.escape(label)}</li>' for label in labels.split("|")) + '</ol>'
    return art


def company_sizes(lang: str) -> str:
    """Use the calculator's market boundaries without duplicating sales figures."""
    data = load_calculator_data(lang)
    sizes = []
    for segment in data["segments"][1:]:
        token = next(t["text"] for t in segment["tokens"] if t["icon"] == "money")
        if token == "—":
            value = next(t["text"] for t in segment["tokens"] if t["icon"] == "people") + " people"
        else:
            value = ("over " if lang == "en" else "más de ") if token.startswith(">") else ""
            value += data["currency"] + " " + token.replace("$", "").lstrip(">")
            if lang == "en" and segment["key"] == "mid":
                value += " annual revenue"
        sizes.append(segment["label"] + (": " if lang == "en" else " ") + value)
    return ("" if lang == "en" else "Ventas anuales: ") + " · ".join(sizes) + "."


def capability_icon(index: int) -> str:
    names = ("file-search", "files", "filter", "box", "square-terminal", "folder-lock", "network", "zap", "scale")
    return line_icon("capability-icon", LUCIDE_ICONS[names[index]])


def phase_icon(index: int) -> str:
    names = ("drafting-compass", "hammer", "circle-check")
    return '<span class="phase-icon-box">' + line_icon("phase-icon", LUCIDE_ICONS[names[index]]) + '</span>'


def render_items(items: list[dict], ext: str, assets: str, kind: str, cta_icon: str = "", lang: str = "es", pdf_icon: bool = False, travel: bool = False) -> str:
    parts: list[str] = []
    calc_done = False
    seen_calc = False
    groups = set()

    items = [it for it in items if not (it["type"] == "para" and it.get("style") in ("small", "terms"))] + [it for it in items if it["type"] == "para" and it.get("style") in ("small", "terms")]
    for it in items:
        t = it["type"]
        if t in ("title", "label", "tab", "flow-labels", "mid-focus", "mark-alt", "carousel-pause"):
            continue
        if t in ("outcome", "phase", "tag"):
            if t in groups:
                continue
            groups.add(t)
            rows = [i["values"] for i in items if i["type"] == t]
            if t == "outcome":
                def outcome_panel(text):
                    words_, link = split_trailing_link(text)
                    return f'<p>{inline(words_, ext)}</p>' + (f'<p class="outcome-link">{inline(link, ext)}</p>' if link else "")
                cards = ''.join(
                    f'<article class="outcome-card float-card" data-outcome="{row[0]}"><div class="stage">{outcome_art(row[0], row[3] if len(row) > 3 else "")}</div>'
                    f'<h3>{inline(row[1], ext)}</h3>'
                    f'<div class="outcome-panel" id="outcome-{row[0]}">{outcome_panel(row[2])}</div></article>' for row in rows)
                parts.append('<div class="outcome-cards">' + cards + '</div>')
            elif t == "phase":
                phases = ''.join(f'<li>{phase_icon(i)}<p class="phase-label">{inline(a, ext)}</p><h3>{inline(b, ext)}</h3><p>{inline(c, ext)}</p></li>' for i, (a, b, c) in enumerate(rows))
                parts.append('<ol class="home-phases">' + phases + '</ol>')
            else:
                buttons = ''.join(f'<li><button type="button" class="tag float-card" data-tag="{i}" aria-pressed="{str(i == 0).lower()}" aria-controls="tagpanel">{capability_icon(i)}<span>{inline(a, ext)}</span></button></li>' for i, (a, _, _) in enumerate(rows))
                panels = ''.join(f'<div data-tag-copy="{i}">' + (f'<p class="was">{inline(b, ext)}</p>' if b.strip() else "")
                                 + f'<p class="is">{inline(c, ext)}</p></div>' for i, (_, b, c) in enumerate(rows))
                parts.append('<div class="capabilities"><ul class="tags">' + buttons + '</ul><div class="tagpanel" id="tagpanel" aria-live="polite">' + panels + '</div></div>')
            continue
        if t == "calc-label":
            if not calc_done:
                calc_done = True
                seen_calc = True
                parts.append("__CALC__")
            continue
        if kind == "calculator" and t == "para" and it["style"] in ("small", "terms"):
            continue  # The calculator renders its footnotes together at the end.
        if t == "para" and it.get("mail_only") and BOOKING_HREF.startswith("https://"):
            continue   # the booking calendar is set: the note about the e-mail no longer holds
        if t == "para" and not it["style"] and LINK_RE.sub("", it["text"]).strip() == "" and len(LINK_RE.findall(it["text"])) > 1:
            # a line of links only: set apart by a gap, as in the footer
            links = LINK_RE.findall(it["text"])
            if pdf_icon and kind == "text" and any(h.endswith(".pdf") for _, h in links) and any("lista-de-verificacion" in h and not h.endswith(".pdf") for _, h in links):
                name = "Download PDF" if lang == "en" else "Descargar PDF"
                controls = []
                for a, h in links:
                    if h.endswith(".pdf"):
                        controls.append(f'<a class="pdf-download" href="{html.escape(UP + h, quote=True)}" aria-label="{name}" download><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true" focusable="false"><path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/></svg></a>')
                    else:
                        controls.append(inline(f"[{a}]({h})", ext))
                parts.append('<p class="link-row checklist-controls">' + "".join(controls) + '</p>')
            else:
                parts.append('<p class="link-row">' + "".join(inline(f"[{a}]({h})", ext) for a, h in links) + "</p>")
            continue
        if t == "para":
            cls = {"small": "small", "terms": "small terms", "statement": "statement-line"}.get(it["style"], "")
            if LINK_RE.fullmatch(it["text"].strip()):
                cls = (cls + " link-line").strip()   # a line that is one link: a full tap target on a phone
                target = LINK_RE.fullmatch(it["text"].strip())[2]
                if conditions_target(target):
                    cls += " conditions-link"     # a footnote on its own line, never a second argument
                elif target.endswith("#calculator"):
                    cls += " calculator-link"     # a secondary link: the booking button stays the one main action
            attr = f' class="{cls}"' if cls else ""
            icon = CHECK_ICON + " " if it["style"] == "checklist-legend" else ""
            if icon:
                attr = ' class="small checklist-legend"'
            text = inline(company_sizes(lang) if it['text'] == "{company-sizes}" else it['text'], ext)
            if kind == "cover" and it['text'] in ("[Descargar PDF](ophiasoul-lista-de-verificacion.pdf)", "[Download PDF](ophiasoul-ai-vendor-checklist.pdf)"):
                text = text.replace('class="file"', 'class="file cta"')
            parts.append(f"<p{attr}>{icon}{text}</p>")
        elif t == "contact":
            parts.append(f'<p class="contact-link"><a href="{html.escape(href_for(it["href"], ext), quote=True)}">{html.escape(it["text"])}</a></p>')
        elif t == "answer":
            parts.append(f'<div class="checklist-answer">{CHECK_ICON}<p>{inline(it["text"], ext)}</p></div>')
        elif t == "contrasts":
            prefix = "Instead of " if lang == "en" else "En vez de "
            cards = "".join(f'<li class="contrast-card"><p class="small">{prefix}{inline(a, ext)}</p>'
                            f'<p class="contrast-replacement">{inline(b, ext)}</p></li>' for a, b in it["pairs"])
            parts.append(f'<ol class="contrast-cards" role="list">{cards}</ol>')
        elif t == "packages":
            cards = []
            notes = []
            for index, card in enumerate(it["cards"]):
                if card.get("note"):
                    note, link = split_trailing_link(card["note"])
                    if link and not conditions_target(LINK_RE.fullmatch(link)[2]):
                        note, link = card["note"], ""
                    notes.append(f'<p class="small terms package-note">{inline(note, ext)}</p>')
                    if link:
                        notes.append(f'<p class="conditions-link">{inline(link, ext)}</p>')
                name, separator, price = card["button"].partition(" · ")
                label = f'<span class="package-button-copy"><span class="package-button-name">{inline(name, ext)}</span>'
                if separator:
                    label += f' <span class="package-button-price">{inline(price, ext)}</span>'
                label += '</span>'
                button = render_cta(label, BOOKING_HREF, cta_icon, " cta-outline package-button")
                icon = anchor_icon(PACKAGE_ICONS[index], "package") if index < len(PACKAGE_ICONS) else ""
                cards.append(f'<article class="package-card float-card">{icon}<h3>{inline(card["title"], ext)}</h3>'
                             f'<p>{inline(card["text"], ext)}</p><p class="action">{button}</p></article>')
            parts.append('<div class="package-cards">' + "".join(cards) + '</div>' + "".join(notes))
        elif t == "subhead":
            parts.append(f"<h3>{inline(it['text'], ext)}</h3>")
        elif t == "list":
            tag, cls = ("ol", "nums") if it["ordered"] else ("ul", "dots")
            lis = "".join(f"<li>{inline(e, ext)}</li>" for e in it["entries"])
            parts.append(f'<{tag} class="{cls}">{lis}</{tag}>')
        elif t == "pairs":
            if kind == "steps" and travel:
                names = ("drafting-compass", "filter", "hammer", "files", "circle-check", "network")
                lis = "".join(f'<li><span class="step-icon">{line_icon("step-glyph", LUCIDE_ICONS[names[i]])}</span><span class="when">{inline(a, ext)}</span> <span class="what">{inline(b, ext)}</span></li>'
                              for i, (a, b) in enumerate(it["pairs"]))
                parts.append(f'<ol class="steps travel-steps">{lis}</ol>')
            elif kind == "steps":
                lis = "".join(f'<li><span class="when">{inline(a, ext)}</span> <span class="what">{inline(b, ext)}</span></li>'
                              for a, b in it["pairs"])
                parts.append(f'<ol class="steps">{lis}</ol>')
            else:
                rows = "".join(f"<div><dt>{inline(a, ext)}</dt><dd>{inline(b, ext)}</dd></div>" for a, b in it["pairs"])
                parts.append(f'<dl class="pairs">{rows}</dl>')
        elif t == "card":
            paras = "".join(f"<p>{inline(p, ext)}</p>" for p in it["paras"])
            parts.append(f'<div class="card">{paras}</div>')
        elif t == "button":
            href = BOOKING_HREF if it["href"] == BOOKING else it["href"]
            if it.get("short"):
                # under 400 px the short label shows instead, so the label never wraps past two lines
                label = (f'<span class="cta-full">{inline(it["text"], ext)}</span>'
                         f'<span class="cta-short">{inline(it["short"], ext)}</span>')
                parts.append('<p class="action">' + render_cta(label, href, cta_icon, " has-short") + '</p>')
            else:
                parts.append('<p class="action">' + render_cta(inline(it["text"], ext), href, cta_icon) + '</p>')
        elif t == "fold":
            inner = render_items(it["items"], ext, assets, kind, cta_icon, lang)
            if kind == "home":
                inner = inner.replace("\n", " ")
            anchor = f' id="{html.escape(it["id"], quote=True)}"' if it.get("id") else ""
            fold_class = "fold float-card" if kind == "home" else "fold"
            chevron = CHEVRON if kind == "home" else ""
            summary = (f'<span class="summary-text">{inline(it["summary"], ext)}</span>{chevron}' if chevron
                       else inline(it["summary"], ext))
            parts.append(f'<details class="{fold_class}"{anchor}><summary>{summary}</summary> <div class="fold-body">{inner}</div></details>')
        elif t == "pill":
            parts.append(f'<span class="pill"><img class="chip" width="28" height="28" src="{assets}{CHIP}" alt=""><b>{inline(it["text"], ext)}</b></span>')

    if seen_calc:
        calc_index = parts.index("__CALC__")
        parts[calc_index] = render_calculator(items, ext, lang)
    return "\n      ".join(parts)


def offer_flow(items: list[dict]) -> str:
    """The home page's existing offer words, in reading order, beside decorative SVG."""
    labels = next(it["text"] for it in items if it["type"] == "flow-labels").split("|")
    return ('<div class="offer-flow" aria-labelledby="h-recorrido" role="group">'
            '<svg class="flow-diagram" viewBox="0 0 600 48" width="600" height="48" aria-hidden="true" focusable="false">'
            '<defs><linearGradient id="flow-metal" x1="0" y1="0" x2="0.4" y2="1">'
            '<stop offset="0" stop-color="#75602F"/><stop offset="0.38" stop-color="#D8C58D"/>'
            '<stop offset="0.52" stop-color="#F3DFA0"/><stop offset="0.7" stop-color="#B79A56"/>'
            '<stop offset="1" stop-color="#75602F"/></linearGradient>'
            '<linearGradient id="flow-track-metal" gradientUnits="userSpaceOnUse" x1="100" y1="24" x2="500" y2="24">'
            '<stop offset="0" stop-color="#75602F"/><stop offset="0.38" stop-color="#D8C58D"/>'
            '<stop offset="0.52" stop-color="#F3DFA0"/><stop offset="0.7" stop-color="#B79A56"/>'
            '<stop offset="1" stop-color="#75602F"/></linearGradient></defs>'
            '<path class="flow-track" pathLength="1" d="M100 24H500"/><path class="flow-spark" d="M100 24H500"/>'
            + ''.join(f'<g class="flow-node"><rect x="{x - 24}" y="0" width="48" height="48" rx="12" fill="var(--card)" stroke="none"/>'
                      + line_icon("flow-glyph", LUCIDE_ICONS[name]).replace('<svg ', f'<svg x="{x - 24}" y="0" width="48" height="48" ', 1) + '</g>'
                      for x, name in zip((100, 300, 500), ("drafting-compass", "hammer", "circle-check")))
            + '</svg>'
            '<ol class="flow-labels">' + ''.join('<li>' + html.escape(label) + '</li>' for label in labels) + '</ol></div>')


def season_cta_icon(site: dict, assets: str) -> str:
    """The season's flower on the header's call to action, while the season runs."""
    season = season_on(site)
    until = html.escape(site.get("season-until", ""), quote=True)
    return (f'<img class="cta-season" src="{assets}{SEASONS[season][0]}" width="175" height="176" '
            f'alt="" aria-hidden="true" data-until="{until}">' if season else "")


def site_header(lang: str, here: str, ext: str, assets: str, page_key: str, alt_key: str, site: dict, cta_icon: str,
                tone: str = "light", is_home: bool = False, is_caio: bool = False, known: set | None = None) -> str:
    """The header every page shares, built pages and the request forms alike."""
    # the header, sticky from the top on every page: the mark (the home link), the calculator icon on the phone, the
    # menu (five links and the language switch; one row when it fits, else a «Menú» disclosure) and the call to action
    names = HEADER_NAMES[lang]
    brand_inner = (f'<picture><source type="image/webp" srcset="{assets}{MARK_NAV_WEBP}"><img class="bar-mark" width="32" height="32" src="{assets}{MARK_NAV}" alt=""></picture>'
                   f'<span class="wordmark-text">Ophiasoul</span>')
    name_tag = (f'<a class="wordmark" href="{href_to(target_key(here, "index"), ext, here)}" aria-label="{names["home"]}"'
                + (' aria-current="page"' if is_home else "") + f'>{brand_inner}</a>')
    other = "en" if lang == "es" else "es"
    code, _, group = LANG_NAMES[lang]
    o_code = LANG_NAMES[other][0]
    # the language switch: the flag and the letters; the name says which is current (never aria-current). It shows
    # only when the other language exists in this build (an English hold removes content/en/)
    switch = "" if known is not None and alt_key not in known else (f'<nav class="lang" aria-label="{group}">'
              f'<a class="lang-on" href="{href_to(page_key, ext, here)}" hreflang="{lang}" aria-label="{names["here"]}">{FLAGS[lang]}<span class="lang-code" aria-hidden="true">{code}</span></a>'
              f'<a class="lang-to" href="{href_to(alt_key, ext, here)}" hreflang="{other}" aria-label="{names["other"]}">{FLAGS[other]}<span class="lang-code" aria-hidden="true">{o_code}</span></a></nav>')
    menu_items = []
    for key, fragment, text in HEADER_MENU[lang]:
        if known is not None and key not in known:
            continue
        if key == page_key and fragment:
            href = fragment   # the calculator on its own page: a same-page jump, never the current page
        else:
            href = href_to(key, ext, here) + fragment
        current = ' aria-current="page"' if key == page_key and not fragment else ""
        menu_items.append(f'<li><a href="{html.escape(href, quote=True)}"{current}>{html.escape(text, quote=False)}</a></li>')
    menu = (f'<details class="menu"><summary aria-label="{names["menu"]}">{MENU_ICON}<span>{names["button"]}</span></summary>'
            f'<div class="menu-panel"><nav class="menu-nav" aria-label="{names["nav"]}"><ul>{"".join(menu_items)}</ul></nav>{switch}</div></details>')
    cta_text, cta_short, cta_href = (site.get(f"header-cta-{lang}", ""), site.get(f"header-cta-{lang}-short", ""),
                                     booking_href(site, lang))
    head_cta = ""
    if cta_text and cta_href:
        label = html.escape(cta_text, quote=False)
        if cta_short:
            label = (f'<span class="cta-full">{label}</span>'
                     f'<span class="cta-short">{html.escape(cta_short, quote=False)}</span>')
        head_cta = render_cta(label, cta_href, cta_icon, " cta-head" + (" has-short" if cta_short else ""))
    # the calculator icon beside «Menú» while the links are folded (from 360 px); in the row the menu's third link
    # takes its place. Its name is kept for screen readers.
    calc_name = CALCULATOR_NAV[lang]
    calc_href = ("#calculator" if is_caio else href_to(target_key(here, "caio"), ext, here) + "#calculator")
    calc_link = (f'<a class="bar-calc" href="{html.escape(calc_href, quote=True)}">'
                 + line_icon("bar-calc-icon", LUCIDE_ICONS["calculator"])
                 + f'<span class="bar-calc-text">{calc_name}</span></a>')
    return (f'<header class="bar" data-tone="{tone}">\n    <div class="wrap">\n      <div class="bar-row">'
            f'{name_tag}{calc_link}{menu}{head_cta}</div>\n    </div>\n  </header>')


def render_page(page: dict, ground: str, preview: bool, art: str = "off", site: dict | None = None,
                known: set | None = None) -> str:
    global LINK_DIR, BOOKING_HREF, UP
    site = site or {}
    BOOKING_HREF = booking_href(site, page["meta"].get("lang", "es"))
    meta = page["meta"]
    ext = ".html" if preview else ""
    here = posixpath.dirname(meta["output"])          # "" or "en"
    LINK_DIR = here
    up = "../" * ((here.count("/") + 1 if here else 0) + (2 if preview else 0))
    assets = up + "assets/"
    season = season_on(site)
    cta_icon = season_cta_icon(site, assets)
    UP = up
    favicon = up + "favicon.png"
    is_home = Path(meta["output"]).stem == "index"
    is_caio = Path(meta["output"]).stem == "caio"
    floating_document = meta["output"] in (
        "aviso-de-privacidad.html", "en/privacy-notice.html",
        "condiciones.html", "en/conditions.html",
        "explicacion-consultoria.html", "en/how-we-work.html")
    is_about = meta["output"] in ("quien-esta-detras.html", "en/about.html")
    hero_decoding = ' decoding="async"' if is_caio else ""
    hero_sheen = '<span class="mark mark-sheen" aria-hidden="true"></span>' if is_home else ""
    # Keep the original 480px home mark at every density.
    hero_sources = "" if is_home else f' srcset="{assets}{MARK_SM} 240w, {assets}{MARK} 480w" sizes="(min-width: 940px) 440px, 240px"'
    hero_webp_sources = hero_sources.replace(".png", ".webp") if hero_sources else f' srcset="{assets}{MARK_WEBP}"'
    lang = meta["lang"]
    body_blocks = [b for b in page["blocks"] if b["kind"] != "footer"]
    progress_blocks = [b for b in body_blocks if not is_home or b["options"].get("id") != "work-with"]
    footers = [b for b in page["blocks"] if b["kind"] == "footer"]
    sections: list[str] = []
    for block in body_blocks:
        kind, items = block["kind"], block["items"]
        sid = html.escape(block["options"].get("id") or f"b{block['number']}", quote=True)
        screen_min = f' data-screens="{block["options"]["screens"]}"' if kind in ("cover", "calculator", "close") and "screens" in block["options"] else ""
        title = next((it for it in items if it["type"] == "title"), None)
        label = next((it for it in items if it["type"] == "label"), None)
        layers = art == "on" and (kind in ("cover", "close") or (meta["layout"] == "screens" and (not is_home or sid != "work-with")))
        memory = f'    {memory_layers(len(sections))}\n' if layers else ""
        if layers and meta["layout"] == "screens" and kind != "close":   # the carousel's close carries no progress
            memory += f'    {memory_progress(progress_blocks.index(block) + 1, len(progress_blocks))}\n'

        geared = art == "on" and kind not in ("cover", "close") and block["options"].get("art") == "gears"
        gears = '    <div class="art-gears" aria-hidden="true"></div>\n' if art == "on" and (kind in ("cover", "close") or geared) else ""
        if gears and is_home and kind == "cover" and not preview and ground != "light":
            gears = '    <div class="art-r71" aria-hidden="true"></div>\n'
        if is_home and sid == "work-with":
            sections.append(logo_strip(lang, assets))
            continue
        if is_home and kind not in ("cover",):
            rest = render_items(items, ext, assets, "home", "", lang)
            heading = inline(title["text"], ext) if title else ""
            heading_class = ' class="statement"' if sid == "personas" else ""
            label_html = f'<p class="label">{inline(label["text"], ext)}</p>' if label else '<span></span>'
            sections.append(
                f'<section class="slide home-section {kind}{" middle-band" if kind != "close" else ""}{" layered" if layers else ""}{" is-floating" if "float" in block["options"] else ""}" id="{sid}" aria-labelledby="h-{sid}"{screen_min} data-slide>'
                + gears + memory + '<div class="wrap"><div class="home-heading">' + label_html
                + f'<h2 id="h-{sid}"{heading_class}>{heading}</h2></div><div class="body">{rest}</div></div></section>')
            continue
        if kind == "cover":
            head = ""
            if label:
                head += f'<p class="label">{inline(label["text"], ext)}</p>\n        <hr class="tick" aria-hidden="true">\n        '
            head += f'<h1 id="h-{sid}">{inline(title["text"], ext)}</h1>' if title else ""
            named = f' aria-labelledby="h-{sid}"' if title else ""
            rest = render_items(items, ext, assets, "cover", "", lang)
            rays = '<canvas class="hero-rays" aria-hidden="true"></canvas>' if is_home else ""
            mark_alt = html.escape(next((it["text"] for it in items if it["type"] == "mark-alt"), ""), quote=True)
            if is_home:
                head = re.sub(r"<(p|h1) ", r"<\1 data-clear ", head).replace('<hr class="tick" aria-hidden="true">', "")
                head = head.replace("en tiempo", "en&nbsp;tiempo")
                rest = rest.replace('<p>', '<p data-clear>').replace('class="cta"', 'class="cta hero-cta" data-clear')
                rest = rest.replace('<p class="link-line calculator-link">', '<p data-clear class="link-line calculator-link">')
            sections.append(
                f'<section class="slide cover{" document-cover" if floating_document else ""}{" layered" if layers else ""}" id="{sid}"{named}{screen_min} data-slide>\n'
                + rays + gears + memory +
                f'    <div class="wrap cover-grid">\n'
                f'      <div class="cover-text">\n        {head}\n      {rest}\n      </div>\n'
                f'      <div class="cover-mark"><picture><source type="image/webp"{hero_webp_sources}><img class="mark" width="480" height="480" src="{assets}{MARK}"{hero_sources} fetchpriority="high"{hero_decoding} alt="{mark_alt}"></picture>{hero_sheen}</div>\n'
                f'    </div>\n  </section>')
        else:
            statement = ' class="statement"' if title and ((is_home and sid == "personas") or "*" in title["text"]) else ""
            heading = inline(title["text"], ext) if title else ""
            h2 = f'<h2 id="h-{sid}"{statement}>{heading}</h2>\n      ' if title else ""
            if is_caio and sid in TEXT_ICONS and h2:
                # a decorative anchor above the heading of each plain text card (the heading carries the meaning)
                h2 = f'<div class="anchor-head">{anchor_icon(TEXT_ICONS[sid])}{h2.rstrip()}</div>\n      '
            named = f' aria-labelledby="h-{sid}"' if title else ""
            rest = render_items(items, ext, assets, kind, "", lang, pdf_icon=is_home and sid == "lista", travel=is_caio and kind == "steps")
            if Path(meta["output"]).stem == "caio" and sid == "recorrido":
                rest = offer_flow(items) + '\n      ' + rest
            shape = "stack" if kind in WIDE or block["options"].get("layout") == "stack" else "split"
            if floating_document:
                shape = "stack float-card"
            if meta["output"] in ("condiciones.html", "en/conditions.html"):
                paragraphs = 0
                def quiet_conditions(match):
                    nonlocal paragraphs
                    paragraphs += 1
                    return '<p class="conditions-note">' if paragraphs > 1 or sid == "lista" else match[0]
                rest = re.sub(r'<p>', quiet_conditions, rest)
            if art == "on" and kind == "close" and Path(meta["output"]).stem != "caio":
                inner = (f'    <div class="wrap cover-grid close-grid">\n      <div class="cover-text">\n      {h2}<div class="body">\n      {rest}\n      </div>\n      </div>\n'
                         f'      <div class="cover-mark"><picture><source type="image/webp" srcset="{assets}{MARK_SM_WEBP} 240w, {assets}{MARK_WEBP} 480w" sizes="(min-width: 940px) 360px, 168px"><img class="mark" width="480" height="480" src="{assets}{MARK}" srcset="{assets}{MARK_SM} 240w, {assets}{MARK} 480w" sizes="(min-width: 940px) 360px, 168px" loading="lazy" decoding="async" alt=""></picture></div>\n    </div>\n')
            else:
                start = ' id="calculator"' if kind == "calculator" else ""   # where every calculator link lands
                inner = f'    <div class="wrap {shape}"{start}>\n      {h2}<div class="body">\n      {rest}\n      </div>\n    </div>\n'
            if is_about and sid == "formacion":
                inner += '    ' + logo_strip(lang, assets, certifications=True) + '\n'
            band = kind == "close" and (is_home or is_about or Path(meta["output"]).stem in ("lista-de-verificacion", "ai-vendor-checklist"))
            sections.append(
                f'<section class="slide {kind}{" middle-band document-band" if floating_document else ""}{" middle-band product-band" if is_caio and kind not in ("cover", "close") else ""}{" layered" if layers else ""}{" geared" if geared else ""}{" scroll-band" if band else ""}{" is-floating" if "float" in block["options"] else ""}" id="{sid}"{named}{screen_min} data-slide>\n'
                + gears + memory + inner + '  </section>')

    foot = ""
    for block in footers:
        tagline = FOOTER_TAGLINES[lang]
        rows = [f'<div class="foot-brand"><picture><source type="image/webp" srcset="{assets}{MARK_NAV_WEBP}"><img width="32" height="32" src="{assets}{MARK_NAV}" loading="lazy" decoding="async" alt=""></picture>'
                f'<p class="text-note foot-tagline">{tagline}</p></div>']
        for it in block["items"]:
            if it["type"] == "para" and LINK_RE.sub("", it["text"]).strip() == "" and len(LINK_RE.findall(it["text"])) > 1:
                # a line of links only: set apart by a gap, never joined by a middle dot
                rows.append('<p class="foot-links">' + "".join(inline(f"[{a}]({h})", ext) for a, h in LINK_RE.findall(it["text"])) + "</p>")
            elif it["type"] == "para" and it["text"].startswith("Ophiasoul · "):
                brand, entity = it["text"].split(" · ", 1)
                rows.append(f'<p class="foot-identity"><span>{inline(brand, ext)}</span><span>{inline(entity, ext)}</span></p>')
            elif it["type"] == "para":
                rows.append(f"<p>{inline(it['text'], ext)}</p>")
            elif it["type"] == "pill":
                rows.append("<p>© 2026 Ophiasoul. " + ("All rights reserved." if lang == "en" else "Todos los derechos reservados.") + "</p>")
                rows.append(f'<span class="pill"><img class="chip" width="28" height="28" src="{assets}{CHIP}" loading="lazy" decoding="async" alt=""><b>{inline(it["text"], ext)}</b></span>')
        foot = (("" if is_home else logo_strip(lang, assets)) + '<footer class="foot">\n    <div class="wrap">\n      <i class="accent-line"></i>\n      '
                + "\n      ".join(rows) + "\n    </div>\n  </footer>")
    alt_out = meta.get("alt") or LANG_HOME["en" if lang == "es" else "es"]
    # home starts dark over the hero (and stays dark without the script); every other page is ivory
    header = site_header(lang, here, ext, assets, target_key("", meta["output"][:-5]), target_key("", alt_out[:-5]),
                         site, cta_icon, "dark" if is_home and ground in ("mix", "dark") else "light",
                         is_home, is_caio, known)

    lane = "lane: light" if ground == "light" else f"ground: {ground}"
    indexed = not preview and meta["output"] in INDEXED
    hreflang = ""
    if indexed and meta.get("alt") in INDEXED:
        # both languages indexed: each names the other, and the Spanish home is the default
        es_out, en_out = (meta["output"], meta["alt"]) if lang == "es" else (meta["alt"], meta["output"])
        url_of = lambda o: SITE_URL + (posixpath.dirname(o) + "/" if Path(o).stem == "index" and posixpath.dirname(o) else
                                         "" if Path(o).stem == "index" else o[:-5])
        hreflang = (f'\n<link rel="alternate" hreflang="es" href="{url_of(es_out)}">'
                    f'\n<link rel="alternate" hreflang="en" href="{url_of(en_out)}">'
                    f'\n<link rel="alternate" hreflang="x-default" href="{url_of(es_out)}">')
    # Reuse the page's existing hero line when no separate description has been supplied.
    # Sharing metadata does not grant permission to index a page or its previews.
    hero_line = next(it["text"] for b in body_blocks for it in b["items"] if it["type"] == "title")
    desc = html.escape(meta.get("description") or plain(hero_line), quote=True)
    url = SITE_URL + ((here + "/" if here else "") if is_home else meta["output"][:-5])
    og_title = html.escape(meta["title"], quote=True)
    robots = (f'<meta name="description" content="{desc}">\n'
                  f'<meta property="og:type" content="website">\n'
                  f'<meta property="og:site_name" content="Ophiasoul">\n'
                  f'<meta property="og:locale" content="{"es_MX" if lang == "es" else "en_US"}">\n'
                  f'<meta property="og:title" content="{og_title}">\n'
                  f'<meta property="og:description" content="{desc}">\n'
                  f'<meta property="og:url" content="{url}">\n'
                  + (f'<meta property="og:image" content="{SITE_URL}assets/{SEASONS[season][1]}">\n'
                     f'<meta property="og:image:width" content="1200">\n'
                     f'<meta property="og:image:height" content="630">\n'
                     f'<meta property="og:image:alt" content="Ophiasoul">\n'
                     f'<meta name="twitter:card" content="summary_large_image">\n' if season else
                     f'<meta property="og:image" content="{SITE_URL}assets/{MARK}">\n'
                     f'<meta property="og:image:width" content="480">\n'
                     f'<meta property="og:image:height" content="480">\n'
                     f'<meta property="og:image:alt" content="Ophiasoul">\n'
                     f'<meta name="twitter:card" content="summary">\n') +
                  f'<link rel="canonical" href="{url}">' + hreflang)
    if not indexed:
        robots = '<meta name="robots" content="noindex">\n' + robots
    gate = f" . gate: {meta['gate']}" if meta.get("gate") else ""
    title_text = html.escape(meta["title"], quote=False)
    joined = "\n\n  ".join(sections)
    font_preloads = "\n".join(f'<link rel="preload" href="{assets}{font}" as="font" type="font/woff" crossorigin>'
                              for font in albert_sans_fonts())
    gears_preload = (f'<link rel="preload" as="image" href="{assets}art-gears-dark-220.avif" '
                     'type="image/avif" media="(max-width: 619px)">\n'
                     if is_home and ground in ("dark", "mix") else "")
    hero_preload = (f'<link rel="preload" as="image" href="{assets}{MARK_WEBP}" type="image/webp"'
                    + hero_webp_sources.replace(' srcset=', ' imagesrcset=').replace(' sizes=', ' imagesizes=')
                    + ' fetchpriority="high">\n' if is_caio else "")
    return f"""<!doctype html>
<html lang="{html.escape(meta['lang'], quote=True)}" data-ground="{ground}" data-layout="{html.escape(meta['layout'], quote=True)}" data-art="{art}"{' data-home="true"' if is_home else ""}>
<head>
<meta charset="utf-8">
<title>{title_text}</title>
<!-- brand: ophiasoul . scope: {meta['scope']} . tier: public{gate} . {lane} -->
<!-- Built by build.py from content/{page['name']}.md. Edit that file, then run `python3 build.py`; never edit this one. -->
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#FBF9F5">
{robots}
<link rel="icon" type="image/png" href="{favicon}">
{font_preloads}
{gears_preload}{hero_preload}<link rel="stylesheet" href="{assets}site.css">
<script src="{assets}site.js" defer></script>
</head>
<body>
<a class="skip-link" href="#main-content">{"Saltar al contenido principal" if lang == "es" else "Skip to main content"}</a>
<div class="frame">
  {header}

  <main id="main-content" tabindex="-1">
  {joined}
  </main>

  {foot}
</div>
</body>
</html>
"""


# ───────────────────────────── commands ─────────────────────────────

def load_pages(only: list[str] | None) -> list[dict]:
    paths = sorted(p for p in [*CONTENT.glob("*.md"), *CONTENT.glob("en/*.md")] if p.name.lower() not in ("readme.md", "voice.md"))
    pages = [parse_page(p) for p in paths]
    for page, path in zip(pages, paths):
        if path.parent != CONTENT:
            page["name"] = f"{path.parent.name}/{path.stem}"   # en/home
    if only:
        known = {p["name"] for p in pages}
        unknown = [n for n in only if n not in known]
        if unknown:
            sys.exit(f"build.py: no content file for {', '.join(unknown)}; pages are: {', '.join(sorted(known))}")
    return pages


def built_html_paths(pages: list[dict]) -> list[Path]:
    """All build targets, even during a --page build; shared with the weight CLI."""
    paths = [ROOT / name for name in STANDALONE_HTML]
    for page in pages:
        out_name = page["meta"]["output"]
        paths.append(ROOT / out_name)
        paths.extend(PREVIEW / ground / out_name for ground in GROUNDS)
    return paths


def planned_outputs(pages: list[dict], ground: str, only: list[str] | None, art: str = "off", site: dict | None = None) -> dict[Path, str]:
    """Every file a build writes, with its text."""
    files: dict[Path, str] = {}
    known = {target_key("", p["meta"]["output"][:-5]) for p in pages if p["meta"].get("output")}
    for page in pages:
        if only and page["name"] not in only:
            continue
        out_name = page["meta"]["output"]
        files[ROOT / out_name] = render_page(page, ground, preview=False, art=art, site=site, known=known)
        for g in GROUNDS:
            files[PREVIEW / g / out_name] = render_page(page, g, preview=True, art=art, site=site, known=known)
    for path, source in files.items():
        check_font_preloads(path, source)
        errors = check_gears_preload(path, source)
        if errors:
            sys.exit("build.py: " + "; ".join(errors))
    if not only:
        files.update(crawl_files())
    return files


def page_url(out: str) -> str:
    """The public address of a built page: `index.html` → https://ophiasoul.ai/, `caio.html` → …/caio."""
    folder, stem = posixpath.dirname(out), Path(out).stem
    return SITE_URL + ((folder + "/" if folder else "") if stem == "index" else out[:-5])


def crawl_files() -> dict[Path, str]:
    """robots.txt and sitemap.xml, from INDEXED: the sitemap lists exactly the pages search engines may index."""
    robots = ("# Built by build.py. Every page may be crawled; the pages that must stay out of search carry noindex.\n"
              "User-agent: *\nAllow: /\n\n"
              f"Sitemap: {SITE_URL}sitemap.xml\n")
    urls = "".join(f"  <url><loc>{html.escape(page_url(o))}</loc></url>\n" for o in INDEXED)
    sitemap = ('<?xml version="1.0" encoding="UTF-8"?>\n'
               '<!-- Built by build.py from INDEXED: the pages search engines may index. -->\n'
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
    return {ROOT / "robots.txt": robots, ROOT / "sitemap.xml": sitemap}


def report(problems: list[Problem]) -> None:
    print(f"build.py: {len(problems)} problem(s). Nothing was written.", file=sys.stderr)
    for problem in problems:
        print(str(problem), file=sys.stderr)


def cmd_renumber(pages: list[dict]) -> int:
    changed = 0
    for page in pages:
        lines = page["path"].read_text(encoding="utf-8").split("\n")
        count = 0
        for i, line in enumerate(lines):
            m = HEADER_RE.match(line.rstrip())
            if m:
                count += 1
                new = re.sub(r"^==\s*\d+", f"== {count:02d}", line, count=1)
                if new != line:
                    lines[i] = new
                    changed += 1
        page["path"].write_text("\n".join(lines), encoding="utf-8")
    print(f"build.py: renumbered {changed} block header(s). Now run `python3 build.py`.")
    return 0


def cmd_list(pages: list[dict], only: list[str] | None) -> int:
    for page in pages:
        if only and page["name"] not in only:
            continue
        print(f"{page['name']}.md  →  {page['meta'].get('output', '?')}  ({page['meta'].get('layout', '?')})")
        for block in page["blocks"]:
            title = next((plain(it["text"]) for it in block["items"] if it["type"] == "title"), "")
            total = sum(words(" ".join(str(v) for v in flatten_text(it))) for it in block["items"])
            print(f"  {block['number']}  {block['kind']:<10} {total:>4} words  {title[:64]}")
    return 0


def flatten_text(item: dict) -> list[str]:
    texts: list[str] = []
    for key in ("text", "summary", "label", "hint"):
        if isinstance(item.get(key), str):
            texts.append(item[key])
    texts += item.get("entries", [])
    texts += item.get("paras", [])
    for a, b in item.get("pairs", []):
        texts += [a, b]
    for sub in item.get("items", []):
        texts += flatten_text(sub)
    return texts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="build.py",
        description="Build the Ophiasoul site from content/*.md. With no option it checks the text and, if every block "
                    "passes the readability rules, writes the pages and a dark and a light preview of each.",
        epilog="Exit code 0: done. 1: the text breaks a rule or a built page is out of date (--check). 2: bad option.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                      help="check the text and whether the built pages are current; write nothing")
    parser.add_argument("--require-final", action="store_true",
                        help="fail if any calculator dataset still has placeholder figures")
    mode.add_argument("--renumber", action="store_true",
                      help="rewrite the block numbers in content/*.md to match the order of the blocks; build nothing")
    mode.add_argument("--list", action="store_true",
                      help="print every block with its kind, word count and title; write nothing")
    parser.add_argument("--ground", choices=GROUNDS,
                        help="ground of the site pages for this run (default: the `ground:` line in content/_site.txt). "
                             "The previews are always built on every ground.")
    parser.add_argument("--page", action="append", metavar="NAME",
                        help="only this page (a content file name without .md); repeat for several")
    args = parser.parse_args(argv)

    if not CONTENT.is_dir():
        sys.exit(f"build.py: no content folder at {CONTENT}")
    pages = load_pages(args.page)

    if args.renumber:
        return cmd_renumber(pages)
    if args.list:
        return cmd_list(pages, args.page)

    placeholders = [calculator_data_path(lang) for lang in CALCULATOR_LOCALES
                    if load_calculator_data(lang)["status"] == "placeholder"]
    for path in placeholders:
        print(f"build.py: warning: {path.relative_to(ROOT)} contains placeholder calculator figures.")
    if args.require_final and placeholders:
        print("build.py: --require-final failed: every calculator dataset must have status final.", file=sys.stderr)
        return 1

    site = parse_site()
    ground = args.ground or site.get("ground", "light")
    if ground not in GROUNDS:
        sys.exit(f"build.py: `ground:` in content/_site.txt is `{ground}`; use light or dark")
    if ground != "light" and not DARK_RULING_RE.match(site.get("dark-ruling", "")):
        sys.exit(f"build.py: the site pages cannot be built `{ground}`. Every customer-facing surface is light "
                 "(D-20261113-16 · Light Ground On Every Customer-Facing Surface). A dark site needs James's ruling: "
                 "add its decision id to content/_site.txt as a line `dark-ruling: D-YYYYMMDD-NN`, then build again. "
                 "The dark previews in preview/dark/ are always built and need nothing. Nothing was written.")
    art = site.get("art", "off")
    if art not in ART_VALUES:
        sys.exit(f"build.py: `art:` in content/_site.txt is `{art}`; use on or off")
    for needed in (SRC / "site.css", SRC / "site.js", ASSETS / MARK, ASSETS / MARK_NAV, ASSETS / MARK_NAV_WEBP, ASSETS / MARK_SM, ASSETS / MARK_WEBP, ASSETS / MARK_SM_WEBP, ASSETS / CHIP, *(ASSETS / g for g in GEARS),
                   *(ASSETS / f for f in HERO_R71), *(ASSETS / f for f in SEASONS.get(season_on(site), ()))):
        if not needed.exists():
            sys.exit(f"build.py: missing {needed.relative_to(ROOT)}")
    for filename in HERO_R71:
        if (ASSETS / filename).stat().st_size > 250_000:
            sys.exit(f"build.py: assets/{filename} exceeds 250,000 bytes")
    from tools.hero_wire import WIRE_NAME, WIRE_LIMIT, wire_mask
    wire_path = ASSETS / WIRE_NAME
    wire_bytes = wire_mask()
    if wire_path.exists() and wire_path.stat().st_size > WIRE_LIMIT:
        sys.exit(f"build.py: assets/{WIRE_NAME} exceeds {WIRE_LIMIT:,} bytes")

    problems, notes = check_site(pages)
    if problems:
        report(problems)
        return 1
    if site.get("season", "off").strip() in SEASONS and not season_on(site):
        notes.append(f"the season `{site['season']}` ended on {site.get('season-until', '?')} (or its date is unreadable): "
                     "the pages are built without it. Set `season: off` in content/_site.txt.")
    elif season_on(site):
        notes.append(f"the season `{season_on(site)}` shows until {site['season-until']} (content/_site.txt)")
    for note in notes:
        print(f"build.py: note: {note}")

    files = planned_outputs(pages, ground, args.page, art, site)
    asset_files = planned_assets()
    for error in check_served_assets({} if args.check else asset_files):
        print(f"build.py: {error}", file=sys.stderr)
        return 1
    node = shutil.which("node")
    if node and subprocess.run([node, "--check"], input=asset_files[JS_FILE], text=True,
                               capture_output=True).returncode:
        print("build.py: generated JavaScript does not parse", file=sys.stderr)
        return 1
    files.update(asset_files)
    files[wire_path] = wire_bytes
    paragraph_css = re.search(r"/\* paragraph-system:start \*/(.*?)/\* paragraph-system:end \*/",
                              (SRC / "site.css").read_text(encoding="utf-8"), re.S)[1].strip()
    type_css = standalone_type_css()
    for name in STANDALONE_HTML:
        path = ROOT / name
        source = path.read_text(encoding="utf-8")
        if name in REQUEST_FORMS:
            # These standalone forms remain their own source. Change presentation only: the form, its fields and
            # its script are untouched. The header is the one every page shares (the five links, the flag and
            # its letters, the calculator icon, sticky); the forms are never in the menu and carry no aria-current.
            form_dir = posixpath.dirname(name)
            form_assets = "../" * (form_dir.count("/") + 1 if form_dir else 0) + "assets/"
            form_key, twin_key = (target_key("", form[:-5]) for form in (name, REQUEST_FORMS[name]))
            header = site_header("en" if name.startswith("en/") else "es", form_dir, "", form_assets, form_key, twin_key,
                                 site, season_cta_icon(site, form_assets),
                                 known={target_key("", p["meta"]["output"][:-5]) for p in pages if p["meta"].get("output")}
                                 | {target_key("", f[:-5]) for f in REQUEST_FORMS if (ROOT / f).is_file()})
            source = re.sub(r'<header class="bar"[^>]*>.*?</header>', lambda _: header, source, count=1, flags=re.S)
            source = source.replace('class="step"', 'class="step float-card"')
            source = source.replace('class="intake-shell"', 'class="intake-shell middle-band"')
            source = re.sub(r'\.intake-panel\{position:relative;isolation:isolate\}.*?(?=select\{)', '', source, flags=re.S)
            source = re.sub(r'<div class="intake-art"[^>]*>.*?</svg></div>\s*', '', source, flags=re.S)
            art_markup = ('<div class="intake-art" aria-hidden="true">'
                          '<canvas class="hero-rays" aria-hidden="true"></canvas>'
                          '<div class="art-r71" aria-hidden="true"></div>'
                          '<div class="art-gears" aria-hidden="true" data-gears-ready></div>'
                          + memory_layers(90) + '</div>\n')
            source = source.replace('<span class="count"', art_markup + '<span class="count"', 1)
        def clip_roots(match):
            selector, body = match.groups()
            if not re.search(r"\boverflow-x\s*:", body):
                body = "overflow-x:clip;" + body
            return selector + body + "}"
        source = re.sub(r'(?m)^(\s*(?:html,\s*body|html|body)\s*\{)([^{}]*)\}', clip_roots, source)
        source = re.sub(
            r'button:disabled\{[^{}]*\}(?:\s*\.go:disabled\{[^{}]*\})?'
            r'(?:\s*\.ghost:disabled\{[^{}]*\})?(?:\s*button\[aria-busy="true"\]\{[^{}]*\})?',
            'button:disabled{cursor:not-allowed}\n'
            '.go:disabled{--cta:var(--band);color:var(--soft)}\n'
            '.ghost:disabled{color:var(--soft);border-color:var(--soft)}\n'
            'button[aria-busy="true"]{opacity:.6;cursor:progress}', source)
        logo_css = re.search(r"/\* logo-strip:start \*/(.*?)/\* logo-strip:end \*/", (SRC / "site.css").read_text(), re.S)[1]
        source = re.sub(r'<script src="(?:\.\./)?assets/site.js" defer></script>', '', source)
        source = re.sub(r'<style id="logo-system">.*?</style>\s*', "", source, flags=re.S)
        source = re.sub(r'<section class="logo-strip".*?</section>\s*', "", source, flags=re.S)
        if 'font-b6bd8738ed.woff' not in source:
            logo_css = '@font-face { font-family: "Albert Sans"; font-style: normal; font-weight: 400; font-display: swap; src: url(assets/font-b6bd8738ed.woff) format("woff"); }\n' + logo_css
        source = source.replace("</head>", '<style id="logo-system">' + logo_css + '</style></head>')
        source = source.replace("</head>", '<script src="assets/site.js" defer></script></head>')
        source = re.sub(r'(?=<(?:footer|div) class="foot")', lambda _: logo_strip("en" if name.startswith(("questionnaire", "en/")) else "es"), source, count=1)
        source = re.sub(r'<style id="paragraph-system">.*?</style>(?:\s|\\n)*', "", source, flags=re.S)
        source = re.sub(r'<style id="type-system">.*?</style>\s*', "", source, flags=re.S)
        if name in STANDALONE_FORMS:
            source = html_flag(source, "data-standalone")
        if name in REQUEST_FORMS:
            source = html_flag(source, "data-request")   # the request surface's own mark, last on <html>
        source = source.replace("</head>", '<style id="type-system">\n' + type_css + '\n</style>\n</head>', 1)
        # Remove local paragraph declarations that the named set replaces.
        def clean_text_rule(match):
            selector, body = match.groups()
            body = re.sub(r"(?:font-size|font-weight|line-height|max-width|color)\s*:[^;}]+;?", "", body)
            return selector + "{" + body + "}"
        source = re.sub(r'(?m)^([ \t]*(?:p|\.q|\.note|\.hint|label))\s*\{([^{}]*)\}', clean_text_rule, source)
        source = source.replace(r"\n</head>", "</head>")
        source = source.replace("</head>", '<style id="paragraph-system">\n' + paragraph_css + '\n</style>\n</head>')
        def end_section_notes(match):
            body = match[2]
            notes = []
            def collect(note):
                notes.append(note[0])
                return ""
            body = re.sub(r'<p class="note">.*?</p>|<noscript>.*?</noscript>', collect, body, flags=re.S)
            return match[1] + body.rstrip() + "\n" + "\n".join(notes) + "\n" + match[3]
        source = re.sub(r'(<section\b[^>]*>)(.*?)(</section>)', end_section_notes, source, flags=re.S)
        if name.startswith("en/"):
            source = re.sub(r'(?<![./])assets/', '../assets/', source)
        files[path] = source

    for path, text in list(files.items()):
        if path.suffix == ".html":
            text = shared_footer(text, "en" if re.search(r'<html\b[^>]*lang="en"', text) else "es")
            text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
            text = re.sub(r"(<style\b[^>]*>)(.*?)(</style>)",
                          lambda m: m[1] + strip_comments(m[2]) + m[3], text, flags=re.S)
            text = re.sub(r"(<script\b[^>]*>)(.*?)(</script>)",
                          lambda m: m[1] + strip_comments(m[2], True) + m[3], text, flags=re.S)
            files[path] = text
    for path, text in files.items():
        if path.suffix != ".html":
            continue
        if path.name == "index.html":
            for error in check_home_html(text):
                sys.exit(f"build.py: {path.relative_to(ROOT)}: {error}; refusing")
        if path.name == "caio.html" and text.count('class="ml-prog"') != 7:
            sys.exit(f"build.py: {path.relative_to(ROOT)} needs 7 progress drawings; refusing")
        published_indexed = path.relative_to(ROOT).as_posix() in INDEXED
        if not published_indexed and not re.search(r'<meta name="robots" content="noindex(?:, nofollow)?">', text):
            sys.exit(f"build.py: {path.name} would be built without noindex; refusing")
        if published_indexed and ('name="robots"' in text or not re.search(r'<meta name="description" content="[^"]{20,}">', text)):
            sys.exit(f"build.py: {path.name} is indexed and needs its one-sentence `description:`; refusing")
        if re.search(r"\son[a-z]+\s*=", text):
            sys.exit(f"build.py: {path.name} would carry an inline on*= handler; refusing")
        if any(word in text for word in ("Auditoría", "auditamos", ">Audit<", "evidence-review-card")):
            sys.exit(f"build.py: {path.name} contains obsolete evidence copy; refusing")

    html_errors = check_html_placeholders({path: text for path, text in files.items() if path.suffix == ".html"})
    if args.check:
        html_errors += check_html_placeholders({path: path.read_text(encoding="utf-8")
                                               for path in sorted(ROOT.rglob("*.html")) if path.is_file()})
        html_errors += check_served_html()
    if html_errors:
        for error in html_errors:
            print(f"build.py: {error}", file=sys.stderr)
        return 1

    # Browser accounting measures the built files. Plain builds need no Chrome.
    if args.check and not check_pages(ROOT, built_html_paths(pages)):
        print("build.py: page-weight budget failed. Nothing was written.", file=sys.stderr)
        return 1
    if not args.check:
        print("build.py: the browser page-weight check runs in --check.")

    if args.check:
        stale = [p for p, text in files.items() if not p.exists() or
                 (p.read_bytes() if isinstance(text, bytes) else p.read_text(encoding="utf-8")) != text]
        blocks = sum(len(p["blocks"]) for p in pages if not args.page or p["name"] in args.page)
        chars, _ = measure_chars()
        print(f"build.py --check: {blocks} blocks in {sum(p.suffix == '.html' for p in files) // (len(GROUNDS) + 1)} page(s) pass the readability rules; "
              f"reading measure about {chars:.0f} characters a line; site ground: {ground}; art: {art}.")
        if stale:
            print(f"build.py --check: {len(stale)} built file(s) are out of date or missing. Run `python3 build.py`.", file=sys.stderr)
            for p in stale:
                print(f"  {p.relative_to(ROOT)}", file=sys.stderr)
            return 1
        print("build.py --check: every built page matches its content file.")
        return 0

    # write to a temporary folder first, then move: a failed build never leaves a mix of old and new pages
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".build-") as tmp:
        staged = []
        for n, (path, text) in enumerate(files.items()):
            temp = Path(tmp) / f"{n}{path.suffix}"
            if isinstance(text, bytes):
                temp.write_bytes(text)
            else:
                temp.write_text(text, encoding="utf-8")
            staged.append((temp, path))
        for temp, path in staged:
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(temp), str(path))
    if node and subprocess.run([node, "--check", str(JS_FILE)], capture_output=True).returncode:
        print("build.py: assets/site.js does not parse", file=sys.stderr)
        return 1
    print(f"build.py: wrote {len(files)} file(s); site ground: {ground}; art: {art}.")
    for path in files:
        print(f"  {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
