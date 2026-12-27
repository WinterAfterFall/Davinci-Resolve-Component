"""The gold framed popup box with its title plate, for Popup Text Box (gen_popup.py). PieChart (gen_pie_chart.py) uses only the helpers and colours.
The Group needs the controls Theme, Visibility, BoxW, BoxH, Back, ShowT, Title, TitlePx, PlateW (and Split), the colours COLOURS and the values of motion() and Ti.
"""
from group_lib import E, L, PT, V, fuid, ok, raw
from gen_graph_panels import H, RGB, W
from gen_ability_page import MID, WFUN

CX, PH = 960, 120                    # middle of the box, height of the plate
clamp = lambda e: f"math.min(1, math.max(0, {e}))"
smooth = lambda e: f"(function(u) return u*u*(3 - 2*u) end)({clamp(e)})"
longest = lambda C, s: f"(function() local m = 0.1 for s in string.gmatch({C}{s}.Value, \"[^\" .. string.char(10) .. \"]+\") do m = math.max(m, {WFUN}(s)) end return m end)()"


def grad(stops):
    return raw("Gradient { Colors = { " + ", ".join(f"[{p:g}] = {{ " + ", ".join(f"{v:g}" for v in c) + " }" for p, c in stops) + " } }")


accent = lambda l, c: lambda h, ch, L_, n: (l, .004, 275) if n == "Silver" else (l, c, 86)
gold = lambda a, b: lambda h, c, l, n: a if n == "Gold" else b(h, c, l, n)
# flat, calm ground and a brighter plate; only the left part of a split box keeps its shading (user, 2026-12-27). Blue and purple lose the most colour, Gold and Silver are nearly grey already
calm = lambda n: {"Blue": .6, "Purple": .6, "Gold": 1, "Silver": 1}.get(n, .75)
tone = lambda dl, k: lambda h, c, l, n: (dl, c * k * calm(n), h)
COLOURS = dict(Gr=tone(.375, .76), Pl=gold((.88, .085, 86), tone(.59, 1.15)),
        La=gold((.54, .075, 86), tone(.52, 1.12)), Lb=gold((.46, .06, 86), tone(.44, 1.05)),      # left part: between the box and the plate
        Ln=accent(.8, .095), Qt=gold((.2, .03, 86), lambda h, c, l, n: (1, 0, 0)), Nu=accent(.88, .09))


def motion(g, k=1):
    """k: 1 = the popup's 90 frames; 0.75 = the same speed inside 120 frames"""
    g.calc("Cy", "math.max(469, BoxH/2 + 90)")                   # a taller box grows downwards, so the plate stays on the page
    # the old Popup Text Box's move: a narrow box (20 % wide) grows from the middle to its full height, then opens to both sides
    # Cubic ease in and out on both moves; opening sideways starts while the height is still slowing down, so the box never stands still in between
    q = lambda x: round(x*k, 4)
    ease = lambda a, b: f"(function() local t = math.max(0, math.min(1, (Visibility - {a})/{b - a:g})) return (t < 0.5) and 4*t*t*t or 1 - 4*(1 - t)*(1 - t)*(1 - t) end)()"
    wide = lambda h, s, b: f"(0.2*{ease(0, h)} + 0.8*{ease(s, b)})"          # full height at h, sideways from s to b
    g.calc("Bw", f"BoxW*{wide(q(.2667), q(.1333), q(.6667))}")          # of 90 frames: open at 60, the content fades in 60-90
    g.calc("Bh", f"BoxH*{ease(0, q(.2667))}")
    g.calc("Pw", f"PlateW*ShowT*{wide(q(.24), q(.12), q(.6))}")            # the plate: the same move, open at frame 54
    g.calc("Ph", f"{PH}*{ease(0, q(.24))}")


def gate(g, name, row, off, on, cond, col=14):
    """while cond is false Fusion skips everything behind `on`"""
    return g.tool(name, "Dissolve", col, row, Background=L(off), Foreground=L(on), Mix=E(f"({cond}) and 1 or 0", 1))


def frame(g, split=False):
    """draws the box and the plate, returns the last node (cols 0-23, rows 0-22)"""
    C = g.p + "Ctrl."
    CY, PW = C + "Cy", C + "PlateW"
    bw, bh, pw, top = C + "Bw", C + "Bh", C + "Pw", f"{CY} - {C}Bh/2"
    top0 = f"{CY} - {C}BoxH/2"                                    # the finished top edge

    def leaf(name, col, row, cx, cy, w, h, m, big, small, cut=False, src=None, soft=0):
        """two large (top left, bottom right) and two small round corners, m pixels inside the outline: a round box plus a small-cornered quarter at the other two corners"""
        def one(k, sx, sy, col, src):
            # R: the large radius, small enough that the quarters' own corners hide behind the round box
            pre = (f"local w, h = math.max(0, {w} - {2 * m:g}), math.max(0, {h} - {2 * m:g}) local s = math.min(w, h) "
                   f"local q = math.min({max(1, small - m * .9):g}, 0.2*s) local R = math.min({big - m:g}, (s - q)/2) ")
            f = lambda e: f"(function() {pre}return {e} end)()"
            whole = k == "A"
            c = f"Point(({cx})/{W}, 1 - ({cy})/{H})" if whole else f(f"Point(({cx} + ({sx})*R/2)/{W}, 1 - ({cy} + ({sy})*R/2)/{H})")
            cut_ = "" if whole else " - R"
            return g.mask(name + k, "Rectangle", col, row, W, H, Center=E(c, PT()), Width=E(f(f"(w{cut_})/{W}"), .5), Height=E(f(f"(h{cut_})/{H}"), .5),
                          CornerRadius=E(f("2*R/math.max(1, s)" if whole else "math.min(1, 2*q/math.max(1, s - R))"), .1),
                          **(dict(PaintMode=fuid("Subtract")) if cut else {}), **(dict(EffectMask=L(src, "Mask")) if src else {}), **(dict(SoftEdge=V(soft / W)) if soft else {}))
        k = one("A", 0, 0, col, src)
        k = one("B", 1, "0 - 1", col + 1, k)
        return one("C", "0 - 1", 1, col + 2, k)

    # Each outline is worked out once (12 expressions, the slowest part of the popup); the gold lines are that shape grown or shrunk by a fixed number of pixels
    grow = lambda n, c, r, src, m: g.tool(n, "ErodeDilate", c, r, Input=L(src), Filter=V(3), XAmount=V(round(m / W, 7)))
    white = lambda n, c, r, m: g.bg(n, c, r, W, H, EffectMask=L(m, "Mask"), TopLeftRed=V(1), TopLeftGreen=V(1), TopLeftBlue=V(1))

    def colour(name, c, r, start, end, stops, **kw):
        n = g.bg(name, c, r, W, H, Type=fuid("Gradient"), Start=start, End=end, Gradient=grad(stops), **kw)
        g.tools[n]["Colour"] = True
        return n
    at = lambda x, y: E(f"Point(({x})/{W}, 1 - ({y})/{H})", PT())
    M = 14                                                        # column of the main merges
    ground = g.bg("Ground", M - 2, 2, W, H, "Gr")
    o = canvas = g.empty("Canvas", M, 0)
    sh = g.mask("ShadeMask", "Rectangle", M - 2, 4, W, H, Center=E(f"Point(0.5, 1 - ({CY} + 10)/{H})", PT()), Width=E(f"{bw}/{W}", .5), Height=E(f"{bh}/{H}", .5),
                CornerRadius=E(f"math.min(1, 220/math.max(1, math.min({bw}, {bh})))", .3), SoftEdge=V(16 / W))
    o = g.merge("ShadeM", M, 4, o, g.bg("Shade", M - 1, 4, W, H, EffectMask=L(sh, "Mask")), Blend=V(.55))
    inside = white("BoxShape", M - 2, 6, leaf("Box", M - 5, 6, str(CX), str(CY), bw, bh, 0, 110, 22))
    o = g.merge("BoxM", M, 6, o, ground, Blend=E(f"{C}Back", .9), EffectMask=L(inside))
    if split:
        # ---------------- left part of a split box: brighter, never see-through (Background Blend does not reach it). It is the outer face of the box, the right part the inside:
        # no line between them, the left part throws a soft shadow on the right one (user, 2026-12-27)
        share = lambda name, c, r, lo, hi: g.mask(name, "Rectangle", c, r, W, H, Center=E(f"Point(({CX} + {bw}*({lo} + {hi} - 1)/2)/{W}, 0.5)", PT()), Width=E(f"{bw}*({hi} - {lo})/{W}"), Height=V(1))
        sp = f"{C}Split"
        lt = g.bg("LeftTop", M - 5, 7, W, H, "La", EffectMask=L(colour("LeftFade", M - 6, 7, at(CX, top0), at(CX, f"{CY} + {C}BoxH/2"), [(0, (1,) * 4), (1, (0,) * 4)])))
        lt = g.merge("LeftTone", M - 4, 7, g.bg("LeftLow", M - 4, 5, W, H, "Lb"), lt)
        lm = share("LeftMask", M - 3, 8, "0", sp)
        es = g.mask("EdgeShadeMask", "Rectangle", M - 3, 7, W, H, Center=E(f"Point(({CX} + {bw}*({sp} - 0.5) + 6)/{W} - 0.5, 0.5)", PT()), Width=V(1), Height=V(2), SoftEdge=V(44 / W))
        es = g.merge("EdgeShadeM", M - 1, 7, g.empty("LeftCanvas", M - 1, 6), g.bg("EdgeShade", M - 2, 7, W, H, EffectMask=L(es, "Mask")), Blend=E(f"({sp} < 1) and 0.6 or 0", .6))
        lt = g.merge("LeftCut", M - 1, 8, es, lt, EffectMask=L(lm, "Mask"))
        o = gate(g, "LeftPartOn", 9, o, g.merge("LeftPartM", M, 8, o, lt, EffectMask=L(inside)), f"{sp} > 0")
    # ---------------- gold; Silver has its own metal
    met = [(0, .95, .05), (.14, .76, .105), (.3, .94, .055), (.46, .73, .105), (.62, .91, .075), (.78, .74, .105), (.92, .95, .05), (1, .8, .1)]
    ends = at(f"{CX} - {C}BoxW/2", f"{top0} - 94"), at(f"{CX} + {C}BoxW/2", f"{CY} + {C}BoxH/2")
    au = colour("GoldMetal", M - 4, 13, *ends, [(p, ok(l, c, 86) + [1]) for p, l, c in met])
    ag = colour("SilverMetal", M - 3, 13, *ends, [(p, ok(l, .004, 275) + [1]) for p, l, c in met])
    metal = g.tool("Metal", "Dissolve", M - 2, 13, Background=L(au), Foreground=L(ag), Mix=E(f"({C}Theme > 7.5) and 1 or 0"))
    ring = lambda n, r, a, b: g.merge(n, M - 1, r, grow(n + "In", M - 1, r - 1, inside, b), grow(n + "Out", M - 2, r, inside, a), Operator=fuid("Held Out"))          # what is inside a and not inside b
    k = ring("RingA", 11, 2.25, -2.25)
    o = g.merge("LineM", M, 15, o, metal, EffectMask=L(k))
    # ---------------- title plate: shadow, gold edge, one flat colour, the title
    p = g.empty("PlateCanvas", M + 9, 14)
    X = M + 9
    plate = white("PlateShape", X - 3, 14, leaf("Plate", X - 6, 14, str(CX), top, pw, C + "Ph", 2, 56, 16))
    ps = grow("PlateEdge", X - 2, 15, plate, 4)                    # the gold edge; the shadow is the same outline, 5 px lower
    p = g.merge("PlateShadeM", X, 15, p, g.bg("PlateShade", X - 1, 15, W, H, EffectMask=L(ps)), .5, .5 - 5 / H, Blend=V(.5))
    p = g.merge("PlateEdgeM", X, 16, p, metal, EffectMask=L(ps))
    s = g.bg("PlateCol", X - 5, 18, W, H, "Pl")
    p = g.merge("PlateM", X, 18, p, s, EffectMask=L(plate))
    ts = f"math.min({C}TitlePx, ({PW} - 80)/{longest(C, 'Title')})"
    g.calc("TitleS", ts)
    t = g.text("Title", X - 1, 20, W, H, "", f"{C}TitleS", str(CX), f"{top} - 2 + {MID}*{C}TitleS", "Qt", left=False)
    g.tools[t]["inputs"]["StyledText"] = E(f"{C}Title.Value", "")
    p = g.merge("TitleM", X, 20, p, t, Blend=E(f"{C}Ti", 1), EffectMask=L(plate))      # a long title stays inside while the plate opens
    plate = g.tool("PlateOn", "Dissolve", X, 21, Background=L(g.empty("NoPlate", X - 1, 21)), Foreground=L(p), Mix=E(f"({pw} > 0) and 1 or 0", 1))      # no title: not computed
    o = g.merge("PlateOnM", X, 22, o, plate)
    return o
