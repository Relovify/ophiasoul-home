#!/usr/bin/env python3
"""Check home symbol boxes and visibility in an installed browser, fully offline."""
import argparse
from html import unescape
import json
from pathlib import Path
import re
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SIZES = ((390, 844), (768, 1024), (1024, 768), (1440, 900))
# James: "Symbol should appear very fast and subtle, like a shimmer. If motion is off, it should not be seen".


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', default='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
    parser.add_argument('--record-baseline', type=Path)
    parser.add_argument('--baseline', type=Path)
    args = parser.parse_args()
    before = json.loads(args.baseline.read_text()) if args.baseline else {}
    results = {}
    failed = False
    proof = '''<script>
    addEventListener('load', async () => {
      await document.fonts.ready;
      const mark = document.querySelector('.cover-mark img.mark');
      const sheen = document.querySelector('.cover-mark .mark-sheen');
      const animations = document.getAnimations();
      animations.forEach(a => { a.pause(); a.currentTime = 0; });
      const box = sheen.getBoundingClientRect();
      const sweep = animations.find(a => a.animationName === 'hero-metal-sweep');
      const keyframes = sweep ? sweep.effect.getKeyframes() : [];
      const visibleTime = keyframes.slice(1).reduce((total, frame, i) => {
        const previous = keyframes[i];
        return total + (Number(previous.opacity) > 0 || Number(frame.opacity) > 0
          ? (frame.computedOffset - previous.computedOffset) * sweep.effect.getTiming().duration : 0);
      }, 0);
      const samples = [0, 100, 210, 280, 500, 770, 800, 1000, 1400, 2450, 4001, 5000, 6000, 6999].map(time => {
        if (sweep) sweep.currentTime = time + 600;
        const style = getComputedStyle(sheen, '::after');
        const bandWidth = parseFloat(style.width);
        const shift = style.transform === 'none' ? 0 : new DOMMatrix(style.transform).m41;
        const left = parseFloat(style.left) + shift;
        return [time, Number(style.opacity), left + bandWidth * .12, left + bandWidth * .88];
      });
      const css = getComputedStyle(sheen), still = getComputedStyle(sheen, '::after');
      const stillOpacity = still.opacity, stillTransform = still.transform;
      const bandWidth = parseFloat(still.width);
      if (sweep) sweep.currentTime = 810;
      const cover = sheen.closest('.slide.cover');
      cover.classList.add('art-paused');
      const pausedOpacity = getComputedStyle(sheen, '::after').opacity;
      const pausedFixedOpacity = getComputedStyle(mark).opacity;
      const pausedBox = sheen.getBoundingClientRect();
      const result = document.createElement('pre'); result.id = 'hero-symbol-result';
      result.textContent = JSON.stringify({viewport: [innerWidth, innerHeight],
        box: [box.x, box.y, box.width, box.height], fixedOpacity: getComputedStyle(mark).opacity,
        alt: !!mark.alt, display: css.display, mask: css.maskImage, samples,
        stillOpacity, stillTransform, pausedOpacity, pausedFixedOpacity,
        pausedBox: [pausedBox.x, pausedBox.y, pausedBox.width, pausedBox.height],
        peakOpacity: Math.max(0, ...keyframes.map(frame => Number(frame.opacity))), visibleTime,
        bandWidth, duration: sweep ? sweep.effect.getTiming().duration : null,
        reduced: matchMedia('(prefers-reduced-motion: reduce)').matches});
      document.body.append(result);
    });
    </script>'''
    with tempfile.TemporaryDirectory(dir=ROOT, prefix='.hero-symbol-') as temp:
        for language in ('', 'en/'):
            source = (ROOT / language / 'index.html').read_text()
            source = source.replace('<head>', '<head><base href="' + (ROOT / language).as_uri() + '/">'
                                    '<meta http-equiv="Content-Security-Policy" content="default-src file: data: \'unsafe-inline\'">', 1)
            path = Path(temp) / 'index.html'
            path.write_text(source.replace('</body>', proof + '</body>'))
            for reduced in ((False,) if args.record_baseline else (False, True)):
                for width, height in SIZES:
                    key = f'{language or "es/"}{width}x{height}' + (' reduced' if reduced else '')
                    command = [args.browser, '--headless', '--disable-gpu', '--no-sandbox',
                               '--disable-background-networking', '--disable-component-update', '--disable-sync',
                               '--disable-extensions', '--no-first-run', '--no-default-browser-check',
                               '--host-resolver-rules=MAP * ~NOTFOUND', '--hide-scrollbars',
                               '--force-device-scale-factor=1', '--allow-file-access-from-files',
                               '--user-data-dir=' + str(Path(temp) / 'profile'),
                               f'--window-size={width},{height}', '--virtual-time-budget=5000', '--dump-dom']
                    if reduced:
                        command.append('--force-prefers-reduced-motion=reduce')
                    try:
                        run = subprocess.run(command + [path.as_uri()], capture_output=True, text=True, timeout=30)
                        match = re.search(r'<pre id="hero-symbol-result">(.*?)</pre>', run.stdout, re.S)
                        if run.returncode or not match:
                            raise RuntimeError(f'browser exit {run.returncode}; no rendered measurement')
                        result = json.loads(unescape(match[1]))
                        results[key] = result['box']
                        assert result['viewport'] == [width, height], result
                        if not args.record_baseline:
                            assert result['fixedOpacity'] == '0' and result['alt'], result
                            assert result['display'] == 'block' and 'hero-metal-mask.png' in result['mask'], result
                            assert result['reduced'] == reduced, result
                            if args.baseline:
                                assert result['box'] == before[key.replace(' reduced', '')], result
                            assert result['pausedOpacity'] == '0' and result['pausedFixedOpacity'] == '0', result
                            assert result['pausedBox'] == result['box'], result
                            if reduced:
                                assert float(result['stillOpacity']) == 0 and result['stillTransform'] == 'none', result
                                assert all(s[1] == 0 for s in result['samples']), result
                                assert result['duration'] is None, result
                            else:
                                assert result['duration'] == 7000, result
                                assert 0 < result['peakOpacity'] <= .45, result
                                assert 0 < result['visibleTime'] < 1000, result
                                assert abs(max(s[1] for s in result['samples']) - .4) < .01, result
                                assert all(s[2] <= 0 and s[3] >= result['box'][2]
                                           for s in result['samples'] if s[0] in (210, 280)), result
                                assert all(s[1] == 0 for s in result['samples'] if s[0] >= 800), result
                                assert result['bandWidth'] >= result['box'][2] * 2.9, result
                        print('PASS', key, json.dumps(result))
                    except (RuntimeError, AssertionError, subprocess.TimeoutExpired) as error:
                        print('FAIL', key, str(error))
                        failed = True
        if args.record_baseline and not failed:
            args.record_baseline.write_text(json.dumps(results, indent=2) + '\n')
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
