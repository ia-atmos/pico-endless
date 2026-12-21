# Ships that follow the player: transitions and labels

Written during the general review (rule 3A suspended; see `doubts.md`,
D1 and D4), for the author to read at the end. It extends
`npc-labels.md` with what the Escort missions of the Free Worlds
prologue need: ships that follow the player, NPCs that appear and
leave on conditions (`to spawn`, `to despawn`), and the objectives
`accompany` and `save`.

## What the game does, and the rule of the text game

In the game, a ship with the personality `escort` follows the player:
the AI flies it after the flagship and jumps after it (AI.cpp, the
`escort` personality; Engine::Place puts the NPCs in flight). There is
no AI in the text game, so a rule stands for it, the same in the oracle
(`textgame.cpp`, `jump`) and in the port (`rt.follow`):

**F1.** When the player jumps, each ship of an active mission whose NPC
has the personality `escort`, has spawned and not despawned
(`NPC::ShouldSpawn`), is in the system the player leaves, and can move,
goes to the new system, after the jump of the flagship and its
missions' `on enter`.

A ship can move if it is not destroyed or captured, and not disabled
(`disable`, or `derelict` and not assisted). In the oracle that is the
ship itself: `disable` disables it (`Ship::Disable`), `assist` repairs
it (`Ship::Recharge`, as boarding a friendly ship does), `destroy`
destroys it (`Ship::Destroy`), and the commands then send the event as
before. In the port it is the ship's record (`x.acts`), the rule of
`NPC::HasSucceeded` (`assist` clears `disable`, `NPC::Do`).

What F1 leaves out: the time the escorts take to arrive, a fight on the
way, pirates that plunder or wait (`plunders`, `waiting`, `staying` do
nothing with no combat), escorts that stop to help. Ships of other
personalities stay where they were placed.

## Spawning (NPC::UpdateSpawning)

Each NPC has two conditions, `to spawn` (empty: true) and `to despawn`
(empty: never). Once passed, each stays passed. The despawn is tested
only once spawned. They are tested:

- at the accept, after its counters, before its action (Mission::Do);
- after an `on enter` action of the mission (Mission::Do(ShipEvent));
- at each landing that is not a load, before the missions are checked
  (PlayerInfo::Land);
- at each take off (Engine::Place, which the oracle now does in
  `takeOff`).

An NPC not spawned, or despawned, has no ship in flight: it does not
follow, `ships` does not list it, its objectives are ignored
(HasSucceeded is true, HasFailed false). A despawned NPC is not saved
(NPC::Save): after a load it is gone, which is the same as despawned
for good.

In the port the two passes are data of the mission's record, beside the
ships: `(m.npcs[n]).spawned`, `(m.npcs[n]).despawned`, set by
`rt.spawning(m)` at the same moments. Not labels: they are not phases
of a task (nothing awaits them), they are what NPC keeps and saves, as
`x.acts` (see D4).

## Objectives

| objective | rule (NPC) | port |
|---|---|---|
| `save` | a ship destroyed: the mission fails at the next landing (HasFailed, then PlayerInfo::StepMissions) | the `::fail::` branch: `until <to fail> \|\| rt.lost(m)` |
| `accompany` | every ship not destroyed or captured is in the player's system and can move, at the landing | `rt.here(m, n, true)` in the condition of `::ret::` |
| `evade` | every such ship is elsewhere or cannot move | `rt.here(m, n, false)` (was `rt.away`) |

At the destination with a ship left behind (disabled, or in another
system), the mission does not complete and the `on visit` dialog is
shown, as before.

## Table

The rows added to `npc-labels.md`:

| from | event | to |
|---|---|---|
| an NPC, not spawned | accept, landing, take off, `on enter`: `to spawn` holds | spawned (data) |
| an NPC, spawned | same moments: `to despawn` holds | despawned (data) |
| an escort ship in the system the player leaves, can move | `:cmd.jump` (after the jump is done) | in the new system (`x.sys`) |
| `save`, a ship | `:ship [m, n, s, :destroy]` | recorded; at the next `:land`, the mission fails |

## Skeleton

The mission task does not change in shape: the fail branch gets one
more condition and the return one more test.

```
::active::
par :any {
    ::fail::
    loop {
        await :land
        until <to fail> || rt.lost(m)       ;; a `save` ship destroyed
    }
    rt.failed(m)
    ...on fail...
    :fail
} with {
    ...waypoints, NPCs with actions...
    ::ret::
    loop {
        val e = await :land &[dest]
        until <to complete> && rt.here(m, 0, true)   ;; accompany
        if !e[1] { ...on visit... }
    }
    ...
}
```

The flight of the Game (main.atm):

```
::flight::
par :any {
    loop {
        val e = await :cmd.jump
        ...date, `== system`...
        emit :enter [S.system]      ;; the missions: waypoints, on enter
        rt.follow(from, S.system)   ;; F1
    }
} with { ...land... }
```

## Also changed with the Escort missions

- An offered mission is in `S.offered` (PlayerInfo::availableMissions)
  until it is accepted; `rt.accepted` moves it to `S.missions`, first if
  it is offered once (MissionCallback, Mission::IsUnique). Only the
  accepted missions have ships in flight, follow or count.
- The landing checks the missions twice (`:land`, then `:land.again`,
  with no visit), as PlayerInfo::StepMissions does: a mission failed by
  another's action in the first pass is removed in the second.
- `fail "<mission>"` emits `:mark [:m_<mission>]` (@:global); the
  mission marked waits at `::marked::` for the next check.
- An offer with a conversation that has nothing to choose ends in the
  frame that shows it; the next offer comes in the same frame, as the
  game steps its panels until one waits (`Offer` gives whether it
  waited for a command).
