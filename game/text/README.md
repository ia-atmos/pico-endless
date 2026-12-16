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
    set m.at = :active [...]
    <on accept>
    ::active::
    par :any {
        ::wps::                 ;; while systems are left to visit,
        par :any {              ;; a landing at the destination is a visit
            ::all::
            par :all { await :enter &[A] ; set m.at@0@0@0 = :d ; ::d:: }
                with { await :enter &[B] ; set m.at@0@0@1 = :d ; ::d:: }
        } with {
            loop { await :land &[dest] ; <on visit> }
        }
        set m.at@0 = :ret
        ::ret::                 ;; then it completes the mission
        loop { await :land &[dest] ; until <to complete> ; <on visit> }
        <on complete>
    } with {
        ::ent::                 ;; each `on enter` happens once
        par { await :enter &[C] ; <...> ; set m.at@1@0 = :d ; ::d:: }
            with { await :never }
    }
}
```

What the official game keeps in fields (`waypoints`, `visitedWaypoints`,
`didEnter`, the list that holds the mission) is here the position in the
task. A saved game is the table `S` of `main.atm`, written by
`data.dump`; each mission in it has its path:

```
missions=[[id=:m_pact_recon_0, origin=:p_zug, marks=[],
           at=:active [:wps [:all [:d, :d, true, true], true]]]]
```

The game only saves when landed, so `main.atm` itself resumes at one
point, `:play [:landed]`.

## Commands of a script

`seed N`, `land Planet`, `depart`, `jump System`, `spaceport`,
`choose N`, `state` (prints the state), `save` (writes it to `$SAVE`),
`reload` (saves, ends every task, and starts again from the file).

## What is checked, and what is not

`tst/run.sh` plays `tst/missions/*.script` twice, in one go and with a
`reload` before each take-off and each visit to the spaceport, and the
two outputs must be the same. The output is also compared, by its sum,
with the last accepted one.

Not checked yet: the same output from the official game (#21). Known
stand-ins: the random generator (#22); the order of `<waypoints>` in a
text, which the game takes from a set of pointers; when a day passes
(assumed: at each take-off and each jump).
