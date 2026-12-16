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
