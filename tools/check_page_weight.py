#!/usr/bin/env python3
"""Measure first loads in headless Google Chrome. The rule lives in page_weight.mjs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/page_weight.mjs"


def check_pages(root: Path, pages: list[Path]) -> bool:
    node = shutil.which("node")
    if not node:
        print("page-weight: Node 24 or later is required", file=sys.stderr)
        return False
    config = {"root": str(root.resolve()),
              "pages": [page.relative_to(root).as_posix() for page in pages]}
    return subprocess.run([node, str(SCRIPT)], input=json.dumps(config), text=True).returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="test both budgets through the browser in a temporary site")
    args = parser.parse_args()
    if args.self_test:
        node = shutil.which("node")
        if not node:
            print("page-weight: Node 24 or later is required", file=sys.stderr)
            return 1
        return subprocess.run([node, str(SCRIPT), "--self-test"]).returncode
    sys.path.insert(0, str(ROOT))
    import build
    return 0 if check_pages(ROOT, build.built_html_paths(build.load_pages(None))) else 1


if __name__ == "__main__":
    sys.exit(main())
