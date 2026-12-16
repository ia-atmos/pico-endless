#!/bin/sh
# N rotated sprites per frame over pico, with no screen.
#   tools/bench/pico-sprites/run.sh [n] [frames]
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
. "$HERE/../../env.sh"
N=${1:-500}
FRAMES=${2:-300}
cd "$HERE"
for mode in :none :plain :rotate :reuse; do
    PICO_TESTS=1 SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
    PICO_ATM_FRAMES=$FRAMES:16 \
        "$ATMOS" --env="$PICO" main.atm "$N" "$mode" "$ES/images/ship/sparrow.png"
done
