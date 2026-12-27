"""Generate macros/TextBox/Side Note v1.0.setting: a short extra explanation beside the game (first called Ability Page; approved: reference/info-box, design A). Names AP_*.
The game springs into a small frame, then the icon circle, the arrow bar and the skill name come in; then the paper, then its text (one block).
  python -X utf8 component/gen_ability_page.py [test DIR]      needs assets/ability_decor.png (python ... decor  draws it again)
"""
import math
import os
import sys

from fontTools.ttLib import TTFont
from group_lib import BASE, E, L, THEMES, V, combo, checkbox, cost, evaluate, fuid, header, ok, over, raw, render, slider, textbox
from gen_graph_panels import DX, DY, H, HERE, RGB, W, Group, px

C, TW, TH_, LINES = "AP_Ctrl.", 1240, 580, 8       # text tile: 1240 px at the page's edge, y 326-906
NAME = "../macros/TextBox/Side Note v1.0"
DECOR = os.path.join(HERE, "assets", "ability_decor.png")
DEMO = ("", "ท่าไม้ตาย", "กางอาณาเขต [4 เทิร์น]\nลดตอนเริ่มเทิร์น Astra\n\nศัตรูเปราะบาง [+32%]")
BLANK = ("", "Title", "Text 1\n[Text 2]")          # what the macro starts with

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
    who, title, body = BLANK
    g.control("HdrMain", header("Side Note", 5), "Controls")
    g.control("Theme", combo("Theme", [t[0] for t in THEMES]), "Controls")
    g.control("Side", combo("Panel Side", ["Right", "Left"]), "Controls")
    g.control("Open", slider("Open (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("Body", slider("Content (key only to delay)", 1, 0, 1), "Controls")
    g.font("Controls", -6, 2)
    g.control("HdrBack", header("Game", 1), "Controls")
    g.control("Shrink", checkbox("Shrink Game into Frame", 1), "Controls")
    g.control("HdrIcon", header("Icon", 2), "Controls")
    g.control("Icon", checkbox("Show Icon", 1), "Controls")
    g.control("IconZoom", slider("Icon Size", 1, .3, 2, amin=.01, amax=20), "Controls")
    g.control("HdrTag", header("Arrow and Circle (pixels)", 5), "Controls")
    # Auto Size (user, 2026-12-27): the logo sets the arrow's height and the title's size, the title sets the arrow's length; the sliders by hand are hidden meanwhile
    hid = lambda s: dict(s, IC_Visible=False)
    g.control("Auto", checkbox("Auto Size", 1), "Controls")
    g.control("LogoPx", slider("Logo Size", 105, 40, 250, amin=11, amax=310), "Controls")
    g.control("ArrowL", hid(slider("Arrow Length", 348, 150, 900, amin=60, amax=990)), "Controls")
    g.control("ArrowH", hid(slider("Arrow Height", 84, 40, 200, amin=10, amax=300)), "Controls")
    g.control("CircPx", hid(slider("Circle Size", 105, 30, 250, amin=11, amax=310)), "Controls")
    g.control("HdrLen", header("Length (pixels)", 2), "Controls")
    g.control("PaperL", slider("Content Box Length", 630, 300, 1200, amin=200, amax=1200), "Controls")
    g.control("TabL", hid(slider("White Tag Length", 316, 100, 900, amin=60, amax=990)), "Controls")
    g.control("HdrHead", header("Title", 4), "Text")
    g.control("Who", textbox("Character (empty = no tag)", who, 1), "Text")
    g.control("WhoPx", slider("Character Size", 36, 10, 100, amin=1, amax=500), "Text")
    g.control("Title", textbox("Title", title, 1), "Text")
    g.control("TitlePx", hid(slider("Title Size", 43, 10, 120, amin=1, amax=500)), "Text")
    g.control("HdrBody", header("Content ( [ ] = colour )", 1), "Text")
    g.control("Text", textbox("Content", body, 8), "Text")
    gold = lambda a, b: lambda h, c, l, n: a if n == "Gold" else b(h, c, l)
    g.theme(Pp=lambda h, c, l, n: (.955, .014, h), Dk=lambda h, c, l, n: (.24, min(c * .7, .07), h), Nm=gold((.51, .105, 72), lambda h, c, l: (.47, c * 1.25, h)),
            Dp=lambda h, c, l, n: (.42, c * 1.12, h), Ol=gold((.87, .085, 86), lambda h, c, l: (1, 0, 0)),
            Ga=lambda h, c, l, n: (.545, c * 1.2, h), Gb=lambda h, c, l, n: (.41, c * 1.12, h), Gc=lambda h, c, l, n: (.61, c * 1.12, h), Sh=lambda h, c, l, n: (.33, c, h))
    # ---- motion (all keys are straight lines, the easing is here)
    clamp = lambda e: f"math.min(1, math.max(0, {e}))"
    def smooth(name, e):
        g.calc(name + "u", clamp(e))
        g.calc(name, f"{name}u*{name}u*(3 - 2*{name}u)")
    # every move eases in and out, nothing goes too far and springs back (user, 2026-12-27)
    # Open 0 > 1 brings in everything, in frames of 75, 45 for each part (user, 2026-12-27): game 0-45, heading 12-57 (circle with the right piece of the bar 12-30, arrow 26-46, title 38-57), late enough for the arrow not to meet the game and the content 30-75
    smooth("Zoom", "Open*75/45")
    g.calc("Q", "Zoom*Shrink")
    smooth("Circ", "(Open*75 - 12)/18")
    # Content stays 1, or is keyed 0 > 1 to bring the paper in later, in frames of 45: paper 0-33, text 21-45 (starts when the paper is 70% of the way in).  When Open goes back to 0 the paper leaves first
    g.calc("BodyE", "math.min(Body, " + clamp("(Open*75 - 30)/45") + ")")
    smooth("Wide", "BodyE*45/33")
    smooth("TextIn", "(BodyE*45 - 21)/24")
    # Panel Side: everything but the letters and the icon is mirrored; Dir = 1 when things come in from the right, -1 from the left
    g.calc("Lf", "(Side > 0.5) and 1 or 0")
    g.calc("Dir", "1 - 2*Lf")
    flip = lambda name, col, row, src: g.tool(name, "Transform", col, row, Input=L(src), FlipHoriz=E(f"{C}Lf", 0))
    side = lambda right, left: f"({right} + {left - right}*{C}Lf)"          # a place on the page for either side
    # AP_Ctrl reads no text, AP_Size reads the typed texts, AP_Measure the drawn lines: this order keeps the expressions free of loops
    M, Z = "AP_Measure.", "AP_Size."
    g.calc("PX0", "PaperL*(1 - Wide)")

    s = C + "Text.Value"
    meas, sizes = {}, {}
    # title and name tag keep the size the user sets, what does not fit is cut off; only the content is made smaller to fit its box (user, 2026-12-27)
    TS, X0 = M + "TS", M + "X0"
    # box height: 1 line = 140, 62 per line; empty lines at the end do not count
    sizes["N"] = E(f'math.min({LINES}, 1 + string.len((string.gsub(string.gsub({s}, "%s+$", ""), "[^%c]", ""))))', 1)
    sizes["PH"] = E("78 + 62*N", 326)
    meas["WhoOn"] = E(f"(string.len({C}Who.Value) > 0) and 1 or 0")
    meas["IconOn"] = E(f"({C}Icon > 0.5) and 1 or 0", 1)
    # sizes in use. Auto: arrow 0.8 x the logo, title 0.512 x the arrow, the circle a little smaller than the arrow under a white tag; Cr = its centre, from the edge of the page
    auto = f"({C}Auto > 0.5)"
    meas["Cd"] = E(f"{auto} and {C}LogoPx*(1 - 0.238*WhoOn) or {C}CircPx", 105)
    meas["AH"] = E(f"{auto} and 0.8*{C}LogoPx or {C}ArrowH", 84)
    meas["TP"] = E(f"{auto} and {43 / 84:.6f}*AH or {C}TitlePx", 43)
    meas["Cr"] = E("math.max(58, 5.5 + Cd/2)", 58)
    meas["Left"] = E("(IconOn > 0) and Cr + Cd/2 or 0", 110.5)          # what is left of the arrow for the title starts here, from the edge
    meas["AL"] = E(f"{auto} and math.min(990, Left + TP*{WFUN}({C}Title.Value) + 0.588*AH) or {C}ArrowL", 348)          # room beside the letters as in the design
    # white tag: its height follows its letters, in Auto its length too
    meas["WH"] = E(f"{50 / 36:.6f}*{C}WhoPx", 50)
    meas["WL"] = E(f"{auto} and math.min(990, {C}WhoPx*({WFUN}({C}Who.Value) + 1.7222)) or {C}TabL", 100)
    # when there is no circle, the bar and the name do not wait for it
    meas["Late"] = E("(IconOn > 0) and 0 or 14")
    meas["BarU"] = E(clamp(f"({C}Open*75 - 26 + Late)/20"), 1)
    meas["BarIn"] = E("BarU*BarU*(3 - 2*BarU)", 1)
    meas["NameU"] = E(clamp(f"({C}Open*75 - 38 + Late)/19"), 1)
    meas["NameIn"] = E("NameU*NameU*(3 - 2*NameU)", 1)
    # letters: 43 px, smaller only when the longest line would run out of the box; they start beside the faded end, on the left side 48 px from the page's edge
    meas["TS"] = E(f'math.min(43, ({C}PaperL - 160)/(function() local m = 0.1 for q in string.gmatch((string.gsub({s}, "[%[%]]", "")), "[^" .. string.char(10) .. "]+") do m = math.max(m, {WFUN}(q)) end return m end)())', 43)
    meas["X0"] = E(f"({C}Lf > 0) and 48 or {TW + 134} - {C}PaperL", 744)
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
    none = g.empty("Nothing", 1, 5)
    gate = lambda name, col, row, on, cond, off=none: g.tool(name, "Dissolve", col, row, Background=L(off), Foreground=L(on), Mix=E(f"({cond}) and 1 or 0", 1))
    ground = gate("GroundOn", 2, 5, flip("GroundFlip", 2, 4, g.merge("DecorM", 2, 3, a, d)), f"{C}Q > 0")          # full screen game: nothing of the page behind it
    # ================= game in its frame: full screen -> x 48, y 118, 1500 wide
    q = C + "Q"
    gx, gy, gw = f"({side(48, 372)}*{q})", f"(118*{q})", f"(1920 - 420*{q})"
    def box(name, col, row, grow, dx=0, dy=0, r=20):
        return g.mask(name, "Rectangle", col, row, W, H, Center=E(f"Point(({gx} + {gw}/2 + {dx}*{q})/{W}, 1 - ({gy} + {gw}*0.28125 + {dy}*{q})/{H})", "{ 0.5, 0.5 }"),
                      Width=E(f"({gw} + {2 * grow}*{q})/{W}", 1), Height=E(f"({gw}*0.5625 + {2 * grow}*{q})/{H}", 1), CornerRadius=E(f"{2 * (r + grow)}*{q}/({gw}*0.5625 + {2 * grow})"))
    a = g.empty("FrameCanvas", 6, 0)
    a = g.merge("FrameShadeM", 6, 1, a, g.bg("FrameShade", 5, 1, W, H, "Sh", EffectMask=L(box("FrameShadeMask", 4, 1, 0, 12, 14), "Mask")))
    a = g.merge("BorderM", 6, 2, a, g.bg("Border", 5, 2, W, H, "Ol", EffectMask=L(box("BorderMask", 4, 2, 5), "Mask")))
    a = gate("FrameOn", 6, 3, a, f"{q} > 0", "AP_FrameCanvas")
    slot = g.tool("Game", "Dissolve", 5, 4, Background=L(g.empty("NoGame", 4, 4)), Mix=V(1))
    frame = g.merge("GameM", 6, 4, a, slot, E(f"Point(({gx} + {gw}/2)/{W}, 1 - ({gy} + {gw}*0.28125)/{H})", "{ 0.5, 0.5 }"),
                    Size=E(f"{gw}/Foreground.Width", 1), EffectMask=L(box("GameMask", 5, 3, 0), "Mask"))
    # ================= paper: comes out of the right edge, its left side fades
    ph = E(f"{Z}PH + {M}AH/4", 347)          # its top edge lies a quarter of the arrow's height behind the arrow (user, 2026-12-27)
    pl = E(f"{C}PaperL", 630)
    fade = g.bg("PaperFade", 8, 10, pl, ph, Type=fuid("Gradient"), Start=V("{ 0, 0.5 }"), End=E(f"Point(110/{C}PaperL, 0.5)", "{ 0.1746, 0.5 }"),
                Gradient=raw("Gradient { Colors = { [0] = { 0, 0, 0, 0 }, [1] = { 1, 1, 1, 1 } } }"))
    g.tools[fade]["Colour"] = True
    paper = g.bg("Paper", 9, 10, pl, ph, "Pp", EffectMask=L(fade))
    # ================= text: one block, one node per line (keeps the Thai line spacing and the coloured words exact)
    t = g.empty("LineTile", 12, 0, TW, TH_)
    marks = None
    for i in range(LINES):
        k = f"L{i + 1}"
        pat = "^" + "[^%c]*%c" * i + "([^%c]*)%c"
        g.tool(k + "Raw", "TextPlus", -5, 2 + i, Width=V(64), Height=V(64), UseFrameFormatSettings=V(0),
               StyledText=E(f'string.match({C}Text.Value .. string.char(10), "{pat}") or ""', ""), Font=E("AP_Font.Font", "Open Sans Sukhumvit"), Style=E("AP_Font.Style", "Bold"))
        n = g.text(k, 11, 1 + i, TW, TH_, "", TS, X0, f"{42 + 62 * i + 31} + {MID:.6f}*{TS}")
        g.tools[n]["inputs"]["StyledText"] = E(f'(string.gsub(AP_{k}Raw.StyledText.Value, "[%[%]]", ""))', "")
        t = g.merge(k + "M", 12, 1 + i, t, n)
        hw = f"({M}{k}W*{TS} + 10)"
        marks = g.mask(k + "Mark", "Rectangle", 11, 9 + i, TW, TH_, Width=E(f"({M}{k}W > 0) and {hw}/{TW} or 0"), Height=V(62 / TH_),
                       Center=E(f"Point(({M}{k}W > 0) and ({X0} - 5 + {M}{k}X*{TS} + {hw}/2)/{TW} or -2, {1 - (42 + 62 * i + 31) / TH_:.7f})", "{ 0.5, 0.5 }"),
                       **(dict(EffectMask=L(marks, "Mask")) if marks else {}))
    # ink: the dark colour with the marked parts in the theme colour, cut out by the letters
    ink = g.merge("InkM", 13, 16, g.bg("Ink", 12, 15, TW, TH_, "Dk"), g.bg("InkColour", 12, 16, TW, TH_, "Nm", EffectMask=L(marks, "Mask")))
    text = g.merge("TextM", 14, 16, g.empty("TextTile", 14, 15, TW, TH_), ink, EffectMask=L(t))
    # ================= title tag; tile: 1000 x 560 at the page's edge, its bottom at y 480. Distances "from the edge" are mirrored by Dir
    T, B, low = 1000, 560, 406                                  # low: the arrow stands on the paper's top edge
    at = lambda d: f"({T // 2} + {C}Dir*({T // 2} - ({d})))"
    mid = f"({low} - {M}AH/2)"
    def arrow(name, col, row, o, dy=0, **kw):
        """the arrow, o px bigger on every side: the point is the origin, the straight part runs out of the tile"""
        return pm(name, col, row, [(T / 2, B / 2), (T / 2 + 30, B / 2 - 42), (T / 2 + 2400, B / 2 - 42), (T / 2 + 2400, B / 2 + 42), (T / 2 + 30, B / 2 + 42)], T, B,
                  Size=E(f"({M}AH + {2 * o})/84", 1), Center=E(f"Point(({T} - {M}AL - {1.2288 * o:.4f})/{T}, 1 - ({mid} + {dy})/{B})", "{ 0.652, 0.35 }"), **kw)
    a = g.empty("BarTile", 18, 0, T, B)
    # name tag: only when a character is typed; it reaches the edge of the page
    named = E(f"{M}WhoOn")
    tab = pm("TabMask", 16, 1, [(T / 2, B / 2), (T / 2 + 20, B / 2 - 25), (T / 2 + 2400, B / 2 - 25), (T / 2 + 2400, B / 2 + 25), (T / 2 + 20, B / 2 + 25)], T, B, Size=E(f"{M}WH/50", 1),
             Center=E(f"Point(({T} - {M}WL)/{T}, 1 - ({low} - {M}AH - {M}WH/2)/{B})", "{ 0.684, 0.47 }"))
    a = g.merge("TabM", 18, 1, a, g.bg("Tab", 17, 1, T, B, TopLeftRed=V(1), TopLeftGreen=V(1), TopLeftBlue=V(1), EffectMask=L(tab, "Mask")), Blend=named)
    a = g.merge("BarShadeM", 18, 2, a, g.bg("BarShade", 17, 2, T, B, EffectMask=L(arrow("BarShadeMask", 16, 2, 0, 8, SoftEdge=V(13 / T)), "Mask")), Blend=V(.5))
    a = g.merge("BarLineM", 18, 3, a, g.bg("BarLine", 17, 3, T, B, "Ol", EffectMask=L(arrow("BarLineMask", 16, 3, 2.5), "Mask")))
    a = g.merge("BarM", 18, 4, a, g.bg("Bar", 17, 4, T, B, "Dp", EffectMask=L(arrow("BarMask", 16, 4, -2.5), "Mask")))
    bar_tile = flip("BarFlip", 19, 4, a)
    # the icon circle on its own tile, so it can come in alone
    K = 320
    ring = lambda name, r, less: g.mask(name, "Ellipse", 19, r, K, K, Width=E(f"({M}Cd - {less})/{K}", .3), Height=E(f"({M}Cd - {less})/{K}", .3))
    a = g.empty("CircleTile", 21, 5, K, K)
    a = g.merge("RingM", 21, 6, a, g.bg("Ring", 20, 6, K, K, "Ol", EffectMask=L(ring("RingMask", 6, 0), "Mask")))
    a = g.merge("DiscM", 21, 7, a, g.bg("Disc", 20, 7, K, K, "Dp", EffectMask=L(ring("DiscMask", 7, 10), "Mask")))
    star = []                                                   # four points, curved sides
    corner = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    for i in range(4):
        (x0, y0), (x1, y1) = corner[i], corner[(i + 1) % 4]
        star += [(128 + 126 * ((1 - t) ** 2 * x0 + t * t * x1), 128 + 126 * ((1 - t) ** 2 * y0 + t * t * y1)) for t in [j / 12 for j in range(12)]]
    s = g.bg("Star", 19, 9, 256, 256, "Ol", EffectMask=L(pm("StarMask", 18, 9, star, 256, 256), "Mask"))
    icon = g.tool("Icon", "Dissolve", 20, 9, Background=L(s), Mix=V(1))
    circle = g.merge("IconM", 21, 9, a, icon, .5, .5, Size=E(f"0.6*{M}Cd*{C}IconZoom/Foreground.Width", .246), EffectMask=L("AP_DiscMask", "Mask"))       # never outside the ring
    # the circle comes in with the bar piece beside it, then the arrow end grows out of it, then the letters
    # at first the arrow's point is hidden behind the circle, or stands round it when the circle is not higher than the arrow; without a circle the whole bar slides in
    away = f"{M}Cr + {M}Cd/2 + 19.5"                             # how far the circle travels
    shift = f"(({M}IconOn > 0) and {M}AL - {M}Cr - 5 - (({M}Cd < 1.1*{M}AH) and 55 or 0) or {M}AL + 52)*(1 - {M}BarIn) + ({away})*{M}IconOn*(1 - {C}Circ)"
    ride = E(f"Point(0.5 + {C}Dir*({shift})/{T}, 0.5)", "{ 0.5, 0.5 }")        # the letters travel with the bar, behind the circle
    # letters are cut off where the arrow or the tag ends; the cut travels with them
    clip = lambda name, col, row, a, b: g.mask(name, "Rectangle", col, row, T, B, Center=E(f"Point({at(f'(({a}) + ({b}))/2 - ({shift})')}/{T}, 0.5)", "{ 0.5, 0.5 }"), Width=E(f"math.max(0, ({b}) - ({a}))/{T}", 1), Height=V(2))
    a = g.empty("HeadTile", 23, 0, T, B)
    a = g.merge("BarsM", 23, 4, a, bar_tile, ride, Blend=E(f"({M}BarIn > 0 or ({M}IconOn > 0 and {C}Circu > 0)) and 1 or 0", 1))
    t = g.text("Title", 22, 5, T, B, "", M + "TP", at(f"({M}AL - 0.2*{M}AH + {M}Left)/2"), f"{mid} - 2 + {MID}*{M}TP", left=False)
    g.tools[t]["inputs"]["StyledText"] = E(f"{C}Title.Value", "")
    a = g.merge("TitleM", 23, 5, a, t, ride, Blend=E(f"{M}NameIn", 1), EffectMask=L(clip("TitleClip", 22, 4, f"{M}Left", f"{M}AL - 0.2*{M}AH"), "Mask"))
    t = g.text("Who", 22, 7, T, B, "", C + "WhoPx", at(f"{M}WL/2 - 0.08*{C}WhoPx"), f"{low} - {M}AH - {M}WH/2 - 1 + {MID}*{C}WhoPx", "Dk", left=False)
    g.tools[t]["inputs"]["StyledText"] = E(f"{C}Who.Value", "")
    a = g.merge("WhoM", 23, 7, a, t, ride, Blend=E(f"{M}WhoOn*{M}NameIn"), EffectMask=L(clip("WhoClip", 22, 6, "0", f"{M}WL - 0.28*{M}WH"), "Mask"))
    head = g.merge("CircleM", 23, 9, a, circle, E(f"Point({at(f'{M}Cr - ({away})*(1 - {C}Circ)')}/{T}, 1 - {mid}/{B})", "{ 0.942, 0.35 }"), Blend=E(f"({C}Circu > 0) and {M}IconOn or 0", 1))
    # ================= main line
    R = 18
    o = g.merge("M1", 6, R, ground, frame)
    paper = gate("PaperOn", 9, 12, flip("PaperFlip", 9, 11, paper), f"{C}Wide > 0")
    text = gate("TextOn", 14, 17, text, f"{C}TextIn > 0")
    head = gate("HeadOn", 23, 11, head, f"{M}BarIn > 0 or {C}Circu > 0")
    o = g.merge("M2", 9, R, o, paper, E(f"Point(({W // 2} + {C}Dir*({W // 2} - {C}PaperL/2 + {C}PX0))/{W}, 1 - (326 + {Z}PH/2 - {M}AH/8)/{H})", "{ 0.8359375, 0.55 }"))
    o = g.merge("M3", 14, R, o, text, E(f"Point(({side(W - TW // 2, TW // 2)} + {C}Dir*{C}PX0)/{W}, {1 - (326 + TH_ / 2) / H:.7f})", f"{{ {1 - TW / 2 / W:.7f}, {1 - (326 + TH_ / 2) / H:.7f} }}"), Blend=E(f"{C}TextIn", 1))
    o = g.merge("M4", 23, R, o, head, E(f"Point({side(W - T // 2, T // 2)}/{W}, {1 - 200 / H:.7f})", f"{{ {1 - T / 2 / W:.7f}, {1 - 200 / H:.7f} }}"))
    from group_lib import slider as sl
    for n, row, d in (("AP_Size", 0, sizes), ("AP_Measure", 2, meas)):
        g.tools[n] = dict(type="RectangleMask", pos=(-4 * DX, row * DY), inputs=dict(MaskWidth=V(64), MaskHeight=V(64), PixelAspect=raw("{ 1, 1 }"), UseFrameFormatSettings=V(0), **d),
                          controls={k: sl(k, 0, 0, 640, page="Calc", amin=-1e6, amax=1e6) for k in d})
    # hide and show the sliders when Auto Size is clicked; it has to be set on the Group's own inputs, numbered in the order of g.pub (see show_picture in gen_h_bar_picture)
    at_ = {c: k for k, (_, c, *_) in enumerate(g.pub, 1)}
    g.ctl["Auto"]["INPS_ExecuteOnChange"] = (f"local g = tool.ParentTool if g then local a = tool.Auto[comp.CurrentTime] > 0.5 g.Input{at_['LogoPx']}:SetAttrs({{INPB_IC_Visible = a}}) "
                                             f"for _, k in ipairs({{{', '.join(str(at_[c]) for c in ('ArrowL', 'ArrowH', 'CircPx', 'TabL', 'TitlePx'))}}}) do g['Input' .. k]:SetAttrs({{INPB_IC_Visible = not a}}) end end")
    once = ("AP_Ctrl", "AP_Size", "AP_Measure")
    cost(g.tools, "AP_Ctrl", once)
    return g.done(NAME + ".setting", "Side_Note_v1", [("AP_Game", "Foreground", "Game"), ("AP_Icon", "Foreground", "Icon")], o, once=once)


GAME = os.path.abspath(os.path.join(HERE, "..", "..", "style-research", "info-box", "final-A", "source", "gf", "g95.png"))
KEYS = {"Open": [(0, 0), (75, 1), (244, 1), (299, 0)]}


def page(g):
    """the Group with a still of a game, a demo animation at 60 fps (300 frames)"""
    import re
    from group_lib import loader_text
    s = open(os.path.join(HERE, NAME + ".setting"), encoding="utf-8").read()
    s = s[s.index("\t\tSide_Note_v1 = GroupOperator"):s.rindex("\n\t},")].rstrip()
    a = "\t\t\t\tAP_Game = Dissolve {\n\t\t\t\t\tCtrlWZoom = false,\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {\n"
    assert s.count(a) == 1
    s = s.replace(a, a + '\t\t\t\t\t\tForeground = Input { SourceOp = "Pic_Game", Source = "Output", },\n')
    import json
    for key, v in zip(("Who", "Title", "Text"), DEMO):
        i = s.index("\t\t\t\tAP_Ctrl = ")
        q, k = re.subn(rf'(\t\t\t\t\t\t{key} = Input \{{ Value = )"(?:[^"\\]|\\.)*"', lambda m: m[1] + json.dumps(v, ensure_ascii=False), s[i:], count=1); assert k == 1, key
        s = s[:i] + q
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
    s = "{\n\tTools = ordered() {\n" + "\n".join(loader_text("Pic_Game", dict(file=GAME, pos=(-110, 0)))) + "\n" + s + "\n\t},\n\tActiveTool = \"Side_Note_v1\"\n}\n"
    bare = re.sub(r'"(?:[^"\\]|\\.)*"', '""', s)
    assert bare.count("{") == bare.count("}")
    open(os.path.join(HERE, "Side_Note_Test.setting"), "w", encoding="utf-8", newline="\n").write(s)
    print("wrote Side_Note_Test.setting")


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
        long = {"Title": "โจมตีเสริมพลัง", "Text": "ดาเมจ [320%] ของ ATK\nเมื่อทีมโจมตีปกติ\nดาเมจเสริม [40%]"}
        full = {"Text": DEMO[2] + "\n\nดาเมจ [320%] ของ ATK\nเมื่อทีมโจมตีปกติ\nดาเมจเสริม [40%]\n"}
        at = lambda f, **k: dict({"Open": min(1, f / 75)}, **k)
        if "film" in sys.argv:
            sets = [at(f) for f in range(0, 76, 2)] + [dict(Open=1 - f / 55) for f in range(0, 56, 2)]
        else:
            sets = [{}, *[at(f) for f in (0, 8, 14, 20, 26, 30, 34, 38, 42, 47, 52, 58, 66, 75)], dict(Open=.85), dict(long, Theme=5), at(26, **long), full,
                    {"Shrink": 0}, {"Who": "Astra Yao", "AP_IconM.Size": 47 / 256}, at(31, **{"Who": "Astra Yao", "AP_IconM.Size": 47 / 256}), {"Icon": 0}, {"Theme": 2}]
        if "sizes" in sys.argv:
            z = lambda d, **k: dict(k, **{"AP_IconM.Size": .6 * d / 256})
            a, m = (lambda d, **k: z(d, LogoPx=d, **k)), (lambda d, **k: z(d, Auto=0, CircPx=d, **k))
            sets = [a(105), a(105, Title="โจมตีเสริมพลังขั้นสูง"), a(105, Title="สกิล"), a(170), a(60), a(105, Title="โจมตีเสริมพลัง", Icon=0), z(105 * .762, LogoPx=105, Who="Astra Yao", Title="โจมตีเสริมพลัง"), z(140 * .762, LogoPx=140, Title="E6", Who="Ruan Mei", WhoPx=54),
                    dict(at(27), **a(170)), dict(at(33), **a(105, Title="โจมตีเสริมพลังขั้นสูง")), m(105), m(105, ArrowL=480, ArrowH=110, TitlePx=30, Who="Astra", TabL=400)]
            sets += [dict(s, Side=1) for s in sets[:12]]
        if "left" in sys.argv:
            sets = [dict(s, Side=1) for s in [{}, *[at(f) for f in (12, 24, 34, 42, 54, 66)], dict(long, Theme=5), full, {"Who": "Astra Yao", "AP_IconM.Size": 47 / 256}, {"Shrink": 0}, {"Theme": 2}]]
        if "themes" in sys.argv:
            sets = [{"Theme": k} for k in range(9)] + [{"Text": "บรรทัดนี้ยาวมากจนเกินขอบขวา [+32%]\nบรรทัดสอง"}, {"Open": 0}, dict(zip(("Who", "Title", "Text"), BLANK))]
        sets = [dict({"AP_IconM.Size": 63 / 256}, **dict(zip(("Who", "Title", "Text"), DEMO)), **{}) | x for x in sets]        # the test knows only the game's size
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
                for _ in range(40 if i == 37 else 1):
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
