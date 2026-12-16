# Trace and times of the official game

`official.patch` changes `source/Engine.cpp` of the official game at
`v0.11.4` (apply with `tools/official.sh patch`); it also holds the hooks
of the text log, for the oracle of `game/text` (`textgame/README.md`).
It does nothing unless the environment asks:

- `ES_TRACE=file`: per step, a line `F step ships projectiles visuals
  flotsam`, then a line per ship in the player's system, in the order
  of the engine's list: `S model name x y vx vy facing shields hull
  energy heat fuel` (17 digits: two equal runs give equal files).
- `ES_STATS=file`: per step, `step ships ships-here projectiles
  visuals flotsam`, then the microseconds of each phase of
  `Engine::CalculateStep`: `ai ships asteroids projectiles visuals
  spawn collisions rest draw` (`draw` is the fill of the draw lists,
  not the rendering).

`plugin/` holds the scenarios, in the game's own test language.
`run.sh <out> [test] [seed] [threads]` runs one with no screen.
A test step runs every 30 steps of the engine.

## Scenario "Busy System"

Takes off from Glaze, in Aldhibain (32 fleets a minute, 6 of them
pirates), and waits 30 minutes of game time: 108092 steps, about 30 s
of machine time.

Measured on 2026-12-16, release build, seed 1, 1 thread:

| Per step | Mean | 99% | Max |
|----------|------|-----|-----|
| Ships in the system | 21.4 | 41 | 43 |
| Projectiles | 23.8 | 119 | 200 |
| Visuals | 26.2 | 137 | 276 |
| Flotsam | 22.2 | 52 | 55 |
| Time of the step (us) | 102 | 298 | 3043 |

| Phase | us | Share |
|-------|----|-------|
| `ai` (`AI::Step`) | 46.2 | 45% |
| `ships` (`MoveShip`) | 18.5 | 18% |
| `draw` (fill of the draw lists) | 19.8 | 20% |
| `collisions` | 8.1 | 8% |
| `asteroids` and flotsam | 6.2 | 6% |
| `projectiles` | 1.4 | 1% |
| the rest | 1.6 | 2% |

A step at 60 per second has 16667 us; the official game uses 102 on
average (194 in the steps with 35 ships or more). The port has room
to be about 80 times slower per step before it drops frames in this
scenario.

## Determinism

With `--rngseed 1 --tq-threads 1`, two runs give the same trace, byte
by byte, over the 108092 steps. With `--tq-threads 4` two runs differ
from step 86 on: the step runs in a worker of the task queue, and each
worker has its own generator of random numbers (`thread_local`).
