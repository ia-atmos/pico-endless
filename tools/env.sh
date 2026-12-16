# Where the tools find what the port runs over. Source it from a script
# of tools/ that has set HERE to its own directory, or set ROOT before.
# The defaults are siblings of this repository; each path may be set
# before, to point somewhere else.
: "${ROOT:=$(cd "$(dirname "$0")" && git rev-parse --show-toplevel)/..}"
: "${ATMOS:=$ROOT/ia-atmos/lang/atmos}"         # the compiler (ia-atmos/lang)
: "${PICO:=$ROOT/ia-atmos/env-pico/}"           # the environment (ia-atmos/env-pico)
: "${ES:=$ROOT/upstream/endless-sky}"           # the official game, at ES_TAG
: "${ES_TAG:=v0.11.4}"
export ATMOS PICO ES ES_TAG
