# What the port found in the compiler and in pico

Each entry: what, where it was checked, and its state. Findings are
reported to the session `atmos`, which relays them; they are not worked
around here in silence.

## pico

### P1. A rotation is an effect of the layer that is drawn

Checked in `c/src/layer.c:338` (env-pico c1c0faf). To draw a sprite
rotated, the program switches to the layer of the image, sets its
effect, switches back, and draws: 4 calls per sprite. Measured in
`tools/bench/pico-sprites`: 1.5 us per sprite. State: reported.

### P2. The angle of a rotation is an integer, in degrees

`Rotation: [ angle: integer ]` (`doc/api.md`). The game turns in
65536 steps per circle (`source/Angle.cpp:33`). State: reported.

### P3. No additive blend

A texture is created with `SDL_BLENDMODE_BLEND` (`c/src/mem.c:220`), and
no operation of the API selects another mode. The game
has a blending mode per sprite, by the name of its file. State:
reported.

### P4. `:frame` is not a fixed step

A frame ends at its deadline or at a real input event (`doc/api.md`,
Reactive Mode), so `:frame` comes more often than the rate while there
is input, and at most one real event comes per frame. The game steps
once per frame, at 60 per second. State: reported.

### P5. The world is bounded, the space of the game is not

The world is a texture of a fixed size. `source` gives the zoom of a
camera, not its position in an unbounded space. State: reported.

## From the first use of `goto` (lang 33fd1a2, `game/text`)

### G1. The program keeps the path by hand, and the path repeats the nesting

Each point of progress is a `set` on the path, indexed by the position of
its block in every level above it:

```
::active::
par :any {
    ::wps::
    par :any {
        ::all::
        par :all {
            await :enter &[:s_han]
            set m.at@0@0@2 = :d         ;; branch 0 of active, 0 of wps, 2 of all
            ::d::
        } with { ... }
```

A converter writes the indexes without error. By hand, a new branch
before this one changes them all, and a wrong index is a jump to another
place, with no error. A way to ask "the path of here" would remove both
the indexes and the `set`s. Status: done, `data.path(t)` (lang 37b2f68);
the port reads the paths at each save, and writes no `set` of a path.

### G2. The path must be set before anything that others react to

```
rt.accepted(m)                  ;; emits :accepted
set m.at = :active [...]        ;; too late: who awaited :accepted saw nil
```

An `emit` runs to its end before the next statement, so who awakes reads
the old path. It was a defect here (the mission was dropped as not
accepted). The rule that follows: the `set` of the path comes first.
Status: gone with G1 (lang 37b2f68): the path is read at the save.

### G3. Who offers a mission cannot await "the offer ended"

The mission is one task, from the offer to the end, so the task that
offers them one at a time must wait for the offer alone, not for the
task. A task that could be awaited at a label (`await t :active`) would
say it. Status: with the language as it is, by the author's design
(2026-12-17): the accepted mission sets a flag in its `pub` and emits
`:offered [m]` to the owner of its pool (`@2`, since an `emit` with no
target reaches only the task itself); the offerer checks the flag after
the spawn (a mission accepted as it is spawned), or awaits the event of
its own mission or the end of the task:

```
set x.t = spawn @missions T(m)
if !x.t.pub {
    await <x.t || :offered [m]>
}
```

The event carries the mission, so two offers open at once do not wake
each other. What remains: `@2` counts levels, and the `if` reads a flag.
An `await t :label` latched by the runtime is under discussion
(`atmos-handle`). The first form, an `:offered` with no mission in a
`par :any` (5afe2da), followed an IDIOMS entry whose example the author
had not seen.

### Small ones

- `where` and `set` are keywords, so no field or parameter has these
  names; `tag` is a builtin and cannot be the name of a function. The
  messages say so (`expected <id>`, `'tag' is a builtin`).
- A name may not hide another, also the variables of two loops in a row
  inside a `val x = loop i, e in xs { ... }` (`'i' hides the
  declaration`): a search became a function.
- A table kept in `_G` cannot be pinned (`invalid escape : table pinned`):
  the state of the game is `set _G.S = ...`, with no `pin`.

### G4. An `await` as a statement needs a block where a `goto` passes

The author's rule (2026-12-16): an `await` is never in the middle of an
expression. So `if (await :choice)@0 == 2 {...}` became a `val`, and a
`goto` may not skip a `val`: each one goes in a `do { }`.

```
do {
    val c = await :choice
    if c@0 == 2 {
        return rt.declined(m)
    }
}
```

Status: the rule was sent to `atmos` for `IDIOMS.md`; the `do { }` is a
cost of `goto`, to tell the author.
