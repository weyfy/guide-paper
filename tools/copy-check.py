#!/usr/bin/env python3
"""Finds text of the guide that equals a source page: every run of 8 words or more that a German or English text
of content/ (statements, headings, topic and chapter titles) or content/ui.json shares with a saved page.

  tools/copy-check.py PAGES_DIR [GUIDE_DIR]

GUIDE_DIR is the guide folder to check (default: the one that holds this script).
PAGES_DIR holds the source pages as plain text, one file per source: <source id>.txt (the id of
content/sources.json). The pages are not part of this folder, and this script holds no page text.
sources.json itself is left out: its titles, publishers and sections are citation data.

A run on a page of a source under a free licence (kind "copy" in sources.json: public domain, CC0, CC BY-SA,
credited in content/CREDITS.md) is named and allowed. A run on any other page (kind "check": facts only, or a
page that sources.json does not name) is a fault.

Exit 0: no fault (allowed runs are listed). Exit 1: faults, one line each. Exit 2: usage.
"""
import json, re, sys, unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
RUN = 8
WORD = re.compile(r'[0-9a-zäöüß]+')
ZERO_WIDTH = dict.fromkeys(map(ord, '\u200b\u200c\u200d\u2060\ufeff\xad'))   # and the soft hyphen


def words(text):
    # NFC: a page may write "ü" as "u" plus a combining mark; zero-width characters may sit inside a word.
    t = unicodedata.normalize('NFC', text).translate(ZERO_WIDTH).lower()
    t = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', t)        # a word cut at a line end ("Feu-\nerstätten")
    return WORD.findall(t)


def texts(root=HERE):
    """(where, lang, text) of every German and English text of the guide."""
    c = root / 'content'
    out = []
    for key, v in json.loads((c / 'ui.json').read_text()).items():
        for lang in ('de', 'en'):
            out.append((f'ui {key}', lang, v.get(lang, '')))
    for ch in json.loads((c / 'chapters.json').read_text())['chapters']:
        for lang in ('de', 'en'):
            out.append((f'chapter {ch["id"]}', lang, ch['title'].get(lang, '')))
            for h in ch.get('heads', []):
                out.append((f'chapter {ch["id"]} heading', lang, h.get(lang, '')))
    for p in sorted((c / 'topics').glob('*.json')):
        t = json.loads(p.read_text())
        for lang in ('de', 'en'):
            out.append((f'topic {t["id"]}', lang, t['title'].get(lang, '')))
        for n, i in enumerate(t['items']):
            if 'head' in i:
                for lang in ('de', 'en'):
                    out.append((f'{t["id"]} heading {n}', lang, i['head'].get(lang, '')))
            elif 'drawing' in i:
                continue  # a picture, no text (its credit line is in content/plants.json)
            else:
                for lang in ('de', 'en'):
                    out.append((i['id'], lang, i.get(lang, '')))
    return out


def runs(ws, grams):
    """Maximal runs of at least RUN words of ws whose every RUN-word window is in grams: [(start, end)]."""
    hit = [tuple(ws[k:k + RUN]) in grams for k in range(len(ws) - RUN + 1)]
    out, k = [], 0
    while k < len(hit):
        if hit[k]:
            j = k
            while j + 1 < len(hit) and hit[j + 1]:
                j += 1
            out.append((k, j + RUN))
            k = j + 1
        else:
            k += 1
    return out


def main(argv):
    if len(argv) not in (1, 2) or not all(Path(a).is_dir() for a in argv):
        print(__doc__, file=sys.stderr)
        return 2
    root = Path(argv[1]) if len(argv) == 2 else HERE
    pages = sorted(Path(argv[0]).glob('*.txt'))
    sources = {s['id']: s for s in json.loads((root / 'content/sources.json').read_text())['sources']}
    ours = [(w, lang, words(t)) for w, lang, t in texts(root)]
    faults = allowed = 0
    for page in pages:
        s = sources.get(page.stem)
        free = bool(s) and s.get('kind') == 'copy'
        label = f'{page.stem} ({s["licence"]})' if s else f'{page.stem} (not in sources.json)'
        pw = words(page.read_text(errors='replace'))
        grams = {tuple(pw[k:k + RUN]) for k in range(len(pw) - RUN + 1)}
        for where, lang, ws in ours:
            for a, b in runs(ws, grams):
                line = f'{b - a} words | {where} {lang} | {label} | {" ".join(ws[a:b])}'
                if free:
                    allowed += 1
                    print('allowed:', line)
                else:
                    faults += 1
                    print('RUN:', line)
    print(f'copy-check: {len(pages)} pages, {len(ours)} texts; {faults} runs of {RUN}+ words on facts-only pages, '
          f'{allowed} allowed (free licence)')
    return 1 if faults else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
