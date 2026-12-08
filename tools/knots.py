#!/usr/bin/env python3
"""Draws the five knot sketches of content/pictures/ as SVG (own drawings, CC BY-SA 4.0 like the text).

  tools/knots.py            write content/pictures/<knot>.svg
  tools/knots.py --list     print each knot's crossings (number, x, y) to set its over/under list

A rope is a smooth line through control points (Catmull-Rom), drawn as a tube: a wide black line with a narrow
white line inside. Where two parts cross, the part that lies on top is drawn again over a short length, so the
lower part shows a break. Each knot names, crossing by crossing in the order --list prints, which part is on
top: one string per rope with O (over) or U (under) for each crossing it meets from start to end.
These are sketches: the guide calls them so on the page.
"""
import math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
W, H = 600, 360
ROPE, CORE = 26, 12        # tube width, white core width (black edge = 7 px each side)
POST, POSTCORE = 56, 40


def catmull(points, steps=24):
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(steps):
            t = s / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    out.append(tuple(points[-1]))
    return out


def dense(pts, step=3.0):
    """The same line with a sample at least every `step` px, so a redrawn piece can end anywhere along it."""
    out = [pts[0]]
    for p, q in zip(pts, pts[1:]):
        n = max(1, math.ceil(math.dist(p, q) / step))
        out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(1, n + 1)]
    return out


def outline(knot):
    """The ropes, then the posts, each as a dense line of samples."""
    return [dense(catmull(c)) for c in knot['ropes']] + [dense(catmull(p, 200)) for p in knot.get('posts', [])]


def seg_cross(p, q, r, s):
    d = (q[0] - p[0]) * (s[1] - r[1]) - (q[1] - p[1]) * (s[0] - r[0])
    if abs(d) < 1e-9:
        return None
    t = ((r[0] - p[0]) * (s[1] - r[1]) - (r[1] - p[1]) * (s[0] - r[0])) / d
    u = ((r[0] - p[0]) * (q[1] - p[1]) - (r[1] - p[1]) * (q[0] - p[0])) / d
    if 0 <= t < 1 and 0 <= u < 1:
        return t, u
    return None


def crossings(lines):
    """Every crossing as (x, y, (line, index, t) of one part, (line, index, u) of the other part)."""
    segs = [(li, i) for li, l in enumerate(lines) for i in range(len(l) - 1)]
    out = []
    for n, (la, ia) in enumerate(segs):
        for lb, ib in segs[n + 1:]:
            if la == lb and abs(ia - ib) < 12:
                continue
            a, b = lines[la], lines[lb]
            tu = seg_cross(a[ia], a[ia + 1], b[ib], b[ib + 1])
            if tu is not None:
                t, u = tu
                x = a[ia][0] + t * (a[ia + 1][0] - a[ia][0])
                y = a[ia][1] + t * (a[ia + 1][1] - a[ia][1])
                out.append((x, y, (la, ia, t), (lb, ib, u)))
    return out


def tops(knot, lines, xs):
    """For each crossing, the part that lies on top. knot['over'] holds one string per rope: O (over) or U (under)
    for each crossing the rope meets, in its order from start to end. A crossing with a post counts on the rope
    only."""
    nrope = len(knot['ropes'])
    seen = {li: [] for li in range(nrope)}
    for c, (x, y, a, b) in enumerate(xs):
        for part in (a, b):
            if part[0] < nrope:
                seen[part[0]].append((part[1], part[2], c, part))
    letter = {}
    for li, marks in zip(range(nrope), knot['over']):
        enc = sorted(seen[li], key=lambda e: (e[0], e[1]))
        if len(enc) != len(marks):
            raise SystemExit(f'{knot["name"]}: rope {li} meets {len(enc)} crossings, but has {len(marks)} marks')
        for (i, t, c, part), m in zip(enc, marks):
            letter[(c, part)] = m
    out = []
    for c, (x, y, a, b) in enumerate(xs):
        la, lb = letter.get((c, a)), letter.get((c, b))
        if la and lb and la == lb:
            raise SystemExit(f'{knot["name"]}: crossing at ({x:.0f}, {y:.0f}) is {la} for both parts')
        if la:
            out.append((a, b) if la == 'O' else (b, a))
        else:
            out.append((b, a) if lb == 'O' else (a, b))
    return out


def path(pts):
    """SVG path data. A point closer than 1 px to the one before is left out: after rounding, such a tiny step
    can point backwards, and a miter join there draws a long spike."""
    keep = [pts[0]]
    for q in pts[1:]:
        if math.dist(q, keep[-1]) >= 1.0:
            keep.append(q)
    if len(keep) > 1 and keep[-1] != pts[-1]:
        keep[-1] = pts[-1]
    return 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in keep)


def longer(pts, d):
    """The line, lengthened by d px at both ends along its end directions."""
    def out(end, before):
        n = math.dist(end, before) or 1.0
        return (end[0] + (end[0] - before[0]) / n * d, end[1] + (end[1] - before[1]) / n * d)
    far = lambda i, step: next(q for q in pts[i::step] if math.dist(q, pts[i]) >= 2.0)
    return [out(pts[0], far(0, 1))] + list(pts) + [out(pts[-1], far(-1, -1))]


def tube(pts, wide=ROPE, core=CORE, fill='#ffffff', closed_ends=False):
    """A rope: black edge, white core. closed_ends: the black edge also runs across both ends (the black line is
    longer by the edge's width; a square line cap would do the same, but ImageMagick draws it with a stray line)."""
    black = longer(pts, (wide - core) / 2) if closed_ends else pts
    return (f'<path d="{path(black)}" fill="none" stroke="#000000" stroke-width="{wide}" stroke-linecap="butt" '
            f'stroke-linejoin="bevel"/>\n'
            f'<path d="{path(pts)}" fill="none" stroke="{fill}" stroke-width="{core}" stroke-linecap="butt" '
            f'stroke-linejoin="bevel"/>\n')


def piece(line, i, reach):
    """The samples of line within `reach` px (along the line) of sample i."""
    lo, hi, d = i, i + 1, 0.0
    while lo > 0 and d < reach:
        d += math.dist(line[lo], line[lo - 1]); lo -= 1
    d = 0.0
    while hi < len(line) - 1 and d < reach:
        d += math.dist(line[hi], line[hi + 1]); hi += 1
    return line[lo:hi + 1]


def draw(knot):
    nrope = len(knot['ropes'])
    lines = outline(knot)
    xs = crossings(lines)
    order = tops(knot, lines, xs)
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">\n',
           f'<!-- {knot["name"]}: own sketch for Guide Paper, CC BY-SA 4.0. Made by tools/knots.py. -->\n',
           f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>\n']

    for n in list(range(nrope, len(lines))) + list(range(nrope)):
        svg.append(tube(lines[n], POST, POSTCORE, '#a0a0a0', True) if n >= nrope else tube(lines[n], closed_ends=True))
    for top, low in order:
        # the top part again over a short length; its white core reaches a little further, so no seam shows
        reach = (POST if low[0] >= nrope else ROPE) / 2 + 10
        wide, core = (POST, POSTCORE) if top[0] >= nrope else (ROPE, CORE)
        fill = '#a0a0a0' if top[0] >= nrope else '#ffffff'
        black, white = piece(lines[top[0]], top[1], reach), piece(lines[top[0]], top[1], reach + 6)
        svg.append(f'<path d="{path(black)}" fill="none" stroke="#000000" stroke-width="{wide}" '
                   f'stroke-linecap="butt" stroke-linejoin="bevel"/>\n'
                   f'<path d="{path(white)}" fill="none" stroke="{fill}" stroke-width="{core}" '
                   f'stroke-linecap="butt" stroke-linejoin="bevel"/>\n')
    svg.append('</svg>\n')
    return ''.join(svg), xs


# Each rope: control points from its start to its end; its over string: O or U at each crossing along the rope.
# Coordinates in the 600 x 360 box.
KNOTS = [
    # Figure-eight: from the left, a loop up over the standing part, round behind the standing part, then the
    # end goes through the loop from the front and out to the right. Every crossing alternates.
    {'name': 'eight',
     'ropes': [[(20, 230), (200, 230), (330, 228), (395, 190), (390, 110), (310, 72), (245, 95), (228, 165),
                (240, 230), (238, 282), (195, 308), (142, 288), (130, 230), (150, 172), (200, 158), (262, 168),
                (290, 215), (305, 280), (350, 325), (450, 335), (580, 335)]],
     'over': ['OUOUOUOU']},
    # Reef knot: two bights hooked into each other; both short ends on the top side. Every crossing alternates.
    {'name': 'reef',
     'ropes': [[(70, 130), (220, 132), (400, 140), (465, 160), (480, 200), (465, 240), (400, 260), (220, 268),
                (20, 270)],
               [(540, 178), (400, 180), (310, 172), (210, 105), (130, 100), (95, 200), (130, 300), (210, 295),
                (310, 228), (400, 220), (580, 222)]],
     'over': ['OUOUOU', 'UOUOUO']},
    # Sheet bend: a bight of the first rope (opening to the left); the second rope comes up through it, goes
    # round behind both parts of the bight and back under itself.
    {'name': 'sheet',
     'ropes': [[(20, 140), (220, 143), (380, 150), (440, 178), (445, 205), (440, 232), (380, 258), (220, 262),
                (20, 262)],
               [(580, 205), (470, 205), (360, 205), (320, 180), (300, 140), (280, 95), (230, 75), (185, 110),
                (180, 200), (185, 300), (215, 325), (255, 305), (270, 255), (300, 195), (345, 170), (380, 168)]],
     'over': ['OUOUO', 'UOOUUOU']},
    # Round turn and two half hitches: twice round the post, then two half hitches round the standing part.
    {'name': 'hitch',
     'ropes': [[(580, 120), (250, 120), (130, 122), (90, 128), (55, 140), (48, 162), (90, 175), (128, 190),
                (132, 210), (90, 222), (52, 232), (50, 255), (90, 268), (140, 280), (200, 280), (250, 240),
                (255, 160), (265, 80), (235, 66), (220, 95), (225, 170), (245, 200), (300, 210), (330, 235),
                (375, 235), (380, 160), (390, 80), (360, 66), (345, 95), (350, 170), (370, 200), (430, 215),
                (560, 240)]],
     'posts': [[(90, -40), (90, 400)]],
     'over': ['UOUO' 'UOUO' 'UOUO' 'UOUO']},
    # Bowline: a small eye in the standing part with the end side on top; the end comes up through the eye, goes
    # round behind the standing part and back down through the eye. That leaves the fixed loop below.
    {'name': 'bowline',
     'ropes': [[(310, -2), (310, 46), (310, 182), (251, 225), (195, 182), (208, 123), (310, 114), (378, 131),
                (440, 208), (465, 298), (390, 330), (260, 330), (175, 318), (185, 268), (225, 233), (240, 168),
                (246, 119), (208, 46), (260, 26), (385, 28), (378, 67), (310, 72), (288, 116), (262, 208),
                (250, 293)]],
     'over': ['OUUOOUUOUOUOOU']},
]


def main(argv):
    for k in KNOTS:
        lines = outline(k)
        xs = crossings(lines)
        if '--list' in argv:
            print(k['name'], len(xs), 'crossings')
            for n, (x, y, a, b) in enumerate(xs):
                print(f'  {n}: ({x:.0f}, {y:.0f}) a=line {a[0]} sample {a[1]}, b=line {b[0]} sample {b[1]}')
            continue
        svg, _ = draw(k)
        (HERE / 'content' / 'pictures' / f'{k["name"]}.svg').write_text(svg)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
