#!/bin/bash
# Runs the QML tests of tools/qmltest/ (tst_*.qml) with qmltestrunner in games-paper's tools image: offscreen,
# no network. A copy of games-paper/tools/qml-test.sh, changed: it builds dist/stage first (the pages with
# Content.js and the knot pictures) and runs the tests there, read only. Before each test file the settings
# folder of ui/Prefs.qml is empty, as at the first start.
#   tools/qml-test.sh                         all tests
#   tools/qml-test.sh tools/qmltest/tst_pages.qml
set -euo pipefail
cd "$(dirname "$0")/.."
./build.sh stage >/dev/null
if [ $# -eq 0 ]; then set -- tools/qmltest/tst_*.qml; fi
files=()
for f in "$@"; do files+=("qmltest/$(basename "$f")"); done
nice -n 19 docker run --rm --network none --pull never --cpu-shares 128 -e LANG=C.UTF-8 -e QT_QPA_PLATFORM=offscreen \
  -v "$PWD/dist/stage:/src:ro" -w /src gamespaper-tools sh -c '
  status=0
  for f in "$@"; do
    rm -rf /home/root/.config/guidepaper; mkdir -p /home/root/.config/guidepaper
    /usr/lib/qt6/bin/qmltestrunner -input "$f" || status=1
  done
  exit $status' sh "${files[@]}"
