"""Component layout (user rule): one straight main merge line at the bottom, each component laid out
left->right above the main-line merge that collects it.

usage: python layout_components.py <comp> <main1,main2,...> [prefix=MainMerge ...]
  main  : the main-line node names in order (first = canvas, last = node feeding MediaOut1)
  pairs : component prefix=main merge it feeds, e.g.  TS_Ach=TS_AchM  "TT_=TS_TitleM1"
          a node belongs to the first prefix that matches; a prefix ending in "!" excludes names
          ending in _1 (so TT_! = TT_ nodes without the _1 suffix).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import layout_comp as L

path, mains = sys.argv[1], sys.argv[2].split(",")
pairs = [a.split("=") for a in sys.argv[3:]]
text = open(path, encoding="utf-8").read()
spans, nodes, deps = L.read(text)


def comp_of(n):
    if n in mains or n == "MediaOut1":
        return None
    for pre, main in pairs:
        if pre.endswith("!"):
            if n.startswith(pre[:-1]) and not n.endswith("_1"):
                return main
        elif n.startswith(pre):
            return main
    return None


groups = {}
for n in nodes:
    m = comp_of(n)
    if m:
        groups.setdefault(m, []).append(n)



def vertical(g, sub):
    """depth runs top -> bottom (one row per depth); in a row each node sits at or right of its inputs."""
    p0 = L.layout(g, sub)                      # reuse its depth (column index), incl. pull-right of sources
    depth = {n: round(px / L.COL) for n, (px, py) in p0.items()}
    xs = {}
    for d in sorted(set(depth.values())):
        row = [n for n in g if depth[n] == d]
        want = {n: max((xs[s] for s in sub[n] if s in xs), default=0) for n in row}
        last = None
        for n in sorted(row, key=lambda k: (want[k], p0[k][1])):
            xs[n] = want[n] if last is None else max(want[n], last + L.COL)
            last = xs[n]
    return {n: (xs[n], depth[n] * L.ROW * 1.5) for n in g}


pos, x = {}, 0
MAIN_Y = 0
for main in mains:
    g = groups.get(main, [])
    if g:
        sub = {n: {s for s in deps[n] if s in g} for n in g}
        p = vertical(g, sub)
        ys = [v[1] for v in p.values()]
        xs = [v[0] for v in p.values()]
        dy = MAIN_Y - 2 * L.ROW - max(ys)
        for n, (px, py) in p.items():
            pos[n] = (x + px - min(xs), py + dy)
        x += max(xs) - min(xs) + L.COL
    pos[main] = (x, MAIN_Y)
    x += L.COL
pos["MediaOut1"] = (x, MAIN_Y)
text = L.write(text, spans, pos)
open(path, "w", encoding="utf-8", newline="\n").write(text)
spans, nodes, deps = L.read(text)
bad = L.backward(L.positions(text, spans, nodes), deps)
print("placed", len(pos), "of", len(nodes), "| backward links:", bad or "none")
print("unplaced:", [n for n in nodes if n not in pos])
