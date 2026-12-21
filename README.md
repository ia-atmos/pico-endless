# pico-endless

A port of [Endless Sky](https://github.com/endless-sky/endless-sky)
(C++20) to [Atmos](https://github.com/ia-atmos/lang), over the
[pico](https://github.com/ia-atmos/env-pico) environment.

**Work in progress: nothing is playable yet.**

The plan is `.claude/plans/261216-pico-endless.md` of `ia-atmos/lang`;
what is open is in [`.claude/plans/TODO.md`](.claude/plans/TODO.md).

## Layout

| Path | What it is |
|------|------------|
| `tools/env.sh` | where the tools find the compiler, pico and the official game |
| `tools/official.sh` | fetches, builds and tests the official game, outside this repository |
| `tools/bench/` | measures, each with its program |
| `doc/compiler.md` | what the port found in the compiler and in pico |

The assets of the game (images and sounds) are not in this repository:
`tools/official.sh fetch` clones the official tree at the target tag.

## Setup

The compiler, pico and the official game are expected beside this
repository (see `tools/env.sh` to point elsewhere):

```
../ia-atmos/lang/           make
../ia-atmos/env-pico/       libsdl2-dev libsdl2-image-dev libsdl2-mixer-dev
                            libsdl2-ttf-dev libsdl2-gfx-dev
../upstream/endless-sky/    tools/official.sh fetch && tools/official.sh build
```

Pinned: lang `35b026a` (main, 2026-12-21), env-pico `974fffc` (branch index, until its main merges it).
`sh tst/run.sh` is the suite; `ATMOS_FLAGS=--debug=asan sh tst/run.sh`
runs it with the address sanitizer.
