"""Generate Ability_Page.setting: explain one skill beside the game (approved: reference/info-box, design A). Names AP_*.
The game springs into a small frame, then the icon circle, the arrow bar and the skill name come in; then the paper, then its text (one block).
  python -X utf8 component/gen_ability_page.py [test DIR]      needs assets/ability_decor.png (python ... decor  draws it again)
"""
import math
import os
import sys

from fontTools.ttLib import TTFont
from group_lib import BASE, E, L, V, combo, checkbox, evaluate, fuid, header, ok, over, raw, render, slider
from gen_graph_panels import DX, DY, H, HERE, RGB, W, Group, px

C, TW, TH_, LINES = "AP_Ctrl.", 640, 580, 8       # text tile: x 1280-1920, y 326-906
DECOR = os.path.join(HERE, "assets", "ability_decor.png")
DEMO = ("", "ท่าไม้ตาย", "กางอาณาเขต [4 เทิร์น]\nลดตอนเริ่มเทิร์น Astra\n\nศัตรูเปราะบาง [+32%]")

tt = TTFont(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts\OpenSansSukhumvit-Bold.ttf"))
_c, _m, _u, _o = tt.getBestCmap(), tt["hmtx"], tt["head"].unitsPerEm, tt["OS/2"]
MID = .5 - .655 + 1.35 / 2 - .5 + (_o.sTypoAscender + _o.sTypoDescender) / 2 / _u - BASE    # row centre -> Text+ centre, in em


def wtable():
    """one character per glyph: ASCII 32-126, then Thai U+0E01-0E5B; width = (byte - 35) / 80 em"""
    s = ""
    for k in [*range(32, 127), *range(0xE01, 0xE5C)]:
        b = 35 + min(91, round(_m[_c[k]][0] / _u * 80)) if k in _c else 80
        s += chr({92: 93, 45: 46}.get(b, b))          # no backslash; no minus, two of them would start a comment
    return s


# width in em of a string; 1.02: Fusion sets this font a little wider than its metrics
WFUN = ('(function(s) local W, w, i = "' + wtable() + '", 0, 1 while i <= string.len(s) do local a = string.byte(s, i) local k = 0 '
        'if a < 128 then k = a - 31 i = i + 1 elseif a < 224 then i = i + 2 else k = (string.byte(s, i + 1) - 184)*64 + string.byte(s, i + 2) - 33 i = i + 3 end '
        'w = w + ((string.byte(W, k) or 80) - 35)/80 end return w*1.02 end)')


def poly(points, w, h):
    """points in pixels from the top left"""
    p = ", ".join(f"{{ Linear = true, X = {x / w - .5:.7f}, Y = {.5 - y / h:.7f}, LX = 0, LY = 0, RX = 0, RY = 0 }}" for x, y in points)
    return raw("Polyline { Closed = true, Points = { " + p + " } }")


def build():
    g = Group("AP_")
    who, title, body = DEMO
    g.control("HdrMain", header("Ability Page", 3), "Controls")
    from group_lib import THEMES
    g.control("Theme", combo("Theme", [t[0] for t in THEMES]), "Controls")
    g.control("Open", slider("Open (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("Body", slider("Content (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("HdrBack", header("Game", 1), "Controls")
    g.control("Shrink", checkbox("Shrink Game into Frame", 1), "Controls")
    g.control("HdrIcon", header("Icon", 2), "Controls")
    g.control("Icon", checkbox("Show Icon", 1), "Controls")
    g.control("IconZoom", slider("Icon Size", 1, .3, 2, amin=.01, amax=20), "Controls")
    g.control("HdrHead", header("Skill", 2), "Text")
    g.pub += [("AP_InWho", "StyledText", "Text", "Character (empty = no tag)", None), ("AP_InTitle", "StyledText", "Text", "Skill Name", None)]
    g.control("HdrBody", header("Content ( [ ] = colour )", 1), "Text")
    g.pub.append(("AP_InBody", "StyledText", "Text", "Content", None))
    gold = lambda a, b: lambda h, c, l, n: a if n == "Gold" else b(h, c, l)
    g.theme(Pp=lambda h, c, l, n: (.955, .014, h), Dk=lambda h, c, l, n: (.24, min(c * .7, .07), h), Nm=gold((.51, .105, 72), lambda h, c, l: (.47, c * 1.25, h)),
            Dp=lambda h, c, l, n: (.42, c * 1.12, h), Ol=gold((.87, .085, 86), lambda h, c, l: (1, 0, 0)),
            Ga=lambda h, c, l, n: (.545, c * 1.2, h), Gb=lambda h, c, l, n: (.41, c * 1.12, h), Gc=lambda h, c, l, n: (.61, c * 1.12, h), Sh=lambda h, c, l, n: (.33, c, h))
    # ---- motion (all keys are straight lines, the easing is here)
    clamp = lambda e: f"math.min(1, math.max(0, {e}))"
    def smooth(name, e):
        g.calc(name + "u", clamp(e))
        g.calc(name, f"{name}u*{name}u*(3 - 2*{name}u)")
    cub = lambda e: f"1 - (1 - {clamp(e)})^3"
    back = lambda u: f"1 + 2.2*({u} - 1)^3 + 1.2*({u} - 1)^2"          # goes about 6% too far, then settles
    cub = lambda e: f"1 - (1 - {clamp(e)})^3"
    # Open 0 > 1, in frames of 75: game 0-32, circle with the right piece of the bar 30-46, arrow 43-61, skill name 49-63 (starts when the arrow is 70% of the way in)
    g.calc("Qu", clamp("Open*75/32"))
    g.calc("Q", f"({back('Qu')})*Shrink")
    g.calc("Cu", clamp("(Open*75 - 30)/16"))
    g.calc("Circ", back("Cu"))
    # Content 0 > 1, in frames of 50: paper 0-28, text 9-33 (starts when the paper is 70% of the way in).  When only Open goes back to 0 the paper leaves first
    g.calc("BodyE", "math.min(Body, " + clamp("(Open - 0.7)/0.3") + "*0.68)")     # 0.68: the text is complete there
    g.calc("Wide", cub("BodyE*50/28"))
    smooth("TextIn", "(BodyE*50 - 9.3)/24")
    # AP_Ctrl reads no text, AP_Size reads the typed texts, AP_Measure the drawn lines: this order keeps the expressions free of loops
    M, Z = "AP_Measure.", "AP_Size."
    g.calc("PX0", "630*(1 - Wide)")

    # ---- texts as typed (not drawn); everything else reads them
    for j, (n, s) in enumerate([("InWho", who), ("InTitle", title), ("InBody", body)]):
        g.tool(n, "TextPlus", -6, 2 + j, Width=V(64), Height=V(64), UseFrameFormatSettings=V(0), StyledText=V(s), Font=V("Open Sans Sukhumvit"), Style=V("Bold"))
    s = "AP_InBody.StyledText.Value"
    meas, sizes = {}, {}
    # paper height: 1 line = 140, 62 per line; empty lines at the end do not count
    sizes["N"] = E(f'math.min({LINES}, 1 + string.len((string.gsub(string.gsub({s}, "%s+$", ""), "[^%c]", ""))))', 1)
    sizes["PH"] = E("78 + 62*N", 326)
    fs = lambda n, size, room: f"math.min({size}, {room}/math.max(0.1, {n}))"
    meas["TitleW"] = E(f"{WFUN}(AP_InTitle.StyledText.Value)", 4)
    meas["WhoW"] = E(f"{WFUN}(AP_InWho.StyledText.Value)", 4)
    meas["WhoOn"] = E("(string.len(AP_InWho.StyledText.Value) > 0) and 1 or 0")
    meas["IconOn"] = E(f"({C}Icon > 0.5 and TitleW*43 <= 216) and 1 or 0", 1)     # a long name takes the icon's place
    # when there is no circle, the bar and the name do not wait for it
    meas["Late"] = E("(IconOn > 0) and 0 or 14")
    meas["BarIn"] = E(cub(f"({C}Open*75 - 43 + Late)/18"), 1)
    meas["NameU"] = E(clamp(f"({C}Open*75 - 49 + Late)/14"), 1)
    meas["NameIn"] = E("NameU*NameU*(3 - 2*NameU)", 1)
    for k in "L":
        for i in range(LINES):
            line = f"AP_{k}{i + 1}Raw.StyledText.Value"
            meas[f"{k}{i + 1}X"] = E(f'{WFUN}(string.match({line}, "^([^%[]*)%[") or "")')
            meas[f"{k}{i + 1}W"] = E(f'{WFUN}(string.match({line}, "%[([^%]]*)") or "")')

    # ================= ground
    size = lambda c: {f"TopLeft{a}": E(f"{C}{c}{b}") for a, b in RGB}
    mid = {f"{q}{a}": E(f"({C}Ga{b} + {C}Gb{b})/2") for q in ("TopRight", "BottomLeft") for a, b in RGB}
    a = g.bg("Ground", 2, 0, W, H, "Ga", Type=fuid("Corner"), **mid, **{f"BottomRight{n}": E(f"{C}Gb{k}") for n, k in RGB})
    pm = lambda name, col, row, pts, w=W, h=H, **kw: g.tool(name, "PolylineMask", col, row, MaskWidth=V(w), MaskHeight=V(h), PixelAspect=raw("{ 1, 1 }"),
                                                            UseFrameFormatSettings=V(0), ClippingMode=fuid("None"), Polyline=poly(pts, w, h), **kw)
    m1 = pm("Stripe1", 0, 0, [(1180, 0), (1420, 0), (800, 1080), (560, 1080)])
    m2 = pm("Stripe2", 0, 1, [(1500, 0), (1570, 0), (950, 1080), (880, 1080)], EffectMask=L(m1, "Mask"))
    a = g.merge("StripeM", 2, 1, a, g.bg("Stripe", 1, 1, W, H, "Gc", EffectMask=L(m2, "Mask")), Blend=V(.45))
    m3 = pm("Stripe3", 0, 2, [(1920, 240), (1920, 620), (1660, 1080), (1440, 1080)])
    a = g.merge("StripeLowM", 2, 2, a, g.bg("StripeLow", 1, 2, W, H, "Gc", EffectMask=L(m3, "Mask")), Blend=V(.4))
    d = g.tool("Decor", "Loader", 1, 3)
    g.tools[d]["file"] = DECOR
    ground = g.merge("DecorM", 2, 3, a, d)
    # ================= game in its frame: full screen -> x 48, y 118, 1500 wide
    q = C + "Q"
    gx, gy, gw = f"(48*{q})", f"(118*{q})", f"(1920 - 420*{q})"
    def box(name, col, row, grow, dx=0, dy=0, r=20):
        return g.mask(name, "Rectangle", col, row, W, H, Center=E(f"Point(({gx} + {gw}/2 + {dx}*{q})/{W}, 1 - ({gy} + {gw}*0.28125 + {dy}*{q})/{H})", "{ 0.5, 0.5 }"),
                      Width=E(f"({gw} + {2 * grow}*{q})/{W}", 1), Height=E(f"({gw}*0.5625 + {2 * grow}*{q})/{H}", 1), CornerRadius=E(f"{2 * (r + grow)}*{q}/({gw}*0.5625 + {2 * grow})"))
    a = g.empty("FrameCanvas", 6, 0)
    a = g.merge("FrameShadeM", 6, 1, a, g.bg("FrameShade", 5, 1, W, H, "Sh", EffectMask=L(box("FrameShadeMask", 4, 1, 0, 12, 14), "Mask")), Blend=E(f"({q} > 0) and 1 or 0", 1))
    a = g.merge("BorderM", 6, 2, a, g.bg("Border", 5, 2, W, H, "Ol", EffectMask=L(box("BorderMask", 4, 2, 5), "Mask")), Blend=E(f"({q} > 0) and 1 or 0", 1))
    slot = g.tool("Game", "Dissolve", 5, 4, Background=L(g.empty("NoGame", 4, 4)), Mix=V(1))
    frame = g.merge("GameM", 6, 4, a, slot, E(f"Point(({gx} + {gw}/2)/{W}, 1 - ({gy} + {gw}*0.28125)/{H})", "{ 0.5, 0.5 }"),
                    Size=E(f"{gw}/Foreground.Width", 1), EffectMask=L(box("GameMask", 5, 3, 0), "Mask"))
    # ================= paper: comes out of the right edge, its left side fades
    ph = E(f"{Z}PH", 320)
    fade = g.bg("PaperFade", 8, 10, 630, ph, Type=fuid("Gradient"), Start=V("{ 0, 0.5 }"), End=V("{ 1, 0.5 }"),
                Gradient=raw("Gradient { Colors = { [0] = { 0, 0, 0, 0 }, [0.1746] = { 1, 1, 1, 0.98 }, [1] = { 1, 1, 1, 1 } } }"))
    paper = g.bg("Paper", 9, 10, 630, ph, "Pp", EffectMask=L(fade))
    # ================= text: one block, one node per line (keeps the Thai line spacing and the coloured words exact)
    t = g.empty("LineTile", 12, 0, TW, TH_)
    marks = None
    for i in range(LINES):
        k = f"L{i + 1}"
        pat = "^" + "[^%c]*%c" * i + "([^%c]*)%c"
        g.tool(k + "Raw", "TextPlus", -5, 2 + i, Width=V(64), Height=V(64), UseFrameFormatSettings=V(0),
               StyledText=E(f'string.match(AP_InBody.StyledText.Value .. string.char(10), "{pat}") or ""', ""), Font=V("Open Sans Sukhumvit"), Style=V("Bold"))
        n = g.text(k, 11, 1 + i, TW, TH_, "", "43", "144", f"{42 + 62 * i + 31 + MID * 43:.3f}")
        g.tools[n]["inputs"]["StyledText"] = E(f'(string.gsub(AP_{k}Raw.StyledText.Value, "[%[%]]", ""))', "")
        t = g.merge(k + "M", 12, 1 + i, t, n)
        hw = f"({M}{k}W*43 + 10)"
        marks = g.mask(k + "Mark", "Rectangle", 11, 9 + i, TW, TH_, Width=E(f"({M}{k}W > 0) and {hw}/{TW} or 0"), Height=V(62 / TH_),
                       Center=E(f"Point(({M}{k}W > 0) and (139 + {M}{k}X*43 + {hw}/2)/{TW} or -2, {1 - (42 + 62 * i + 31) / TH_:.7f})", "{ 0.5, 0.5 }"),
                       **(dict(EffectMask=L(marks, "Mask")) if marks else {}))
    # ink: the dark colour with the marked parts in the theme colour, cut out by the letters
    ink = g.merge("InkM", 13, 16, g.bg("Ink", 12, 15, TW, TH_, "Dk"), g.bg("InkColour", 12, 16, TW, TH_, "Nm", EffectMask=L(marks, "Mask")))
    text = g.merge("TextM", 14, 16, g.empty("TextTile", 14, 15, TW, TH_), ink, EffectMask=L(t))
    # ================= skill tag; tile x 1280-1920, y 120-480
    T, B = 640, 360
    sh = lambda p: [(x - 1280, y - 120) for x, y in p]
    bar = lambda o: sh([(1602 - .464 * o, 242 - o), (1925, 242 - o), (1925, 326 + o), (1602 - .464 * o, 326 + o), (1572 - 1.225 * o, 284)])
    a = g.empty("BarTile", 18, 0, T, B)
    # name tag: only when a character is typed; it reaches the right edge, so the icon circle then shrinks to stay inside the bar
    named = E(f"{M}WhoOn")
    a = g.merge("TabM", 18, 1, a, g.bg("Tab", 17, 1, T, B, TopLeftRed=V(1), TopLeftGreen=V(1), TopLeftBlue=V(1), EffectMask=L(pm("TabMask", 16, 1, sh([(1624, 192), (1925, 192), (1925, 242), (1624, 242), (1604, 217)]), T, B), "Mask")), Blend=named)
    a = g.merge("BarShadeM", 18, 2, a, g.bg("BarShade", 17, 2, T, B, EffectMask=L(pm("BarShadeMask", 16, 2, [(x, y + 8) for x, y in bar(0)], T, B, SoftEdge=V(13 / T)), "Mask")), Blend=V(.5))
    a = g.merge("BarLineM", 18, 3, a, g.bg("BarLine", 17, 3, T, B, "Ol", EffectMask=L(pm("BarLineMask", 16, 3, bar(2.5), T, B), "Mask")))
    a = g.merge("BarM", 18, 4, a, g.bg("Bar", 17, 4, T, B, "Dp", EffectMask=L(pm("BarMask", 16, 4, bar(-2.5), T, B), "Mask")))
    bar_tile = a
    # the icon circle on its own tile, so it can come in alone
    K = 128
    ring = lambda name, r, d, small: g.mask(name, "Ellipse", 19, r, K, K, Width=E(f"({d} - {d - small}*{M}WhoOn)/{K}", d / K), Height=E(f"({d} - {d - small}*{M}WhoOn)/{K}", d / K))
    a = g.empty("CircleTile", 21, 5, K, K)
    a = g.merge("RingM", 21, 6, a, g.bg("Ring", 20, 6, K, K, "Ol", EffectMask=L(ring("RingMask", 6, 105, 80), "Mask")))
    a = g.merge("DiscM", 21, 7, a, g.bg("Disc", 20, 7, K, K, "Dp", EffectMask=L(ring("DiscMask", 7, 95, 71), "Mask")))
    star = []                                                   # four points, curved sides
    corner = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for i in range(4):
        (x0, y0), (x1, y1) = corner[i], corner[(i + 1) % 4]
        star += [(128 + 126 * ((1 - t) ** 2 * x0 + t * t * x1), 128 + 126 * ((1 - t) ** 2 * y0 + t * t * y1)) for t in [j / 12 for j in range(12)]]
    s = g.bg("Star", 19, 9, 256, 256, "Ol", EffectMask=L(pm("StarMask", 18, 9, star, 256, 256), "Mask"))
    icon = g.tool("Icon", "Dissolve", 20, 9, Background=L(s), Mix=V(1))
    circle = g.merge("IconM", 21, 9, a, icon, .5, .5, Size=E(f"(63 - 16*{M}WhoOn)*{C}IconZoom/Foreground.Width", .246))
    # the circle comes in with the bar piece to its right, then the arrow end grows out to the left, then the letters
    # 285: the arrow's point is hidden behind the circle (230: around the small circle); without a circle the whole bar slides in
    shift = f"(400 - {M}IconOn*(115 + 55*{M}WhoOn))*(1 - {M}BarIn) + 130*{M}IconOn*(1 - {C}Circ)"
    ride = E(f"Point(0.5 + ({shift})/{T}, 0.5)", "{ 0.5, 0.5 }")        # the letters travel with the bar, behind the circle
    a = g.empty("HeadTile", 23, 0, T, B)
    a = g.merge("BarsM", 23, 4, a, bar_tile, ride, Blend=E(f"({M}BarIn > 0 or ({M}IconOn > 0 and {C}Cu > 0)) and 1 or 0", 1))
    room = f"(({M}IconOn > 0) and 216 or 300)"
    t = g.text("Title", 22, 5, T, B, "", fs(M + "TitleW", 43, room), f"(({M}IconOn > 0) and 420 or 472)", f"162 + {MID}*{fs(M + 'TitleW', 43, room)}", left=False)
    g.tools[t]["inputs"]["StyledText"] = E("AP_InTitle.StyledText.Value", "")
    a = g.merge("TitleM", 23, 5, a, t, ride, Blend=E(f"{M}NameIn", 1))
    t = g.text("Who", 22, 6, T, B, "", fs(M + "WhoW", 36, "270"), "482", f"96 + {MID}*{fs(M + 'WhoW', 36, '270')}", "Dk", left=False)
    g.tools[t]["inputs"]["StyledText"] = E("AP_InWho.StyledText.Value", "")
    a = g.merge("WhoM", 23, 6, a, t, ride, Blend=E(f"{M}WhoOn*{M}NameIn"))
    head = g.merge("CircleM", 23, 9, a, circle, E(f"Point(({582} + 130*(1 - {C}Circ))/{T}, {1 - 164 / B:.7f})", f"{{ {582 / T:.6f}, {1 - 164 / B:.6f} }}"), Blend=E(f"({C}Cu > 0) and {M}IconOn or 0", 1))
    # ================= main line
    R = 18
    o = g.merge("M1", 6, R, ground, frame)
    o = g.merge("M2", 9, R, o, paper, E(f"Point(({1920 - 315} + {C}PX0)/{W}, 1 - (326 + {Z}PH/2)/{H})", "{ 0.8359375, 0.55 }"), Blend=E(f"({C}Wide > 0) and 1 or 0", 1))
    o = g.merge("M3", 14, R, o, text, E(f"Point((1600 + {C}PX0)/{W}, {1 - (326 + TH_ / 2) / H:.7f})", f"{{ {1600 / W:.7f}, {1 - (326 + TH_ / 2) / H:.7f} }}"), Blend=E(f"{C}TextIn", 1))
    o = g.merge("M4", 23, R, o, head, 1600 / W, 1 - 300 / H)
    from group_lib import slider as sl
    for n, row, d in (("AP_Size", 0, sizes), ("AP_Measure", 2, meas)):
        g.tools[n] = dict(type="RectangleMask", pos=(-4 * DX, row * DY), inputs=dict(MaskWidth=V(64), MaskHeight=V(64), PixelAspect=raw("{ 1, 1 }"), UseFrameFormatSettings=V(0), **d),
                          controls={k: sl(k, 0, 0, 640, page="Calc", amin=-1e6, amax=1e6) for k in d})
    return g.done("Ability_Page.setting", "Ability_Page", [("AP_Game", "Foreground", "Game"), ("AP_Icon", "Foreground", "Icon")], o)


GAME = os.path.abspath(os.path.join(HERE, "..", "..", "style-research", "info-box", "final-A", "source", "gf", "g95.png"))
KEYS = {"Open": [(0, 0), (75, 1), (255, 1), (299, 0)], "Body": [(0, 0), (75, 0), (125, 1)]}


def page(g):
    """the Group with a still of a game, a demo animation at 60 fps (300 frames)"""
    import re
    from group_lib import loader_text
    s = open(os.path.join(HERE, "Ability_Page.setting"), encoding="utf-8").read()
    s = s[s.index("\t\tAbility_Page = GroupOperator"):s.rindex("\n\t},")].rstrip()
    a = "\t\t\t\tAP_Game = Dissolve {\n\t\t\t\t\tCtrlWZoom = false,\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {\n"
    assert s.count(a) == 1
    s = s.replace(a, a + '\t\t\t\t\t\tForeground = Input { SourceOp = "Pic_Game", Source = "Output", },\n')
    for key, ks in KEYS.items():
        s, k = re.subn(rf"(\t\t\t\t\t\t{key} = Input \{{) Value = [-\d.]+, \}}", rf'\g<1> SourceOp = "AP_{key}Keys", Source = "Value", }}', s, count=1)
        assert k == 1, key
        o = []
        for i, (t, v) in enumerate(ks):
            h = ""
            if i:
                q, w = ks[i - 1]; h += f"LH = {{ {t - (t - q) / 3:.6g}, {v - (v - w) / 3:.6f} }}, "
            if i < len(ks) - 1:
                q, w = ks[i + 1]; h += f"RH = {{ {t + (q - t) / 3:.6g}, {v + (w - v) / 3:.6f} }}, "
            o.append(f"\t\t\t\t\t\t[{t}] = {{ {v}, {h}Flags = {{ Linear = true }} }}")
        s = s.replace("\t\t\tTools = ordered() {\n", f"\t\t\tTools = ordered() {{\n\t\t\t\tAP_{key}Keys = BezierSpline {{\n\t\t\t\t\tSplineColor = {{ Red = 232, Green = 208, Blue = 142 }},\n\t\t\t\t\tKeyFrames = {{\n"
                      + ",\n".join(o) + "\n\t\t\t\t\t}\n\t\t\t\t},\n", 1)
    s = "{\n\tTools = ordered() {\n" + "\n".join(loader_text("Pic_Game", dict(file=GAME, pos=(-110, 0)))) + "\n" + s + "\n\t},\n\tActiveTool = \"Ability_Page\"\n}\n"
    bare = re.sub(r'"(?:[^"\\]|\\.)*"', '""', s)
    assert bare.count("{") == bare.count("}")
    open(os.path.join(HERE, "Ability_Page_Test.setting"), "w", encoding="utf-8", newline="\n").write(s)
    print("wrote Ability_Page_Test.setting")


def decor():
    """snowflakes, stars and dots in white, from the design's own code"""
    import re, subprocess, tempfile
    src = open(os.path.join(HERE, "..", "..", "style-research", "info-box", "final-A", "source", "round2.py"), encoding="utf8").read()
    env = {"math": math, "h": 0, "C": .1, "ok": lambda *a: "#ffffff"}
    exec(src[src.index("def snow"):src.index("def comp(")], env)
    s = env["ground"](False)
    s = re.sub(r'<rect width=1920 height=1080 fill="url\(#gg\)"/>', "", s)
    s = re.sub(r'<path d="M1180,0H.*?/><path d="M1920,240.*?/>', "", s)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as u:
        f = os.path.join(u, "d.html")
        open(f, "w", encoding="utf8").write(f"<!doctype html><style>*{{margin:0}}.a{{position:absolute}}</style>{s}")
        subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                        f"--user-data-dir={u}/p", "--window-size=1920,1240", f"--screenshot={u}/o.png", "file:///" + f.replace("\\", "/")], stderr=subprocess.DEVNULL, timeout=45)
        from PIL import Image
        Image.open(f"{u}/o.png").convert("RGBA").crop((0, 0, W, H)).save(DECOR)


if __name__ == "__main__":
    if "decor" in sys.argv or not os.path.exists(DECOR):
        decor()
    g = build()
    page(g)
    if "test" in sys.argv:
        from concurrent.futures import ThreadPoolExecutor
        from PIL import Image
        out = sys.argv[sys.argv.index("test") + 1]
        game = Image.open(GAME).convert("RGBA")
        P = {("AP_Game", "Foreground"): game, ("AP_Decor", "Clip"): Image.open(DECOR).convert("RGBA")}
        long = {"AP_InTitle.StyledText": "โจมตีเสริมพลัง", "AP_InBody.StyledText": "ดาเมจ [320%] ของ ATK\nเมื่อทีมโจมตีปกติ\nดาเมจเสริม [40%]"}
        full = {"AP_InBody.StyledText": DEMO[2] + "\n\nดาเมจ [320%] ของ ATK\nเมื่อทีมโจมตีปกติ\nดาเมจเสริม [40%]\n"}
        at = lambda f, **k: dict({"Open": min(1, f / 75), "Body": min(1, max(0, (f - 75) / 50))}, **k)
        if "film" in sys.argv:
            sets = [at(f) for f in range(0, 140, 2)] + [dict(Open=1 - f / 44, Body=1) for f in range(0, 45, 2)]
        else:
            sets = [{}, *[at(f) for f in (0, 10, 20, 32, 38, 48, 54, 61, 67, 75, 85, 105, 112, 125)], dict(Open=.85), dict(long, Theme=5), at(47, **long), full,
                    {"Shrink": 0}, {"AP_InWho.StyledText": "Astra Yao", "AP_IconM.Size": 47 / 256}, at(54, **{"AP_InWho.StyledText": "Astra Yao", "AP_IconM.Size": 47 / 256}), {"Icon": 0}, {"Theme": 2}]
        sets = [dict({"AP_IconM.Size": 63 / 256}, **x) for x in sets]        # the test knows only the game's size
        vals = evaluate(g.tools, "AP_Ctrl", sets, out, game.size)
        print({k[1]: v for k, v in vals[0].items() if k[0] in ("AP_Measure", "AP_Size") and not k[1].startswith(("Mask", "Use"))})
        ground = Image.new("RGB", (W, H))
        with ThreadPoolExecutor(4) as ex:
            ims = list(ex.map(lambda v: over(ground, render(g.tools, v, g.output, P)), vals))
        if "film" in sys.argv:
            import subprocess
            f = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "30", "-i", "-", "-vf", "tpad=start_duration=0.6:start_mode=clone:stop_duration=0.6:stop_mode=clone",
                                  "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(out, "ability_motion.mp4")], stdin=subprocess.PIPE)
            for i, im in enumerate(ims):
                for _ in range(40 if i == 69 else 1):
                    f.stdin.write(im.convert("RGB").tobytes())
            f.stdin.close(); sys.exit(f.wait())
        ims[0].save(os.path.join(out, "ab_still.png"))
        ref = Image.open(os.path.join(HERE, "..", "reference", "info-box", "red-example.png")).convert("RGB")
        S = Image.new("RGB", (1300, 520))
        S.paste(ref.crop((1280, 170, 1920, 690)), (0, 0)); S.paste(ims[0].crop((1280, 170, 1920, 690)), (660, 0)); S.save(os.path.join(out, "ab_cmp.png"))
        S = Image.new("RGB", (4 * 640, -(-len(ims) // 4) * 360))
        for i, im in enumerate(ims):
            S.paste(im.resize((640, 360)), (i % 4 * 640, i // 4 * 360))
        S.save(os.path.join(out, "ab_motion.png"))
        from PIL import ImageChops
        import numpy as np
        d = np.asarray(ImageChops.difference(ims[0], ref)).max(2)
        print("mean difference from the design", d.mean().round(2), "| whole page pixels off by more than 40:", f"{(d > 40).mean():.2%}")
