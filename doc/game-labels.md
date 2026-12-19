# The Game and a mission: transitions and labels

The state machines of `game/text/main.atm` and of each generated mission
(`tools/convert/missions.py`), as PORTS.md section 0 asks: the table of
transitions, then the nested skeleton. The labels are the phases; no field
says what comes next.

Status: #29 (`::launching::`) was reviewed by the author on 2026-12-18.
The rest was written during the general review of 2026-12-19 (rule 3A
suspended), for the author to read at the end.

## The Game (task `Game`)

| from | event | to |
|---|---|---|
| `::landed::` (on the planet) | `:cmd.spaceport` | `::port::` |
| `::landed::`, `::port::` | `:cmd.depart` | `::flight::` |
| `::landed::`, `::port::` | a mission emits `:launch` (its conversation ended in launch, flee or depart) | `::launching::` |
| `::launching::` | `:settle`, a landing mission to offer | an offer, then `::launching::` |
| `::launching::` | `:settle`, none | `::flight::` |
| `::flight::` | `:cmd.jump` | `::flight::` (a day, `:enter`) |
| `::flight::` | `:cmd.land` | `::landing::` |
| `::landing::` | (the fine, `:land`, new missions) | `::landed::` |

A load goes to the saved path: `[::play::, [::landed::]]` for a start
save, or under `::ashore::` once the game ran. `::ashore::` exists only
so that `data.at` can give a path while the Game is in the port
(MIGRATE 6.3).

```
::play::
loop {
    ::landed::
    watching :cmd.depart {
        ::ashore::
        par :any {
            watching :cmd.spaceport {
                await Place(:landing)       ;; the frames of the planet
            }
            ::port::
            await Place(:spaceport)         ;; the frames of the spaceport
        } with {
            await :any @missions :launch
        }
        ::launching::
        loop {
            await :settle
            ...                             ;; a landing mission that remains
            until ...                       ;; none
            await Offer(k)
        }
    }
    ::flight::
    ...                                     ;; day, "== departed"
    par :any {
        loop { await :cmd.jump ; ... }      ;; a day, :enter
    } with {
        await :cmd.land
    }
    ::landing::
    ...                                     ;; fine, emit :land, create()
}
```

An offer (`Offer`) spawns the mission into the pool and ends when the
mission reaches `::active::` (accepted) or ends (declined, deferred):
`await @t ::active::`.

## A mission (generated `M_<name>`)

| from | event | to |
|---|---|---|
| (spawned by an offer) | the answer of its conversation or dialog: accept, launch | `::active::` |
| (offer) | decline, defer, depart, flee | ends (`:decline`, `:defer`) |
| `::active::` | `:enter` of a waypoint | that waypoint done (`::w<i>::`) |
| `::active::` | `:enter` of an `on enter` system | its action (`::e<i>::`) |
| `::active::` | `:land` with `to fail` true | `::fail::` ends, `:fail` |
| `::active::`, every waypoint | `:land` at the destination, `to complete` true | `::ret::` ends, `:done` |
| `::active::` | `:land` at the destination, not done | the `on visit` dialog, stays |

```
set pub.m = m
goto m.at
...                                         ;; the offer: conversation, its end
::active::
par :any {
    ::fail::
    loop { await :land ; until ... }        ;; to fail
    ...                                     ;; on fail
} with {
    ::wps::
    par :any {
        ::all::
        par :all {
            await :enter &[...]
            ::w0::
        } with ...
    } with {
        loop { await :land &[m.dest] ; ... } ;; on visit
    }
    ::ret::
    loop { await :land &[m.dest] ; until ... ; ... }
    ...                                     ;; on complete
}
```

The record `m` (`pub.m`) is data: the mission, its origin and
destination, its marks, its substitutions, its payment, and the path a
save took (`m.at`).
