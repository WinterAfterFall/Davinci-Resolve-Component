"""Build the Fusion comp for clip 4 (Pearl Ult guide, "real play vs calculation"), V2 Adjustment Clip.

Part 1 (other creator's test, 14:11-14:51): the "Popup Text Box With Title" macro, as in clip 2
(Visible open/close, content Blend 30 f out / 30 f in at the state swap, title text by time).
Part 2 (14:51-end): the "Black Board.png" slides in from the right and stays as the background;
three chalk pages (prefix P4_B1/B2/B3) are written on it in sync with the narration.

Render cost: every part / page is merged in through one gate Merge whose Blend is 0 outside its
time window, so Fusion skips the whole branch there (Blend 0 = pass-through, inputs not rendered).

Every time is in SRT seconds of "[Thai (corrected)] 1 [DownSub.com].srt". 4.mp4 audio lines up with
the SRT at srt = clip time + 841.4 (checked against the pauses in 4.mp4). The comp starts at the
Adjustment Clip start, timeline 266669 = 21 frames after 4.mp4 starts (266648).

usage: python gen_clip4.py <empty comp exported from the clip> <macro .setting> <out.comp>
"""
import sys

SRT_AT_CLIP0 = 841.4        # srt seconds at the first frame of 4.mp4
ADJ_OFFSET = 266669 - 266648
FPS = 60
BOARD_PNG = r"E:\Youtube\Image\Work\Black Board.png"
BOARD_SCALE = 1920 / 1672   # png is 1672 x 941
FONT = "Open Sans Sukhumvit"   # popup (house font)
CHALK = "TH Mali Grade 6"       # handwriting font for the board
CHALK_WEIGHT = 0.035            # outline thickness added to the chalk text
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
C_WHITE = (0.95, 0.95, 0.91)
C_YELLOW = (1.0, 0.87, 0.42)
C_PINK = (1.0, 0.58, 0.58)
C_BLUE = (0.6, 0.82, 1.0)
C_DARK = (0.12, 0.15, 0.16)


def ts(mm, ss):
    return mm * 60 + ss


def F(t):
    return int(round((t - SRT_AT_CLIP0) * FPS)) - ADJ_OFFSET


def clamp(e):
    return f"min(max({e},0),1)"


# ---------------------------------------------------------------- timing
OPEN, CLOSE = ts(14, 11.6), ts(14, 50.4) - 4 / FPS   # popup box; fully closed at the cut 01:14:53:44 (comp 2955)
SWAPS = [ts(14, 37.6)]                          # popup state change
TITLES = ["ผลเทสจากการเล่นจริง", "ทุกคนคิดยังไง?"]
BLEND = 30
REVEAL = 15
WRITE = 24                                      # chalk write-on length
BOARD_IN, SLIDE = ts(14, 51.0), 50
PAGES = [ts(14, 54.0), ts(15, 45.8), ts(16, 47.0)]   # page starts; each fades out 30 f before the next
END = 10 ** 6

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

    def __init__(self, prefix):
        self.p = prefix
        self.out = prefix + "Canvas"
        add(self.out, "Background", FRAME + [inp("TopLeftAlpha", 0)])

    def merge(self, src, blend_expr):
        m = f"{src}_M"
        add(m, "Merge", [inp("Background", src=self.out), inp("Foreground", src=src),
                         inp("Blend", 0, blend_expr), inp("PerformDepthMerge", 0)])
        self.out = m

    def text(self, name, s, x, y, size, color, at, font=FONT, style="Bold", write=False):
        name = self.p + name
        s = s.replace("\n", "\\n")
        extra = []
        if write:   # chalk: write on left to right
            extra.append(inp("End", 0, clamp(f"(time-{F(at)})/{WRITE}")))
        if font == CHALK:   # same-colour outline makes the thin handwriting font read as chalk
            extra += [inp("Enabled2", 1), inp("Thickness2", CHALK_WEIGHT),
                      inp("Red2", color[0]), inp("Green2", color[1]), inp("Blue2", color[2])]
        add(name, "TextPlus", FRAME + [
            inp("StyledText", f'"{s}"'), inp("Font", f'"{font}"'), inp("Style", f'"{style}"'),
            inp("Size", size), inp("Center", f"{{ {x}, {y} }}"),
            inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2]),
        ] + extra)
        self.merge(name, clamp(f"(time-{F(at)})/{4 if write else REVEAL}"))

    def rect(self, name, x, y, w, h, color, at, radius=0.0, grow=0, alpha=1.0):
        """grow > 0: the rect grows from its left edge over `grow` frames."""
        name = self.p + name
        if grow:
            g = clamp(f"(time-{F(at)})/{grow}")
            g = f"({g}*{g}*(3-2*{g}))"
            size = [inp("Center", f"{{ {x - w / 2}, {y} }}", f"Point({x - w / 2}+{w}*{g}/2, {y})"),
                    inp("Width", w, f"{w}*{g}")]
        else:
            size = [inp("Center", f"{{ {x}, {y} }}"), inp("Width", w)]
        add(name + "Mask", "RectangleMask", MASK + size + [inp("Height", h), inp("CornerRadius", radius)])
        add(name, "Background", FRAME + [
            inp("EffectMask", src=name + "Mask", out="Mask"),
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2]),
            inp("TopLeftAlpha", alpha)])
        self.merge(name, "1" if grow else clamp(f"(time-{F(at)})/{REVEAL}"))

    def hline(self, name, x0, x1, y, at, color=C_WHITE, grow=WRITE):
        self.rect(name, (x0 + x1) / 2, y, x1 - x0, 0.005, color, at, grow=grow, alpha=0.85)

    def vline(self, name, x, y0, y1, at, color=C_WHITE):
        self.rect(name, x, (y0 + y1) / 2, 0.003, y1 - y0, color, at, alpha=0.85)


# ================================================================ part 1: popup content
pop = Chain("P4_")
bounds = [-10 ** 6] + [F(s) for s in SWAPS] + [10 ** 6]


def gate(state):
    return f"(time >= {bounds[state]} and time < {bounds[state + 1]} and 1 or 0)"


def ptext(name, s, x, y, size, color, state, at):
    pop.text(name, s, x, y, size, color, at)
    tools[-1] = (tools[-1][0], tools[-1][1],
                 tools[-1][2][:2] + [inp("Blend", 0, gate(state) + "*" + clamp(f"(time-{F(at)})/{REVEAL}"))]
                 + tools[-1][2][3:], tools[-1][3], tools[-1][4])


# state 0: the test clip and its results
ptext("S1Head", "คลิปเทส: กดอัลติ Pearl ใส่ใครดี?", 0.5, 0.625, 0.05, WHITE, 0, ts(14, 15.6))
for i, (who, at, res, res_at, col) in enumerate([
        ("Yao Guang", ts(14, 22.2), "0 Cycle", ts(14, 31.4), WHITE),
        ("Silver Wolf", ts(14, 24.0), "1 Cycle", ts(14, 35.4), ORANGE),
        ("Hibana", ts(14, 27.0), "0 Cycle", ts(14, 31.4), WHITE)]):
    y = 0.5 - i * 0.085
    ptext(f"S1N{i}", who, 0.4, y, 0.046, WHITE, 0, at)
    ptext(f"S1A{i}", "»", 0.52, y + 0.004, 0.046, GOLD, 0, res_at)
    ptext(f"S1R{i}", res, 0.63, y, 0.046, col, 0, res_at)
# state 1: two reactions
ptext("S2Head", "ผลแบบนี้ » น่าจะคิดได้ 2 แบบ", 0.5, 0.625, 0.042, WHITE, 1, ts(14, 40.0))
ptext("S2L1", "1  เทสผิดแน่ๆ / มีอะไรไบแอส", 0.5, 0.49, 0.048, ORANGE, 1, ts(14, 42.6))
ptext("S2L2", "2  WAF คำนวณอะไรผิดแน่ๆ", 0.5, 0.36, 0.048, ORANGE, 1, ts(14, 46.0))
POP_CONTENT = pop.out

# ================================================================ part 2: board pages
pages = []

# ---- page 1: why creators calculate - RNG
b = Chain("P4_B1")
b.text("Title", "ทำไม Influencer ถึงใช้การคำนวณ?", 0.5, 0.89, 0.08, C_YELLOW, ts(14, 56.6), CHALK, write=True)
b.hline("TitleU", 0.16, 0.84, 0.825, ts(14, 57.4), C_YELLOW)
b.text("Q1", "จ้าง TC / คำนวณเอง", 0.25, 0.735, 0.062, C_WHITE, ts(14, 58.6), CHALK, write=True)
b.text("Vs", "vs", 0.5, 0.735, 0.055, C_PINK, ts(15, 0.6), CHALK, write=True)
b.text("Q2", "เล่นจริง ปล่อยออโต้ ก็ได้นี่?", 0.75, 0.735, 0.062, C_WHITE, ts(15, 1.8), CHALK, write=True)
b.text("Rng", "RNG", 0.5, 0.475, 0.2, C_PINK, ts(15, 9.6), CHALK, write=True)
b.text("RngSub", "ผลแต่ละตาไม่เหมือนกัน", 0.5, 0.33, 0.046, C_WHITE, ts(15, 13.2), CHALK, write=True)
# brackets from RNG to the four causes
CY1, CY2 = 0.59, 0.36
b.hline("BrL", 0.335, 0.385, 0.475, ts(15, 19.8), grow=12)
b.vline("BrLV", 0.335, CY2, CY1, ts(15, 19.8))
b.hline("BrLT1", 0.315, 0.335, CY1, ts(15, 19.8), grow=8)
b.hline("BrLT2", 0.315, 0.335, CY2, ts(15, 27.4), grow=8)
b.hline("BrR", 0.615, 0.665, 0.475, ts(15, 24.6), grow=12)
b.vline("BrRV", 0.665, CY2, CY1, ts(15, 24.6))
b.hline("BrRT1", 0.665, 0.685, CY1, ts(15, 24.6), grow=8)
b.hline("BrRT2", 0.665, 0.685, CY2, ts(15, 30.4), grow=8)
b.text("C1", "Overkill", 0.175, CY1, 0.068, C_YELLOW, ts(15, 20.4), CHALK, write=True)
b.text("C1s", "ดาเมจเกินเลือดมอน ไม่ถูกนับ", 0.175, CY1 - 0.075, 0.042, C_WHITE, ts(15, 22.6), CHALK, write=True)
b.text("C2", "มอนจะตีใคร", 0.825, CY1, 0.068, C_YELLOW, ts(15, 25.4), CHALK, write=True)
b.text("C3", "บัฟ MOC แต่ละรอบ", 0.175, CY2, 0.064, C_YELLOW, ts(15, 27.4), CHALK, write=True)
b.text("C4", "Relic ไม่เท่ากัน", 0.825, CY2, 0.068, C_YELLOW, ts(15, 30.4), CHALK, write=True)
b.text("C4s", "ทีม A อาจ Relic ดีกว่าทีม B", 0.825, CY2 - 0.075, 0.04, C_WHITE, ts(15, 34.6), CHALK, write=True)
b.text("Foot", "» เลยนิยมใช้การคำนวณมากกว่า", 0.27, 0.15, 0.062, C_BLUE, ts(15, 41.4), CHALK, write=True)
pages.append(b.out)

# ---- page 2: calculation vs real play
b = Chain("P4_B2")
b.text("Title", "ใช้การคำนวณเป็นบรรทัดฐานไปเลย?", 0.5, 0.9, 0.072, C_YELLOW, ts(15, 49.0), CHALK, write=True)
b.text("No", "ไม่ได้!", 0.5, 0.79, 0.105, C_PINK, ts(15, 57.0), CHALK, write=True)
b.text("Sub", "ข้อดี-ข้อเสียต่างกัน » ใช้แทนกันไม่ได้", 0.5, 0.69, 0.052, C_WHITE, ts(16, 2.6), CHALK, write=True)
b.hline("Rule", 0.06, 0.94, 0.625, ts(16, 9.6), C_WHITE)
b.vline("Div", 0.5, 0.24, 0.6, ts(16, 9.6))
b.text("LH", "เล่นจริง", 0.27, 0.545, 0.07, C_YELLOW, ts(16, 12.2), CHALK, write=True)
b.text("L1", "ทีม A vs ทีม B", 0.27, 0.45, 0.054, C_WHITE, ts(16, 13.2), CHALK, write=True)
b.text("L2", "สปีดจูนมาเท่ากันไหม?", 0.27, 0.36, 0.054, C_WHITE, ts(16, 15.0), CHALK, write=True)
b.text("L3", "Relic ดีเท่ากันไหม?", 0.27, 0.27, 0.054, C_WHITE, ts(16, 17.4), CHALK, write=True)
b.text("L4", "» อ้างอิงผลให้คนอื่น 100% ไม่ได้", 0.27, 0.15, 0.052, C_PINK, ts(16, 24.6), CHALK, write=True)
b.text("RH", "การคำนวณ", 0.75, 0.545, 0.07, C_YELLOW, ts(16, 31.2), CHALK, write=True)
b.text("R1", "แลก: ความสมจริงลดลง", 0.75, 0.45, 0.054, C_PINK, ts(16, 34.0), CHALK, write=True)
b.text("R2", "RNG » ทำเป็นค่าคงที่", 0.75, 0.36, 0.054, C_WHITE, ts(16, 39.8), CHALK, write=True)
b.text("R3", "รันซ้ำ ได้ผลตรงกันทุกครั้ง", 0.75, 0.27, 0.054, C_BLUE, ts(16, 43.8), CHALK, write=True)
pages.append(b.out)

# ---- page 3: why Silver Wolf took 1 cycle
b = Chain("P4_B3")
b.text("Title", "ทำไม Silver Wolf ได้ 1 Cycle?", 0.5, 0.88, 0.075, C_YELLOW, ts(16, 48.6), CHALK, write=True)
b.text("Sub", "(ทีมอื่นได้ 0 Cycle)", 0.5, 0.79, 0.046, C_WHITE, ts(16, 50.6), CHALK, write=True)
b.text("Over", "คลิปนั้น Overkill อาจจะหนักกว่าทีมอื่น", 0.5, 0.705, 0.058, C_PINK, ts(16, 55.0), CHALK, write=True)
# chart: distance from the 0-cycle line (0.004 per ATV)
LINE_X = 0.62
b.vline("Zero", LINE_X, 0.36, 0.60, ts(16, 58.6), C_YELLOW)
b.text("ZeroT", "เส้น 0 Cycle", LINE_X, 0.635, 0.042, C_YELLOW, ts(16, 58.6), CHALK, write=True)
b.rect("SwBar", (0.12 + LINE_X + 0.12) / 2, 0.53, LINE_X + 0.12 - 0.12, 0.07, C_PINK, ts(17, 0.0),
       radius=0.2, grow=50, alpha=0.9)
b.text("SwN", "Silver Wolf", 0.25, 0.54, 0.05, C_DARK, ts(17, 0.4), CHALK)
b.text("SwV", "เกิน ~30 ATV", 0.865, 0.54, 0.05, C_PINK, ts(17, 1.4), CHALK, write=True)
b.rect("YgBar", (0.12 + LINE_X - 0.04) / 2, 0.42, LINE_X - 0.04 - 0.12, 0.07, C_BLUE, ts(17, 2.6),
       radius=0.2, grow=45, alpha=0.9)
b.text("YgN", "Yao Guang", 0.25, 0.43, 0.05, C_DARK, ts(17, 3.0), CHALK)
b.text("YgV", "ขาดอีก ~10 ATV", 0.78, 0.43, 0.05, C_BLUE, ts(17, 3.8), CHALK, write=True)
b.text("End1", "จูนสปีดดีๆ » 0 Cycle ได้ทั้ง 3 ทีม", 0.28, 0.27, 0.052, C_YELLOW, ts(17, 7.4), CHALK, write=True)
b.text("End2", "ทีมสเตตัสดี ดาเมจพอจบอยู่แล้ว", 0.28, 0.18, 0.044, C_WHITE, ts(17, 12.0), CHALK, write=True)
pages.append(b.out)

# ---- board image
add("P4_Board", "Loader", [inp("Loop", 1), inp("HoldLastFrame", 20000), inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }')])
p = clamp(f"(time-{F(BOARD_IN)})/{SLIDE}")
board_x = f"0.5+(1-{p}*{p}*(3-2*{p}))*1.02"
# motion blur on the slide (added live 2026-10-24 as P4_BoardMoBlur between P4_Board and P4_BoardOver)
board_blur = f"2*1.02*6*{p}*(1-{p})/{SLIDE}"

# ================================================================ macro edits (as gen_popup_clip2.py)
comp = open(sys.argv[1], encoding="utf-8").read()
macro = open(sys.argv[2], encoding="utf-8").read()


def block(text_, header):
    a = text_.index(header)
    depth = 0
    for j in range(text_.index("{", a), len(text_)):
        if text_[j] == "{":
            depth += 1
        elif text_[j] == "}":
            depth -= 1
            if depth == 0:
                return a, j + 1
    raise ValueError(header)


ga, gb = block(macro, "PopupTextBoxWithTitle1 = GroupOperator {")
g = macro[ga:gb]


def sub1(old, new):
    global g
    assert g.count(old) == 1, ("not unique", old[:70], g.count(old))
    g = g.replace(old, new)


open_p = clamp(f"(time-{F(OPEN)})/40")
close_p = clamp(f"(time-{F(CLOSE)})/40")
dips = "*".join(clamp(f"abs(time-{F(s)})/{BLEND}") for s in SWAPS)
content_in = clamp(f"(time-{F(OPEN) + 40})/{BLEND}")
content_out = clamp(f"({F(CLOSE)}-time)/{BLEND}")
title_expr = "".join(f'time < {F(s)} and \\"{t}\\" or ' for s, t in zip(SWAPS, TITLES)) + f'\\"{TITLES[-1]}\\"'

sub1("Visible = Input { Value = 1, },\n\t\t\t\t\t\t\t\tMaxW = Input { Value = 0.7, },",
     f'Visible = Input {{ Value = 0, Expression = "{open_p}-{close_p}", }},\n\t\t\t\t\t\t\t\tMaxW = Input {{ Value = 0.56, }},')
sub1("MaxH = Input { Value = 0.6, },", "MaxH = Input { Value = 0.52, },")
# box sits a little higher, clear of the character at the bottom of the frame
_m = g.index("Main = GroupOperator {")
_i = g.index("Inputs = ordered() {", _m) + len("Inputs = ordered() {")
g = g[:_i] + "\n\t\t\t\t\t\tYaxis = Input { Value = 0.54, }," + g[_i:]
# box fill at 90% with the gold border still 100% (BoxRing, see Instructor/PopupTextBoxWithTitle.md)
_m = g.index("Merge1_1 = Merge {")
_i = g.index("Inputs = {", _m) + len("Inputs = {")
g = g[:_i] + "\n\t\t\t\t\t\t\t\t\t\tBlend = Input { Value = 0.9, }," + g[_i:]
_s = g.index('SourceOp = "Shadow1_1"', _m)
g = g[:_s] + 'SourceOp = "BoxRing"' + g[_s + len('SourceOp = "Shadow1_1"'):]
sub1('Blend = Input { Expression = "Main_CC.Visible < 0.65 and 0 or Main_CC.Visible < 1 and (Main_CC.Visible - 0.65) / 0.35 or 1", }',
     f'Foreground = Input {{ SourceOp = "{POP_CONTENT}", Source = "Output", }},\n'
     f'\t\t\t\t\t\t\t\tBlend = Input {{ Expression = "{content_in}*{content_out}*{dips}", }}')
sub1('Blend = Input { Expression = "Title_CC.Visible < 0.3 and 0 or Title_CC.Visible < 0.65 and (Title_CC.Visible - 0.3) / 0.35 or 1", }',
     'Blend = Input { Expression = "(Title_CC.Visible < 0.3 and 0 or Title_CC.Visible < 0.65 and '
     f'(Title_CC.Visible - 0.3) / 0.35 or 1)*{content_out}*{dips}", }}')
sub1('StyledText = Input { Value = "Title", },\n\t\t\t\t\t\tFont = Input { Value = "Sukhumvit Set", },',
     f'StyledText = Input {{ Value = "{TITLES[0]}", Expression = "{title_expr}", }},\n'
     f'\t\t\t\t\t\tFont = Input {{ Value = "{FONT}", }},\n\t\t\t\t\t\tSize = Input {{ Value = 0.042, }},')
sub1("MaxW = Input { Value = 0.268, },", "MaxW = Input { Value = 0.38, },")


# ================================================================ assemble
def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    s = f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
    if ttype == "Loader":
        s += ("\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = \"Clip1\",\n"
              f"\t\t\t\t\tFilename = \"{BOARD_PNG.replace(chr(92), chr(92) * 2)}\",\n"
              "\t\t\t\t\tFormatID = \"PNGFormat\",\n\t\t\t\t\tStartFrame = -1,\n\t\t\t\t\tLengthSetManually = true,\n"
              "\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n"
              "\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n"
              "\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = 0\n\t\t\t\t}\n\t\t\t},\n")
    return s + f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n"


main = []
# ring of gold border + outer shadow only (fill cut out), feeds the popup's Merge1_1
main.append(("BoxRing", "Merge", [
    inp("Background", src="PipeRouter1_1"), inp("Foreground", src="Shadow1_1"),
    inp("Operator", 'FuID { "Held Out" }'), inp("PerformDepthMerge", 0)], 220, 50))
# popup over the clip, only while the popup is up
main.append(("P4_PopOver", "Merge", [
    inp("Background", src="MediaIn1"), inp("Foreground", src="Merge5"), inp("PerformDepthMerge", 0),
    inp("Blend", 0, f"(time >= {F(OPEN) - 2} and time <= {F(CLOSE) + 42} and 1 or 0)")], 330, 50))
# board slides in from the right and stays
main.append(("P4_BoardMoBlur", "DirectionalBlur", [
    inp("Input", src="P4_Board"), inp("Type", 0), inp("Angle", 0), inp("Length", 0, board_blur),
    inp("Blend", 0, f"(time > {F(BOARD_IN)} and time < {F(BOARD_IN) + SLIDE}) and 1 or 0")], 440, 0))
main.append(("P4_BoardOver", "Merge", [
    inp("Background", src="P4_PopOver"), inp("Foreground", src="P4_BoardMoBlur"), inp("PerformDepthMerge", 0),
    inp("Size", BOARD_SCALE * 1.001), inp("Center", "{ 1.52, 0.5 }", f"Point({board_x}, 0.5)"),
    inp("Blend", 0, f"(time >= {F(BOARD_IN)} and 1 or 0)")], 440, 50))
last = "P4_BoardOver"
starts = [F(t) for t in PAGES] + [END]
for k, page_out in enumerate(pages):
    a, z = starts[k], starts[k + 1]
    fade = f"{clamp(f'(time-{a})/15')}*{clamp(f'({z}-time)/30')}"
    name = f"P4_Page{k + 1}"
    main.append((name, "Merge", [inp("Background", src=last), inp("Foreground", src=page_out),
                                 inp("PerformDepthMerge", 0), inp("Blend", 0, fade)], 550 + 110 * k, 50))
    last = name

extra = "".join(tool_text(*t) for t in tools)
extra += "\t\t" + g.replace("PopupTextBoxWithTitle1 = GroupOperator", "PTB_Clip4 = GroupOperator", 1) + ",\n"
extra += "".join(tool_text(*t) for t in main)
comp = comp.replace('SourceOp = "MediaIn1",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},',
                    f'SourceOp = "{last}",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}}\n\t\t\t}},', 1)
assert f'SourceOp = "{last}"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + extra + comp[i:]
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools) + len(main), "pages", pages)
for lbl, t in [("open", OPEN), ("swap", SWAPS[0]), ("close", CLOSE), ("board", BOARD_IN)] + \
        [(f"page{k + 1}", t) for k, t in enumerate(PAGES)]:
    print(lbl, "comp", F(t), "timeline", 266669 + F(t))
