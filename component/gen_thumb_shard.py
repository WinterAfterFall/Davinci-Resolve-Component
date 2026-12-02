"""Crystal Shard Collage thumbnail (Pearl guide): Planarcadia background, three glass shards
(Sparxie / SW / Yaoguang), Pearl in front, title text at the bottom.

Usage: python -I gen_thumb_shard.py <empty exported comp> <out.comp>
Frame 1280x720. Shard polygons are written in pixels (top-down) and converted to Fusion polyline
coordinates (X: -0.5..0.5 of width, Y: -0.5..0.5 of height, up positive; checked by render).
MiSans Thai has no "?" glyph, so "?" is its own Text+ in Sukhumvit Set.

node layout (resolve-basic): one main merge line at the bottom ending at MediaOut1; each component
sits above its main-line merge; inside a component merges stack in one column, layers enter from
the left on their row (mask -> source -> merge).
"""
import math
import sys

W, H = 1280, 720
IMG = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Thumbnail\\\\"
BG_FILE = "E:\\\\Youtube\\\\planarcadia-water-reflection-v0-8msiulljbybg1.png"

# ---- design -------------------------------------------------------------------------------
# Keep clear: bottom-right (YouTube duration badge) and bottom-left ("Theory Crafting" ribbon).
#
# Shatter (reference: HSR ultimate shatter): long wedges radiating from CRACK to past the frame,
# blue crystal seams on every ray, bright cores, a flare at the centre. Wedges either show a
# character, are filled with crystal, or show the background shifted a little (refraction).
CRACK = (470, 300)
RAYS = [-155, -118, -82, -45, -15, 15, 45, 80, 115, 150, 180]   # degrees, 0 = right, 90 = down
GAP, SEAM, CORE, TIP = 1.0, 1.8, 0.25, 16   # wedge inset, seam / core half-angles (deg), tip offset px
# wedge content by start ray: ("char", file, img scale, img centre px) | "crystal" | ("bg", dx, dy, size, src)
WEDGES = {
    -155: ("char", "Sp", IMG + "Sparxie2.png", 0.16, (162, 152)),
    -118: ("char", "YG", IMG + "YaoGuang.png", 0.13, (424, 114)),
    -82: ("char", "SW", IMG + "SW9992.png", 0.11, (651, 239)),
    -45: ("bg", 0.012, -0.010, 1.05, "B"),
    -15: ("bg", -0.010, 0.008, 1.07, "A"),
    15: "crystal",
    45: ("bg", 0.010, 0.012, 1.04, "B"),
    80: ("bg", -0.014, -0.006, 1.06, "A"),
    115: "crystal",
    150: ("bg", 0.008, -0.012, 1.05, "B"),
    180: ("bg", -0.012, 0.010, 1.06, "A"),
}
CRYSTAL_STOPS = [(0, (0.85, 0.97, 1, 1)), (0.12, (0.40, 0.80, 1, 0.95)),
                 (0.5, (0.12, 0.40, 0.95, 0.88)), (1, (0.05, 0.14, 0.55, 0.85))]
# Pearl: flipped, kept to a right-hand panel by a slanted soft mask (same idea as the first
# thumbnail's FlipHoriz + Rectangle1), with a crystal line along the panel's left edge.
PEARL = (IMG + "Pearl2.png", 0.19, (721, 380))
PEARL_PANEL = [(800, -10), (1290, -10), (1290, 730), (660, 730)]
PEARL_EDGE = [(796, -10), (806, -10), (666, 730), (656, 730)]
# Title, split in two groups placed apart. Each group: white Text+ lines around the frame centre,
# theme stroke = Background masked by the text + ErodeDilate (the user's OuterStroke idea),
# extrusion = the silhouette merged N times with a growing offset, perspective = CornerPositioner,
# then placed with a Merge (centre px, size).
GROUPS = [
    ("TA", [("ควรกด", 0.20, (600, 290), "MiSans Thai", "Heavy"),
            ("ท่าไม้ตาย", 0.24, (640, 430), "MiSans Thai", "Heavy")], ((330, 350), 0.9)),
    ("TB", [("ให้ใคร", 0.22, (610, 360), "MiSans Thai", "Heavy"),
            ("?", 0.22, (850, 345), "Sukhumvit Set", "Bold")], ((925, 545), 0.85)),  # MiSans Thai has no "?"
]
STROKE_COL = (0.32, 0.62, 1.0)      # Pearl theme (blue)
DEPTH_COL = (0.05, 0.13, 0.38)      # extrusion, darker theme
STROKE_W = 0.011                    # ErodeDilate XAmount
DEPTH = (8, (2.0, 2.6))             # extrusion layers, per-layer offset (px right, px down)
# corner pin (normalized, bottom-up): left edge near/tall, right edge far/short
PIN = {"TopLeft": (0.0, 1.10), "BottomLeft": (0.0, -0.10), "TopRight": (0.90, 0.92), "BottomRight": (0.90, 0.08)}
TC_CENTER = (0.2, 0.136)   # "Theory Crafting" ribbon, copied from the first thumbnail (clip 1)


def fx(px):
    return px / W


def fy(py):
    return 1 - py / H


def poly_pt(px, py):
    return px / W - 0.5, 0.5 - py / H


# ---- tool writers -------------------------------------------------------------------------
tools = []


def add(name, body, pos):
    tools.append("\t\t%s = %s,\n\t\t\tViewInfo = OperatorInfo { Pos = { %g, %g } },\n\t\t},\n"
                 % (name, body.rstrip().rstrip("}").rstrip().rstrip(","), pos[0], pos[1]))


def inp(src):
    return '{ SourceOp = "%s", Source = "Output", }' % src


def loader(name, path, pos):
    add(name, """Loader {
			Clips = {
				Clip {
					ID = "Clip1",
					Filename = "%s",
					FormatID = "PNGFormat",
					StartFrame = -1,
					LengthSetManually = true,
					TrimIn = 0,
					TrimOut = 0,
					ExtendFirst = 0,
					ExtendLast = 0,
					Loop = 1,
					AspectMode = 0,
					Depth = 0,
					TimeCode = 0,
					GlobalStart = 0,
					GlobalEnd = 51
				}
			},
			Inputs = {
				Loop = Input { Value = 1, },
				PostMultiplyByAlpha = Input { Value = 1, },
				["Gamut.SLogVersion"] = Input { Value = FuID { "SLog2" }, },
			},
		}""" % path, pos)


def background(name, pos, color=None, grad=None, mask=None, alpha=1.0):
    lines = ["Width = Input { Value = %d, }," % W, "Height = Input { Value = %d, }," % H,
             "UseFrameFormatSettings = Input { Value = 1, },"]
    if grad:
        (c0, c1, start, end) = grad
        lines += ['Type = Input { Value = FuID { "Gradient" }, },',
                  "Start = Input { Value = { %g, %g }, }," % start,
                  "End = Input { Value = { %g, %g }, }," % end,
                  "Gradient = Input { Value = Gradient { Colors = { [0] = { %g, %g, %g, %g }, [1] = { %g, %g, %g, %g } } }, },"
                  % (c0 + c1)]
    else:
        r, g, b = color
        lines += ["TopLeftRed = Input { Value = %g, }," % (r * alpha),
                  "TopLeftGreen = Input { Value = %g, }," % (g * alpha),
                  "TopLeftBlue = Input { Value = %g, }," % (b * alpha),
                  "TopLeftAlpha = Input { Value = %g, }," % alpha]
    if mask:
        lines.append("EffectMask = Input %s," % inp(mask).replace('"Output"', '"Mask"'))
    add(name, "Background {\n\t\t\tInputs = {\n\t\t\t\t" + "\n\t\t\t\t".join(lines) + "\n\t\t\t},\n\t\t}", pos)


def polymask(name, pts, pos, border=0.0, chain=None, subtract=False, soft=0.0):
    p = []
    for (px, py) in pts:
        x, y = poly_pt(px, py)
        p.append("{ Linear = true, X = %.5f, Y = %.5f, LX = 0, LY = 0, RX = 0, RY = 0 }" % (x, y))
    lines = ["MaskWidth = Input { Value = %d, }," % W, "MaskHeight = Input { Value = %d, }," % H,
             "PixelAspect = Input { Value = { 1, 1 }, },",
             "UseFrameFormatSettings = Input { Value = 1, },",
             'ClippingMode = Input { Value = FuID { "None" }, },',
             "BorderWidth = Input { Value = %g, }," % border,
             "SoftEdge = Input { Value = %g, }," % soft,
             "Polyline = Input { Value = Polyline { Closed = true, Points = {\n\t\t\t\t\t"
             + ",\n\t\t\t\t\t".join(p) + "\n\t\t\t\t} }, },"]
    if chain:
        lines.append('EffectMask = Input { SourceOp = "%s", Source = "Mask", },' % chain)
    if subtract:
        lines.append('PaintMode = Input { Value = FuID { "Subtract" }, },')
    add(name, 'PolylineMask {\n\t\t\tDrawMode = "ClickAppend",\n\t\t\tDrawMode2 = "InsertAndModify",\n'
        "\t\t\tInputs = {\n\t\t\t\t" + "\n\t\t\t\t".join(lines) + "\n\t\t\t},\n\t\t}", pos)


def merge(name, pos, bg, fg, center=None, size=None, mask=None, blend=None):
    lines = ["Background = Input %s," % inp(bg), "Foreground = Input %s," % inp(fg),
             "PerformDepthMerge = Input { Value = 0, },"]
    if center:
        lines.append("Center = Input { Value = { %.5f, %.5f }, }," % center)
    if size is not None:
        lines.append("Size = Input { Value = %g, }," % size)
    if blend is not None:
        lines.append("Blend = Input { Value = %g, }," % blend)
    if mask:
        lines.append('EffectMask = Input { SourceOp = "%s", Source = "Mask", },' % mask)
    add(name, "Merge {\n\t\t\tInputs = {\n\t\t\t\t" + "\n\t\t\t\t".join(lines) + "\n\t\t\t},\n\t\t}", pos)


def simple(name, kind, pos, src, extra):
    lines = ["Input = Input %s," % inp(src)] + extra
    add(name, kind + " {\n\t\t\tInputs = {\n\t\t\t\t" + "\n\t\t\t\t".join(lines) + "\n\t\t\t},\n\t\t}", pos)


def text(name, pos, s, size, center, FONT, STYLE):
    lines = ["Width = Input { Value = %d, }," % W, "Height = Input { Value = %d, }," % H,
             "UseFrameFormatSettings = Input { Value = 1, },",
             'StyledText = Input { Value = "%s", },' % s,
             'Font = Input { Value = "%s", },' % FONT, 'Style = Input { Value = "%s", },' % STYLE,
             "Size = Input { Value = %g, }," % size,
             "Center = Input { Value = { %.5f, %.5f }, }," % (fx(center[0]), fy(center[1])),
             "CharacterSpacing = Input { Value = 1.02, },"]
    add(name, "TextPlus {\n\t\t\tInputs = {\n\t\t\t\t" + "\n\t\t\t\t".join(lines) + "\n\t\t\t},\n\t\t}", pos)


def gradbg(name, pos, start_px, end_px, stops, radial=True, mask=None):
    cols = ", ".join("[%g] = { %g, %g, %g, %g }" % ((t,) + c) for t, c in stops)
    lines = ["Width = Input { Value = %d, }," % W, "Height = Input { Value = %d, }," % H,
             "UseFrameFormatSettings = Input { Value = 1, },",
             'Type = Input { Value = FuID { "Gradient" }, },',
             'GradientType = Input { Value = FuID { "%s" }, },' % ("Radial" if radial else "Linear"),
             "Start = Input { Value = { %.5f, %.5f }, }," % (fx(start_px[0]), fy(start_px[1])),
             "End = Input { Value = { %.5f, %.5f }, }," % (fx(end_px[0]), fy(end_px[1])),
             "Gradient = Input { Value = Gradient { Colors = { %s } }, }," % cols]
    if mask:
        lines.append('EffectMask = Input { SourceOp = "%s", Source = "Mask", },' % mask)
    add(name, "Background {\n\t\t\tInputs = {\n\t\t\t\t" + "\n\t\t\t\t".join(lines) + "\n\t\t\t},\n\t\t}", pos)


def ray_pt(deg, dist, origin=None):
    ox, oy = origin or CRACK
    return ox + dist * math.cos(math.radians(deg)), oy + dist * math.sin(math.radians(deg))


def wedge_poly(a1, a2):
    mid = (a1 + a2) / 2
    return [ray_pt(mid, TIP), ray_pt(a1 + GAP, 2200), ray_pt(mid, 2200), ray_pt(a2 - GAP, 2200)]


def ray_tri(a, half):
    return [CRACK, ray_pt(a - half, 2200), ray_pt(a + half, 2200)]


# ---- build --------------------------------------------------------------------------------
X, Y = 110, 33          # node grid
MAIN_Y = 0

# main line start: canvas
background("Main_Canvas", (0, MAIN_Y), color=(0, 0, 0))

# component A: background ------------------------------------------------------------------
cx = 4 * X
loader("BG_Load", BG_FILE, (cx - 2 * X, MAIN_Y - 6 * Y))
background("BG_Base", (cx, MAIN_Y - 7 * Y), color=(0, 0, 0))
merge("BG_Fit", (cx, MAIN_Y - 6 * Y), "BG_Base", "BG_Load", center=(0.5, 0.5), size=1.19)
simple("BG_Grade", "BrightnessContrast", (cx, MAIN_Y - 5 * Y), "BG_Fit",
       ["Gain = Input { Value = 0.62, },", "Saturation = Input { Value = 1.1, },"])
simple("BG_Blur", "Blur", (cx, MAIN_Y - 4 * Y), "BG_Grade", ["XBlurSize = Input { Value = 2.5, },"])
merge("Main_BG", (cx, MAIN_Y), "Main_Canvas", "BG_Blur")

# component B: crystal shatter ---------------------------------------------------------------
cx = 12 * X
r = -60
loader("SH_BGLoad", BG_FILE, (cx - 7 * X, MAIN_Y + r * Y))
background("SH_BGBase", (cx - 6 * X, MAIN_Y + (r - 1) * Y), color=(0, 0, 0))
merge("SH_BGFit", (cx - 6 * X, MAIN_Y + r * Y), "SH_BGBase", "SH_BGLoad", center=(0.5, 0.5), size=1.19)
simple("SH_BGA", "BrightnessContrast", (cx - 5 * X, MAIN_Y + r * Y), "SH_BGFit",
       ["Gain = Input { Value = 0.55, },", "Saturation = Input { Value = 1.1, },"])
simple("SH_BGB", "BrightnessContrast", (cx - 5 * X, MAIN_Y + (r + 1) * Y), "SH_BGFit",
       ["Gain = Input { Value = 0.8, },", "Saturation = Input { Value = 1.25, },"])
gradbg("SH_GlassFill", (cx - 5 * X, MAIN_Y + (r + 2) * Y), (640, 0), (640, 720),
       [(0, (0.22, 0.32, 0.80, 1)), (1, (0.05, 0.06, 0.25, 1))], radial=False)
background("SH_Canvas", (cx, MAIN_Y + (r + 2) * Y), color=(0, 0, 0), alpha=0)
prev = "SH_Canvas"
r += 3
crystal_polys = []
for i, a1 in enumerate(RAYS):
    a2 = RAYS[i + 1] if i + 1 < len(RAYS) else RAYS[0] + 360
    w = WEDGES[a1]
    if w == "crystal":
        crystal_polys.append(wedge_poly(a1, a2))
        continue
    m = "SH_W%d_Mask" % i
    polymask(m, wedge_poly(a1, a2), (cx - 3 * X, MAIN_Y + r * Y))
    if w[0] == "bg":
        _, dx, dy, sz, src = w
        merge("SH_W%d" % i, (cx, MAIN_Y + r * Y), prev, "SH_BG" + src,
              center=(0.5 + dx, 0.5 + dy), size=sz, mask=m)
        prev = "SH_W%d" % i
        r += 1
    else:
        _, n, f, sc, (icx, icy) = w
        merge("SH_W%d_Glass" % i, (cx, MAIN_Y + r * Y), prev, "SH_GlassFill", mask=m)
        loader(n + "_Load", f, (cx - 2 * X, MAIN_Y + (r + 1) * Y))
        merge("SH_W%d_%s" % (i, n), (cx, MAIN_Y + (r + 1) * Y), "SH_W%d_Glass" % i, n + "_Load",
              center=(fx(icx), fy(icy)), size=sc, mask=m)
        prev = "SH_W%d_%s" % (i, n)
        r += 2
# crystal: one chained mask (a seam on every ray + the crystal wedges) filled with a radial gradient
chain = None
for k, poly in enumerate([ray_tri(a, SEAM) for a in RAYS] + crystal_polys, 1):
    polymask("SH_Seam%d" % k, poly, (cx - 3 * X, MAIN_Y + r * Y), chain=chain)
    chain = "SH_Seam%d" % k
    r += 1
gradbg("SH_Crystal", (cx - 2 * X, MAIN_Y + r * Y), CRACK, ray_pt(30, 900), CRYSTAL_STOPS, mask=chain)
merge("SH_MCrystal", (cx, MAIN_Y + r * Y), prev, "SH_Crystal")
r += 1
chain = None
for k, a in enumerate(RAYS, 1):
    polymask("SH_Core%d" % k, ray_tri(a, CORE), (cx - 3 * X, MAIN_Y + r * Y), chain=chain)
    chain = "SH_Core%d" % k
    r += 1
background("SH_CoreFill", (cx - 2 * X, MAIN_Y + r * Y), color=(0.85, 0.97, 1), mask=chain)
merge("SH_MCore", (cx, MAIN_Y + r * Y), "SH_MCrystal", "SH_CoreFill")
r += 1
gradbg("SH_Flare", (cx - 2 * X, MAIN_Y + r * Y), CRACK, ray_pt(0, 230),
       [(0, (1, 1, 1, 1)), (0.1, (0.8, 0.95, 1, 0.95)), (0.35, (0.35, 0.7, 1, 0.45)), (1, (0.1, 0.3, 0.9, 0))])
merge("SH_MFlare", (cx, MAIN_Y + r * Y), "SH_MCore", "SH_Flare")
r += 1
simple("SH_Glow", "SoftGlow", (cx, MAIN_Y + r * Y), "SH_MFlare",
       ["Threshold = Input { Value = 0.7, },", "Gain = Input { Value = 1.0, },",
        "XGlowSize = Input { Value = 10, },"])
r += 1
add("BG_VigGrad", """Background {
			Inputs = {
				Width = Input { Value = %d, },
				Height = Input { Value = %d, },
				UseFrameFormatSettings = Input { Value = 1, },
				Type = Input { Value = FuID { "Gradient" }, },
				GradientType = Input { Value = FuID { "Radial" }, },
				Start = Input { Value = { 0.45, 0.55 }, },
				End = Input { Value = { 1.1, 0.0 }, },
				Gradient = Input { Value = Gradient { Colors = { [0] = { 0, 0, 0, 0 }, [0.6] = { 0, 0, 0.02, 0.12 }, [1] = { 0, 0, 0.03, 0.5 } } }, },
			},
		}""" % (W, H), (cx - 1 * X, MAIN_Y + r * Y))
merge("SH_Vig", (cx, MAIN_Y + r * Y), "SH_Glow", "BG_VigGrad")
merge("Main_Shards", (cx, MAIN_Y), "Main_BG", "SH_Vig")

# component C: Pearl (flipped, right-hand panel) ------------------------------------------------
cx = 20 * X
pf, psc, (pcx, pcy) = PEARL
background("PL_Canvas", (cx, MAIN_Y - 7 * Y), color=(0, 0, 0), alpha=0)
loader("PL_Load", pf, (cx - 6 * X, MAIN_Y - 6 * Y))
simple("PL_Flip", "Transform", (cx - 5 * X, MAIN_Y - 6 * Y), "PL_Load", ["FlipHoriz = Input { Value = 1, },"])
polymask("PL_PanelMask", PEARL_PANEL, (cx - 5 * X, MAIN_Y - 8 * Y), soft=0.02)
background("PL_PlaceCanvas", (cx - 4 * X, MAIN_Y - 7 * Y), color=(0, 0, 0), alpha=0)
merge("PL_Place", (cx - 4 * X, MAIN_Y - 6 * Y), "PL_PlaceCanvas", "PL_Flip",
      center=(fx(pcx), fy(pcy)), size=psc, mask="PL_PanelMask")
simple("PL_ShadowCol", "BrightnessContrast", (cx - 3 * X, MAIN_Y - 6 * Y), "PL_Place",
       ["Gain = Input { Value = 0, },"])
simple("PL_ShadowBlur", "Blur", (cx - 2 * X, MAIN_Y - 6 * Y), "PL_ShadowCol",
       ["XBlurSize = Input { Value = 18, },"])
merge("PL_MShadow", (cx, MAIN_Y - 6 * Y), "PL_Canvas", "PL_ShadowBlur", center=(0.488, 0.488), blend=0.75)
merge("PL_MPearl", (cx, MAIN_Y - 5 * Y), "PL_MShadow", "PL_Place")
polymask("PL_EdgeMask", PEARL_EDGE, (cx - 2 * X, MAIN_Y - 4 * Y), soft=0.004)
background("PL_Edge", (cx - 1 * X, MAIN_Y - 4 * Y), color=(0.75, 0.93, 1), mask="PL_EdgeMask")
merge("PL_MEdge", (cx, MAIN_Y - 4 * Y), "PL_MPearl", "PL_Edge")
simple("PL_EdgeGlow", "SoftGlow", (cx, MAIN_Y - 3 * Y), "PL_MEdge",
       ["Threshold = Input { Value = 0.95, },", "Gain = Input { Value = 0.8, },",
        "XGlowSize = Input { Value = 8, },"])
merge("Main_Pearl", (cx, MAIN_Y), "Main_Shards", "PL_EdgeGlow")

# component D: "Theory Crafting" ribbon (same nodes/values as the first thumbnail) --------------
cx = 26 * X
DS = """
				refreshTrigger = Input { Value = Number { Value = 1 }, },
				shadowStrength = Input { Value = %g, },
				shadowAngle = Input { Value = 30, },
				ShadowDistance = Input { Value = %g, },
				shadowBlur = Input { Value = %g, },
				shadowColorRed = Input { Value = 0, },
				shadowColorGreen = Input { Value = 0, },
				shadowColorBlue = Input { Value = 0, },
				isLegacyComp = Input { Value = 0, },
				blendGroup = Input { Value = 0, },
				blendIn = Input { Value = 1, },
				blend = Input { Value = 0, },
				ignoreContentShape = Input { Value = 0, },
				legacyIsProcessRGBOnly = Input { Value = 0, },
				IsNoTemporalFramesReqd = Input { Value = 0, },
				srcProcessingAlphaMode = Input { Value = 2, },
				dstProcessingAlphaMode = Input { Value = 2, },
				resolvefxVersion = Input { Value = "2.0", },"""
SL_CTRL = ('UserControls = ordered() { SL = { INP_MaxAllowed = 100, INP_Integer = false, INPID_InputControl = "SliderControl", '
           'INP_MaxScale = 1, INP_Default = 0, INP_MinScale = 0, INP_MinAllowed = -100, LINKID_DataType = "Number", '
           'ICS_ControlPage = "Controls", INP_SplineType = "Default", LINKS_Name = "Square Length" } },')
MASKBASE = """
				Filter = Input { Value = FuID { "Fast Gaussian" }, },
				MaskWidth = Input { Value = 1280, },
				MaskHeight = Input { Value = 720, },
				PixelAspect = Input { Value = { 1, 1 }, },
				UseFrameFormatSettings = Input { Value = 1, },
				ClippingMode = Input { Value = FuID { "None" }, },"""
add("TC_Rect", """RectangleMask {
			NameSet = true,
			Inputs = {%s
				Width = Input { Value = 0.566, },
				Height = Input { Value = 0.174, },
			},
		}""" % MASKBASE, (cx - 5 * X, MAIN_Y - 5 * Y))
add("TC_Tri1", """TriangleMask {
			NameSet = true,
			Inputs = {
				EffectMask = Input { SourceOp = "TC_Rect", Source = "Mask", },
				PaintMode = Input { Value = FuID { "Subtract" }, },%s
				Point1 = Input { Value = { 0.217, 0.587 }, Expression = "Point(TC_Rect.Center.X-TC_Rect.Width/2, TC_Rect.Center.Y+TC_Rect.Height/2)", },
				Point2 = Input { Value = { 0.25, 0.413 }, Expression = "Point(TC_Rect.Center.X-TC_Rect.Width/2+SL, TC_Rect.Center.Y-TC_Rect.Height/2)", },
				Point3 = Input { Value = { 0.217, 0.413 }, Expression = "Point(TC_Rect.Center.X-TC_Rect.Width/2, TC_Rect.Center.Y-TC_Rect.Height/2)", },
				SL = Input { Value = 0.033, },
			},
			%s
		}""" % (MASKBASE, SL_CTRL), (cx - 4 * X, MAIN_Y - 5 * Y))
add("TC_Tri2", """TriangleMask {
			NameSet = true,
			Inputs = {
				EffectMask = Input { SourceOp = "TC_Tri1", Source = "Mask", },
				PaintMode = Input { Value = FuID { "Subtract" }, },%s
				Point1 = Input { Value = { 0.783, 0.413 }, Expression = "Point(TC_Rect.Center.X+TC_Rect.Width/2, TC_Rect.Center.Y-TC_Rect.Height/2)", },
				Point2 = Input { Value = { 0.75, 0.587 }, Expression = "Point(TC_Rect.Center.X+TC_Rect.Width/2-SL,TC_Rect.Center.Y+TC_Rect.Height/2)", },
				Point3 = Input { Value = { 0.783, 0.587 }, Expression = "Point(TC_Rect.Center.X+TC_Rect.Width/2, TC_Rect.Center.Y+TC_Rect.Height/2)", },
				SL = Input { Value = 0.033, Expression = "TC_Tri1.SL", },
			},
			%s
		}""" % (MASKBASE, SL_CTRL), (cx - 3 * X, MAIN_Y - 5 * Y))
add("TC_Fill", """Background {
			NameSet = true,
			Inputs = {
				EffectMask = Input { SourceOp = "TC_Tri2", Source = "Mask", },
				Width = Input { Value = 1280, },
				Height = Input { Value = 720, },
				UseFrameFormatSettings = Input { Value = 1, },
				TopLeftRed = Input { Value = 0.603921568627451, },
				TopLeftGreen = Input { Value = 0.654901960784314, },
				TopLeftBlue = Input { Value = 0.92156862745098, },
			},
		}""", (cx - 2 * X, MAIN_Y - 5 * Y))
add("TC_FillShadow", """ofx.com.blackmagicdesign.resolvefx.DropShadow {
			NameSet = true,
			Inputs = {
				Source = Input { SourceOp = "TC_Fill", Source = "Output", },%s
			},
		}""" % (DS % (0.75, 0.0246, 0.285)), (cx - 1 * X, MAIN_Y - 5 * Y))
add("TC_TF", """Transform {
			NameSet = true,
			Inputs = {
				Pivot = Input { Expression = "TC_Rect.Center", },
				Angle = Input { Value = -5.7, },
				Input = Input { SourceOp = "TC_FillShadow", Source = "Output", },
			},
		}""", (cx - 1 * X, MAIN_Y - 4 * Y))
background("TC_Canvas", (cx, MAIN_Y - 6 * Y), color=(0, 0, 0), alpha=0)
merge("TC_MRibbon", (cx, MAIN_Y - 4 * Y), "TC_Canvas", "TC_TF", center=TC_CENTER)
add("TC_Text", """TextPlus {
			NameSet = true,
			Inputs = {
				Width = Input { Value = 1280, },
				Height = Input { Value = 720, },
				UseFrameFormatSettings = Input { Value = 1, },
				Wrap = Input { Value = 1, },
				Center = Input { Value = { %g, %g }, Expression = "TC_MRibbon.Center", },
				LayoutRotation = Input { Value = 1, },
				AngleZ = Input { Value = -5.7, Expression = "TC_TF.Angle", },
				LineSpacing = Input { Value = 0.683, },
				TransformRotation = Input { Value = 1, },
				Softness1 = Input { Value = 1, },
				StyledText = Input { Value = "    Theory Crafting", },
				Font = Input { Value = "Fredoka", },
				Style = Input { Value = "SemiBold", },
				Size = Input { Value = 0.0905, },
				VerticalJustificationNew = Input { Value = 3, },
				HorizontalJustificationNew = Input { Value = 3, },
			},
		}""" % TC_CENTER, (cx - 2 * X, MAIN_Y - 3 * Y))
add("TC_TextShadow", """ofx.com.blackmagicdesign.resolvefx.DropShadow {
			NameSet = true,
			Inputs = {
				Source = Input { SourceOp = "TC_Text", Source = "Output", },%s
			},
		}""" % (DS % (1, 0.0123, 0)), (cx - 1 * X, MAIN_Y - 3 * Y))
merge("TC_MText", (cx, MAIN_Y - 3 * Y), "TC_MRibbon", "TC_TextShadow")
merge("Main_TC", (cx, MAIN_Y), "Main_Pearl", "TC_MText")

# component E: title groups ------------------------------------------------------------------
def text_group(P, lines_spec, place, cx, main_bg):
    """White lines -> theme stroke + extrusion -> corner pin -> placed on the main line."""
    background(P + "_Canvas", (cx - 5 * X, MAIN_Y - 13 * Y), color=(0, 0, 0), alpha=0)
    prev = P + "_Canvas"
    r = -12
    for i, (s, size, c, font, style) in enumerate(lines_spec, 1):
        text("%s_L%d" % (P, i), (cx - 6 * X, MAIN_Y + r * Y), s, size, c, font, style)
        merge("%s_ML%d" % (P, i), (cx - 5 * X, MAIN_Y + r * Y), prev, "%s_L%d" % (P, i))
        prev = "%s_ML%d" % (P, i)
        r += 1
    lines = prev
    background(P + "_StrokeCol", (cx - 4 * X, MAIN_Y - 9 * Y), color=STROKE_COL)
    tools[-1] = tools[-1].replace("UseFrameFormatSettings = Input { Value = 1, },",
                                  "UseFrameFormatSettings = Input { Value = 1, },\n\t\t\t\tEffectMask = Input %s," % inp(lines))
    simple(P + "_Stroke", "ErodeDilate", (cx - 3 * X, MAIN_Y - 9 * Y), P + "_StrokeCol",
           ["Filter = Input { Value = 3, },", "XAmount = Input { Value = %g, }," % STROKE_W])
    background(P + "_DepthCol", (cx - 2 * X, MAIN_Y - 8 * Y), color=DEPTH_COL)
    tools[-1] = tools[-1].replace("UseFrameFormatSettings = Input { Value = 1, },",
                                  "UseFrameFormatSettings = Input { Value = 1, },\n\t\t\t\tEffectMask = Input %s," % inp(P + "_Stroke"))
    # extrusion: the silhouette merged N times, each layer shifted a little further (a row, left -> right)
    background(P + "_DepthCanvas", (cx - 2 * X, MAIN_Y - 7 * Y), color=(0, 0, 0), alpha=0)
    prev = P + "_DepthCanvas"
    n, (dx, dy) = DEPTH
    for k in range(n, 0, -1):
        merge("%s_Depth%d" % (P, k), (cx - 2 * X + (n - k + 1) * X / (n + 1), MAIN_Y - 6.5 * Y), prev,
              P + "_DepthCol", center=(0.5 + k * dx / W, 0.5 - k * dy / H))
        prev = "%s_Depth%d" % (P, k)
    background(P + "_SCanvas", (cx, MAIN_Y - 9 * Y), color=(0, 0, 0), alpha=0)
    merge(P + "_MDepth", (cx, MAIN_Y - 6 * Y), P + "_SCanvas", prev)
    merge(P + "_MStroke", (cx, MAIN_Y - 5 * Y), P + "_MDepth", P + "_Stroke")
    merge(P + "_MText", (cx, MAIN_Y - 4 * Y), P + "_MStroke", lines)
    simple(P + "_Pin", "CornerPositioner", (cx, MAIN_Y - 3 * Y), P + "_MText",
           ["%s = Input { Value = { %g, %g }, }," % (k, v[0], v[1]) for k, v in PIN.items()])
    simple(P + "_Glow", "SoftGlow", (cx, MAIN_Y - 2 * Y), P + "_Pin",
           ["Threshold = Input { Value = 0.9, },", "Gain = Input { Value = 0.3, },",
            "XGlowSize = Input { Value = 6, },"])
    (tpx, tpy), tsize = place
    merge("Main_" + P, (cx, MAIN_Y), main_bg, P + "_Glow", center=(fx(tpx), fy(tpy)), size=tsize)
    return "Main_" + P


last = "Main_TC"
cx = 26 * X
for (P, spec, place) in GROUPS:
    cx += 8 * X
    last = text_group(P, spec, place, cx, last)

tools.append("\t\tMediaOut1 = Saver {\n\t\t\tInputs = {\n\t\t\t\tIndex = Input { Value = \"0\", },\n"
             "\t\t\t\tInput = Input %s,\n\t\t\t},\n\t\t\tViewInfo = OperatorInfo { Pos = { %g, %g } },\n\t\t},\n"
             % (inp(last), cx + 2 * X, MAIN_Y))

# ---- splice into the exported empty comp ----------------------------------------------------
comp_in, comp_out = sys.argv[1:3]
comp = open(comp_in, encoding="utf-8").read()
a = comp.index("\tTools = {")
depth = 0
for j in range(comp.index("{", a), len(comp)):
    if comp[j] == "{":
        depth += 1
    elif comp[j] == "}":
        depth -= 1
        if depth == 0:
            b = j + 1
            break
out = comp[:a] + "\tTools = ordered() {\n" + "".join(tools) + "\t}" + comp[b:]
open(comp_out, "w", encoding="utf-8", newline="\n").write(out)
print("tools:", len(tools))
