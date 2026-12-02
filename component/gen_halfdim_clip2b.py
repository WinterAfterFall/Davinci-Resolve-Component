"""Right-half dim + text for the Yao Guang part of clip 2 (Pearl Ult guide), as a pasteable .setting.

Replaces the popup's last state (the popup clip was cut at its close, 2026-10-23). The second
Adjustment Clip keeps the original comp time base, so times use F() from gen_popup_clip2.py.
After pasting: HD_Over.Background <- MediaIn1, MediaOut1.Input <- HD_Over.

usage: python gen_halfdim_clip2b.py <out.setting>
"""
import math
import sys

CLIP_START, FPS = 68.35, 60
FONT = "Open Sans Sukhumvit"
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)


# the second V2 clip was replaced by a fresh Adjustment Clip starting at the popup close
# (timeline 1:02:36.27), so its comp time 0 is CLIP_START here
CLIP_START = 155.6 + 40 / FPS


def F(t):
    return max(int(round((t - CLIP_START) * FPS)), 0)


START = 0                   # first frame of this clip
END = F(202.2)              # where the old popup closed
X = 0.835                   # centre of the right third (user, 2026-10-23: 1/3 not 1/2)
DIM_ALPHA = 0.75
NAVY = (0.031, 0.157, 0.318)   # user 2026-10-24: blended navy instead of black


def clamp(e):
    return f"min(max({e},0),1)"


fade_out = clamp(f"({END}-time)/30")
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
chain = []


def merge(src, blend_expr, name=None):
    m = name or f"{src}_M"
    ins = [inp("Foreground", src=src), inp("Blend", 0, blend_expr), inp("PerformDepthMerge", 0)]
    if chain:
        ins.insert(0, inp("Background", src=chain[-1]))
    tools.append((m, "Merge", ins))
    chain.append(m)


# shading copied from gen_clipcallback.text_style(): dark-navy depth shadow + soft black drop shadow
# toward the lower right (27 deg), outline kept but off
STROKE = (0.023529411764706, 0.078431372549020, 0.164705882352941)  # #06142A


def off(dist, angle=27):
    return "{ %.4f, %.4f }" % (dist * math.cos(math.radians(angle)), -dist * math.sin(math.radians(angle)))


def text_style():
    k = STROKE
    return [
        inp("Enabled2", 0), inp("Name2", '"Outline (off)"'), inp("Thickness2", 0.02),
        inp("Red2", k[0]), inp("Green2", k[1]), inp("Blue2", k[2]), inp("Alpha2", 1),
        inp("Enabled3", 1), inp("Name3", '"Depth"'), inp("Offset3", off(0.035)),
        inp("SoftnessX3", 0), inp("SoftnessY3", 0),
        inp("Red3", k[0]), inp("Green3", k[1]), inp("Blue3", k[2]), inp("Alpha3", 1),
        inp("Enabled4", 1), inp("Name4", '"Soft Shadow"'), inp("ElementShape4", 0), inp("PriorityBack4", 5),
        inp("Offset4", off(0.06)), inp("SoftnessX4", 8), inp("SoftnessY4", 8),
        inp("Red4", 0), inp("Green4", 0), inp("Blue4", 0), inp("Alpha4", 0.35),
    ]


def text(name, s, y, size, color, at):
    s = s.replace("\n", "\\n")
    tools.append((name, "TextPlus", FRAME + [
        inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'),
        inp("Size", size), inp("Center", f"{{ {X}, {y} }}"), inp("LineSpacing", 1.1),
        inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2])] + text_style()))
    merge(name, clamp(f"(time-{F(at)})/15") + "*" + fade_out)


# dim: navy, right ~1/3 of the frame; wide soft edge so the left side fades out (right edge is off-screen)
tools.append(("HD_DimMask", "RectangleMask", [
    inp("Filter", 'FuID { "Fast Gaussian" }'), inp("MaskWidth", 1920), inp("MaskHeight", 1080),
    inp("PixelAspect", "{ 1, 1 }"), inp("UseFrameFormatSettings", 1), inp("ClippingMode", 'FuID { "None" }'),
    inp("SoftEdge", 0.15), inp("Center", "{ 0.86, 0.5 }"), inp("Width", 0.42), inp("Height", 1.2)]))
tools.append(("HD_Dim", "Background", FRAME + [
    inp("EffectMask", src="HD_DimMask", out="Mask"),
    inp("TopLeftRed", NAVY[0]), inp("TopLeftGreen", NAVY[1]), inp("TopLeftBlue", NAVY[2]),
    inp("TopLeftAlpha", DIM_ALPHA)]))
# HD_Over takes the footage as Background after pasting; everything else stacks on it
merge("HD_Dim", clamp(f"(time-{START})/20") + "*" + fade_out, name="HD_Over")

# Thai lines broken at phrase boundaries so every line fits the ~0.3-wide column
text("HD_Head", "Yao Guang", 0.82, 0.05, GOLD, 155.6)
text("HD_L1", "พลังงานเต็ม 180 หน่วย", 0.70, 0.036, WHITE, 157.0)   # user timing 2:40 on the old timeline (5 s gap in 2.mp4, closed 2026-10-24) = SRT 155-158
text("HD_L2", "1 Extra Turn ได้พลังงาน\nสูงสุด ~37 (≈ 1/4)", 0.57, 0.03, WHITE, 163.0)   # user timing 2:48 on the old timeline = SRT 163 ("37 หน่วย")
text("HD_L3", "ต้องได้อัลติ Pearl ~4 ครั้ง\nถึงอัลติได้ 1 ครั้ง", 0.42, 0.032, GOLD, 171.6)
text("HD_L4", "ที่รู้สึกว่า 1 ต่อ 1\nเพราะ Yao Guang\nสะสมเองมาแล้ว ~75%", 0.25, 0.028, WHITE, 182.4)

body = ""
for k, (name, ttype, inputs) in enumerate(tools):
    lines = "\n".join("\t\t\t\t" + i for i in inputs)
    body += (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n\t\t\tInputs = {{\n{lines}\n\t\t\t}},\n"
             f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {(k % 2) * 110}, {(k // 2) * 50} }} }},\n\t\t}},\n")
open(sys.argv[1], "w", encoding="utf-8", newline="\n").write("{\n\tTools = ordered() {\n" + body + "\t},\n}\n")
print("tools", len(tools), "last", chain[-1])
