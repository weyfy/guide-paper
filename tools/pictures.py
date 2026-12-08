#!/usr/bin/env python3
"""Turns the line drawings of content/pictures/*.svg into PNG files for the app.

  tools/pictures.py OUTDIR [SCALE]

The tools image has no SVG reader, and the tablet's Qt has no SVG plugin. These drawings hold only <rect> and
<path> elements with straight segments (M and L), so this script turns each one into ImageMagick draw
commands (MVG) and lets ImageMagick paint it. Run it where `magick` is found (build.sh runs it in the tools image).
"""
import re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ATTR = re.compile(r'([a-z-]+)="([^"]*)"')


def mvg(svg, scale):
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    if not m:
        raise SystemExit('picture without viewBox')
    w, h = float(m.group(1)), float(m.group(2))
    out = [f'viewbox 0 0 {round(w * scale)} {round(h * scale)}', f'affine {scale} 0 0 {scale} 0 0']
    for tag, body in re.findall(r'<(rect|path)\s([^>]*)/>', svg):
        a = dict(ATTR.findall(body))
        if tag == 'rect':
            out.append(f'fill {a.get("fill", "#000000")}')
            out.append('stroke none')
            x, y = float(a['x']), float(a['y'])
            out.append(f'rectangle {x} {y} {x + float(a["width"])} {y + float(a["height"])}')
            continue
        if set(re.sub(r'[\d.\s-]', '', a['d'])) - {'M', 'L'}:
            raise SystemExit('a path may hold only M and L segments')
        out.append(f'fill {a.get("fill", "none")}')
        out.append(f'stroke {a.get("stroke", "none")}')
        out.append(f'stroke-width {a.get("stroke-width", "1")}')
        out.append(f'stroke-linecap {a.get("stroke-linecap", "butt")}')
        out.append(f'stroke-linejoin {a.get("stroke-linejoin", "miter")}')
        pts = re.findall(r'[ML]\s*([\d.-]+)\s+([\d.-]+)', a['d'])
        out.append('polyline ' + ' '.join(f'{x},{y}' for x, y in pts))
    return out, round(w * scale), round(h * scale)


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    outdir = Path(argv[0]); outdir.mkdir(parents=True, exist_ok=True)
    scale = float(argv[1]) if len(argv) > 1 else 1.0
    for svg in sorted((HERE / 'content' / 'pictures').glob('*.svg')):
        lines, w, h = mvg(svg.read_text(), scale)
        png = outdir / (svg.stem + '.png')
        subprocess.run(['magick', '-size', f'{w}x{h}', 'xc:white', '-draw', '\n'.join(lines),
                        '-colorspace', 'Gray', '-depth', '8', '-strip', f'PNG8:{png}'], check=True)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
