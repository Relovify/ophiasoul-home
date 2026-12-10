#!/usr/bin/env python3
"""Offline first-load budgets. KB means 1,024 bytes. No network requests."""
from __future__ import annotations

import argparse
from dataclasses import dataclass, field
import gzip
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import unquote, urljoin, urlsplit

# One second on typical Mexican 4G (10 Mbit/s, about 1.25 MB/s) leaves
# about 0.6 s of transfer after 0.4 s of connection/server time: about 750 KB.
# A 500 KB budget keeps one third in reserve for slower networks.
PAGE_BUDGET_BYTES = 512_000
IMAGE_BUDGET_BYTES = 256_000


def largest_candidate(srcset: str, fallback: str = "") -> str:
    """Select the largest width/density descriptor, without fetching candidates."""
    candidates = []
    # A URL token can contain commas (notably a data URL). Descriptors end at a comma.
    for match in re.finditer(r"\s*(\S+)(?:\s+([^,]*))?(?:,|$)", srcset):
        url, descriptor = match.groups()
        rank = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)[wx]", (descriptor or "").strip())
        candidates.append((float(rank[1]) if rank else 1.0, url.rstrip(",")))
    return max(candidates, default=(0, fallback), key=lambda item: item[0])[1]


class PageResources(HTMLParser):
    """Collect fetches, retaining picture groups until their img sets lazy loading."""
    def __init__(self, source: str):
        super().__init__(convert_charrefs=True)
        self.references: list[tuple[str, bool, bool]] = []  # URL, stylesheet, image
        self.styles: list[str] = []
        self.base = ""
        self.in_head = False
        self.in_style = False
        self.in_template = 0
        self.picture = None
        self.feed(source)

    def add(self, url: str, stylesheet: bool = False, image: bool = False) -> None:
        if url:
            self.references.append((url, stylesheet, image))

    def handle_starttag(self, tag: str, attributes: list[tuple[str, str | None]]) -> None:
        a = {key: value or "" for key, value in attributes}
        if tag == "template":
            self.in_template += 1
        if self.in_template:
            return
        if tag == "head":
            self.in_head = True
        if tag == "base" and not self.base:
            self.base = a.get("href", "")
        if tag == "style":
            self.in_style = True
        if a.get("style"):
            self.styles.append(a["style"])
        lazy = a.get("loading", "").lower() == "lazy"
        if tag == "picture":
            self.picture = []
        elif tag == "source" and self.picture is not None:
            self.picture.append(a)
        elif tag == "img" and not lazy:
            webp = next((s for s in (self.picture or [])
                         if s.get("type", "").lower() == "image/webp"), None)
            selected = webp if webp is not None else a
            self.add(largest_candidate(selected.get("srcset", ""), selected.get("src", "")), image=True)
        elif tag == "script" and (self.in_head or not ("defer" in a or "async" in a)):
            self.add(a.get("src", ""))
        elif tag == "link":
            rel = a.get("rel", "").lower().split()
            if "stylesheet" in rel or "preload" in rel or "modulepreload" in rel:
                image = a.get("as", "").lower() == "image"
                url = largest_candidate(a.get("imagesrcset", ""), a.get("href", "")) if image else a.get("href", "")
                self.add(url, "stylesheet" in rel or a.get("as") == "style", image)
        elif tag in {"image", "use"} and not lazy:
            self.add(a.get("href", a.get("xlink:href", "")), image=tag == "image")

    def handle_startendtag(self, tag: str, attributes: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attributes)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag == "template":
            self.in_template = max(0, self.in_template - 1)
        if tag == "head":
            self.in_head = False
        if tag == "picture":
            self.picture = None
        if tag == "style":
            self.in_style = False

    def handle_data(self, data: str) -> None:
        if self.in_style and not self.in_template:
            self.styles.append(data)


def css_references(source: str) -> list[tuple[str, bool]]:
    """Count declared CSS assets, including imports, without selector exceptions.

    A supports condition tests syntax; its URLs do not request files. Data URLs
    and fragment paints are already covered by the containing text's gzip size.
    """
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    source = re.sub(r"@supports\b[^{}]*\{", "{", source, flags=re.I)
    imports = set()
    references = []
    for match in re.finditer(r"@import\s+(?:url\(\s*)?[\"']([^\"']+)[\"']", source, re.I):
        imports.add(match[1])
        references.append((match[1], True))
    for match in re.finditer(r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s)]*))\s*\)", source, re.I):
        url = next(value for value in match.groups() if value is not None)
        references.append((url, url in imports or urlsplit(url).path.lower().endswith(".css")))
    return references


@dataclass
class Measurement:
    page: str
    files: dict[str, int] = field(default_factory=dict)
    images: dict[str, int] = field(default_factory=dict)
    missing: set[str] = field(default_factory=set)
    external: set[str] = field(default_factory=set)

    @property
    def total(self) -> int:
        return sum(self.files.values())

    @property
    def failures(self) -> list[str]:
        errors = [f"missing local file: {path}" for path in sorted(self.missing)]
        if self.total > PAGE_BUDGET_BYTES:
            errors.append(f"page {self.total:,} bytes exceeds {PAGE_BUDGET_BYTES:,} bytes")
        errors.extend(f"image {path}: {size:,} bytes exceeds {IMAGE_BUDGET_BYTES:,} bytes"
                      for path, size in sorted(self.images.items()) if size > IMAGE_BUDGET_BYTES)
        return errors

    @property
    def largest(self) -> list[tuple[str, int]]:
        return sorted(self.files.items(), key=lambda item: (-item[1], item[0]))[:3]


def measure_page(root: Path, page: Path, overrides: dict[Path, str | bytes] | None = None,
                 cache: dict[Path, tuple[bytes, int]] | None = None) -> Measurement:
    """Measure disk files or the exact pending build bytes, before any writes."""
    root = root.resolve()
    page = page.resolve()
    overrides = overrides or {}
    cache = cache if cache is not None else {}
    result = Measurement(page.relative_to(root).as_posix())
    styles_seen: set[Path] = set()

    def read(path: Path) -> tuple[bytes, int] | None:
        if path not in cache:
            if path in overrides:
                value = overrides[path]
                data = value.encode("utf-8") if isinstance(value, str) else value
            elif path.is_file():
                data = path.read_bytes()
            else:
                result.missing.add(path.relative_to(root).as_posix())
                return None
            size = len(gzip.compress(data, compresslevel=9, mtime=0)) if path.suffix.lower() in {
                ".css", ".js", ".mjs", ".svg", ".html", ".htm"} else len(data)
            cache[path] = (data, size)
        return cache[path]

    def css(source: str, base: str) -> None:
        for url, stylesheet in css_references(source):
            asset(url, base, stylesheet)

    def asset(url: str, base: str, stylesheet: bool = False, image: bool = False) -> None:
        url = url.strip()
        if not url or url.startswith("#"):
            return
        parsed = urlsplit(urljoin(base, url))
        if parsed.scheme in {"http", "https"} or parsed.netloc:
            result.external.add(parsed.geturl())
            return
        if parsed.scheme:  # Embedded data has no separate transfer.
            return
        path = (root / unquote(parsed.path).lstrip("/")).resolve()
        try:
            name = path.relative_to(root).as_posix()
        except ValueError:
            result.missing.add("outside site root")
            return
        entry = read(path)
        if entry is None:
            return
        data, size = entry
        result.files[name] = size
        if image or path.suffix.lower() in {".svg", ".png", ".webp", ".jpg", ".jpeg", ".avif", ".gif", ".ico", ".bmp"}:
            result.images[name] = len(data)
        if stylesheet and path not in styles_seen:
            styles_seen.add(path)
            css(data.decode("utf-8"), "/" + name)

    entry = read(page)
    if entry is None:
        return result
    result.files[result.page] = entry[1]
    parsed_page = PageResources(entry[0].decode("utf-8"))
    base = urljoin("/" + result.page, parsed_page.base)
    for url, stylesheet, image in parsed_page.references:
        asset(url, base, stylesheet, image)
    for source in parsed_page.styles:
        css(source, base)
    return result


def measure_pages(root: Path, pages: list[Path], overrides: dict[Path, str | bytes] | None = None) -> list[Measurement]:
    cache: dict[Path, tuple[bytes, int]] = {}
    return [measure_page(root, page, overrides, cache) for page in sorted(set(pages))]


def print_report(results: list[Measurement]) -> bool:
    """Return True only when every page and first-load image meets its budget."""
    for result in results:
        largest = "; ".join(f"{path} {size / 1024:.2f} KB" for path, size in result.largest)
        print(f"{result.page} | {result.total / 1024:.2f} KB | {largest or 'no files'} | "
              f"{'FAIL' if result.failures else 'PASS'}")
    for result in results:
        for failure in result.failures:
            print(f"FAIL {result.page}: {failure}")
    for url in sorted({url for result in results for url in result.external}):
        print(f"EXTERNAL {url}")
    return all(not result.failures for result in results)


def self_test() -> int:
    # Keep fixtures under this tool's folder, outside the served-site HTML scan.
    with tempfile.TemporaryDirectory(prefix=".page-weight-", dir=Path(__file__).resolve().parent) as folder:
        root = Path(folder)
        (root / "large.png").write_bytes(b"x" * (600 * 1024))
        (root / "small.png").write_bytes(b"x" * (100 * 1024))
        (root / "fail.html").write_text('<img src="large.png">', encoding="utf-8")
        (root / "pass.html").write_text('<img src="small.png">', encoding="utf-8")
        bad, good = measure_pages(root, [root / "fail.html", root / "pass.html"])
        if not (bad.total > PAGE_BUDGET_BYTES and len(bad.failures) == 2 and not good.failures):
            print("FAIL self-test: 600 KB must fail both limits; 100 KB must pass")
            return 1
        print_report([bad, good])
        print("PASS self-test: rejected the 600 KB image and accepted the 100 KB first load")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="prove both budgets in a throwaway directory")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    import build
    return 0 if print_report(measure_pages(root, build.built_html_paths(build.load_pages(None)))) else 1


if __name__ == "__main__":
    sys.exit(main())
