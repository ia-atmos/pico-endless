#!/bin/sh
# The suite. Needs the official tree (tools/official.sh fetch): the
# missions are converted from it, and none of its text is kept here.
set -e
cd "$(dirname "$0")/.."
. tools/env.sh
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

python3 tools/convert/missions.py "$ES" game/text/gen \
    "human/free worlds 0 prologue.txt" \
    "Pact Recon 0" "Pact Recon 1" "Pact Recon 2" "Pact Recon 3" 2>/dev/null

for s in tst/missions/*.script; do
    n=$(basename "$s" .script)
    # 1. played in one go
    "$ATMOS" game/text/main.atm < "$s" > "$TMP/$n.out"
    # 2. the same, leaving the game and loading it back before each
    #    take-off and each visit to the spaceport
    sed 's/^\(depart\|spaceport\)$/reload\n\1/' "$s" > "$TMP/$n.reload"
    SAVE="$TMP/$n.save" "$ATMOS" game/text/main.atm < "$TMP/$n.reload" > "$TMP/$n.out2"
    cmp "$TMP/$n.out" "$TMP/$n.out2"
    # 3. against the transcript of the last accepted run, by its sum
    sum=$(sha256sum < "$TMP/$n.out" | cut -d' ' -f1)
    if [ "$sum" != "$(cat "tst/missions/$n.sum")" ]; then
        echo "FAIL $n: transcript changed ($sum)"; exit 1
    fi
    echo "ok $n: $(grep -c '^reload' "$TMP/$n.reload") reloads, $(wc -l < "$TMP/$n.out") lines"
done
