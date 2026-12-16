"""Reader of the data format of Endless Sky: lines of tokens, nested by tabs."""
import glob, os, re

class Node:
    def __init__(self, toks, file, line):
        self.toks, self.kids, self.file, self.line = toks, [], file, line
    def at(self):
        return "%s:%d" % (os.path.basename(self.file), self.line)
    def __repr__(self):
        return "<%s %r>" % (self.at(), self.toks)

def tokens(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c in " \t":
            i += 1
        elif c == "#":
            break
        elif c in "\"`":
            j = s.find(c, i + 1)
            if j < 0:
                j = len(s)
            out.append(s[i + 1:j])
            i = j + 1
        else:
            j = i
            while j < len(s) and s[j] not in " \t":
                j += 1
            out.append(s[i:j])
            i = j
    return out

def read(path):
    roots, stack = [], []
    with open(path, encoding="utf-8") as f:
        for n, raw in enumerate(f, 1):
            line = raw.rstrip("\n")
            toks = tokens(line)
            if not toks:
                continue
            depth = len(line) - len(line.lstrip("\t"))
            node = Node(toks, path, n)
            del stack[depth:]
            if depth != len(stack):
                raise SystemExit("%s: bad indentation" % node.at())
            (stack[-1].kids if stack else roots).append(node)
            stack.append(node)
    return roots

def read_all(root):
    """Every top-level node of data/, in the order of the game: sorted paths."""
    out = []
    for path in sorted(glob.glob(os.path.join(root, "data", "**", "*.txt"), recursive=True)):
        out += read(path)
    return out

def key(s):
    """The plain name of a text, for a tag: the same rule as `rt.key` in Atmos."""
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
