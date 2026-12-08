#!/bin/bash
# Puts Guide on one reMarkable Paper Pro with AppLoad over SSH: ./install.sh TARGET. TARGET is an SSH alias or
# user@address of the tablet, given each time; this file knows no address and no host name. Run ./build.sh first.
# It writes one folder, /home/root/xovi/exthome/appload/guidepaper (manifest.json, icon.png, resources.rcc):
# a new copy first, then a rename, so a half copy never shows. It restarts nothing and ends no process.
# Undo: ./uninstall.sh TARGET.
set -euo pipefail
cd "$(dirname "$0")"
if [ $# -ne 1 ] || [ -z "$1" ] || [ "${1#-}" != "$1" ]; then
  echo "usage: ./install.sh TARGET   (TARGET: an SSH alias or user@address of the tablet)" >&2; exit 2
fi
target=$1
ssh_cmd=${GUIDEPAPER_SSH:-ssh}   # tests put a fake here
tablet() { $ssh_cmd -o BatchMode=yes "$target" "$1"; }
id=guidepaper
apps=/home/root/xovi/exthome/appload
dir=$apps/$id
files="manifest.json icon.png resources.rcc"
for f in $files; do
  [ -f "dist/$id/$f" ] || { echo "run ./build.sh first (dist/$id/$f is missing)" >&2; exit 1; }
done

# 1. A Paper Pro with AppLoad? Nothing is written before this passes.
tablet "test -x /usr/bin/xochitl && test -d $apps && [ \"\$(uname -m)\" = aarch64 ]" ||
  { echo "$target is not a reMarkable Paper Pro with AppLoad (no /usr/bin/xochitl, no $apps or not aarch64). Nothing written." >&2; exit 1; }

# 2. The folder, owned by root, not writable by group or others: a new copy, then the rename.
tar --owner=0 --group=0 --numeric-owner -cf - -C dist $id |
  tablet "rm -rf $dir.new && mkdir $dir.new && tar xf - -C $dir.new && chmod -R go-w $dir.new/$id && rm -rf $dir && mv $dir.new/$id $dir && rmdir $dir.new"

# 3. The check: the three files are there with the sizes of the build.
sizes() { for f in $files; do wc -c < "$f" | tr -d ' \n'; printf ' '; done; }
want=$(cd "dist/$id" && sizes)
got=$(tablet "cd $dir && for f in $files; do wc -c < \$f | tr -d ' \\n'; printf ' '; done") || got=""
[ "$got" = "$want" ] || { echo "The copy on $target differs from dist/$id (sizes: $got, want $want)." >&2; exit 1; }
echo "Installed on $target. On the tablet: AppLoad, tap its reload button once, then Guide."
