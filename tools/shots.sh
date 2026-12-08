#!/bin/bash
# Takes the 44 screenshots in docs/screenshots with tools/emulate.sh: DE and EN, upright and on its side, of the
# first page, a chapter, three topics (knots has two pages), the sources page, the plants chapter, a plant to eat
# (bilberry, two pages) and a poisonous plant (monkshood). Run ./build.sh first.
# The tap points are pixels of the emulator's upright screen; on its side the app is turned by 90 degrees.
set -euo pipefail
cd "$(dirname "$0")/.."
export GUIDEPAPER_SHOTS=${GUIDEPAPER_SHOTS:-$PWD/docs/screenshots}
e=tools/emulate.sh
tap() { $e click "$1" "$2"; sleep 1.5; }
for way in up side; do
  if [ $way = up ]; then turn=0; rot=0
    firstaid="810 1164"; basics="810 1467"; sources="810 1607"; bleeding="810 706"; cpr="810 242"
    knots="810 822"; next_de="1406 2072"; next_en="1439 2072"; home="1497 88"
    plants="810 1305"; bilberry="810 656"; monkshood="810 1185"
  else turn=90; rot=-90
    firstaid="1072 1606"; basics="770 1606"; sources="630 1606"; bleeding="914 554"; cpr="1378 554"
    knots="798 554"; next_de="88 1946"; next_en="88 1979"; home="1532 2037"
    plants="921 1606"; bilberry="964 540"; monkshood="435 540"
  fi
  for lang in de en; do
    n="$lang-$way"; next=next_$lang
    $e start $lang $turn; sleep 5
    $e shot $n-1-home $rot
    tap $firstaid; $e shot $n-2-chapter $rot
    tap $bleeding; $e shot $n-3-bleeding $rot
    tap $home; tap $firstaid; tap $cpr; $e shot $n-4-cpr $rot
    tap $home; tap $basics; tap $knots; $e shot $n-5-knots-1 $rot
    tap ${!next}; $e shot $n-6-knots-2 $rot
    tap $home; tap $sources; $e shot $n-7-sources $rot
    tap $home; tap $plants; $e shot $n-8-plants $rot
    tap $bilberry; $e shot $n-9-bilberry-1 $rot
    tap ${!next}; $e shot $n-10-bilberry-2 $rot
    tap $home; tap $plants; tap $monkshood; $e shot $n-11-monkshood $rot
    $e stop
  done
done
