#!/bin/bash
# Builds Guide (AppLoad id guidepaper) for the reMarkable Paper Pro. QML only, no helper: the same folder serves
# the tablet and AppLoad's PC emulator (tools/emulate.sh).
#   ./build.sh          dist/guidepaper (manifest.json, icon.png, resources.rcc) and its copy dist/pc/guidepaper
#   ./build.sh stage    only dist/stage, the files that go into resources.rcc (tools/qml-test.sh runs there)
#   ./build.sh test     every check: tests/test_guide.py (content, statements table, public folder, no scroll
#                       area, the QML tests of tools/qmltest/ in the tools image)
# Needs Python 3 and Docker with games-paper's tools image gamespaper-tools (Qt's rcc, ImageMagick, Qt 6).
# Everything runs without network and pulls nothing.
set -euo pipefail
cd "$(dirname "$0")"
id=guidepaper
tools() {
  nice -n 19 docker run --rm --network none --pull never --cpu-shares 128 -e LANG=C.UTF-8 \
    -e PYTHONDONTWRITEBYTECODE=1 -u "$(id -u):$(id -g)" -v "$PWD:/src" -w /src gamespaper-tools "$@"
}
need_image() {
  docker image inspect gamespaper-tools >/dev/null 2>&1 ||
    { echo "the image gamespaper-tools is missing: build it in games-paper/ (games-paper/tools/Dockerfile)" >&2; exit 1; }
}

# dist/stage: the pages, the fonts, Content.js (content/ as one file), the knot drawings as PNG and the plant
# drawings as they are in content/plants/ (made by tools/plant-pictures.py).
stage() {
  need_image
  # The phone number check needs the research files beside this folder. A public copy does not hold them:
  # then the content check runs without that one part (tools/content.py, --no-research).
  local nr=; compgen -G '../docs/research-survival-guide*.md' >/dev/null || nr=--no-research
  python3 -B tools/content.py check $nr >/dev/null || { python3 -B tools/content.py check $nr >&2; exit 1; }
  rm -rf dist/stage && mkdir -p dist/stage/ui/pictures
  cp ui/*.qml ui/qmldir dist/stage/ui/ && cp -r ui/fonts dist/stage/ui/
  python3 -B tools/content.py js dist/stage/ui/Content.js
  tools python3 tools/pictures.py dist/stage/ui/pictures 1.25
  mkdir -p dist/stage/ui/plants && cp content/plants/*.png dist/stage/ui/plants/
  cp -r tools/qmltest dist/stage/qmltest
  (cd dist/stage && {
    echo '<!DOCTYPE RCC>'; echo '<RCC version="1.0">'; echo '    <qresource prefix="/">'
    find ui -type f | LC_ALL=C sort | sed 's#.*#        <file>&</file>#'
    echo '    </qresource>'; echo '</RCC>'
  } > application.qrc)
}

case "${1:-}" in
stage) stage ;;
test) exec nice -n 19 python3 -B tests/test_guide.py ;;
"")
  stage
  rm -rf "dist/$id" "dist/pc/$id" && mkdir -p "dist/$id" dist/pc
  tools rcc --binary -o "dist/$id/resources.rcc" dist/stage/application.qrc
  cp icon.png manifest.json "dist/$id/"
  cp -r "dist/$id" "dist/pc/$id"
  echo "built dist/$id: $(du -sh "dist/$id" | cut -f1)" ;;
*) echo "usage: ./build.sh [stage|test]" >&2; exit 2 ;;
esac
