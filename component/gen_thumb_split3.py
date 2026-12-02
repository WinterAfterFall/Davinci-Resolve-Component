"""Thumbnail: 3 slanted panels (Acheron | Jing Yuan | Dan Heng IL) + 2-line title + ribbon.

usage: python -I gen_thumb_split3.py <base comp> <out comp>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from board_lib import Board, inp, MASK  # noqa: E402

BASE, OUT = sys.argv[1], sys.argv[2]
W, H = 1280, 720
IMG = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Thumbnail\\\\"
DX = 0.26                       # lean of a divider over the full height (width units)
L1, L2 = 0.34, 0.66             # divider x at mid height
ANG = math.degrees(math.atan2(DX * W, H))
NX, NY = math.cos(math.radians(ANG)), -math.sin(math.radians(ANG))
HALF = 3000
FMT = [inp("Width", W), inp("Height", H), inp("UseFrameFormatSettings", 0)]

B = Board(0, "TS", 120)
last = None


def add_merge(name, fg, extra=()):
    global last
    ins = [inp("Foreground", src=fg), inp("PerformDepthMerge", 0)] + list(extra)
    if last:
        ins.append(inp("Background", src=last))
    B.add(name, "Merge", ins)
    last = name


def half(name, xm, side, prev=None):
    cx = (xm * W + side * HALF * NX) / W
    cy = (H / 2 + side * HALF * NY) / H
    ins = MASK + [inp("Center", f"{{ {cx}, {cy} }}"), inp("Width", 2 * HALF / W), inp("Height", 2 * HALF / H),
                  inp("Angle", -ANG), inp("SoftEdge", 0.0008)]
    if prev:
        ins += [inp("EffectMask", src=prev, out="Mask"), inp("PaintMode", 'FuID { "Minimum" }')]
    B.add(name, "RectangleMask", ins)
    return name


BG_DIR = "C:\\\\Users\\\\ADMIN\\\\Downloads\\\\"
RIM, GLOW = 0.004, 12   # character highlight: rim width, glow blur
LINE_W = 0.005   # bolt stroke width
LINE_COL = (0.98, 0.76, 0.22)   # divider colour: gold (user: not white)
BG_BLUR = 4   # slight blur on the background photos (user)
BGS = {"Ach": ("left.jpg", 739, 415, 0.25), "JY": ("middle.jpg", 576, 324, 0.5), "DH": ("right.jpg", 593, 337, 0.75)}


# lightning-bolt divider, shape traced from the user's reference: a filled bolt, pointed at both ends,
# thick in the middle with one big spike to the left. (dx from the divider x, y) in frame units, bottom -> top.
BOLT_L = ((-0.068, -0.02), (0.063, 0.594), (-0.050, 0.547), (0.021, 1.02))   # user's sketch: one thin Z bolt
BOLT_R = BOLT_L                                                                # thin line: both panels share it
BOLT_SCALE = 0.36


def bolt_edge(xm, edge):
    return [(xm + dx * BOLT_SCALE, y) for dx, y in edge]


def bolt(xm):                  # left edge, used by the panel to the left of this divider
    return bolt_edge(xm, BOLT_L)


def poly_mask(name, pts, closed=True, border=None):
    p = ", ".join(f"{{ Linear = true, X = {x - 0.5:.5f}, Y = {y - 0.5:.5f}, LX = 0, LY = 0, RX = 0, RY = 0 }}"
                  for x, y in pts)
    extra = [] if border is None else [inp("BorderWidth", border), inp("Solid", 0)]
    B.add(name, "PolylineMask", MASK + extra + [inp("SoftEdge", 0.0008), inp(
        "Polyline", f"Polyline {{ Closed = {'true' if closed else 'false'}, Points = {{ {p} }} }}")])
    return name


PANELS = {"Ach": [(-0.1, -0.1)] + bolt_edge(L1, BOLT_L) + [(-0.1, 1.1)],
          "JY": bolt_edge(L1, BOLT_R) + bolt_edge(L2, BOLT_L)[::-1],
          "DH": bolt_edge(L2, BOLT_R) + [(1.1, 1.1), (1.1, -0.1)]}


def panel(tag, masks, bg_top, bg_bot, img, size, cx, cy, flip=False):
    """gradient BG + character, both cut to the panel."""
    m = poly_mask(f"TS_{tag}Mask0", PANELS[tag])
    B.add(f"TS_{tag}BG", "Background", FMT + [
        inp("Type", 'FuID { "Vertical" }'),
        inp("TopLeftRed", bg_top[0]), inp("TopLeftGreen", bg_top[1]), inp("TopLeftBlue", bg_top[2]),
        inp("BottomLeftRed", bg_bot[0]), inp("BottomLeftGreen", bg_bot[1]), inp("BottomLeftBlue", bg_bot[2])])
    bg = BGS[tag]                              # user's background image, cover-fit to the frame (+6% hides edges)
    B.loaders[f"TS_{tag}BGImg"] = BG_DIR + bg[0]
    B.add(f"TS_{tag}BGImg", "Loader", [])
    B.add(f"TS_{tag}BGBlur", "Blur", [inp("Input", src=f"TS_{tag}BGImg"), inp("XBlurSize", BG_BLUR)])
    B.add(f"TS_{tag}BGM", "Merge", [inp("Background", src=f"TS_{tag}BG"), inp("Foreground", src=f"TS_{tag}BGBlur"),
                                    inp("PerformDepthMerge", 0),
                                    inp("Size", max(W / bg[1], H / bg[2]) * 1.06), inp("Center", f"{{ {bg[3]}, 0.5 }}")])
    B.loaders[f"TS_{tag}Img"] = IMG + img
    B.add(f"TS_{tag}Img", "Loader", [])
    # highlight: white rim only (no glow, user) from the character's own alpha
    B.add(f"TS_{tag}Cut", "Merge", [inp("Background", src="TS_Clear"), inp("Foreground", src=f"TS_{tag}Img"),
                                    inp("PerformDepthMerge", 0), inp("Size", size), inp("Center", f"{{ {cx}, {cy} }}")])
    B.add(f"TS_{tag}Rim", "Background", FMT + [inp("TopLeftRed", 1), inp("TopLeftGreen", 1), inp("TopLeftBlue", 1),
                                               inp("EffectMask", src=f"TS_{tag}Cut")])
    B.add(f"TS_{tag}RimGrow", "ErodeDilate", [inp("Input", src=f"TS_{tag}Rim"), inp("Filter", 3), inp("XAmount", RIM)])
    B.add(f"TS_{tag}RimM", "Merge", [inp("Background", src=f"TS_{tag}BGM"), inp("Foreground", src=f"TS_{tag}RimGrow"),
                                     inp("PerformDepthMerge", 0)])
    ins = [inp("Background", src=f"TS_{tag}RimM"), inp("Foreground", src=f"TS_{tag}Img"), inp("PerformDepthMerge", 0),
           inp("Size", size), inp("Center", f"{{ {cx}, {cy} }}")]
    if flip:
        ins.append(inp("FlipHoriz", 1))
    B.add(f"TS_{tag}Char", "Merge", ins)
    add_merge(f"TS_{tag}M", f"TS_{tag}Char", [inp("EffectMask", src=m, out="Mask")])



def fit(iw, ih, head_top, waist, head_x, target_x, top=0.9, frac=0.8):
    """size + centre so head_top..waist (image px) spans frac of the frame height, head at target_x."""
    sc = frac * H / (waist - head_top)
    cy = top + (head_top - ih / 2) * sc / H
    cx = target_x - (head_x - iw / 2) * sc / W
    return sc, cx, cy


B.add("TS_Clear", "Background", FMT + [inp("TopLeftAlpha", 0)])
B.add("TS_Canvas", "Background", FMT + [inp("TopLeftRed", 0.05), inp("TopLeftGreen", 0.05), inp("TopLeftBlue", 0.08)])
last = "TS_Canvas"
# sizes: Merge Size scales the image's own pixels onto the 1280x720 canvas
panel("Ach", [(L1, -1)], (0.55, 0.16, 0.3), (0.1, 0.04, 0.16), "Archeron.png", *fit(6784, 4320, 540, 4320, 4070, 0.22, top=0.86, frac=1.15))
panel("JY", [(L1, +1), (L2, -1)], (0.55, 0.38, 0.14), (0.12, 0.07, 0.05), "JingYuan.png", *fit(8660, 5400, 780, 3720, 4590, 0.56))
panel("DH", [(L2, +1)], (0.05, 0.35, 0.42), (0.02, 0.08, 0.14), "DHIL.png", *fit(3240, 3678, 450, 2010, 1650, 0.86))

# white dividers
for k, xm in enumerate((L1, L2)):
    poly_mask(f"TS_LineMask{k}", bolt_edge(xm, BOLT_L), closed=False, border=LINE_W)   # thin bolt line
    B.add(f"TS_Line{k}", "Background", FMT + [inp("TopLeftRed", LINE_COL[0]), inp("TopLeftGreen", LINE_COL[1]),
                                              inp("TopLeftBlue", LINE_COL[2]),
                                              inp("EffectMask", src=f"TS_LineMask{k}", out="Mask")])
    add_merge(f"TS_LineM{k}", f"TS_Line{k}")


def title(name, s, x, y, size, col, out_col, thick, angle=0):
    def txt(n, c):
        B.add(n, "TextPlus", FMT + [
            inp("StyledText", f'"{s}"'), inp("Font", '"Open Sans MiSans Thai"'), inp("Style", '"Bold"'),
            inp("Size", size), inp("Center", f"{{ {x}, {y} }}"), inp("Angle", angle),
            inp("Red1", c[0]), inp("Green1", c[1]), inp("Blue1", c[2])])
    # outline: same text in the stroke colour, grown with ErodeDilate, plus a soft dark shadow under it
    txt(name + "O", out_col)
    B.add(name + "Grow", "ErodeDilate", [inp("Input", src=name + "O"), inp("Filter", 3), inp("XAmount", thick)])
    B.add(name + "Sh", "Transform", [inp("Input", src=name + "Grow"), inp("Center", "{ 0.506, 0.49 }")])
    B.add(name + "ShB", "BrightnessContrast", [inp("Input", src=name + "Sh"), inp("Gain", 0), inp("Alpha", 1)])
    B.add(name + "ShBl", "Blur", [inp("Input", src=name + "ShB"), inp("XBlurSize", 8)])
    add_merge(name + "ShM", name + "ShBl", [inp("Blend", 0.7)])
    add_merge(name + "OM", name + "Grow")
    txt(name, col)
    add_merge(name + "M", name)


# title: the user's own TT_* title nodes copied from the Aha vs Pearl thumbnail (injected after _write)
add_merge("TS_TitleM1", "TT_Finish")
add_merge("TS_TitleM2", "TT_Finish_1")
# move the ribbon from bottom-left to top-left and tilt it so it rises to the right (user's Canva sketch)
B.add("TS_RibbonXf", "Transform", [inp("Input", src="RF_Finish"), inp("Pivot", "{ 0.16, 0.11 }"),
                                   inp("Center", "{ 0.5, 1.25 }"), inp("Angle", 11)])
add_merge("TS_RibbonM", "TS_RibbonXf")   # "Theory Crafting" ribbon, copied from Aha vs Pearl

B.add("TS_BoardOver", "Merge", [inp("Background", src=last), inp("Foreground", src="TS_Canvas"),
                                inp("Blend", 0), inp("PerformDepthMerge", 0)])
B._write(BASE, OUT)

# ---- inject TT_* title nodes from the reference comp, with new text
import re  # noqa: E402
from board_lib import match_brace  # noqa: E402
REF = os.path.join(os.path.dirname(OUT), "ref_ahapearl_2.comp")
LINE2_SHIFT = 0.06
LINE1, LINE2 = "Extra Eidolon", "กดให้ใครดี?"
ref = open(REF, encoding="utf-8", errors="replace").read()
blocks = []
for m in re.finditer(r"\n\t\t((?:TT_|RF_|TCLeft_)\w+) = [\w.]+ \{", ref):
    i = ref.index("{", m.end() - 1)
    blocks.append(ref[m.start() + 1:match_brace(ref, i) + 1] + ",\n")
tt = "".join(blocks)
for tool, txt in (("TT_White", LINE1), ("TT_White_1", LINE2)):
    tt = re.sub(r"(\t\t" + tool + r' = TextPlus \{.*?StyledText = Input \{ Value = )"[^"]*"',
                lambda q, t=txt: q.group(1) + '"' + t + '"', tt, count=1, flags=re.S)
# line 2 ("กดให้ใครดี?") a bit to the left (user)
tt = re.sub(r"(		TT_Place_1 = Transform \{.*?Center = Input \{ Value = \{ )[\d.]+",
            lambda q: q.group(1) + str(0.484375 - LINE2_SHIFT), tt, count=1, flags=re.S)
comp = open(OUT, encoding="utf-8").read()
ti = comp.index("\tTools = {")
te = match_brace(comp, comp.index("{", ti))
comp = comp[:te] + tt + comp[te:]
open(OUT, "w", encoding="utf-8", newline="\n").write(comp)
print("TT tools injected:", len(blocks))
