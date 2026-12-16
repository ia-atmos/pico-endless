# N rotated sprites per frame over pico

```
tools/bench/pico-sprites/run.sh [n] [frames]
```

CPU time inside the `:draw` reaction, with no screen (the software
renderer of SDL, which queues the draws: the rasterization is not in
these numbers). Measured on 2026-12-16, lang 4e801f5, env-pico c1c0faf,
a sprite of 70x80:

| Mode | Calls per sprite | us/sprite (n=500) | us/frame (n=500) | us/frame (n=2000) |
|------|------------------|-------------------|------------------|-------------------|
| `:none`   | none                                     | 0.03 |  16 |   56 |
| `:plain`  | `draw.layer`                             | 0.31 | 155 |  594 |
| `:rotate` | `set.layer`, `set.effect [..]`, `set.layer`, `draw.layer` | 1.48 | 738 | 2707 |
| `:reuse`  | the same, with the effect table reused   | 1.17 | 584 | 2319 |

A frame at 60 per second has 16667 us: 500 rotated sprites take 4% of
it in calls. The cost of the calls is not what limits the port.

Not measured here (no GPU): each rotated sprite switches the render
target twice, which ends a batch of SDL.
