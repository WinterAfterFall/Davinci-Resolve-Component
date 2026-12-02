"""Build the Fusion comp for the V2 Adjustment Clip over 4.mp4 (Elation 101, 4:44-6:51).

The navy explainer board (skill resolve-explainer-board) slides in once and carries 5 pages:
  1 Elation DMG vs normal DMG, 2 the multipliers, 3 Punchline multiplier, 4 Diminishing Return line
  graph (x / y axes, lines draw left to right), 5 Merrymake.
Times are SRT seconds of ScriptWorkspace/WwGmAnZfUfs.th.srt (= timeline seconds). The Adjustment Clip
starts at timeline 232980 (283.0 s), comp frame 0.

usage: python gen_board_elation.py <empty comp exported from the clip> <out.comp>
"""
import sys

CLIP0 = 283.0
FPS = 60
FONT = "Open Sans Sukhumvit"
NAVY = (0.031, 0.157, 0.318)
FRAME_GOLD = (0.988, 0.8, 0.216)
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
GREY = (0.55, 0.6, 0.68)
BLUE = (0.12, 0.58, 1.0)
DOWN = (0.8, 0.82, 0.88)      # downtime bars: bright light grey (user: more vivid)
CARD = (0.06, 0.22, 0.42)
PINK = (1.0, 0.45, 0.45)


def ts(mm, ss):
    return mm * 60 + ss


def F(t):
    return int(round((t - CLIP0) * FPS))


def clamp(e):
    return f"min(max({e},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


SLIDE = 50
BOARD_ALPHA = 0.9          # navy fill only; frame, cards and text stay opaque
REVEAL = 15
# board windows (srt seconds): slide in starts at the first, slide out starts at the second
ROUNDS = [(ts(4, 44.0), ts(6, 49.5))]

# ---------------------------------------------------------------- tool text helpers
tools = []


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
row = [0]


def add(name, ttype, inputs):
    tools.append((name, ttype, inputs, (row[0] % 6) * 110 - 900, 200 + (row[0] // 6) * 40))
    row[0] += 1


class Chain:
    """A stack of layers over a transparent canvas; .out is the last merge."""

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

    def merge(self, src, blend_expr):
        m = f"{src}_M"
        add(m, "Merge", [inp("Background", src=self.out), inp("Foreground", src=src),
                         inp("Blend", 0, blend_expr), inp("PerformDepthMerge", 0)])
        self.out = m

    def text(self, name, s, x, y, size, color, at, style="Bold", rise=0.025):
        """Text that slides up `rise` while it fades in."""
        name = self.p + name
        s = s.replace("\n", "\\n")
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        add(name, "TextPlus", FRAME + [
            inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", f'"{style}"'),
            inp("Size", size), inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"),
            inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2]),
        ])
        self.merge(name, clamp(f"(time-{F(at)})/{REVEAL}"))

    def rect(self, name, x, y, w, h, color, at, radius=0.0, grow=0, solid=True, border=0.0, rise=0.025,
             alpha=1.0):
        """grow > 0: grows from its left edge over `grow` frames; else slides up `rise` and fades in."""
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
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2]),
            inp("TopLeftAlpha", alpha)])
        self.merge(name, "1" if grow or at is None else clamp(f"(time-{F(at)})/{REVEAL}"))

    def hline(self, name, x0, x1, y, at, color=GOLD):
        self.rect(name, (x0 + x1) / 2, y, x1 - x0, 0.004, color, at, grow=20)

    def card(self, name, x, y, w, h, at, edge=GOLD, fill=None):
        """Rounded panel: thin coloured edge + lighter navy fill, slides up with its contents."""
        self.rect(name + "E", x, y, w + 0.004, h + 0.007, edge, at, radius=0.08)
        self.rect(name + "F", x, y, w, h, fill or CARD, at, radius=0.08)

    def dot(self, name, x, y, d, color, at):
        """Circle of diameter d (fraction of frame width) that pops in (scales up from 0)."""
        name = self.p + name
        e = smooth(clamp(f"(time-{F(at)})/10"))
        add(name + "Mask", "EllipseMask", MASK + [inp("Center", f"{{ {x}, {y} }}"),
                                                  inp("Width", d, f"{d}*{e}"),
                                                  inp("Height", d, f"{d}*{e}")])
        add(name, "Background", FRAME + [
            inp("EffectMask", src=name + "Mask", out="Mask"),
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
        self.merge(name, "1")

    def line(self, name, pts, color, at, dur, width=0.005):
        """Open polyline through pts (frame coords) that draws itself left to right over `dur` frames:
        the line mask is cut (PaintMode Minimum) by a rectangle that grows from the first point."""
        name = self.p + name
        x0, x1 = pts[0][0] - 0.01, pts[-1][0] + 0.01
        g = smooth(clamp(f"(time-{F(at)})/{dur}"))
        w = x1 - x0
        add(name + "Rev", "RectangleMask", MASK + [
            inp("Center", f"{{ {x0}, 0.5 }}", f"Point({x0}+{w}*{g}/2, 0.5)"), inp("Width", 0, f"{w}*{g}"),
            inp("Height", 1)])
        p = ", ".join(f"{{ Linear = true, X = {x - 0.5:.5f}, Y = {y - 0.5:.5f}, LX = 0, LY = 0, RX = 0, RY = 0 }}"
                      for x, y in pts)
        add(name + "Mask", "PolylineMask", MASK + [
            inp("BorderWidth", width), inp("Polyline", f"Polyline {{ Points = {{ {p} }} }}"),
            inp("EffectMask", src=name + "Rev", out="Mask"), inp("PaintMode", 'FuID { "Minimum" }')])
        add(name, "Background", FRAME + [
            inp("EffectMask", src=name + "Mask", out="Mask"),
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
        self.merge(name, "1")


# ================================================================ the board itself
board = Chain("E4_Board", NAVY, alpha=BOARD_ALPHA)
board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02,
           solid=False, border=0.0025)

# ================================================================ pages
pages = []   # (start srt, end srt, chain out)
TITLE_Y, TITLE_S, BODY_S = 0.855, 0.064, 0.046


def page(prefix, title, t_title):
    c = Chain(prefix)
    c.text("Title", title, 0.5, TITLE_Y, TITLE_S, FRAME_GOLD, t_title)
    c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, t_title + 0.3)
    return c


def numcard(c, k, num, head, x, y, w, h, at, edge, head_col):
    """Card with a gold number dot and its heading on the top row."""
    c.card(f"C{k}", x, y, w, h, at, edge=edge)
    top = y + h / 2 - 0.065
    c.dot(f"N{k}", x - w / 2 + 0.045, top, 0.042, FRAME_GOLD, at)
    c.text(f"NT{k}", num, x - w / 2 + 0.045, top - 0.004, 0.04, NAVY, at, rise=0)
    c.text(f"H{k}", head, x + 0.02, top, 0.046, head_col, at)


_FONT_FILE = r"C:\Users\ADMIN\AppData\Local\Microsoft\Windows\Fonts\OpenSansSukhumvit-Bold.ttf"
_EM = 0.5816      # Text+ width (frame fraction) = PIL length at 100 pt / 100 * _EM * Size (measured from a still)


def text_w(s, size):
    from PIL import ImageFont
    return ImageFont.truetype(_FONT_FILE, 100).getlength(s) / 100 * _EM * size


def inline(c, parts, cx, y, size, maxw, gap=0.012):
    """Several texts on one centred line, each with its own colour / timing; shrinks to fit maxw.
    parts = [(name, text, color, at), ...]"""
    ws = [text_w(t, size) for _, t, _, _ in parts]
    total = sum(ws) + gap * (len(parts) - 1)
    if total > maxw:
        size, ws, gap = size * maxw / total, [w * maxw / total for w in ws], gap * maxw / total
        total = maxw
    x = cx - total / 2
    for (name, t, col, at), w in zip(parts, ws):
        c.text(name, t, round(x + w / 2, 4), y, round(size, 4), col, at)
        x += w + gap


# ---- 4:44 Elation DMG vs normal DMG
c = page("E4_P1", "ดาเมจปิติสุข (Elation DMG)", ts(4, 44.6))
c.text("Sub", "ดาเมจตัวเลขสีรุ้ง · คำนวณต่างจากดาเมจทั่วไป", 0.5, 0.735, 0.042, WHITE, ts(4, 46.2))
c.card("CA", 0.28, 0.465, 0.4, 0.4, ts(4, 50.6))
c.text("CAH", "ดาเมจทั่วไป", 0.28, 0.605, 0.05, FRAME_GOLD, ts(4, 50.6))
inline(c, [("CA0", "ATK", WHITE, ts(4, 53.5)), ("CA1", "× ตัวคูณสกิล", WHITE, ts(4, 54.6))], 0.28, 0.49, 0.042, 0.34)
inline(c, [("CA2", "× ตัวคูณคริ", WHITE, ts(4, 56.5)), ("CA3", "× โบนัสดาเมจ", WHITE, ts(4, 57.6))], 0.28, 0.39, 0.042, 0.34)
c.card("CB", 0.72, 0.465, 0.4, 0.4, ts(5, 7.3), edge=ORANGE)
c.text("CBH", "ดาเมจปิติสุข", 0.72, 0.605, 0.05, ORANGE, ts(5, 7.3))
inline(c, [("CB1", "ไม่ใช้ ATK", WHITE, ts(5, 7.3)), ("CB2", "» ใช้ตัวคูณเลเวลแทน", FRAME_GOLD, ts(5, 11.5))],
       0.72, 0.49, 0.04, 0.36)
inline(c, [("CB3", "ไม่มีโบนัสดาเมจ", WHITE, ts(5, 13.3)), ("CB4", "» ลูกแก้วธาตุแทบไร้ประโยชน์", PINK, ts(5, 15.6))],
       0.72, 0.39, 0.04, 0.36)
c.text("NewL", "ตัวคูณใหม่", 0.1, 0.155, 0.038, GREY, ts(5, 19.9))
# the facecam sits at bottom centre (x 0.52-0.66, y < 0.25): chips go either side of it
for k, (s, at, x, w) in enumerate([("ระดับปิติสุข", ts(5, 22.2), 0.275, 0.17), ("จุดขำขัน", ts(5, 25.0), 0.445, 0.14),
                                   ("เพิ่มเสียงหัวเราะ", ts(5, 26.8), 0.79, 0.22)]):
    c.card(f"New{k}", x, 0.155, w, 0.075, at, edge=ORANGE)
    c.text(f"New{k}T", s, x, 0.155, 0.034, ORANGE, at)
pages.append((ts(4, 44.0), ts(5, 29.2), c.out))

# ---- 5:29 the four multipliers
c = page("E4_P2", "ตัวคูณของดาเมจปิติสุข", ts(5, 29.6))
for k, s in enumerate(["ตัวคูณเลเวล", "ระดับปิติสุข", "จุดขำขัน", "เสียงหัวเราะ"]):
    x, at = 0.15 + k * 0.2333, ts(5, 29.8) + k * 0.25
    c.card(f"F{k}", x, 0.68, 0.18, 0.075, at, edge=FRAME_GOLD)
    c.text(f"F{k}T", s, x, 0.68, 0.032, WHITE, at)
    if k:
        c.text(f"X{k}", "×", x - 0.1167, 0.682, 0.044, FRAME_GOLD, at)
numcard(c, 0, "1", "ตัวคูณเลเวล", 0.28, 0.445, 0.42, 0.33, ts(5, 30.4), FRAME_GOLD, FRAME_GOLD)
c.text("C0a", "ตัวเดียวกับที่ดาเมจเบรกใช้", 0.28, 0.45, 0.038, WHITE, ts(5, 33.6))
c.text("C0b", "ค่าคงที่ ตามเลเวลผู้โจมตี", 0.28, 0.36, 0.04, FRAME_GOLD, ts(5, 36.0))
numcard(c, 1, "2", "ตัวคูณระดับปิติสุข", 0.72, 0.445, 0.42, 0.33, ts(5, 40.4), ORANGE, ORANGE)
c.text("C1a", "ได้จากสกิลตัวละครปิติสุข", 0.72, 0.45, 0.038, WHITE, ts(5, 42.9))
c.text("C1b", "แต่ละตัวเงื่อนไขต่างกัน", 0.72, 0.36, 0.04, ORANGE, ts(5, 45.1))
pages.append((ts(5, 29.2), ts(5, 50.2), c.out))

# ---- 5:50 Punchline multiplier: two oddities
c = page("E4_P3", "ตัวคูณจุดขำขัน (Punchline)", ts(5, 50.6))
c.text("Sub", "มี 2 เรื่องที่ต่างจากตัวคูณอื่น", 0.5, 0.735, 0.044, WHITE, ts(5, 52.4))
numcard(c, 0, "1", "ใช้แต้มอะไรคำนวณ?", 0.28, 0.445, 0.42, 0.36, ts(5, 56.3), FRAME_GOLD, FRAME_GOLD)
inline(c, [("C0a", "ช่วง Aha / สกิลปิติสุข", WHITE, ts(5, 58.6)), ("C0b", "» จุดขำขัน", FRAME_GOLD, ts(6, 3.2))],
       0.28, 0.46, 0.038, 0.36)
inline(c, [("C0c", "กรณีอื่น", WHITE, ts(6, 5.6)), ("C0d", "» แต้มเจ๋งแจ๋ว", ORANGE, ts(6, 6.6))], 0.28, 0.375, 0.038, 0.36)
numcard(c, 1, "2", "Diminishing Return", 0.72, 0.445, 0.42, 0.36, ts(6, 7.4), ORANGE, ORANGE)
inline(c, [("C1a", "ยิ่งแต้มเยอะ", WHITE, ts(6, 9.9)), ("C1b", "» ดาเมจที่เพิ่มต่อแต้มยิ่งลดลง", ORANGE, ts(6, 10.6))],
       0.72, 0.43, 0.04, 0.385)
pages.append((ts(5, 50.2), ts(6, 14.0), c.out))

# ---- 6:14 Diminishing Return line graph
c = page("E4_P4", "Diminishing Return", ts(6, 14.3))
OX, OY, GW, GH = 0.2, 0.2, 0.52, 0.46     # origin and size of the plot area (frame coords)
c.rect("AxX", OX + (GW + 0.02) / 2, OY, GW + 0.02, 0.005, DOWN, ts(6, 14.3), radius=0.3, grow=25)
c.rect("AxY", OX, OY + (GH + 0.03) / 2, 0.003, GH + 0.03, DOWN, ts(6, 14.3), rise=0)
c.text("AxXT", "จำนวนแต้ม", OX + GW + 0.12, OY, 0.036, GREY, ts(6, 14.6))
c.text("AxYT", "ดาเมจ", OX, OY + GH + 0.07, 0.036, GREY, ts(6, 14.6))
N = 40
lin = [(OX + GW * i / N, OY + GH * i / N) for i in range(N + 1)]
dim = [(OX + GW * i / N, OY + GH * 0.6 * (1 - 2.718281828 ** (-3 * i / N)) / (1 - 2.718281828 ** -3))
       for i in range(N + 1)]
c.line("LinL", lin, DOWN, ts(6, 14.8), 90)
c.text("LinT", "สเตตัสทั่วไป", OX + GW + 0.12, lin[-1][1], 0.038, WHITE, ts(6, 16.4))
c.text("LinS", "เพิ่มเป็นเส้นตรง", OX + GW + 0.12, lin[-1][1] - 0.055, 0.03, GREY, ts(6, 18.6))
c.line("DimL", dim, ORANGE, ts(6, 21.0), 120, width=0.006)
c.text("DimT", "จุดขำขัน", OX + GW + 0.12, dim[-1][1], 0.042, ORANGE, ts(6, 23.2))
c.text("DimS", "ยิ่งเยอะ ยิ่งเพิ่มน้อยลง", OX + GW + 0.12, dim[-1][1] - 0.055, 0.03, WHITE, ts(6, 25.3))
pages.append((ts(6, 14.0), ts(6, 31.0), c.out))

# ---- 6:31 Merrymake
c = page("E4_P5", "เพิ่มเสียงหัวเราะ (Merrymake)", ts(6, 31.5))
c.card("C", 0.5, 0.6, 0.6, 0.24, ts(6, 36.1))
c.text("CT", "สเตตัสหายาก", 0.5, 0.635, 0.064, FRAME_GOLD, ts(6, 36.1))
c.text("CS", "ประจำทีมปิติสุข", 0.5, 0.545, 0.044, WHITE, ts(6, 38.1))
c.text("L1", "การันตีว่า E6 เพิ่มดาเมจได้เยอะแน่นอน", 0.5, 0.41, 0.042, WHITE, ts(6, 40.3))
c.card("Badge", 0.5, 0.3, 0.46, 0.1, ts(6, 44.8), edge=ORANGE)
c.text("BadgeT", "ส่วนใหญ่มีแค่ใน E6", 0.5, 0.3, 0.054, ORANGE, ts(6, 44.8))
pages.append((ts(6, 31.0), ts(6, 50.0), c.out))

# page gates on the board
last = board.out
for k, (a, z, out) in enumerate(pages):
    fa, fz = F(a), F(z)
    gate = f"{clamp(f'(time-{fa})/15')}*{clamp(f'({fz}-time)/20')}"
    name = f"E4_Page{k + 1}"
    add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                        inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
    last = name

# ---- slide: w = how far in the board is (0 = off right, 1 = in)
ws = []
for a, z in ROUNDS:
    pin = smooth(clamp(f"(time-{F(a)})/{SLIDE}"))
    pout = smooth(clamp(f"(time-{F(z)})/{SLIDE}"))
    ws.append(f"({pin}-{pout})")
w = "+".join(ws)
add("E4_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
# motion blur along the slide: blur length = distance moved per frame (d/dt of smoothstep = 6p(1-p)/SLIDE)
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("E4_MoBlur", "DirectionalBlur", [inp("Input", src="E4_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)

# ================================================================ assemble
comp = open(sys.argv[1], encoding="utf-8").read()


def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


add("E4_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="E4_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])
# ---- node layout (Instructor/fusion-setting-workflow.md, "การจัดวาง node"): one straight main
# merge line along the bottom; each component (board, then each page) sits above the main-line
# merge that collects it. Inside a component the merges stack top to bottom in one column and
# each layer comes in from the left on its merge's row: mask, then source, then the merge. The
# component's last merge drops straight down into its main-line merge, so every link runs right
# or down.
COL, ROW, GAP = 110, 33, 1
comps = ["E4_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "E4_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")
                and not any(n.startswith(q) for q in comps if len(q) > len(pre))] for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL                     # the component's merge column
    top = MAIN - (len(spine) - 1) * ROW if pre == "E4_Board" else 0   # the board ends on the main line
    pos[pre + "Canvas"] = (xm, top - ROW)
    for k, m in enumerate(spine):
        y = top + k * ROW
        pos[m] = (xm, y)
        pos[m[:-2]] = (xm - COL, y)
        pos[m[:-2] + "Mask"] = (xm - 2 * COL, y)
        if any(n == m[:-2] + "Rev" for n, *_ in tools):
            pos[m[:-2] + "Rev"] = (xm - 3 * COL, y)
    cols.append(xm)
    x0 = xm + (GAP + 1) * COL
tail = [n for n, *_ in tools if n not in pos]
gates = [n for n in tail if n.startswith("E4_Page")]
for k, n in enumerate(gates):           # gate k collects page component k+1, right under its column
    pos[n] = (cols[k + 1], MAIN)
ends = cols
x = ends[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["E4_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
tools = [(n, t, i, *pos[n]) for n, t, i, *_ in tools]
for name, (x, y) in pos_media.items():
    a = comp.index(f"\t\t{name} = ")
    z = comp.index("\n\t\t}", a)       # the skeleton's MediaIn/MediaOut carry no ViewInfo: add one
    sep = "" if comp[z - 1] == "," else ","
    comp = comp[:z] + f"{sep}\n\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }}," + comp[z:]
extra = "".join(tool_text(*t) for t in tools)
comp = comp.replace('SourceOp = "MediaIn1",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},',
                    'SourceOp = "E4_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "E4_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + extra + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z))
for a, z, _ in pages:
    print("page", F(a), F(z))
