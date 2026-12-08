# Parts from other projects

Guide's program (the pages in `ui/`, the tools in `tools/`, the scripts) is GPL-2.0-or-later (`LICENSE`).
The guide's text and drawings in `content/` are CC BY-SA 4.0 (`content/LICENSE`, credits in
`content/CREDITS.md`). The parts below keep their own licence; the licence text is beside each.

| Part | Where | Licence | Source | Changes |
|---|---|---|---|---|
| Inter 4.1 (Regular, Bold) | `ui/fonts/Inter-*.ttf` | SIL OFL 1.1, `ui/fonts/Inter-OFL.txt` | https://github.com/rsms/inter, release v4.1, `Inter-4.1.zip`, folder `extras/ttf` | none; the files are equal to the release |

## Used to build or test, not shipped

| Part | Licence | How it is used |
|---|---|---|
| AppLoad, https://github.com/asivery/rm-appload | GPL-3.0 | the PC emulator for the screenshots, built inside the tools image; never part of the app |
| Qt 6.8 (`rcc`, `qmltestrunner`) | LGPL-3.0 and others | packs the pages into `resources.rcc`; runs the QML tests |
| ImageMagick | ImageMagick licence | draws the knot pictures and the icon as PNG |
| Xvfb, xdotool | their own free licences | run the emulator for the screenshots |

The tools image (`gamespaper-tools`) is built from another folder of the repository this app comes from; a
public copy needs an image with the same tools. `tools/emulate.sh` and `tools/qml-test.sh` are changed copies
of that folder's scripts, GPL-2.0-or-later like this app.

## Why the program is GPL-2.0-or-later and the text CC BY-SA 4.0

The pages are QML and JavaScript written for this app. The text adapts CC BY-SA 4.0 sources (Wikipedia,
Wikibooks), so it must stay CC BY-SA 4.0; it is kept apart in `content/` with its own licence. The font stays
in its own files under the OFL and is not changed, so its reserved name does not apply.
