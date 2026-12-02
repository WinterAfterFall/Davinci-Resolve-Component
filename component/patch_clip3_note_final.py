"""Final pass on the exported V2 comp of clip 3 (bar graph + NoteBox), 2026-10-24.

- adds Loader IMG_SW999_Emote (Emote folder) and feeds it to NoteImage; IMG_SW999 stays on the bar rows
- NoteInfo text size 0.034 -> 0.03 (bullets)
- marks the given unused tools PassThrough (the user deletes them by hand later)

usage: python patch_clip3_note_final.py <exported V2 comp> <out.comp> [unused tool ...]
"""
import re
import sys

EMOTE = r"E:\Youtube\Image\hsr\Character\Emote\Elation\SW999.png"
INFO_SIZE = 0.03

t = open(sys.argv[1], encoding="utf-8").read()


def loader(name, path, x, y):
    p = path.replace("\\", "\\\\")
    return (f"\t\t{name} = Loader {{\n\t\t\tClips = {{\n\t\t\t\tClip {{\n\t\t\t\t\tID = \"Clip1\",\n"
            f"\t\t\t\t\tFilename = \"{p}\",\n\t\t\t\t\tFormatID = \"PNGFormat\",\n\t\t\t\t\tStartFrame = -1,\n"
            "\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n"
            "\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n"
            "\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = 0\n"
            "\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n\t\t\t\tLoop = Input { Value = 1, },\n"
            "\t\t\t\tHoldLastFrame = Input { Value = 40000, },\n"
            "\t\t\t\t[\"Gamut.SLogVersion\"] = Input { Value = FuID { \"SLog2\" }, },\n\t\t\t},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


i = t.index("\n\tTools = {") + len("\n\tTools = {\n")
t = t[:i] + loader("IMG_SW999_Emote", EMOTE, -710, -500) + t[i:]


def tool_span(name):
    m = re.search(rf"\n\t\t{name} = [\w.]+ \{{", t)
    assert m, name
    return m.start(), t.index("\n\t\t},", m.start())


a, z = tool_span("NoteImage")
seg = t[a:z]
assert seg.count('SourceOp = "IMG_SW999"') == 1, "NoteImage foreground not found"
t = t[:a] + seg.replace('SourceOp = "IMG_SW999"', 'SourceOp = "IMG_SW999_Emote"') + t[z:]

a, z = tool_span("NoteInfo")
seg = t[a:z]
assert seg.count("\t\t\t\tSize = Input { Value = 0.034, },") == 1, "NoteInfo size not found"
t = t[:a] + seg.replace("Size = Input { Value = 0.034, },", f"Size = Input {{ Value = {INFO_SIZE}, }},") + t[z:]

for name in sys.argv[3:]:
    m = re.search(rf"\n\t\t{name} = [\w.]+ \{{\n", t)
    assert m, name
    if "PassThrough = true" not in t[m.end():m.end() + 200]:
        t = t[:m.end()] + "\t\t\tPassThrough = true,\n" + t[m.end():]

open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(t)
print("ok, disabled", len(sys.argv) - 3)
