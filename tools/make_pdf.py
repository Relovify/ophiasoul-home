#!/usr/bin/env python3
"""Print a built page of the site to a PDF at the top of the site, with headless Chrome.

    python3 build.py && python3 tools/make_pdf.py                       the Spanish checklist (the default)
    python3 tools/make_pdf.py en/ai-vendor-checklist.html               the English checklist
    python3 tools/make_pdf.py lista-de-verificacion.html out.pdf         any built page, any output

The PDF is the page's own print view (assets/site.css @media print: always light, every fold open, no header
buttons, no «Descargar PDF» link), so it carries the same text as the page. Run it after every change to the page's
content file and commit the PDF with it (D-20261202-12: the AI-provider question list as a printable download).

Standard library only; needs Google Chrome.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main(argv: list[str]) -> int:
    page = argv[0] if argv else "lista-de-verificacion.html"
    default_name = {"lista-de-verificacion.html": "ophiasoul-lista-de-verificacion.pdf",
                    "ai-vendor-checklist.html": "ophiasoul-ai-vendor-checklist.pdf"}.get(Path(page).name, Path(page).stem + ".pdf")
    out = Path(argv[1]) if len(argv) > 1 else ROOT / default_name
    src = ROOT / page
    if not src.is_file():
        sys.exit(f"make_pdf.py: no built page {page}; run python3 build.py first")
    if not Path(CHROME).exists():
        sys.exit(f"make_pdf.py: Google Chrome not found at {CHROME}")
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=4000",
           f"--print-to-pdf={out}", src.as_uri()]
    run = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if run.returncode != 0 or not out.is_file() or out.stat().st_size < 10_000:
        sys.exit(f"make_pdf.py: Chrome did not write {out} (exit {run.returncode})\n{run.stderr[-800:]}")
    print(f"make_pdf.py: wrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out} ({out.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
