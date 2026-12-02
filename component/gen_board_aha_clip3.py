"""Explainer board for clip 3 (Nihilux skills) of the "Aha VS Pearl" guide, V2 Adjustment Clip.

Same board / slide / page-gate system as gen_clip3_board.py (skill resolve-explainer-board).
One round: the board slides in when the skill section starts and leaves before transition T3.

Times are seconds of Clip.srt, which is timeline time from 01:00:00:00. The V2 Adjustment Clip starts
at timeline frame 221726 = 5726 frames after the timeline start, so comp frame = srt*60 - 5726.

Facecam (V5 chibi) sits bottom centre: nothing is placed in x 0.45-0.7, y < 0.26.

usage: python -I gen_board_aha_clip3.py <empty comp exported from the V2 clip> <out.comp>
"""
import re
import sys

ADJ_START = 5726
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
PINK = (1.0, 0.45, 0.45)
EMOTE = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\Elation\\\\"
COMP_LEN = 15191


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
ROUNDS = [(ts(1, 36.6), ts(5, 46.9))]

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
board = Chain("C3_Board", NAVY, alpha=BOARD_ALPHA)
board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02,
           solid=False, border=0.0025)

pages = []
TITLE_Y, TITLE_S = 0.855, 0.064


def page(prefix, title, t_title):
    c = Chain(prefix)
    c.text("Title", title, 0.5, TITLE_Y, TITLE_S, FRAME_GOLD, t_title)
    c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, t_title + 0.3)
    return c


# ---- 1: names
c = page("C3_P1", "เทพดารา Aha = Nihilux", ts(1, 37.2))
c.card("CA", 0.29, 0.48, 0.38, 0.42, ts(1, 51.4))
c.text("CAH", "ช่วงเวลา Aha", 0.29, 0.6, 0.05, FRAME_GOLD, ts(1, 51.4))
c.text("CA1", "ระบบช่วงเวลาของทีมปิติสุข", 0.29, 0.48, 0.036, WHITE, ts(1, 52.0))
c.text("CA2", "ยังเรียกว่าช่วงเวลา Aha", 0.29, 0.38, 0.034, GREY, ts(1, 52.6))
c.card("CB", 0.71, 0.48, 0.38, 0.42, ts(1, 53.5), edge=ORANGE)
c.img("CBI", EMOTE + "Nihilux\\\\3.png", 510, 0.71, 0.565, 0.1, ts(1, 53.5))
c.text("CB1", "ตัวละครเทพดารา Aha", 0.71, 0.42, 0.036, GREY, ts(1, 54.0))
c.text("CB2", "= Nihilux", 0.71, 0.34, 0.054, ORANGE, ts(1, 56.3))
pages.append((ts(1, 36.6), ts(2, 1.16), c.out))

# ---- 2: Wish Power
c = page("C3_P2", "ไม่ใช้พลังงาน ใช้ Wishpower", ts(2, 1.8))
for k in range(8):
    c.dot(f"W{k}", 0.2 + k * 0.06, 0.70, 0.04, FRAME_GOLD, ts(2, 8.3) + k * 0.15)
c.text("WT", "8 แต้ม = กดอัลติ", 0.79, 0.722, 0.044, ORANGE, ts(2, 10.4))
for k, (body, gain, at) in enumerate([
        ("กดสกิล / ตีปกติ\n/ สกิลปิติสุข", "+1", ts(2, 18.5)),
        ("Emanator\nเริ่มเทิร์น", "+1", ts(2, 26.4)),
        ("จุดขำขันแตะ 40\nครั้งแรก", "+1", ts(2, 39.3)),
        ("ได้ฮีล / โล่\nจากเพื่อน", "+1", ts(2, 51.6))]):
    x = 0.14 + k * 0.24
    c.card(f"C{k}", x, 0.44, 0.21, 0.33, at, edge=ORANGE if k == 2 else GOLD)
    c.dot(f"N{k}", x, 0.54, 0.034, FRAME_GOLD, at)
    c.text(f"NT{k}", str(k + 1), x, 0.536, 0.032, NAVY, at, rise=0)
    c.text(f"B{k}", body, x, 0.46, 0.032, WHITE, at)
    if k == 1:
        c.text("EmN", "(ตัวที่โดนสกิลต่อสู้ของ Nihilux)", x, 0.395, 0.022, GREY, at + 2.0)
    c.text(f"G{k}", gain, x, 0.36 if k == 2 else 0.335, 0.05, FRAME_GOLD, at + 0.4)
    if k == 2:
        c.text("CD", "CRIT DMG ทีม +40%", x, 0.305, 0.028, ORANGE, at + 0.8)
c.text("Max", "สะสมได้สูงสุด 10 แต้ม", 0.79, 0.665, 0.03, WHITE, ts(3, 0.2))
pages.append((ts(2, 1.16), ts(3, 4.56), c.out))

# ---- 3: ultimate flow
c = page("C3_P3", "กดอัลติแล้วเกิดอะไรขึ้น?", ts(3, 5.2))
for k, (txt, at, col) in enumerate([("อัลติ Nihilux", ts(3, 5.4), WHITE),
                                     ("ช่วงเวลา Aha\nแอคชัน +20%", ts(3, 7.2), ORANGE),
                                     ("Faces of Elation\nโหมดอัลติ 3 เทิร์น", ts(3, 11.5), FRAME_GOLD)]):
    x = 0.2 + k * 0.3
    c.card(f"F{k}", x, 0.6, 0.25, 0.16, at, edge=ORANGE if k == 1 else GOLD)
    c.text(f"F{k}T", txt, x, 0.6, 0.036, col, at)
    if k:
        c.text(f"A{k}", "»", x - 0.15, 0.605, 0.06, FRAME_GOLD, at - 0.3)
c.text("Sub", "ระหว่างโหมดอัลติ ชื่อแต้มจะเปลี่ยน", 0.5, 0.45, 0.036, GREY, ts(3, 20.8))
c.card("L", 0.27, 0.34, 0.4, 0.13, ts(3, 22.8))
c.text("LH", "จุดขำขัน » Bliss", 0.27, 0.365, 0.036, FRAME_GOLD, ts(3, 22.8))
c.text("LT", "จบช่วงเวลา Aha ได้คืน 10%", 0.27, 0.31, 0.032, WHITE, ts(3, 25.1))
c.card("R", 0.73, 0.34, 0.4, 0.13, ts(3, 29.6))
c.text("RH", "แต้มเจ๋งแจ๋ว » Party Trick", 0.73, 0.365, 0.036, FRAME_GOLD, ts(3, 29.6))
c.text("RT", "ในคลิปนี้เรียกชื่อเดิม", 0.73, 0.31, 0.032, GREY, ts(3, 31.5))
pages.append((ts(3, 4.56), ts(3, 38.2), c.out))

# ---- 4: unlocks alternate traces of every Elation character
c = page("C3_P4", "เปิด Innate Trace ตัวละครปิติสุขทุกตัว", ts(3, 38.8))
for k, (who, file, px, body, at) in enumerate([
        ("Nihilux", "Nihilux\\\\4.png", 510, "CRIT Rate +12%\nตีเจาะ DEF 30%", ts(3, 51.9)),
        ("Pearl", "Pearl.png", 256, "เจ๋งแจ๋วสูงสุด 50 » 75\nจบเทิร์นพิเศษ เก็บคืน 10%", ts(3, 56.0)),
        ("Silver Wolf 999", "SW999.png", 256, "Hidden MMR ล้นได้ 360\nCRIT DMG +40%", ts(4, 6.4)),
        ("Evanescia", "Evanescia.png", 256, "ทุก 480 เจ๋งแจ๋ว\nอัลติถัดไป +75%", ts(4, 15.3))]):
    x = 0.14 + k * 0.24
    c.card(f"C{k}", x, 0.48, 0.21, 0.42, at, edge=ORANGE if k == 1 else GOLD)
    if file:
        c.img(f"I{k}", EMOTE + file, px, x, 0.59, 0.09, at)
    else:
        c.text(f"I{k}", "P", x, 0.58, 0.11, ORANGE, at)
    c.text(f"H{k}", who, x, 0.475, 0.036, FRAME_GOLD, at)
    c.text(f"T{k}", body, x, 0.375, 0.028, WHITE, at + 0.4)
c.text("E2", "Nihilux E2 » อัปเกรดความสามารถนี้ได้อีก", 0.25, 0.2, 0.034, ORANGE, ts(4, 27.2))
pages.append((ts(3, 38.2), ts(4, 31.72), c.out))

# ---- 5: Elation debt on a 1,000 HP enemy
c = page("C3_P5", "กลไกใหม่: หนี้ปิติสุข", ts(4, 32.3))
c.text("L1", "ดาเมจที่ทำ 25% » กลายเป็นหนี้ติดตัวมอน", 0.5, 0.71, 0.046, WHITE, ts(4, 42.9))
BX0, BW, BY = 0.25, 0.58, 0.56
DEBT = 0.03                      # 25/1000 drawn a little wider so it can be seen
c.text("HPL", "มอน HP\n1,000", 0.15, BY, 0.04, WHITE, ts(4, 49.3))
c.rect("HPBg", BX0 + BW / 2, BY, BW, 0.08, CARD, ts(4, 49.3), radius=0.3)
c.rect("HPFill", BX0 + BW / 2, BY, BW, 0.08, BLUE, ts(4, 50.0), radius=0.3, grow=35)
c.text("Hit", "ตี 100", BX0 + BW / 2, BY, 0.04, WHITE, ts(4, 51.2), rise=0)
c.rect("Debt", BX0 + BW - DEBT / 2, BY, DEBT, 0.08, PINK, ts(4, 53.8), radius=0.15)
c.text("DebtT", "หนี้ 25", BX0 + BW - DEBT / 2, BY + 0.085, 0.036, PINK, ts(4, 53.8))
c.rect("Cap", BX0 + BW - DEBT, BY, 0.004, 0.13, FRAME_GOLD, ts(5, 0.4))
c.text("CapT", "ฟื้นเลือดได้สูงสุด 975", BX0 + BW - DEBT - 0.13, BY - 0.095, 0.036, FRAME_GOLD, ts(5, 0.4))
c.card("Badge", 0.5, 0.33, 0.62, 0.1, ts(4, 56.0), edge=ORANGE)
c.text("BadgeT", "มอนฮีลเกิน Max HP − หนี้ปิติสุข ไม่ได้", 0.5, 0.33, 0.042, ORANGE, ts(4, 56.0))
pages.append((ts(4, 31.72), ts(5, 5.52), c.out))

# ---- 6: other abilities
c = page("C3_P6", "ความสามารถอื่นของ Nihilux", ts(5, 6.0))
c.card("CA", 0.28, 0.5, 0.4, 0.36, ts(5, 8.0))
c.text("CAH", "จบช่วงเวลา Aha", 0.28, 0.63, 0.044, FRAME_GOLD, ts(5, 8.0))
c.text("CA1", "ออกสกิลปิติสุขเป็นคนสุดท้าย", 0.28, 0.555, 0.032, WHITE, ts(5, 8.6))
c.text("CA2", "True DMG 20%", 0.28, 0.46, 0.06, ORANGE, ts(5, 12.7))
c.text("CA3", "ของดาเมจทั้งทีมในช่วงเวลา Aha นั้น", 0.28, 0.375, 0.032, WHITE, ts(5, 14.0))
c.card("CB", 0.72, 0.5, 0.4, 0.36, ts(5, 17.9))
c.text("CBH", "มี Nihilux ในบัญชี", 0.72, 0.63, 0.044, FRAME_GOLD, ts(5, 17.9))
c.text("CB1", "สปีดพื้นฐานของช่วงเวลา Aha", 0.72, 0.555, 0.032, WHITE, ts(5, 18.5))
c.text("CB2", "80 » base SPD Nihilux", 0.72, 0.46, 0.052, ORANGE, ts(5, 20.3))
c.text("CB3", "ช่วงเวลา Aha มาถี่ขึ้นนิดหน่อย", 0.72, 0.375, 0.032, WHITE, ts(5, 24.5))
pages.append((ts(5, 5.52), ts(5, 49.0), c.out))

# page gates
last = board.out
for k, (a, z, out) in enumerate(pages):
    gate = f"{clamp(f'(time-{F(a)})/15')}*{clamp(f'({F(z)}-time)/20')}"
    name = f"C3_Page{k + 1}"
    add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                        inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
    last = name

ws = []
for a, z in ROUNDS:
    ws.append(f"({smooth(clamp(f'(time-{F(a)})/{SLIDE}'))}-{smooth(clamp(f'(time-{F(z)})/{SLIDE}'))})")
w = "+".join(ws)
add("C3_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("C3_MoBlur", "DirectionalBlur", [inp("Input", src="C3_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)
add("C3_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="C3_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])

# ================================================================ layout (resolve-basic §1)
COL, ROW, GAP = 110, 33, 1
comps = ["C3_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "C3_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")]
          for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL
    top = MAIN - (len(spine) - 1) * ROW if pre == "C3_Board" else 0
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
gates = [n for n in tail if n.startswith("C3_Page")]
for k, n in enumerate(gates):
    pos[n] = (cols[k + 1], MAIN)
x = cols[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["C3_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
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
                    'SourceOp = "C3_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "C3_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + "".join(tool_text(*t) for t in tools) + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z), "gone", F(z) + SLIDE)
for a, z, _ in pages:
    print("page", F(a), F(z))
