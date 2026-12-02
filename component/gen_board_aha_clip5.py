"""Explainer board for clip 5 (summary: who to pull) of the "Aha VS Pearl" guide, V2 Adjustment Clip.

Same board / slide / page-gate system as gen_clip3_board.py (skill resolve-explainer-board).
One round: the board slides in when the skill section starts and leaves before transition T3.

Times are seconds of Clip.srt, which is timeline time from 01:00:00:00. The V2 Adjustment Clip starts
at timeline frame 221726 = 5726 frames after the timeline start, so comp frame = srt*60 - 5726.

Facecam (V5 chibi) sits bottom centre: nothing is placed in x 0.45-0.7, y < 0.26.

usage: python -I gen_board_aha_clip5.py <empty comp> <out.comp> <adj clip start frame>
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
DOWN = (0.64, 0.74, 0.88)   # blue-tinted grey = ไม่มี Pearl (user 2026-11-06)
PINK = (1.0, 0.45, 0.45)
EMOTE = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\Elation\\\\"
COMP_LEN = 17199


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
ROUNDS = [(ts(14, 16.5), ts(19, 0.9))]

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
board = Chain("C5_Board", NAVY, alpha=BOARD_ALPHA)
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
        c.text(f"K{k}H", hd, x, y + h / 2 - 0.05, 0.036, GREY, at)
        c.text(f"K{k}T", body, x, y - 0.03, 0.036, col, at)
        if k:
            c.text(f"A{k}", "»", x - 0.15, y, 0.055, FRAME_GOLD, at - 0.3)


# ---- 1: without Pearl, Nihilux is an ordinary upgrade
c = page("C5_P1", "ไม่มี Pearl: Nihilux เป็นแค่ตัวอัปเกรดทั่วไป", ts(14, 17.0))
c.text("L1", "เพิ่มดาเมจราว 20–26% ไม่ต่างจากช่องทางอัปเกรดอื่นมากนัก", 0.5, 0.735, 0.036, WHITE, ts(14, 24.4))
c.text("Hd", "ทีม Silver Wolf ที่ไม่มี Pearl · ดาเมจที่เพิ่ม", 0.5, 0.665, 0.03, GREY, ts(14, 46.3))
K = 0.012
for r, (who, v, at, col) in enumerate([("Yao Guang E1", 33, ts(14, 48.6), BLUE),
                                       ("LC Silver Wolf", 25, ts(14, 50.6), BLUE),
                                       ("Nihilux", 26.3, ts(14, 53.6), ORANGE)]):
    y = 0.58 - r * 0.09
    c.text(f"R{r}N", who, 0.19, y, 0.034, ORANGE if col == ORANGE else WHITE, at)
    bar(c, f"R{r}B", 0.31, y, v * K, 0.06, col, at, f"{v}%")
c.text("Av", "ทีม Aventurine: ดัน Aventurine E2 ได้ ~34% ต่อทอง คุ้มกว่า", 0.5, 0.3, 0.032, GOLD, ts(15, 1.5))
pages.append((ts(14, 16.5), ts(15, 8.5), c.out))

# ---- 2: with Pearl the numbers change
c = page("C5_P2", "พอมี Pearl ตัวเลขเปลี่ยนทันที", ts(15, 9.0))
c.rect("LgN", 0.36, 0.72, 0.03, 0.035, DOWN, ts(15, 15.0), radius=0.2)
c.text("LgNT", "ไม่มี Pearl", 0.44, 0.72, 0.032, WHITE, ts(15, 15.0))
c.rect("LgP", 0.56, 0.72, 0.03, 0.035, BLUE, ts(15, 15.0), radius=0.2)
c.text("LgPT", "มี Pearl", 0.625, 0.72, 0.032, WHITE, ts(15, 15.0))
K = 0.0078
for r, (team, a, b, at) in enumerate([("Silver Wolf", 26.3, 39.5, ts(15, 18.8)),
                                      ("Aventurine", 23.8, 45.2, ts(15, 23.0)),
                                      ("Evanescia", 9.7, 58.5, ts(15, 28.8))]):
    y = 0.6 - r * 0.125
    c.text(f"T{r}", team, 0.17, y, 0.036, WHITE, at)
    bar(c, f"T{r}A", 0.29, y + 0.028, a * K, 0.042, DOWN, at, f"+{a}%", 0.028)
    bar(c, f"T{r}B", 0.29, y - 0.025, b * K, 0.042, BLUE, at + 0.8, f"+{b}%", 0.03)
c.text("End", "เก่งสุดเมื่อมีตัวปิติสุขครบ 4 ตัว รวม Pearl", 0.27, 0.2, 0.032, ORANGE, ts(15, 36.7))
pages.append((ts(15, 8.5), ts(15, 44.8), c.out))

# ---- 3: why Pearl helps Nihilux
c = page("C5_P3", "ทำไม Pearl ช่วย Nihilux ได้มาก?", ts(15, 45.3))
chain(c, [("อัลติ Pearl", "ตัวละคร\nวนเร็วขึ้น", ts(15, 49.0), WHITE),
          ("Emanator", "ได้เทิร์นถี่ขึ้น\nเก็บ Wishpower ไว", ts(15, 53.0), WHITE),
          ("Nihilux", "กดอัลติ\nเข้าโหมดอัลติบ่อย", ts(15, 57.9), ORANGE)])
c.text("B", "+ เจ๋งแจ๋ว / จุดขำขัน ทำงานเข้ากับอัลติ Pearl ได้ดีมาก", 0.5, 0.3, 0.034, WHITE, ts(16, 2.3))
pages.append((ts(15, 44.8), ts(16, 14.4), c.out))

# ---- 4: recommendation
c = page("C5_P4", "สรุป: ควรกดใครก่อน?", ts(16, 14.9))
c.img("Img", EMOTE + "Pearl.png", 256, 0.3, 0.5, 0.15, ts(16, 16.3))
c.text("R1", "กด Pearl ก่อน", 0.66, 0.62, 0.06, ORANGE, ts(16, 16.3))
c.text("R2", "เพื่อใช้ Nihilux ได้เต็มประสิทธิภาพ", 0.66, 0.535, 0.034, WHITE, ts(16, 18.5))
c.card("Bx", 0.66, 0.38, 0.46, 0.14, ts(16, 22.2))
c.text("BxH", "ตู้ Nihilux อยู่ตลอด patch 4.7", 0.66, 0.405, 0.036, FRAME_GOLD, ts(16, 22.2))
c.text("BxT", "~6 สัปดาห์ ยังทันเก็บแล้วกด Nihilux", 0.66, 0.35, 0.03, WHITE, ts(16, 26.6))
pages.append((ts(16, 14.4), ts(16, 44.0), c.out))

# ---- 5a: only one pick -> Pearl, reason 1
c = page("C5_P5", "ถ้าเลือกได้ตัวเดียว » Pearl", ts(16, 46.0))
c.text("S", "เหตุผล 1: อยากเคลียร์ภายใน 4 ไซเคิล", 0.5, 0.735, 0.04, FRAME_GOLD, ts(16, 53.4))
c.text("Hd", "ดาเมจที่เพิ่มจากทองแรก (แล้วแต่ทีม)", 0.5, 0.67, 0.028, GREY, ts(17, 2.1))
K = 0.0075
for r, (who, v, lab, at, col) in enumerate([("Pearl", 60, "+30–60%", ts(17, 3.8), BLUE),
                                            ("Nihilux", 28, "+12–28%", ts(17, 8.3), ORANGE)]):
    y = 0.6 - r * 0.08
    c.text(f"R{r}N", who, 0.19, y, 0.036, WHITE, at)
    bar(c, f"R{r}B", 0.28, y, v * K, 0.055, col, at, lab, 0.034)
c.text("Sw", "ทีม Silver Wolf: Nihilux ต้องใช้", 0.5, 0.425, 0.034, WHITE, ts(17, 10.95))
c.text("Sw2", "2 ทอง = Pearl E0  ·  5 ทอง = Pearl E2", 0.5, 0.36, 0.04, ORANGE, ts(17, 12.9))
c.text("Ex", "ยกเว้นบางเคส เช่นทีม Evanescia ที่จบ 0–1 ไซเคิล", 0.5, 0.29, 0.028, GREY, ts(17, 20.2))
pages.append((ts(16, 44.0), ts(17, 33.0), c.out))

# ---- 5b: reason 2, rerun order
c = page("C5_P6", "เหตุผล 2: Nihilux มีโอกาสรีรันก่อน", ts(17, 33.6))
chain(c, [("Nihilux", "นิยมกว่า\nPearl", ts(17, 35.1), WHITE),
          ("ตู้ก่อนๆ", "ตัวนิยมรีรันก่อน\nCyrene ก่อน Evernight", ts(17, 41.6), WHITE),
          ("ดังนั้น", "Nihilux อาจ\nรีรันก่อน Pearl", ts(17, 56.3), ORANGE)])
c.text("B", "ตู้ Nihilux อยู่ทั้ง 4.7 กด Pearl ก่อนก็ยังตามได้", 0.5, 0.3, 0.034, ORANGE, ts(18, 0.2))
pages.append((ts(17, 33.0), ts(18, 6.96), c.out))

# ---- 6: if you love Nihilux
c = page("C5_P7", "แต่ถ้าอวย Nihilux สุดใจ", ts(18, 7.5))
c.img("Img", EMOTE + "Nihilux\\\\2.png", 510, 0.5, 0.665, 0.11, ts(18, 10.4))
for k, (hd, b1, b2, at, at1, at2) in enumerate([
        ("1. patch หน้าอาจเข้าทางหนี้ปิติสุข", "มอนปนเปื้อน / มอนที่ฮีลตัวเอง", "ดาเมจทีม Nihilux อาจโดดขึ้นมาสูสี",
         ts(18, 21.8), ts(18, 31.6), ts(18, 36.2)),
        ("2. Global Passive", "Fast forward แอนิเมชันช่วงเวลา Aha", "ผู้เล่น CE Server พูดตรงกัน",
         ts(18, 40.5), ts(18, 45.6), ts(18, 49.7))]):
    x = 0.28 + k * 0.44
    c.card(f"C{k}", x, 0.42, 0.4, 0.26, at, edge=ORANGE if k else GOLD)
    c.text(f"C{k}H", hd, x, 0.5, 0.032, FRAME_GOLD, at)
    c.text(f"C{k}A", b1, x, 0.42, 0.032, WHITE, at1)
    c.text(f"C{k}B", b2, x, 0.355, 0.028, GREY, at2)
pages.append((ts(18, 6.96), ts(19, 4.0), c.out))

# page gates
last = board.out
for k, (a, z, out) in enumerate(pages):
    gate = f"{clamp(f'(time-{F(a)})/15')}*{clamp(f'({F(z)}-time)/20')}"
    name = f"C5_Page{k + 1}"
    add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                        inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
    last = name

ws = []
for a, z in ROUNDS:
    ws.append(f"({smooth(clamp(f'(time-{F(a)})/{SLIDE}'))}-{smooth(clamp(f'(time-{F(z)})/{SLIDE}'))})")
w = "+".join(ws)
add("C5_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("C5_MoBlur", "DirectionalBlur", [inp("Input", src="C5_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)
add("C5_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="C5_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])

# ================================================================ layout (resolve-basic §1)
COL, ROW, GAP = 110, 33, 1
comps = ["C5_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "C5_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")]
          for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL
    top = MAIN - (len(spine) - 1) * ROW if pre == "C5_Board" else 0
    pos[pre + "Canvas"] = (xm, top - ROW)
    for k, m in enumerate(spine):
        y = top + k * ROW
        pos[m] = (xm, y)
        pos[m[:-2]] = (xm - COL, y)
        if m[:-2] + "Mask" in {n for n, *_ in tools}:
            pos[m[:-2] + "Mask"] = (xm - 2 * COL, y)
    cols.append(xm)
    x0 = xm + (GAP + 1) * COL
tail = [n for n, *_ in tools if n not in pos]
gates = [n for n in tail if n.startswith("C5_Page")]
for k, n in enumerate(gates):
    pos[n] = (cols[k + 1], MAIN)
x = cols[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["C5_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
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
                    'SourceOp = "C5_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "C5_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + "".join(tool_text(*t) for t in tools) + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z), "gone", F(z) + SLIDE)
for a, z, _ in pages:
    print("page", F(a), F(z))
