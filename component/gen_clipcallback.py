"""Generate ClipCallback.setting (Fusion Group) for WAF guide videos.

Old-clip callback: footage blurs + desaturates, the cover reveals from the centre
with a gold line and title, then slides left, then one centred multi-line text writes on with Text+'s own
Write On while the right half darkens, then everything leaves.
All timing is expression-driven from CC_Ctrl (frames relative to T0), no keyframes.
"""
import math
import sys

GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)  # #E5B14A
FONT = "Open Sans Sukhumvit"  # merged Open Sans + Sukhumvit Set Thai (Downloads\OpenSansSukhumvit)
TITLE_SIZE = 0.09
LINE_SIZE = 0.085
LINE_SPACING = 1.3
INTRO = 2  # intro animation length multiplier
STROKE_ANGLE = 27  # degrees below horizontal: stroke, depth and soft shadow all lean to the lower right
STROKE = (0.023529411764706, 0.078431372549020, 0.164705882352941)  # #06142A dark navy


def text_style():
    """Stroke + depth for Text+: element 2 = outline, 3 = hard depth shadow, 4 = soft drop shadow.
    Element defaults measured on Resolve 21 Text+: 2 'Red Outline' (Thickness 0.02, priority 7),
    3 'Black Shadow' (Offset 0.05,-0.05, Softness 5, priority 6), 4 'Blue Border' (ElementShape 2)."""
    s = STROKE

    def off(dist):  # offset toward the lower right at STROKE_ANGLE below horizontal
        return "{ %.4f, %.4f }" % (dist * math.cos(math.radians(STROKE_ANGLE)),
                                   -dist * math.sin(math.radians(STROKE_ANGLE)))

    return [
        # Reference look ("Robin Summer" sample): white fill + crisp dark shadow just off the lower right,
        # no visible outline. The outline is kept but off, so it can be switched on in Shading.
        inp("Enabled2", 0), inp("Name2", '"Outline (off)"'), inp("Thickness2", 0.02),
        inp("Red2", s[0]), inp("Green2", s[1]), inp("Blue2", s[2]), inp("Alpha2", 1),
        inp("Enabled3", 1), inp("Name3", '"Depth"'), inp("Offset3", off(0.035)),
        inp("SoftnessX3", 0), inp("SoftnessY3", 0),
        inp("Red3", s[0]), inp("Green3", s[1]), inp("Blue3", s[2]), inp("Alpha3", 1),
        inp("Enabled4", 1), inp("Name4", '"Soft Shadow"'), inp("ElementShape4", 0), inp("PriorityBack4", 5),
        inp("Offset4", off(0.06)), inp("SoftnessX4", 8), inp("SoftnessY4", 8),
        inp("Red4", 0), inp("Green4", 0), inp("Blue4", 0), inp("Alpha4", 0.35),
    ]


def clamp(expr):
    return f"min(max({expr},0),1)"


def ease_out(p):
    return f"1-(1-{p})*(1-{p})*(1-{p})"


# ---- CC_Ctrl user controls: (id, name, default, min, max, integer, page, expression)
ctrl = [
    ("T0", "Start frame (cover appears)", 840, 0, 5000, True, "Timing", None),
    ("MoveAt", "Slide left at (frames after start)", 144, 0, 1200, True, "Timing", None),
]
ctrl += [
    ("WriteAt", "Write-on starts at (frames after start)", 180, 0, 5000, True, "Timing", None),
    ("WriteDur", "Write-on length (frames)", 300, 1, 3000, True, "Timing", None),
    ("OutAt", "Leave at (frames after start)", 900, 0, 6000, True, "Timing", None),
    ("BlurMax", "Footage blur", 40, 0, 100, False, "Look", None),
    ("SatMin", "Footage saturation when focused", 0.4, 0, 1, False, "Look", None),
    ("ConMin", "Footage contrast change", -0.15, -1, 1, False, "Look", None),
    ("CoverW", "Cover width (of frame)", 0.36, 0.1, 0.8, False, "Layout", None),
    ("CoverY", "Cover centre Y", 0.54, 0, 1, False, "Layout", None),
    ("CoverAspect", "Cover height / width (0.5625 = 16:9)", 0.5625, 0.1, 2, False, "Layout", None),
    ("CoverRadius", "Cover corner roundness", 0.12, 0, 0.5, False, "Look", None),
    ("MoveX", "Cover block X after slide", 0.27, 0, 1, False, "Layout", None),
    ("MoveScale", "Cover block scale after slide", 0.85, 0.3, 1.5, False, "Layout", None),
    ("TextX", "Text centre X", 0.72, 0, 1, False, "Layout", None),
    ("TextY", "Text centre Y", 0.5, 0, 1, False, "Layout", None),
    ("DimMax", "Right-half darken at full write-on", 0.45, 0, 1, False, "Look", None),
    ("DimSoft", "Right-half darken edge softness", 0.12, 0, 0.5, False, "Look", None),
]
# computed progress values (page Calc). time = comp frame.
# Built-in durations are written in 60 fps frames and scaled by FPS/60, so a comp that counts in
# source frames (e.g. a 30 fps clip on a 60 fps timeline) keeps the same real-time speed.
ctrl.insert(0, ("FPS", "Comp frame rate (30 if the clip's comp counts 30 fps)", 60, 1, 120, False, "Timing", None))


def f60(n):
    return f"{n}*FPS/60"


calc = {
    # intro (blur in, cover, gold line, title) at INTRO x the first design; 2x since 2026-10-22
    "pBlurIn": clamp(f"(time-T0+{f60(6 * INTRO)})/({f60(30 * INTRO)})"),
    "pBlurOut": clamp(f"(time-T0-OutAt-{f60(12)})/({f60(30)})"),
    "pCover": clamp(f"(time-T0-{f60(6 * INTRO)})/({f60(21 * INTRO)})"),
    "pLine": clamp(f"(time-T0-{f60(21 * INTRO)})/({f60(15 * INTRO)})"),
    "pTitle": clamp(f"(time-T0-{f60(30 * INTRO)})/({f60(15 * INTRO)})"),
    "pMove": clamp(f"(time-T0-MoveAt)/({f60(36)})"),
    "pOut": clamp(f"(time-T0-OutAt)/({f60(24)})"),
}
calc["pWrite"] = clamp("(time-T0-WriteAt)/WriteDur")
calc.update({
    "eBlur": f"({ease_out('pBlurIn')})*(1-pBlurOut*pBlurOut*(3-2*pBlurOut))",
    "eCover": ease_out("pCover"),
    "eLine": ease_out("pLine"),
    "eTitle": ease_out("pTitle"),
    "eMove": "iif(pMove<0.5, 4*pMove*pMove*pMove, 1-(2-2*pMove)*(2-2*pMove)*(2-2*pMove)/2)",
    "eOut": "pOut*pOut*(3-2*pOut)",
})
# the right half darkens along with the write-on (smoothstep), and lifts again with the exit
calc["eDim"] = "pWrite*pWrite*(3-2*pWrite)*(1-pOut)"
for k, e in calc.items():
    ctrl.append((k, k, 0, 0, 1, False, "Calc", e))


def num(v):
    return repr(float(v)) if not isinstance(v, int) else str(v)


def uc_entry(c):
    cid, name, dflt, mn, mx, integer, page, _ = c
    return (f'{cid} = {{ LINKID_DataType = "Number", INPID_InputControl = "SliderControl", '
            f'INP_Integer = {"true" if integer else "false"}, INP_Default = {num(dflt)}, '
            f'INP_MinScale = {num(mn)}, INP_MaxScale = {num(mx)}, ICS_ControlPage = "{page}", '
            f'LINKS_Name = "{name}" }}')


def inp(name, value=None, expr=None, src=None, srcout="Output"):
    if src:
        return f'{name} = Input {{ SourceOp = "{src}", Source = "{srcout}", }},'
    parts = []
    if value is not None:
        parts.append(f"Value = {value},")
    if expr is not None:
        parts.append(f'Expression = "{expr}",')
    return f"{name} = Input {{ {' '.join(parts)} }},"


FRAME_INPUTS = [
    inp("GlobalOut", 108000), inp("Width", 1920), inp("Height", 1080),
    inp("UseFrameFormatSettings", 1), inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }'),
]
MASK_INPUTS = [
    inp("Filter", 'FuID { "Fast Gaussian" }'), inp("MaskWidth", 1920), inp("MaskHeight", 1080),
    inp("PixelAspect", "{ 1, 1 }"), inp("UseFrameFormatSettings", 1), inp("ClippingMode", 'FuID { "None" }'),
]

tools = []  # (name, type, inputs list, pos, extra)


def tool(name, ttype, inputs, pos, extra=""):
    tools.append((name, ttype, inputs, pos, extra))


C = "CC_Ctrl"
# --- control holder + transparent canvas
ctrl_inputs = list(FRAME_INPUTS) + [inp("TopLeftAlpha", 0)]
for c in ctrl:
    cid, _, dflt, *_rest = c
    expr = c[7]
    ctrl_inputs.append(inp(cid, num(dflt), expr))
tool(C, "Background", ctrl_inputs, (0, -200),
     "UserControls = ordered() {\n" + ",\n".join("\t\t\t\t\t\t\t" + uc_entry(c) for c in ctrl) + "\n\t\t\t\t\t\t}")

# --- footage: blur + tone, over transparent canvas so an unplugged input still works
tool("CC_Blur", "Blur", [inp("XBlurSize", 0, f"{C}.BlurMax*{C}.eBlur")], (0, -100))
tool("CC_Tone", "BrightnessContrast", [
    inp("Input", src="CC_Blur"),
    inp("Saturation", 1, f"1-(1-{C}.SatMin)*{C}.eBlur"),
    inp("Contrast", 0, f"{C}.ConMin*{C}.eBlur"),
], (110, -100))
tool("CC_Base", "Merge", [
    inp("Background", src=C), inp("Foreground", src="CC_Tone"), inp("PerformDepthMerge", 0),
], (220, -100))

# --- cover block (centre layout, moved later by CC_Move)
tool("CC_CoverMask", "RectangleMask", list(MASK_INPUTS) + [
    inp("Center", "{ 0.5, 0.54 }", f"Point(0.5, {C}.CoverY)"),
    inp("Width", 0, f"{C}.CoverW*{C}.eCover"),
    # cover height from CoverAspect, not from the image: this mask feeds CC_CoverPlace, so it must
    # not read CC_CoverPlace (that would be an expression cycle). Mask Height is in frame-height units.
    inp("Height", 1, f"{C}.CoverW*{C}.CoverAspect*16/9"),
    inp("CornerRadius", 0.12, f"{C}.CoverRadius"),
], (0, 0))
tool("CC_CoverPlace", "Merge", [
    inp("EffectMask", src="CC_CoverMask", srcout="Mask"),
    inp("Background", src=C),
    inp("Center", "{ 0.5, 0.54 }", f"Point(0.5, {C}.CoverY)"),
    inp("Size", 1, f"{C}.CoverW*Background.Width/Foreground.Width"),
    inp("PerformDepthMerge", 0),
    inp("HalfH", 0.18, "Foreground.Height*Size/Background.Height/2"),
], (110, 0),
    "UserControls = ordered() {\n\t\t\t\t\t\t\t"
    'HalfH = { LINKID_DataType = "Number", INPID_InputControl = "SliderControl", INP_Integer = false, INP_Default = 0, '
    'INP_MinScale = 0, INP_MaxScale = 1, ICS_ControlPage = "Controls", LINKS_Name = "Cover half height (auto)" }'
    "\n\t\t\t\t\t\t}")
tool("CC_GoldLineMask", "RectangleMask", list(MASK_INPUTS) + [
    inp("Center", "{ 0.5, 0.338 }", f"Point(0.5, {C}.CoverY-CC_CoverPlace.HalfH-0.022)"),
    inp("Width", 0, f"{C}.CoverW*0.8*{C}.eLine"),
    inp("Height", 0.0025),
], (0, 66))
tool("CC_GoldLine", "Background", list(FRAME_INPUTS) + [
    inp("EffectMask", src="CC_GoldLineMask", srcout="Mask"),
    inp("TopLeftRed", GOLD[0]), inp("TopLeftGreen", GOLD[1]), inp("TopLeftBlue", GOLD[2]),
], (110, 66))
tool("CC_CoverM1", "Merge", [
    inp("Background", src="CC_CoverPlace"), inp("Foreground", src="CC_GoldLine"), inp("PerformDepthMerge", 0),
], (220, 66))
tool("CC_Title", "TextPlus", list(FRAME_INPUTS) + [
    inp("StyledText", '"Guide Pearl"'),
    inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'), inp("Size", TITLE_SIZE),
    inp("VerticalTopCenterBottom", -1),
    inp("Center", "{ 0.5, 0.3 }", f"Point(0.5, {C}.CoverY-CC_CoverPlace.HalfH-0.05-0.015*(1-{C}.eTitle))"),
] + text_style(), (110, 132))
tool("CC_CoverM2", "Merge", [
    inp("Background", src="CC_CoverM1"), inp("Foreground", src="CC_Title"),
    inp("Blend", 0, f"{C}.eTitle"), inp("PerformDepthMerge", 0),
], (220, 132))
tool("CC_Move", "Transform", [
    inp("Input", src="CC_CoverM2"),
    inp("Center", "{ 0.5, 0.5 }", f"Point(0.5+({C}.MoveX-0.5)*{C}.eMove, 0.5)"),
    inp("Pivot", "{ 0.5, 0.5 }", f"Point(0.5, {C}.CoverY-0.04)"),
    inp("Size", 1, f"1-(1-{C}.MoveScale)*{C}.eMove"),
], (330, 132))

# --- right-half darken (black layer, opacity via Merge Blend so nothing is added when it is 0)
tool("CC_DimMask", "RectangleMask", list(MASK_INPUTS) + [
    inp("Center", "{ 0.78, 0.5 }", f"Point(0.78+{C}.DimSoft/2, 0.5)"),
    inp("Width", 0.56), inp("Height", 1.2),
    inp("SoftEdge", 0.12, f"{C}.DimSoft"),
], (0, 280))
tool("CC_DimFill", "Background", list(FRAME_INPUTS) + [
    inp("EffectMask", src="CC_DimMask", srcout="Mask"),
    inp("TopLeftRed", 0), inp("TopLeftGreen", 0), inp("TopLeftBlue", 0), inp("TopLeftAlpha", 1),
], (110, 280))
tool("CC_OverDim", "Merge", [
    inp("Background", src="CC_Base"), inp("Foreground", src="CC_DimFill"),
    inp("Blend", 0, f"{C}.DimMax*{C}.eDim"), inp("PerformDepthMerge", 0),
], (220, 280))

# --- one multi-line text, centred in the right half, revealed by Text+'s own Write On (End 0 -> 1)
tool("CC_Text", "TextPlus", list(FRAME_INPUTS) + [
    inp("StyledText", r'"Text line 1\nText line 2\nText line 3"'),  # \n stays escaped: a raw newline breaks the paste
    inp("Font", f'"{FONT}"'), inp("Style", '"Bold"'), inp("Size", LINE_SIZE),
    inp("LineSpacing", LINE_SPACING),
    inp("Center", "{ 0.72, 0.5 }", f"Point({C}.TextX, {C}.TextY)"),
    inp("End", 0, f"{C}.pWrite"),
] + text_style(), (110, 346))

# --- final assembly
tool("CC_OverText", "Merge", [
    inp("Background", src="CC_OverDim"), inp("Foreground", src="CC_Text"),
    inp("Blend", 1, f"1-{C}.eOut"), inp("PerformDepthMerge", 0),
], (440, 346))
tool("CC_Out", "Merge", [
    inp("Background", src="CC_OverText"), inp("Foreground", src="CC_Move"),
    inp("Blend", 1, f"1-{C}.eOut"), inp("PerformDepthMerge", 0),
], (550, 346))

# --- published inputs
pub = [
    ("MainInput1", "CC_Blur", "Input", "Footage", None),
    ("MainInput2", "CC_CoverPlace", "Foreground", "Cover image", None),
]
n = 1
def add_pub(src, source, name, dflt=None):
    global n
    pub.append((f"Input{n}", src, source, name, dflt))
    n += 1

add_pub("CC_Title", "StyledText", "Title")
add_pub("CC_Text", "StyledText", "Text")
for c in ctrl:
    if c[6] == "Calc":
        continue
    add_pub(C, c[0], c[1], c[2])
add_pub("CC_Title", "Size", "Title size", TITLE_SIZE)
add_pub("CC_Text", "Size", "Text size", LINE_SIZE)
add_pub("CC_Text", "LineSpacing", "Text line spacing", LINE_SPACING)

out = []
w = out.append
w("{")
w("\tTools = ordered() {")
w("\t\tClipCallback = GroupOperator {")
w("\t\t\tCtrlWZoom = false,")
w("\t\t\tNameSet = true,")
w("\t\t\tInputs = ordered() {")
for key, src, source, name, dflt in pub:
    d = f"\n\t\t\t\t\tDefault = {num(dflt)}," if dflt is not None else ""
    w(f'\t\t\t\t{key} = InstanceInput {{\n\t\t\t\t\tSourceOp = "{src}",\n\t\t\t\t\tSource = "{source}",\n\t\t\t\t\tName = "{name}",{d}\n\t\t\t\t}},')
w("\t\t\t},")
w("\t\t\tOutputs = {")
w('\t\t\t\tMainOutput1 = InstanceOutput {\n\t\t\t\t\tSourceOp = "CC_Out",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}')
w("\t\t\t},")
w("\t\t\tViewInfo = GroupInfo {\n\t\t\t\tPos = { 0, 0 },\n\t\t\t\tFlags = {\n\t\t\t\t\tAllowPan = false,\n\t\t\t\t\tConnectedSnap = true,\n\t\t\t\t\tAutoSnap = true,\n\t\t\t\t\tRemoveRouters = true\n\t\t\t\t},\n\t\t\t\tSize = { 716, 760, 358, 24 },\n\t\t\t\tDirection = \"Horizontal\",\n\t\t\t\tPipeStyle = \"Direct\",\n\t\t\t\tScale = 1,\n\t\t\t\tOffset = { 0, 0 }\n\t\t\t},")
w("\t\t\tTools = ordered() {")
for i, (name, ttype, inputs, pos, extra) in enumerate(tools):
    w(f"\t\t\t\t{name} = {ttype} {{")
    w("\t\t\t\t\tNameSet = true,")
    w("\t\t\t\t\tInputs = {")
    for line in inputs:
        w("\t\t\t\t\t\t" + line)
    w("\t\t\t\t\t},")
    w(f"\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {pos[0]}, {pos[1]} }} }},")
    if extra:
        w("\t\t\t\t\t" + extra)
    w("\t\t\t\t}" + ("," if i < len(tools) - 1 else ""))
w("\t\t\t},")
w("\t\t}")
w("\t},")
w('\tActiveTool = "ClipCallback"')
w("}")

with open(sys.argv[1], "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(out) + "\n")
print("tools", len(tools), "published", len(pub))
