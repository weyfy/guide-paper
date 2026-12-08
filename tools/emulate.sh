#!/bin/bash
# Runs dist/pc/guidepaper in AppLoad's PC emulator (Xvfb in games-paper's image gamespaper-tools), full size
# 1620x2160 like the tablet, no network. The app turns its own page (Prefs.turn), so the emulator's screen
# stays upright; a shot of a turned page is saved turned back, as a reader holding the tablet on its side sees it.
#   tools/emulate.sh start [de|en] [0|90|180|270]   a first start with this language and turn (default de 0)
#   tools/emulate.sh shot NAME [DEGREES]   dist/shots/NAME.png, turned by DEGREES (e.g. -90 after a turn of 90)
#   tools/emulate.sh click X Y | log [N] | stop
# X Y are pixels of the emulator's upright screen. GUIDEPAPER_SHOTS names another folder for the shots.
set -euo pipefail
cd "$(dirname "$0")/.."
shots=${GUIDEPAPER_SHOTS:-$PWD/dist/shots}
container=${GUIDEPAPER_EMULATOR_NAME:-guidepaper-emu}
case "${1:-start}" in
start)
  test -f dist/pc/guidepaper/resources.rcc || { echo "Run ./build.sh first" >&2; exit 1; }
  lang=${2:-de}; turn=${3:-0}
  case "$lang" in de|en) ;; *) echo "language: de or en" >&2; exit 2 ;; esac
  case "$turn" in 0|90|180|270) ;; *) echo "turn: 0, 90, 180 or 270" >&2; exit 2 ;; esac
  mkdir -p "$shots"
  docker rm -f "$container" >/dev/null 2>&1 || true
  docker run -d --name "$container" --network none --pull never --cpu-shares 128 -e LANG=C.UTF-8 -e TZ=UTC \
    -e DISPLAY=:98 -e LANGUAGE_CHOICE="$lang" -e TURN="$turn" \
    -v "$PWD/dist/pc:/opt/appload/applications_root:ro" -v "$shots:/shots" -w /opt/appload \
    gamespaper-tools sh -c '
      mkdir -p /home/root/.config/guidepaper
      printf "[General]\nlang=%s\nturn=%s\n" "$LANGUAGE_CHOICE" "$TURN" > /home/root/.config/guidepaper/guide.ini
      sed -i "s#width: 1620 / 2#width: 1620#; s#height: 2160 / 2#height: 2160#" _start.qml
      rm -f /tmp/.X98-lock; Xvfb :98 -screen 0 1620x2160x24 >/dev/null 2>&1 & sleep 1; exec nice -n 19 ./appload guidepaper' >/dev/null ;;
shot)
  docker exec "$container" sh -c "import -window root /tmp/shot.png && convert /tmp/shot.png -rotate '${3:-0}' -colorspace Gray -strip /shots/$2.png && chown $(id -u):$(id -g) /shots/$2.png"
  echo "$shots/$2.png" ;;
click) docker exec "$container" xdotool mousemove "$2" "$3" click 1 ;;
log) docker logs "$container" 2>&1 | grep -v '^-\?[0-9]*$' | tail -"${2:-30}" ;;
stop) docker rm -f "$container" >/dev/null ;;
*) echo "usage: tools/emulate.sh start [de|en] [0|90|180|270] | shot NAME [DEGREES] | click X Y | log [N] | stop" >&2; exit 2 ;;
esac
