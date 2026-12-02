"""Explainer board for clip 2 (disclaimer) of the "Aha VS Pearl" guide, V2 Adjustment Clip.

Same board / slide / page-gate system as gen_clip3_board.py (skill resolve-explainer-board).
One round: the board slides in when the skill section starts and leaves before transition T3.

Times are seconds of Clip.srt, which is timeline time from 01:00:00:00. The V2 Adjustment Clip starts
at timeline frame 221726 = 5726 frames after the timeline start, so comp frame = srt*60 - 5726.

Facecam (V5 chibi) sits bottom centre: nothing is placed in x 0.45-0.7, y < 0.26.

usage: python -I gen_board_aha_clip2.py <empty comp> <out.comp> <adj clip start frame>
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
ROUNDS = [(ts(1, 11.9), ts(1, 30.9))]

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
board = Chain("C2_Board", NAVY, alpha=BOARD_ALPHA)
board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02,
           solid=False, border=0.0025)

pages = []
TITLE_Y, TITLE_S = 0.855, 0.064


def page(prefix, title, t_title):
    c = Chain(prefix)
    c.text("Title", title, 0.5, TITLE_Y, TITLE_S, FRAME_GOLD, t_title)
    c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, t_title + 0.3)
    return c


# ---- disclaimer: text only (user: no cards / frames on this page)
c = page("C2_P1", "Disclaimer", ts(1, 12.4))
# all lines one size (user); L3 orange + L4 white share one line, centres measured from the font
S = 0.042
c.text("L1", "ข้อมูลในคลิปนี้คำนวณจากเนื้อหาที่อ้างอิงจาก Official", 0.5, 0.665, S, WHITE, ts(1, 14.6))
c.text("L2", "และ CE Server ที่ถูกปล่อยผ่าน Influencer ท่านต่างๆ", 0.5, 0.59, S, WHITE, ts(1, 18.9))
c.text("L3", "จึงอาจมีข้อผิดพลาด", 0.32, 0.475, S, ORANGE, ts(1, 23.2))
c.text("L4", "เพราะยังไม่ได้ลองเล่นจริงในเกม", 0.6197, 0.475, S, WHITE, ts(1, 25.2))
c.text("L5", "ฟังหูไว้หูด้วยนะครับ", 0.5, 0.36, S, FRAME_GOLD, ts(1, 27.6))
pages.append((ts(1, 11.9), ts(1, 33.0), c.out))

# page gates
last = board.out
for k, (a, z, out) in enumerate(pages):
    gate = f"{clamp(f'(time-{F(a)})/15')}*{clamp(f'({F(z)}-time)/20')}"
    name = f"C2_Page{k + 1}"
    add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                        inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
    last = name

ws = []
for a, z in ROUNDS:
    ws.append(f"({smooth(clamp(f'(time-{F(a)})/{SLIDE}'))}-{smooth(clamp(f'(time-{F(z)})/{SLIDE}'))})")
w = "+".join(ws)
add("C2_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("C2_MoBlur", "DirectionalBlur", [inp("Input", src="C2_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)
add("C2_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="C2_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])

# ================================================================ layout (resolve-basic §1)
COL, ROW, GAP = 110, 33, 1
comps = ["C2_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "C2_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")]
          for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL
    top = MAIN - (len(spine) - 1) * ROW if pre == "C2_Board" else 0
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
gates = [n for n in tail if n.startswith("C2_Page")]
for k, n in enumerate(gates):
    pos[n] = (cols[k + 1], MAIN)
x = cols[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["C2_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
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
                    'SourceOp = "C2_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "C2_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + "".join(tool_text(*t) for t in tools) + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z), "gone", F(z) + SLIDE)
for a, z, _ in pages:
    print("page", F(a), F(z))
