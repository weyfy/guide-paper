#!/bin/bash
# Takes Guide off one reMarkable Paper Pro over SSH: ./uninstall.sh TARGET (an SSH alias or user@address).
# It removes the AppLoad folder xovi/exthome/appload/guidepaper (and a left-over guidepaper.new) and the
# settings folder /home/root/.config/guidepaper (the kept language and turn). Nothing else.
set -euo pipefail
cd "$(dirname "$0")"
if [ $# -ne 1 ] || [ -z "$1" ] || [ "${1#-}" != "$1" ]; then
  echo "usage: ./uninstall.sh TARGET   (TARGET: an SSH alias or user@address of the tablet)" >&2; exit 2
fi
target=$1
ssh_cmd=${GUIDEPAPER_SSH:-ssh}   # tests put a fake here
tablet() { $ssh_cmd -o BatchMode=yes "$target" "$1"; }
id=guidepaper
dir=/home/root/xovi/exthome/appload/$id

tablet "test -x /usr/bin/xochitl" || { echo "$target is not a reMarkable (no /usr/bin/xochitl). Nothing removed." >&2; exit 1; }
tablet "rm -rf $dir $dir.new /home/root/.config/$id"
tablet "test ! -e $dir && test ! -e /home/root/.config/$id" || { echo "Something of Guide is still on $target." >&2; exit 1; }
echo "Removed from $target. On the tablet: AppLoad, tap its reload button once."
