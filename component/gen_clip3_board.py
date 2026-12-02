"""Build the Fusion comp for the V3 Adjustment Clip over clip 3 (Pearl Ult guide, damage results).

A navy board with a thin gold rounded frame (drawn here, matches the reference image the user sent)
slides in from the right over the bar graph on V2, carries text pages that follow the narration, and
slides back out. Two rounds:
  round 1: topic 2 (why less uptime is better) .. topic 7 starts (Hibana case, graph shows again)
  round 2: topic 8 after "เข้าเรื่องกันเลยดีกว่า" (MMR 300) .. topic 9 starts (E2 results on the graph)

Every page is merged in through a gate Merge whose Blend is 0 outside its time window, and the whole
board through one more gate, so nothing renders while the board is away.

Times are SRT seconds of "[Thai (corrected)] 1 [DownSub.com].srt". 3.mp4 audio lines up with the SRT at
srt = clip time + 236.38 (speech starts 0.54 s into 3.mp4). The Adjustment Clip starts at timeline 230507,
21 frames after 3.mp4 (230486).

usage: python gen_clip3_board.py <empty comp exported from the V3 clip> <out.comp>
"""
import sys

SRT_AT_CLIP0 = 236.38
ADJ_OFFSET = 230507 - 230486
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
    return int(round((t - SRT_AT_CLIP0) * FPS)) - ADJ_OFFSET


def clamp(e):
    return f"min(max({e},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


SLIDE = 50
REVEAL = 15
# board windows (srt seconds): slide in starts at the first, slide out starts at the second
ROUNDS = [(ts(4, 23.9), ts(8, 21.2)), (ts(9, 52.6), ts(11, 33.6))]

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

    def __init__(self, prefix, canvas_color=None):
        self.p = prefix
        self.out = prefix + "Canvas"
        if canvas_color:
            add(self.out, "Background", FRAME + [inp("TopLeftRed", canvas_color[0]),
                                                 inp("TopLeftGreen", canvas_color[1]),
                                                 inp("TopLeftBlue", canvas_color[2])])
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


# ================================================================ the board itself
board = Chain("C3_Board", NAVY)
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


# ---- topic 2: why less uptime is better
c = page("C3_P2", "ทำไม Silver Wolf ชนะ Yao Guang?", ts(4, 26.4))
c.text("Sub", "อัลติ Pearl ให้ Silver Wolf » God Mode อัพไทม์น้อยกว่า", 0.5, 0.735, 0.044, WHITE, ts(4, 36.9))
c.text("Q", "แต่ทำไมกลับดีกว่า?", 0.5, 0.655, 0.054, ORANGE, ts(4, 41.3))
c.card("CA", 0.28, 0.4, 0.4, 0.38, ts(4, 43.6))
c.text("CAH", "ปกติ", 0.28, 0.535, 0.05, FRAME_GOLD, ts(4, 43.6))
c.text("CA1", "ดาวน์ไทม์ = ช่วงไม่มีบัฟ", 0.28, 0.44, 0.042, WHITE, ts(4, 43.6))
c.text("CA2", "» ยิ่งน้อยยิ่งดี", 0.28, 0.385, 0.038, WHITE, ts(4, 45.5))
c.text("CA3", "อัพไทม์ = ช่วงมีบัฟ » ยิ่งนานยิ่งดี", 0.28, 0.29, 0.038, WHITE, ts(4, 57.4))
c.card("CB", 0.72, 0.4, 0.4, 0.38, ts(5, 8.2), edge=ORANGE)
c.text("CBH", "แต่ God Mode", 0.72, 0.535, 0.05, ORANGE, ts(5, 8.2))
for k in range(3):
    c.dot(f"Hit{k}", 0.63 + k * 0.09, 0.42, 0.055, FRAME_GOLD, ts(5, 8.8) + k * 0.4)
    c.text(f"HitN{k}", str(k + 1), 0.63 + k * 0.09, 0.415, 0.046, NAVY, ts(5, 8.8) + k * 0.4, rise=0)
c.text("CB2", "ตีได้แค่ 3 ครั้ง ไม่ว่าจะเก็บไว้นานแค่ไหน", 0.72, 0.29, 0.034, WHITE, ts(5, 10.6))
c.text("Ban", "» ใช้อัลติให้จบเร็ว = วนรอบใหม่ได้เร็ว", 0.5, 0.135, 0.056, ORANGE, ts(5, 16.8))
pages.append((ts(4, 24.56), ts(5, 22.44), c.out))

# ---- topic 3: one cycle = uptime + downtime, as stacked bars
c = page("C3_P3", "1 รอบอัลติ = อัพไทม์ + ดาวน์ไทม์ (ATV)", ts(5, 23.0))
c.rect("LgU", 0.36, 0.72, 0.03, 0.035, BLUE, ts(5, 25.0), radius=0.2)
c.text("LgUT", "อัพไทม์", 0.43, 0.72, 0.036, WHITE, ts(5, 25.0))
c.rect("LgD", 0.55, 0.72, 0.03, 0.035, DOWN, ts(5, 25.0), radius=0.2)
c.text("LgDT", "ดาวน์ไทม์", 0.625, 0.72, 0.036, WHITE, ts(5, 25.0))
K, BX = 0.0034, 0.3
for r, (who, up, down, tot, t_row, t_up, t_down, col) in enumerate([
        ("อัลติให้\nYao Guang", 118.8, 37.2, "156.0", ts(5, 25.0), ts(5, 28.5), ts(5, 31.5), WHITE),
        ("อัลติให้\nSilver Wolf", 61.0, 57.1, "118.1", ts(5, 35.3), ts(5, 38.0), ts(5, 41.5), ORANGE)]):
    y = 0.585 - r * 0.2
    c.text(f"R{r}N", who, 0.17, y, 0.044, WHITE, t_row)
    wu, wd = up * K, down * K
    c.rect(f"R{r}U", BX + wu / 2, y, wu, 0.1, BLUE, t_up, radius=0.12, grow=30)
    c.text(f"R{r}UT", f"{up:.1f}", BX + wu / 2, y, 0.042, WHITE, t_up + 0.4, rise=0)
    c.rect(f"R{r}D", BX + wu + wd / 2, y, wd, 0.1, DOWN, t_down, radius=0.12, grow=25)
    c.text(f"R{r}DT", f"{down:.1f}", BX + wu + wd / 2, y, 0.042, NAVY, t_down + 0.4, rise=0)
    c.text(f"R{r}T", tot, BX + wu + wd + 0.06, y, 0.05, col, ts(5, 44.0))
c.card("Badge", 0.5, 0.18, 0.54, 0.1, ts(5, 49.5), edge=ORANGE)
c.text("BadgeT", "อัลติให้ Silver Wolf วนเร็วกว่า ~32%", 0.5, 0.18, 0.052, ORANGE, ts(5, 49.5))
pages.append((ts(5, 22.44), ts(5, 52.92), c.out))

# ---- topic 4: EBA count vs EBA strength
c = page("C3_P4", "จำนวน EBA vs ความแรง EBA", ts(5, 53.5))
c.card("CA", 0.27, 0.43, 0.42, 0.56, ts(5, 55.0))
c.text("CAH", "จำนวนครั้ง", 0.27, 0.65, 0.05, FRAME_GOLD, ts(5, 55.0))
for r, (who, n, at, col) in enumerate([("Yao Guang", 4, ts(5, 55.6), WHITE),
                                       ("Silver Wolf", 5, ts(5, 59.7), ORANGE)]):
    y = 0.54 - r * 0.13
    c.text(f"N{r}", who, 0.13, y, 0.04, col, at)
    for k in range(n):
        c.dot(f"E{r}{k}", 0.225 + k * 0.05, y, 0.04, col, at + 0.15 * k)
c.text("CA5", "+ บัฟ Pearl ไปที่ Silver Wolf ด้วย", 0.27, 0.28, 0.038, FRAME_GOLD, ts(6, 53.1))
c.text("CA6", "(เซต / จุดขำขัน / เจ๋งแจ๋ว 30)", 0.27, 0.22, 0.034, WHITE, ts(6, 53.6))
c.card("CB", 0.73, 0.43, 0.42, 0.56, ts(6, 9.0), edge=ORANGE)
c.text("CBH", "ความแรงต่อครั้ง", 0.73, 0.65, 0.05, ORANGE, ts(6, 9.0))
c.text("CB1", "Yao Guang วนช้า สะสม MMR", 0.73, 0.57, 0.04, WHITE, ts(6, 9.0))
c.text("CB2", "+~4%", 0.73, 0.44, 0.13, ORANGE, ts(6, 29.5))
c.text("CB3", "MMR 1 หน่วย = คริดาเมจ 0.8%", 0.73, 0.29, 0.036, WHITE, ts(6, 40.6))
c.text("CB4", "คริดาเมจ +50% » ดาเมจ +8–10%", 0.73, 0.23, 0.036, WHITE, ts(6, 45.8))
pages.append((ts(5, 52.92), ts(7, 6.88), c.out))

# ---- topic 5: Yao Guang's ult and Aha
c = page("C3_P5", "แล้วท่าไม้ตายของ Yao Guang ล่ะ?", ts(7, 7.5))
c.card("F1", 0.3, 0.7, 0.3, 0.09, ts(7, 16.5))
c.text("F1T", "อัลติ Yao Guang", 0.3, 0.7, 0.042, WHITE, ts(7, 16.5))
c.text("FA", "»", 0.5, 0.705, 0.07, FRAME_GOLD, ts(7, 17.0))
c.card("F2", 0.7, 0.7, 0.3, 0.09, ts(7, 17.3), edge=ORANGE)
c.text("F2T", "เปิดช่วง Aha ทันที", 0.7, 0.7, 0.042, ORANGE, ts(7, 17.3))
c.text("GL", "พลังงานเต็ม 180", 0.5, 0.6, 0.04, WHITE, ts(7, 29.7))
c.rect("GBg", 0.5, 0.525, 0.6, 0.07, CARD, ts(7, 29.7), radius=0.3)
c.rect("GFill", 0.2 + 0.6 * 37 / 180 / 2, 0.525, 0.6 * 37 / 180, 0.07, ORANGE, ts(7, 30.5), radius=0.3, grow=25)
c.text("GT", "1 Extra Turn ≈ 37 (~1/4)", 0.2 + 0.6 * 37 / 180 + 0.14, 0.525, 0.036, WHITE, ts(7, 31.5), rise=0)
c.card("R1", 0.3, 0.27, 0.36, 0.2, ts(7, 38.2))
c.text("R1H", "อัลติ Yao Guang", 0.3, 0.325, 0.038, WHITE, ts(7, 38.2))
c.text("R1T", "4 » 5 ครั้ง", 0.3, 0.24, 0.07, FRAME_GOLD, ts(7, 38.6))
c.card("R2", 0.72, 0.27, 0.36, 0.2, ts(7, 46.0), edge=ORANGE)
c.text("R2H", "Aha ที่เพิ่มขึ้น", 0.72, 0.325, 0.038, WHITE, ts(7, 46.0))
c.text("R2T", "ไม่ถึง 10%", 0.72, 0.24, 0.07, ORANGE, ts(7, 46.4))
pages.append((ts(7, 6.88), ts(7, 52.08), c.out))

# ---- topic 6: why the two cases are close - cause chain
c = page("C3_P6", "แล้วทำไม 2 เคสนี้ใกล้กันขนาดนี้?", ts(7, 52.7))
c.text("Sub", "Silver Wolf ดีกว่าแทบทุกอย่าง แต่...", 0.5, 0.715, 0.05, WHITE, ts(7, 59.3))
for k, (head, body, at, col) in enumerate([
        ("สาเหตุ", "God Mode\nสั้นลง", ts(8, 6.0), ORANGE),
        ("ผล", "Honkai-DMG Demo\nทริกเกอร์น้อยมาก", ts(8, 12.0), WHITE),
        ("สุดท้าย", "ดาเมจปิติสุขของ\nSilver Wolf หดหาย", ts(8, 16.8), ORANGE)]):
    x = 0.2 + k * 0.3
    c.card(f"C{k}", x, 0.39, 0.26, 0.46, at, edge=col)
    c.text(f"C{k}H", head, x, 0.555, 0.044, GREY, at)
    c.text(f"C{k}T", body, x, 0.37, 0.042, col, at)
    if k:
        c.text(f"A{k}", "»", x - 0.15, 0.39, 0.055, FRAME_GOLD, at - 0.3)
pages.append((ts(7, 52.08), ts(8, 23.0), c.out))

# ---- topic 8a: what MMR 300 gives
c = page("C3_P8A", "MMR 300 ได้อะไร?", ts(9, 54.5))
for k, (num, head, sub, at) in enumerate([("1", "คริดาเมจเพิ่ม", "", ts(9, 58.5)),
                                          ("2", "กดอัลติใหม่ได้ทันที", "(ดาวน์ไทม์ = 0)", ts(10, 1.0))]):
    x = 0.28 + k * 0.44
    c.card(f"C{k}", x, 0.48, 0.4, 0.42, at)
    c.dot(f"N{k}", x - 0.145, 0.615, 0.05, FRAME_GOLD, at)
    c.text(f"NT{k}", num, x - 0.145, 0.61, 0.044, NAVY, at, rise=0)
    c.text(f"H{k}", head, x + 0.03, 0.615, 0.05, WHITE, at)
    if sub:
        c.text(f"S{k}", sub, x, 0.47, 0.044, GREY, at + 0.5)
c.text("S0b", "แต่ช่วยเพิ่มดาเมจไม่มาก", 0.28, 0.47, 0.044, ORANGE, ts(10, 7.1))
c.text("S0c", "มีทางที่ดีกว่าให้แลก » เลือกทางนั้น", 0.28, 0.37, 0.036, WHITE, ts(10, 15.9))
c.card("Badge", 0.5, 0.15, 0.5, 0.1, ts(10, 18.1), edge=ORANGE)
c.text("BadgeT", "ไม่ต้องยึดติด MMR 300", 0.5, 0.15, 0.054, ORANGE, ts(10, 18.1))
pages.append((ts(9, 52.6), ts(10, 20.8), c.out))

# ---- topic 8b: downtime 0 - the 10 / 100 minute example
c = page("C3_P8B", "ดาวน์ไทม์ = 0 ดีจริงไหม?", ts(10, 21.5))
X0, UNIT = 0.27, 0.005          # 1 "minute" = 0.005 of the width
c.text("B1L", "ปกติ", 0.15, 0.64, 0.05, WHITE, ts(10, 35.4))
c.rect("B1G", X0 + 5 * UNIT, 0.64, 10 * UNIT, 0.085, DOWN, ts(10, 36.4), radius=0.2, grow=20)
c.rect("B1B", X0 + 10 * UNIT + 50 * UNIT, 0.64, 100 * UNIT, 0.085, BLUE, ts(10, 39.6), radius=0.2, grow=40)
c.text("B1T", "ใช้อัลติ 100 นาที", X0 + 60 * UNIT, 0.64, 0.042, WHITE, ts(10, 40.4), rise=0)
c.text("B1C", "เก็บ 10 + ใช้ 100 = 110 นาที » ตีได้ 3 ครั้ง", 0.55, 0.54, 0.04, GOLD, ts(10, 42.1))
c.text("B2L", "อัปเกรด", 0.15, 0.4, 0.05, WHITE, ts(10, 52.4))
c.rect("B2B", X0 + 50 * UNIT, 0.4, 100 * UNIT, 0.085, BLUE, ts(10, 53.4), radius=0.2, grow=40)
c.text("B2T", "ใช้อัลติ 100 นาที", X0 + 50 * UNIT, 0.4, 0.042, WHITE, ts(10, 54.2), rise=0)
c.text("B2C", "เก็บ 0 + ใช้ 100 = 100 นาที » ยังตีได้ 3 ครั้ง", 0.55, 0.3, 0.04, ORANGE, ts(11, 0.8))
c.text("L9", "Silver Wolf ใช้เวลาส่วนใหญ่ช่วงใช้อัลติ ดาวน์ไทม์น้อยอยู่แล้ว", 0.5, 0.16, 0.042, WHITE,
       ts(11, 13.3))
pages.append((ts(10, 20.8), ts(11, 20.5), c.out))

# ---- topic 8c: overflow gauge
c = page("C3_P8C", "MMR 300 = MMR ล้น", ts(11, 21.0))
GX0, GW = 0.18, 0.64            # gauge 0..360 MMR
c.rect("GBg", GX0 + GW / 2, 0.48, GW, 0.1, CARD, ts(11, 21.5), radius=0.3)
c.rect("GFill", GX0 + GW * 300 / 360 / 2, 0.48, GW * 300 / 360, 0.1, BLUE, ts(11, 22.0), radius=0.3, grow=40)
c.rect("GOver", GX0 + GW * 330 / 360, 0.48, GW * 60 / 360, 0.1, PINK, ts(11, 29.7), radius=0.3, grow=20)
c.rect("Mark", GX0 + GW * 300 / 360, 0.48, 0.005, 0.17, FRAME_GOLD, ts(11, 24.9))
c.text("MarkT", "300", GX0 + GW * 300 / 360, 0.6, 0.046, FRAME_GOLD, ts(11, 24.9))
c.text("L1", "แทบไม่มีทางจบที่ 300 พอดีเป๊ะ", 0.5, 0.71, 0.052, WHITE, ts(11, 24.9))
c.text("L2", "ส่วนที่เกิน 300 » เสียทิ้งหมด", 0.5, 0.27, 0.066, PINK, ts(11, 29.7))
pages.append((ts(11, 20.5), ts(11, 36.0), c.out))

# page gates on the board
last = board.out
for k, (a, z, out) in enumerate(pages):
    fa, fz = F(a), F(z)
    gate = f"{clamp(f'(time-{fa})/15')}*{clamp(f'({fz}-time)/20')}"
    name = f"C3_Page{k + 1}"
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
add("C3_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
# motion blur along the slide: blur length = distance moved per frame (d/dt of smoothstep = 6p(1-p)/SLIDE)
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("C3_MoBlur", "DirectionalBlur", [inp("Input", src="C3_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)

# ================================================================ assemble
comp = open(sys.argv[1], encoding="utf-8").read()


def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


add("C3_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="C3_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])
# ---- node layout (Instructor/fusion-setting-workflow.md, "การจัดวาง node"): one straight main
# merge line along the bottom; each component (board, then each page) sits above the main-line
# merge that collects it. Inside a component the merges stack top to bottom in one column and
# each layer comes in from the left on its merge's row: mask, then source, then the merge. The
# component's last merge drops straight down into its main-line merge, so every link runs right
# or down.
COL, ROW, GAP = 110, 33, 1
comps = ["C3_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "C3_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")
                and not any(n.startswith(q) for q in comps if len(q) > len(pre))] for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL                     # the component's merge column
    top = MAIN - (len(spine) - 1) * ROW if pre == "C3_Board" else 0   # the board ends on the main line
    pos[pre + "Canvas"] = (xm, top - ROW)
    for k, m in enumerate(spine):
        y = top + k * ROW
        pos[m] = (xm, y)
        pos[m[:-2]] = (xm - COL, y)
        pos[m[:-2] + "Mask"] = (xm - 2 * COL, y)
    cols.append(xm)
    x0 = xm + (GAP + 1) * COL
tail = [n for n, *_ in tools if n not in pos]
gates = [n for n in tail if n.startswith("C3_Page")]
for k, n in enumerate(gates):           # gate k collects page component k+1, right under its column
    pos[n] = (cols[k + 1], MAIN)
ends = cols
x = ends[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["C3_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
tools = [(n, t, i, *pos[n]) for n, t, i, *_ in tools]
for name, (x, y) in pos_media.items():
    a = comp.index(f"\t\t{name} = ")
    z = comp.index("\n\t\t}", a)       # the skeleton's MediaIn/MediaOut carry no ViewInfo: add one
    sep = "" if comp[z - 1] == "," else ","
    comp = comp[:z] + f"{sep}\n\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }}," + comp[z:]
extra = "".join(tool_text(*t) for t in tools)
comp = comp.replace('SourceOp = "MediaIn1",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},',
                    'SourceOp = "C3_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "C3_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + extra + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z))
for a, z, _ in pages:
    print("page", F(a), F(z))
