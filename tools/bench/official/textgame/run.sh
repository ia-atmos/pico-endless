#!/bin/sh
# Plays a script in the official game's mission logic (es-textgame).
#   run.sh <start save> <mission>... < script
# The missions are the ones the port converted; the data keeps only them.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/../../../env.sh"
SAVE=$1; shift
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$TMP/res" "$TMP/cfg/saves"
for f in "$ES"/*; do
    [ "$(basename "$f")" = data ] || ln -s "$f" "$TMP/res/"
done
python3 -I "$HERE/keep.py" "$ES/data" "$TMP/res/data" "$@"
cp "$ES/tests/integration/config/preferences.txt" "$TMP/cfg/"
cp "$SAVE" "$TMP/cfg/saves/Tracy Tracer.txt"
echo "$TMP/cfg/saves/Tracy Tracer.txt" > "$TMP/cfg/recent.txt"
ES_TEXT=- "$ES/build/rel/es-textgame" --config "$TMP/cfg" --resources "$TMP/res" 2>"$TMP/err" || {
    cat "$TMP/err" >&2; exit 1; }
