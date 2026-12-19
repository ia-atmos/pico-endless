"""The ships of mission NPCs: models, fleets, phrases of names, outfitters.

What `NPC::Instantiate` draws when a mission is created depends on these:
the fleet and its variant, the names (`Phrase::Get`), the places
(`Fleet::Place`, `Ship::Place`), the cargo (`FleetCargo::SetCargo`: the
cargo space of the model, the outfits for sale around the system) and the
crew (`bunks` above the required crew). The converter keeps only what
decides a draw or a text; anything else of a model that would draw (live
sparks, effects, decorations) is an error.
"""
from esdata import key

PERSONALITY = {"derelict", "entering"}      # those that change what is drawn


class Ships:
    def __init__(self, everything, die):
        self.sizes = {}
        self.die = die
        self.ships, self.outfits, self.shops, self.fleets, self.phrases = {}, {}, {}, {}, {}
        comm = set()
        self.confusions, self.govs = {}, {}
        for n in everything:
            t = n.toks
            if t[0] == "ship" and len(t) in (2, 3) and t[-1] not in self.ships:
                self.ships[t[-1]] = n
            elif t[0] == "outfit" and len(t) == 2 and t[1] not in self.outfits:
                self.outfits[t[1]] = n
            elif t[0] == "outfitter" and len(t) == 2:
                self.shops.setdefault(t[1], []).extend(k.toks[0] for k in n.kids)
            elif t[0] == "fleet" and len(t) == 2 and t[1] not in self.fleets:
                self.fleets[t[1]] = n
            elif t[0] == "confusion" and len(t) == 2 and t[1] not in self.confusions:
                self.confusions[t[1]] = n
            elif t[0] == "government" and len(t) == 2 and t[1] not in self.govs:
                self.govs[t[1]] = n
            elif t[0] == "phrase" and len(t) == 2:
                self.phrases.setdefault(t[1], []).append(n)
            elif t == ["trade"]:
                # Trade::Load: with a price range, a commodity of trade (the
                # rest are special), one per name.
                comm |= {k.toks[1] for k in n.kids if k.toks[0] == "commodity" and len(k.toks) >= 4}
        self.commodities = len(comm)
        self.used_models, self.used_phrases, self.used_fleets = {}, {}, {}
        self.inline = []

    # --------------------------------------------------------- confusion

    def period(self, node):
        """The period of a confusion (Confusion::Load), 240 by default."""
        for k in node.kids:
            if k.toks[0] == "period" and len(k.toks) >= 2:
                return max(1, int(float(k.toks[1])))
        return 240

    def gov_period(self, gov, at):
        """The confusion of a government (Ship::ResetConfusion), or nil."""
        if gov is None:
            return "nil"
        g = self.govs.get(gov) or self.die(at, "unknown government %r" % gov)
        for k in g.kids:
            if k.toks[0] == "confusion":
                if len(k.toks) == 2:
                    c = self.confusions.get(k.toks[1]) or self.die(k, "unknown confusion")
                    return str(self.period(c))
                return str(self.period(k))
        return "nil"

    # ------------------------------------------------------------ models

    def attr(self, node, name):
        for k in node.kids:
            if k.toks[0] == name and len(k.toks) >= 2:
                return float(k.toks[1])
        return 0.0

    def model(self, name, at):
        """A ship as GameData has it, by its name or its variant name."""
        if name in self.used_models:
            return "md_" + key(name)
        n = self.ships.get(name) or self.die(at, "unknown ship %r" % name)
        base = self.ships[n.toks[1]] if len(n.toks) == 3 else n
        if base is not n and any(k.toks[0] == "attributes" for k in n.kids):
            self.die(n, "a variant with attributes of its own")
        attrs = next((k for k in base.kids if k.toks[0] == "attributes"), None) or self.die(base, "no attributes")
        outs = next((k for k in n.kids if k.toks[0] == "outfits"), None) \
            or next((k for k in base.kids if k.toks[0] == "outfits"), None)
        for b in (base, n):
            for k in b.kids:
                if k.toks[0] in ("live spark", "live effect", "static decor", "synced effects"):
                    self.die(k, "a ship with effects that draw when it is placed")
        tot = {a: self.attr(attrs, a) for a in ("cargo space", "bunks", "required crew",
                                                 "mandatory crew", "automaton")}
        for o in (outs.kids if outs else []):
            on = self.outfits.get(o.toks[0]) or self.die(o, "unknown outfit")
            c = int(o.toks[1]) if len(o.toks) > 1 else 1
            for a in tot:
                tot[a] += c * self.attr(on, a)
        # Ship::RequiredCrew: drones need none, other ships at least one.
        mand = int(tot["mandatory crew"])
        req = mand if tot["automaton"] else max(1, int(tot["required crew"])) + mand
        cat = next((k.toks[1] for k in attrs.kids if k.toks[0] == "category"), "")
        self.used_models[name] = (
            "md_%s = [name=%s, cargo=%d, bunks=%d, required=%d, carried=%s]"
            % (key(name), q(n.toks[1]), int(tot["cargo space"]), int(tot["bunks"]), req,
               "true" if cat in ("Fighter", "Drone") else "false"))
        return "md_" + key(name)

    def display(self, name):
        """Ship::DisplayModelName: the name of the base model."""
        n = self.ships[name]
        return n.toks[1]

    # ----------------------------------------------------------- phrases

    def phrase(self, name, at):
        """Phrase::Get: a sentence, then each part, a choice by weight."""
        if name in self.used_phrases:
            return ":ph_" + key(name)
        self.used_phrases[name] = None
        ps = self.phrases.get(name) or self.die(at, "unknown phrase %r" % name)
        out = []
        for p in ps:
            parts = []
            for c in p.kids:
                if not c.kids:
                    continue
                if c.toks[0] in ("word", "phrase"):
                    ch = []
                    for g in c.kids:
                        w = max(1, int(float(g.toks[1]))) if len(g.toks) >= 2 else 1
                        ch.append("[%d, &[%s]]" % (w, ", ".join(self.elems(g.toks[0], c.toks[0] == "phrase", g))))
                    parts.append("[:w, &[%s]]" % ", ".join(ch))
                elif c.toks[0] == "replace":
                    parts.append("[:r, &[%s]]" % ", ".join(
                        "[%s, %s]" % (q(g.toks[0]), q(g.toks[1] if len(g.toks) > 1 else "")) for g in c.kids))
                else:
                    self.die(c, "unknown part of a phrase")
            out.append("&[%s]" % ", ".join(parts))
        self.used_phrases[name] = "ph_%s = &[%s]" % (key(name), ", ".join(out))
        return ":ph_" + key(name)

    def elems(self, entry, isname, at):
        if isname:
            return [self.phrase(entry, at)]
        out, start = [], 0
        while True:
            l = entry.find("${", start)
            r = entry.find("}", l) if l >= 0 else -1
            if l < 0 or r < 0:
                break
            if l > start:
                out.append(q(entry[start:l]))
            out.append(self.phrase(entry[l + 2:r], at))
            start = r + 1
        if start < len(entry) or not out:
            out.append(q(entry[start:]))
        return out

    # ------------------------------------------------------------ fleets

    def fleet(self, node, name=None):
        """A fleet: its variants by weight, its names, its cargo."""
        fk = "fl_" + key(name) if name else "fl_inline_%d" % len(self.inline)
        if name and name in self.used_fleets:
            return ":" + fk
        variants, names, fighters, cargo, comms, shops, pers, gov = [], None, None, 3, None, None, set(), None
        for k in node.kids:
            t = k.toks
            if t[0] == "variant":
                w = max(1, int(float(t[1]))) if len(t) >= 2 else 1
                ms = []
                for s in k.kids:
                    c = int(float(s.toks[1])) if len(s.toks) >= 2 and float(s.toks[1]) >= 1 else 1
                    ms += [":" + self.model(s.toks[0], s)] * c
                variants.append("[%d, &[%s]]" % (w, ", ".join(ms)))
            elif t[0] == "names" and len(t) == 2:
                names = self.phrase(t[1], k)
            elif t[0] == "fighters":
                if len(t) == 2:
                    fighters = self.phrase(t[1], k)
                for g in k.kids:
                    if g.toks[0] == "names" and len(g.toks) == 2:
                        fighters = self.phrase(g.toks[1], g)
                    else:
                        self.die(g, "a fighter personality")
            elif t[0] == "government" and len(t) == 2:
                gov = t[1]
            elif t[0] == "personality":
                pers |= set(t[1:]) | {g.toks[0] for g in k.kids}
                if any(g.toks[0] == "confusion" for g in k.kids):
                    self.die(k, "a personality with a confusion of its own")
            elif t[0] == "cargo" and len(t) == 2:
                cargo = int(float(t[1]))
            elif t[0] == "commodities":
                comms = len(t) - 1
            elif t[0] == "outfitters":
                shops = [":sh_" + key(x) for x in t[1:]]
                for x in t[1:]:
                    self.shop(x, k)
            elif t[0] in ("formation",):
                pass
            else:
                self.die(k, "unknown part of a fleet")
        if not variants:
            self.die(node, "a fleet with no variants")
        # The most ships that it may place (Fleet::Place, one variant).
        self.sizes[fk] = max(v.count(":md_") for v in variants)
        s = ("%s = [variants=&[%s], names=%s, fighters=%s, cargo=%d, commodities=%s, shops=%s, derelict=%s, period=%s]"
             % (fk, ", ".join(variants), names or "nil", fighters or "nil", cargo,
                comms if comms is not None else "nil",
                "&[%s]" % ", ".join(shops) if shops is not None else "nil",
                "true" if "derelict" in pers else "false", self.gov_period(gov, node)))
        if name:
            self.used_fleets[name] = s
        else:
            self.inline.append(s)
        return ":" + fk

    def cargo(self, node):
        """The cargo settings of an NPC (FleetCargo::Load), for its ships."""
        cargo, comms, shops = 3, None, None
        for k in node.kids:
            t = k.toks
            if t[0] == "cargo" and len(t) == 2:
                cargo = int(float(t[1]))
            elif t[0] == "commodities":
                comms = len(t) - 1
            elif t[0] == "outfitters":
                shops = [self.shop(x, k) for x in t[1:]]
            else:
                self.die(k, "unknown part of cargo settings")
        return ("[cargo=%d, commodities=%s, shops=%s]"
                % (cargo, comms if comms is not None else "nil",
                   "&[%s]" % ", ".join(shops) if shops is not None else "nil"))

    def size(self, fk):
        """The most ships that a fleet may place."""
        return self.sizes[fk.lstrip(":")]

    def named(self, name, at):
        n = self.fleets.get(name) or self.die(at, "unknown fleet %r" % name)
        return self.fleet(n, name)

    # --------------------------------------------------------- outfitters

    def shop(self, name, at):
        if name not in self.shops:
            self.die(at, "unknown outfitter %r" % name)
        return ":sh_" + key(name)

    def write(self, path, planets_shops):
        """gen/ships.atm: the models, fleets and phrases used, every
        outfitter that a planet has (its outfits by mass and cost), and the
        number of commodities."""
        shops = set(planets_shops)
        os_ = {}
        for sname in shops:
            for o in self.shops.get(sname, []):
                on = self.outfits.get(o)
                if on:
                    os_[o] = (self.attr(on, "mass"), self.attr(on, "cost"))
        with open(path, "w") as f:
            f.write(";; Generated by tools/convert/missions.py: do not edit.\n[\n")
            f.write("    commodities = %d,\n" % self.commodities)
            f.write("    models = [\n%s    ],\n" % "".join("        %s,\n" % v for v in self.used_models.values()))
            f.write("    fleets = [\n%s    ],\n" % "".join("        %s,\n" % v for v in
                                                        list(self.used_fleets.values()) + self.inline))
            f.write("    phrases = [\n%s    ],\n" % "".join("        %s,\n" % v for v in self.used_phrases.values()))
            f.write("    outfits = [\n%s    ],\n" % "".join(
                "        os_%s = [mass=%r, cost=%r],\n" % (key(o), m, c) for o, (m, c) in sorted(os_.items())))
            f.write("    shops = [\n%s    ],\n" % "".join(
                "        sh_%s = &[%s],\n" % (key(sn), ", ".join(":os_" + key(o) for o in self.shops[sn] if o in os_))
                for sn in sorted(shops) if sn in self.shops))
            f.write("]\n")


def q(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t") + '"'
