# TODO

The plan is `.claude/plans/261216-pico-endless.md` of `ia-atmos/lang`.
Items are numbered `#N` and keep their number.
Above it sits the general plan for ports, `.claude/plans/PORTS.md` of
`ia-atmos/lang` (534d7e34): state variables must go; the milestones
M0 to M6; the documents of `doc/`.

## Waiting for the author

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

- #21 The text game against the official one: the same script, the same
  texts and conditions. Needs a text log in the official game (its
  dialogs, conversations, conditions) and scripted choices.
- #22 The random generator of the game (mt19937_64 and the libstdc++
  distributions), drawn in the same order; today a stand-in.
- #23 The converter knows the fields of "Pact Recon 0" to "3" only. To
  add, in the order the prologue needs them: named conversations, `npc`
  with objectives, `stopover`, `deadline`, `to fail`, `on fail`,
  `passengers` and `cargo`, jobs. It refuses what it does not know.
- #24 A command the game does not expect (a `depart` with a
  conversation open) is dropped in silence: make it an error.
- #25 To report to the author, from the first use of `goto`
  (`doc/compiler.md`, G1 to G3).
- #19 From PORTS.md, not done: `tools/compare.sh` (first step that
  differs), `doc/state.md`, `doc/fidelity.md`, `doc/bench.md`,
  `doc/loc.md`, the pins of lang and env-pico.
- #20 M0 (the oracle) is done but for trace events (#15); M1 waits
  for #2 and #4.
- #17 The pico request (#12) waits for the author's go to be sent to
  env-pico; `atmos` gets only milestones.
- #18 Loading: a thread may run the program's own C (not pico), so a
  mask can be computed in a thread from pixels moved in; the default
  stays masks computed offline by the converter (#4).
- #15 Trace of events (ship destroyed, disabled, jump, land) and of
  projectiles, when the port has them to compare.
- #16 The same measures in a battle (the busy system is traffic with
  some pirates: 43 ships at most).

## Done

- #26 Missions as tasks, as text, with save and load by `goto`
  (`game/text`): the four "Pact Recon" missions of the prologue; a run
  with 22 reloads gives the same output as a run in one go.
- #1 Target: the tag `v0.11.4` (author, 2026-12-16).
- #8 The official integration tests pass with no screen: 45 of 45 one
  at a time; 3 fail at random when run 3 at a time.
- #9 The official game prints a trace and its times
  (`tools/bench/official`).
- #10 `--rngseed 1 --tq-threads 1` gives the same trace twice over
  108000 steps; 4 threads do not.
- #11 A busy system measured (`tools/bench/official/README.md`).
- #12 The first pico request sent: rotated draw in one call, additive
  blend, a fixed step, space with no bounds (`doc/compiler.md`).
- #13 The official game builds at `v0.11.4` on Ubuntu 24.04
  (`tools/official.sh`).
- #14 500 rotated sprites over pico (`tools/bench/pico-sprites`).
