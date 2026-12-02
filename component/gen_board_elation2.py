"""Build the Fusion comp for the V2 Adjustment Clip over 5.mp4 (Elation 101, 6:51-9:00).

Same navy explainer board as gen_board_elation.py (skill resolve-explainer-board), but the board fill
is at alpha 0.9 (user 2026-10-29: blend 0.9, the footage shows through a little). Pages:
  1 summary of how an Elation team works, 2 "3 things worth knowing", 3 tip 1 (Aha without Elation
  characters), 4 tip 2 (Aha counts as an action and an attack), 5 tip 3 (main damage is not always Aha).
Times are SRT seconds of ScriptWorkspace/WwGmAnZfUfs.th.srt (= timeline seconds). The Adjustment Clip
starts at timeline 240668 (411.13 s), comp frame 0.

usage: python gen_board_elation2.py <empty comp exported from the clip> <out.comp>
"""
import sys

CLIP0 = (240668 - 216000) / 60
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
ROUNDS = [(ts(6, 52.6), ts(8, 59.2))]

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

    def text(self, name, s, x, y, size, color, at, style="Bold", rise=0.025, scale=None):
        """Text that slides up `rise` while it fades in. scale: expression multiplying Size."""
        name = self.p + name
        s = s.replace("\n", "\\n")
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        add(name, "TextPlus", FRAME + [
            inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", f'"{style}"'),
            inp("Size", size, f"{size}*{scale}" if scale else None),
            inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"),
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

    def dot(self, name, x, y, d, color, at, e=None, color2=None, g=None):
        """Circle of diameter d (fraction of frame width) that pops in (scales up from 0).
        e: own scale expression (e.g. pop() with overshoot); g: 0..1 expression that blends to color2."""
        name = self.p + name
        e = e or smooth(clamp(f"(time-{F(at)})/10"))
        add(name + "Mask", "EllipseMask", MASK + [inp("Center", f"{{ {x}, {y} }}"),
                                                  inp("Width", d, f"{d}*{e}"),
                                                  inp("Height", d, f"{d}*{e}")])
        col = [inp(f"TopLeft{ch}", color[i], f"{color[i]}+({color2[i] - color[i]})*{g}" if color2 else None)
               for i, ch in enumerate(("Red", "Green", "Blue"))]
        add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask")] + col)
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
board = Chain("E5_Board", NAVY, alpha=BOARD_ALPHA)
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


# ---- 6:53 summary: how an Elation team works (cause chain)
c = page("E5_P1", "สรุป: ทีมปิติสุขทำงานยังไง", ts(6, 53.4))
for k, (body, at, col) in enumerate([
        ("ตัวละครปิติสุข\nสร้างจุดขำขัน", ts(6, 55.8), WHITE),
        ("ถึงช่วงเวลา Aha\nทุกตัวออกสกิลปิติสุข", ts(6, 58.6), FRAME_GOLD),
        ("ทำดาเมจ\n+ แจกบัฟเจ๋งแจ๋ว", ts(7, 2.7), ORANGE)]):
    x = 0.2 + k * 0.3
    c.card(f"C{k}", x, 0.56, 0.26, 0.24, at, edge=ORANGE if k == 2 else GOLD)
    c.dot(f"N{k}", x, 0.68, 0.042, FRAME_GOLD, at)
    c.text(f"NT{k}", str(k + 1), x, 0.676, 0.04, NAVY, at, rise=0)
    c.text(f"C{k}T", body, x, 0.545, 0.04, col, at)
    if k:
        c.text(f"A{k}", "»", x - 0.15, 0.56, 0.06, FRAME_GOLD, at - 0.3)
c.text("L1", "จุดขำขันยิ่งเยอะ » สกิลปิติสุขยิ่งแรง + ได้เจ๋งแจ๋วเยอะ", 0.5, 0.36, 0.042, WHITE, ts(7, 9.1))
c.text("L2", "» DMG ปิติสุขอื่นๆ ที่ตามมาก็ยิ่งแรง", 0.5, 0.29, 0.05, ORANGE, ts(7, 13.8))
pages.append((ts(6, 52.6), ts(7, 18.2), c.out))

# ---- 7:18 three things worth knowing
c = page("E5_P2", "ข้อน่ารู้ 3 ข้อ", ts(7, 18.6))
# "3 ข้อ": the three badges bounce in left to right, a little apart; at "ข้อ 3 สำคัญที่สุด" badge 3
# grows 1.3x and turns orange
T_BIG = ts(7, 23.1)
for k in range(3):
    x, at = 0.3 + k * 0.2, ts(7, 20.5) + k * 0.2
    p = clamp(f"(time-{F(at)})/16")
    pop = f"({p}*(1+0.35*sin(3.14159*{p})))"           # overshoots ~15% then settles at 1
    g = smooth(clamp(f"(time-{F(T_BIG)})/14")) if k == 2 else None
    scale = f"{pop}*(1+0.3*{g})" if g else pop
    c.dot(f"N{k}", x, 0.5, 0.09, FRAME_GOLD, at, e=scale, color2=ORANGE if g else None, g=g)
    c.text(f"NT{k}", str(k + 1), x, 0.49, 0.1, NAVY, at, rise=0, scale=scale)
c.text("Imp", "ข้อ 3 สำคัญที่สุด!", 0.7, 0.3, 0.05, ORANGE, ts(7, 23.1))
pages.append((ts(7, 18.2), ts(7, 25.8), c.out))

# ---- 7:26 tip 1: Aha without Elation characters (2 x 2 grid of facts)
c = page("E5_P3", "ข้อ 1: ทีมที่ไม่มีตัวละครปิติสุข", ts(7, 26.3))
c.text("Sub", "ช่วงเวลา Aha โผล่ได้จากบัฟด่าน แต่ทำงานต่างออกไป", 0.5, 0.735, 0.04, WHITE, ts(7, 28.0))
for k, (head, body, t_head, t_body, edge, bcol) in enumerate([
        ("สปีดของ Aha", "Fix ไว้ที่ 80", ts(7, 37.1), ts(7, 39.7), GOLD, FRAME_GOLD),
        ("สุ่มยิงควอนตัม 10 ครั้ง", "ใส่ทั้งฝั่งศัตรูและฝั่งเรา", ts(7, 42.4), ts(7, 44.5), GOLD, WHITE),
        ("ฝั่งเรา: ฟื้นพลังงานนิดหน่อย", "แต่โดนดาเมจ 1 หน่วย\nเลือดเหลือ 1 ตายได้!", ts(7, 46.8), ts(7, 49.1), PINK, PINK),
        ("ดาเมจคิดจากเลเวลศัตรู", "ใช้แค่จุดขำขัน ไม่มีเจ๋งแจ๋ว\n» ดาเมจน้อยลงนิดหน่อย", ts(7, 55.8), ts(8, 0.2), ORANGE, ORANGE)]):
    x, y = 0.28 + (k % 2) * 0.44, 0.575 - (k // 2) * 0.22
    c.card(f"C{k}", x, y, 0.42, 0.19, t_head, edge=edge)
    c.text(f"C{k}H", head, x, y + 0.05, 0.04, FRAME_GOLD if k < 2 else WHITE, t_head)
    c.text(f"C{k}B", body, x, y - 0.035, 0.034 if "\n" in body else 0.044, bcol, t_body)
pages.append((ts(7, 25.8), ts(8, 6.5), c.out))

# ---- 8:06 tip 2: Aha counts as an action and as an attack
c = page("E5_P4", "ข้อ 2: ช่วงเวลา Aha นับเป็น...", ts(8, 7.0))
for k, (head, body, ex, t_head, t_body, t_ex, edge) in enumerate([
        ("1 Action", "ทริกเกอร์ความสามารถ\nที่เกี่ยวกับ Action ได้", "เช่น อัลติ Dr. Ratio", ts(8, 16.1), ts(8, 18.4), ts(8, 22.0), GOLD),
        ("การโจมตี", "ทริกเกอร์ความสามารถ\nเมื่อโจมตีได้", "เช่น อัลติ Robin / Tribbie", ts(8, 25.5), ts(8, 29.6), ts(8, 31.4), ORANGE)]):
    x = 0.28 + k * 0.44
    hcol = FRAME_GOLD if k == 0 else ORANGE
    c.card(f"C{k}", x, 0.47, 0.4, 0.38, t_head, edge=edge)
    c.text(f"C{k}H", head, x, 0.585, 0.06, hcol, t_head)
    c.text(f"C{k}B", body, x, 0.465, 0.038, WHITE, t_body)
    c.card(f"E{k}", x, 0.34, 0.32, 0.07, t_ex, edge=GREY)
    c.text(f"E{k}T", ex, x, 0.34, 0.034, GREY, t_ex)
pages.append((ts(8, 6.5), ts(8, 36.9), c.out))

# ---- 8:37 tip 3 (most important): the main damage is not always Aha
c = page("E5_P5", "ข้อ 3: ดาเมจหลักอาจไม่ใช่ Aha", ts(8, 37.2))
c.text("Imp", "สำคัญที่สุด!", 0.5, 0.735, 0.046, ORANGE, ts(8, 37.6))
c.card("CA", 0.27, 0.54, 0.36, 0.2, ts(8, 41.8), edge=GREY)
c.text("CAH", "สกิลปิติสุข (Aha)", 0.27, 0.585, 0.044, WHITE, ts(8, 41.8))
c.text("CAB", "ทีมดูเหมือนหมุนรอบ Aha", 0.27, 0.505, 0.034, GREY, ts(8, 43.6))
c.text("VS", "แต่", 0.5, 0.54, 0.044, FRAME_GOLD, ts(8, 48.4))
c.card("CB", 0.73, 0.54, 0.36, 0.2, ts(8, 48.4), edge=ORANGE)
c.text("CBH", "อัลติ / โจมตีเสริมพลัง", 0.73, 0.585, 0.044, ORANGE, ts(8, 48.4))
c.text("CBB", "บางครั้งสำคัญกว่า!", 0.73, 0.505, 0.038, WHITE, ts(8, 50.3))
c.text("L1", "อย่าโฟกัสแค่เก็บจุดขำขัน", 0.5, 0.395, 0.044, WHITE, ts(8, 52.3))
c.card("Badge", 0.5, 0.3, 0.64, 0.09, ts(8, 54.7), edge=ORANGE)
c.text("BadgeT", "ดูว่าแต่ละตัวทำดาเมจหลักจากท่าไหน", 0.5, 0.3, 0.046, ORANGE, ts(8, 54.7))
pages.append((ts(8, 36.9), ts(9, 0.3), c.out))

# page gates on the board
last = board.out
for k, (a, z, out) in enumerate(pages):
    fa, fz = F(a), F(z)
    gate = f"{clamp(f'(time-{fa})/15')}*{clamp(f'({fz}-time)/20')}"
    name = f"E5_Page{k + 1}"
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
add("E5_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
# motion blur along the slide: blur length = distance moved per frame (d/dt of smoothstep = 6p(1-p)/SLIDE)
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("E5_MoBlur", "DirectionalBlur", [inp("Input", src="E5_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)

# ================================================================ assemble
comp = open(sys.argv[1], encoding="utf-8").read()


def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


add("E5_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="E5_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])
# ---- node layout (Instructor/fusion-setting-workflow.md, "การจัดวาง node"): one straight main
# merge line along the bottom; each component (board, then each page) sits above the main-line
# merge that collects it. Inside a component the merges stack top to bottom in one column and
# each layer comes in from the left on its merge's row: mask, then source, then the merge. The
# component's last merge drops straight down into its main-line merge, so every link runs right
# or down.
COL, ROW, GAP = 110, 33, 1
comps = ["E5_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "E5_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")
                and not any(n.startswith(q) for q in comps if len(q) > len(pre))] for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL                     # the component's merge column
    top = MAIN - (len(spine) - 1) * ROW if pre == "E5_Board" else 0   # the board ends on the main line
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
gates = [n for n in tail if n.startswith("E5_Page")]
for k, n in enumerate(gates):           # gate k collects page component k+1, right under its column
    pos[n] = (cols[k + 1], MAIN)
ends = cols
x = ends[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["E5_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
tools = [(n, t, i, *pos[n]) for n, t, i, *_ in tools]
for name, (x, y) in pos_media.items():
    a = comp.index(f"\t\t{name} = ")
    z = comp.index("\n\t\t}", a)       # the skeleton's MediaIn/MediaOut carry no ViewInfo: add one
    sep = "" if comp[z - 1] == "," else ","
    comp = comp[:z] + f"{sep}\n\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }}," + comp[z:]
extra = "".join(tool_text(*t) for t in tools)
comp = comp.replace('SourceOp = "MediaIn1",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},',
                    'SourceOp = "E5_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "E5_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + extra + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z))
for a, z, _ in pages:
    print("page", F(a), F(z))
