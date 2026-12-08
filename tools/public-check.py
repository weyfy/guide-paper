#!/usr/bin/env python3
"""public-check.py: guide-paper/ is public from its first commit. This check looks at every file of the folder
(dist/ left out) for a house detail and fails on the first scan that finds one.

  python3 tools/public-check.py [FOLDER]     default: the folder above tools/

The patterns are not written here: they come at run time from the repository around this folder, so this file
names no host and no person. It loads the scanner of ../bin/games-paper-export (names, host names, private
addresses, card addresses, e-mail addresses, home paths, keys and tokens, the off-limits list; PNG metadata;
the printable strings of a binary file such as a font) and adds the host names of ../bin/hosts.conf as words.
Outside that repository (a public copy) the check has nothing to compare with: it says so and exits 3.
A report names the file, the line and the kind of hit, never an off-limits name.

One exemption: a licence text known word for word (EXACT, by SHA-256) skips the host-name words only, because
plain English words in it can equal a host name. Every other scan still runs on it,
and a changed byte ends the exemption.
"""
import hashlib, importlib.machinery, importlib.util, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = re.compile(r'^(dist|\.git)(/|$)')
EXACT = {'28a9529c7d0bb4dc51f4bf5c116a3d16ef247a052f7591466768ddf563fd1cf5': 'CC BY-SA 4.0 legal code (Debian copy)'}


def house():
    """(scan, host word pattern) from the repository around guide-paper/, or None outside it."""
    export, hosts = HERE.parent.parent / 'bin/games-paper-export', HERE.parent.parent / 'bin/hosts.conf'
    if not (export.is_file() and hosts.is_file()):
        return None
    loader = importlib.machinery.SourceFileLoader('games_paper_export', str(export))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    names = sorted({l.split('|', 1)[0].strip() for l in hosts.read_text().splitlines()
                    if l.strip() and not l.lstrip().startswith('#')} - {''})
    if not names:
        sys.exit('public-check: hosts.conf holds no names; refusing a weaker check')
    return mod.scan, re.compile(r'(?i)(?<![\w-])(' + '|'.join(re.escape(n) for n in names) + r')(?![\w-])')


def check(folder, scan, hostword):
    hits = []
    for p in sorted(folder.rglob('*')):
        rel = p.relative_to(folder).as_posix()
        if SKIP.match(rel) or not p.is_file():
            continue
        data = p.read_bytes()
        hits += scan(rel, data)
        exact = hashlib.sha256(data).hexdigest() in EXACT
        if not exact and b'\0' not in data[:8000] and not data.startswith(b'\x89PNG'):
            for n, line in enumerate(data.decode('utf-8', 'replace').splitlines(), 1):
                hits += [f'{rel}:line {n}: host "{m.group(0)}"' for m in hostword.finditer(line)]
        hits += [f'{rel}: file name: host "{m.group(0)}"' for m in hostword.finditer(rel)]
    return hits


def main():
    folder = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent
    got = house()
    if got is None:
        print('public-check: ../bin/games-paper-export or ../bin/hosts.conf is missing (a public copy): nothing to check')
        return 3
    hits = check(folder, *got)
    for h in hits:
        print(h)
    print(f'public-check: {len(hits)} house detail(s) in {folder.name}/' if hits else
          f'public-check: no house detail in {folder.name}/')
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main())
