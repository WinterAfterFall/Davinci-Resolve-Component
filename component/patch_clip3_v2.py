"""Patch the exported V2 comp of clip 3 (bar graph + NoteBox) before re-importing it.

- adds Loaders IMG_SW999 / IMG_YaoGuang (Resolve turns them into MediaIn on import), because a Loader
  added live through the API does not appear in the comp
- NoteImage.Foreground <- IMG_SW999 (was a relic image)
- NoteArea.Switch spline: slides the Note in for topics 9-11 and out before the clip ends

The bar rows' image inputs, Use Image ticks and the Note text are set live after the import.
Times are SRT seconds, same mapping as gen_clip3_board.py.

usage: python patch_clip3_v2.py <exported V2 comp> <out.comp>
"""
import re
import sys

SRT_AT_CLIP0, ADJ_OFFSET, FPS = 236.38, 230507 - 230486, 60
IMG_DIR = r"E:\Youtube\Image\hsr\Character\CharComponent\400 x 400\Elation"


def F(t):
    return int(round((t - SRT_AT_CLIP0) * FPS)) - ADJ_OFFSET


NOTE_IN, NOTE_OUT, SLIDE = 712.96, 836.0, 30

t = open(sys.argv[1], encoding="utf-8").read()


def loader(name, path, x, y):
    p = path.replace("\\", "\\\\")
    return (f"\t\t{name} = Loader {{\n\t\t\tClips = {{\n\t\t\t\tClip {{\n\t\t\t\t\tID = \"Clip1\",\n"
            f"\t\t\t\t\tFilename = \"{p}\",\n\t\t\t\t\tFormatID = \"JpegFormat\",\n\t\t\t\t\tStartFrame = -1,\n"
            "\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n"
            "\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n"
            "\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = 0\n"
            "\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n\t\t\t\tLoop = Input { Value = 1, },\n"
            "\t\t\t\tHoldLastFrame = Input { Value = 40000, },\n"
            "\t\t\t\t[\"Gamut.SLogVersion\"] = Input { Value = FuID { \"SLog2\" }, },\n\t\t\t},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


extra = loader("IMG_SW999", IMG_DIR + r"\SW999.jpg", -600, -500) + \
    loader("IMG_YaoGuang", IMG_DIR + r"\Yao Guang.jpg", -490, -500)
i = t.index("\tTools = {") + len("\tTools = {\n")
t = t[:i] + extra + t[i:]

# NoteImage foreground -> SW999
m = re.search(r"\n\t\tNoteImage = Merge \{", t)
seg_end = t.index("\n\t\t},", m.start())
seg = t[m.start():seg_end]
assert seg.count('SourceOp = "MediaIn3"') == 1, "NoteImage foreground not found"
t = t[:m.start()] + seg.replace('SourceOp = "MediaIn3"', 'SourceOp = "IMG_SW999"') + t[seg_end:]

# Switch spline
m = re.search(r"\n\t\tNoteAreaSwitch = BezierSpline \{.*?KeyFrames = \{(.*?)\n\t\t\t\}", t, re.S)
a, b = F(NOTE_IN), F(NOTE_OUT)
keys = [(0, 0), (a, 0), (a + SLIDE, 1), (b, 1), (b + SLIDE, 0)]
body = "".join(f"\n\t\t\t\t[{k}] = {{ {v}, Flags = {{ Linear = true }} }}," for k, v in keys)
t = t[:m.start(1)] + body + t[m.end(1):]

open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(t)
print("note in", a, "out", b, "braces", t.count("{") - t.count("}"))
