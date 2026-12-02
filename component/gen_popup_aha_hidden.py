"""Popup Text Box With Title for topics 5-7 of the Aha guide clip 3 (ultimate + Faces of Elation,
hidden traces of every Elation character, E2 / E6), V3 Adjustment Clip 01:02:49:56 - 01:07:01:44
(timeline frame 226196). One state per point; while a character is discussed its emote sits on the
left of the box and the explanation on the right.

Copied from gen_popup_aha_debt.py (BoxRing trick: only the navy fill is at FILL_BLEND).
Times are SRT seconds (timeline seconds from 01:00:00:00); comp frame = round(60 t) - 10196.
Only emotes are used (user rule). Emote width 0.21 of the frame (user: 1.4x of 0.15).

usage: python -I gen_popup_aha_hidden.py <macro .setting> <empty comp exported from the V3 clip> <out.comp>
"""
import sys

FPS, CLIP0 = 60, 226196 - 216000
FONT = "Open Sans Sukhumvit"
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
NODE = (0.105882352941176, 0.2, 0.384313725490196)
FILL_BLEND = 0.9


def F(t):
    return int(round(t * FPS)) - CLIP0


EMO = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\Elation\\\\"
ICON = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\CharComponent\\\\400 x 400\\\\Elation\\\\"
NIHI = EMO + "Nihilux\\\\"
# (swap time, title, image file, image px, [(text, at, color), ...])
STATES = [
    (None, "ท่าไม้ตาย Nihilux", NIHI + "2.png", 510, [
        ("ดันแอคชันช่วงเวลา Aha +20%", 170.8, "W"),
        ("ควอนตัม 200% ใส่ศัตรูทั้งหมด", 171.3, "W"),
        ("+ สุ่มอีก 5 ครั้ง ครั้งละ 60%", 172.4, "W"),
        ("» เข้า Faces of Elation 3 เทิร์น", 179.6, "O"),
        ("(ลด 1 เทิร์น ทุกเทิร์นของ Nihilux)", 181.8, "G")]),
    (187.6, "ระหว่าง Faces of Elation", NIHI + "3.png", 510, [
        ("จุดขำขัน » Bliss", 190.6, "Y"),
        ("จบช่วงเวลา Aha ได้คืน 10%", 194.1, "W"),
        ("แต้มเจ๋งแจ๋ว » Party Trick", 199.0, "Y"),
        ("(ในคลิปนี้เรียกชื่อเดิม)", 204.6, "G"),
        ("ปลดล็อคความสามารถลับ\nตัวละครปิติสุขทุกตัว", 210.9, "O")]),
    (221.0, "ความสามารถลับ: Nihilux", NIHI + "4.png", 510, [
        ("CRIT Rate +12%", 221.8, "W"),
        ("ดาเมจเมิน DEF 30%", 224.1, "O")]),
    (226.7, "ความสามารถลับ: Sparxie", EMO + "Sparxie.png", 246, [
        ("ตัวคูณสกิลปิติสุข +50%", 230.7, "O"),
        ("ทั้งทีมเจาะ DEF 15%", 233.5, "W"),
        ("ระหว่างสกิลต่อสู้แสดงผล:", 235.7, "G"),
        ("ทุก 10 แต้มเจ๋งแจ๋ว » จุดขำขัน +1", 240.4, "W"),
        ("(สูงสุด 8 แต้ม)", 245.2, "G")]),
    (246.8, "ความสามารถลับ: เหยากวง", EMO + "Yao Guang.png", 238, [
        ("ดาเมจปิติสุขเพิ่มเติมจากพรสวรรค์", 250.1, "W"),
        ("ตัวคูณ +20%", 254.5, "O"),
        ("กดท่าไม้ตาย » พลังงาน 12", 258.9, "W"),
        ("+ จุดขำขัน 10 แต้ม", 259.5, "W")]),
    (260.9, "ความสามารถลับ: Pearl", EMO + "Pearl.png", 256, [
        ("แต้มเจ๋งแจ๋วสูงสุด 50 » 75", 264.2, "O"),
        ("จบ Extra Turn » เจ๋งแจ๋ว / จุดขำขัน", 266.8, "W"),
        ("เหลือไว้ 10% (ไม่หายหมด)", 267.3, "W")]),
    (270.4, "ความสามารถลับ: Evanescia", EMO + "Evanescia.png", 256, [
        ("เก็บพลังงานล้นได้สูงสุด 60", 276.1, "W"),
        ("ได้คืนหลังกดท่าไม้ตาย", 278.8, "G"),
        ("ดาเมจเมิน DEF 10%", 283.3, "W"),
        ("ครบ 480 แต้มเจ๋งแจ๋ว\n» อัลติครั้งถัดไป +75%", 285.7, "O")]),
    (290.5, "ความสามารถลับ: Aventurine", EMO + "Aventurine Waveflair.png", 256, [
        ("เทรส \\\"ปิติสุขตัวเดียวในทีม\\\" ยังทำงาน", 295.9, "W"),
        ("(ไม่นับ Nihilux เป็นตัวปิติสุข)", 298.0, "G"),
        ("สปีดทั้งทีม +15%", 304.8, "O"),
        ("เพื่อนโจมตี » ความร้อนแรง +1\nและจุดขำขัน +1", 307.2, "W")]),
    (311.1, "ความสามารถลับ: EMC", EMO + "EMC.png", 256, [
        ("CRIT DMG จากท่าไม้ตาย แจกทั้งทีม +20%", 317.9, "W"),
        ("อัลติใส่ Nihilux ก่อนสกิลปิติสุขออก:", 321.6, "G"),
        ("สกิลปิติสุข EMC ออกก่อน ตัวคูณ +200%", 326.3, "O"),
        ("คิดแต้มเจ๋งแจ๋วของคนที่มีมากสุดในทีม", 332.9, "W"),
        ("Nihilux ได้ True DMG 20% ของก้อนนั้น", 338.9, "W")]),
    (341.6, "E2: Nihilux", NIHI + "1.png", 256, [
        ("E2 » ความสามารถลับทุกตัวแรงขึ้น", 343.0, "Y"),
        ("CRIT Rate 12% » 20%", 354.3, "W"),
        ("เจาะ DEF 30% » 60%", 356.9, "O")]),
    (358.6, "E2: Pearl", EMO + "Pearl.png", 256, [
        ("ที่เหลือหลังจบ Extra Turn", 359.5, "W"),
        ("10% » 20%", 362.3, "O")]),
    (364.5, "E2: Silver Wolf 999", EMO + "SW999.png", 256, [
        ("Hidden MMR ล้นได้ถึง 999 (เดิม 360)", 367.4, "O"),
        ("MMR จากแต้มเจ๋งแจ๋ว 20% » 40%", 371.0, "W")]),
    (375.4, "E2: Evanescia", EMO + "Evanescia.png", 256, [
        ("พลังงานล้น 60 » 240", 378.0, "W"),
        ("เจาะ DEF 10% » 24%", 380.9, "W"),
        ("อัลติตอนครบ 480 แต้ม 75% » 150%", 385.0, "O")]),
    (388.0, "E2: EMC", EMO + "EMC.png", 256, [
        ("CRIT DMG จากท่าไม้ตาย 20% » 30%", 391.9, "W"),
        ("สกิลปิติสุขที่ออกก่อน 200% » 300%", 396.0, "O")]),
    (399.5, "E6: ท่าไม้ตาย Nihilux", NIHI + "2.png", 510, [
        ("เร่งแอคชันช่วงเวลา Aha 100%", 401.8, "O"),
        ("+ จุดขำขัน 100 แต้มทันที", 404.2, "W")]),
]
OPEN, CLOSE = 170.4, 406.6
SWAPS = [OPEN + 40 / FPS] + [st[0] for st in STATES[1:]]
DIP_SWAPS = SWAPS[1:]
TITLES = [st[1] for st in STATES]
BLEND, REVEAL = 30, 15
DY = 0.0        # content sits lower in the box (debt popup: bottom looked empty at -0.03)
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

loaders = {}


def img(name, file, px, x, y, w, state, at):
    loaders[name] = file
    add(name, "Loader", [inp("Loop", 1), inp("PostMultiplyByAlpha", 1)])
    m = f"{name}_M"
    add(m, "Merge", [inp("Background", src=chain[-1]), inp("Foreground", src=name),
                     inp("Blend", 0, gate(state) + "*" + clamp(f"(time-{F(at)})/{REVEAL}")),
                     inp("Center", f"{{ {x}, {y + DY} }}"), inp("Size", round(w * 1920 / px, 4)),
                     inp("PerformDepthMerge", 0)])
    chain.append(m)


COLORS = {"W": WHITE, "O": ORANGE, "Y": GOLD, "G": (0.7, 0.74, 0.82)}
IMG_X, IMG_W, TXT_X, MID, STEP = 0.29, 0.21, 0.6, 0.465, 0.07
for k, (sw, title, file, px, lines) in enumerate(STATES, 1):
    first = OPEN + 0.7 if sw is None else sw + 0.5
    if file:
        img(f"PU_S{k}Img", file, px, IMG_X, MID, IMG_W, k, first)
    x = TXT_X if file else 0.5
    if title == "ความสามารถลับ: EMC":
        # flowchart (user: show the order of events, not a list): header line, then 3 steps top -> bottom
        text(f"PU_S{k}Hd", "CRIT DMG จากท่าไม้ตาย แจกทั้งทีม +20%", x, 0.635, 0.03, WHITE, k, 317.9)
        FW, FH, FX = 0.40, 0.092, x
        steps = [  # (y, main, sub, at, edge)
            (0.535, "EMC กดอัลติใส่ Nihilux", "ก่อนสกิลปิติสุขของ Nihilux จะออก", 321.6, GOLD),
            (0.40, "สกิลปิติสุขของ EMC ออกก่อน 1 รอบ", "ตัวคูณ +200% · ใช้แต้มเจ๋งแจ๋วของคนที่มากสุด", 326.3, GOLD),
            (0.265, "Nihilux ออกปิดท้าย", "+ True DMG 20% ของดาเมจก้อนนั้น", 338.9, ORANGE),
        ]
        for j, (y, main, sub, at, edge) in enumerate(steps):
            if j:
                rect(f"PU_S{k}Ar{j}", FX, y + FH / 2 + 0.0215, 0.004, 0.035, GOLD, k, at - 0.2)
            rect(f"PU_S{k}N{j}Edge", FX, y, FW + 0.004, FH + 0.007, edge, k, at, 0.12)
            rect(f"PU_S{k}N{j}Fill", FX, y, FW, FH, NODE, k, at, 0.12)
            text(f"PU_S{k}N{j}Dot", str(j + 1), FX - FW / 2 + 0.022, y + 0.002, 0.03, edge, k, at)
            text(f"PU_S{k}N{j}M", main, FX + 0.01, y + 0.019, 0.03, ORANGE if edge is ORANGE else WHITE, k, at)
            text(f"PU_S{k}N{j}S", sub, FX + 0.01, y - 0.022, 0.024, COLORS["G"], k, at + 0.5)
        continue
    # one Text+ per line (a wrapped Text+ block does not sit where its Center says)
    rows = [(part, at, col) for t, at, col in lines for part in t.split("\n")]
    top = MID + (len(rows) - 1) / 2 * STEP
    for j, (t, at, col) in enumerate(rows):
        text(f"PU_S{k}L{j}", t, x, top - j * STEP, 0.032, COLORS[col], k, at)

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
g = g.replace("PopupTextBoxWithTitle1 = GroupOperator", "PTB_Hidden = GroupOperator", 1)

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
    clips = ""
    if ttype == "Loader":
        ext = "JpegFormat" if loaders[name].lower().endswith(".jpg") else "PNGFormat"
        clips = ("\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = \"Clip1\",\n"
                 f"\t\t\t\t\tFilename = \"{loaders[name]}\",\n\t\t\t\t\tFormatID = \"{ext}\",\n"
                 "\t\t\t\t\tStartFrame = -1,\n\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n"
                 "\t\t\t\t\tTrimOut = 0,\n\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n"
                 "\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n"
                 "\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = 15107\n\t\t\t\t}\n\t\t\t},\n")
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n{clips}\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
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
