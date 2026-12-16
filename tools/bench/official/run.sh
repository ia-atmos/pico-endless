#!/bin/sh
# Runs a scenario in the patched official game, with no screen.
#   run.sh <out> [test] [seed] [threads]
# Writes <out>.trace and <out>.stats (see README.md).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/../../env.sh"
OUT=$1; TEST=${2:-Busy System}; SEED=${3:-1}; THREADS=${4:-1}
CFG=$(mktemp -d)
trap 'rm -rf "$CFG"' EXIT
cp -r "$ES/tests/integration/config/." "$CFG"
mkdir -p "$CFG/plugins/pico-endless"
cp -r "$HERE/plugin/data" "$CFG/plugins/pico-endless/"
ES_TRACE="$OUT.trace" ES_STATS="$OUT.stats" \
xvfb-run -a --server-args="+extension GLX +render -noreset" \
	"$ES/build/rel/endless-sky" --config "$CFG" --resources "$ES" \
	--test "$TEST" --rngseed "$SEED" --tq-threads "$THREADS"
