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

- #23 The converter, over the 45 missions of the prologue (`free worlds
  0 prologue.txt`). Done: Pact Recon 0-3, Pact Questioning (conditions
  with arithmetic, no destination, offer effects as the offer opens),
  FW Katya 1 and 1B (events that change the world, dated, from a saved
  game at 3 7 3014; `to fail`, `on decline`, passengers and cargo,
  `flagship planet`), and the Katya chain: 2 to 3 from that save, 4 to
  7C from a save on Rand with `FW Katya 3: done` (3 needs a drone
  disabled and boarded: flight and outfits). Converted, not reached by a
  test: Alt 2 (needs `assisted free worlds`); left out: 1C (invisible,
  NPCs). FW Commitment, Rescue Katya 1 and 2, from a save on Zug in
  September 3014 (`chosen sides`, which fails FW Commitment at a load;
  "capture of Kornephoros"; a conversation that ends in `launch`). Not
  converted: FW Katya Failed (invisible, non-blocking, `fail`). FW
  Recon 0, from the save on Zug, after "initial deployment 4" (source
  `near`, by the hyperspace links; `repeat`; a payment by jumps and
  passengers; accepted and reloaded, or declined). FW Recon 1 to 3B
  (ships of missions, created with the draws of the game, `ships` and
  `scan outfits` in the scripts; an NPC conversation and dialog when its
  objective is met; `evade`; a reload after the scans). FW Bounty 1 to 3,
  from saves with a combat rating (`bounty.txt`, `bounty2.txt`): ships by
  name (`ship "Model" "Name"`), a system drawn by `near`, `kill` as
  `destroy`, a dialog phrase of an NPC, `defer`, declined (no dialog).
  FW Escort 0 (offered at Glaze, `near "Sabik" 1 100`; accepted and
  reloaded, or declined after a question) and FW Escort Second Chance
  (`chance.txt`: "fw intro escort failed"; a completion conversation with
  actions inside, apologized or mistrusted). Adding them changed the draws
  of other plans (Escort 0 is minor, and draws `random`): rescue goes with
  seed 2, so that FW Commitment, minor too, is still the one offered at
  Zug; recon1 to 3 scan the ships by their new names. FW Katya Failed and
  FW License Fix, from `fix.txt` (a Katya mission failed, the license of
  a Militia Carrier: no Katya mission fails in the prologue without
  "chosen sides", which keeps Katya Failed away): `non-blocking`,
  `invisible`, a condition alone, `fail` in the offer or the accept (the
  task waits at ::failing:: for the next landing), and an offer with no
  conversation or dialog accepted in the same frame. FW Katya 1C, at
  Mainsail with 1B active: let in and declined, or fled (accepted with
  a launch, "reputation: Republic" <?= -10, a `kill` over two drawn
  fleets: a branch for each ship they may have, 6; destroyed, landed,
  reloaded, completed). Labels before the levels of the NPC branches,
  for a save in the middle (recon2 now reloads between the scans).
  Defend Sabik, after rescue (two events in an action, with the same
  days and different things to change; salaries paid each day; `credits`
  as a condition; `evade` counts the ships destroyed, disabled or
  derelict, from what the player did to each, `x.acts`): sabik, 1648
  draws equal. The Escort missions: flight of the escorts by a rule of
  both (F1, `doc/flight-labels.md`; D4, D5 in `doc/doubts.md`). FW
  Escort: Escorts and FW Escort 1 (escort1: the convoy and the militia
  follow to Wayfarer; `to spawn`, `to despawn`, `accompany`, `save`,
  entering pirates from a link in the order of the oracle, `links.txt`;
  missions offered once go first in the list; a conversation with
  nothing to choose lets the next offer come in the same frame).
  escort1-fail (a freighter destroyed: the mission fails at the landing,
  and fails Escorts in the second check of the same landing),
  escort1-behind (a freighter disabled stays behind, the visit dialog, a
  reload, assisted and brought). escort-chain: 1, 1B (`cargo settings`,
  the Falcon spawns), 2, 2B (fails Escorts at the completion), 3 (a
  derelict at the waypoint, assisted, brought back), with a reload. An
  offered mission is in `S.offered` until accepted (availableMissions),
  so `ships` and the escorts see only the accepted ones. The prologue is
  converted but for the ones not yet reached: see the list below.
  What the other 40 need, by count of missions: `npc` 39 (ships, fleets,
  objectives), `to fail` 32, `passengers` 16 (bunks: `CanAccept`, and
  the blocked message), `on decline` 16, `on fail` 12, `on abort` 11,
  `autosave` 7, `invisible` 4, `near` 3 (jumps on the map), `non-blocking`
  3, `blocked` 2, `clearance` 2 (no fine there: a draw less), `repeat`,
  `cargo`, `substitutions`; effects `fail`, reputation, `salary`,
  `outfit`. And before them: the FW missions need the campaign events
  that change the map (governments of planets and systems), which the
  world of the port does not change yet.
- #27 `<marks>` and `<waypoints>` are listed by the game in the order
  of their addresses in memory (sets of pointers); the port lists them
  in the order of the data. Known difference, `tst/missions/known.sed`.
- #28 The oracle leaves out what draws and is not missions (news,
  economy, fleets) and mission NPCs; the port must draw them too when
  it has them, in the same order.
- #24 A command the game does not expect (a `depart` with a
  conversation open) is dropped in silence: make it an error.

## Done

- #29 No `S.launch`: a conversation that ends in a launch emits
  `:launch` on its mission; the Game, landed, awaits it in the pool and
  goes to `::launching::`, where the landing missions that remain are
  offered before the take-off. Table and skeleton reviewed by the author
  (2026-12-18).
- #25 G1 to G3 of `doc/compiler.md`: `data.path` (lang 37b2f68) and the
  end of an offer by `await @t :active` (lang a18129be), both in the
  port.
- #21 The text game against the official one: `es-textgame`
  (`tools/bench/official/textgame`) plays the same scripts; the port's
  transcripts are equal to it (254 lines in one go, 178 with 6 reloads),
  but for #27.
- #22 The random generator of the game in the port: mt19937_64 and the
  draws of `Random::Int` and `Real`, where the game draws for missions;
  per-frame offers as `PlanetPanel::Step`; a load seeds again.
- #26 Missions as tasks, as text, with save and load by `goto`
  (`game/text`): the four "Pact Recon" missions of the prologue; a run
  with 22 reloads gave the same output as a run in one go (no longer a
  property: the game seeds again at each load, #22).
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
