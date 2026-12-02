"""Popup Text Box With Title for "Elation 101" (V2 Adjustment Clip, 1:56 - 3:42), as a pasteable .setting.

Three states in one popup (same rules as gen_popup_clip2.py, see resolve-basic PopupTextBoxWithTitle.md):
  1. ลำดับการออกสกิลปิติสุข     2. ความถี่ของช่วงเวลา Aha     3. เมื่อช่วงเวลา Aha จบ
The info box fill (Color_1) is shown at 90 % (user 2026-10-29) with the BoxRing trick, so the gold
border, the title box and the content stay at 100 %.
Times are seconds of the YouTube upload (= timeline seconds from 01:00:00:00); the 2nd V2 piece starts
at timeline frame 223035 and its comp counts from 0 there, so comp frame = round(60 t) - 7035.

usage: python -I gen_popup_elation.py <macro .setting> <out.setting>
then paste into the V2 comp and wire PU_Over.Background <- last chain merge, MediaOut1 <- PU_Over.
"""
import sys

FPS, CLIP0 = 60, 223035 - 216000   # 2nd V2 piece; its comp time 0 is its own first frame
FONT = "Open Sans Sukhumvit"
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
NODE = (0.105882352941176, 0.2, 0.384313725490196)
FILL_BLEND = 0.9


def F(t):
    return int(round(t * FPS)) - CLIP0


OPEN, CLOSE = 117.3, 221.5     # the user cut V2 at 1:57.25 (frame 223035); the popup lives in the 2nd piece
SWAPS = [OPEN + 40 / FPS, 155.0, 196.5]
DIP_SWAPS = SWAPS[1:]
TITLES = ["ลำดับการออกสกิลปิติสุข", "ความถี่ของช่วงเวลา Aha", "เมื่อช่วงเวลา Aha จบ"]
BLEND, REVEAL = 30, 15
DY = -0.03        # content sits lower in the box (user 2026-10-29: too close to the top)
MAX_H = 0.66      # taller box to make room


def clamp(e):
    return f"min(max({e},0),1)"


VISIBLE = f"{clamp(f'(time-{F(OPEN)})/40')}-{clamp(f'(time-{F(CLOSE)})/40')}"
dips = "*".join(clamp(f"abs(time-{F(s)})/{BLEND}") for s in DIP_SWAPS)
content_out = clamp(f"({F(CLOSE)}-time)/{BLEND}")
CONTENT_BLEND = f"{clamp(f'(time-{F(OPEN) + 40})/{BLEND}')}*{content_out}*{dips}"
TITLE_BLEND = ("(Title_CC.Visible < 0.3 and 0 or Title_CC.Visible < 0.65 and "
               "(Title_CC.Visible - 0.3) / 0.35 or 1)*" + content_out + "*" + dips)
TITLE_VISIBLE = f"{clamp(f'(time-{F(OPEN) + 20})/40')}-{clamp(f'(time-{F(CLOSE) - 40})/40')}"
title_expr = "".join(f'time < {F(s)} and \\"{t}\\" or ' for s, t in zip(SWAPS[1:], TITLES)) + f'\\"{TITLES[-1]}\\"'
bounds = [-10**6] + [F(s) for s in SWAPS[1:]] + [10**6]


def gate(state):
    return f"(time >= {bounds[state - 1]} and time < {bounds[state]} and 1 or 0)"


tools, chain = [], ["PU_Canvas"]


def inp(name, value=None, expr=None, src=None, out="Output"):
    if src:
        return f'{name} = Input {{ SourceOp = "{src}", Source = "{out}", }},'
    parts = ([f"Value = {value},"] if value is not None else []) + ([f'Expression = "{expr}",'] if expr else [])
    return f"{name} = Input {{ {' '.join(parts)} }},"


FRAME = [inp("Width", 1920), inp("Height", 1080), inp("UseFrameFormatSettings", 1)]


def add(name, ttype, inputs):
    tools.append((name, ttype, inputs, (len(tools) % 6) * 110 - 900, 200 + (len(tools) // 6) * 40))


def merge_in(src, state, t):
    m = f"{src}_M"
    add(m, "Merge", [inp("Background", src=chain[-1]), inp("Foreground", src=src),
                     inp("Blend", 0, gate(state) + "*" + clamp(f"(time-{F(t)})/{REVEAL}")),
                     inp("PerformDepthMerge", 0)])
    chain.append(m)


def text(name, s, x, y, size, color=WHITE, state=1, at=0.0):
    s = s.replace("\n", "\\n")
    add(name, "TextPlus", FRAME + [inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'),
                                   inp("Size", size), inp("Center", f"{{ {x}, {y + DY} }}"),
                                   inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2])])
    merge_in(name, state, at)


def rect(name, x, y, w, h, color, state, at, radius=0.0):
    add(name + "Mask", "RectangleMask", [inp("Center", f"{{ {x}, {y + DY} }}"), inp("Width", w), inp("Height", h),
                                         inp("CornerRadius", radius)])
    add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask"),
                                     inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]),
                                     inp("TopLeftBlue", color[2])])
    merge_in(name, state, at)


def node(name, label, x, y, w, h, state, at, size=0.03, color=WHITE):
    rect(name + "Edge", x, y, w + 0.004, h + 0.007, GOLD, state, at, 0.12)
    rect(name + "Fill", x, y, w, h, NODE, state, at, 0.12)
    text(name + "Txt", label, x, y, size, color, state, at)


add("PU_Canvas", "Background", FRAME + [inp("TopLeftAlpha", 0)])

# state 1: skill order
text("PU_S1L1", "ออกเรียงตามหมายเลขประจำตัว จากน้อย » มาก", 0.5, 0.665, 0.036, WHITE, 1, 117.7)
node("PU_S1A", "Pearl\n104", 0.39, 0.535, 0.15, 0.11, 1, 120.5, 0.034)
text("PU_S1Ar", "»", 0.5, 0.54, 0.05, GOLD, 1, 122.0)
node("PU_S1B", "Yao Guang\n116", 0.61, 0.535, 0.15, 0.11, 1, 122.0, 0.034)
text("PU_S1L2", "เลขมากกว่า Pearl » ได้บัฟสกิลปิติสุขของ Pearl", 0.5, 0.415, 0.032, WHITE, 1, 134.6)
text("PU_S1L3", "เลขน้อยกว่า Pearl » ไม่ได้บัฟนั้น", 0.5, 0.35, 0.032, WHITE, 1, 138.6)
text("PU_S1Foot", "ยิ่งจุดขำขันเยอะ สกิลปิติสุขยิ่งแรง", 0.5, 0.265, 0.038, ORANGE, 1, 145.4)

# state 2: how often the Aha Instant comes
text("PU_S2L1", "ขึ้นกับสปีดตัวละครปิติสุขในทีม (เรียลไทม์)", 0.5, 0.67, 0.034, WHITE, 2, 156.0)
text("PU_S2L2", "Aha สปีดตั้งต้น 80 + สปีดจากทีม", 0.5, 0.6, 0.036, GOLD, 2, 160.0)
for k, (lbl, at) in enumerate([("อันดับ 1\n+20%", 169.5), ("อันดับ 2\n+10%", 172.3),
                               ("อันดับ 3\n+5%", 174.3), ("อันดับ 4\n+2.5%", 175.6)]):
    node(f"PU_S2R{k}", lbl, 0.27 + k * 0.153, 0.49, 0.13, 0.1, 2, at, 0.03)
text("PU_S2Cap", "% ของสปีดตัวเอง เรียงจากตัวที่เร็วที่สุด", 0.5, 0.4, 0.028, WHITE, 2, 169.5)
text("PU_S2L3", "ได้บัฟสปีดระหว่างไฟต์ » Aha เร็วขึ้นทันที", 0.5, 0.335, 0.032, WHITE, 2, 179.6)
text("PU_S2Foot", "Aha สปีด 160 ต้องให้ทุกตัวสปีด ~213 » ไม่ต้องซีเรียส", 0.5, 0.265, 0.032, ORANGE, 2, 185.0)

# state 3: when the Aha Instant ends
node("PU_S3A", "ตัวละครปิติสุข\nที่เข้าร่วม", 0.33, 0.6, 0.2, 0.12, 3, 199.9, 0.032)
text("PU_S3Ar", "»", 0.475, 0.605, 0.05, GOLD, 3, 201.0)
node("PU_S3B", "ได้บัฟ เจ๋งแจ๋ว\n(Certified Banger)", 0.64, 0.6, 0.26, 0.12, 3, 201.0, 0.032, GOLD)
text("PU_S3L1", "จำนวน = จุดขำขันที่ใช้ไปในช่วงเวลา Aha", 0.5, 0.475, 0.032, WHITE, 3, 202.0)
text("PU_S3L2", "อยู่เป็นเทิร์น · แต่ละแต้มนับเทิร์นแยกกัน", 0.5, 0.41, 0.03, WHITE, 3, 206.3)
text("PU_S3L3", "จุดขำขันรีเซ็ต » 1 แต้ม ต่อตัวละครปิติสุข 1 ตัว", 0.5, 0.335, 0.034, GOLD, 3, 210.8)
text("PU_S3Foot", "เริ่มไฟต์ก็ได้จุดขำขันตั้งต้นเท่านี้เช่นกัน", 0.5, 0.265, 0.03, ORANGE, 3, 215.3)

CONTENT_OUT = chain[-1]

# ---------------------------------------------------------------- macro edits
macro = open(sys.argv[1], encoding="utf-8").read()


def block(t, header):
    a = t.index(header)
    depth = 0
    for j in range(t.index("{", a), len(t)):
        depth += {"{": 1, "}": -1}.get(t[j], 0)
        if depth == 0:
            return a, j + 1
    raise ValueError(header)


ga, gb = block(macro, "PopupTextBoxWithTitle1 = GroupOperator {")
g = macro[ga:gb]


def sub1(old, new):
    global g
    assert g.count(old) == 1, ("not unique", old[:70], g.count(old))
    g = g.replace(old, new)


sub1("Visible = Input { Value = 1, },\n\t\t\t\t\t\t\t\tMaxW = Input { Value = 0.7, },",
     f'Visible = Input {{ Value = 0, Expression = "{VISIBLE}", }},\n\t\t\t\t\t\t\t\tMaxW = Input {{ Value = 0.7, }},')
sub1('Blend = Input { Expression = "Main_CC.Visible < 0.65 and 0 or Main_CC.Visible < 1 and (Main_CC.Visible - 0.65) / 0.35 or 1", }',
     f'Foreground = Input {{ SourceOp = "{CONTENT_OUT}", Source = "Output", }},\n'
     f'\t\t\t\t\t\t\t\tBlend = Input {{ Expression = "{CONTENT_BLEND}", }}')
sub1('Blend = Input { Expression = "Title_CC.Visible < 0.3 and 0 or Title_CC.Visible < 0.65 and (Title_CC.Visible - 0.3) / 0.35 or 1", }',
     f'Blend = Input {{ Expression = "{TITLE_BLEND}", }}')
sub1('StyledText = Input { Value = "Title", },\n\t\t\t\t\t\tFont = Input { Value = "Sukhumvit Set", },',
     f'StyledText = Input {{ Value = "{TITLES[0]}", Expression = "{title_expr}", }},\n'
     f'\t\t\t\t\t\tFont = Input {{ Value = "{FONT}", }},\n\t\t\t\t\t\tSize = Input {{ Value = 0.042, }},')
sub1("MaxW = Input { Value = 0.268, },", "MaxW = Input { Value = 0.38, },")
sub1("MaxH = Input { Value = 0.6, },", f"MaxH = Input {{ Value = {MAX_H}, }},")
# info box fill at 90 %: BoxRing = border ring + outer shadow only; the fill goes over it at FILL_BLEND
sub1("\t\t\t\t\t\t\t\tMerge1_1 = Merge {\n\t\t\t\t\t\t\t\t\tCtrlWShown = false,\n\t\t\t\t\t\t\t\t\tInputs = {\n"
     "\t\t\t\t\t\t\t\t\t\tBackground = Input {\n\t\t\t\t\t\t\t\t\t\t\tSourceOp = \"Shadow1_1\",",
     "\t\t\t\t\t\t\t\tBoxRing = Merge {\n\t\t\t\t\t\t\t\t\tInputs = {\n"
     "\t\t\t\t\t\t\t\t\t\tBackground = Input { SourceOp = \"PipeRouter1_1\", Source = \"Output\", },\n"
     "\t\t\t\t\t\t\t\t\t\tForeground = Input { SourceOp = \"Shadow1_1\", Source = \"Output\", },\n"
     "\t\t\t\t\t\t\t\t\t\tOperator = Input { Value = FuID { \"Held Out\" }, },\n"
     "\t\t\t\t\t\t\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t\t\t\t\t\t\t},\n"
     "\t\t\t\t\t\t\t\t\tViewInfo = OperatorInfo { Pos = { 0, 115.087 } },\n\t\t\t\t\t\t\t\t},\n"
     "\t\t\t\t\t\t\t\tMerge1_1 = Merge {\n\t\t\t\t\t\t\t\t\tCtrlWShown = false,\n\t\t\t\t\t\t\t\t\tInputs = {\n"
     f"\t\t\t\t\t\t\t\t\t\tBlend = Input {{ Value = {FILL_BLEND}, }},\n"
     "\t\t\t\t\t\t\t\t\t\tBackground = Input {\n\t\t\t\t\t\t\t\t\t\t\tSourceOp = \"BoxRing\",")
g = g.replace("PopupTextBoxWithTitle1 = GroupOperator", "PTB_Elation = GroupOperator", 1)

# ---- node layout (resolve-basic §1): the content is one component - PU_Canvas on top, its merges
# stacked down one column, each layer coming in from the left on its merge's row (mask, source,
# merge). Its last merge feeds the popup group on the same row to the right; the group drops
# straight down into PU_Over on the main line (MediaIn1 -> PU_Over -> MediaOut1, placed after paste).
COL, ROW = 110, 33
pos = {"PU_Canvas": (0, 0)}
for k, m in enumerate(chain[1:], 1):
    src = m[:-2]
    pos[m] = (0, k * ROW)
    pos[src] = (-COL, k * ROW)
    pos[src + "Mask"] = (-2 * COL, k * ROW)
names = {t[0] for t in tools}
assert names <= set(pos), names - set(pos)
tools = [(n, t, i, *pos[n]) for n, t, i, *_ in tools]
LAST_Y = (len(chain) - 1) * ROW
GROUP_POS = (2 * COL, LAST_Y)
OVER_POS = (2 * COL, LAST_Y + 3 * ROW)
sub1("\t\t\tViewInfo = GroupInfo { Pos = { 0, 0 } },", f"\t\t\tViewInfo = GroupInfo {{ Pos = {{ {GROUP_POS[0]}, {GROUP_POS[1]} }} }},")


def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


out = "{\n\tTools = ordered() {\n" + "".join(tool_text(*t) for t in tools) + "\t\t" + g + ",\n"
out += tool_text("PU_Over", "Merge", [inp("Foreground", src="Merge5"), inp("PerformDepthMerge", 0),
                                      inp("Blend", 0, f"(time >= {F(OPEN)} and time <= {F(CLOSE) + 42}) and 1 or 0")],
                 *OVER_POS)
out += "\t},\n\tActiveTool = \"PU_Over\"\n}\n"
assert out.count("{") == out.count("}")
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(out)
print("tools", len(tools), "content out", CONTENT_OUT, "open", F(OPEN), "close", F(CLOSE), "swaps", [F(s) for s in SWAPS])
