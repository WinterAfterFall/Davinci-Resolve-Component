"""Generate macros/BarGraph/V_BarGraph v2.0.setting: the approved vertical graph (reference/graph/vertical-eidolon.png), bars only,
and V_BarGraph Page v2.0.setting: the same graph with background, title, character panel and info panel.
One Group = the whole graph, 1 to 12 bars; picture in the bar, value above, name below. Names VP_*.
Controls, page parts and entrance timing are the ones of gen_h_bar_picture.py: change both together.
  python -X utf8 component/gen_v_bar_picture.py [test DIR [bars | page]]      (bars / page: half of the drawings, so the two can run side by side)
"""
import os
import sys

from group_lib import BASE, E, L, LINE, PT, THEMES, V, checkbox, combo, cost, evaluate, fuid, header, ok, over, pick, point, raw, render, slider, textbox
from gen_graph_panels import H, IMG, PICS, RGB, W, Group, page
from gen_h_bar_picture import NAMEGAP, SHADOW, background, pack, pack_page, put_title, title_calc, title_controls
from gen_ability_page import WFUN

N = 12
NAME = "../macros/BarGraph/V_BarGraph v2.0"
PACK = "../macros/BarGraph/V_BarGraph Page v2.0"
C, K = "VP_Ctrl.", "VP_Calc."
TW = 512                            # one bar's own column, full height; the bar stands in its middle
MAXW, RADIUS, FADE = 372, 20, .93   # widest bar, corner, strength of the colour over the foot of the picture
UNIT = .6                           # the unit is smaller than the number
UP, DOWN = 17, 25                   # value above the bar, name below it
DEMO = [("E0", 100), ("E1", 115), ("E2", 133.7), ("E4", 144.2), ("E6", 239.3)] + [("", 0)]*(N - 5)


def build(packed=False):
    g = Group("VP_")
    ids = range(1, N + 1)
    ctl = lambda n, s, p="Controls": g.control(n, s, p)
    ctl("HdrData", header("Data", 5))
    ctl("Bars", slider("Bars", 5, 1, N, integer=True))
    ctl("Decimals", slider("Decimals", 1, 0, 2, integer=True))
    ctl("Unit", textbox("Unit", "%"))
    ctl("MaxValue", slider("Max (0 = auto)", 0, 0, 300, amin=0, amax=1e6))
    ctl("MinValue", slider("Min", 0, 0, 100, amin=0, amax=1e6))
    ctl("HdrLeftMargin", header("Layout (pixels from each edge, 1920 x 1080)", 5))
    for n, l, d, lo, hi in (("LeftMargin", "Left Margin", 765 if packed else 732, 0, W), ("RightMargin", "Right Margin", 40, 0, W), ("TopMargin", "Top Margin", 240 if packed else 202, 0, H), ("BottomMargin", "Bottom Margin", 50, 0, H), ("BarGap", "Padding", 16, 0, 100)):
        ctl(n, slider(l, d, lo, hi))
    ctl("HdrLook", header("Look", 3 if packed else 2))
    ctl("Theme", combo("Theme", [t[0] for t in THEMES]))
    if packed:
        ctl("BgBlend", slider("Background Blend (0 = off)", .9, 0, 1))
    ctl("ShowPic", checkbox("Show Pictures", 1))
    ctl("HdrAnim", header("Animation", 3))
    ctl("Visibility", slider("Visibility (key 0 > 1)", 1, 0, 1))
    ctl("Stagger", slider("Bar Delay", .05, 0, 1))
    ctl("Side", slider("Info Panel (key 0 > 1)", 0, 0, 1))
    ctl("HdrFont", header("Font", 2))
    g.font("Controls", -6, 2)
    for title, items in (
            ("Text Size (pixels)", (("NamePx", "Name", 57, 0, 120), ("ValuePx", "Value", 57, 0, 120))),
            ("Highlight Strength", (("HLWide", "Bar Wider", .18, 0, .5), ("HLText", "Text Bigger", .20, 0, .5), ("HLDim", "Dim Other Bars", .55, 0, 1)))):
        ctl("Hdr" + items[0][0], header(title, len(items)))
        for n, l, d, lo, hi in items:
            ctl(n, slider(l, d, lo, hi))
    for i in ids:
        ctl(f"HdrBar{i}", header(f"Bar {i}", 5), "Bars")
        ctl(f"Name{i}", textbox("Name", f"Name {i}", 2), "Bars")
        ctl(f"Value{i}", slider("Value", DEMO[i - 1][1], 0, 500, amin=0, amax=1e6), "Bars")
        ctl(f"Ord{i}", slider("Order (1 = left)", i, 1, N, amin=0, amax=N + 1), "Bars")
        ctl(f"HL{i}", slider("Highlight (0 > 1)", 0, 0, 1), "Bars")
        ctl(f"Col{i}", combo("Colour", ["Same as Graph"] + [t[0] for t in THEMES]), "Bars")
    if packed:
        title_controls(g)
    for i in ids:
        ctl(f"HdrPic{i}", header(f"Bar {i}", 2), "Pictures")
        ctl(f"Zoom{i}", slider("Pic Zoom", 1, .8, 4, amin=.1, amax=20), "Pictures")
        ctl(f"PC{i}", point("Pic Center"), "Pictures")
    for j, b in enumerate("RGB"):
        g.calc("Lo" + b, pick([ok(.35, c * .62, h)[j] for _, h, c, _ in THEMES]))
        g.calc("Hi" + b, pick([ok(.515, c * 1.04, h)[j] for _, h, c, _ in THEMES]))
        g.calc("Au" + b, pick([(ok(.88, .004, 275) if n == "Silver" else ok(.88, .09, 86))[j] for n, _, _, _ in THEMES]))
    hi = {b: "({" + ", ".join(f"{ok(.515, c * 1.04, h)[j]:g}" for _, h, c, _ in THEMES) + "})" for j, b in enumerate("RGB")}

    # ---- numbers (see gen_h_bar_picture: each expression reads only what it needs, a hidden bar stops at the first comparison)
    NN = f"local n = math.floor({C}Bars + 0.5) "
    LS = lambda n, none="0", end="": "{" + ", ".join(f"(n >= {i}) and {C}{n}{i}{end} or {none}" for i in ids) + "}"
    LIT = lambda i: f"local u = math.min(1, math.max(0, {C}HL{i})) local h = u*u*(3 - 2*u) "
    LITS = f"local h, o = {LS('HL')}, {LS('Ord')} for j = 1, n do local u = math.min(1, math.max(0, h[j])) h[j] = u*u*(3 - 2*u) end "
    VAL = f"local v, hi, lo = {LS('Value')}, 0.0001, 1e9 for j = 1, n do hi = math.max(hi, v[j]) lo = math.min(lo, v[j]) end "
    PITCH = NN + f"local bw = math.min({MAXW}, ({W} - {C}LeftMargin - {C}RightMargin - {C}BarGap*(n - 1))/n) "
    NL = '" .. string.char(10) .. "'
    seen = f"({C}Visibility*1.263158 - 0.263158)" if packed else f"{C}Visibility"
    fn = lambda pre, r: f"(function() {pre}return {r} end)()"
    num = lambda x: f'string.format("%." .. math.floor({C}Decimals + 0.5) .. "f", {x})'
    k = {}
    k["X"] = f"{C}LeftMargin - 640*(1 - (1 - math.min(1, {C}Side*1.48))^4)"
    k["BW"] = fn(PITCH, "bw")
    # one text size for all bars: the widest one still fits its column
    k["NP"] = fn(PITCH + f"local m, t = 0.1, {LS('Name', chr(34)*2, '.Value')} for j = 1, n do for s in string.gmatch(t[j], \"[^{NL}]+\") do m = math.max(m, {WFUN}(s)) end end ", f"math.max(1, math.min({C}NamePx, 0.95*(bw + {C}BarGap)/m))")
    k["VS"] = fn(PITCH + f"local m, t = 0.1, {LS('Value')} for j = 1, n do m = math.max(m, {WFUN}({num('t[j]')})) end m = m + {UNIT}*{WFUN}({C}Unit.Value) ", f"math.max(1, math.min({C}ValuePx, 0.95*(bw + {C}BarGap)/m))")
    # the foot of the bars leaves room for the name with the most lines; no names = no room
    k["BY"] = fn(NN + f"local m, t = 0, {LS('Name', chr(34)*2, '.Value')} for j = 1, n do if t[j] ~= \"\" then local _, c = string.gsub(t[j], string.char(10), \"\") m = math.max(m, c + 1) end end ",
                 f"{H} - {C}BottomMargin - ((m > 0) and {DOWN} + VP_Calc.NP*(0.75 + {LINE * NAMEGAP:.4f}*(m - 1)) or 0)")
    k["MH"] = f"math.max(1, VP_Calc.BY - {C}TopMargin - {UP} - 0.75*VP_Calc.VS)"
    for i in ids:
        eye = f"local p = math.min(1, math.max(0, {seen}*(1 + {C}Stagger*(n - 1)) - {C}Stagger*({C}Ord{i} - 1))) "
        k[f"P{i}"], k[f"Gr{i}"], k[f"S{i}"] = fn(NN + eye, "p"), fn(NN + eye, "p*p*(3 - 2*p)"), fn(LIT(i), "h")
        k[f"T{i}"] = fn(NN + LIT(i) + VAL, f"math.max(h, (hi > lo) and math.min(1, math.max(0, (v[{i}] - lo)/(hi - lo))) or 1)")
        k[f"Hf{i}"] = fn(NN + VAL + f"local top = ({C}MaxValue > 0) and {C}MaxValue or hi ", f"math.max(8, VP_Calc.MH*math.min(1, math.max(0, (v[{i}] - {C}MinValue)/math.max(0.0001, top - {C}MinValue))))")
        k[f"Hp{i}"] = f"VP_Calc.Hf{i}*VP_Calc.Gr{i}"
        k[f"Wp{i}"] = fn(LIT(i), f"VP_Calc.BW*(1 + {C}HLWide*h)")
        # centre from the left edge of the graph; a lit bar pushes the others 18 px away, the last one grows mostly inwards so it stays off the screen edge
        k[f"Xp{i}"] = fn(PITCH + LITS + f"local s = 0 for j = 1, n do if j ~= {i} then s = s + h[j]*math.min(1, math.max(-1, o[{i}] - o[j])) end end ",
                         f"({W} - {C}LeftMargin - {C}RightMargin)/2 + (bw + {C}BarGap)*(o[{i}] - (n + 1)/2) + 18*s - ((n > 1) and 0.28*bw*{C}HLWide*h[{i}]*math.min(1, math.max(0, o[{i}] - n + 1)) or 0)")
        k[f"Tk{i}"] = fn(LIT(i), f"1 + {C}HLText*h")
        for n, idle in (("P", 0), ("Gr", 0), ("S", 0), ("T", 0), ("Hf", 8), ("Hp", 0), ("Wp", 100), ("Xp", 0), ("Tk", 1)):
            k[n + str(i)] = f"({C}Bars < {i} - 0.5) and {idle} or {k[n + str(i)]}"
    if packed:
        title_calc(g, k)
    for q, e in k.items():
        k[q] = E(e)
    g.tools["VP_Calc"] = dict(type="RectangleMask", pos=(-3 * 110, 0), inputs=dict(MaskWidth=V(64), MaskHeight=V(64), PixelAspect=raw("{ 1, 1 }"), UseFrameFormatSettings=V(0), **k),
                              controls={q: slider(q, 0, 0, 1000, page="Calc", amin=-1e6, amax=1e6) for q in k})

    # ---- one column of nodes per bar, the main line below
    none = g.empty("NoPicture", -3, 2, 64, 64)
    prev = g.empty("Canvas", -3, 18)
    if packed:
        prev = background(g, prev)
    for i in ids:
        x, s = (i - 1) * 6, str(i)
        q = lambda n: f"{K}{n}{i}"
        tw = E(f"({C}Bars >= {i} - 0.5) and {TW} or 1", TW)
        foot = f"({H} - {K}BY)"
        colour = {"TopLeft" + n: E(f"({C}Col{i} > 0.5) and {hi[b]}[math.floor({C}Col{i} + 0.5)] or {C}Lo{b} + ({C}Hi{b} - {C}Lo{b})*{q('T')}") for n, b in RGB}
        shape = g.mask("Bar" + s, "Rectangle", x + 1, 0, TW, H, Center=E(f"Point(0.5, ({foot} + {q('Hp')}/2)/{H})", "{ 0.5, 0.5 }"), Width=E(f"{q('Wp')}/{TW}"), Height=E(f"{q('Hp')}/{H}"),
                       CornerRadius=E(f"math.min(1, {2 * RADIUS}/math.max(1, math.min({q('Wp')}, {q('Hp')})))"))
        g.tools[shape]["inputs"]["MaskWidth"] = tw
        o = g.bg("Fill" + s, x + 2, 0, tw, H, EffectMask=L(shape, "Mask"), **colour)
        # picture: 1 = 80 % of its width shows, or its full height on a high bar; it stands still while the bar grows, and fades in together with the name
        named = f"math.min(1, math.max(0, {q('P')}*3.7 - 1.41))"
        slot = g.tool("Slot" + s, "Dissolve", x + 1, 2, Background=L(none), Mix=V(1))
        o = g.merge("PicM" + s, x + 2, 2, o, slot, E(f"Point(0.5 + ({C}PC{i}.X - 0.5)*{q('Wp')}/{TW}, ({foot} + {q('Hf')}*{C}PC{i}.Y)/{H})", "{ 0.5, 0.5 }"),
                    Size=E(f"math.max({q('Wp')}/(0.8*Foreground.Width), {q('Hf')}/Foreground.Height)*{C}Zoom{i}", 1), Operator=fuid("Atop"), Blend=E(f"({C}ShowPic > 0.5) and {named} or 0", 1))
        # the bar's colour over the foot of the picture
        m = g.bg("FadeMask" + s, x, 4, tw, 160, Type=fuid("Vertical"), TopLeftAlpha=V(0), BottomLeftAlpha=V(FADE))
        f = g.bg("Fade" + s, x + 1, 4, tw, 160, EffectMask=L(m), **colour)
        o = g.merge("FadeM" + s, x + 2, 4, o, f, E(f"Point(0.5, ({foot} + 80)/{H})", "{ 0.5, 0.183333 }"), Operator=fuid("Atop"))
        # name: first line below the bar, more lines go down
        px = f"{K}NP*{q('Tk')}"
        rows = f"string.len(string.gsub({C}Name{i}.Value, \"[^{NL}]\", \"\"))"
        t = g.text("Name" + s, x + 1, 8, TW, H, "", px, f"{TW / 2:g}", f"{K}BY + {DOWN} + {px}*({.714 - BASE:.4f} + {LINE * NAMEGAP / 2:.4f}*{rows})", left=False)
        g.tools[t]["inputs"].update(Width=tw, StyledText=E(f"{C}Name{i}.Value", ""), LineSpacing=V(NAMEGAP))
        o = g.merge("NameM" + s, x + 2, 8, o, t, Blend=E(named, 1))
        # value: number and unit are two texts because the unit is smaller, centred as one
        px, now = f"{K}VS*{q('Tk')}", num(f"{C}Value{i}*{q('Gr')}")
        gold = {n + "1": E(f"1 + ({C}Au{b} - 1)*{q('S')}", 1) for n, b in RGB}
        wide = f"local a, b = {WFUN}({now}), {UNIT}*{WFUN}({C}Unit.Value) "
        late = E(f"math.min(1, math.max(0, {q('P')}*3.85 - 2.39))", 1)
        for r, n, z, txt, at in ((10, "Value", px, now, "0 - (a + b)/2"), (12, "Unit", f"{UNIT}*{px}", f"{C}Unit.Value", "(a - b)/2")):
            t = g.text(n + s, x + 1, r, TW, H, "", z, f"{TW / 2:g} + {px}*{fn(wide, at)}", f"{K}BY - {q('Hp')} - {UP} - {BASE}*{z}")
            g.tools[t]["inputs"].update(Width=tw, StyledText=E(txt, ""), **gold)
            o = g.merge(n + "M" + s, x + 2, r, o, t, Blend=late)
        # hard shadow as on the horizontal bars, never larger than there; the finished bar moves up and left on it, M{i} moves the column back
        drop = f"{SHADOW:.5f}*math.min(108, {q('Wp')})"
        sh = g.bg("Shadow" + s, x + 1, 14, tw, H, EffectMask=L(shape, "Mask"))
        o = g.merge("ShadowM" + s, x + 2, 14, sh, o, E(f"Point(0.5 - {drop}/{TW}, 0.5 + {drop}/{H})", "{ 0.491, 0.504 }"))
        dim = fn(NN + f"local m, s, h = 0, 0, {LS('HL')} for j = 1, n do local u = math.min(1, math.max(0, h[j])) u = u*u*(3 - 2*u) if j == {i} then s = u else m = math.max(m, u) end end ", f"1 - {C}HLDim*m*(1 - s)")
        o = g.tool("On" + s, "Dissolve", x + 2, 16, Background=L(none), Foreground=L(o), Mix=E(f"({C}Bars >= {i} - 0.5) and 1 or 0", 1))
        prev = g.merge(f"M{i}", x + 2, 18, prev, o, E(f"Point(({K}X + {q('Xp')} + {drop})/{W}, 0.5 - {drop}/{H})", "{ 0.5, 0.5 }"), Blend=E(f"({C}Bars >= {i} - 0.5) and math.min(1, {q('P')}*6)*{dim} or 0", 1))
    if packed:
        prev = put_title(g, prev, 6 * N - 2)
    mains = [(f"VP_Slot{i}", "Foreground", f"Bar {i} Picture") for i in ids]
    if packed:
        return pack(g, mains, prev, PACK, "V_BarGraph_Page_v2")
    cost(g.tools, "VP_Calc")
    return g.done(NAME + ".setting", "V_BarGraph_v2", mains, prev)


SHOT = {"Zoom1": 2.27, "PC1": PT(.657, -.64), "Zoom2": 2.1, "PC2": PT(.1, .3), "Zoom3": 2.15, "PC3": PT(.62, .6), "Zoom4": 1.9, "PC4": PT(.45, .5), "Zoom5": 1.75, "PC5": PT(.1, .5)}      # framing of the demo pictures
REAL = [d[0] for d in DEMO[:5]]
NAMED = {**SHOT, **{f"Name{i}": s for i, s in enumerate(REAL, 1)}}

if __name__ == "__main__":
    g, pk = build(), build(True)
    pics = {f"VP_Slot{i}": PICS[f"VP_B{i}_Slot"] for i in range(1, 6)} | {k: PICS[k] for k in ("GI_Slot", "GC_Slot")}
    fit = {("GI_Ctrl", "Zoom"): 1.412, ("GI_Ctrl", "PC"): PT(.5 - 118 / W, .5 - 5 / H)}
    page("Graph_Page_Test.setting", (NAME, "V_BarGraph_v2", f"VP_M{N}"), pics, [SHOT, {}, {k: v for (_, k), v in fit.items()}],
         [[("Visibility", (0, 0), (95, 1)), ("HL5", (110, 0), (130, 1))], [("Visibility", (0, 0), (60, 1))], [("Open", (140, 0), (205, 1))]], names=REAL)
    pack_page("Graph_PageV_Test.setting", pics, {**{("VP_Ctrl", k): v for k, v in SHOT.items()}, **fit}, [("Visibility", (0, 0), (120, 1)), ("HL5", (150, 0), (170, 1), (200, 1), (220, 0)), ("Side", (235, 0), (298, 1))], REAL, PACK, "V_BarGraph_Page_v2", "VP_")
    if "test" in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        from PIL import Image
        out = sys.argv[sys.argv.index("test") + 1]
        img = lambda k: Image.open(IMG + pics[k][1]).convert("RGBA")
        e = {i: img(f"VP_Slot{i}").resize((1024, 1024)) for i in range(2, 6)}          # the picture of bar 1 has another shape: it is drawn only in the first set, with its own size
        art = {(f"VP_Slot{i}", "Foreground"): p for i, p in e.items()}
        ground = Image.new("RGB", (W, H), (50, 11, 16))

        def sheet(grp, vals, art, name, cols=3):
            with ThreadPoolExecutor(6) as ex:
                ims = list(ex.map(lambda v: over(ground, render(grp.tools, v, grp.output, art)), vals))
            S = Image.new("RGB", (cols * 800, -(-len(ims) // cols) * 450))
            for i, im in enumerate(ims):
                S.paste(im.resize((800, 450)), (i % cols * 800, i // cols * 450))
            S.save(os.path.join(out, name))
            return ims
        few = lambda n, *v: {"Bars": n, **{f"Value{i}": x for i, x in enumerate(v, 1)}}
        part = sys.argv[-1]
        out = os.path.join(out, part) if part in ("bars", "page") else out          # each half has its own folder
        os.makedirs(out, exist_ok=True)
        sets = [{}, {"HL3": 1}, {"HL1": .5, "HL5": .5}, {"Visibility": .25}, {"Visibility": .5}, {"Visibility": .75},
                {"Side": 1, "Theme": 5, "HL5": 1}, {**few(1, 80), "HL1": 1}, {**few(2, 100, 0), "Theme": 3}, {**few(7, 100, 115, 133.7, 144.2, 160, 180, 239.3), "Name6": "E5", "Name7": "E6", "Theme": 8},
                {**few(12, 100, 104, 110, 115, 121, 128, 133.7, 144.2, 150, 170, 200, 239.3), **{f"Name{i}": f"S{i}" for i in range(1, 13)}, "LeftMargin": 60, "HL12": 1},
                {"Name2": "Carve the Moon\nขัด 5", "Name3": "Robin\nLight Cone"}, {"Ord1": 1.35, "Ord2": 1.65}, {"Ord1": 5, "Ord5": 1, "HL5": 1}, {"ShowPic": 0, "Col3": 6, "Unit": " วินาที", "Decimals": 0},
                {"MinValue": 80, "MaxValue": 300, "Unit": "K", "Decimals": 2}, {**{f"Name{i}": "" for i in range(1, 6)}, "Unit": ""}, {"PC5": PT(.8, .5), "Zoom5": 3}]
        if part != "page":
            vals = evaluate(g.tools, "VP_Ctrl", [{**NAMED, **s} for s in sets], out)
            for i, (x, h) in enumerate(((840.4, 292.5), (1073.2, 336.4), (1306, 391.1), (1538.8, 421.8), (1771.6, 700)), 1):
                a = [float(vals[0]["VP_Calc", f"{n}{i}"]) for n in ("Xp", "Hp", "Wp")]
                assert abs(732 + a[0] - x) < .1 and abs(a[1] - h) < 1 and abs(a[2] - 216.8) < .1, (i, a)
            print("5 bars match the design within 1 px")
            ims = sheet(g, vals, art, "v_all.png")
            ref = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference", "graph", "vertical-eidolon.png")).convert("RGB")
            S = Image.new("RGB", (2400, 900)); S.paste(ref.crop((720, 180, 1920, 1080)), (0, 0)); S.paste(ims[0].crop((720, 180, 1920, 1080)), (1200, 0)); S.save(os.path.join(out, "v_cmp.png"))
        if part == "bars":
            sys.exit()
        port, e6 = img("GC_Slot"), img("GI_Slot")
        fix = {"GC_Char.Size": 1638 / port.height, "GI_PicFull.Size": 1080 / min(e6.size) * 1.412, "GI_PicRound.Size": 674 / min(e6.size) * 1.412, **{f"{a}.{b}": v for (a, b), v in fit.items()}}
        sets = [{**NAMED, **fix, **s} for s in ({}, {"Side": 1}, {"Side": .4, "HL5": 1}, {"Theme": 5, "Side": 1, "GI_Ctrl.Circle": 1, "GI_Ctrl.RuleY": .33, "TitleText": "EIDOLON\nบรรทัดสอง", "TopMargin": 380}, {"ShowL": 0, "LeftMargin": 60}, {"Visibility": .25}, {"Visibility": .45}, {"Visibility": .6}, {"Visibility": .8})]
        sheet(pk, evaluate(pk.tools, "VP_Ctrl", sets, out), {**art, ("GC_Slot", "Foreground"): port, ("GI_Slot", "Foreground"): e6}, "v_pack.png")
