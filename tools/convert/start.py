#!/usr/bin/env python3
"""A saved game of the official game, as the port starts from it.

    start.py <save.txt> > start.atm

What the port has of a save (PlayerInfo::Load): the pilot, the date, where
the player is, the credits, the conditions, the events to come, and the
names of the events that happened (`changes`). The game is landed: a save
is only made there. A day is a count of days (Date::DaysSinceEpoch, as
Python's ordinal: the same calendar).
"""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esdata import read, key

def day(t):
    return datetime.date(int(t[3]), int(t[2]), int(t[1])).toordinal()

def s(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'

S = dict(first=None, last=None, ship=None, day=None, credits=0, planet=None, system=None)
cond, events, changes = [], [], []
for n in read(sys.argv[1]):
    t = n.toks
    if t[0] == "pilot":
        S["first"], S["last"] = t[1], t[2]
    elif t[0] == "date":
        S["day"] = day(["date"] + t[1:])
    elif t[0] == "system":
        S["system"] = ":s_" + key(t[1])
    elif t[0] == "planet":
        S["planet"] = ":p_" + key(t[1])
    elif t[0] == "ship" and S["ship"] is None:
        # The flagship, the first ship: its name, and the space of its
        # attributes (outfits that add space are not counted).
        S["ship"] = next(k.toks[1] for k in n.kids if k.toks[0] == "name")
        attrs = {a.toks[0]: a.toks[1] for k in n.kids if k.toks[0] == "attributes"
                 for a in k.kids if len(a.toks) == 2}
        crew = next((k.toks[1] for k in n.kids if k.toks[0] == "crew"), "0")
        flag = "[bunks=%s, crew=%s, required=%s, cargo=%s]" % (
            attrs.get("bunks", 0), crew, attrs.get("required crew", 0), attrs.get("cargo space", 0))
    elif t[0] == "account":
        S["credits"] = int(next(k.toks[1] for k in n.kids if k.toks[0] == "credits"))
        # The salaries received, the conditions "salary: <name>" (Account).
        for k in n.kids:
            if k.toks[0] == "salaries income":
                for g in k.kids:
                    cond.append("c_%s=%d" % (key("salary: " + g.toks[0]), int(g.toks[1])))
    elif t[0] == "conditions":
        for k in n.kids:
            cond.append("c_%s=%s" % (key(k.toks[0]), k.toks[1] if len(k.toks) > 1 else 1))
    elif t[0] == "reputation with":
        # A government's reputation, the condition "reputation: <name>".
        for k in n.kids:
            cond.append("c_%s=%d" % (key("reputation: " + k.toks[0]), int(float(k.toks[1]))))
    elif t[0] == "event" and len(t) == 2:
        d = next(k.toks for k in n.kids if k.toks[0] == "date")
        events.append((day(d), "e_" + key(t[1])))
    elif t[0] == "changes":
        for k in n.kids:
            if k.toks[0] == "event":
                changes.append(":e_" + key(k.toks[1]))
            elif k.toks[0] != "date":
                raise SystemExit("%s: a change the port does not load" % k.at())
missing = [k for k, v in S.items() if v is None]
if missing:
    raise SystemExit("%s: no %s" % (sys.argv[1], ", ".join(missing)))
# In the order of the days, the same day as the file has them (a multiset).
events.sort(key=lambda e: e[0])
# One value, as data.dump writes it: data.load reads no comment.
print("[" + ", ".join([
    "first=%s, last=%s, ship=%s" % (s(S["first"]), s(S["last"]), s(S["ship"])),
    "day=%d, credits=%d" % (S["day"], S["credits"]),
    "at=[::play::, [::landed::]], planet=%s, system=%s" % (S["planet"], S["system"]),
    "cond=[%s]" % ", ".join(cond),
    "events=[%s]" % ", ".join("[day=%d, e=:%s]" % e for e in events),
    "changes=[%s]" % ", ".join(changes),
    "flagship=" + flag,
    "missions=[], offered=[], avail=[]"]) + "]")
