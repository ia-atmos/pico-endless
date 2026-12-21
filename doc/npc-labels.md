# The ships of a mission (`npc`): transitions and labels

PORTS.md section 0 asks for the table of transitions and the nested
skeleton before the code. A first version was shown to the author on
2026-12-18; this one was written during the general review of
2026-12-19 (rule 3A suspended), for him to read at the end. What changed
from the first version: the objectives of the ships are branches of the
mission itself, beside its waypoints, and not tasks of their own, so
that a save takes them with the path of the mission (`data.at`), as it
takes the waypoints.

There is no flight in the text game. What the player does to a ship is a
command of the script (`scan outfits <ship>`, later `board`, `disable`,
`destroy`), which the oracle passes to the game as a `ShipEvent` of the
flagship (`PlayerInfo::HandleEvent`) and the port as an event
`:ship [mission, npc, ship, action]`. Where a ship is (its system) is data
of the mission's record; for now it stays where it was placed.

## Table

One NPC block of a mission, with its ships (`NPC::Do`, `HasSucceeded`,
`HasFailed`):

| from | event | to |
|---|---|---|
| (created with the mission, at a landing where it may be offered) | the draws of `NPC::Instantiate`: the system (`near`), the fleet, the names, the places, the cargo, the crew, a dialog phrase; ships by name first, the fleets in front of them | its ships, in their system (data) |
| a ship, an action to do | `:ship [m, n, s, action]`, one of the actions of the NPC (`scan outfits`, ...) | that action done (`::n<n>s<s>a<i>::`) |
| every ship, every action done | | the NPC done (`::n<n>::`): its conversation or dialog, once |
| `evade` | (no event) | done while none of its ships is in the player's system: read at the landing, not a phase |
| `save`, a ship | `:ship [m, n, s, :destroy]` | the mission fails (later) |

The mission (the rows that change, the rest is in `game-labels.md`):

| from | event | to |
|---|---|---|
| `::active::` | `:land` at the destination, every waypoint and NPC done, every `evade` away | `::ret::` ends, `:done` |
| `::active::` | `:land` at the destination, not so | the `on visit` dialog, stays |

## Skeleton

```
::active::
par :any {
    ::fail:: ...
} with {
    ::wps::
    par :any {
        ::all::
        par :all {
            await :enter &[...]                 ;; a waypoint
            ::w0::
        } with {
            ::n0w::                             ;; a label before the level (data.at)
            par :all {                          ;; an NPC: each ship, each action
                await :ship &[m.id, 0, 0, :scan_outfits]
                ::n0s0a0::
            } with {
                ::n0s1a0w::                     ;; ships drawn: up to the most
                if 1 < #(m.npcs[0]).ships {      ;; the fleets may place; a ship
                    await :ship &[m.id, 0, 1, :destroy]   ;; not drawn passes
                }
                ::n0s1a0::
            } with ...
            ::n0::
            ...                                 ;; its conversation, its dialog
        } with ...
    } with {
        loop { await :land &[m.dest] ; ... }    ;; on visit
    }
    ::ret::
    loop {
        await :land &[m.dest]
        until ...                               ;; to complete, and every evade away
        ...                                     ;; on visit
    }
    ...                                         ;; on complete
}
```

Where the number of ships is drawn (a fleet by name, or of several
variants), the branches go up to the most ships that its fleets may place
(FW Katya 1C: two fleets "Small Republic", at most 3 each, so 6), so the
labels stay those of the code, and a save keeps them.

An NPC with `evade` and no action has no branch: its test is data
(`rt.away(m, n)`: no ship of it in `S.system` that can follow), read
where the landing is received, as `to complete` is. What the player did to
each ship is data of the ship, as the game saves it (`x.acts`, its
`shipEvents`): destroyed or captured, it no longer counts; disabled, or
derelict and not assisted, it cannot follow.

The record of the mission keeps its ships: `m.npcs = [[ships=[[name=...,
sys=...], ...]], ...]`, drawn when the mission is created (`S.avail`) and
taken by the offer. `<npc>` is the name of the first ship of the first
NPC (`NPC::Instantiate`).
