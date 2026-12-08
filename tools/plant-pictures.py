#!/usr/bin/env python3
"""Makes the plant pictures of content/plants/ from the downloaded public-domain plates.

  python3 -I tools/plant-pictures.py ORIGINALS_DIR OUT_DIR

ORIGINALS_DIR holds the plates as downloaded from Wikimedia Commons, named <key>.jpg (the keys below). Each
plate is cut to the plant (box in the plate's own pixels: left, top, right, bottom), scaled with Lanczos to fit
760 x 800 (or by the factor given, for a small cut), reduced to 256 colours (median cut, Floyd-Steinberg) and
saved as PNG without the plate's metadata. The page shows the file dot for dot. Needs Pillow; run with -I, the plates are data.
"""
import sys
from pathlib import Path
from PIL import Image

BOX = (760, 800)
# out name: (key, cut box or None for the whole plate, scale factor or None to fit BOX without enlarging)
PLANTS = {
    'nettle':         ('urtica-thome',    (40, 20, 1460, 2180), None),
    'dead-nettle':    ('lamium-lindman',  (168, 15, 495, 655), 1.25),  # plant A only; B (red dead-nettle) left out
    'bilberry':       ('vaccinium-sturm', (265, 110, 720, 500), 1.5),  # the top of branch e, with berries
    'strawberry':     ('fragaria-lindman', (305, 35, 485, 178), 3),  # sprig A (Fragaria vesca) only
    'elder':          ('sambucus-koehler', None, None),
    'chestnut':       ('castanea-koehler', None, None),
    'horse-chestnut': ('aesculus-thome',  (40, 60, 1480, 2220), None),
    'monkshood':      ('aconitum-koehler', None, None),
    'foxglove':       ('digitalis-koehler', None, None),
    'thorn-apple':    ('datura-koehler',  None, None),
    'laburnum':       ('laburnum-winkler', (60, 140, 1800, 2780), None),
    'hemlock':        ('conium-koehler',  None, None),
    'nightshade':     ('atropa-koehler',  None, None),
    'bittersweet':    ('solanum-lindman', (8, 8, 362, 565), 1.25),  # the plant and its berries; the printed name left out
}


def make(src, box, factor):
    im = Image.open(src).convert('RGB')
    if box:
        im = im.crop(box)
    w, h = im.size
    f = factor or min(1, BOX[0] / w, BOX[1] / h)
    if f != 1:
        im = im.resize((round(w * f), round(h * f)), Image.Resampling.LANCZOS)
    return im.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for name, (key, box, factor) in PLANTS.items():
        im = make(src / f'{key}.jpg', box, factor)
        im.info.clear()   # no metadata of the plate (a colour profile, a comment) goes into the PNG
        im.save(out / f'{name}.png', optimize=True)
        print(f'{name}.png {im.size[0]}x{im.size[1]} {(out / f"{name}.png").stat().st_size // 1024} KB from {key}.jpg')


if __name__ == '__main__':
    main()
