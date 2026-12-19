# The oracle of game/text

`es-textgame` runs the mission logic of the official game, with no
flight and no screen, driven by the same scripts as `game/text`, and
prints what the player reads in the same format.

```
tools/official.sh patch        # the hooks of official.patch
tools/official.sh textgame     # builds $ES/build/rel/es-textgame
run.sh <start save> <mission>... < script
expand.py <start save> <mission>... < plan > script
```

- `official.patch` adds `source/TextLog.h` and its hooks: the text of
  conversations, dialogs, offers, logs, credits, accepted and completed
  missions; with `ES_DRAWS` set, each random number drawn
  (`Random.cpp`). The game behaves the same without `ES_TEXT`.
- `textgame.cpp` calls, for each command, what the game calls for it,
  in the same order (the place in the official code is given at each
  one). The planet and its spaceport are one panel, `Place`, whose
  `Step` is the part for missions of `PlanetPanel::Step` and
  `SpaceportPanel::Step`. After each command, frames run until one
  offers nothing; dialogs that only inform are closed, and a
  conversation that has ended is left, as a player who reads and goes
  on would do.
- `keep.py` copies the data, with only the missions named: no other
  mission offers or draws. The missions kept are whole, with their ships
  (`npc`).
- `run.sh` makes a config and a resources dir in a temporary folder
  (the data filtered, the rest linked), and runs the driver.
- `expand.py` writes a script from a plan, where `until TEXT: commands`
  repeats the commands until the game prints `TEXT`.

Not in the oracle, and so not in the port: what is not missions, which
also draws in the game: news in the spaceport, the economy of a day,
fleets in flight. The ships of missions are created (and draw) as the
game creates them; what the player does to one is a command
(`scan outfits <name>`, `scan cargo`, `board`, `assist`, `disable`,
`destroy`), passed to the game as a `ShipEvent` of the flagship;
`ships` lists them (name, model, system).
