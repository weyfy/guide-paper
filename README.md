# Guide (guide-paper)

A first aid and basics guide for the reMarkable Paper Pro, in German and English. It runs as an
[AppLoad](https://github.com/asivery/rm-appload) app with the id `guidepaper` and is named **Guide** on the tablet.
It is QML only: no helper, no network, no timer.

The guide does not replace a first aid course. In an emergency, call 112 first.

**Made by AI.** Claude, the AI model of Anthropic, made this guide as a coding agent in
[Claude Code](https://claude.com/claude-code): it read the sources, wrote every statement in German and English,
drew the knots and wrote the pages, the tests and this page. Other runs of Claude that had not written the text
checked each statement against its source. No doctor, first aid trainer or botanist has checked the text. The
sources and the plant drawings are other people's work; `content/CREDITS.md` and `THIRD-PARTY.md` name them. A
person set the goal and chose the topics.

![First page, upright](docs/screenshots/en-up-1-home.png)

## Pages

No page scrolls. A long topic is cut into pages with Back and Next and "Page 1 of 2".

- **First page.** The emergency numbers 112, 110 and 116117 are always in view, with the course line ("Does not
  replace a first aid course. In an emergency, call 112 first.") and the rules line ("Rules: Resuscitation
  Council UK 2025 (the European guideline), German Red Cross. Text of 2026-12."). Below them large rows: the topics Emergency numbers and The emergency call, the
  chapters First aid, Plants (the rules for wild plants, six plants to eat with their look-alikes, seven poisonous plants) and Basics, and Sources and licences. At the top:
  the language, turn and close buttons.
- **Chapter.** Its topics as large rows; each chapter fits one page.
- **Topic.** Short statements: steps, what not to do, notes, and where two authorities differ, the rule of the
  European guideline 2025 (read in the Resuscitation Council UK version) with, mostly, the other authority's line below it. The foot names the topic's sources.
  The knots topic shows a drawing for each knot.
- **Sources.** Every source with its publisher, link, section, licence and the date it was read; the licences
  of the text and the program; how the text was made, and that the European guideline's rules were read in the
  Resuscitation Council UK 2025 guidelines, not in the guideline's full text.

**Language.** The first start is German. The language button switches to English and back; the choice is kept
in `/home/root/.config/guidepaper/guide.ini` for the next start.

**On its side.** The turn button turns the app by 90 degrees; the choice is kept in the same file. Upright and
on its side, no text is under 30 px and every button is at least 80 px.

Screenshots of every page kind, DE and EN, upright and on its side: `docs/screenshots/`.

## Licences

| Folder or file | Licence | Text |
|---|---|---|
| `content/` (the guide's text, `sources.json`, the knot drawings in `content/pictures/`) | CC BY-SA 4.0 | `content/LICENSE`; credits in `content/CREDITS.md` |
| `ui/` (pages), `tools/`, `tests/`, `build.sh`, `install.sh`, `uninstall.sh`, `manifest.json`, `icon.png` | GPL-2.0-or-later | `LICENSE` |
| `ui/fonts/Inter-*.ttf` | SIL OFL 1.1 | `ui/fonts/Inter-OFL.txt` |
| `docs/screenshots/` | CC BY-SA 4.0 (they show the guide's text) | `content/LICENSE` |

Parts from other projects and the tools used to build: `THIRD-PARTY.md`.

## How the text is made

Every statement in `content/topics/*.json` is one short sentence of our own in German and English, made from one
research row that quotes its source. A number stays exactly as the source gives it. Where two authorities
differ, the European guideline 2025 is the rule and the other authority mostly follows in one line ("German Red
Cross: …"). The guideline's rules were read in the Resuscitation Council UK 2025 guidelines, not in its full
text. No sentence is copied from a source without an open licence. `content/sources.json` lists every
source with its link and licence; each statement names its source ids.

`tools/content.py check` guards the content: every statement has a known source, DE and EN carry the same
numbers, no sentence is longer than 150 characters, a line of another authority starts with its name, every
phone number is in the research it came from, every knot has its drawing, and every topic is in one chapter.
A first-aid topic whose sources put the emergency call in has `"call": true` in its file; such a topic must
have a step with 112 among its first three steps, so that the call stands on the topic's first page. A heading
that starts a second emergency in a topic, where its pages ask for the call, has `"call": true` beside its
`"head"`; the first three steps below it must then hold a step with 112.

`tools/copy-check.py PAGES_DIR` guards the licence: PAGES_DIR holds the source pages as plain text,
`<source id>.txt`. It lists every run of 8 words or more that a German or English text of `content/` shares
with a page. A run on a source under a free licence (kind `copy`) is named and allowed; a run on any other
page is a fault. The pages are not in this folder; `GUIDE_PAGES=PAGES_DIR ./build.sh test` runs the check as a
test, and the test is skipped without it.

## Build, install, undo

Everything below runs on the computer, not on the tablet. TARGET is an SSH alias or `user@address` of the
tablet, given each time. No file here names a tablet.

```sh
./build.sh                # dist/guidepaper (manifest.json, icon.png, resources.rcc); needs Docker and the tools image
./build.sh test           # all tests (see Tests)
./install.sh TARGET       # writes /home/root/xovi/exthome/appload/guidepaper on the tablet
./uninstall.sh TARGET     # removes that folder and /home/root/.config/guidepaper
```

The tools image `gamespaper-tools` comes from the Games app: clone https://github.com/weyfy/games-paper and run
`docker build -t gamespaper-tools tools` in it once. In a copy without the research files (a public copy), the
build's content check runs without the phone number check.

`install.sh` first checks that TARGET is a Paper Pro with AppLoad (`/usr/bin/xochitl`, the AppLoad folder,
aarch64) and writes nothing otherwise. It copies the three files to `guidepaper.new`, then renames that folder,
so a half copy never shows. It compares the sizes on the tablet with the build. It restarts nothing and ends
no process. After it, open AppLoad on the tablet and tap its reload button once; **Guide** then shows as a tile.

`uninstall.sh` removes the app folder, a left-over `guidepaper.new` and the settings folder, and checks they
are gone. Nothing else on the tablet is touched. Tap AppLoad's reload button once afterwards.

A reMarkable system update keeps `/home/root`, so the app stays; AppLoad (xovi) needs its own re-setup after an
update.

## Tests

`./build.sh test` runs `tests/test_guide.py`:
- the content check on `content/`, and one changed copy for each fault the check knows;
- the statements table (`../docs/guide-statements.md`, kept outside this folder) against the content, and each
  table fault on a changed copy; skipped in a public copy;
- no scroll area (Flickable, ListView, ScrollView and the like), no timer and no network in `ui/`;
- the public-folder check (`tools/public-check.py`): no house detail in this folder, and a planted one is
  found; skipped in a public copy;
- `install.sh` and `uninstall.sh` against a fake tablet (a folder and a fake ssh): what they write, what they
  refuse, what they leave alone;
- the QML tests (`tools/qml-test.sh`, `tools/qmltest/tst_pages.qml`) in the tools image: every page in both
  languages and all four turns, nothing outside the screen, no text under 30 px, no button under 80 px, each
  chapter on one page, the numbers and the two notes on the first page, the language choice kept.

`tools/emulate.sh` shows the app in AppLoad's PC emulator; `tools/shots.sh` takes the screenshots.
Docker runs with `--network none --pull never`.

## Open until a real tablet shows it

- Does the app load from AppLoad's reload and show the first page in German?
- Is every text readable at arm's length, and does a finger hit every button the first time?
- Is the language and turn choice still there after the tablet restarts?
- Does the e-ink show the knot drawings clearly?
