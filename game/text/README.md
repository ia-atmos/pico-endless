# Missions as tasks, played as text

The first piece of the port: missions of the game, with no flight and no
screen. A script gives the commands of the player, one per line, and the
output is what the player would read.

```
tst/run.sh                              # converts, plays, compares
atmos game/text/main.atm < script       # after a conversion
```

- `tools/convert/missions.py` writes each mission of the official data
  as one Atmos task (`gen/missions.atm`, not kept in the repository: it
  holds the text of the game). A conversation is a task too, and its
  `label` and `goto` are labels and `goto` of Atmos.
- `rt.atm` is what the generated code calls: conditions, texts, effects.
- `main.atm` is the game: in flight, landing, landed, in a loop.

## The life of a mission

```
task M_x (m) {
    goto m.at                   ;; nil: a new mission
    <offer: a conversation or a dialog; declined or deferred, it ends>
    rt.accepted(m)
    <on accept>
    ::active::
    par :any {
        ::wps::                 ;; while systems are left to visit,
        par :any {              ;; a landing at the destination is a visit
            ::all::
            par :all { await :enter &[A] ; ::d:: }
                with { await :enter &[B] ; ::d:: }
        } with {
            loop { await :land &[dest] ; <on visit> }
        }
        ::ret::                 ;; then it completes the mission
        loop { await :land &[dest] ; until <to complete> ; <on visit> }
        <on complete>
    } with {
        ::ent::                 ;; each `on enter` happens once
        par { await :enter &[C] ; <...> ; ::d:: }
            with { await :never }
    }
}
```

What the official game keeps in fields (`waypoints`, `visitedWaypoints`,
`didEnter`, the list that holds the mission) is here the position in the
task. A saved game is the table `S` of `main.atm`, written by
`data.dump`; at each save, each mission takes the path of its task,
`data.path(t)`, which is where the task is from the last label that each
of its trails passed:

```
missions=[[id=:m_pact_recon_0, origin=:p_zug, marks=[],
           at=:active [:wps [:all [:d, :d, true, true], true]]]]
```

The game only saves when landed, so `main.atm` itself, saved the same way,
resumes at one of two points: on the planet, `:play [:landed [true]]`,
or in its spaceport,
`:play [:landed [:port]]`.

## Commands of a script

`seed N`, `jump System`, `land Planet` (of the current system),
`depart`, `spaceport`, `choose N` (an option of a conversation; for an
offer in a dialog, 1 accepts and 2 declines), `cond Name` (prints a
condition), `save` (writes the state to `$SAVE`), `reload` (saves, ends
every task, and starts again from the file). A game starts landed on
Zug, as `tst/missions/start.txt`, the saved game of the oracle.

## As the official game

The random numbers are the game's: mt19937_64, with the draws of
`Random::Int` and `Random::Real` (`rt.atm`, in C), drawn where the game
draws them for missions: the condition `random`, a new mission (the day
of an event, a phrase), and the check of the authorities at a landing.
`seed N` fixes the seed of the process, and each load seeds again with
it, as the game does (`--rngseed`). With `ES_DRAWS=1` each draw is
printed, as in the oracle.

After each command the place where the player is runs frames, as
`PlanetPanel::Step` and `SpaceportPanel::Step`, until a frame offers
nothing: each frame asks the available missions again, and draws again.
An offer waits for the player; the command that ends it goes on with the
frames.

## What is checked

`tst/run.sh` plays `tst/missions/*.script`, and compares the transcript
by its sum with the last accepted one. With the oracle built
(`tools/official.sh patch` and `textgame`), it also plays each script in
the official game's mission logic (`tools/bench/official/textgame`), and
the two transcripts must be equal, but for the differences listed in
`tst/missions/known.sed` (`doc/fidelity.md`). A script comes from its
`.plan`, where `until TEXT: commands` repeats the commands until the
oracle prints `TEXT`: where an offer comes depends on the seed.
