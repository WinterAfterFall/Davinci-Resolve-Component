"""Generate macros/PieChart/PieChart v3.0.setting: one pie, up to 8 slices, nothing behind it (reference/pie). Names PC_*.
The box and the title were taken out (user, 2026-12-27): put it over Popup Text Box v2.0, or use it alone.
Middle: Full Pie / Picture.   Labels: Lines / List.   One slice is highlighted at a time: Highlight Slice picks it, Highlight is keyed.
  python -X utf8 component/gen_pie_chart.py [test DIR [themes | few | eight]]
"""
import json
import os
import re
import sys
from itertools import repeat

from group_lib import E, L, PT as PT_, THEMES, V, checkbox, combo, cost, evaluate, fuid, header, keys_text, loader_text, over, point, raw, render, slider, textbox
from gen_graph_panels import DX, H, HERE, RGB, W, Group
from gen_ability_page import MID, WFUN
from popup_frame import COLOURS, accent, clamp, gate, smooth, tone

NAME = "../macros/PieChart/PieChart v3.0"
N = 8                                       # most slices; the node rows below follow it
C, K = "PC_Ctrl.", "PC_Calc."
OX, OY, TW, TH_ = 230, 150, 1460, 640       # content tile on the page
PT, CY, R = 560, 492, 244                   # pie tile; centre and radius on the page
DEMO = [("คอมโบ Ellen Joe", 62.4), ("Syncopation", 11.9), ("อาณาเขต", 10.0), ("บัฟ ATK", 8.4), ("ดาเมจ Astra เอง", 7.3)]
RISE = 28                                                         # px the label text comes up from
TOGETHER = True                            # opening: True = all slices grow at the same time, like the old PieChartV2; False = one slice after the other


def build():
    g = Group("PC_")
    g.control("HdrMain", header("Pie Chart", 8), "Controls")
    g.control("Theme", combo("Theme", [t[0] for t in THEMES]), "Controls")
    g.control("Visibility", slider("Visibility (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("Centre", dict(combo("Middle", ["Full Pie", "Picture"]), INP_Default=1), "Controls")
    g.control("Labels", combo("Labels", ["Lines", "List"]), "Controls")
    g.control("Dec", slider("Decimals", 1, 0, 2, integer=True), "Controls")
    g.control("Center", point("Center"), "Controls")
    g.font("Controls", -6, 2)
    g.control("HdrSize", header("Text Size", 2), "Controls")
    g.control("NameZ", slider("Name", 1, .3, 2, amin=.05, amax=10), "Controls")
    g.control("ValueZ", slider("Value", 1, .3, 2, amin=.05, amax=10), "Controls")
    # one slice at a time: choose it, key Highlight up and down again, change the choice only while Highlight is 0 (user, 2026-12-27)
    g.control("HdrHL", header("Highlight", 2), "Controls")
    g.control("HLN", combo("Highlight Slice", [f"Slice {i}" for i in range(1, N + 1)]), "Controls")
    g.control("HL", slider("Highlight (key 0 > 1 > 0)", 0, 0, 1), "Controls")
    for i in range(1, N + 1):
        g.control(f"HdrS{i}", header(f"Slice {i}" + (" (the main one)" if i == 1 else " (0 = off)"), 2), "Slices")
        g.control(f"Name{i}", textbox("Name", f"Name {i}", 1), "Slices")
        g.control(f"V{i}", slider("Value (%)", (40, 25, 15, 12, 8, 0, 0, 0)[i - 1], 0, 100, amin=0, amax=1e6), "Slices")
    g.control("HdrPic", header("Picture (Middle = Picture)", 2), "Picture")
    g.control("Zoom", slider("Zoom", 1, .2, 6, amin=.01, amax=50), "Picture")
    g.control("PicC", point("Center"), "Picture")
    # the same calm colours as the popup; the slices are even steps of the theme colour, no shading at all: chosen from five versions (user, 2026-12-27)
    g.theme(**{n: COLOURS[n] for n in ("Nu",)}, Li=accent(.86, .0665), Row=tone(.5, 1.15), Pic=tone(.5, 1.15), Bk=tone(.36, .8),
            **{f"S{i}": (lambda q: lambda h, c, l, n: (q, c * .915, h))(q) for i, q in enumerate((.72, .65, .605, .57, .54, .51, .48, .45), 1)})
    # Visibility 0 > 1 in 120 frames (2 s): picture 0-18, pie turns open 16-76 (1 s).
    # Lines (user, 2026-12-27): every line takes the same time however many there are, and the last one arrives half the pie's time after the pie (106).
    # More lines = they start closer together. Each text starts when its line has arrived; the last one is done at 120.
    # Over the popup box: first key 40 frames after the popup's first key, the box is then nearly open
    # ---- numbers. angles: degrees clockwise from the top; pixels on the page, y down. Every value is worked out once per frame (group_lib.shared), so they may read each other
    k = {}
    ids = range(1, N + 1)
    tot = lambda f, only=ids: " + ".join(f(i) for i in only) or "0"
    yes = lambda e: f"(({e}) and 1 or 0)"
    k["List"], k["Mode"] = yes(f"{C}Labels > 0.5"), f"math.floor({C}Centre + 0.5)"
    k["Fr"] = f"{C}Visibility*120"
    k["Pin"] = f"(Mode == 1) and {clamp('Fr/18')} or 0"
    # List (user, 2026-12-27): the pie turns open in the middle; only when it is complete does it move to the left (76-104), and the list starts to appear at that same moment, from behind the pie.
    # Every row takes `row` frames: its colour square fades in from below,
    # then the name and number shoot in from left to right; the name comes out from behind the square, never over it. The whole list is done half the pie's time after the pie (106)
    k["Mv"] = "(List > 0) and " + smooth("(Fr - 76)/28") + " or 0"
    k["Turn"] = smooth("(Fr - 16)/60")
    st, one, last, row, top = 48, 24, 106, 16, 76                                   # first line starts (the pie is a little over half open), frames per line, last line arrives
    k["Sp"] = f"(List > 0) and math.min({row}, {last - row - top}/math.max(1, Cnt - 1)) or math.min({one}, {last - one - st}/math.max(1, Cnt - 1))"          # frames from one line's start to the next
    k["Sel"] = f"math.floor({C}HLN + 0.5) + 1"
    k["Sum"], k["Cnt"] = "math.max(0.0001, " + tot(lambda i: f"{C}V{i}") + ")", tot(lambda i: yes(f"{C}V{i} > 0"))
    k["Cx"], k["R0"], k["Pitch"] = "960 - 415*Mv", "(Mode == 0) and 0 or 184", f"math.min(102, {2*R}/math.max(1, Cnt))"          # the list is never taller than the pie: its top edge stays at or below the pie's top (user, 2026-12-27)
    k["Rd"] = f"(Mode == 0) and {R * .8:g} or ({R} + R0)/2"
    for i in ids:
        k[f"Th{i}"] = f"360*{C}V{i}/Sum"
        k[f"An{i}"] = f"An{i - 1} + Th{i - 1}" if i > 1 else "(List > 0) and 0 or 180 - Th1/2"
        if TOGETHER:                                              # As, To: where the slice starts and ends right now
            k[f"As{i}"], k[f"To{i}"] = f"An1 + (An{i} - An1)*Turn", f"An1 + (An{i} + Th{i} - An1)*Turn"
        else:
            k[f"As{i}"], k[f"To{i}"] = f"An{i}", f"math.max(An{i}, math.min(An{i} + Th{i}, An1 + 360*Turn))"
        n = tot(lambda j: yes(f"{C}V{j} > 0"), range(1, i + 1))                                 # Ln: the line, Si: the text and its number
        k[f"Go{i}"] = f"Fr - ((List > 0) and {top} or {st}) - ({n} - 1)*Sp"                    # frames since this line or row started
        k[f"Ln{i}"] = f"({C}V{i} > 0) and " + smooth(f"Go{i}/((List > 0) and {row} or {one})") + " or 0"
        k[f"Sw{i}"] = f"({C}V{i} > 0) and " + smooth(f"Go{i}/10") + " or 0"                      # list: the colour square
        k[f"Si{i}"] = f"({C}V{i} > 0) and " + smooth(f"(List > 0) and (Go{i} - 4)/{row - 4} or (Go{i} - {one})/14") + " or 0"
        k[f"Ri{i}"] = f"(List > 0) and 0 or {RISE}*(1 - Si{i})^2"                      # the text comes up from a little below while it fades in (user, 2026-12-27)
        k[f"Hg{i}"] = f"({C}V{i} > 0 and Sel == {i}) and " + smooth(f"{C}HL") + " or 0"
    k["Hm"] = tot(lambda i: f"Hg{i}")
    # line labels: slice 1 low on the side with fewer labels, the others beside their slice, stacked from the top or from the bottom. Rt: 1 = right, 0 = left, 9 = no slice
    for i in ids[1:]:
        k[f"Od{i}"] = tot(lambda j: yes(f"{C}V{j} > 0"), range(2, i + 1))                       # 1 = the first slice after the main one
        k[f"Rt{i}"] = f"({C}V{i} > 0) and ((Od{i} > Lf) and 1 or 0) or 9"
        k[f"Up{i}"] = yes(f"math.cos(math.rad(An{i} + Th{i}/2)) >= 0")
    # clockwise the slices come up the left side first, then down the right one. Lf: how many get their label on the left; at most 4 labels on a side, the main one included
    k["Lf"] = "math.max(Cnt - 5, math.min(4, " + tot(lambda i: yes(f"{C}V{i} > 0 and math.sin(math.rad(An{i} + Th{i}/2)) <= 0.0001"), ids[1:]) + "))"
    k["Rt1"] = yes("(" + tot(lambda i: yes(f"Rt{i} == 1"), ids[1:]) + ") <= (" + tot(lambda i: yes(f"Rt{i} == 0"), ids[1:]) + ")")
    k["Yl1"] = "676"
    for i in ids[1:]:
        n = lambda only, side, up: "(" + tot(lambda j: yes(f"Rt{j} == {side} and Up{j} == {up}"), only) + ")"
        a, b = range(2, i), range(i + 1, N + 1)
        k[f"Yl{i}"] = (f"(Up{i} == 1) and 236 + 150*((Rt{i} == 1) and {n(a, 1, 1)} or {n(b, 0, 1)}) or "
                       f"676 - 150*({yes(f'Rt{i} == Rt1')} + ((Rt{i} == 1) and {n(b, 1, 0)} or {n(a, 0, 0)}))")
    k["Rs"] = "math.min(1, Pitch/82)"                              # 6 rows or more: smaller text
    for i in ids:
        k[f"Dm{i}"] = f"1 - 0.58*Hm*(1 - Hg{i})"
        # round corners need room: thin slices get smaller ones
        k[f"Rq{i}"] = f"math.max(0, math.min(9, 0.6*(((Mode == 0) and 120 or R0)*math.min(1.5, (To{i} - As{i})*0.0087266) - 3.5)))"
        k[f"Sg{i}"], k[f"Xt{i}"] = f"(Rt{i} == 1) and 1 or (0 - 1)", f"(Rt{i} == 1) and 1630 or 290"
        k[f"Al{i}"] = f"math.rad(An{i} + Th{i}/2)" if i > 1 else "math.rad(180 - Sg1*math.min(58, Th1*0.32))"
        now = f"(As{i} + (Al{i}*57.29578 - An{i})/math.max(0.0001, Th{i})*(To{i} - As{i}))/57.29578"      # the same spot of the slice where the slice is right now
        k[f"Xf{i}"], k[f"Yf{i}"] = f"Cx + Rd*math.sin(Al{i})", f"{CY} - Rd*math.cos(Al{i})"      # the dot when the pie has stopped: the corner is placed from it
        k[f"Am{i}"] = now
        k[f"Xd{i}"], k[f"Yd{i}"] = f"Cx + Rd*math.sin(Am{i})", f"{CY} - Rd*math.cos(Am{i})"      # the dot rides on its slice while the pie turns (user, 2026-12-27)
        k[f"Xe{i}"] = f"Xf{i} + Sg{i}*math.max(24, math.abs(Yf{i} - Yl{i})*0.62, (math.abs(Yf{i} - Yl{i}) > 70) and Sg{i}*(Cx - Xf{i}) + math.sqrt(math.max(0, {(R + 14)**2} - (Yl{i} - {CY})^2)) or 0)"          # a label far from its slice: the line goes round the pie, not across it
        k[f"La{i}"] = f"math.sqrt((Xe{i} - Xd{i})^2 + (Yl{i} - Yd{i})^2)"
        k[f"Lt{i}"] = f"Ln{i}*(La{i} + math.abs(Xt{i} - Xe{i}))"                                      # how much of the line is drawn
        k[f"Pa{i}"], k[f"Pb{i}"] = f"math.min(La{i}, Lt{i})", f"math.max(0, Lt{i} - La{i})"
        k[f"Ys{i}"] = f"{CY} + Pitch*({tot(lambda j: yes(f'{C}V{j} > 0'), range(1, i))} - (Cnt - 1)/2)"
        # sizes of the name and the number
        f1, f2, gr = (50, 58, .2) if i > 1 else (48, 72, .1)
        # the size is the user's: never made smaller to fit, what does not fit is cut off (user, 2026-12-27)
        k[f"Fa{i}"] = f"{C}NameZ*((List > 0) and 48*Rs*(1 + 0.13*Hg{i}) or {f1}*(1 + {gr}*Hg{i}))"
        k[f"Fb{i}"] = f"{C}ValueZ*((List > 0) and 54*Rs*(1 + 0.13*Hg{i}) or {f2}*(1 + {gr}*Hg{i}))"
        k[f"Nr{i}"] = f"(List > 0) and 1588 - Fb{i}*{WFUN}(string.format(\"%.\" .. math.floor({C}Dec + 0.5) .. \"f%%\", {C}V{i})) or 0"          # list: the name ends where the number starts
    k["TopIn"] = "Hm*Sw1"                                         # the bright row shows only while a slice is highlighted (user, 2026-12-27)
    k["Yr"] = "({" + ", ".join(f"Ys{i}" for i in ids) + "})[Sel]"

    # ================= pie, cols 8-15, on its own tile
    lx = lambda e: f"(({e}) - {OX})/{TW}"
    ly = lambda e: f"1 - (({e}) - {OY})/{TH_}"
    a = g.empty("PieTile", 15, -12, PT, PT)
    # round corners: every slice is shrunk and grown again by Rq. In a full pie that would open a hole in the middle, so the points come back from the sharp shape there
    tip = g.mask("Tip", "Ellipse", 12, -12, PT, PT, Width=E(f"({K}Mode == 0) and {220 / PT:.6f} or 0", 0), Height=E(f"({K}Mode == 0) and {220 / PT:.6f} or 0", 0))
    for i in ids:
        r, a0 = 6 * i - 17, a
        q, hg, s = f"{K}Rq{i}", f"{K}Hg{i}", str(i)
        ro, ri = f"({R} + 24*{hg})", f"(({K}R0 > 0) and {K}R0 - 4*{hg} or 0)"
        arc = g.mask("Arc" + s, "Ellipse", 8, r, PT, PT, Width=E(f"({ro} + {ri})/{PT}", .5), Height=E(f"({ro} + {ri})/{PT}", .5), Solid=V(0), CapStyle=V(0),
                     BorderWidth=E(f"({ro} - {ri})/{PT}", .1), WriteLength=E(f"({K}To{i} - {K}As{i})/360", 1), WritePosition=E(f"((90 - {K}To{i})/360) % 1"))
        m = arc
        for t, c, e in (("a", 9, "As"), ("b", 10, "To")):              # the gap: 7 px between slices
            d = f"math.rad({K}{e}{i})"
            m = g.mask("Gap" + t + s, "Rectangle", c, r, PT, PT, PaintMode=fuid("Subtract"), Width=E(f"({K}Cnt > 1) and {300 / PT:.6f} or 0", .5), Height=V(round(7 / PT, 6)),
                       Center=E(f"Point(0.5 + {150 / PT:.6f}*math.sin({d}), 0.5 + {150 / PT:.6f}*math.cos({d}))", "{ 0.5, 0.5 }"), Angle=E(f"90 - {K}{e}{i}"), EffectMask=L(m, "Mask"))
        w = g.bg("Shape" + s, 11, r, PT, PT, TopLeftRed=V(1), TopLeftGreen=V(1), TopLeftBlue=V(1), EffectMask=L(m, "Mask"))
        grow = lambda n, col, row, src, by: g.tool(n + s, "ErodeDilate", col, row, Input=L(src), Filter=V(3), XAmount=E(f"{by}/{PT}"))
        rd = g.merge("TipM" + s, 13, r + 1, grow("Round", 13, r, grow("Shrink", 12, r, w, f"0 - {q}"), q), w, EffectMask=L(tip, "Mask"))
        c = g.bg("Slice" + s, 14, r + 4, PT, PT, EffectMask=L(rd))
        for n, b in RGB:                                          # a highlighted slice only grows and takes the main slice's colour, no gold edge (user, 2026-12-27); the others sink towards the ground
            g.tools[c]["inputs"]["TopLeft" + n] = E(f"{C}Bk{b} + ({C}S{i}{b} + ({C}S1{b} - {C}S{i}{b})*{hg} - {C}Bk{b})*{K}Dm{i}")
        a = gate(g, "SliceOn" + s, r + 5, a0, g.merge("SliceM" + s, 15, r + 4, a, c, Blend=E(f"math.min(1, ({K}To{i} - {K}As{i})/math.max(0.001, math.min(6, {K}Th{i})))", 1)), f"{C}V{i} > 0", 15)
    pie = a

    # ================= content, cols 17-21
    rect = lambda name, c, r, x, y, w, h, rad=None, **kw: g.mask(name, "Rectangle", c, r, TW, TH_, Center=E(f"Point({lx(x)}, {ly(y)})", "{ 0.5, 0.5 }"), Width=E(f"({w})/{TW}"), Height=E(f"({h})/{TH_}"),
                                                                **(dict(CornerRadius=V(rad)) if rad else {}), **kw)
    o = nothing = g.empty("Content", 21, 0, TW, TH_)
    # list: the bright row, thin lines between the rows
    row = g.bg("RowEdge", 20, 1, TW, TH_, "Li", EffectMask=L(rect("RowEdgeMask", 19, 1, "1240", K + "Yr", f"791 + 2*{K}Hm", f"{K}Pitch - 3 + 2*{K}Hm", .48), "Mask"))
    row = g.merge("RowEdgeM", 20, 2, row, g.bg("Row", 19, 2, TW, TH_, "Row", EffectMask=L(rect("RowMask", 18, 2, "1240", K + "Yr", "785", f"{K}Pitch - 9", .45), "Mask")))
    o = g.merge("RowM", 21, 2, o, row, Blend=E(f"{K}TopIn"))      # edge and row fade as one, so the gold does not shine through
    m = None
    for i in ids[:-1]:
        m = rect(f"Rule{i}", 17, 4 - N + i, "1240", f"{K}Ys{i} + {K}Pitch/2", f"({C}V{i + 1} > 0) and 728*{K}Ln{i + 1} or 0", f"(math.abs({K}Yr - {K}Ys{i} - {K}Pitch/2) < {K}Pitch/2 + 1) and 2*(1 - {K}TopIn) or 2",
                 **(dict(EffectMask=L(m, "Mask")) if m else {}))
    o = g.merge("RuleM", 21, 4, o, g.bg("Rule", 20, 4, TW, TH_, TopLeftRed=V(1), TopLeftGreen=V(1), TopLeftBlue=V(1), EffectMask=L(m, "Mask")), Blend=V(.2))
    o = g.merge("SwatchEdgeM", 21, 5, o, g.bg("SwatchEdge", 20, 5, TW, TH_, TopLeftRed=V(1), TopLeftGreen=V(1), TopLeftBlue=V(1), EffectMask=L(rect("SwatchEdgeMask", 19, 5, "895", f"{K}Yr + 24*(1 - {K}Sw1)^2", "43", "43", .55), "Mask")), Blend=E(f"{K}TopIn"))
    o = gate(g, "ListOn", 6, nothing, o, f"{K}List > 0", 21)
    o = g.merge("PieM", 21, 6*N - 11, o, pie, E(f"Point({lx(K + 'Cx')}, {ly(str(CY))})", "{ 0.5, 0.5 }"))
    for i in ids:
        r, s, o0 = 6*N - 13 + 4 * i, str(i), o
        q = lambda n: f"{K}{n}{i}"
        th = f"(3.5 + 3*{q('Hg')})"
        # lines: slice to corner, corner to the edge, dot on the slice.  list: the middle one is the colour square
        m = rect("LineA" + s, 17, r, f"{q('Xd')} + ({q('Xe')} - {q('Xd')})/{q('La')}*{q('Pa')}/2", f"{q('Yd')} + ({q('Yl')} - {q('Yd')})/{q('La')}*{q('Pa')}/2", f"({K}List > 0) and 0 or {q('Pa')} + 2", f"({K}List > 0) and 0 or {th}",
                 Angle=E(f"math.deg(math.atan2({q('Yd')} - {q('Yl')}, {q('Xe')} - {q('Xd')}))"))
        m = rect("LineB" + s, 18, r, f"({K}List > 0) and 895 or {q('Xe')} + {q('Sg')}*{q('Pb')}/2", f"({K}List > 0) and {q('Ys')} + 24*(1 - {q('Sw')})^2 or {q('Yl')}", f"({K}List > 0) and 38 or {q('Pb')}", f"({K}List > 0) and 38 or {th}", EffectMask=L(m, "Mask"))
        g.tools[m]["inputs"]["CornerRadius"] = E(f"0.55*{K}List")
        dot = E(f"({K}List > 0) and 0 or 2*(6 + 5*{q('Hg')})*math.min(1, 3*{q('Ln')})/{TW}")
        m = g.mask("Dot" + s, "Ellipse", 19, r, TW, TH_, Center=E(f"Point({lx(q('Xd'))}, {ly(q('Yd'))})", "{ 0.5, 0.5 }"), Width=dot, Height=dot, EffectMask=L(m, "Mask"))
        c = g.bg("Mark" + s, 20, r, TW, TH_, EffectMask=L(m, "Mask"))
        for n, b in RGB:
            g.tools[c]["inputs"]["TopLeft" + n] = E(f"({K}List > 0) and ({C}S{i}{b} + ({C}S1{b} - {C}S{i}{b})*{K}Hg{i}) or 1")
        o = g.merge("MarkM" + s, 21, r, o, c, Blend=E(f"{q('Dm')}*(({K}List > 0) and {q('Sw')} or math.min(1, 20*{q('Ln')}))"))
        right = f"(({K}List == 0 and {q('Rt')} == 1) and 1 or 0)"
        x = f"((({K}List > 0) and 938 - 70*(1 - {q('Si')})^2 or {q('Xt')}) - {OX})"
        t = g.text("Name" + s, 20, r + 1, TW, TH_, "", q("Fa"), x, f"(({K}List > 0) and {q('Ys')} or {q('Yl')} + 2.5 - 0.675*{q('Fa')}) + {q('Ri')} - {OY} + {MID}*{q('Fa')}")
        g.tools[t]["inputs"].update(StyledText=E(f"{C}Name{i}.Value", ""), HorizontalLeftCenterRight=E(f"2*{right} - 1"))
        # the name comes out of its line: nothing of it shows under the line on the way up; tails of letters (J, sara u) may at the very end (user, 2026-12-27)
        clip = rect("NameClip" + s, 19, r + 1, f"({K}List > 0) and (922 + {q('Nr')})/2 or {q('Xt')} - {q('Sg')}*196", f"({K}List > 0) and {OY + TH_/2:g} or {q('Yl')} - 100 + 24*math.max(0, 5*{q('Si')} - 4)", f"({K}List > 0) and math.max(0, {q('Nr')} - 922) or 432", f"({K}List > 0) and {2*TH_} or 200")
        g.tools[t]["inputs"]["EffectMask"] = L(clip, "Mask")
        o = g.merge("NameM" + s, 21, r + 1, o, t, Blend=E(f"{q('Dm')}*{q('Si')}"))
        x = f"((({K}List > 0) and 1604 - 45*(1 - {q('Si')})^2 or {q('Xt')}) - {OX})"
        t = g.text("Value" + s, 20, r + 2, TW, TH_, "", q("Fb"), x, f"(({K}List > 0) and {q('Ys')} or {q('Yl')} + 2 + 0.675*{q('Fb')}) + {q('Ri')} - {OY} + {MID}*{q('Fb')}")
        g.tools[t]["inputs"].update(StyledText=E(f'string.format("%." .. math.floor({C}Dec + 0.5) .. "f%%", {C}V{i}*{q("Si")})', ""), HorizontalLeftCenterRight=E(f"(({K}List > 0 or {q('Rt')} == 1) and 1 or (0 - 1))"),
                                    **{n + "1": E(f"1 + ({C}Nu{b} - 1)*{q('Hg')}", 1) for n, b in RGB})
        o = gate(g, "LabelOn" + s, r + 3, o0, g.merge("ValueM" + s, 21, r + 2, o, t, Blend=E(f"{q('Dm')}*{q('Si')}")), f"{q('Ln')} > 0", 21)
    # list: while the pie moves away the list is behind it
    at = E(f"Point({lx(K + 'Cx')}, {ly(str(CY))})", "{ 0.5, 0.5 }")
    disc = g.bg("Behind", 20, 6*N + 23, TW, TH_, TopLeftAlpha=V(1), EffectMask=L(g.mask("BehindMask", "Ellipse", 19, 6*N + 23, TW, TH_, Center=at, Width=V(round(2*R/TW, 6)), Height=V(round(2*R/TW, 6))), "Mask"))
    cut = g.merge("BehindCut", 21, 6*N + 23, disc, o, Operator=fuid("Held Out"))          # nothing of the list inside the pie's circle, not even in the gaps
    o = gate(g, "PieOverOn", 6*N + 25, o, g.merge("PieOver", 21, 6*N + 24, cut, pie, at), f"{K}List > 0 and {K}Mv < 1 and {K}Ln1 > 0", 21)
    # centre: the picture (a number in the middle was dropped, it only repeated the label: user, 2026-12-27)
    T = 360
    cen = E(f"Point({lx(K + 'Cx')}, {ly(str(CY))})", "{ 0.5, 0.5 }")
    LOW = 10*(N - 6)                                              # rows below the labels, for more than 6 slices
    b = g.bg("PicBack", 18, 57 + LOW, T, T, "Pic")
    slot = g.tool("Picture", "Dissolve", 18, 58 + LOW, Background=L(g.empty("NoPicture", 17, 58 + LOW, 64, 64)), Mix=V(1))
    b = g.merge("PicPlace", 19, 58 + LOW, b, slot, E(f"Point(0.5 + ({C}PicC.X - 0.5)*{W}/{T}, 0.5 + ({C}PicC.Y - 0.5)*{H}/{T})", "{ 0.5, 0.5 }"), Size=E(f"344*{C}Zoom/Foreground.Width", .336))
    b = g.merge("PicRound", 20, 59 + LOW, g.empty("PicTile", 20, 57 + LOW, T, T), b, EffectMask=L(g.mask("PicMask", "Ellipse", 19, 59 + LOW, T, T, Width=V(344 / T), Height=V(344 / T)), "Mask"))
    pin, back = f"{K}Pin", f"({K}Pin - 1)"                        # pops a little too large, then settles
    o = gate(g, "PictureOn", 60 + LOW, o, g.merge("PictureM", 21, 59 + LOW, o, b, cen, Blend=E(f"math.min(1, 3*{pin})"), Size=E(f"math.max(0.01, 1 + 2.7*{back}^3 + 1.7*{back}^2)", 1)), f"{pin} > 0", 21)
    o = gate(g, "PieOn", 61 + LOW, nothing, o, f"{K}Turn > 0 or {pin} > 0", 21)

    # ================= main line
    Rw = 63 + LOW
    pg = g.merge("PageM", 21, Rw, g.empty("Page", 20, Rw), o, (OX + TW / 2) / W, 1 - (OY + TH_ / 2) / H)
    out = g.empty("Out", 23, Rw - 1)
    pg = g.merge("Place", 23, Rw, out, pg, E(f"Point({C}Center.X, {C}Center.Y)", PT_()))
    pg = gate(g, "Show", Rw, out, pg, f"{C}Visibility > 0", 24)          # closed: nothing is computed
    k = {n: E(e) for n, e in k.items()}
    g.tools["PC_Calc"] = dict(type="RectangleMask", pos=(-3 * DX, 0), inputs=dict(MaskWidth=V(64), MaskHeight=V(64), PixelAspect=raw("{ 1, 1 }"), UseFrameFormatSettings=V(0), **k),
                              controls={n: slider(n, 0, 0, 640, page="Calc", amin=-1e6, amax=1e6) for n in k})
    once = ("PC_Ctrl", "PC_Calc")
    cost(g.tools, "PC_Calc", once)
    return g.done(NAME + ".setting", "PieChart_v3", [("PC_Picture", "Foreground", "Picture"), ("PC_Place", "EffectMask", "Mask")], pg, once=once)


PIC = os.path.abspath(os.path.join(HERE, "..", "..", "style-research", "pie", "source", "port.png"))
GAME = os.path.abspath(os.path.join(HERE, "..", "..", "style-research", "info-box", "final-A", "source", "gf", "g95.png"))
KEYS = {"Visibility": [(8, 0), (128, 1), (212, 1), (247, 0)], "HL": [(134, 0), (146, 1), (156, 1), (168, 0), (172, 0), (184, 1), (194, 1), (206, 0)], "HLN": [(169, 1), (170, 3)]}
SHOT = {"Zoom": 2.49, "PicC": "{ 0.52135, 0.00648 }"}          # frames the demo picture like the design


DEMO_SET = {**{f"Name{i}": n for i, (n, v) in enumerate(DEMO, 1)}, **{f"V{i}": v for i, (n, v) in enumerate(DEMO, 1)}}


def page():
    """Pie_Chart_Test.setting: the Group over a still of a game, with the demo texts, picture and keys at 60 fps (250 frames)"""
    s = open(os.path.join(HERE, NAME + ".setting"), encoding="utf-8").read()
    s = s[s.index("\t\tPieChart_v3 = GroupOperator"):s.rindex("\n\t},")].rstrip()
    a = "\t\t\t\tPC_Picture = Dissolve {\n\t\t\t\t\tCtrlWZoom = false,\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {\n"
    assert s.count(a) == 1
    s = s.replace(a, a + '\t\t\t\t\t\tForeground = Input { SourceOp = "Pic_Centre", Source = "Output", },\n')
    for k, v in {**DEMO_SET, **SHOT}.items():
        v = v if str(v).startswith("{") else json.dumps(v, ensure_ascii=False)
        s, n = re.subn(rf'(\t\t\t\t\t\t{k} = Input \{{ Value = )("(?:[^"\\]|\\.)*"|[-\d.]+|\{{[^}}]*\}}),', lambda m: m[1] + v + ",", s, count=1); assert n == 1, k
    for k, ks in KEYS.items():
        s, n = re.subn(rf"(\t\t\t\t\t\t{k} = Input \{{) Value = [-\d.]+, \}}", rf'\g<1> SourceOp = "PC_{k}Keys", Source = "Value", }}', s, count=1); assert n == 1, k
        s = s.replace("\t\t\tTools = ordered() {\n", "\t\t\tTools = ordered() {\n" + keys_text(f"PC_{k}Keys", ks), 1)
    pics = "\n".join("\n".join(l[2:] for l in loader_text(n, dict(file=f, pos=p))) for n, f, p in (("Pic_Game", GAME, (0, 132)), ("Pic_Centre", PIC, (-220, 0))))
    m = '\t\tPie_Merge = Merge { NameSet = true, Inputs = { Background = Input { SourceOp = "Pic_Game", Source = "Output", }, PerformDepthMerge = Input { Value = 0, }, }, ViewInfo = OperatorInfo { Pos = { 220, 132 } }, },'
    open(os.path.join(HERE, "Pie_Chart_Test.setting"), "w", encoding="utf-8", newline="\n").write("{\n\tTools = ordered() {\n" + pics + "\n" + s + ",\n" + m + "\n\t},\n}\n")


if __name__ == "__main__":
    g = build()
    page()
    if "test" in sys.argv:
        from concurrent.futures import ProcessPoolExecutor
        from PIL import Image
        out = sys.argv[sys.argv.index("test") + 1]
        pic = Image.open(PIC).convert("RGBA")
        z = lambda **k: {**DEMO_SET, **SHOT, **k}
        two = {f"V{i}": v for i, v in enumerate((55, 45, 0, 0, 0, 0), 1)}
        six = {**{f"V{i}": v for i, v in enumerate((34, 22, 18, 14, 8, 4), 1)}, "Name6": "อื่นๆ"}
        eight = {**{f"V{i}": v for i, v in enumerate((31, 18, 14, 11, 9, 7, 6, 4), 1)}, "Name6": "Light Cone", "Name7": "เซ็ต 4 ชิ้น", "Name8": "อื่นๆ"}
        even = {**eight, **{f"V{i}": 12.5 for i in range(1, 9)}}
        big = {**eight, **{f"V{i}": v for i, v in enumerate((58, 16, 10, 6, 4, 3, 2, 1), 1)}}
        seven = {**eight, "V8": 0}
        thin = {f"V{i}": v for i, v in enumerate((88, 6, 3, 2, 1, 0), 1)}
        sets = [z(Centre=c, Labels=l) for l in (0, 1) for c in (0, 1)] + [z(Centre=c, Labels=l, HL=1, HLN=3) for l in (0, 1) for c in (0, 1)]
        sets += [z(Visibility=f / 120) for f in (8, 20, 45, 60, 90)] + [z(Labels=1, Visibility=.6), z(HL=.4, HLN=1), z(HL=1), z(Labels=1, HL=.4, HLN=3), z(Labels=1, HL=.7, HLN=3)]
        sets += [z(**two), z(Labels=1, **two), z(**six), z(Labels=1, **six), z(Centre=0, HL=1, HLN=5, **six), z(**thin), z(Centre=0, HL=1, HLN=4, **thin), z(V1=100, V2=0, V3=0, V4=0, V5=0), z(Theme=2), z(Theme=5, Labels=1), z(Theme=8), z(Theme=3, Centre=0)]
        sets += [z(**eight), z(Labels=1, **eight), z(Centre=0, **eight), z(Labels=1, HL=1, HLN=7, **eight), z(**even), z(**big), z(Centre=0, HL=1, HLN=5, **eight), z(**seven), z(Labels=1, **seven), z(HL=1, HLN=3, **even)]
        if "eight" in sys.argv:
            sets = sets[-10:]
        sets = [dict({"PC_PicPlace.Size": 344 * SHOT["Zoom"] / pic.size[0]}, **x) for x in sets]
        if "themes" in sys.argv:
            sets = [dict(sets[0], Theme=t, Labels=t % 2, Centre=1, **eight) for t in range(9)]
        if "few" in sys.argv:
            sets = [sets[i] for i in (1, 7, 17, 20, 23)] + [z(Name1="ชื่อยาวมากๆ ที่เกินพื้นที่แน่นอน", Name2="ชื่อยาวมากๆ ที่เกินพื้นที่แน่นอน", Labels=l) for l in (0, 1)] + [z(NameZ=1.4, ValueZ=.7), z(NameZ=.7, ValueZ=1.3, Labels=1)]
        vals = evaluate(g.tools, "PC_Ctrl", sets, out, pic.size)
        ground = Image.open(GAME).convert("RGB").resize((W, H))
        with ProcessPoolExecutor(6) as ex:
            ims = [over(ground, r) for r in ex.map(render, repeat(g.tools), vals, repeat(g.output), repeat({("PC_Picture", "Foreground"): pic}))]
        for q, a in enumerate(range(0, len(ims), 12)):
            S = Image.new("RGB", (3 * 740, 4 * 400))
            for i, im in enumerate(ims[a:a + 12]):
                S.paste(im.crop((200, 40, 1720, 840)).resize((736, 387)), (i % 3 * 740, i // 3 * 400))
            S.save(os.path.join(out, f"pie_{q}.png"))
        "few" in sys.argv or "themes" in sys.argv or ims[1].save(os.path.join(out, "pie_still.png"))
