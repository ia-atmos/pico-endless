#!/bin/sh
# Fetches and builds the official game, outside this repository: its
# assets (images and sounds, hundreds of MB) are never copied here.
#
#   tools/official.sh fetch     clone $ES_TAG into $ES
#   tools/official.sh deps      install what its build needs (Ubuntu, root)
#   tools/official.sh build     release build in $ES/build/rel
#   tools/official.sh patch     add the hooks (tools/bench/official), then build
#   tools/official.sh textgame  build es-textgame, the oracle of game/text
#   tools/official.sh test      its integration tests, with no screen
set -e
. "$(dirname "$0")/env.sh"

case "$1" in
fetch)
    git clone --depth 1 --branch "$ES_TAG" \
        https://github.com/endless-sky/endless-sky "$ES"
    ;;
deps)
    apt-get install -y cmake ninja-build g++ xvfb libgl1-mesa-dri \
        libsdl2-dev libglew-dev libopenal-dev libpng-dev \
        libjpeg-turbo8-dev libmad0-dev libflac-dev libflac++-dev \
        libminizip-dev libavif-dev uuid-dev catch2
    ;;
build)
    cmake -S "$ES" -B "$ES/build/rel" -G Ninja \
        -DCMAKE_BUILD_TYPE=Release -DES_USE_VCPKG=OFF
    cmake --build "$ES/build/rel"
    ;;
patch)
    git -C "$ES" apply "$(dirname "$0")/bench/official/official.patch"
    cmake --build "$ES/build/rel"
    ;;
textgame)
    cmake -S "$ES" -B "$ES/build/rel" \
        -DES_TEXTGAME="$(cd "$(dirname "$0")" && pwd)/bench/official/textgame/textgame.cpp"
    cmake --build "$ES/build/rel" --target es-textgame
    ;;
test)
    xvfb-run -a --server-args="+extension GLX +render -noreset" \
        ctest --test-dir "$ES/build/rel" -L '^integration$' --timeout 300
    ;;
*)
    echo "usage: $0 fetch|deps|build|patch|textgame|test" >&2
    exit 2
    ;;
esac
