"""Explainer board for clip 4 (simulation: upgrade paths + line graphs) of the "Aha VS Pearl" guide, V2 Adjustment Clip.

Same board / slide / page-gate system as gen_clip3_board.py (skill resolve-explainer-board).
One round: the board slides in when the skill section starts and leaves before transition T3.

Times are seconds of Clip.srt, which is timeline time from 01:00:00:00. The V2 Adjustment Clip starts
at timeline frame 221726 = 5726 frames after the timeline start, so comp frame = srt*60 - 5726.

Clip 4 has no facecam (user removed it): the bottom of the board is free.

usage: python -I gen_board_aha_clip4.py <empty comp> <out.comp> <adj clip start frame>
"""
import re
import sys

ADJ_START = int(sys.argv[3]) - 216000   # Adjustment Clip start, absolute timeline frame
FPS = 60
FONT = "Open Sans Sukhumvit"
NAVY = (0.031, 0.157, 0.318)
FRAME_GOLD = (0.988, 0.8, 0.216)
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
GREY = (0.55, 0.6, 0.68)
BLUE = (0.12, 0.58, 1.0)
CARD = (0.06, 0.22, 0.42)
DOWN = (0.8, 0.82, 0.88)
PINK = (1.0, 0.45, 0.45)
EMOTE = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\Elation\\\\"
COMP_LEN = int(sys.argv[4]) if len(sys.argv) > 4 else 30124


def ts(mm, ss):
    return mm * 60 + ss


def F(t):
    return int(round(t * FPS)) - ADJ_START


def clamp(e):
    return f"min(max({e},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


SLIDE = 50
REVEAL = 15
BOARD_ALPHA = 0.9          # navy fill only; frame, cards and text stay opaque (user default)
ROUNDS = [(ts(5, 51.7), ts(14, 11.5))]

tools = []
loaders = {}


def inp(name, value=None, expr=None, src=None, out="Output"):
    if src:
        return f'{name} = Input {{ SourceOp = "{src}", Source = "{out}", }},'
    parts = []
    if value is not None:
        parts.append(f"Value = {value},")
    if expr is not None:
        parts.append(f'Expression = "{expr}",')
    return f"{name} = Input {{ {' '.join(parts)} }},"


FRAME = [inp("Width", 1920), inp("Height", 1080), inp("UseFrameFormatSettings", 1),
         inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }')]
MASK = [inp("Filter", 'FuID { "Fast Gaussian" }'), inp("MaskWidth", 1920), inp("MaskHeight", 1080),
        inp("PixelAspect", "{ 1, 1 }"), inp("UseFrameFormatSettings", 1), inp("ClippingMode", 'FuID { "None" }')]


def add(name, ttype, inputs):
    tools.append((name, ttype, inputs, 0, 0))


class Chain:
    def __init__(self, prefix, canvas_color=None, alpha=1.0):
        self.p = prefix
        self.out = prefix + "Canvas"
        if canvas_color:
            add(self.out, "Background", FRAME + [inp("TopLeftRed", canvas_color[0]),
                                                 inp("TopLeftGreen", canvas_color[1]),
                                                 inp("TopLeftBlue", canvas_color[2]),
                                                 inp("TopLeftAlpha", alpha)])
        else:
            add(self.out, "Background", FRAME + [inp("TopLeftAlpha", 0)])

    def merge(self, src, blend_expr, extra=()):
        m = f"{src}_M"
        add(m, "Merge", [inp("Background", src=self.out), inp("Foreground", src=src),
                         inp("Blend", 0, blend_expr), inp("PerformDepthMerge", 0)] + list(extra))
        self.out = m

    def text(self, name, s, x, y, size, color, at, style="Bold", rise=0.025):
        name = self.p + name
        s = s.replace("\n", "\\n")
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        add(name, "TextPlus", FRAME + [
            inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", f'"{style}"'),
            inp("Size", size), inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"),
            inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2]),
        ])
        self.merge(name, clamp(f"(time-{F(at)})/{REVEAL}"))

    def rect(self, name, x, y, w, h, color, at, radius=0.0, grow=0, solid=True, border=0.0, rise=0.025):
        name = self.p + name
        if grow:
            g = smooth(clamp(f"(time-{F(at)})/{grow}"))
            size = [inp("Center", f"{{ {x - w / 2}, {y} }}", f"Point({x - w / 2}+{w}*{g}/2, {y})"),
                    inp("Width", w, f"{w}*{g}")]
        elif at is None:
            size = [inp("Center", f"{{ {x}, {y} }}"), inp("Width", w)]
        else:
            e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
            size = [inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"), inp("Width", w)]
        extra = [] if solid else [inp("Solid", 0), inp("BorderWidth", border)]
        add(name + "Mask", "RectangleMask", MASK + size + [inp("Height", h), inp("CornerRadius", radius)] + extra)
        add(name, "Background", FRAME + [
            inp("EffectMask", src=name + "Mask", out="Mask"),
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
        self.merge(name, "1" if grow or at is None else clamp(f"(time-{F(at)})/{REVEAL}"))

    def hline(self, name, x0, x1, y, at, color=GOLD):
        self.rect(name, (x0 + x1) / 2, y, x1 - x0, 0.004, color, at, grow=20)

    def card(self, name, x, y, w, h, at, edge=GOLD):
        self.rect(name + "E", x, y, w + 0.004, h + 0.007, edge, at, radius=0.08)
        self.rect(name + "F", x, y, w, h, CARD, at, radius=0.08)

    def dot(self, name, x, y, d, color, at):
        name = self.p + name
        e = smooth(clamp(f"(time-{F(at)})/10"))
        add(name + "Mask", "EllipseMask", MASK + [inp("Center", f"{{ {x}, {y} }}"),
                                                  inp("Width", d, f"{d}*{e}"),
                                                  inp("Height", d, f"{d}*{e}")])
        add(name, "Background", FRAME + [
            inp("EffectMask", src=name + "Mask", out="Mask"),
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
        self.merge(name, "1")

    def img(self, name, file, px, x, y, w, at, rise=0.025):
        """PNG emote, w = width as a fraction of the frame, rises + fades in like text."""
        name = self.p + name
        loaders[name] = file
        add(name, "Loader", [inp("Loop", 1), inp("PostMultiplyByAlpha", 1),
                             inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }')])
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        self.merge(name, clamp(f"(time-{F(at)})/{REVEAL}"),
                   [inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"),
                    inp("Size", round(w * 1920 / px, 4))])


# ================================================================ the board
board = Chain("C4_Board", NAVY, alpha=BOARD_ALPHA)
board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02,
           solid=False, border=0.0025)

pages = []
TITLE_Y, TITLE_S = 0.855, 0.064


def page(prefix, title, t_title):
    c = Chain(prefix)
    c.text("Title", title, 0.5, TITLE_Y, TITLE_S, FRAME_GOLD, t_title)
    c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, t_title + 0.3)
    return c


# ---- helpers for this clip
def bar(c, name, x0, y, w, h, color, at, label=None, lsize=0.034, grow=30):
    c.rect(name, x0 + w / 2, y, w, h, color, at, radius=0.3, grow=grow)
    if label:
        c.text(name + "V", label, x0 + w + 0.05, y, lsize, WHITE, at + grow / 60, rise=0)


def chain(c, items, y=0.52, h=0.3):
    for k, (hd, body, at, col) in enumerate(items):
        x = 0.2 + k * 0.3
        c.card(f"K{k}", x, y, 0.26, h, at, edge=ORANGE if col == ORANGE else GOLD)
        c.text(f"K{k}H", hd, x, y + h / 2 - 0.075, 0.036, GREY, at)
        c.text(f"K{k}T", body, x, y - 0.03, 0.036, col, at)
        if k:
            c.text(f"A{k}", "»", x - 0.15, y, 0.055, FRAME_GOLD, at - 0.3)


def win(a, z, fin=15, fout=15):
    """1 inside [a, z), fading in over fin frames and out over fout frames before z."""
    return f"{clamp(f'(time-{F(a)})/{fin}')}*{clamp(f'({F(z)}-time)/{fout}')}"


def wrect(c, name, x, y, w, h, color, blend, radius=0.0, alpha=1.0, cx=None):
    """Rectangle whose visibility is the expression `blend`; cx = Center x expression (moves it)."""
    name = c.p + name
    ctr = inp("Center", f"{{ {x}, {y} }}", f"Point({cx}, {y})") if cx else inp("Center", f"{{ {x}, {y} }}")
    add(name + "Mask", "RectangleMask", MASK + [ctr, inp("Width", w), inp("Height", h), inp("CornerRadius", radius)])
    add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask"),
                                     inp("TopLeftRed", color[0] * alpha), inp("TopLeftGreen", color[1] * alpha),
                                     inp("TopLeftBlue", color[2] * alpha), inp("TopLeftAlpha", alpha)])
    c.merge(name, blend)


def wtext(c, name, s, x, y, size, color, blend, cx=None):
    name = c.p + name
    s = s.replace("\n", "\\n")
    ctr = inp("Center", f"{{ {x}, {y} }}", f"Point({cx}, {y})") if cx else inp("Center", f"{{ {x}, {y} }}")
    add(name, "TextPlus", FRAME + [inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'),
                                   inp("Size", size), ctr,
                                   inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2])])
    c.merge(name, blend)


def wimg(c, name, file, px, x, y, w, blend, cx):
    name = c.p + name
    loaders[name] = file
    add(name, "Loader", [inp("Loop", 1), inp("PostMultiplyByAlpha", 1), inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }')])
    c.merge(name, blend, [inp("Center", f"{{ {x}, {y} }}", f"Point({cx}, {y})"), inp("Size", round(w * 1920 / px, 4))])


IMG = {"Silver Wolf": ("SW999.png", 256), "Pearl": ("Pearl.png", 256), "Nihilux": ("Nihilux\\\\4.png", 510),
       "Evanescia": ("Evanescia.png", 256), "Aventurine": ("Aventurine Waveflair.png", 256)}
SP = 0.38          # carousel spacing between card centres


def carousel(c, row, y, label, lcol, t_in, cards):
    """Horizontal carousel: the current card sits at x 0.5, the others slide away and fade out.
    cards = [(gold label, text, character key or None, time it becomes current)]."""
    c.text(f"R{row}L", label, 0.12, y, 0.038, lcol, t_in)
    idx = "+".join(smooth(clamp(f"(time-{F(t)})/18")) for _, _, _, t in cards[1:]) or "0"
    shown = clamp(f"(time-{F(cards[0][3])})/15")
    for k, (gl, txt, who, t) in enumerate(cards):
        p = f"R{row}C{k}"
        off = f"({k}-({idx}))*{SP}"
        b = f"{clamp(f'1-2*abs({k}-({idx}))')}*{shown}"
        wrect(c, p + "E", 0.5, y, 0.364, 0.207, ORANGE if lcol == ORANGE else GOLD, b, 0.08, cx=f"0.5+{off}")
        wrect(c, p + "F", 0.5, y, 0.36, 0.2, CARD, b, 0.08, cx=f"0.5+{off}")
        tx = 0.54 if who else 0.5
        if who:
            f, px = IMG[who]
            wimg(c, p + "I", EMOTE + f, px, 0.385, y, 0.065, b, f"0.385+{off}")
        wtext(c, p + "G", gl, tx, y + 0.045, 0.028, GREY, b, f"{tx}+{off}")
        wtext(c, p + "T", txt, tx, y - 0.022, 0.042, WHITE, b, f"{tx}+{off}")


GX0, GW, GY0, GH = 0.13, 0.74, 0.2, 0.5


def graph(c, at, pearl, nop, vmax):
    """Line graph: x = ทอง 0..10, y = DMG as x of the base team. Lines draw left to right."""
    c.rect("AxX", GX0 + GW / 2, GY0, GW, 0.003, GREY, at, grow=30)
    c.rect("AxY", GX0, GY0 + GH / 2, 0.0018, GH, GREY, at)
    c.text("AxYT", "ดาเมจ (เท่าของทีมพื้นฐาน)", GX0 + 0.1, GY0 + GH + 0.022, 0.024, GREY, at)
    c.text("AxXT", "ทอง", GX0 + GW + 0.035, GY0, 0.026, GREY, at)
    for g in range(11):
        c.text(f"Tk{g}", str(g), GX0 + g * GW / 10, GY0 - 0.035, 0.026, GREY, at + 0.2, rise=0)
    for v in range(2, int(vmax) + 1, 2):
        c.text(f"Vy{v}", f"×{v}", GX0 - 0.03, GY0 + v / vmax * GH, 0.024, GREY, at + 0.2, rise=0)
    for name, vals, col, lab in (("LN", nop, NOPC, "ไม่กด Pearl"), ("LP", pearl, BLUE, "กด Pearl")):
        pts = [(GX0 + g * GW / 10, GY0 + v / vmax * GH) for g, v in enumerate(vals)]
        GPTS[(c.p, name)] = (pts, col)
        line(c, name, pts, col, at + 0.5, 100, 0.006)
        c.text(name + "E", f"×{vals[-1]:.1f}", pts[-1][0] + 0.045, pts[-1][1], 0.032, col, at + 2.2, rise=0)
    c.rect("LgP", 0.2, 0.65, 0.03, 0.012, BLUE, at, radius=0.3)
    c.text("LgPT", "กด Pearl", 0.265, 0.65, 0.028, WHITE, at)
    c.rect("LgN", 0.2, 0.6, 0.03, 0.012, NOPC, at, radius=0.3)
    c.text("LgNT", "ไม่กด Pearl", 0.28, 0.6, 0.028, WHITE, at)


def line(c, name, pts, color, at, dur, width=0.005):
    name = c.p + name
    x0, x1 = pts[0][0] - 0.01, pts[-1][0] + 0.01
    g = smooth(clamp(f"(time-{F(at)})/{dur}"))
    w = x1 - x0
    add(name + "Rev", "RectangleMask", MASK + [
        inp("Center", f"{{ {x0}, 0.5 }}", f"Point({x0}+{w}*{g}/2, 0.5)"), inp("Width", 0, f"{w}*{g}"), inp("Height", 1)])
    p = ", ".join(f"{{ Linear = true, X = {x - 0.5:.5f}, Y = {y - 0.5:.5f}, LX = 0, LY = 0, RX = 0, RY = 0 }}"
                  for x, y in pts)
    add(name + "Mask", "PolylineMask", MASK + [
        inp("BorderWidth", width), inp("Polyline", f"Polyline {{ Points = {{ {p} }} }}"),
        inp("EffectMask", src=name + "Rev", out="Mask"), inp("PaintMode", 'FuID { "Minimum" }')])
    add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask"),
                                     inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
    c.merge(name, "1")


NOPC = (0.64, 0.74, 0.88)   # blue-tinted grey: ไม่กด / ไม่มี Pearl on every graph (grey = without)
HL_EDGE = (0.85, 0.87, 0.9)  # slightly dimmed white edge around highlighted line stretches
GPTS = {}          # (page prefix, line name) -> (points, colour), filled by graph()


def wline(c, name, pts, color, width, blend):
    """Static polyline (no draw-on), visible by the expression `blend`."""
    name = c.p + name
    p = ", ".join(f"{{ Linear = true, X = {x - 0.5:.5f}, Y = {y - 0.5:.5f}, LX = 0, LY = 0, RX = 0, RY = 0 }}"
                  for x, y in pts)
    add(name + "Mask", "PolylineMask", MASK + [inp("BorderWidth", width),
                                              inp("Polyline", f"Polyline {{ Points = {{ {p} }} }}")])
    add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask"),
                                     inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
    c.merge(name, blend)


def hl(c, name, g0, g1, label, a, z, col=ORANGE):
    """Highlight in [a, z): the mentioned stretch of the line(s) gets a bright white edge (a thick white
    stroke with the line redrawn on top), plus the explanation under the graph. A single ทอง g lights the
    step into it (g-1 .. g). col == DOWN lights only the 'ไม่กด Pearl' line, otherwise both."""
    b = win(a, z)
    if g0 is not None:
        lo, hi = (g0 - 1, g1) if g0 == g1 else (g0, g1)
        for ln in (("LN",) if col == NOPC else ("LN", "LP")):
            pts, lc = GPTS[(c.p, ln)]
            seg = pts[lo:hi + 1]
            wline(c, f"{name}{ln}W", seg, HL_EDGE, 0.0115, b)
            wline(c, f"{name}{ln}C", seg, lc, 0.006, b)
    wtext(c, name + "T", label, 0.5, 0.085, 0.038, col, b)


# ---- data: DMG as x of the base team, ทอง 0..10 (Pearl_vs_Aha_Results.xlsx, "กรณีเสริม" tables)
SW_P = [1, 1.394, 1.945, 2.340, 3.099, 3.912, 5.682, 7.406, 9.310, 10.893, 13.082]
SW_N = [1, 1.185, 1.386, 1.843, 2.332, 2.907, 3.333, 4.209, 5.327, 6.625, 7.793]
EV_P = [1, 1.519, 2.407, 3.051, 3.786, 4.434, 5.488, 6.738, 8.324, 10.016, 12.053]
EV_N = [1, 1.393, 1.744, 2.108, 2.578, 3.034, 3.388, 3.718, 4.866, 5.773, 7.664]
AV_P = [1, 1.304, 1.894, 2.442, 3.022, 3.821, 4.557, 5.347, 6.350, 7.256, 8.383]
AV_N = [1, 1.281, 1.792, 2.082, 2.499, 3.094, 3.692, 4.175, 4.515, 5.040, 5.236]

ROW1, ROW2 = 0.57, 0.3

# ---- 1: assumptions
c = page("C4_P1", "สถานการณ์จำลอง", ts(5, 52.2))
c.text("Note", "คำนวณจากความเข้าใจจากคลิป CE Server ยังไม่ได้ลองเล่นจริง", 0.5, 0.735, 0.03, GREY, ts(5, 55.9))
for k, (hd, body, sub, at, at2) in enumerate([
        ("เทียบ 2 กรณี", "กด Pearl\nไม่กด Pearl", "", ts(6, 22.2), None),
        ("ทีมพื้นฐานเดียวกัน", "ทั้ง 2 กรณี\nเริ่มจากทีมเดียวกัน", "1 ทอง = 1 การันตี limited", ts(6, 30.1), ts(6, 42.5)),
        ("อัปต่ออีก 10 ทอง", "ทุกทองเลือก\nทางที่ดีที่สุด", "", ts(6, 57.2), None)]):
    x = 0.2 + k * 0.3
    c.card(f"C{k}", x, 0.44, 0.27, 0.44, at, edge=GOLD)
    c.dot(f"N{k}", x, 0.6, 0.04, FRAME_GOLD, at)
    c.text(f"NT{k}", str(k + 1), x, 0.595, 0.036, NAVY, at, rise=0)
    c.text(f"H{k}", hd, x, 0.51, 0.04, FRAME_GOLD, at)
    c.text(f"B{k}", body, x, 0.4, 0.036, WHITE, at + 0.4)
    if sub:
        c.text(f"S{k}", sub, x, 0.29, 0.026, GREY, at2)
pages.append((ts(5, 51.7), ts(7, 8.5), c.out))

# ---- 2: Silver Wolf upgrade paths
c = page("C4_P2", "ทีม Silver Wolf 999: ลำดับการอัปเกรด", ts(7, 9.0))
carousel(c, 0, ROW1, "ไม่กด Pearl", WHITE, ts(7, 11.1), [
    ("ทอง 1–2", "Silver Wolf E2", "Silver Wolf", ts(7, 13.7)),
    ("ทอง 3–4", "Yao Guang E2", None, ts(7, 18.2)),
    ("ทอง 5", "LC Silver Wolf", "Silver Wolf", ts(7, 20.0)),
    ("ทอง 6", "LC Yao Guang", None, ts(7, 22.3)),
    ("ทอง 7", "Nihilux", "Nihilux", ts(7, 23.9)),
    ("ทอง 8–10", "Nihilux E2S1", "Nihilux", ts(7, 25.2))])
carousel(c, 1, ROW2, "กด Pearl", ORANGE, ts(7, 27.0), [
    ("ทอง 1", "Pearl", "Pearl", ts(7, 29.1)),
    ("ทอง 2", "Nihilux", "Nihilux", ts(7, 30.3)),
    ("ทอง 3–4", "Silver Wolf E2", "Silver Wolf", ts(7, 31.7)),
    ("ทอง 5–6", "Pearl E2", "Pearl", ts(7, 33.9)),
    ("ทอง 7", "LC Silver Wolf", "Silver Wolf", ts(7, 36.3)),
    ("ทอง 8", "LC Pearl", "Pearl", ts(7, 38.9)),
    ("ทอง 9–10", "Yao Guang E2", None, ts(7, 40.8))])
pages.append((ts(7, 8.5), ts(7, 43.4), c.out))

# ---- 3: Silver Wolf graph
c = page("C4_P3", "ทีม Silver Wolf 999: ดาเมจเทียบกัน", ts(7, 43.8))
graph(c, ts(7, 44.0), SW_P, SW_N, 14)
hl(c, "H1", 1, 5, "นำตั้งแต่ทองแรกๆ ราว 20–40%", ts(7, 45.2), ts(7, 50.1))
hl(c, "H2", 6, 6, "ทอง 6: ได้ Pearl E2 » ห่างขึ้นเป็น ~70%", ts(7, 50.1), ts(7, 58.7))
hl(c, "H3", 6, 10, "ห่างราว 65–75% ไปจนถึงทอง 10", ts(7, 58.7), ts(8, 1.4))
hl(c, "H4", 7, 7, "ไม่กด Pearl ได้ Nihilux มาช่วยที่ทอง 7", ts(8, 1.4), ts(8, 6.0), NOPC)
hl(c, "H5", None, None, "Pearl + Nihilux ไปได้ไกลกว่ามี Nihilux อย่างเดียวมาก", ts(8, 6.0), ts(8, 21.0))
pages.append((ts(7, 43.4), ts(8, 20.7), c.out))

# ---- 4: Evanescia upgrade paths
c = page("C4_P4", "ทีม Evanescia: ลำดับการอัปเกรด", ts(8, 21.2))
carousel(c, 0, ROW1, "ไม่กด Pearl", WHITE, ts(8, 23.2), [
    ("ทอง 1", "Evanescia E1", "Evanescia", ts(8, 30.2)),
    ("ทอง 2", "LC Evanescia", "Evanescia", ts(8, 32.9)),
    ("ทอง 3", "Yao Guang E1", None, ts(8, 35.6)),
    ("ทอง 4", "Evanescia E2", "Evanescia", ts(8, 38.0)),
    ("ทอง 5", "Yao Guang E2", None, ts(8, 39.5)),
    ("ทอง 6", "LC Yao Guang", None, ts(8, 41.0)),
    ("ทอง 7", "Nihilux", "Nihilux", ts(8, 43.2)),
    ("ทอง 8", "LC Nihilux", "Nihilux", ts(8, 45.6)),
    ("ทอง 9–10", "Nihilux E2", "Nihilux", ts(8, 46.8))])
carousel(c, 1, ROW2, "กด Pearl", ORANGE, ts(8, 49.0), [
    ("ทอง 1", "Pearl", "Pearl", ts(8, 51.9)),
    ("ทอง 2", "Nihilux", "Nihilux", ts(8, 53.3)),
    ("ทอง 3", "Evanescia E1", "Evanescia", ts(8, 54.8)),
    ("ทอง 4", "Pearl E1", "Pearl", ts(8, 57.3)),
    ("ทอง 5–6", "Nihilux E2", "Nihilux", ts(8, 58.5)),
    ("ทอง 7", "Pearl E2", "Pearl", ts(9, 0.6)),
    ("ทอง 8", "Yao Guang E1", None, ts(9, 3.1)),
    ("ทอง 9", "LC Nihilux", "Nihilux", ts(9, 5.0)),
    ("ทอง 10", "LC Evanescia", "Evanescia", ts(9, 6.6))])
pages.append((ts(8, 20.7), ts(9, 8.6), c.out))

# ---- 5: Evanescia graph
c = page("C4_P5", "ทีม Evanescia: ดาเมจเทียบกัน", ts(9, 9.0))
graph(c, ts(9, 9.2), EV_P, EV_N, 13)
hl(c, "H1", 2, 2, "แค่ทอง 2 ฝั่งกด Pearl ก็นำ ~38%", ts(9, 12.8), ts(9, 17.9))
hl(c, "H2", 7, 7, "ทอง 7: ห่างกันถึง ~81%", ts(9, 17.9), ts(9, 22.2))
hl(c, "H3", 7, 10, "ไม่กด Pearl ได้ Nihilux มาช่วยไล่ตามบ้าง", ts(9, 22.2), ts(9, 26.3), NOPC)
hl(c, "H4", 10, 10, "ทอง 10: ฝั่งกด Pearl ยังนำ ~57%", ts(9, 26.3), ts(9, 31.4))
hl(c, "H5", None, None, "กด Nihilux: ไม่มี Pearl +9.7%  ·  มี Pearl +58.5%", ts(9, 31.4), ts(9, 45.0))
pages.append((ts(9, 8.6), ts(9, 44.4), c.out))

# ---- 6: Aventurine upgrade paths
c = page("C4_P6", "ทีม Aventurine: ลำดับการอัปเกรด", ts(9, 44.8))
c.text("Note", "หลายคนน่าจะเล่น Aventurine กับทีม Ashveil / Blade มากกว่า ทำไว้เผื่อคนที่สนใจ", 0.5, 0.12, 0.03,
       GREY, ts(9, 50.9))
carousel(c, 0, ROW1, "ไม่กด Pearl", WHITE, ts(10, 2.4), [
    ("ทอง 1–2", "Aventurine E2", "Aventurine", ts(10, 4.4)),
    ("ทอง 3–4", "Yao Guang E2", None, ts(10, 6.5)),
    ("ทอง 5", "Nihilux", "Nihilux", ts(10, 8.8)),
    ("ทอง 6–8", "Nihilux E2S1", "Nihilux", ts(10, 10.0)),
    ("ทอง 9–10", "อัปส่วนอื่นต่อ", None, ts(10, 11.4))])
carousel(c, 1, ROW2, "กด Pearl", ORANGE, ts(10, 15.5), [
    ("ทอง 1", "Pearl", "Pearl", ts(10, 17.7)),
    ("ทอง 2", "Nihilux", "Nihilux", ts(10, 18.8)),
    ("ทอง 3–4", "Aventurine E2", "Aventurine", ts(10, 21.5)),
    ("ทอง 5–10", "Eidolon ตัวอื่นๆ", None, ts(10, 23.5))])
pages.append((ts(9, 44.4), ts(10, 25.6), c.out))

# ---- 7: Aventurine graph
c = page("C4_P7", "ทีม Aventurine: ดาเมจเทียบกัน", ts(10, 26.0))
graph(c, ts(10, 26.4), AV_P, AV_N, 9)
hl(c, "H1", 1, 2, "2 ทองแรกแทบเท่ากัน ห่างแค่ 2–6%", ts(10, 28.2), ts(10, 40.3))
hl(c, "H2", 3, 3, "ทอง 3: ฝั่ง Pearl ดัน Aventurine E2 (+24–29% ต่อทอง)", ts(10, 40.3), ts(10, 56.8))
hl(c, "H3", 4, 7, "ทอง 4–7: ห่าง ~20% » 23–28%", ts(10, 56.8), ts(11, 6.9))
hl(c, "H4", 8, 10, "ทอง 8–10: ห่างจาก 28% เป็น ~60%", ts(11, 6.9), ts(11, 26.5))
pages.append((ts(10, 25.6), ts(11, 26.0), c.out))

# ---- 8: Nihilux is better with Pearl
c = page("C4_P8", "Nihilux เก่งขึ้นมากเมื่อมี Pearl", ts(11, 26.5))
c.rect("LgN", 0.36, 0.72, 0.03, 0.035, NOPC, ts(11, 38.2), radius=0.2)
c.text("LgNT", "ไม่มี Pearl", 0.44, 0.72, 0.032, WHITE, ts(11, 38.2))
c.rect("LgP", 0.56, 0.72, 0.03, 0.035, BLUE, ts(11, 38.2), radius=0.2)
c.text("LgPT", "มี Pearl", 0.625, 0.72, 0.032, WHITE, ts(11, 38.2))
K = 0.0078
for r, (team, a, b, at, at2, mult, atm) in enumerate([
        ("Silver Wolf", 26.3, 39.5, ts(11, 42.3), ts(11, 49.1), "≈ 2 เท่า", ts(11, 51.8)),
        ("Aventurine", 23.8, 45.2, ts(11, 57.3), ts(11, 59.9), "≈ 2 เท่า", ts(12, 0.5)),
        ("Evanescia", 9.7, 58.5, ts(12, 5.4), ts(12, 9.8), "≈ 6 เท่า", ts(12, 12.6))]):
    y = 0.58 - r * 0.15
    c.text(f"T{r}", team, 0.17, y, 0.04, WHITE, at)
    bar(c, f"T{r}A", 0.29, y + 0.033, a * K, 0.05, NOPC, at, f"+{a}%", 0.03)
    bar(c, f"T{r}B", 0.29, y - 0.03, b * K, 0.05, BLUE, at2, f"+{b}%", 0.034)
    c.text(f"T{r}M", mult, 0.9, y, 0.04, ORANGE, atm)
pages.append((ts(11, 26.0), ts(12, 15.0), c.out))

# ---- 9: reason 1, four Elation characters
c = page("C4_P9", "เหตุผล 1: ตัวปิติสุขครบ 4 ตัว", ts(12, 15.5))
c.text("L1", "Nihilux ปลด Innate Trace ให้ตัวปิติสุขทุกตัวในทีม", 0.5, 0.71, 0.034, WHITE, ts(12, 17.6))
for k in range(4):
    x = 0.26 + k * 0.16
    col = FRAME_GOLD if k < 3 else DOWN
    c.dot(f"D{k}", x, 0.5, 0.11, col, ts(12, 21.8) + (0 if k < 3 else 2.2) + k * 0.15)
    if k < 3:                          # Elation emotes inside the gold circles
        f, px = [("SW999.png", 256), ("Evanescia.png", 256), ("Sparxie.png", 246)][k]
        c.img(f"DI{k}", EMOTE + f, px, x, 0.5, 0.1, ts(12, 21.8) + k * 0.15 + 0.1, rise=0)
    if k < 3:
        c.text(f"DL{k}", "ปิติสุข", x, 0.35, 0.034, WHITE, ts(12, 21.8))
    else:                              # Huohuo's label fades out as Pearl takes the slot
        c.img("DIH", "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\HuoHuo.png", 390, x, 0.5, 0.1,
              ts(12, 24.1), rise=0)    # Pearl's gold circle + emote cover it later
        wtext(c, f"DL{k}", "Huohuo", x, 0.35, 0.034, GREY, win(ts(12, 24.0), ts(12, 28.3)))
c.dot("DP", 0.74, 0.5, 0.11, FRAME_GOLD, ts(12, 28.1))
c.img("DPI", EMOTE + "Pearl.png", 256, 0.74, 0.5, 0.1, ts(12, 28.1), rise=0)
c.text("DPL", "Pearl", 0.74, 0.35, 0.036, ORANGE, ts(12, 28.1), rise=0)
c.text("L2", "3 » 4 ตัว = เปิด Innate Trace เพิ่มอีก 1 คน", 0.5, 0.2, 0.04, ORANGE, ts(12, 30.9))
pages.append((ts(12, 15.0), ts(12, 40.3), c.out))

# ---- 10: reason 2, Pearl's ult matters more
c = page("C4_P10", "เหตุผล 2: อัลติ Pearl มีความหมายมากขึ้น", ts(12, 40.8))
chain(c, [("เดิม", "อัลติ Pearl\nเร่งแอคชัน + Extra Turn", ts(12, 42.3), WHITE),
          ("พอมี Nihilux", "แจกจุดขำขัน / เจ๋งแจ๋ว\n10% ของ stat", ts(12, 48.8), WHITE),
          ("ยิ่งคอมโบ", "Silver Wolf » MMR\nEvanescia » พลังงาน", ts(13, 2.1), ORANGE)], y=0.47, h=0.38)
c.text("B", "ทีม Evanescia เลยต่างกันเยอะที่สุด", 0.5, 0.18, 0.04, ORANGE, ts(13, 13.7))
pages.append((ts(12, 40.3), ts(13, 18.2), c.out))

# ---- 11: why gold 8-10 widens
c = page("C4_P11", "ทำไมช่วงทอง 8–10 ห่างขึ้นมาก?", ts(13, 18.7))
c.text("L1", "ไม่มี Pearl: ตัวปิติสุขแท้มีแค่ ~3 ตัว » ช่องทางอัปเกรดน้อย", 0.5, 0.72, 0.032, WHITE, ts(13, 32.3))
c.text("L2", "มี Pearl: ได้ Eidolon + ไลท์โคนของ Pearl ให้อัปเพิ่มอีกตัว", 0.5, 0.65, 0.032, WHITE, ts(13, 42.9))
c.text("Hd", "ดาเมจที่เพิ่มต่อทอง ช่วงท้าย", 0.5, 0.55, 0.03, GREY, ts(13, 52.3))
K = 0.02
for r, (who, v, lab, at, col) in enumerate([("ไม่มี Pearl", 12, "+4–12%", ts(14, 0.4), NOPC),
                                            ("มี Pearl", 19, "+14–19%", ts(14, 3.2), BLUE)]):
    y = 0.46 - r * 0.11
    c.text(f"R{r}N", who, 0.19, y, 0.038, WHITE, at)
    bar(c, f"R{r}B", 0.29, y, v * K, 0.065, col, at, lab, 0.036)
c.text("Ex", "อัปต่อจริงๆ ต้องดัน Eidolon สูงๆ ของ DPS ซึ่งใช้ทองเยอะ", 0.5, 0.2, 0.032, GREY, ts(14, 5.3))
pages.append((ts(13, 18.2), ts(14, 14.0), c.out))

# page gates
last = board.out
for k, (a, z, out) in enumerate(pages):
    gate = f"{clamp(f'(time-{F(a)})/15')}*{clamp(f'({F(z)}-time)/20')}"
    name = f"C4_Page{k + 1}"
    add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                        inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
    last = name

ws = []
for a, z in ROUNDS:
    ws.append(f"({smooth(clamp(f'(time-{F(a)})/{SLIDE}'))}-{smooth(clamp(f'(time-{F(z)})/{SLIDE}'))})")
w = "+".join(ws)
add("C4_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("C4_MoBlur", "DirectionalBlur", [inp("Input", src="C4_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)
add("C4_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="C4_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])

# ================================================================ layout (resolve-basic §1)
COL, ROW, GAP = 110, 33, 1
comps = ["C4_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "C4_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")]
          for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
names = {n for n, *_ in tools}
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL
    top = MAIN - (len(spine) - 1) * ROW if pre == "C4_Board" else 0
    pos[pre + "Canvas"] = (xm, top - ROW)
    for k, m in enumerate(spine):
        y = top + k * ROW
        pos[m] = (xm, y)
        pos[m[:-2]] = (xm - COL, y)
        if m[:-2] + "Mask" in names:
            pos[m[:-2] + "Mask"] = (xm - 2 * COL, y)
        if m[:-2] + "Rev" in names:            # line graph: grow mask feeds the polyline mask
            pos[m[:-2] + "Rev"] = (xm - 3 * COL, y)
    cols.append(xm)
    x0 = xm + (GAP + 1) * COL
tail = [n for n, *_ in tools if n not in pos]
gates = [n for n in tail if n.startswith("C4_Page")]
for k, n in enumerate(gates):
    pos[n] = (cols[k + 1], MAIN)
x = cols[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["C4_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
tools = [(n, t, i, *pos[n]) for n, t, i, *_ in tools]


def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    clips = ""
    if ttype == "Loader":
        clips = ("\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = \"Clip1\",\n"
                 f"\t\t\t\t\tFilename = \"{loaders[name]}\",\n\t\t\t\t\tFormatID = \"PNGFormat\",\n"
                 "\t\t\t\t\tStartFrame = -1,\n\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n"
                 "\t\t\t\t\tTrimOut = 0,\n\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n"
                 "\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n"
                 f"\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = {COMP_LEN}\n\t\t\t\t}}\n\t\t\t}},\n")
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n{clips}\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


comp = open(sys.argv[1], encoding="utf-8").read()
for name, (x, y) in pos_media.items():
    a = comp.index(f"\t\t{name} = ")
    z = comp.index("\n\t\t}", a)
    vi = f"ViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},"
    block = comp[a:z]
    if "ViewInfo = OperatorInfo" in block:      # newer skeletons already carry a position: replace it
        block = re.sub(r"ViewInfo = OperatorInfo \{ Pos = \{[^}]*\} \},", vi, block)
        comp = comp[:a] + block + comp[z:]
    else:
        sep = "" if comp[z - 1] == "," else ","
        comp = comp[:z] + f"{sep}\n\t\t\t{vi}" + comp[z:]
comp = comp.replace('SourceOp = "MediaIn1",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},',
                    'SourceOp = "C4_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "C4_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + "".join(tool_text(*t) for t in tools) + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z), "gone", F(z) + SLIDE)
for a, z, _ in pages:
    print("page", F(a), F(z))
