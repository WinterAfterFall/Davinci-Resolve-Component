"""Popup Text Box With Title for the "Elation debt" (หนี้ปิติสุข) part of the Aha guide clip 3,
V3 Adjustment Clip 01:07:28:32 - 01:08:36:23 (timeline frame 242912), built as a whole comp to import.

Copied from gen_popup_elation.py (same macro edits, BoxRing trick: only the navy fill is at FILL_BLEND,
the gold border, title box and content stay 100 %). Times are SRT seconds (timeline seconds from
01:00:00:00); comp frame = round(60 t) - 26912.

usage: python -I gen_popup_aha_debt.py <macro .setting> <empty comp exported from the V3 clip> <out.comp>
"""
import sys

FPS, CLIP0 = 60, 242912 - 216000
FONT = "Open Sans Sukhumvit"
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
NODE = (0.105882352941176, 0.2, 0.384313725490196)
FILL_BLEND = 0.9


def F(t):
    return int(round(t * FPS)) - CLIP0


OPEN, CLOSE = 453.6, 513.0
SWAPS = [OPEN + 40 / FPS, 478.0]
DIP_SWAPS = SWAPS[1:]
TITLES = ["หนี้ปิติสุข คืออะไร?", "หนี้ปิติสุข มีประโยชน์ยังไง?"]
BLEND, REVEAL = 30, 15
DY = -0.06        # content sits lower in the box (debt popup: bottom looked empty at -0.03)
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

# state 1: what it is + 1,000 HP example
text("PU_S1L1", "กลไกใหม่ » คอยลด Max HP ของมอน", 0.5, 0.665, 0.038, GOLD, 1, 457.5)
text("PU_S1L2", "ทุกครั้งที่ตี 25% ของดาเมจ » กลายเป็นหนี้ติดตัวมอน", 0.5, 0.595, 0.032, WHITE, 1, 462.0)
BX0, BW, BY, DEBT = 0.33, 0.42, 0.47, 0.03
text("PU_S1HP", "มอน HP\n1,000", 0.25, BY, 0.032, WHITE, 1, 468.6)
rect("PU_S1Bar", BX0 + BW / 2, BY, BW, 0.06, (0.12, 0.58, 1.0), 1, 468.6, 0.3)
text("PU_S1Hit", "ตี 100", BX0 + BW / 2 - 0.02, BY, 0.03, WHITE, 1, 469.5)
rect("PU_S1Debt", BX0 + BW - DEBT / 2, BY, DEBT, 0.06, (1.0, 0.45, 0.45), 1, 470.8, 0.15)
text("PU_S1DebtT", "หนี้ 25", BX0 + BW - DEBT / 2, BY + 0.065, 0.03, (1.0, 0.45, 0.45), 1, 470.8)
text("PU_S1Foot", "ฟื้นเลือดได้ไม่เกิน 1,000 - 25 = 975", 0.5, 0.33, 0.04, ORANGE, 1, 473.4)

# state 2: why it matters
node("PU_S2A", "มอนที่ฮีลตัวเอง\nฮีลกลับไปเต็มไม่ได้", 0.33, 0.6, 0.29, 0.13, 2, 481.0, 0.03)
node("PU_S2B", "มอนหลายเฟส\nหนี้ติดข้ามเฟส (สูงสุด 10%)", 0.67, 0.6, 0.31, 0.13, 2, 487.9, 0.03)
text("PU_S2L1", "ยกเว้น โหมดปนเปื้อน / ออร่าสีม่วง", 0.5, 0.465, 0.034, GOLD, 2, 498.0)
text("PU_S2L2", "» หนี้ติดข้ามเฟสเต็มจำนวน ไม่ติดแคป 10%", 0.5, 0.405, 0.03, WHITE, 2, 500.3)
text("PU_S2Foot", "E6: มอนมีหนี้อย่างน้อย 20% ของ HP ตั้งแต่เริ่ม", 0.5, 0.31, 0.036, ORANGE, 2, 504.7)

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
g = g.replace("PopupTextBoxWithTitle1 = GroupOperator", "PTB_Debt = GroupOperator", 1)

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


body = "".join(tool_text(*t) for t in tools) + "\t\t" + g + ",\n"
body += tool_text("PU_Over", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="Merge5"),
                                       inp("PerformDepthMerge", 0),
                                       inp("Blend", 0, f"(time >= {F(OPEN)} and time <= {F(CLOSE) + 42}) and 1 or 0")],
                  *OVER_POS)
comp = open(sys.argv[2], encoding="utf-8").read()
m = comp.index("\t\tMediaOut1 = Saver {")
seg_end = comp.index("\n\t\t}", m)
seg = comp[m:seg_end]
assert seg.count('SourceOp = "MediaIn1"') == 1, "MediaOut1 input"
comp = comp[:m] + seg.replace('SourceOp = "MediaIn1"', 'SourceOp = "PU_Over"') + comp[seg_end:]
i = comp.index("\tTools = {\n") + len("\tTools = {\n")
out = comp[:i] + body + comp[i:]
assert out.count("{") == out.count("}")
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write(out)
print("tools", len(tools), "content out", CONTENT_OUT, "open", F(OPEN), "close", F(CLOSE), "swaps", [F(s) for s in SWAPS])
