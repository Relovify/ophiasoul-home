#!/usr/bin/env python3
"""Measure the actual hero canvas against its rendered CSS image box, fully offline.

Use --browser with an installed Chromium executable. No browser package is needed.
Measure the mask actually drawn, at three landmarks within the source crop.
"""
import argparse
from html import unescape
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.hero_geometry import geometry

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", default="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    args = parser.parse_args()
    data = geometry()
    # Capture the real drawing calls. Leave all layout and canvas behavior intact.
    capture = """<script>
    const original = CanvasRenderingContext2D.prototype.drawImage;
    CanvasRenderingContext2D.prototype.drawImage = function(image, x, y, w, h) {
      if (image instanceof HTMLImageElement && image.src.endsWith('/hero-r71-wire.png')) {
        const transform = this.getTransform();
        this.canvas.wireProof = [x * transform.a, y * transform.d, w * transform.a, h * transform.d];
      } else if (image.wireProof) {
        if (this.canvas.matches('canvas.hero-rays')) {
          const p = image.wireProof;
          window.heroWire = [x + p[0] / image.width * w, y + p[1] / image.height * h,
            p[2] / image.width * w, p[3] / image.height * h];
        } else this.canvas.wireProof = image.wireProof;
      }
      return original.apply(this, arguments);
    };
    </script>"""
    proof = """<script>
    async function proof() {
      await document.fonts.ready;
      const cv = document.querySelector('canvas.hero-rays');
      if (!cv.hasAttribute('data-ready') || !window.heroWire) { setTimeout(proof, 50); return; }
      const data = GEOMETRY;
      const art = document.querySelector('.art-r71');
      const box = art.getBoundingClientRect(), canvas = cv.getBoundingClientRect();
      const css = getComputedStyle(art, '::before');
      if (css.backgroundSize !== 'contain' || css.backgroundPosition !== '100% 0%') throw Error('Unexpected background transform');
      const imageScale = Math.min(box.width / data.image[0], box.height / data.image[1]);
      const imageWidth = data.image[0] * imageScale, imageHeight = data.image[1] * imageScale;
      const imageLeft = box.right - imageWidth;
      const landmarks = [
        { name: 'cross hub centre', xy: data.mechanism_nodes.find(n => n.names.includes('r38 r16 cross hub disc')).xy },
        { name: 'spoked gear hub', xy: data.mechanism_nodes.find(n => n.names.includes('r38 r17 lower right wheel raised boss (spoked gear hub)')).xy },
        { name: 'lower orbit dot', xy: data.orbit_nodes.find(n => n.name === 'Orbit dot 2').xy },
      ];
      const wire = window.heroWire;
      const points = landmarks.map(dot => {
        const computed = [canvas.left + wire[0] + (dot.xy[0] - data.crop[0]) / (data.crop[2] - data.crop[0]) * wire[2],
          canvas.top + wire[1] + (dot.xy[1] - data.crop[1]) / (data.crop[3] - data.crop[1]) * wire[3]];
        const measured = [imageLeft + (dot.xy[0] - data.crop[0]) / (data.crop[2] - data.crop[0]) * imageWidth,
          box.top + (dot.xy[1] - data.crop[1]) / (data.crop[3] - data.crop[1]) * imageHeight];
        return { name: dot.name, computed, measured, error: Math.hypot(computed[0] - measured[0], computed[1] - measured[1]),
          clipped: measured[0] > box.right || measured[0] < box.left || measured[1] > box.bottom || measured[1] < box.top };
      });
      const result = document.createElement('pre'); result.id = 'hero-transform-result';
      result.textContent = JSON.stringify({ viewport: [innerWidth, innerHeight], box: [box.x, box.y, box.width, box.height], wire, points });
      document.body.append(result);
    }
    addEventListener('load', proof);
    </script>""".replace("GEOMETRY", json.dumps(data))
    page = (ROOT / "index.html").read_text()
    page = page.replace("<head>", "<head><meta http-equiv=\"Content-Security-Policy\" content=\"default-src file: data: 'unsafe-inline'\">" + capture, 1)
    page = page.replace("</head>", '<style>* { animation: none !important; transition: none !important; }</style></head>')
    page = page.replace("</body>", proof + "</body>")
    failed = False
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".hero-proof-") as temp:
        path = Path(temp) / "index.html"
        # Keep the original relative asset paths valid from the temporary subdirectory.
        path.write_text(page.replace("<head>", '<head><base href="' + ROOT.as_uri() + '/">', 1))
        for width, height in ((1440, 900), (390, 844)):
            command = [args.browser, "--headless", "--disable-gpu", "--no-sandbox", "--disable-background-networking",
                       "--disable-component-update", "--disable-sync", "--disable-extensions", "--no-first-run",
                       "--no-default-browser-check", "--host-resolver-rules=MAP * ~NOTFOUND", "--hide-scrollbars",
                       "--force-device-scale-factor=1", "--allow-file-access-from-files",
                       "--user-data-dir=" + str(Path(temp) / "profile"), "--window-size=" + str(width) + "," + str(height),
                       "--virtual-time-budget=5000", "--dump-dom", path.as_uri()]
            result = subprocess.run(command, capture_output=True, text=True, timeout=30)
            match = re.search(r'<pre id="hero-transform-result">(.*?)</pre>', result.stdout, re.S)
            if result.returncode or not match:
                print(f"FAIL {width}x{height}: browser exit {result.returncode}; no rendered measurement")
                failed = True
                continue
            measured = json.loads(unescape(match[1]))
            print(json.dumps(measured, indent=2))
            if measured["viewport"] != [width, height] or any(p["error"] > 3 for p in measured["points"]):
                failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
