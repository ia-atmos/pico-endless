# Fidelity

What the port does differently from the official game (`v0.11.4`), and
how each part is compared with it.

## Missions, as text (`game/text`)

Compared with the official game's own mission logic,
`tools/bench/official/textgame`, line by line (`tst/run.sh`): the texts,
the choices, the conditions, and the random numbers, which are the same
draws of the same generator.

Known differences, applied to the oracle's transcript before the
comparison (`tst/missions/known.sed`):

- `<marks>` and `<waypoints>`: the game lists them in the order of the
  addresses of the systems in memory (a `set` of pointers), which the
  data does not tell; the port lists them in the order of the data.

Left out of both (#28): news, the economy of a day, flight. The ships of
missions are created with the draws of the game (`NPC::Instantiate`:
variant, center, names, place, cargo, crew), and then stay where they
were placed: none moves or attacks, so `evade` holds as soon as the
player leaves their system. The one exception is a rule of both, F1 of
`flight-labels.md`: an `escort` that can move jumps with the player. What
the player does to them is a command (`scan`, `board`, `assist`,
`disable`, `destroy`); in the oracle `disable`, `assist` and `destroy`
also change the ship. A ship that enters a system comes from a link in
the order of the oracle's run (`doubts.md`, D5). The missions are
checked twice at each landing, as PlayerInfo::StepMissions does; the
port goes through them in the order they were accepted, the game the
newest first (none of the tests shows the difference).

Not yet in the port (the converter fails on them): ships drawn from a named fleet with objectives
(`one`, `count`), `confusion` in a personality. `<npc>` in a mission's
text is the first ship of the last `npc`, as in the game. A location
filter of an NPC is only `near`. A command acts on a ship wherever the
flagship is, in both (the scripts go to its system first). Not in the
port yet, and not reached by the tests: `disable` adds to the combat
rating (PlayerInfo::HandleEvent, by the cost of the ship); a ship
destroyed before its objective (scan, board...) does not fail the
mission (NPC::HasFailed).

Salaries (`"salary: <government>"`, a save's `salaries income`) are
paid each day after its events (PlayerInfo::DoAccounting); the other
accounts (crew, maintenance, mortgages) are not in the port, and are 0
for the ships of the tests. `credits` as a condition reads the account.

A reputation is only the condition `reputation: <government>`: from the
government's `player reputation`, or a save's `reputation with`, changed
by the actions (`<?=`, `>?=`). In the oracle too nothing else reads it:
`land` and `spaceport` do not ask, and no ship attacks. A conversation
that ends in `die` or `explode` stops the port with an error: the
oracle does not end the game there.

Left out of the port, and not reached by the tests:

- An event changes, of the world, only what the port has: governments of
  systems, security, ports, shipyards and outfitters (as attributes), a
  required reputation. Each planet it changes draws its landscape, as
  `Planet::Load` does, also when a load applies it again. An event that
  changes anything else the port has (links, objects, planet attributes)
  fails when it happens.
- A port of a planet's own (`port`) gives it the attribute `port` only:
  the game gives `spaceport` too when it has every service.
- `to fail` is checked at a landing (`PlayerInfo::Land`), and when an
  offer is made; not at a new day, nor right after an accept.
- The space of the flagship is of its attributes in the saved game, not
  of its outfits. A mission blocked for space, with a `blocked` message,
  stops the port: the message is not shown yet.
- Derived conditions: only `flagship planet: <name>`.
- No outfits: a mission whose `on complete` takes one (FW Katya 3, the
  Surveillance Pod of a drone) never ends; one that gives or takes one
  stops the port.
- `clearance` spares the check of the authorities at the destination;
  its message, of a hail in flight, is not shown.
- `on abort`: no command aborts a mission; the action only draws, as
  the game draws for it when it creates the mission.
- `autosave`: no save of its own.
- A mission that repeats (`repeat`) is not unique: the game puts it at
  the end of the list of missions (a unique one at the front), and
  shows its `on visit` once for all the missions at that planet. The
  port keeps the missions in the order they were accepted and shows each
  visit; no test has two missions that end, or are visited, at the same
  landing.
- Distances (`near`, a payment by jumps) are along the hyperspace links
  of the data: an event that links or unlinks systems fails.
- `substitutions` are chosen when the offer opens; the game chooses them
  when it creates the mission, at the landing, before the frames.

The oracle asks the flagship at each frame, as `PlanetPanel::Step`
does: it fills the cache that `flagship planet: <name>` reads.

The oracle takes off after a conversation that ends in `launch`, `flee`
or `depart`, as `PlanetPanel::TakeOffIfReady`: the landing missions not
yet offered first. A load lands again (`PlayerInfo::Land`, freshly
loaded): the missions fail or end, with no visit, no check of the
authorities and no new missions; the port does the same.
