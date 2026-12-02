"""Generate SplitThumb.setting: a split-screen (diagonal VS) YouTube thumbnail as a Fusion Group.

Left background + left character on one side of a tilted split, right background + right character on
the other, a white split line, and a big title with a black stroke and soft shadow on top.

Image ports (connect from outside the Group):
  MainInput1 Left BG, MainInput2 Right BG, MainInput3 Left Character, MainInput4 Right Character
Output: MainOutput1. Frame: 1280x720 (YouTube thumbnail); every canvas also follows the comp format.

usage: python -I gen_split_thumb.py [out.setting]
"""
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "SplitThumb.setting"
W, H = 1280, 720
ASPECT = W / H
FONT = "Open Sans Sukhumvit"

tools = []          # (name, type, [input lines], (x, y), extra block text)


def inp(name, value=None, expr=None, src=None, out="Output"):
    if src:
        return f'{name} = Input {{ SourceOp = "{src}", Source = "{out}", }},'
    parts = []
    if value is not None:
        parts.append(f"Value = {value},")
    if expr is not None:
        parts.append(f'Expression = "{expr}",')
    return f"{name} = Input {{ {' '.join(parts)} }},"


FRAME = [inp("Width", W), inp("Height", H), inp("UseFrameFormatSettings", 1),
         inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }')]
MASK = [inp("Filter", 'FuID { "Fast Gaussian" }'), inp("MaskWidth", W), inp("MaskHeight", H),
        inp("PixelAspect", "{ 1, 1 }"), inp("UseFrameFormatSettings", 1), inp("ClippingMode", 'FuID { "None" }')]


def add(name, ttype, inputs, pos, extra=""):
    tools.append((name, ttype, inputs, pos, extra))


C = 110   # one node column
R = 33    # one node row

# ---------------------------------------------------------------- split control + masks
SPLIT_UC = """
					UserControls = ordered() {
						SplitX = { LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Integer = false, INP_Default = 0.5, INP_MinScale = 0, INP_MaxScale = 1, ICS_ControlPage = "Controls", LINKS_Name = "Split X" },
						Tilt = { LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Integer = false, INP_Default = -10, INP_MinScale = -45, INP_MaxScale = 45, ICS_ControlPage = "Controls", LINKS_Name = "Split Tilt (deg)" },
						LineWidth = { LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Integer = false, INP_Default = 0.008, INP_MinScale = 0, INP_MaxScale = 0.05, ICS_ControlPage = "Controls", LINKS_Name = "Line Width" }
					},"""
# rect 2 frame-widths wide whose RIGHT edge passes through (SplitX, 0.5), rotated by Tilt
rad = "(Tilt*pi/180)"
add("ST_SplitMask", "RectangleMask", MASK + [
    inp("Center", "{ -0.5, 0.5 }", f"Point(SplitX-cos({rad}), 0.5-{ASPECT:.6f}*sin({rad}))"),
    inp("Width", 2), inp("Height", 3), inp("Angle", -10, "Tilt"),
    inp("SplitX", 0.5), inp("Tilt", -10), inp("LineWidth", 0.008)], (2 * C, -R), SPLIT_UC)
add("ST_RightMask", "RectangleMask", MASK + [
    inp("Center", "{ -0.5, 0.5 }", "ST_SplitMask.Center"), inp("Width", 2), inp("Height", 3),
    inp("Angle", -10, "ST_SplitMask.Angle"), inp("Invert", 1)], (3 * C, -R))
add("ST_LineMask", "RectangleMask", MASK + [
    inp("Center", "{ 0.5, 0.5 }", "Point(ST_SplitMask.SplitX, 0.5)"),
    inp("Width", 0.008, "ST_SplitMask.LineWidth"), inp("Height", 3),
    inp("Angle", -10, "ST_SplitMask.Tilt")], (4 * C, -2 * R))

# ---------------------------------------------------------------- main line (y = 0)
add("ST_Canvas", "Background", FRAME + [inp("TopLeftRed", 0), inp("TopLeftGreen", 0), inp("TopLeftBlue", 0)],
    (0, 0))
add("ST_RightBGM", "Merge", [inp("Background", src="ST_Canvas"), inp("Foreground", src="ST_RBGBlur"),
                             inp("Size", 0.8), inp("PerformDepthMerge", 0)], (C, 0))
add("ST_LeftBGM", "Merge", [inp("Background", src="ST_RightBGM"), inp("Foreground", src="ST_LBGBlur"),
                            inp("Size", 0.8),
                            inp("EffectMask", src="ST_SplitMask", out="Mask"), inp("PerformDepthMerge", 0)], (2 * C, 0))
add("ST_RightCharM", "Merge", [inp("Background", src="ST_LeftBGM"), inp("Foreground", src="ST_LoadRight"),
                               inp("Center", "{ 0.75, 0.47 }"), inp("Size", 0.6),
                               inp("EffectMask", src="ST_RightMask", out="Mask"), inp("PerformDepthMerge", 0)], (3 * C, 0))
add("ST_LeftCharM", "Merge", [inp("Background", src="ST_RightCharM"), inp("Foreground", src="ST_LoadLeft"),
                              inp("Center", "{ 0.25, 0.47 }"), inp("Size", 0.67),
                              inp("EffectMask", src="ST_SplitMask", out="Mask"), inp("PerformDepthMerge", 0)], (4 * C - 1, 0))
add("ST_Line", "Background", FRAME + [inp("EffectMask", src="ST_LineMask", out="Mask"),
                                      inp("TopLeftRed", 1), inp("TopLeftGreen", 1), inp("TopLeftBlue", 1)], (5 * C, -R))
add("ST_LineM", "Merge", [inp("Background", src="ST_LeftCharM"), inp("Foreground", src="ST_Line"),
                          inp("PerformDepthMerge", 0)], (5 * C, 0))

# ---------------------------------------------------------------- title component (above ST_Out)
X = 11 * C
add("ST_Title", "TextPlus", FRAME + [
    inp("StyledText", '"TITLE"'), inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'), inp("Size", 0.14),
    inp("Center", "{ 0.5, 0.5 }"), inp("Red1", 1), inp("Green1", 1), inp("Blue1", 1)], (X - 5 * C, -5 * R))
add("ST_TitleStroke", "ErodeDilate", [inp("Input", src="ST_Title"), inp("XAmount", 0.012)], (X - 4 * C, -5 * R))
add("ST_StrokeColor", "Background", FRAME + [inp("EffectMask", src="ST_TitleStroke"),
                                             inp("TopLeftRed", 0), inp("TopLeftGreen", 0), inp("TopLeftBlue", 0)],
    (X - 3 * C, -5 * R))
add("ST_ShadowBlur", "Blur", [inp("Input", src="ST_StrokeColor"), inp("XBlurSize", 12)], (X - 2 * C, -5 * R))
add("ST_ShadowMove", "Transform", [inp("Input", src="ST_ShadowBlur"), inp("Center", "{ 0.506, 0.488 }")],
    (X - C, -5 * R))
add("ST_TCanvas", "Background", FRAME + [inp("TopLeftAlpha", 0)], (X, -6 * R))
add("ST_ShadowM", "Merge", [inp("Background", src="ST_TCanvas"), inp("Foreground", src="ST_ShadowMove"),
                            inp("Blend", 0.7), inp("PerformDepthMerge", 0)], (X, -5 * R))
add("ST_StrokeM", "Merge", [inp("Background", src="ST_ShadowM"), inp("Foreground", src="ST_StrokeColor"),
                            inp("PerformDepthMerge", 0)], (X, -4 * R))
add("ST_TextM", "Merge", [inp("Background", src="ST_StrokeM"), inp("Foreground", src="ST_Title"),
                          inp("PerformDepthMerge", 0)], (X, -3 * R))
add("ST_TitlePlace", "Transform", [inp("Input", src="ST_TextM"), inp("Center", "{ 0.5, 0.2 }"),
                                   inp("Angle", -3)], (X, -2 * R))
add("ST_Out", "Merge", [inp("Background", src="ST_LineM"), inp("Foreground", src="ST_TitlePlace"),
                        inp("PerformDepthMerge", 0)], (X, 0))

# ---------------------------------------------------------------- published controls
PUB = [  # (name shown, tool, input, default)
    ("Title", "ST_Title", "StyledText", None),
    ("Title Font", "ST_Title", "Font", None),
    ("Title Style", "ST_Title", "Style", None),
    ("Title Size", "ST_Title", "Size", 0.14),
    ("Title Position", "ST_TitlePlace", "Center", None),
    ("Title Angle", "ST_TitlePlace", "Angle", -3),
    ("Title Stroke Width", "ST_TitleStroke", "XAmount", 0.012),
    ("Split X", "ST_SplitMask", "SplitX", 0.5),
    ("Split Tilt (deg)", "ST_SplitMask", "Tilt", -10),
    ("Split Line Width", "ST_SplitMask", "LineWidth", 0.008),
    ("Left BG Position", "ST_LeftBGM", "Center", None),
    ("Left BG Size", "ST_LeftBGM", "Size", 0.8),
    ("Right BG Position", "ST_RightBGM", "Center", None),
    ("Right BG Size", "ST_RightBGM", "Size", 0.8),
    ("Left Character Position", "ST_LeftCharM", "Center", None),
    ("Left Character Size", "ST_LeftCharM", "Size", 0.67),
    ("Left Character Flip", "ST_LeftCharM", "FlipHoriz", 0),
    ("Right Character Position", "ST_RightCharM", "Center", None),
    ("Right Character Size", "ST_RightCharM", "Size", 0.6),
    ("Right Character Flip", "ST_RightCharM", "FlipHoriz", 0),
]
PORTS = [("MainInput1", "ST_LeftBGM", "Left BG"), ("MainInput2", "ST_RightBGM", "Right BG"),
         ("MainInput3", "ST_LeftCharM", "Left Character"), ("MainInput4", "ST_RightCharM", "Right Character")]

lines = ["{", "\tTools = ordered() {", "\t\tSplitThumb = GroupOperator {", "\t\t\tCtrlWZoom = false,",
         "\t\t\tNameSet = true,", "\t\t\tInputs = ordered() {"]
for port, tool, label in PORTS:
    lines += [f"\t\t\t\t{port} = InstanceInput {{", f'\t\t\t\t\tSourceOp = "{tool}",', '\t\t\t\t\tSource = "Foreground",',
              f'\t\t\t\t\tName = "{label}",', "\t\t\t\t},"]
for k, (label, tool, src, dflt) in enumerate(PUB, 1):
    lines += [f"\t\t\t\tInput{k} = InstanceInput {{", f'\t\t\t\t\tSourceOp = "{tool}",', f'\t\t\t\t\tSource = "{src}",',
              f'\t\t\t\t\tName = "{label}",'] + ([f"\t\t\t\t\tDefault = {dflt},"] if dflt is not None else []) + ["\t\t\t\t},"]
lines += ["\t\t\t},", "\t\t\tOutputs = {", "\t\t\t\tMainOutput1 = InstanceOutput {", '\t\t\t\t\tSourceOp = "ST_Out",',
          '\t\t\t\t\tSource = "Output",', "\t\t\t\t}", "\t\t\t},",
          "\t\t\tViewInfo = GroupInfo {", "\t\t\t\tPos = { 0, 0 },",
          "\t\t\t\tFlags = { AllowPan = false, ConnectedSnap = true, AutoSnap = true, RemoveRouters = true },",
          f"\t\t\t\tSize = {{ {X + 2 * C}, {7 * R + 40}, {(X + 2 * C) // 2}, 24 }},",
          '\t\t\t\tDirection = "Horizontal",', '\t\t\t\tPipeStyle = "Direct",', "\t\t\t\tScale = 1,",
          "\t\t\t\tOffset = { 0, 0 }", "\t\t\t},", "\t\t\tTools = ordered() {"]
for name, ttype, inputs, (x, y), extra in tools:
    lines += [f"\t\t\t\t{name} = {ttype} {{", "\t\t\t\t\tNameSet = true,", "\t\t\t\t\tInputs = {"]
    lines += ["\t\t\t\t\t\t" + i for i in inputs]
    lines += ["\t\t\t\t\t},", f"\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y - 7 * R} }} }},"]
    if extra:
        lines.append(extra.strip("\n"))
    lines.append("\t\t\t\t},")
lines += ["\t\t\t},", "\t\t},"]
# character images outside the Group (swap the file in a Loader to change who is shown)
IMG = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Thumbnail\\\\"
BGD = "E:\\\\Youtube\\\\Image\\\\hsr\\\\BG\\\\"
for name, f, y in (("ST_LoadLeft", IMG + "Pearl4.png", 0), ("ST_LoadRight", IMG + "Nihilux3.png", 33),
                   ("ST_LoadLBG", BGD + "ChatGPT Image Oct 29, 2026, 07_08_12 AM.png", -99),
                   ("ST_LoadRBG", BGD + "ChatGPT Image Oct 29, 2026, 08_02_07 AM.png", -66)):
    lines += [f"\t\t{name} = Loader {{", "\t\t\tNameSet = true,", "\t\t\tClips = {", "\t\t\t\tClip {",
              '\t\t\t\t\tID = "Clip1",', f'\t\t\t\t\tFilename = "{f}",', '\t\t\t\t\tFormatID = "PNGFormat",',
              "\t\t\t\t\tStartFrame = -1,", "\t\t\t\t\tLengthSetManually = true,", "\t\t\t\t\tTrimIn = 0,",
              "\t\t\t\t\tTrimOut = 0,", "\t\t\t\t\tExtendFirst = 0,", "\t\t\t\t\tExtendLast = 0,", "\t\t\t\t\tLoop = 1,",
              "\t\t\t\t\tAspectMode = 0,", "\t\t\t\t\tDepth = 0,", "\t\t\t\t\tTimeCode = 0,",
              # -1000000..1000000 here put the still at frame -1000000 only (characters vanished in Resolve)
              "\t\t\t\t\tGlobalStart = 0,", "\t\t\t\t\tGlobalEnd = 0", "\t\t\t\t}", "\t\t\t},",
              "\t\t\tInputs = {", "\t\t\t\tLoop = Input { Value = 1, },",
              "\t\t\t\tGlobalIn = Input { Value = 0, },", "\t\t\t\tGlobalOut = Input { Value = 0, },", "\t\t\t\tPostMultiplyByAlpha = Input { Value = 1, },",
              "\t\t\t},", f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ -330, {y} }} }},", "\t\t},"]
for name, src, y in (("ST_LBGBlur", "ST_LoadLBG", -99), ("ST_RBGBlur", "ST_LoadRBG", -66)):   # blurred BGs
    lines += [f"\t\t{name} = Blur {{", "\t\t\tNameSet = true,", "\t\t\tInputs = {",
              f'\t\t\t\tInput = Input {{ SourceOp = "{src}", Source = "Output", }},',
              "\t\t\t\tXBlurSize = Input { Value = 6, },", "\t\t\t},",
              f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ -220, {y} }} }},", "\t\t},"]
lines += ["\t},", "}", ""]
open(OUT, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("tools", len(tools), "->", OUT)
