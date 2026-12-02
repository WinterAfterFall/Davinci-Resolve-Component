"""Explainer board with a team page then a cover-flow carousel of upgrade steps
(centre card sharp, neighbours smaller / faded / blurred). Extra Eidolon video, V3 FC2/FC4/FC6.

usage: python -I gen_carousel_board.py <spec.json> <empty comp exported from the clip> <out.comp>
Times in the spec are SRT seconds (timeline time from 01:00:00:00).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pie_stack_lib as PL  # noqa: E402

FPS = 60
FONT = "Open Sans Sukhumvit"
NAVY = (0.031, 0.157, 0.318)
FRAME_GOLD = (0.988, 0.8, 0.216)
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
GREY = (0.62, 0.67, 0.75)
CARD = (0.06, 0.22, 0.42)
SLIDE, REVEAL, BOARD_ALPHA, STEP = 50, 15, 0.9, 30
IMG_ROOT = "E:\\\\Youtube\\\\Image\\\\hsr\\\\"

S = json.load(open(sys.argv[1], encoding="utf-8"))
ADJ, P = S["adj_start"], S["prefix"]
COMP_LEN = S["clip_len"]


def F(t):
    return int(round(t * FPS)) - ADJ


def clamp(e):
    return f"min(max({e},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


tools, loaders = [], {}


def inp(name, value=None, expr=None, src=None, out="Output"):
    if src:
        return f'{name} = Input {{ SourceOp = "{src}", Source = "{out}", }},'
    parts = []
    if value is not None:
        parts.append(f"Value = {value},")
    if expr is not None:
        parts.append(f'Expression = "{expr}",')
    return f"{name} = Input {{ {' '.join(parts)} }},"


FRAME = [inp("Width", 1920), inp("Height", 1080), inp("UseFrameFormatSettings", 1)]
MASK = [inp("Filter", 'FuID { "Fast Gaussian" }'), inp("MaskWidth", 1920), inp("MaskHeight", 1080),
        inp("PixelAspect", "{ 1, 1 }"), inp("UseFrameFormatSettings", 1), inp("ClippingMode", 'FuID { "None" }')]


def add(name, ttype, inputs):
    tools.append((name, ttype, inputs))


class Chain:
    def __init__(self, prefix, canvas_color=None, alpha=1.0):
        self.p = prefix
        self.out = prefix + "Canvas"
        c = canvas_color or (0, 0, 0)
        add(self.out, "Background", FRAME + [inp("TopLeftRed", c[0]), inp("TopLeftGreen", c[1]),
                                             inp("TopLeftBlue", c[2]), inp("TopLeftAlpha", alpha if canvas_color else 0)])

    def merge(self, src, blend_expr, extra=()):
        m = f"{src}_M"
        add(m, "Merge", [inp("Background", src=self.out), inp("Foreground", src=src),
                         inp("Blend", 0, blend_expr), inp("PerformDepthMerge", 0)] + list(extra))
        self.out = m

    def text(self, name, s, x, y, size, color, at, rise=0.025):
        name = self.p + name
        s = s.replace("\n", "\\n")
        if at is None:
            add(name, "TextPlus", FRAME + [inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'),
                                           inp("Size", size), inp("Center", f"{{ {x}, {y} }}"),
                                           inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2])])
            self.merge(name, "1")
            return
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        add(name, "TextPlus", FRAME + [
            inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'),
            inp("Size", size), inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"),
            inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2])])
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
        add(name, "Background", FRAME + [inp("EffectMask", src=name + "Mask", out="Mask"),
                                         inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]),
                                         inp("TopLeftBlue", color[2])])
        self.merge(name, "1" if grow or at is None else clamp(f"(time-{F(at)})/{REVEAL}"))

    def hline(self, name, x0, x1, y, at, color=GOLD):
        self.rect(name, (x0 + x1) / 2, y, x1 - x0, 0.004, color, at, grow=20)

    def card(self, name, x, y, w, h, at, edge=GOLD):
        self.rect(name + "E", x, y, w + 0.004, h + 0.007, edge, at, radius=0.08)
        self.rect(name + "F", x, y, w, h, CARD, at, radius=0.08)

    def img(self, name, file, px, x, y, w, at, rise=0.025):
        """px is ignored: the real pixel size is read from the file so every image lands at width w."""
        from PIL import Image
        real = Image.open(os.path.join("E:/Youtube/Image/hsr", file)).size
        px = max(real)
        print("img %-28s %4dx%-4d -> %.3f of frame" % (file.split("/")[-1], real[0], real[1], w))
        name = self.p + name
        loaders[name] = IMG_ROOT + file.replace("\\", "\\\\\\\\").replace("/", "\\\\")
        add(name, "Loader", [inp("Loop", 1), inp("PostMultiplyByAlpha", 1)])
        size = round(w * 1920 / px, 4)
        if at is None:
            self.merge(name, "1", [inp("Center", f"{{ {x}, {y} }}"), inp("Size", size)])
            return
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        self.merge(name, clamp(f"(time-{F(at)})/{REVEAL}"),
                   [inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"), inp("Size", size)])


# ---------------------------------------------------------------- board
board = Chain(P + "_Board", NAVY, alpha=BOARD_ALPHA)
board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02, solid=False, border=0.0025)
t_in, t_out, t_up = S["round_in"], S["round_out"], S["upgrade_at"]
TITLE_Y = 0.855
pages = []

# ---- page 1: team
c = Chain(P + "_P1")
c.text("Title", S["team_title"], 0.5, TITLE_Y, 0.064, FRAME_GOLD, S["team_at"])
c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, S["team_at"] + 0.3)
team = S["team"]
n = len(team)
for k, m in enumerate(team):
    x = 0.5 + (k - (n - 1) / 2) * 0.2
    at = m.get("at", S["team_at"] + 0.3 + 0.25 * k)
    c.card(f"T{k}", x, 0.53, 0.17, 0.36, at, edge=ORANGE if k == 0 else GOLD)
    if m.get("img"):
        c.img(f"TI{k}", m["img"], m["px"], x, 0.58, 0.11, at)
    else:
        c.text(f"TI{k}", m.get("mono", m["name"][:1]), x, 0.58, 0.11, ORANGE, at)
    c.text(f"TN{k}", m["name"], x, 0.425, 0.032, FRAME_GOLD if k == 0 else WHITE, at)
for k, note in enumerate(S.get("team_notes", [])):
    c.text(f"Note{k}", note["text"], note.get("x", 0.5), note.get("y", 0.3), note.get("size", 0.032),
           WHITE, note["at"])
pages.append((t_in, t_up, c.out))

# ---- page 2: carousel
c2 = Chain(P + "_P2")
c2.text("Title", S["up_title"], 0.5, TITLE_Y, 0.064, FRAME_GOLD, t_up + 0.2)
c2.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, t_up + 0.5)
steps = S["steps"]
s_expr = "(" + "+".join(smooth(clamp(f"(time-{F(st['at'])}+{STEP})/{STEP}")) for st in steps[1:]) + ")" if len(steps) > 1 else "0"
for i, st in enumerate(steps):
    cc = Chain(f"{P}_K{i}")
    cc.card("C", 0.5, 0.48, 0.2, 0.46, None, edge=ORANGE)
    cc.text("Gold", st["gold"], 0.5, 0.665, 0.03, WHITE, None)
    if st.get("img"):
        cc.img("I", st["img"], st["px"], 0.5, 0.55, st.get("w", 0.1), None)
    else:
        cc.text("I", st.get("mono", "?"), 0.5, 0.55, 0.09, ORANGE, None)
    cc.text("N", st["name"], 0.5, 0.405, 0.034 if len(st["name"]) < 16 else 0.029, WHITE, None)
    if st.get("gain"):
        cc.text("G", st["gain"], 0.5, 0.33, 0.05, ORANGE, None)
    d = f"({i}-{s_expr})"
    ad = f"math.abs({d})"
    tname = f"{P}_K{i}Move"
    add(tname, "Transform", [inp("Input", src=cc.out),
                             inp("Center", "{ 0.5, 0.5 }", f"Point(0.5+{d}*0.235, 0.5)"),
                             inp("Size", 1, f"1-0.22*min({ad},2)")])
    bname = f"{P}_K{i}Blur"
    add(bname, "Blur", [inp("Input", src=tname), inp("XBlurSize", 0, f"6*min({ad},2)")])
    first = F(st["at"]) if i == 0 else F(t_up)
    c2.merge(bname, f"{clamp(f'(time-{first})/{REVEAL}')}*{clamp(f'1-0.45*{ad}')}*({ad} < 2.6 and 1 or 0)")
pages.append((t_up, t_out, c2.out))

last = board.out
for k, (a, z, out) in enumerate(pages):
    gate = f"{clamp(f'(time-{F(a)})/15')}*{clamp(f'({F(z)}-time)/20')}"
    name = f"{P}_Page{k + 1}"
    add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                        inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
    last = name
ws = f"({smooth(clamp(f'(time-{F(t_in)})/{SLIDE}'))}-{smooth(clamp(f'(time-{F(t_out)})/{SLIDE}'))})"
add(P + "_BoardMove", "Transform", [inp("Input", src=last),
                                    inp("Center", "{ 1.52, 0.5 }", f"Point(0.5+(1-({ws}))*1.02, 0.5)")])
speed = "+".join(f"{q}*(1-{q})" for q in (clamp(f"(time-{F(t_in)})/{SLIDE}"), clamp(f"(time-{F(t_out)})/{SLIDE}")))
add(P + "_MoBlur", "DirectionalBlur", [inp("Input", src=P + "_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                        inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                        inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
add(P + "_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src=P + "_MoBlur"),
                                inp("PerformDepthMerge", 0),
                                inp("Blend", 0, f"(time >= {F(t_in)} and time <= {F(t_out) + SLIDE + 2}) and 1 or 0")])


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


# layout: one column per chain prefix
COL, ROW = 110, 33
pos, col, x = {}, {}, 0
for nme, t, _ in tools:
    m = re.match(r"(\w+?_(?:Board|P\d|K\d+|Page\d|BoardMove|MoBlur|BoardOver))", nme)
    pre = m.group(1) if m else nme
    if pre not in col:
        col[pre] = [x, 0]
        x += 3 * COL
    cx, cy = col[pre]
    pos[nme] = (cx + (COL if t == "Merge" else 0), cy)
    col[pre][1] += ROW

comp = open(sys.argv[2], encoding="utf-8").read()
ti = comp.index("\tTools = {")
te = PL.match_brace(comp, comp.index("{", ti))
body = comp[ti + len("\tTools = {"):te]
keep = ""
for nm in ("MediaIn1", "Left", "Right", "MediaOut1"):
    if f"\t\t{nm} = " in body:
        i = body.index(f"\t\t{nm} = ")
        e = PL.match_brace(body, body.index("{", i))
        keep += body[i:e + 1] + ",\n"
keep = re.sub(r'(MediaOut1 = Saver \{.*?Input = Input \{\s*SourceOp = ")\w+(")', r"\g<1>" + P + r"_BoardOver\2", keep, count=1, flags=re.S)
assert P + "_BoardOver" in keep
new = "\n" + keep + "".join(tool_text(nm, t, i, *pos[nm]) for nm, t, i in tools) + "\t"
comp = comp[:ti + len("\tTools = {")] + new + comp[te:]
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools), "in", F(t_in), "up", F(t_up), "out", F(t_out), "len", COMP_LEN)
