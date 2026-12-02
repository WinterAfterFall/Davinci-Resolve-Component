# -*- coding: utf-8 -*-
"""Eidolon + LC bar graph for Aha guide clip 4 (V2 Adjustment Clip 01:10:05:37, timeline frame 252337).

Copies the user's template comp (V3 Adjustment Clip at 01:27:23, the Pearl Main Eidolon graph:
5 V_BarGraph bars LC / E1 / E2 / E4 / E6 + NoteBox) and refills it for Nihilux:
  - bars show only the gain above 100 % ("+19.6%"): E1 19.6, E2 29.5, E4 17, E6 47.1 (vs E0),
    LC Nihilux 26 (vs Mushy Shroomy's Adventures S5)
  - NoteBox pages E1 -> E2 -> E4 -> E6 timed to the narration, titles "Eidolon N"
  - Nihilux images, no end-of-clip bar reorder (no time left before the 4 -> 5 transition)
  - MediaIn1 / frame range taken from the empty comp of the clip 4 Adjustment Clip
Comp frame = SRT seconds * 60 - 36337.

usage: python -I gen_eidolon_aha_clip4.py <template comp> <empty clip-4 comp> <out.comp>
"""
import re
import sys

tpl_path, empty_path, out_path = sys.argv[1:4]
SKIP = set(sys.argv[4:])           # debug: skip named steps
s = open(tpl_path, encoding="utf-8").read()
e = open(empty_path, encoding="utf-8").read()
END = int(re.search(r"RenderRange = \{ 0, (\d+) \}", e).group(1))      # 3346
OLD_END = int(re.search(r"RenderRange = \{ 0, (\d+) \}", s).group(1))   # 5328

VAL = {"VB_GC_4": 19.6, "VB_GC_4_1": 29.5, "VB_GC_4_1_1": 17.0, "VB_GC_4_1_2": 47.1, "VB_GC_4_1_2_1": 26.0}
MAX = 50.0
IMG = {"MediaIn4": r"E:\Youtube\Image\hsr\Eidolon\Nihilux\1.png",
       "MediaIn5": r"E:\Youtube\Image\hsr\Eidolon\Nihilux\2.png",
       "MediaIn6": r"E:\Youtube\Image\hsr\Eidolon\Nihilux\4.png",
       "MediaIn7": r"E:\Youtube\Image\hsr\Eidolon\Nihilux\6.png",
       "MediaIn8": r"E:\Youtube\Image\hsr\LC\Mini\Elation\Nihilux.png",
       "MediaIn2": r"E:\Youtube\Image\hsr\Character\CharTitle\Nihilux.png",
       "MediaIn1_1": r"E:\Youtube\Image\hsr\Character\CharTitle\Nihilux.png"}   # unused; its old file was gone
CUTS = (1030, 1610, 2440)                    # E1 -> E2 -> E4 -> E6 (narration "Eidolon 2/4/6")
NOTE_SW = {195: 300, 225: 330, 4687: 3250, 4717: 3280}
VIS = {75: 40, 195: 160}
# names from Aeon_Aha_Script Complete.md; § = colon, written as \\058 like the template
TITLES = ["Eidolon 1 § Who Giggled\nat the Primordial Hush?", "Eidolon 2 § Between\nTHEIR Eyes and Yours",
          "Eidolon 4 § A Joke's\nFate Boxed in Black", "Eidolon 6 § เพราะเทพ\nกล่าวว่า เจ้าคือปิติสุข"]
INFOS = [
    "• เข้าไฟต์ได้ Wishpower 5 แต้มทันที\n• ทั้งทีมได้เสียงหัวเราะ\n  (Merrymake) +15%\n• ดาเมจเพิ่ม 19.6%",
    "• เสริมความสามารถลับ\n  ของตัวปิติสุขทุกตัวในทีม\n  ให้แรงขึ้นอีกขั้น\n• ดาเมจเพิ่มเฉลี่ย 29.5%",
    "• ตัวคูณ True DMG ของ\n  สกิลปิติสุข +25%\n• นับแต้มเจ๋งแจ๋วของเพื่อน +100%\n• ดาเมจเพิ่ม ~17%",
    "• มอนมีหนี้ปิติสุขอย่างน้อย\n  20% ของ HP ตั้งแต่เริ่ม\n• อัลติครั้งแรก เร่ง Aha 100%\n  + จุดขำขัน 100 แต้ม\n• ดาเมจเพิ่ม ~47.1%",
]


def block_span(text, name, tabs=2):
    m = re.search(r"^\t{%d}%s = [\w.]+ \{" % (tabs, re.escape(name)), text, re.M)
    d = 0
    for j in range(text.index("{", m.start()), len(text)):
        d += {"{": 1, "}": -1}.get(text[j], 0)
        if d == 0:
            return m.start(), j + 1
    raise ValueError(name)


def sub_in(name, old, new, count=1, tabs=None):
    global s
    a, b = block_span(s, name, tabs) if tabs else find_any(name)
    blk = s[a:b]
    assert blk.count(old) >= count, (name, old[:60], blk.count(old))
    s = s[:a] + blk.replace(old, new) + s[b:]


def find_any(name):
    for t in (2, 4):
        try:
            return block_span(s, name, t)
        except Exception:
            pass
    raise ValueError(name)


def keyframes(name, remap=None, const=None):
    """Rewrite a BezierSpline's key frame numbers (remap old->new) or flatten it to one value."""
    global s
    a, b = find_any(name)
    blk = s[a:b]
    ka = blk.index("KeyFrames = {")
    kb = blk.index("\n\t\t\t}", ka)
    keys = re.findall(r"\[(-?[\d.]+)\] = \{ (-?[\d.e-]+)", blk[ka:kb])
    if const is not None:
        f0 = float(keys[0][0])
        body = f"KeyFrames = {{\n\t\t\t\t[{f0:g}] = {{ {const}, Flags = {{ Linear = true }} }}"
    else:
        rows = []
        pts = [(remap[int(float(f))], float(v)) for f, v in keys]
        for i, (f, v) in enumerate(pts):
            parts = [repr(v)]
            if i:
                p = pts[i - 1][0]
                parts.append(f"LH = {{ {f - (f - p) / 3:.3f}, {v} }}")
            if i < len(pts) - 1:
                n = pts[i + 1][0]
                parts.append(f"RH = {{ {f + (n - f) / 3:.3f}, {v} }}")
            rows.append(f"\t\t\t\t[{f}] = {{ {', '.join(parts)} }},")
        body = "KeyFrames = {\n" + "\n".join(rows)
    s = s[:a] + blk[:ka] + body + blk[kb:] + s[b:]


def lua(t):
    # text sits in a quoted string inside the Expression, which is itself a quoted string in the .comp:
    # a newline must reach the file as \\n (as in the template), a bare \n breaks the comp ("could not be processed")
    return t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\\\n")


# ---- ranges: comp and every tool / loader clip end at the new clip end
s = s.replace(f"RenderRange = {{ 0, {OLD_END} }}", f"RenderRange = {{ 0, {END} }}")
s = s.replace(f"GlobalRange = {{ 0, {OLD_END} }}", f"GlobalRange = {{ 0, {END} }}")
s = s.replace(f"GlobalOut = Input {{ Value = {OLD_END}, }}", f"GlobalOut = Input {{ Value = {END}, }}")
s = s.replace(f"GlobalEnd = {OLD_END}", f"GlobalEnd = {END}")
# ---- MediaIn1 from the clip-4 comp (its own media / trim)
if "media" not in SKIP:
  ea, eb = block_span(e, "MediaIn1")
  ta, tb = block_span(s, "MediaIn1")
  vi = re.search(r"\t\t\tViewInfo = OperatorInfo \{[^}]*\} \},", s[ta:tb])
  mi = e[ea:eb]
  if vi and "ViewInfo" not in mi:
    mi = mi[:-1].rstrip().rstrip(",") + ",\n" + vi.group(0) + "\n\t\t}"
  s = s[:ta] + mi + s[tb:]

# ---- bar values (Value on VB_GC*, Max on the master bar) and labels "+x.x%"
if "vals" not in SKIP:
    for gc, v in VAL.items():
        sub_in(gc, re.search(r"Value = Input \{ Value = [\d.]+, \}", s[slice(*find_any(gc))]).group(0),
               f"Value = Input {{ Value = {v}, }}")
    sub_in("VB_GC_4", "Max = Input { Value = 30.3, }", f"Max = Input {{ Value = {MAX}, }}")
if "labels" not in SKIP:
    n = s.count('string.format(\\"%.1f%%\\"')
    assert n == 5, n
    s = s.replace('string.format(\\"%.1f%%\\"', 'string.format(\\"+%.1f%%\\"')
# E4's label had its value hard-coded (3.7*Grow) in the template: read the bar's Value like the others
a, b = find_any("VB_Label_4_1_1")
assert "3.7*VB_GC_4_1_1.Grow" in s[a:b]
s = s[:a] + s[a:b].replace("3.7*VB_GC_4_1_1.Grow", "VB_GC_4_1_1.Value*VB_GC_4_1_1.Grow", 1) + s[b:]
# Note title gets a Thai name (E6): Open Sans has no Thai glyphs
a, b = find_any("NoteTitle")
s = s[:a] + s[a:b].replace('Font = Input { Value = "Open Sans", }', 'Font = Input { Value = "Open Sans Sukhumvit", }', 1) + s[b:]
# ---- no reorder at the end: flatten the Position splines to their first value
for sp in [] if "pos" in SKIP else ("VB_GC_4Positioncolumn", "VB_GC_4_1Positioncolumn", "VB_GC_4_1_2_1Positioncolumn"):
    a, b = find_any(sp)
    first = re.search(r"\[(-?[\d.]+)\] = \{ (-?[\d.e-]+)", s[a:b]).group(2)
    keyframes(sp, const=first)
# ---- timing
if "time" not in SKIP:
    keyframes("VB_GC_4Visibilitykeyframe01", remap=VIS)
    keyframes("NoteAreaSwitch", remap=NOTE_SW)
for k, c in zip(("Cut1", "Cut2", "Cut3"), CUTS):
    s = re.sub(r"(\t\t\t\t%s = Input \{ Value = )\d+(, \})" % k, r"\g<1>%d\2" % c, s, count=1)
# ---- NoteBox text
if "note" not in SKIP:
    t_expr = ("".join(f'time < NoteArea.Cut{i + 1} and \\"{lua(t)}\\" or ' for i, t in enumerate(TITLES[:3])) + f'\\"{lua(TITLES[3])}\\"').replace("§", "\\\\058")
    i_expr = "".join(f'time < NoteArea.Cut{i + 1} and \\"{lua(t)}\\" or ' for i, t in enumerate(INFOS[:3])) + f'\\"{lua(INFOS[3])}\\"'
    for tool, ex in (("NoteTitle", t_expr), ("NoteInfo", i_expr)):
        a, b = find_any(tool)
        blk = s[a:b]
        blk2, k = re.subn(r'(StyledText = Input \{\s*Value = "(?:[^"\\]|\\.)*",\s*Expression = )"(?:[^"\\]|\\.)*"',
                          lambda m: m.group(1) + '"' + ex + '"', blk, count=1, flags=re.S)
        assert k == 1, tool
        s = s[:a] + blk2 + s[b:]
# ---- titles
if "titles" not in SKIP:
    s = s.replace('StyledText = Input { Value = "Teammate Score", }', 'StyledText = Input { Value = "Eidolon & LC", }', 1)
    s = s.replace('StyledText = Input { Value = "Base Team ", }', 'StyledText = Input { Value = "vs E0 / Mushy S5", }', 1)
# ---- images
if "img" not in SKIP:
    for ld, f in IMG.items():
        # the template nodes are MediaIns reading the Media Pool (Pearl images); a MediaIn without that
        # falls back to the timeline clip, so rebuild each one as a plain file Loader (same name / position)
        a, b = find_any(ld)
        vi = re.search(r"ViewInfo = OperatorInfo \{ Pos = \{[^}]*\} \},", s[a:b]).group(0)
        fn = f.replace("\\", "\\\\")
        new = (f"\t\t{ld} = Loader {{\n\t\t\tClips = {{\n\t\t\t\tClip {{\n\t\t\t\t\tID = \"Clip1\",\n"
               f"\t\t\t\t\tFilename = \"{fn}\",\n\t\t\t\t\tFormatID = \"PNGFormat\",\n\t\t\t\t\tStartFrame = -1,\n"
               "\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n"
               "\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n"
               f"\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = {END}\n"
               "\t\t\t\t}\n\t\t\t},\n\t\t\tInputs = {\n\t\t\t\tLoop = Input { Value = 1, },\n"
               "\t\t\t\tPostMultiplyByAlpha = Input { Value = 1, },\n"
               "\t\t\t\t[\"Gamut.SLogVersion\"] = Input { Value = FuID { \"SLog2\" }, },\n\t\t\t},\n"
               f"\t\t\t{vi}\n\t\t}}")
        s = s[:a] + new + s[b:]

# ---- MediaIn1_1 (old Robin header, file gone, nothing reads it): disable, don't delete
if "loader" not in SKIP:
    a, b = find_any("MediaIn1_1")
    s = s[:a] + s[a:b].replace("MediaIn1_1 = Loader {\n", "MediaIn1_1 = Loader {\n\t\t\tPassThrough = true,\n", 1) + s[b:]

assert s.count("{") == s.count("}")
open(out_path, "w", encoding="utf-8", newline="\n").write(s)
print("ok end", END)
