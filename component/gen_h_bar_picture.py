"""Generate macros/BarGraph/H_BarGraph v2.0.setting: the approved horizontal graph (reference/graph/horizontal-light-cone.png), bars only.
One Group = the whole graph, 1 to 12 bars; picture in the slanted left end, name, value. Names HP_*.
  python -X utf8 component/gen_h_bar_picture.py [test DIR]
"""
import math
import os
import sys

from group_lib import BASE, E, L, LINE, PT, THEMES, V, checkbox, combo, cost, evaluate, fuid, header, keys_text, loader_text, ok, over, pick, point, raw, render, slider, textbox
from gen_graph_panels import H, HERE, IMG, PICS, RGB, W, Group, character, info, page
from gen_ability_page import MID, WFUN, poly

N = 12
NAME = "../macros/BarGraph/H_BarGraph v2.0"
PACK = "../macros/BarGraph/H_BarGraph Page v2.0"          # the same graph with the character panel and the info panel
C, K = "HP_Ctrl.", "HP_Calc."
TW, TH = 1860, 190                          # one bar's own tile; the bar's lower left corner sits X0 px in, its middle on the tile's middle
SHADOW = .06/math.sqrt(2)        # hard black shadow to the lower right, per axis, times the thickness of the bar: same as DropShadow 45 degrees / 0.06 / blur 0 in H_BarGraph(Pic+Text), measured in Resolve
NAMEGAP = .7        # line spacing of a name with more lines
MAXH = 128          # a bar never gets thicker than this, however few there are
X0, BH, PW, NP = 10, 108, 195, 4            # design height of a bar, width of one picture, most pictures in a bar
SLANT, ROUND = .213, 16                     # the left end leans like the gold line beside the character
DEMO = [("Shine Bright Like Her", 114.5), ("Robin's Signature", 105.5), ("Sparkle's Signature", 102.7), ("Carve the Moon ขัด 5", 102.5), ("Ruan Mei's Signature", 100.5), ("DDD ขัด 5", 100), ("Forever Victual ขัด 5", 95.7)] + [("", 0)]*(N - 7)


def cap(slant):
    """left end of a bar at the design height: slanted (0 = upright), both corners round, square on the right; pixels in the tile"""
    top, bot, lean = TH / 2 - BH / 2, TH / 2 + BH / 2, slant * BH
    pts = [(X0, bot), (X0 + lean, top)]
    out = []
    for p, a, b in ((pts[0], (X0 + 99, bot), pts[1]), (pts[1], pts[0], (X0 + 99, top))):
        u, v = [(lambda d: (d[0] / math.hypot(*d), d[1] / math.hypot(*d)))((q[0] - p[0], q[1] - p[1])) for q in (a, b)]
        t = ROUND / math.tan(math.acos(u[0] * v[0] + u[1] * v[1]) / 2)
        m = (u[0] + v[0], u[1] + v[1]); k = math.hypot(ROUND, t) / math.hypot(*m); c = (p[0] + m[0] * k, p[1] + m[1] * k)
        a0, a1 = [math.atan2(p[1] + w[1] * t - c[1], p[0] + w[0] * t - c[0]) for w in (u, v)]
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c[0] + ROUND * math.cos(a0 + d * j / 8), c[1] + ROUND * math.sin(a0 + d * j / 8)) for j in range(9)]
    return out + [(X0 + 70, top), (X0 + 70, bot)]


def show_picture(g):
    """Runs only when the dropdown is changed in the Inspector. Visibility has to be set on the Group's own inputs (InputN, numbered in the
    order of g.pub), as INPB_IC_Visible; so call this when g.pub is complete"""
    at = {c: j for j, (_, c, *_) in enumerate(g.pub, 1)}
    first, step = at["Zoom1"], 2 * NP + 1
    assert all(at[f"Zoom{i}{e}"] == first + (i - 1) * step + 2 * j and at[f"PC{i}{e}"] == at[f"Zoom{i}{e}"] + 1 for i in range(1, N + 1) for j, e in enumerate(["", "_2", "_3", "_4"]))
    g.ctl["PickPic"]["INPS_ExecuteOnChange"] = (
        f"local g = tool.ParentTool if g then local p = math.floor(tool.PickPic[comp.CurrentTime] + 0.5) for i = 0, {N - 1} do for k = 0, {2 * NP - 1} do "
        f'g["Input" .. ({first} + i*{step} + k)]:SetAttrs({{INPB_IC_Visible = (math.floor(k/2) == p)}}) end end end')


def pack(g, mains, out, path, group, script=None):
    """the graph with a background and both side panels in one Group: one theme, one Visibility key and one Info Panel key drive all three parts"""
    left, right = character(), info()
    C, n0 = g.p + "Ctrl.", g.p
    col = max(t["pos"][0] for t in g.tools.values() if t) // 110 + 6
    for q, dx in ((left, col), (right, col + 24)):
        for n, t in q.tools.items():
            g.tools[n] = dict(t, pos=(t["pos"][0] + dx * 110, t["pos"][1]))
    LC, RC = left.tools["GC_Ctrl"]["inputs"], right.tools["GI_Ctrl"]["inputs"]
    LC["Theme"], RC["Theme"] = E(f"{C}Theme"), E(f"{C}Theme")
    LC["Side"], RC["Open"] = E(f"{C}Side"), E(f"{C}Side")
    LC["Visibility"] = E(f"{C}Visibility", 1)          # timing of the page in % of Visibility: title 17 - 50 (description from 25), panel 0 - 42, character 21 - 62, bars 21 - 100
    start = len(g.pub)
    g.control("HdrLeft", header("Character Panel", 1), "Left Panel")
    g.control("ShowL", checkbox("Show Character Panel", 1), "Left Panel")
    g.pub += [(o, c, "Left Panel", n, d) for o, c, _, n, d in left.pub if c not in ("HdrMain", "Theme", "HdrAnim", "Visibility", "Side")]
    right.tools["GI_Ctrl"]["controls"]["HdrMain"]["LBLC_NumInputs"] = 1
    g.pub += [(o, c, "Info Panel", n, d) for o, c, _, n, d in right.pub if c not in ("Theme", "Open", "HdrFont", "Font", "Style")]
    del g.tools["GI_Font"]          # one font for the whole page
    for t in g.tools.values():
        for d in t.get("inputs", {}).values():
            if "expr" in d:
                d["expr"] = d["expr"].replace("GI_Font.", n0 + "Font.")
    panels, g.pub = g.pub[start:], g.pub[:start]          # tabs: Controls, Bars, Title, Left Panel, Info Panel, Pictures
    at = max(j for j, q in enumerate(g.pub) if q[2] == "Title") + 1
    g.pub[at:at] = panels
    a = g.tool("Left", "Dissolve", col + 9, 16, Background=L(n0 + "NoPicture"), Foreground=L(left.output), Mix=E(f"{C}ShowL", 1))
    out = g.merge("LeftM", col + 9, 18, out, a)
    a = g.tool("Info", "Dissolve", col + 34, 16, Background=L(n0 + "NoPicture"), Foreground=L(right.output), Mix=E(f"({C}Side > 0) and 1 or 0"))       # closed: not computed at all
    out = g.merge("InfoM", col + 34, 18, out, a)
    if script:
        script(g)
    cost(g.tools, n0 + "Calc")
    return g.done(path + ".setting", group, [("GC_Slot", "Foreground", "Character"), ("GI_Slot", "Foreground", "Info Picture")] + mains, out)


def title_controls(g):
    """page title and one line of explanation above the bars"""
    for q, l, s, px, it, gap in (("Title", "Title", "TITLE", 110, 1, .75), ("Sub", "Description", "Description", 44, 0, .9)):
        for n, spec in (("Hdr" + q, header(l, 6)), (q + "Text", textbox("Text", s, 3)), (q + "Px", slider("Size", px, 10, 200, amin=1, amax=500)), (q + "C", point("Center")),
                        (q + "Gold", combo("Colour", ["White", "Gold"])), (q + "It", checkbox("Italic", it)), (q + "Gap", slider("Line Spacing", gap, .3, 2, amin=0, amax=10))):
            g.control(n, spec, "Title")


def title_calc(g, k):
    """size; entrance 0 to 1 in the first part of Visibility"""
    C = g.p + "Ctrl."
    for q, late in (("Title", "*3 - 0.5"), ("Sub", "*4 - 1")):
        k[q + "P"] = f"{C}{q}Px"          # the size is the user's: never made smaller to fit, what does not fit is cut off (user, 2026-12-27)
        k[q + "E"] = f"(function() local p = math.min(1, math.max(0, {C}Visibility{late})) return p*p*(3 - 2*p) end)()"


def background(g, prev):
    """dark theme colour; Blend 0 leaves the page transparent"""
    g.theme(Bg=lambda h, c, l, n: (l * .61, c * .52, h))
    return g.merge("BgM", -2, 18, prev, g.bg("BgColour", -2, 16, W, H, "Bg"), Blend=E(f"{g.p}Ctrl.BgBlend", .9))


def put_title(g, prev, col):
    """starts beside the gold edge, moving with the graph; the first line of the title keeps its place, more lines push the description down"""
    C, K = g.p + "Ctrl.", g.p + "Calc."
    rows = f"string.len(string.gsub({C}%sText.Value, \"[^\" .. string.char(10) .. \"]\", \"\"))"
    push = f"{LINE}*{C}TitleGap*{K}TitleP*{rows % 'Title'}"
    for q, c, dx, base, see in (("Title", col, 43, "137", 1), ("Sub", col + 2, 32, f"197 + {push}", .85)):
        t = g.text(q, c, 16, W, H, "", f"{K}{q}P", f"{K}X + {dx} - 60*(1 - {K}{q}E) + ({C}{q}C.X - 0.5)*{W}",
                   f"{base} - ({C}{q}C.Y - 0.5)*{H} - {K}{q}P*({BASE} - {LINE / 2}*{C}{q}Gap*{rows % q})")
        g.tools[t]["inputs"].update(StyledText=E(f"{C}{q}Text.Value", ""), LineSpacing=E(f"{C}{q}Gap", 1), CharacterShearX=E(f"0 - {SLANT}*{C}{q}It"),
                                    **{n + "1": E(f"({C}{q}Gold > 0.5) and {C}Au{b} or 1", 1) for n, b in RGB})
        prev = g.merge(q + "M", c + 1, 18, prev, t, Blend=E(f"{see}*{K}{q}E", 1))
    return prev


def pack_page(out, pics, frame, keys, names, path=PACK, group="H_BarGraph_Page_v2", p0="HP_"):
    """the pack over a plain ground with sample pictures and demo keys, for testing in Resolve"""
    import re
    s = open(os.path.join(HERE, path + ".setting"), encoding="utf-8").read()
    s = s[s.index(f"\t\t{group} = GroupOperator"):s.rindex("\n\t},")].rstrip()
    files = dict(pics.values())
    body = [x.replace("\t\t\t\t", "\t\t", 1) for j, (n, f) in enumerate(files.items()) for x in loader_text(n, dict(file=(IMG + f), pos=(j * 110 - 110, -99)))]

    def one(p, q, s):
        s, k = re.subn(p, q, s, count=1); assert k == 1, p
        return s
    for slot, (pic, _) in pics.items():
        s = one(rf"(\t\t\t\t{slot} = Dissolve \{{\n.*\n.*\n\t\t\t\t\tInputs = \{{\n)", rf'\g<1>\t\t\t\t\t\tForeground = Input {{ SourceOp = "{pic}", Source = "Output", }},\n', s)
    for (tool, key), v in frame.items():
        i = s.index(f"\t\t\t\t{tool} = "); s = s[:i] + one(rf"(\t\t\t\t\t\t{key} = Input \{{ Value = )(?:[-\d.]+|\{{[^}}]*\}}),", rf"\g<1>{v},", s[i:])
    for j, v in enumerate(names, 1):
        s = one(rf'(\t\t\t\t\t\tName{j} = Input \{{ Value = )"[^"]*"', rf'\g<1>"{v}"', s)
    for key, *ks in keys:
        s = one(rf"(\t\t\t\t\t\t{key} = Input \{{) Value = [-\d.]+, \}}", rf'\g<1> SourceOp = "{p0}{key}Keys", Source = "Value", }}', s)
        s = s.replace("\t\t\tTools = ordered() {\n", "\t\t\tTools = ordered() {\n" + keys_text(f"{p0}{key}Keys", ks), 1)
    size = "Width = Input { Value = 1920, }, Height = Input { Value = 1080, }, UseFrameFormatSettings = Input { Value = 0, }"
    body += [f"\t\tPage_Ground = Background {{ NameSet = true, Inputs = {{ {size}, TopLeftRed = Input {{ Value = 0.196, }}, TopLeftGreen = Input {{ Value = 0.043, }}, TopLeftBlue = Input {{ Value = 0.063, }}, }}, ViewInfo = OperatorInfo {{ Pos = {{ 0, 132 }} }}, }},",
             s + ",", '\t\tPage_Merge = Merge { NameSet = true, Inputs = { Background = Input { SourceOp = "Page_Ground", Source = "Output", }, Foreground = Input { SourceOp = "%sInfoM", Source = "Output", }, PerformDepthMerge = Input { Value = 0, }, }, ViewInfo = OperatorInfo { Pos = { 220, 132 } }, },' % p0]
    s = "{\n\tTools = ordered() {\n" + "\n".join(body) + '\n\t},\n\tActiveTool = "Page_Merge"\n}\n'
    bare = re.sub(r'"(?:[^"\\]|\\.)*"', '""', s); assert bare.count("{") == bare.count("}")
    open(os.path.join(HERE, out), "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", out)


def build(packed=False):
    g = Group("HP_")
    lean = SLANT if packed else 0          # beside the slanted character panel the bars lean with it; the graph on its own is upright
    ids = range(1, N + 1)
    ctl = lambda n, s, p="Controls": g.control(n, s, p)
    ctl("HdrData", header("Data", 5))
    ctl("Bars", slider("Bars", 7, 1, N, integer=True))
    ctl("Decimals", slider("Decimals", 1, 0, 2, integer=True))
    ctl("Unit", textbox("Unit", "%"))
    ctl("MaxValue", slider("Max (0 = auto)", 0, 0, 300, amin=0, amax=1e6))
    ctl("MinValue", slider("Min", 0, 0, 100, amin=0, amax=1e6))
    ctl("HdrLeftMargin", header("Layout (pixels from each edge, 1920 x 1080)", 5))
    for n, l, d, lo, hi in (("LeftMargin", "Left Margin", 765 if packed else 702, 0, W), ("RightMargin", "Right Margin", 40, 0, W), ("TopMargin", "Top Margin", 240 if packed else 190, 0, H), ("BottomMargin", "Bottom Margin", 50, 0, H), ("BarGap", "Padding", 14, 0, 100)):
        ctl(n, slider(l, d, lo, hi))
    ctl("HdrLook", header("Look", 6 if packed else 5))
    ctl("Theme", combo("Theme", [t[0] for t in THEMES]))
    if packed:
        ctl("BgBlend", slider("Background Blend (0 = off)", .9, 0, 1))
    ctl("ShowPic", checkbox("Show Pictures", 1))
    ctl("Pics", slider("Pictures per Bar", 1, 1, NP, integer=True))
    ctl("PicW", slider("Picture Width (0 = auto)", 0, 0, 300, amin=0, amax=1000))
    ctl("NameX", slider("Move Name (pixels)", 0, -600, 600, amin=-2000, amax=2000))
    ctl("HdrAnim", header("Animation", 3))
    ctl("Visibility", slider("Visibility (key 0 > 1)", 1, 0, 1))
    ctl("Stagger", slider("Bar Delay", 0.05, 0, 1))
    ctl("Side", slider("Info Panel (key 0 > 1)", 0, 0, 1))
    ctl("HdrFont", header("Font", 2))
    g.font("Controls", -6, 2)
    for title, items in (
            ("Text Size (pixels)", (("NamePx", "Name", 43, 0, 90), ("ValuePx", "Value", 55, 0, 110))),
            ("Highlight Strength", (("HLThick", "Bar Thicker", .28, 0, .5), ("HLText", "Text Bigger", .20, 0, .5), ("HLDim", "Dim Other Bars", .55, 0, 1)))):
        ctl("Hdr" + items[0][0], header(title, len(items)))
        for n, l, d, lo, hi in items:
            ctl(n, slider(l, d, lo, hi))
    for i in ids:
        ctl(f"HdrBar{i}", header(f"Bar {i}", 5), "Bars")
        ctl(f"Name{i}", textbox("Name", f"Name {i}", 2), "Bars")
        ctl(f"Value{i}", slider("Value", DEMO[i - 1][1], 0, 500, amin=0, amax=1e6), "Bars")
        ctl(f"Ord{i}", slider("Order (1 = top)", i, 1, N, amin=0, amax=N + 1), "Bars")
        ctl(f"HL{i}", slider("Highlight (0 > 1)", 0, 0, 1), "Bars")
        ctl(f"Col{i}", combo("Colour", ["Same as Graph"] + [t[0] for t in THEMES]), "Bars")
    if packed:
        title_controls(g)
    # every picture in one tab, a section per bar; the dropdown picks which picture's sliders are shown (script: show_picture)
    ctl("PickPic", combo("Picture", [f"Picture {j}" for j in range(1, NP + 1)]), "Pictures")
    for i in ids:
        ctl(f"HdrPic{i}", header(f"Bar {i}", 2 * NP), "Pictures")
        for j in range(1, NP + 1):
            e, hide = "" if j == 1 else f"_{j}", {} if j == 1 else dict(IC_Visible=False)          # pictures 2-4 follow picture 1 of the same bar
            g.control(f"Zoom{i}{e}", dict(slider(f"Pic {j} Zoom", 1, .8, 4, amin=.1, amax=20), **hide), "Pictures", expr=None if j == 1 else f"Zoom{i}")
            g.control(f"PC{i}{e}", dict(point(f"Pic {j} Center"), **hide), "Pictures", expr=None if j == 1 else f"Point(PC{i}.X, PC{i}.Y)")
    un = lambda v: max(0, (v - .045) / .955)          # the light on the bar is a layer of its own here
    for j, b in enumerate("RGB"):
        g.calc("Lo" + b, pick([un(ok(.35, c * .62, h)[j]) for _, h, c, _ in THEMES]))
        g.calc("Hi" + b, pick([un(ok(.515, c * 1.04, h)[j]) for _, h, c, _ in THEMES]))
        g.calc("Au" + b, pick([(ok(.88, .004, 275) if n == "Silver" else ok(.88, .09, 86))[j] for n, _, _, _ in THEMES]))

    hi = {b: "({" + ", ".join(f"{un(ok(.515, c * 1.04, h)[j]):g}" for _, h, c, _ in THEMES) + "})" for j, b in enumerate("RGB")}      # colour of a bar with its own theme

    # ---- numbers, straight from the sliders. Fusion runs an expression again each time it is read, and reading a slider is what costs:
    # so each one reads only what it needs, and a hidden bar stops at the first comparison
    NN = f"local n = math.floor({C}Bars + 0.5) "
    LS = lambda n: "{" + ", ".join(f"(n >= {i}) and {C}{n}{i} or 0" for i in ids) + "}"
    LIT = lambda i: f"local u = math.min(1, math.max(0, {C}HL{i})) local h = u*u*(3 - 2*u) "
    BAR = NN + f"local bh = math.min({MAXH}, ({H} - {C}BottomMargin - {C}TopMargin - {C}BarGap*(n - 1))/n) "
    VAL = f"local v, hi, lo = {LS('Value')}, 0.0001, 1e9 for j = 1, n do hi = math.max(hi, v[j]) lo = math.min(lo, v[j]) end "
    seen = f"({C}Visibility*1.263158 - 0.263158)" if packed else f"{C}Visibility"
    EYE = f"local p = math.min(1, math.max(0, {seen}*(1 + {C}Stagger*(n - 1)) - {C}Stagger*({C}Ord%d - 1))) local e = p*p*(3 - 2*p) "
    fn = lambda pre, r: f"(function() {pre}return {r} end)()"
    num = lambda i, x: f'string.format("%." .. math.floor({C}Decimals + 0.5) .. "f", {x}) .. {C}Unit.Value'
    np_ = f"math.floor({C}Pics + 0.5)"
    pw = f"(({C}PicW > 0) and {C}PicW or ({C}Pics > 1.5) and 130 or {PW})"       # one picture; narrower when there are several
    pt = f"({pw}*{np_} + 45)"                                # width of the picture tile
    NX = f"((({C}ShowPic > 0.5) and {pw}*{np_}*(({C}Pics > 1.5) and 1.08 or 1) - 7 or 44) + {C}NameX)"        # where the name starts
    k = {}
    k["X"] = f"{C}LeftMargin - 640*(1 - (1 - math.min(1, {C}Side*1.48))^4)"        # same timing as the first layer of Graph_InfoPanel
    for i in ids:
        eye, lit = EYE % i, LIT(i)
        k[f"P{i}"], k[f"Gr{i}"], k[f"S{i}"] = fn(NN + eye, "p"), fn(NN + eye, "e"), fn(lit, "h")
        k[f"T{i}"] = fn(NN + lit + VAL, f"math.max(h, (hi > lo) and math.min(1, math.max(0, (v[{i}] - lo)/(hi - lo))) or 1)")       # 0 darkest bar, 1 brightest; the lit bar is bright
        k[f"Z{i}"] = fn(BAR + lit, f"bh/{BH}*(1 + {C}HLThick*h)")                                                        # thickness, 1 = design
        k[f"Y{i}"] = fn(BAR + f"local h, o, s = {LS('HL')}, {LS('Ord')}, 0 for j = 1, n do local u = math.min(1, math.max(0, h[j])) h[j] = u*u*(3 - 2*u) "
                        f"if j ~= {i} then s = s + h[j]*math.min(1, math.max(0, (o[{i}] - o[j] + 1)/2)) end end ",      # room made by the lit bars above
                        f"({C}TopMargin + {H} - {C}BottomMargin)/2 + (bh + {C}BarGap)*(o[{i}] - (n + 1)/2) + 18*s + 9*h[{i}]")
        full = (f"local top = ({C}MaxValue > 0) and {C}MaxValue or hi local z = bh/{BH} "
                f"local all = {W} - {C}RightMargin - {C}LeftMargin local len = all if {C}Pics > 1.5 then len = len - 18 - math.min(1.1, z)*(1 + {C}HLText)*{C}ValuePx*{WFUN}({num(0, 'hi')}) end "       # several pictures: every value stands right of its bar
                f"local f = math.max(70*z, len*math.min(1, math.max(0, (v[{i}] - {C}MinValue)/math.max(0.0001, top - {C}MinValue)))) ")
        k[f"W{i}"] = fn(BAR + VAL + eye + full, f"math.min(f, {PW}*z) + (f - math.min(f, {PW}*z))*e")
        # text: value inside the bar; when the name does not leave enough room the value stands outside, right of the bar. the size is the user's: never made smaller to fit, what does not fit is cut off (user, 2026-12-27)
        k[f"Tk{i}"] = fn(BAR + lit, f"math.min(1.1, bh/{BH})*(1 + {C}HLText*h)")
        k[f"Vw{i}"] = f"{C}ValuePx*{WFUN}({num(i, f'{C}Value{i}')})"                     # width at text scale 1
        # the widest line of the name
        k[f"Nw{i}"] = f"(function() local m = 0.1 for s in string.gmatch({C}Name{i}.Value, \"[^\" .. string.char(10) .. \"]+\") do m = math.max(m, {WFUN}(s)) end return m end)()"
        room = BAR + VAL + full + f"local vw, nw, nx, np = Vw{i}, Nw{i}, {NX}, {C}NamePx local t = math.min(1.1, z) local inside = {C}Pics < 1.5 and f - 50 >= ((nx + vw)*(1 + {C}HLText) + np*nw)*t "       # same answer lit or not, so nothing jumps
        k[f"In{i}"] = fn(room, "inside and 1 or 0")
        k[f"Np{i}"] = fn(room + lit + f"local g = 1 + {C}HLText*h np = math.max(1, t*np*math.max(1, math.min(g, ((inside and f or all) - 50 - (nx + vw)*t*g)/(t*np*nw)))) t = t*g ", "np")          # a lit name grows as far as there is room, it never gets smaller than the size that is set
        k[f"Vx{i}"] = fn(room + lit + eye + f"local w = math.min(f, {PW}*z) + (f - math.min(f, {PW}*z))*e local g = 1 + {C}HLText*h np = math.max(1, t*np*math.max(1, math.min(g, ((inside and f or all) - 50 - (nx + vw)*t*g)/(t*np*nw)))) t = t*g "
                                           f"vw = t*vw local a = ({C}Name{i}.Value == \"\") and 0 or nx*t + np*nw + 24 if inside then return math.max(w - 26, a + vw) end ",
                         "math.max(nx*t + vw, math.min(all, math.max(w + 18, a) + vw))")          # a name that is too long is cut, the number stays on the page
        for n, idle in (("P", 0), ("Gr", 0), ("S", 0), ("T", 0), ("Z", 1), ("Y", 540), ("W", 100), ("Tk", 1), ("Vw", 1), ("Nw", 1), ("In", 1), ("Np", 1), ("Vx", 100)):
            k[n + str(i)] = f"({C}Bars < {i} - 0.5) and {idle} or {k[n + str(i)]}"
    if packed:
        title_calc(g, k)
    for q, e in k.items():
        k[q] = E(e)
    g.tools["HP_Calc"] = dict(type="RectangleMask", pos=(-3 * 110, 0), inputs=dict(MaskWidth=V(64), MaskHeight=V(64), PixelAspect=raw("{ 1, 1 }"), UseFrameFormatSettings=V(0), **k),
                              controls={q: slider(q, 0, 0, 1000, page="Calc", amin=-1e6, amax=1e6) for q in k})

    # ---- one column of nodes per bar, the main line below
    none = g.empty("NoPicture", -3, 2, 64, 64)
    slant = math.atan(lean)
    for j in range(1, NP + 1):          # one slanted window per picture, shared by all bars; each runs 2 px under the next so no line shows; a single picture is open on the right and fades instead
        a, b = f"({j - 1}*{pw} + {'0 - 60' if j == 1 else '0'})", f"({j}*{pw} + (({np_} > {j}) and 2 or ({np_} < 2) and 60 or 0))"
        c = g.mask(f"PicCut{j}", "Rectangle", -4, j - 1, PW + 45, BH, Angle=V(-round(math.degrees(slant), 4)), Height=V(3),
                   Center=E(f"Point(({a} + {b})/2/{pt}, 0.5)", "{ 0.5, 0.5 }"), Width=E(f"({b} - {a})*{math.cos(slant):.5f}/{pt}"))
        g.tools[c]["inputs"]["MaskWidth"] = E(pt, PW + 45)
    soft = raw('Gradient { Colors = { [0] = { 1, 1, 1, 1 }, [0.74] = { 1, 1, 1, 1 }, [0.86] = { 0.8, 0.8, 0.8, 0.8 }, [0.95] = { 0.25, 0.25, 0.25, 0.25 }, [1] = { 0, 0, 0, 0 } } }')
    light = raw("Gradient { Colors = { " + ", ".join(f"[{p}] = {{ {a}, {a}, {a}, {a} }}" for p, a in ((0, 0), (.4, .18), (.68, 0), (1, .12))) + " } }")
    prev = g.empty("Canvas", -3, 18)
    if packed:
        prev = background(g, prev)
    end = cap(lean)
    for i in ids:
        x, s = (i - 1) * 6, str(i)
        q = lambda n: f"{K}{n}{i}"
        tw = E(f"({C}Bars >= {i} - 0.5) and {TW} or 1", TW)
        # shape: slanted end + rounded rectangle
        m = g.mask("End" + s, "Polyline", x, 0, tw["value"], TH, Polyline=poly([(a, b) for a, b in end], TW, TH), Size=E(q("Z"), 1),
                   Center=E(f"Point(0.5 + ({X0} - {TW / 2:g})*(1 - {q('Z')})/{TW}, 0.5)", "{ 0.5, 0.5 }"))
        g.tools[m]["inputs"]["MaskWidth"] = tw
        m = g.mask("Bar" + s, "Rectangle", x + 1, 0, TW, TH, Center=E(f"Point(({X0} + 40*{q('Z')} + ({q('W')} - 40*{q('Z')})/2)/{TW}, 0.5)", "{ 0.5, 0.5 }"), Width=E(f"({q('W')} - 40*{q('Z')})/{TW}"),
                   Height=E(f"{BH}*{q('Z')}/{TH}"), CornerRadius=E(f"math.min(1, {2 * ROUND}*{q('Z')}/math.max(1, math.min({q('W')} - 40*{q('Z')}, {BH}*{q('Z')})))"), EffectMask=L(m, "Mask"))
        g.tools[m]["inputs"]["MaskWidth"] = tw
        shape = m
        o = g.bg("Fill" + s, x + 2, 0, tw, TH, EffectMask=L(m, "Mask"))
        for n, b in RGB:
            g.tools[o]["inputs"]["TopLeft" + n] = E(f"({C}Col{i} > 0.5) and {hi[b]}[math.floor({C}Col{i} + 0.5)] or {C}Lo{b} + ({C}Hi{b} - {C}Lo{b})*{q('T')}")
        sh = g.bg("Light" + s, x + 1, 2, tw, TH, Type=fuid("Gradient"), Start=E(f"Point({X0 / TW:.6f}, 0.5)", "{ 0, 0.5 }"), End=E(f"Point(({X0} + {q('W')})/{TW}, 0.5)", "{ 1, 0.5 }"), Gradient=light)
        g.tools[sh]["Colour"] = True
        o = g.merge("LightM" + s, x + 2, 2, o, sh, Operator=fuid("Atop"))
        # picture: fills the left end, fades into the bar
        tile = lambda n, c, r_: g.empty(n + s, c, r_, E(pt, PW + 45), BH)
        pic = tile("PicTile", x, 3)
        for j in range(1, NP + 1):
            e = "" if j == 1 else f"_{j}"
            slot = g.tool("Slot" + s + e, "Dissolve", x - 1, 3 + j, Background=L(none), Mix=V(1))
            pic = g.merge("Pic" + s + e, x, 3 + j, pic, slot, E(f"Point({pw}*({j - 1:g} + {C}PC{i}{e}.X)/{pt}, {C}PC{i}{e}.Y)", "{ 0.4, 0.5 }"),
                          Size=E(f"math.max(({pw} + (({C}Pics > 1.5) and {30 if packed else 0} or 0))/(0.8*Foreground.Width), {BH}/Foreground.Height)*{C}Zoom{i}{e}", 1), EffectMask=L(f"HP_PicCut{j}", "Mask"),
                          Blend=E(f"({np_} >= {j}) and 1 or 0", 1))
        # several pictures: the fade runs square to the slanted end, over its last 28 px
        fade = g.bg("PicFade" + s, x, 8, E(pt, PW + 45), BH, Type=fuid("Gradient"), Start=E(f"Point(({np_} > 1) and ({pw}*{np_} - {BH})/{pt} or 0, ({np_} > 1) and {.5 + lean:g} or 0.5)", "{ 0, 0.5 }"), End=E(f"Point({pw}*{np_}/{pt}, 0.5)", "{ 0.8125, 0.5 }"), Gradient=soft)
        g.tools[fade]["Colour"] = True
        pic = g.merge("PicSoft" + s, x + 1, 8, tile("PicOut", x + 1, 7), pic, EffectMask=L(fade))
        o = g.merge("PicM" + s, x + 2, 8, o, pic, E(f"Point(({X0} + {pt}/2*{q('Z')})/{TW}, 0.5)", "{ 0.1, 0.5 }"), Size=E(q("Z"), 1), Operator=fuid("Atop"), Blend=E(f"({C}ShowPic > 0.5) and 1 or 0", 1))
        named = f"math.min(1, math.max(0, {q('P')}*3.7 - 1.41))"
        g.tools["HP_PicM" + s]["inputs"]["Blend"] = E(f"({C}ShowPic > 0.5) and {named} or 0", 1)          # the picture fades in together with the name
        t = g.text("Name" + s, x + 1, 10, TW, TH, "", q("Np"), f"{X0} + {NX}*{q('Tk')}", f"{TH / 2:g} + {MID}*{q('Np')}")
        g.tools[t]["inputs"].update(Width=tw, StyledText=E(f"{C}Name{i}.Value", ""), LineSpacing=V(NAMEGAP))
        # the name is cut off at the bar's height and where the number starts
        edge = f"({q('Vx')} - {q('Tk')}*{q('Vw')} - 12)"
        cut = g.mask("NameClip" + s, "Rectangle", x, 10, TW, TH, Center=E(f"Point(({X0} + {edge}/2)/{TW}, 0.5)", "{ 0.5, 0.5 }"), Width=E(f"math.max(0, {edge})/{TW}", 1), Height=E(f"{BH}*{q('Z')}/{TH}", .57))
        g.tools[cut]["inputs"]["MaskWidth"] = tw
        o = g.merge("NameM" + s, x + 2, 10, o, t, Blend=E(named, 1), EffectMask=L(cut, "Mask"))
        px = f"{q('Tk')}*{C}ValuePx"
        t = g.text("Value" + s, x + 1, 12, TW, TH, "", px, f"{X0} + {q('Vx')}", f"{TH / 2:g} + {MID}*{px}")
        g.tools[t]["inputs"].update(Width=tw, HorizontalLeftCenterRight=V(1), StyledText=E(num(i, f"{C}Value{i}*{q('Gr')}"), ""),
                                    **{n + "1": E(f"1 + ({C}Au{b} - 1)*{q('S')}", 1) for n, b in RGB})
        o = g.merge("ValueM" + s, x + 2, 12, o, t, Blend=E(f"math.min(1, math.max(0, {q('P')}*3.85 - 2.39))", 1))
        # the shadow keeps the place in the tile and the finished bar moves up and left on it; M{i} moves the whole tile back
        drop = f"{BH * SHADOW:.4f}*{q('Z')}"
        sh = g.bg("Shadow" + s, x + 1, 14, tw, TH, EffectMask=L(shape, "Mask"))
        o = g.merge("ShadowM" + s, x + 2, 14, sh, o, E(f"Point(0.5 - {drop}/{TW}, 0.5 + {drop}/{TH})", "{ 0.4975, 0.524 }"))
        dim = fn(NN + f"local m, s, h = 0, 0, {LS('HL')} for j = 1, n do local u = math.min(1, math.max(0, h[j])) u = u*u*(3 - 2*u) if j == {i} then s = u else m = math.max(m, u) end end ", f"1 - {C}HLDim*m*(1 - s)")
        # Mix 0 makes Fusion skip everything above it: a hidden bar then costs almost nothing (measured: 2 of 12 bars 607 > 234 ms a frame)
        o = g.tool("On" + s, "Dissolve", x + 2, 16, Background=L(none), Foreground=L(o), Mix=E(f"({C}Bars >= {i} - 0.5) and 1 or 0", 1))
        prev = g.merge(f"M{i}", x + 2, 18, prev, o, E(f"Point(({K}X - {X0} + {TW // 2} + {drop})/{W}, 1 - ({q('Y')} + {drop})/{H})", "{ 0.5, 0.5 }"),
                       Blend=E(f"({C}Bars >= {i} - 0.5) and math.min(1, {q('P')}*6)*{dim} or 0", 1))
    if packed:
        prev = put_title(g, prev, 70)
    mains = [(f"HP_Slot{i}" + ("" if j == 1 else f"_{j}"), "Foreground", f"Bar {i} Picture {j}") for i in ids for j in range(1, NP + 1)]
    if packed:
        return pack(g, mains, prev, PACK, "H_BarGraph_Page_v2", show_picture)
    show_picture(g)
    cost(g.tools, "HP_Calc")
    return g.done(NAME + ".setting", "H_BarGraph_v2", mains, prev)


ART = r"\LC\Mini\Harmony\%s.png"
NAMES = ["Astra Yao", "Robin", "Hanabi", "Carve the Moon", "Ruan Mei", "DDD", "Forever Victual"]


def team_files():
    """square portraits for the four-picture demo, paths below the picture folder"""
    root = r"E:\Youtube\Image\hsr"
    top = os.path.join(root, "Character", "CharComponent", "400 x 400")
    return [f[len(root):] for f in sorted(os.path.join(d, n) for d, _, fs in os.walk(top) for n in fs if n.endswith(".png"))][:11]


SHOT = {**{f"Zoom{i}": 1.24 for i in range(1, 8)}, **{f"PC{i}": PT(.5, .5 + y) for i, y in enumerate((-.05, -.05, -.1, -.05, -.05, 0, -.05), 1)}}

REAL = [d[0] for d in DEMO[:7]]          # names for the test pages; the macro itself starts with Name 1, Name 2 ...
NAMED = {**SHOT, **{f"Name{i}": s for i, s in enumerate(REAL, 1)}}

if __name__ == "__main__":
    g = build()
    pics = {f"HP_Slot{i}": (f"Pic_LC{i}", ART % n) for i, n in enumerate(NAMES, 1)}
    pics.update({"GI_Slot": pics["HP_Slot1"], "GC_Slot": PICS["GC_Slot"]})
    page("Graph_PageH_Test.setting", (NAME, "H_BarGraph_v2", f"HP_M{N}"), pics, [SHOT, {}, {"Zoom": 1.2}], names=REAL, KEYS=
         [[("Visibility", (0, 0), (95, 1)), ("HL1", (100, 0), (120, 1), (140, 1), (160, 0)), ("HL3", (140, 0), (160, 1), (190, 1), (210, 0))], [("Visibility", (0, 0), (60, 1))], [("Open", (215, 0), (280, 1))]])
    TEAM = team_files()
    tp = {f"HP_Slot{i}" + ("" if j == 1 else f"_{j}"): (f"Pic_T{t + 1}", TEAM[t]) for i in range(1, 5) for j in range(1, 5) for t in [(i * 3 + j * 2 + (j > 2)) % len(TEAM)]}
    tp.update({"GI_Slot": tp["HP_Slot1"], "GC_Slot": PICS["GC_Slot"]})
    page("Graph_PageH4_Test.setting", (NAME, "H_BarGraph_v2", f"HP_M{N}"), tp, [{"Bars": 4, "Pics": 4}, {}, {}],
         [[("Visibility", (0, 0), (95, 1)), ("HL2", (110, 0), (130, 1), (170, 1), (190, 0))], [("Visibility", (0, 0), (60, 1))], [("Open", (215, 0), (280, 1))]], names=[""] * 4)
    more = {f"HP_Slot{i}": (f"Pic_T{t + 1}", TEAM[t]) for i, t in zip(range(8, 13), (1, 3, 5, 6, 8))}
    ease = lambda *k: [(a + (b - a)*j/12, u + (v - u)*(j/12)**2*(3 - j/6)) for (a, u), (b, v) in zip(k, k[1:]) for j in range(13)]
    page("Graph_PageH12_Test.setting", (NAME, "H_BarGraph_v2", f"HP_M{N}"), {**pics, **more}, [dict(SHOT, Bars=12, **{f"Value{i}": v for i, v in zip(range(8, 13), (92, 90.4, 88, 85.5, 80))}), {}, {"Zoom": 1.2}],
         [[("Visibility", (0, 0), (95, 1)), ("Ord1", *ease((100, 1), (130, 2))), ("Ord2", *ease((100, 2), (130, 1))), ("Ord3", *ease((150, 3), (190, 6))), *[(f"Ord{i}", *ease((150, i), (190, i - 1))) for i in (4, 5, 6)]],
          [("Visibility", (0, 0), (60, 1))], [("Open", (215, 0), (280, 1))]], names=REAL + ["Memory's Curtain", "Past and Future", "Planetary", "Dance Dance", "Cogs"])
    pk = build(True)
    fit = {("GI_Ctrl", "Zoom"): 1.412, ("GI_Ctrl", "PC"): PT(.5 - 118 / W, .5 - 5 / H)}
    lc = {**{f"HP_Slot{i}": (f"Pic_LC{i}", ART % n) for i, n in enumerate(NAMES, 1)}, "GC_Slot": PICS["GC_Slot"], "GI_Slot": PICS["GI_Slot"]}
    pack_page("Graph_PagePack_Test.setting", lc, {**{("HP_Ctrl", k): v for k, v in SHOT.items()}, **fit},
              [("Visibility", (0, 0), (120, 1)), ("Ord1", *ease((185, 1), (210, 2))), ("Ord2", *ease((185, 2), (210, 1))), ("HL2", (210, 0), (220, 1), (225, 1), (235, 0)), ("Side", (235, 0), (298, 1))], REAL[:6])
    if "test" in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        from PIL import Image
        out = sys.argv[sys.argv.index("test") + 1]
        art = {(f"HP_Slot{i}", "Foreground"): Image.open(r"E:\Youtube\Image\hsr" + ART % n).convert("RGBA") for i, n in enumerate(NAMES, 1)}
        print({n: a.size for (n, _), a in art.items()})
        few = {f"Value{i}": v for i, v in enumerate((100, 62, 31, 8), 1)}
        sets = [{}, {"HL3": 1}, {"HL1": .5, "HL7": .5}, {"Visibility": .2}, {"Visibility": .45}, {"Visibility": .7}, {"Bars": 4, **few, "HL2": 1}, {"Bars": 1, "HL1": 1}, {"Bars": 8, "Value8": 88, "Name8": "ชื่อยาวมากๆ ที่ต้องย่อลงเพราะไม่พอดีกับแท่งกราฟนี้เลยสักนิดเดียว", "HL8": 1},
                {"Theme": 5, "Side": 1, "HL2": 1}, {"Theme": 2, "MinValue": 80, "Decimals": 0}, {"Theme": 8, "Unit": "", "Decimals": 2},
                {"ShowPic": 0, "Col3": 6, "HL1": .5}, {"ShowPic": 0, "Bars": 4, **few, "Unit": " วินาที", "Decimals": 0}, {"Theme": 8, "Col6": 1, "Unit": "K"},
                {"Ord1": 1.35, "Ord2": 1.65}, {"Ord1": 2, "Ord2": 1, "HL1": 1}, {"Ord3": 6, "Ord4": 3, "Ord5": 4, "Ord6": 5, "HL3": .6},
                {"Bars": 12, **{f"Value{i}": v for i, v in zip(range(8, 13), (92, 90.4, 88, 85.5, 80))}, **{f"Name{i}": f"Light Cone {i}" for i in range(8, 13)}, "HL9": 1},
                {"Bars": 4, "Ord1": 4, "Ord2": 3, "Ord3": 2, "Ord4": 1, "Visibility": .5}]
        size = art["HP_Slot1", "Foreground"].size
        vals = evaluate(g.tools, "HP_Ctrl", [{**NAMED, **s} for s in sets], out, size)
        for i, x in enumerate((1880, 1786.5, 1757.5, 1755.5, 1735, 1730, 1685.5), 1):
            w, y, z = [float(vals[0]["HP_Calc", f"{a}{i}"]) for a in "WYZ"]
            assert abs(702 + w - x) < 3 and abs(y - (244 + 122 * (i - 1))) < .1 and abs(z - 1) < .001, (i, w, y, z)
        print("7 bars match the design")
        ys = lambda k: [round(float(vals[k]["HP_Calc", f"Y{i}"])) for i in range(1, 8)]
        assert sorted(ys(17)) != ys(17) and ys(17)[2] > ys(17)[5] and ys(15)[0] < ys(15)[1] and ys(16)[0] > ys(16)[1], (ys(15), ys(16), ys(17))
        ground = Image.new("RGB", (W, H), (50, 11, 16))
        with ThreadPoolExecutor(6) as ex:
            ims = list(ex.map(lambda v: over(ground, render(g.tools, v, g.output, art)), vals))
        S = Image.new("RGB", (3 * 800, 7 * 450))
        for i, im in enumerate(ims):
            S.paste(im.resize((800, 450)), (i % 3 * 800, i // 3 * 450))
        S.save(os.path.join(out, "h_all.png"))
        ref = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference", "graph", "horizontal-light-cone.png")).convert("RGB")
        S = Image.new("RGB", (1240, 1700))
        S.paste(ref.crop((680, 180, 1920, 1040)), (0, 0)); S.paste(ims[0].crop((680, 180, 1920, 1040)), (0, 860)); S.save(os.path.join(out, "h_cmp.png"))
        # four pictures per bar
        art4 = {(k, "Foreground"): Image.open(r"E:\Youtube\Image\hsr" + f).convert("RGBA").resize((400, 400)) for k, (_, f) in tp.items() if k.startswith("HP_")}
        blank = {f"Name{i}": "" for i in range(1, N + 1)}
        team = dict(Bars=4, Pics=4, Value1=100, Value2=88, Value3=74, Value4=61)
        sets = [dict(team, **blank), dict(team, **blank, HL2=1), dict(team, NameX=0), dict(team, **blank, Visibility=.4), dict(team, Pics=2, Theme=5), dict(team, Pics=3, Side=1, NameX=60),
                dict(team, **blank, Zoom1_2=1.6, PC1_2=PT(.8, .5), Value4=30), dict(team, Pics=4, ShowPic=0), dict(team, NameX=-300)]
        vals = evaluate(g.tools, "HP_Ctrl", sets, out, (400, 400))
        with ThreadPoolExecutor(6) as ex:
            ims = list(ex.map(lambda v: over(ground, render(g.tools, v, g.output, art4)), vals))
        S = Image.new("RGB", (3 * 800, 3 * 450))
        for i, im in enumerate(ims):
            S.paste(im.resize((800, 450)), (i % 3 * 800, i // 3 * 450))
        S.save(os.path.join(out, "h_four.png")); ims[0].crop((680, 180, 1920, 800)).save(os.path.join(out, "h_four1.png"))
        # the pack: open, opening, closed, no left panel
        port, e6 = [Image.open(IMG + PICS[k][1]).convert("RGBA") for k in ("GC_Slot", "GI_Slot")]
        fix = {"GC_Char.Size": 1638 / port.height, "GI_PicFull.Size": 1080 / min(e6.size) * 1.412, "GI_PicRound.Size": 674 / min(e6.size) * 1.412, **{f"{a}.{b}": v for (a, b), v in fit.items()}}
        sets = [{**NAMED, **fix, **s} for s in ({}, {"Side": 1}, {"Side": .4}, {"Theme": 5, "Side": 1, "GI_Ctrl.Circle": 1, "GI_Ctrl.Head": "Pearl\nบรรทัดสอง", "GI_Ctrl.Text1": "+25% ดาเมจ\nบรรทัดสอง", "GI_Ctrl.TC2": PT(.52, .42), "GI_Ctrl.RuleY": .33, "Name1": "Shine Bright\nLike Her"}, {"ShowL": 0, "LeftMargin": 60}, {"Visibility": .3})]
        vals = evaluate(pk.tools, "HP_Ctrl", sets, out, size)
        full = {**art, ("GC_Slot", "Foreground"): port, ("GI_Slot", "Foreground"): e6}
        with ThreadPoolExecutor(6) as ex:
            ims = list(ex.map(lambda v: over(ground, render(pk.tools, v, pk.output, full)), vals))
        S = Image.new("RGB", (3 * 800, 2 * 450))
        for i, im in enumerate(ims):
            S.paste(im.resize((800, 450)), (i % 3 * 800, i // 3 * 450))
        S.save(os.path.join(out, "h_pack.png"))
