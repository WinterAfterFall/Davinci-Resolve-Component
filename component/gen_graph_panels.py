"""Generate the two side panels that go with the vertical graph (approved stills in reference/graph):
  Graph_CharacterPanel.setting   left:  character on a slanted panel with a gold edge   (vertical-eidolon.png)     names GC_*
  Graph_InfoPanel.setting        right: picture + heading + 2 free texts, slides in from the right edge           names GI_*
                                 (info-panel-full.png / info-panel-circle.png)
  python -X utf8 component/gen_graph_panels.py [test DIR]
"""
import json
import os
import sys

from group_lib import BASE, FONT, LINE, PT, THEMES, E, L, V, combo, evaluate, fuid, header, keys_text, ok, over, pick, point, raw, render, shared, slider, textbox, write

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, DX, DY = 1920, 1080, 110, 33
EASE = "1 - (1 - math.min(1, math.max(0, {})))^4"
RGB = (("Red", "R"), ("Green", "G"), ("Blue", "B"))


class Group:
    def __init__(self, prefix):
        self.p, self.tools, self.ctl, self.inp, self.pub = prefix, {}, {}, {}, []
        self.tools[prefix + "Ctrl"] = {}            # keeps the first place

    def n(self, name):
        return self.p + name

    def tool(self, name, typ, col, row, **inputs):
        self.tools[self.p + name] = dict(type=typ, pos=(col * DX, row * DY), inputs=inputs, controls={})
        return self.p + name

    def control(self, cid, spec, page=None, expr=None):
        """page: tab on the finished Group; without it the control stays inside"""
        self.ctl[cid] = spec
        label = spec["INPID_InputControl"] == "LabelControl"
        if not label:
            d = PT() if spec["LINKID_DataType"] == "Point" else spec["INP_Default"]
            self.inp[cid] = E(expr, d) if expr else V(d)
        if page:
            self.pub.append((self.p + "Ctrl", cid, page, None if label else spec["LINKS_Name"], spec.get("INP_Default")))

    def font(self, page, col, row):
        """one Text+ that only holds the font; every text of the Group reads it"""
        self.tool("Font", "TextPlus", col, row, Width=V(64), Height=V(64), UseFrameFormatSettings=V(0), StyledText=V(""), Font=V(FONT), Style=V("Bold"))
        self.pub += [(self.p + "Font", k, page, k, None) for k in ("Font", "Style")]

    def calc(self, cid, expr):
        self.control(cid, slider(cid, 0, 0, 1, page="Calc", amin=-1e6, amax=1e6), expr=expr)

    def theme(self, **colours):
        """each colour is a function (hue, chroma, lightness, name) -> OKLCH; stored as nameR / nameG / nameB"""
        for name, f in colours.items():
            vals = [ok(*f(h, c, l, n)) for n, h, c, l in THEMES]
            for j, k in enumerate("RGB"):
                self.calc(name + k, pick([v[j] for v in vals]))

    def bg(self, name, col, row, w, h, colour=None, **kw):
        """Background tile; colour = name of a theme colour, or None for black"""
        size = {k: v if isinstance(v, dict) else V(v) for k, v in (("Width", w), ("Height", h))}
        c = {f"TopLeft{a}": E(f"{self.p}Ctrl.{colour}{b}") for a, b in RGB} if colour else {}
        return self.tool(name, "Background", col, row, **size, UseFrameFormatSettings=V(0), **c, **kw)

    def empty(self, name, col, row, w=W, h=H):
        return self.bg(name, col, row, w, h, TopLeftAlpha=V(0))

    def mask(self, name, kind, col, row, w, h, **kw):
        return self.tool(name, kind + "Mask", col, row, MaskWidth=V(w), MaskHeight=V(h), PixelAspect=raw("{ 1, 1 }"),
                         UseFrameFormatSettings=V(0), ClippingMode=fuid("None"), **kw)

    def merge(self, name, col, row, back, front, x=None, y=None, **kw):
        c = {} if x is None else dict(Center=x if isinstance(x, dict) else V(f"{{ {x:.6g}, {y:.6g} }}"))
        f = {} if front is None else dict(Foreground=L(front))
        return self.tool(name, "Merge", col, row, Background=L(back), **f, PerformDepthMerge=V(0), **c, **kw)

    def text(self, name, col, row, w, h, s, px, x, y, colour=None, left=True):
        """px and y (centre line, pixels from the top) and x (pixels) are Lua expressions"""
        c = {f"{a}1": E(f"{self.p}Ctrl.{colour}{b}") if colour else V(1) for a, b in RGB}
        f = [E(f"{self.p}Font.{k}", v) if self.p + "Font" in self.tools else V(v) for k, v in (("Font", FONT), ("Style", "Bold"))]
        return self.tool(name, "TextPlus", col, row, Width=V(w), Height=V(h), UseFrameFormatSettings=V(0), StyledText=V(s), Font=f[0], Style=f[1], Size=E(f"({px})*{LINE}/{w}", 0.1), HorizontalLeftCenterRight=V(-1 if left else 0),
                         Center=E(f"Point(({x})/{w}, ({h} - ({y}))/{h})", "{ 0.5, 0.5 }"), **c)

    def done(self, out, group, mains, output, more=(), once=()):
        self.tools[self.p + "Ctrl"] = dict(type="RectangleMask", pos=(-6 * DX, 0), controls=self.ctl, inputs=dict(
            MaskWidth=V(64), MaskHeight=V(64), PixelAspect=raw("{ 1, 1 }"), UseFrameFormatSettings=V(0), **self.inp))
        self.output = output
        write(os.path.join(HERE, out), group, shared(self.tools, once), mains, self.pub, output, more)
        return self


def px(name, default, lo, hi):
    return slider(name, default, lo, hi, amin=-1e5, amax=1e5)


def champagne(l, k=1.0):
    return lambda h, c, L_, n: (l + .06, .004, 275) if n == "Silver" else (l, .095 * k, 86)


# ================================================================== left: character
def character():
    g, T, C = Group("GC_"), 960, "GC_Ctrl."
    g.control("HdrMain", header("Character Panel", 1), "Controls")
    g.control("Theme", combo("Theme", [t[0] for t in THEMES]), "Controls")
    g.control("HdrAnim", header("Animation", 2), "Controls")
    g.control("Visibility", slider("Visibility (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("Side", slider("Make Room for Info Panel (key 0 > 1)", 0, 0, 1), "Controls")
    g.control("HdrPic", header("Character", 2), "Controls")
    g.control("Zoom", slider("Character Size", 1, 0.2, 3, amin=0.01, amax=20), "Controls")
    g.control("PC", point("Character Center"), "Controls")
    g.control("HdrEdge", header("Character Edge", 4), "Controls")
    g.control("Fade", slider("Soft Edge (px)", 120, 0, 400, amin=0, amax=2000), "Controls")
    g.control("Outline", slider("Extra Black Outline (px)", 0, 0, 10), "Controls")
    g.control("Glow", slider("White Glow", 0.45, 0, 1), "Controls")
    g.control("Shade", slider("Shadow", 0.45, 0, 1), "Controls")
    g.theme(Dk=lambda h, c, l, n: (l - .04, c, h), Lt=lambda h, c, l, n: (l + .13, c * 1.05, h), Au=champagne(.80, 1.12))
    g.calc("SideE", EASE.format("Side*1.48"))
    # Visibility 0 - 42 %: the panel slides in; 21 - 62 %: the character rises 140 px into place, fading in over the first 70 % of that
    g.calc("PanelIn", "math.min(1, math.max(0, Visibility*2.4))")
    g.calc("PanelX", "-900*(1 - PanelIn*PanelIn*(3 - 2*PanelIn)) - 640*SideE")          # ease in and out
    g.calc("CharX", "0 - 640*SideE")
    g.calc("CharIn", "math.min(1, math.max(0, Visibility*2.4 - 0.5))")
    g.calc("CharSee", "math.min(1, CharIn/0.7)")
    # what still reaches over the moved graph fades away (same as the approved clip)
    g.calc("K", "math.min(1, math.max(0, (SideE - 0.45)/0.5))")
    g.calc("Show", "1 - K*K*(3 - 2*K)")

    # slanted edge: x 727 at the top, 512 at the bottom; a 1200 x 1800 px rectangle turned by 11.26 degrees
    ang, cx, cy, rw = -11.259, 619.5 - 600 * .98075, 540 + 600 * .19525, 1200
    def slab(name, col, row, dx, soft=0.0):
        extra = dict(SoftEdge=V(soft)) if soft else {}
        return g.mask(name, "Rectangle", col, row, T, H, Center=V(f"{{ {(cx + dx) / T:.6f}, {cy / H:.6f} }}"),
                      Width=V(rw / T), Height=V(1800 / H), Angle=V(ang), **extra)
    a = g.empty("Tile", 2, 0, T)
    s = g.bg("EdgeShade", 1, 1, T, H, EffectMask=L(slab("EdgeShadeMask", 0, 1, 34, 0.016), "Mask"))
    a = g.merge("EdgeShadeM", 2, 1, a, s, Blend=V(0.6))
    s = g.bg("Edge", 1, 2, T, H, "Au", EffectMask=L(slab("EdgeMask", 0, 2, 24), "Mask"))
    a = g.merge("EdgeM", 2, 2, a, s)
    # colour runs dark > light to the right, and a little lighter towards the bottom
    s = g.bg("Fill", 0, 3, T, H, "Dk", Type=fuid("Horizontal"), **{f"TopRight{n}": E(
        f"math.min(1, math.max(0, {C}Dk{k} + ({C}Lt{k} - {C}Dk{k})*1.36))") for n, k in RGB})
    l = g.bg("FillLow", -1, 4, T, H, "Lt", EffectMask=L(g.bg("FillLowMask", -2, 4, T, H, Type=fuid("Vertical"), TopLeftAlpha=V(0), BottomLeftAlpha=V(.32))))
    s = g.merge("FillM", 0, 4, s, l)
    a = g.merge("PanelM", 2, 4, a, s, EffectMask=L(slab("PanelMask", 1, 3, 0), "Mask"))
    panel = a
    # character on its own tile; the tile is transparent when no picture is plugged
    slot = g.tool("Slot", "Dissolve", 4, 1, Background=L(g.empty("NoPicture", 3, 1, 64, 64)), Mix=V(1))
    char = g.merge("Char", 5, 1, g.empty("CharTile", 5, 0, T), slot, E(
        f"Point((356 + ({C}PC.X - 0.5)*{W})/{T}, ({H} - 835)/{H} + {C}PC.Y - 0.5)", "{ 0.5, 0.5 }"), Size=E(f"1638/Foreground.Height*{C}Zoom", 1))
    dark = g.tool("Fat", "ErodeDilate", 6, 2, Input=L(char), XAmount=E(f"{C}Outline/{T}"))
    glow = g.tool("GlowBlur", "Blur", 7, 3, Input=L(g.tool("GlowFat", "ErodeDilate", 6, 3, Input=L(dark), XAmount=V(2 / T))), XBlurSize=V(4))
    shade = g.tool("ShadeBlur", "Blur", 7, 2, Input=L(dark), XBlurSize=V(36))
    a = g.empty("CharCanvas", 9, 0, T)
    a = g.merge("ShadeM", 9, 2, a, g.bg("ShadeCol", 8, 2, T, H, EffectMask=L(shade)), .5 + 8 / T, .5 - 10 / H, Blend=E(f"{C}Shade", .45))
    a = g.merge("GlowM", 9, 3, a, g.bg("GlowCol", 8, 3, T, H, TopLeftRed=V(1), TopLeftGreen=V(.9), TopLeftBlue=V(.9), EffectMask=L(glow)), Blend=E(f"{C}Glow", .45))
    a = g.merge("OutlineM", 9, 4, a, g.bg("OutlineCol", 8, 4, T, H, EffectMask=L(dark)), Blend=E(f"({C}Outline > 0) and 1 or 0"))
    a = g.merge("CharM", 9, 5, a, char)
    o = g.empty("Canvas", 1, 8)
    o = g.merge("M1", 2, 8, o, panel, E(f"Point(({T / 2} + {C}PanelX)/{W}, 0.5)", "{ 0.25, 0.5 }"), Blend=E(f"{C}Show", 1))
    # the character is whole up to the inner side of the gold edge (x 727 at the top, 512 at the bottom) and fades out over the next Fade px (user, 2026-12-27),
    # square to the edge; the mask travels with the panel, not with the character
    soft = raw("Gradient { Colors = { " + ", ".join(f"[{p}] = {{ {v}, {v}, {v}, {v} }}" for p, v in ((0, 1), (.25, .844), (.5, .5), (.75, .156), (1, 0))) + " } }")
    m = g.bg("CharMask", 8, 7, W, H, Type=fuid("Gradient"), Gradient=soft, Start=E(f"Point((619.5 + {C}PanelX)/{W}, 0.5)", PT(619.5 / W, .5)),
             End=E(f"Point((619.5 + {C}PanelX + math.max(1, {C}Fade)*0.98075)/{W}, 0.5 - math.max(1, {C}Fade)*0.19525/{H})", PT(737.2 / W, .4783)))
    g.tools[m]["Colour"] = True
    o = g.merge("M2", 9, 8, o, a, E(f"Point(({T / 2} + {C}CharX)/{W}, 0.5 - 140/{H}*(1 - {C}CharIn*{C}CharIn*(3 - 2*{C}CharIn)))", "{ 0.25, 0.5 }"), Blend=E(f"{C}Show*{C}CharSee*{C}CharSee*(3 - 2*{C}CharSee)", 1), EffectMask=L(m))
    return g.done("Graph_CharacterPanel.setting", "Graph_CharacterPanel", [("GC_Slot", "Foreground", "Character")], o)


# ================================================================== right: info
def info():
    g, T, C = Group("GI_"), 640, "GI_Ctrl."
    g.control("HdrMain", header("Info Panel", 3), "Controls")
    g.control("Theme", combo("Theme", [t[0] for t in THEMES]), "Controls")
    g.control("Circle", combo("Picture", ["Full", "Circle"]), "Controls")
    g.control("Open", slider("Open (key 0 > 1)", 1, 0, 1), "Controls")
    g.control("HdrPic", header("Picture Position", 3), "Controls")
    g.control("Zoom", slider("Picture Zoom", 1.4, 1, 4, amin=.01, amax=20), "Controls")
    g.control("PC", point("Picture Center"), "Controls")
    g.control("PicEdge", slider("Bottom Edge", .433, 0, 1), "Controls")
    g.control("HdrFont", header("Font", 2), "Text")
    g.font("Text", -6, 2)
    g.control("HdrHead", header("Heading", 6), "Text")
    g.control("Head", textbox("Heading", "Heading", 3), "Text")
    g.control("HeadPx", slider("Size", 100, 20, 160, amin=1, amax=500), "Text")
    g.control("HeadC", point("Center"), "Text")
    g.control("HeadGold", dict(combo("Colour", ["White", "Gold"]), INP_Default=1), "Text")
    g.control("HeadPad", slider("Padding (to gold line)", 46, 0, 200, amin=-1000, amax=1000), "Text")
    g.control("HeadGap", slider("Line Spacing", .75, .3, 2, amin=0, amax=10), "Text")
    g.control("HdrRule", header("Gold Line", 2), "Text")
    g.control("RuleY", slider("Height", .463, 0, 1), "Text")
    g.control("RuleH", slider("Thickness (px)", 6, 0, 30, amax=300), "Text")
    for i, s, gold in ((1, "Text 1", 0), (2, "Text 2", 0)):
        g.control(f"HdrT{i}", header(f"Text {i}", 5), "Text")
        g.control(f"Text{i}", textbox("Text", s, 5), "Text")
        g.control(f"Size{i}", slider("Size", 50, 20, 120, amin=1, amax=500), "Text")
        g.control(f"TC{i}", point("Center"), "Text")
        g.control(f"Gold{i}", dict(combo("Colour", ["White", "Gold"]), INP_Default=gold), "Text")
        g.control(f"Gap{i}", slider("Line Spacing", .93, .3, 2, amin=0, amax=10), "Text")
    g.theme(Th=lambda h, c, l, n: (l, c, h), Card=lambda h, c, l, n: (l - .085, c * .85, h), Lt=lambda h, c, l, n: (l + .13, c * 1.05, h),
            Ln=champagne(.86, .7), Nu=champagne(.88, .95))
    # 0 panel, 1 round picture, then heading, then text; reversed when Open goes back to 0
    for i, k in enumerate(("0", "1", "(1 + Circle)", "(2 + Circle)")):
        g.calc(f"A{i}", EASE.format(f"Open*1.48 - 0.16*{k}"))
    full, circ = f"(1 - {C}Circle)", f"{C}Circle"
    slot = g.tool("Slot", "Dissolve", -3, 4, Background=L(g.empty("NoPicture", -4, 4, 64, 64)), Mix=V(1))
    # moves the whole fade at the bottom of the full picture. As designed it runs from y 432 to 821: 0 lifts its end to the top of the panel
    # (no picture left), 1 drops its start to the bottom (picture everywhere). The round picture has its own edge
    up = f"(821 - 1469*{C}PicEdge)*{full}/{H}"
    cover = "math.min(Foreground.Width, Foreground.Height)"
    # ---- panel
    a = g.bg("Fill", 0, 0, T, H, "Th")
    s = g.bg("Light", -1, 1, T, 454, "Lt", EffectMask=L(g.bg("LightMask", -2, 1, T, 454, Type=fuid("Vertical"), TopLeftAlpha=V(1), BottomLeftAlpha=V(0))))
    a = g.merge("LightM", 0, 1, a, s, .5, 1 - 227 / H, Blend=E(circ))
    a = g.merge("PicFull", 0, 4, a, slot, E(f"Point((324 + ({C}PC.X - 0.5)*{W})/{T}, ({H} - 430)/{H} + {C}PC.Y - 0.5)", "{ 0.5, 0.6 }"),
                Size=E(f"1080/{cover}*{C}Zoom", 1), Blend=E(full, 1))
    s = g.bg("Haze", -1, 5, T, 216, "Th", EffectMask=L(g.bg("HazeMask", -2, 5, T, 216, Type=fuid("Vertical"), TopLeftAlpha=V(0), BottomLeftAlpha=V(.85))))
    a = g.merge("HazeM", 0, 5, a, s, E(f"Point(0.5, 0.5 + {up})", PT()), Blend=E(full, 1))
    a = g.merge("HazeLowM", 0, 6, a, g.bg("HazeLow", -1, 6, T, H, "Th"), E(f"Point(0.5, {1 - 1188 / H:.7f} + {up})", PT(.5, 1 - 1188 / H)), Blend=E(f"0.85*{full}", .85))
    h = E(f"({C}Circle > 0.5) and 367 or 173", 173)
    s = g.bg("Low", -1, 7, T, h, "Card", EffectMask=L(g.bg("LowMask", -2, 7, T, h, Type=fuid("Vertical"), TopLeftAlpha=V(0), BottomLeftAlpha=V(1))))
    a = g.merge("LowM", 0, 7, a, s, E(f"Point(0.5, ({C}Circle > 0.5) and {1 - 637.5 / H:.7f} or {1 - 734.5 / H:.7f} + {up})", "{ 0.5, 0.32 }"))
    a = g.merge("BottomM", 0, 8, a, g.bg("Bottom", -1, 8, T, H, "Card"), E(f"Point(0.5, {1 - 1361 / H:.7f} + {up})", PT(.5, 1 - 1361 / H)))
    a = g.merge("EdgeM", 0, 9, a, g.bg("Edge", -1, 9, 8, H, "Ln"), 4 / T, .5)
    # Fusion keeps the part of the picture outside the tile and would show it on the page: cut it off
    panel = g.tool("Cut", "Crop", 0, 10, Input=L(a), XSize=V(T), YSize=V(H), ClippingMode=fuid("Frame"))
    # ---- round picture: centre 324, 305; 510 px across, 7 px ring
    disc = lambda name, col, row, d, y=305, **kw: g.mask(name, "Ellipse", col, row, T, H, Center=V(f"{{ {324 / T}, {1 - y / H:.7f} }}"), Width=V(d / T), Height=V(d / T), **kw)
    a = g.empty("DiscTile", 4, 4, T)
    a = g.merge("DiscShadeM", 4, 5, a, g.bg("DiscShade", 3, 5, T, H, EffectMask=L(disc("DiscShadeMask", 2, 5, 526, 319, SoftEdge=V(.02)), "Mask")), Blend=V(.4))
    a = g.merge("RingM", 4, 6, a, g.bg("Ring", 3, 6, T, H, "Ln", EffectMask=L(disc("RingMask", 2, 6, 524), "Mask")))
    inner = disc("DiscMask", 2, 7, 510)
    a = g.merge("DiscM", 4, 7, a, g.bg("Disc", 3, 7, T, H, "Th", EffectMask=L(inner, "Mask")))
    round_ = g.merge("PicRound", 4, 8, a, slot, E(f"Point((324 + ({C}PC.X - 0.5)*{W})/{T}, ({H} - 305)/{H} + {C}PC.Y - 0.5)", "{ 0.5, 0.7 }"),
                     Size=E(f"674/{cover}*{C}Zoom", 1), EffectMask=L(inner, "Mask"))
    # ---- heading and line
    # Fusion centres a block of lines on its Center: half the extra lines go above it. One line of text is LINE em high at Line Spacing 1
    rows = lambda s: f"string.len(string.gsub({C}{s}.Value, \"[^\" .. string.char(10) .. \"]\", \"\"))"
    a = g.empty("HeadTile", 7, 5, T)
    n = g.text("Head", 6, 6, T, H, "", f"{C}HeadPx", f"56 + ({C}HeadC.X - 0.5)*{W}",          # stands on the gold line and grows upwards
               f"{H}*(1 - {C}RuleY) - {C}RuleH/2 - {C}HeadPad - ({C}HeadC.Y - 0.5)*{H} - {C}HeadPx*({BASE} + {LINE / 2}*{C}HeadGap*{rows('Head')})")
    g.tools[n]["inputs"].update(StyledText=E(f"{C}Head.Value", ""), LineSpacing=E(f"{C}HeadGap", 1),
                                **{q + "1": E(f"({C}HeadGold > 0.5) and {C}Nu{b} or 1", 1) for q, b in RGB})
    a = g.merge("HeadM", 7, 6, a, n)
    r = g.bg("Rule", 6, 7, 580, E(f"math.max(1, {C}RuleH)", 6), "Ln")
    head = g.merge("RuleM", 7, 7, a, r, E(f"Point({350 / T:.6f}, {C}RuleY)", PT(350 / T, .463)), Blend=E(f"({C}RuleH > 0) and 1 or 0", 1))
    # ---- two free texts under the gold line, moving with it; the first line keeps its place, more lines go down
    a = g.empty("TextTile", 10, 0, T)
    for i, y in ((1, 90), (2, 176)):
        n = g.text(f"Text{i}", 9, i, T, H, "", f"{C}Size{i}", f"58 + ({C}TC{i}.X - 0.5)*{W}",
                   f"{H}*(1 - {C}RuleY) + {y} - ({C}TC{i}.Y - 0.5)*{H} - {C}Size{i}*({BASE} - {LINE / 2}*{C}Gap{i}*{rows(f'Text{i}')})")
        g.tools[n]["inputs"].update(StyledText=E(f"{C}Text{i}.Value", ""), LineSpacing=E(f"{C}Gap{i}", 1),
                                    **{q + "1": E(f"({C}Gold{i} > 0.5) and {C}Nu{b} or 1", 1) for q, b in RGB})
        a = g.merge(f"Text{i}M", 10, i, a, n)
    text = a
    # ---- each layer slides in from the right edge
    at = lambda i, dx=0: E(f"Point(({1600 + dx} + 640*(1 - {C}A{i}))/{W}, 0.5)", "{ 0.8333333, 0.5 }")
    o = g.empty("Canvas", -2, 12)
    s = g.bg("Shade", -2, 11, 40, H, Type=fuid("Horizontal"), TopLeftAlpha=V(0), TopRightAlpha=V(.35))
    o = g.merge("ShadeM", -1, 12, o, s, at(0, -340), Blend=E(f"math.min(1, {C}A0*8)", 1))
    o = g.merge("M1", 0, 12, o, panel, at(0))
    o = g.merge("M2", 4, 12, o, round_, at(1), Blend=E(circ))
    o = g.merge("M3", 7, 12, o, head, at(2))
    o = g.merge("M4", 10, 12, o, text, at(3))
    return g.done("Graph_InfoPanel.setting", "Graph_InfoPanel", [("GI_Slot", "Foreground", "Picture")], o)


IMG = r"E:\Youtube\Image\hsr"
PICS = {"VP_B1_Slot": ("Pic_Character", r"\Character\Portrait\Astra Yao.png"), "VP_B2_Slot": ("Pic_E1", r"\Eidolon\Astra Yao\1.png"), "VP_B3_Slot": ("Pic_E2", r"\Eidolon\Astra Yao\2.png"), "VP_B4_Slot": ("Pic_E4", r"\Eidolon\Astra Yao\4.png"),
        "VP_B5_Slot": ("Pic_E6", r"\Eidolon\Astra Yao\6.png"), "GI_Slot": ("Pic_E6", r"\Eidolon\Astra Yao\6.png"), "GC_Slot": ("Pic_Character", r"\Character\Portrait\Astra Yao.png")}


def page(out, graph, PICS, FRAME, KEYS, names=()):
    """the three Groups already wired over a plain ground; opening the info panel moves the other two by itself"""
    import re
    text, names = names, [graph, ("Graph_CharacterPanel", "Graph_CharacterPanel", "GC_M2"),
             ("Graph_InfoPanel", "Graph_InfoPanel", "GI_M4")]     # saved comps link to the tool inside the Group, not to the Group
    size = "Width = Input { Value = 1920, }, Height = Input { Value = 1080, }, UseFrameFormatSettings = Input { Value = 0, }"
    body = [f"\t\tGraph_Ground = Background {{ NameSet = true, Inputs = {{ {size}, TopLeftRed = Input {{ Value = 0.196, }}, TopLeftGreen = Input {{ Value = 0.043, }}, "
            "TopLeftBlue = Input { Value = 0.063, }, }, ViewInfo = OperatorInfo { Pos = { -110, 132 } }, },"]
    back = "Graph_Ground"
    for j, (pic, file) in enumerate(dict(PICS.values()).items()):
        body.append(f"""\t\t{pic} = Loader {{
\t\t\tNameSet = true,
\t\t\tClips = {{ Clip {{ ID = "Clip1", Filename = "{(IMG + file).replace(chr(92), chr(92) * 2)}", FormatID = "PNGFormat", StartFrame = -1, LengthSetManually = true, TrimIn = 0, TrimOut = 0, ExtendFirst = 0, ExtendLast = 0, Loop = 1, AspectMode = 0, Depth = 0, TimeCode = 0, GlobalStart = 0, GlobalEnd = 100000 }} }},
\t\t\tInputs = {{ PostMultiplyByAlpha = Input {{ Value = 1, }}, ["Gamut.SLogVersion"] = Input {{ Value = FuID {{ "SLog2" }}, }}, }},
\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {j * 110 - 110}, -99 }} }},
\t\t}},""")
    for i, (f, g, o) in enumerate(names):
        s = open(os.path.join(HERE, f + ".setting"), encoding="utf-8").read()
        s = s[s.index(f"\t\t{g} = GroupOperator"):s.rindex("\n\t},")].rstrip()
        s = s.replace("Pos = { 0, 0 },", f"Pos = {{ {i * 220 + 110}, 0 }},", 1)
        s, k = re.subn(r"(\t\t\t\t\t\tSide = Input \{ Value = 0,) \}", r'\1 Expression = "GI_Ctrl.Open", }', s)
        assert k == (i < 2), (f, k)
        for slot, (pic, _) in PICS.items():       # sample pictures and how they are framed
            s = s.replace(f"\t\t\t\t{slot} = Dissolve {{\n\t\t\t\t\tCtrlWZoom = false,\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {{\n",
                          f"\t\t\t\t{slot} = Dissolve {{\n\t\t\t\t\tCtrlWZoom = false,\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {{\n\t\t\t\t\t\tForeground = Input {{ SourceOp = \"{pic}\", Source = \"Output\", }},\n")
        for key, v in FRAME[i].items():
            s, k = re.subn(rf"(\t\t\t\t\t\t{key} = Input \{{ Value = )(?:[-\d.]+|\{{[^}}]*\}}),", rf"\g<1>{v},", s)
            assert k == 1, (key, k)
        for j, v in enumerate(text if i == 0 else (), 1):
            s, k = re.subn(rf'(\t\t\t\t\t\tName{j} = Input \{{ Value = )"[^"]*"', lambda m: m[1] + json.dumps(v, ensure_ascii=False), s)
            assert k == 1, j
        for key, *ks in KEYS[i]:                  # demo animation at 60 fps
            ks = ks if isinstance(ks[0], tuple) else [(ks[0], 0), (ks[1], 1)]
            p = o[:3] + key + "Keys"
            s, k = re.subn(rf"(\t\t\t\t\t\t{key} = Input \{{) Value = [-\d.]+, \}}", rf'\g<1> SourceOp = "{p}", Source = "Value", }}', s, count=1)
            assert k == 1, key
            s = s.replace("\t\t\tTools = ordered() {\n", "\t\t\tTools = ordered() {\n" + keys_text(p, ks), 1)
        body.append(s + ",")
        body.append(f'\t\tGraph_Merge{i + 1} = Merge {{ NameSet = true, Inputs = {{ Background = Input {{ SourceOp = "{back}", Source = "Output", }}, '
                    f'Foreground = Input {{ SourceOp = "{o}", Source = "Output", }}, PerformDepthMerge = Input {{ Value = 0, }}, }}, ViewInfo = OperatorInfo {{ Pos = {{ {i * 220 + 110}, 132 }} }}, }},')
        back = f"Graph_Merge{i + 1}"
    s = "{\n\tTools = ordered() {\n" + "\n".join(body) + f'\n\t}},\n\tActiveTool = "{back}"\n}}\n'
    bare = re.sub(r'"(?:[^"\\]|\\.)*"', '""', s)
    assert bare.count("{") == bare.count("}")
    open(os.path.join(HERE, out), "w", encoding="utf-8", newline="\n").write(s)
    print("wrote", out)


if __name__ == "__main__":
    left, right = character(), info()          # the test pages are written by gen_v_bar_picture and gen_h_bar_picture
    if "test" in sys.argv:
        import numpy as np
        from PIL import Image
        scratch, img, ref = sys.argv[sys.argv.index("test") + 1], r"E:\Youtube\Image\hsr", os.path.join(HERE, "..", "reference", "graph")
        port = Image.open(img + r"\Character\Portrait\Astra Yao.png").convert("RGBA")
        e6 = Image.open(img + r"\Eidolon\Astra Yao\6.png").convert("RGBA")
        fit = {"Zoom": 1.412, "PC": PT(.5 - 118 / W, .5 - 5 / H)}
        seq = (0, .15, .3, .5, 1)
        cv = evaluate(left.tools, "GC_Ctrl", [{}, {"Theme": 5}, {"Visibility": .25}] + [{"Side": v} for v in seq], scratch, port.size)
        iv = evaluate(right.tools, "GI_Ctrl", [dict(fit), dict(fit, Circle=1, PC=PT(.5 - 9 / W, .5 - 3 / H)), dict(fit, Theme=5, Circle=1, Text1="-5.25%", Text2="")]
                      + [dict(fit, Open=v) for v in seq], scratch, e6.size)
        cp, ip = {("GC_Slot", "Foreground"): port}, {("GI_Slot", "Foreground"): e6}
        ground = Image.new("RGB", (W, H), (50, 11, 16))
        R = lambda g, v, p: render(g.tools, v, g.output, p)
        still = over(ground, R(left, cv[0], cp)); still.save(os.path.join(scratch, "p_left.png"))
        for k, name in ((0, "full"), (1, "circle")):
            im = over(ground, R(right, iv[k], ip)); im.save(os.path.join(scratch, f"p_{name}.png"))
        S = Image.new("RGB", (1920 + 2 * 660, 1080))
        S.paste(Image.open(os.path.join(ref, "vertical-eidolon.png")).convert("RGB").crop((0, 0, 960, 1080)), (0, 0)); S.paste(still.crop((0, 0, 960, 1080)), (960, 0))
        S = S.crop((0, 0, 1920, 1080)); S.save(os.path.join(scratch, "cmp_left.png"))
        S = Image.new("RGB", (4 * 650, 1080))
        for i, f in enumerate(("info-panel-full.png", None, "info-panel-circle.png", None)):
            im = Image.open(os.path.join(ref, f)) if f else Image.open(os.path.join(scratch, ("p_full.png", "p_circle.png")[i // 2]))
            S.paste(im.convert("RGB").crop((1280, 0, 1920, 1080)), (i * 650, 0))
        S.save(os.path.join(scratch, "cmp_right.png"))
        S = Image.new("RGB", (3 * 960, 3 * 540))
        from concurrent.futures import ThreadPoolExecutor
        jobs = [lambda: over(ground, R(left, cv[1], cp), R(right, iv[2], ip)), lambda: over(ground, R(left, cv[2], cp))]
        jobs += [lambda i=i: over(ground, R(left, cv[3 + i], cp), R(right, iv[3 + i], ip)) for i in range(len(seq))]
        with ThreadPoolExecutor(4) as ex:
            ims = list(ex.map(lambda f: f(), jobs))
        for i, im in enumerate(ims):
            S.paste(im.resize((960, 540)), (i % 3 * 960, i // 3 * 540))
        S.save(os.path.join(scratch, "p_motion.png"))
