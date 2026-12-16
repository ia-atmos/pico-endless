# TODO

The plan is `.claude/plans/261216-pico-endless.md` of `ia-atmos/lang`.
Items are numbered `#N` and keep their number.

## Waiting for the author

- #1 Target: the tag `v0.11.4` (recommended), not master.
- #2 Slice: the first version is one system, in flight.
- #3 Tasks and threads: the cut, and where a thread's result joins the
  step.
- #4 Data: a converter writes the data files as Atmos data once.
- #5 Graphics: what pico lacks is asked of env-pico; shader effects are
  dropped or simplified in the first version.
- #6 License: the repository is MIT; the port derives from GPL-3+ code.
- #7 What "the same game" means for AI decisions: the same trace frame
  by frame, or the same behavior in scripted scenarios.

## Open

- #8 Run the official integration tests with no screen.
- #9 Patch the official game to print a trace (`tools/bench/official.patch`).
- #10 Check that `--rngseed N --tq-threads 1` makes two runs identical.
- #11 Measure a busy system: ships, projectiles, the split of
  `CalculateStep`.
- #12 Write the first pico request (see `doc/compiler.md`).

## Done

- #13 The official game builds at `v0.11.4` on Ubuntu 24.04
  (`tools/official.sh`).
- #14 500 rotated sprites over pico (`tools/bench/pico-sprites`).
