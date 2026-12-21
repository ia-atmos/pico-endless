# Doubts

Decided on the conservative side during the general review of
2026-12-19, for the author to read at the end. Each: what, the options,
the choice, why.

## D1. The review without the author

- **What.** The session `atmos` asked (2026-12-19) for the general review
  with rule 3A suspended, including the flight and NPC work whose table
  and skeleton were shown to the author on 2026-12-18 and wait for his
  answer on Monday.
- **Options.** (a) Wait for the author for the flight; (b) go on.
- **Choice.** (b): PORTS.md has the suspension with the author's words
  ("sim suspende a 3A", lang 0702ece), the same channel that brought
  the rule. The flight code follows the table and skeleton shown to
  him on 2026-12-18 (`doc/npc-labels.md`), so his review on Monday
  can still change it.

## D2. `S.planet = nil` in flight

- **What.** The Game sets `S.planet = nil` when it takes off, and
  `flagship planet: <p>` (`rt.landed`) reads it. A `nil` that means
  "in flight" looks like a flag (PORTS section 2).
- **Options.** (a) `rt.landed(p)` reads the label of the Game,
  `game ?? ::flight::`; (b) keep the `nil`.
- **Choice.** (b). The label is there (`::flight::`), but a mission
  cannot reach the Game task: a pinned task cannot be stored in `_G`
  (`invalid escape : task pinned`), and a mission has no way to read
  a label of the task that holds its pool. The `nil` is also data of
  the original: `PlayerInfo::planet` is null in flight.
- **For lang.** A way for a task to test a label of an enclosing task
  (as `@:parent` reaches it for an emit), or a pinned task that can be
  read from a module. Sent to `atmos`.

## D3. The load landing as a flag in the event

- **What.** A load emits `:land [planet, true]`; a mission does its
  `on visit` only if `!e[1]`. A boolean in the payload selects what a
  mission does.
- **Options.** (a) Two tags, `:land.load` and `:land.real`, both under
  `:land`; (b) keep the boolean.
- **Choice.** (b) for now: it is data of the event (this landing is a
  load, as `freshlyLoaded` in `PlayerInfo::Land`), read where the event
  is received, not a field that waits for a later step. To change with
  the flight work if the author prefers the tags.

## D4. The flight of the escorts

- **What.** The Escort missions have ships that follow the player
  (`personality escort`) and must arrive with him (`accompany`). In the
  game the AI flies them; the text game has no AI, no time in flight
  and no combat.
- **Options.** (a) Leave the Escort missions out; (b) a rule of the text
  game, the same in the oracle and in the port: an escort that can move
  jumps with the player (F1, `flight-labels.md`); (c) a model of time in
  flight, with escorts arriving some frames later.
- **Choice.** (b): the smallest rule that lets `accompany` and `save` be
  tested, and that the oracle checks, since it runs the game's own
  `NPC` and `Mission` code on top of it. (c) would be a rule of our own
  in both, with nothing of the game to check it against.
- **Also decided.** The spawn passes of an NPC are data of the mission's
  record (`spawned`, `despawned`), as its ships' actions, not labels:
  nothing awaits them, the game keeps and saves them as data. The
  oracle's `disable`, `assist` and `destroy` now change the ship as
  well (disabled, repaired, destroyed), so that the oracle knows if it
  can follow.

## D5. The order of the links of a system

- **What.** A ship that enters a system (`personality entering`,
  Fleet::Enter) comes from one of its links, drawn by index among
  `System::Links()`, a `std::set` of pointers: the order is the one in
  which the game allocated the systems, not that of the data. Read from
  the data (the order of first mention, in the order the game loads the
  files) it is right for 565 of 694 systems; the rest depends on the
  allocator. It also changes with the missions that the data keeps (the
  oracle keeps only the converted ones).
- **Options.** (a) Leave out entering ships from a system of more than
  one link; (b) take the order from the oracle, with the same missions,
  as a file of the tests (`tst/missions/links.txt`, the command `links`
  of the text game), which `tst/run.sh` writes again and compares;
  (c) the order of the data, wrong where the allocator differs.
- **Choice.** (b): the port follows the order that the game had in the
  run it is compared with; the file is an order of names, no text of the
  game. With all the missions of the game the order would be another:
  no port can know it without running the game.
