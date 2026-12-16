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

Left out of both (#28): mission NPCs, news, the economy of a day.
