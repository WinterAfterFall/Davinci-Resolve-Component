"""Build the Fusion comp for the clip-2 explainer popups (Pearl Ult guide, V2 Adjustment Clip).

Uses the user's "Popup Text Box With Title" macro unchanged except for:
  - Main_CC.Visible  : open at OPEN, close at CLOSE (linear 40 f, like the macro's own spline)
  - Merge2_1.Blend   : content blend - fades the inner content 30 f out / 30 f in around every
                       state change (user rule, see Instructor/PopupTextBoxWithTitle.md)
  - Merge2.Blend     : title text blend, same dips
  - TextTitle        : title text switches by time, font Open Sans Sukhumvit
  - Title_CC.MaxW / TextTitle.Size : wider title box, smaller title text for Thai titles
Content is a stack of Text+ / box layers (prefix P2_) plugged into the macro's Insert.
Every time is in TIMELINE seconds (taken from the DownSub SRT, which matches 2.mp4 to ~0.5 s).

usage: python gen_popup_clip2.py <empty comp exported from the clip> <macro .setting> <out.comp>
"""
import math
import re
import sys

CLIP_START = 68.35          # V2 Adjustment Clip starts at timeline frame 220101 = 1:08.35
FPS = 60
FONT = "Open Sans Sukhumvit"
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)   # deeper orange for highlighted text lines (user, 2026-10-23)
NODE = (0.105882352941176, 0.2, 0.384313725490196)   # lighter navy for flow-chart nodes


def F(t):
    return int(round((t - CLIP_START) * FPS))


# state 0 ("พื้นฐานทีม") was dropped (user, 2026-10-22: narrated only). The box now opens so the
# content starts fading in exactly at SWAPS[0], straight into state 1; state numbers are kept.
# the box closes at the last swap (user, 2026-10-23): the Yao Guang part is presented with a
# half-screen dim instead, so the Adjustment Clip can be cut right after the close.
OPEN, CLOSE = 77.9 - 40 / FPS, 155.6
# state change points (content + title swap while blend = 0)
SWAPS = [77.9, 95.6, 116.6, 138.6, 155.6]
DIP_SWAPS = SWAPS[1:-1]     # no dip at SWAPS[0] (nothing before it) or at SWAPS[-1] (= CLOSE)
TITLES = ["อัลติ Pearl ให้อะไร", "อัลติ Pearl ให้อะไร", "วงจรพลังงาน Pearl", "เข้าใจผิดบ่อย",
          "SW vs Yao Guang", "Yao Guang"]
BLEND = 30                  # frames out + frames in around each swap
REVEAL = 15                 # fade-in of single elements inside a state

# ---------------------------------------------------------------- expressions
def clamp(e):
    return f"min(max({e},0),1)"


open_p = clamp(f"(time-{F(OPEN)})/40")
close_p = clamp(f"(time-{F(CLOSE)})/40")
VISIBLE = f"{open_p}-{close_p}"
dips = "*".join(clamp(f"abs(time-{F(s)})/{BLEND}") for s in DIP_SWAPS)
content_in = clamp(f"(time-{F(OPEN) + 40})/{BLEND}")          # after the box is open
content_out = clamp(f"({F(CLOSE)}-time)/{BLEND}")            # gone before the box closes
CONTENT_BLEND = f"{content_in}*{content_out}*{dips}"
TITLE_BLEND = ("(Title_CC.Visible < 0.3 and 0 or Title_CC.Visible < 0.65 and "
               "(Title_CC.Visible - 0.3) / 0.35 or 1)*" + content_out + "*" + dips)
title_expr = ""
for s, t in zip(SWAPS, TITLES):
    title_expr += f'time < {F(s)} and \\"{t}\\" or '
title_expr += f'\\"{TITLES[-1]}\\"'

bounds = [-10**6] + [F(s) for s in SWAPS] + [10**6]


def gate(state):
    a, b = bounds[state], bounds[state + 1]
    return f"(time >= {a} and time < {b} and 1 or 0)"


# ---------------------------------------------------------------- content tools
tools = []
chain = ["P2_Canvas"]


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


def merge_in(src, state, reveal_t):
    """Merge src over the running chain; visible only in `state`, fading in from reveal_t."""
    m = f"{src}_M"
    blend = gate(state) + "*" + clamp(f"(time-{F(reveal_t)})/{REVEAL}")
    add(m, "Merge", [inp("Background", src=chain[-1]), inp("Foreground", src=src),
                     inp("Blend", 0, blend), inp("PerformDepthMerge", 0)])
    chain.append(m)


def text(name, s, x, y, size, color=WHITE, state=0, at=0.0, style="Bold"):
    s = s.replace("\n", "\\n")
    add(name, "TextPlus", FRAME + [
        inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", f'"{style}"'),
        inp("Size", size), inp("Center", f"{{ {x}, {y} }}"),
        inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2]),
    ])
    merge_in(name, state, at)


def rect(name, x, y, w, h, color, state, at, radius=0.0):
    add(name + "Mask", "RectangleMask", MASK + [
        inp("Center", f"{{ {x}, {y} }}"), inp("Width", w), inp("Height", h), inp("CornerRadius", radius)])
    add(name, "Background", FRAME + [
        inp("EffectMask", src=name + "Mask", out="Mask"),
        inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
    merge_in(name, state, at)


def node(name, label, x, y, w, h, state, at, size=0.03):
    rect(name + "Edge", x, y, w + 0.004, h + 0.007, GOLD, state, at, 0.12)
    rect(name + "Fill", x, y, w, h, NODE, state, at, 0.12)
    text(name + "Txt", label, x, y, size, WHITE, state, at)


def hline(name, x0, x1, y, state, at, color=GOLD):
    rect(name, (x0 + x1) / 2, y, x1 - x0, 0.006, color, state, at)


def vline(name, x, y0, y1, state, at, color=GOLD):
    rect(name, x, (y0 + y1) / 2, 0.0035, y1 - y0, color, state, at)


add("P2_Canvas", "Background", FRAME + [inp("TopLeftAlpha", 0)])

# state 1: flow chart - what Pearl's ult gives
node("P2_FA", "Pearl\nกดอัลติ", 0.254, 0.49, 0.15, 0.17, 1, 77.9, 0.034)
hline("P2_FL1", 0.329, 0.384, 0.49, 1, 79.8)
vline("P2_FL2", 0.384, 0.36, 0.62, 1, 79.8)
hline("P2_FL3", 0.384, 0.439, 0.62, 1, 79.8)
text("P2_FAr1", "»", 0.446, 0.625, 0.04, GOLD, 1, 79.8)
node("P2_FB", "แต้มเจ๋งแจ๋ว + จุดขำขัน\n(ชั่วคราว)", 0.609, 0.62, 0.30, 0.14, 1, 79.8)
hline("P2_FL4", 0.384, 0.439, 0.36, 1, 84.5)
text("P2_FAr2", "»", 0.446, 0.365, 0.04, GOLD, 1, 84.5)
node("P2_FC", "ทีมปิติสุขล้วน", 0.539, 0.36, 0.17, 0.10, 1, 84.5)
hline("P2_FL5", 0.624, 0.649, 0.36, 1, 86.6)
text("P2_FAr3", "»", 0.656, 0.365, 0.04, GOLD, 1, 86.6)
node("P2_FD", "ได้ Extra Turn", 0.749, 0.36, 0.15, 0.10, 1, 86.6)
text("P2_FFoot", "Extra Turn คือตัวตัดสินว่าควรอัลติให้ใคร", 0.5, 0.245, 0.032, ORANGE, 1, 88.6)

# state 2: energy loop as a flow chart (was 4 text lines P2_S3L1-4, user 2026-10-22)
# row: Pearl ult -> friend ults -> Pearl +90 energy; own-turn energy feeds up into it;
# the loop line runs back under the row to Pearl's node
# kept inside the popup box (x 0.15-0.85 at MaxW 0.7) with a margin
node("P2_EA", "Pearl อัลติ\nให้เพื่อน", 0.28, 0.60, 0.17, 0.13, 2, 96.0, 0.03)
hline("P2_EL1", 0.367, 0.405, 0.60, 2, 98.1)
text("P2_EAr1", "»", 0.41, 0.605, 0.036, GOLD, 2, 98.1)
node("P2_EB", "เพื่อนกดอัลติ\nของตัวเอง", 0.50, 0.60, 0.17, 0.13, 2, 98.1, 0.03)
hline("P2_EL2", 0.587, 0.625, 0.60, 2, 100.5)
text("P2_EAr2", "»", 0.63, 0.605, 0.036, GOLD, 2, 100.5)
node("P2_EC", "Pearl ได้พลังงาน\nคืน 90 หน่วย", 0.72, 0.60, 0.17, 0.13, 2, 100.5, 0.03)
vline("P2_EL3", 0.72, 0.455, 0.533, 2, 105.0)
node("P2_ED", "+ พลังงานเทิร์นตัวเอง\n~1.5 เทิร์น", 0.72, 0.40, 0.17, 0.11, 2, 105.0, 0.026)
hline("P2_EL4", 0.28, 0.633, 0.40, 2, 109.1)
vline("P2_EL5", 0.28, 0.40, 0.533, 2, 109.1)
text("P2_EAr3", "«", 0.38, 0.405, 0.036, GOLD, 2, 109.1)
text("P2_EFoot", "วนอัลติได้ไวมาก ถ้าเพื่อนกดอัลติได้ทันที", 0.5, 0.27, 0.034, ORANGE, 2, 109.1)

# state 3: common misconception
text("P2_S4L1", "อัลติ Pearl ไม่ใช่การแจกพลังงาน 100% ฟรี", 0.5, 0.557, 0.04, WHITE, 3, 118.9)
text("P2_S4L2", "Pearl ให้แค่ Extra Turn 1 เทิร์น", 0.5, 0.427, 0.046, ORANGE, 3, 128.6)
text("P2_S4L3", "ได้พลังงานเท่าไหร่ ขึ้นกับว่าเทิร์นนั้นทำอะไร", 0.5, 0.297, 0.034, WHITE, 3, 133.2)

# state 4: Silver Wolf | Yao Guang
vline("P2_S5Div", 0.5, 0.27, 0.63, 4, 138.6)
text("P2_S5SWH", "Silver Wolf", 0.35, 0.56, 0.05, ORANGE, 4, 142.0)
text("P2_S5SWB", "นึกถึง: โจมตีปกติเสริมพลัง\n1 ที แล้วกินสแตค", 0.35, 0.40, 0.032, WHITE, 4, 144.2)
text("P2_S5YGH", "Yao Guang", 0.65, 0.56, 0.05, ORANGE, 4, 149.6)
text("P2_S5YGB", "นึกถึง: การกดท่าไม้ตาย", 0.65, 0.40, 0.032, WHITE, 4, 151.5)

# state 5: Yao Guang deep dive
text("P2_S6L1", "พลังงานเต็ม 180 หน่วย", 0.5, 0.60, 0.044, WHITE, 5, 155.6)
text("P2_S6L2", "1 Extra Turn ได้พลังงานสูงสุด ~37 (≈ 1/4)", 0.5, 0.49, 0.036, WHITE, 5, 160.4)
text("P2_S6L3", "ต้องได้อัลติ Pearl ~4 ครั้ง ถึงอัลติได้ 1 ครั้ง", 0.5, 0.38, 0.038, GOLD, 5, 171.6)
text("P2_S6L4", "ที่รู้สึกว่า 1 ต่อ 1 เพราะ Yao Guang สะสมเองมาแล้ว ~75%", 0.5, 0.27, 0.03, WHITE, 5, 182.4)

CONTENT_OUT = chain[-1]

# ---------------------------------------------------------------- macro edits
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


# Main_CC.Visible
sub1("Visible = Input { Value = 1, },\n\t\t\t\t\t\t\t\tMaxW = Input { Value = 0.7, },",
     f'Visible = Input {{ Value = 0, Expression = "{VISIBLE}", }},\n\t\t\t\t\t\t\t\tMaxW = Input {{ Value = 0.7, }},')
# content blend (Merge2_1) + its Insert source
sub1('Blend = Input { Expression = "Main_CC.Visible < 0.65 and 0 or Main_CC.Visible < 1 and (Main_CC.Visible - 0.65) / 0.35 or 1", }',
     f'Foreground = Input {{ SourceOp = "{CONTENT_OUT}", Source = "Output", }},\n'
     f'\t\t\t\t\t\t\t\tBlend = Input {{ Expression = "{CONTENT_BLEND}", }}')
# title text blend (Merge2)
sub1('Blend = Input { Expression = "Title_CC.Visible < 0.3 and 0 or Title_CC.Visible < 0.65 and (Title_CC.Visible - 0.3) / 0.35 or 1", }',
     f'Blend = Input {{ Expression = "{TITLE_BLEND}", }}')
# title text, font, size; wider title box
sub1('StyledText = Input { Value = "Title", },\n\t\t\t\t\t\tFont = Input { Value = "Sukhumvit Set", },',
     f'StyledText = Input {{ Value = "{TITLES[0]}", Expression = "{title_expr}", }},\n'
     f'\t\t\t\t\t\tFont = Input {{ Value = "{FONT}", }},\n\t\t\t\t\t\tSize = Input {{ Value = 0.042, }},')
sub1("MaxW = Input { Value = 0.268, },", "MaxW = Input { Value = 0.38, },")
# NOTE: set live on 2026-10-22, not yet patched here (check the macro text before adding sub1s):
#   Main_CC.MaxH 0.6 -> 0.68 (taller box) and Merge2_1.Center (0.5, 0.469) (content 33 px lower)
#   for the flow-chart states; from SWAPS[2] (text-only states) both ease back over frames
#   2880-2910 (inside the blend dip) to MaxH 0.56 and Center (0.5, 0.5), as smoothstep expressions:
#   MaxW  : 0.7 - 0.12*s (0.58 still fits the SW | Yao Guang columns at x 0.33 / 0.67),
#   MaxH  : 0.68 - 0.12*s,  Center: Point(0.5, 0.469 + 0.031*s),  s = smoothstep((time-2880)/30)

# ---------------------------------------------------------------- assemble
def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


extra = "".join(tool_text(*t) for t in tools)
extra += "\t\t" + g.replace("PopupTextBoxWithTitle1 = GroupOperator", "PTB_Clip2 = GroupOperator", 1) + ",\n"
extra += tool_text("P2_Over", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="Merge5"),
                                         inp("PerformDepthMerge", 0)], 330, 50)
comp = comp.replace('SourceOp = "MediaIn1",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},',
                    'SourceOp = "P2_Over",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "P2_Over"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + extra + comp[i:]
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools), "content out", CONTENT_OUT)
