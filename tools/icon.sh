#!/bin/bash
# Draws icon.png (512x512, black on white): a frame with a thick cross, the sign of first aid.
set -euo pipefail
cd "$(dirname "$0")/.."
nice -n 19 docker run --rm --network none --pull never -u "$(id -u):$(id -g)" -v "$PWD:/src" -w /src gamespaper-tools \
  convert -size 512x512 xc:white +antialias -fill none -stroke black -strokewidth 22 \
    -draw "roundrectangle 60,60 452,452 40,40" \
    -stroke none -fill black -draw "rectangle 211,121 301,391" -draw "rectangle 121,211 391,301" \
    -type bilevel -strip -define png:exclude-chunks=date,time icon.png
