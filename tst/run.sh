#!/bin/sh
# The suite. Needs the official tree (tools/official.sh fetch): the
# missions are converted from it, and none of its text is kept here.
#
# Each tst/missions/<n>.plan is expanded into <n>.script in the oracle
# (the official game's mission logic, tools/official.sh textgame), which
# finds where the random offers come. The port plays the script, and its
# transcript must have the sum in <n>.sum; with the oracle built, the
# script is expanded again and the two transcripts are compared, after
# the known differences of known.sed. ATMOS_FLAGS=--debug=asan runs the
# port with the address sanitizer.
set -e
cd "$(dirname "$0")/.."
ROOT=$(cd .. && pwd)
. tools/env.sh
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
MS="Pact Recon 0|Pact Recon 1|Pact Recon 2|Pact Recon 3|Pact Questioning|FW Katya 1|FW Katya 1B|FW Katya Alt 2|FW Katya 2|FW Katya 2B|FW Katya 2C|FW Katya 3|FW Katya 4|FW Katya 5|FW Katya 5B|FW Katya 5C|FW Katya 6|FW Katya 6B|FW Katya 6C|FW Katya 7|FW Katya 7B|FW Katya 7C|FW Commitment|Rescue Katya 1|Rescue Katya 2|FW Recon 0|FW Recon 1|FW Recon 2|FW Recon 3|FW Recon 3B|FW Bounty 1|FW Bounty 2|FW Bounty 3|FW Escort 0|FW Escort: Escorts|FW Escort 1|FW Escort 1B|FW Escort 2|FW Escort 2B|FW Escort 3|FW Escort Second Chance|FW Katya Failed|FW License Fix|FW Katya 1C|Defend Sabik"
ORACLE=tools/bench/official/textgame

IFS='|'
[ -x "$ES/build/rel/es-textgame" ] && oracle=yes || oracle=
# The links of each system in the order of the game (doc/doubts.md, D5),
# with these missions: the oracle writes them again, the same.
export LINKS=tst/missions/links.txt
if [ "$oracle" ]; then
    echo links | sh "$ORACLE/run.sh" tst/missions/start.txt $MS | grep -v '^>' > "$TMP/links.txt"
    cmp "$TMP/links.txt" "$LINKS" || { echo "FAIL links: the oracle gives another order"; exit 1; }
fi
python3 tools/convert/missions.py "$ES" game/text/gen \
    "human/free worlds 0 prologue.txt" $MS 2>/dev/null
for p in tst/missions/*.plan; do
    n=$(basename "$p" .plan)
    s=tst/missions/$n.script
    # The saved game the plan starts from: a line `# start: <save>`, else
    # start.txt; the port has it through tools/convert/start.py.
    st=tst/missions/$(sed -n 's/^# start: //p' "$p" | head -1)
    [ "$st" = tst/missions/ ] && st=tst/missions/start.txt
    python3 tools/convert/start.py "$st" > "$TMP/$n.start"
    if [ "$oracle" ]; then
        grep -v '^#' "$p" | python3 "$ORACLE/expand.py" "$st" $MS > "$TMP/$n.script"
        cmp "$TMP/$n.script" "$s" || { echo "FAIL $n: the plan expands to another script"; exit 1; }
    fi
    START="$TMP/$n.start" SAVE="$TMP/$n.save" "$ATMOS" $ATMOS_FLAGS game/text/main.atm < "$s" > "$TMP/$n.port"
    sum=$(sha256sum < "$TMP/$n.port" | cut -d' ' -f1)
    if [ "$sum" != "$(cat "tst/missions/$n.sum")" ]; then
        echo "FAIL $n: transcript changed ($sum)"; exit 1
    fi
    how="by its sum"
    if [ "$oracle" ]; then
        "$ORACLE/run.sh" "$st" $MS < "$s" | sed -f tst/missions/known.sed > "$TMP/$n.oracle"
        diff "$TMP/$n.oracle" "$TMP/$n.port" > "$TMP/$n.diff" || {
            echo "FAIL $n: the port differs from the oracle"; head -20 "$TMP/$n.diff"; exit 1; }
        how="equal to the oracle"
    fi
    echo "ok $n: $(grep -c '^reload' "$s" || true) reloads, $(wc -l < "$TMP/$n.port") lines, $how"
done
