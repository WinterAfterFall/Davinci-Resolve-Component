"""Clip 1 intro: diagonal 3-way split (V1 left, V3 centre, V2 right).
0-1 s: V3 full screen. 1-2 s: V3 right / V2 left. 2-3 s+: three slanted panels, each picture re-centred in its panel.
Each clip's own Fusion comp shifts its picture and masks it; lower tracks show through.

usage: python -I gen_split3_intro.py <dir with base_v1/2/3.comp>  -> split_v1/2/3.comp
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from board_lib import Board, inp, smooth, clamp, FRAME, MASK  # noqa: E402

D = sys.argv[1]
T1, T2, DUR = 45, 75, 15            # comp frames (clip comps run at the 30 fps source rate)
DX = 0.3                             # horizontal lean of a divider over the full height (width units)
ANG = math.degrees(math.atan2(DX * 1920, 1080))
NX, NY = math.cos(math.radians(ANG)), -math.sin(math.radians(ANG))  # right-hand normal (pixels)
HALF = 3000                          # half size of the big rect in pixels
S1 = smooth(clamp(f"(time-comp.RenderStart-{T1})/{DUR}"))
S2 = smooth(clamp(f"(time-comp.RenderStart-{T2})/{DUR}"))


def ph(a, b, c):
    """value that is a in phase 1, b in phase 2, c in phase 3."""
    return f"({a}+({b - a})*{S1}+({c - b})*{S2})"


def half_plane(B, name, xm, side, prev=None):
    """RectangleMask covering everything right (side=+1) or left (-1) of the divider whose
    mid-height x is the expression xm."""
    cx = f"(({xm})*1920+{side * HALF * NX})/1920"
    cy = (540 + side * HALF * NY) / 1080
    ins = MASK + [inp("Center", "{ 0.5, 0.5 }", f"Point({cx}, {cy})"),
                  inp("Width", 2 * HALF / 1920), inp("Height", 2 * HALF / 1080), inp("Angle", -ANG),
                  inp("SoftEdge", 0.0006)]
    if prev:
        ins += [inp("EffectMask", src=prev, out="Mask"), inp("PaintMode", 'FuID { "Minimum" }')]
    B.add(name, "RectangleMask", ins)
    return name


def build(tag, size, cx, masks, moves=(0, 0), comp_len=1117):
    B = Board(0, tag, comp_len)
    B.add(f"{tag}_Canvas", "Background", [inp("Width", 1920), inp("Height", 1080), inp("UseFrameFormatSettings", 0),
                                         inp("TopLeftAlpha", 0)])
    last = None
    for k, (xm, side) in enumerate(masks):
        last = half_plane(B, f"{tag}_Mask{k}", xm, side, last)
    ins = [inp("Background", src=f"{tag}_Canvas"), inp("Foreground", src="MediaIn1"), inp("PerformDepthMerge", 0),
           inp("Size", size), inp("Center", "{ 0.5, 0.5 }", f"Point({cx}, 0.5)")]
    if last:
        ins.append(inp("EffectMask", src=last, out="Mask"))
    B.add(f"{tag}_Merge", "Merge", ins)
    # motion blur: length follows the smoothstep speed of each move (moves = biggest x travel per phase)
    q1, q2 = clamp(f"(time-comp.RenderStart-{T1})/{DUR}"), clamp(f"(time-comp.RenderStart-{T2})/{DUR}")
    sp = f"(6*({q1}*(1-{q1})*{moves[0]}+{q2}*(1-{q2})*{moves[1]})/{DUR})"
    B.add(f"{tag}_BoardOver", "DirectionalBlur", [inp("Input", src=f"{tag}_Merge"), inp("Type", 0), inp("Angle", 0),
                                                 inp("Length", 0, f"{sp}*0.25"),
                                                 inp("Blend", 0, f"{sp} > 0.0005 and 1 or 0")])
    B._write(f"{D}/base_{tag.lower()}.comp", f"{D}/split_{tag.lower()}.comp")


# V3 (top): full -> right half -> centre panel
build("V3", 1.36, ph(0.5, 0.75, 0.5), [(ph(-0.5, 0.5, 0.28), +1), (ph(1.5, 1.5, 0.72), -1)], (1.0, 0.83))
# V2: hidden until phase 3, then the left panel (revealed by a mask edge sliding in from the left)
build("V2", 1.0, "0.14", [(ph(-0.5, -0.5, 0.28), -1)])
# V1 (bottom): left half in phase 2 (V2 hidden, V3 covers the right), right panel in phase 3
build("V1", 1.0, ph(0.25, 0.25, 0.86), [], (0, 0.61))
