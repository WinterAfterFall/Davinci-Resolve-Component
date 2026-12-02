"""Explainer board (resolve-explainer-board look) with two PieChartV2 stacks: damage share
before / after, plus a result badge. Extra Eidolon video, V3 Adjustment Clips FC1/FC3/FC5.

usage: python -I gen_pie_board.py <spec.json> <empty comp exported from the clip> <out.comp>

spec: {"adj_start": <clip start, frames from timeline start>, "clip_len": N, "prefix": "PB1",
       "title": "...", "title_at": srt_s,
       "pies": [{"caption": "...", "at": srt_s, "x": 0.28, "slices": [[label, pct], ...]}, ...],
       "badge": {"text": "...", "at": srt_s}}
Times are SRT seconds (timeline time from 01:00:00:00).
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
GREY = (0.55, 0.6, 0.68)
CARD = (0.06, 0.22, 0.42)
SLIDE, REVEAL, BOARD_ALPHA = 50, 15, 0.9

S = json.load(open(sys.argv[1], encoding="utf-8"))
ADJ = S["adj_start"]
P = S["prefix"]


def F(t):
    return int(round(t * FPS)) - ADJ


def clamp(e):
    return f"min(max({e},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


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


# board
board = Chain(P + "_Board", NAVY, alpha=BOARD_ALPHA)
board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02, solid=False, border=0.0025)

t_in = S["round_in"]
t_out = S["round_out"]
TITLE_Y = 0.855
c = Chain(P + "_P1")
c.text("Title", S["title"], 0.5, TITLE_Y, 0.064, FRAME_GOLD, S["title_at"])
c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, S["title_at"] + 0.3)

raw = ""
for k, pie in enumerate(S["pies"]):
    x, at = pie["x"], pie["at"]
    c.card(f"C{k}", x, 0.49, 0.42, 0.56, at)
    c.text(f"Cap{k}", pie["caption"], x, 0.715, 0.04, FRAME_GOLD, at)
    sw = f"{P}PieSw{k}"
    f0 = F(at) + 20
    raw += PL.spline(sw, [(0, 0), (f0, 0), (f0 + 150, 1)])
    txt, names = PL.pie_stack(f"{P}{k}", pie["slices"], [x, 0.44], pie.get("height", 0.13), sw,
                              line1=pie.get("line1", 0.1), line2=pie.get("line2", 0.045))
    raw += txt
    for n in names:
        c.merge(n, "1")
for k, b in enumerate(S.get("badges", [])):
    bx = b.get("x", 0.25)
    c.card(f"Badge{k}", bx, 0.135, b.get("w", 0.4), 0.085, b["at"], edge=ORANGE)
    c.text(f"BadgeT{k}", b["text"], bx, 0.135, b.get("size", 0.04), ORANGE, b["at"])

gate = f"{clamp(f'(time-{F(t_in)})/15')}*{clamp(f'({F(t_out)}-time)/20')}"
add(P + "_Page1", "Merge", [inp("Background", src=board.out), inp("Foreground", src=c.out),
                            inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
ws = f"({smooth(clamp(f'(time-{F(t_in)})/{SLIDE}'))}-{smooth(clamp(f'(time-{F(t_out)})/{SLIDE}'))})"
add(P + "_BoardMove", "Transform", [inp("Input", src=P + "_Page1"),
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
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


# simple layout: one column per chain, merges stacked
COL, ROW = 110, 33
pos, col = {}, {}
x = 0
for n, t, _ in tools:
    pre = n.split("_")[0] + "_" + n.split("_")[1][:2] if "_" in n else n
    if pre not in col:
        col[pre] = [x, 0]
        x += 3 * COL
    cx, cy = col[pre]
    pos[n] = (cx + (COL if t == "Merge" else 0), cy)
    col[pre][1] += ROW

comp = open(sys.argv[2], encoding="utf-8").read()
# keep only MediaIn1 / MediaOut1 / Left / Right from the skeleton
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
assert P + "_BoardOver" in keep, "MediaOut1 rewire failed"
new = "\n" + keep + "".join(tool_text(n, t, i, *pos[n]) for n, t, i in tools) + raw + "\t"
comp = comp[:ti + len("\tTools = {")] + new + comp[te:]
open(sys.argv[3], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools), "in", F(t_in), "out", F(t_out))
