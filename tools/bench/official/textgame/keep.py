#!/usr/bin/env python3
"""Copies the data of the official game, keeping only the missions named.

    keep.py <data dir> <out dir> <mission>...

The oracle of the text game runs the game's own mission logic over the
same missions as the port: every other mission is left out, so that it
neither offers nor draws random numbers. In the missions kept, what the
converter drops is dropped here too (`npc`: the port has no ships yet, and
their creation draws many numbers). Everything else is kept as is.
"""
import os, re, sys

def tokens(line):
    """The first tokens of a line: words, or texts in quotes or backquotes."""
    return [a or b or c for a, b, c in re.findall(r'"([^"]*)"|`([^`]*)`|([^\s"`#]+)', line.split("#")[0] if not '"' in line and not "`" in line else line)]

src, out, keep = sys.argv[1], sys.argv[2], set(sys.argv[3:])
found = set()
for root, _, files in os.walk(src):
    for name in files:
        path = os.path.join(root, name)
        dst = os.path.join(out, os.path.relpath(path, src))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not name.endswith(".txt"):
            os.symlink(os.path.abspath(path), dst)
            continue
        lines, on, kept, npc = [], True, False, False
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line[:1] not in ("\t", " ", "#", "\n", ""):
                    t = tokens(line.rstrip("\n"))
                    mission = bool(t) and t[0] == "mission" and len(t) > 1
                    on = not (mission and t[1] not in keep)
                    kept = mission and t[1] in keep
                    if kept:
                        found.add(t[1])
                # The `npc` blocks of a kept mission: one tab, then deeper.
                if kept and line.startswith("\t") and not line.startswith("\t\t"):
                    npc = tokens(line.strip()) == ["npc"]
                if on and not (kept and npc):
                    lines.append(line)
        with open(dst, "w", encoding="utf-8") as f:
            f.writelines(lines)
missing = keep - found
if missing:
    raise SystemExit("missions not found: %s" % ", ".join(sorted(missing)))
