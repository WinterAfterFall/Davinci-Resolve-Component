# -*- coding: utf-8 -*-
"""Main Stats + Sub/Target Stats popup for Aha guide clip 5 (V2 Adjustment Clip, timeline frame 255839).

Copied from the user's Main Stats component (V3 Fusion Composition at 01:24:45, Pearl build):
Popup Text Box With Title + PopCtrl (Cut1..Cut5) + 4 main-stat slots + Target/Sub page + Relic/Planar pages.
  - page 1 "Main Stats": same layout as the template; the 4 icon slots (MultiMerge1 Layer1-4, empty in
    the template) now get the Body / Boot / Orb / Rope icons
  - page 2 "Target & Sub Stats": Target Stat (left) and Sub Stat Priority (right) on one page
  - Relic / Planar pages: not done yet (user) -> their merges disabled, Cut2..Cut5 pushed past the clip
  - navy box fill at 90 % (BoxRing trick, border / title / content stay 100 %)
Comp frame = SRT seconds * 60 - 39839 (clip 5 starts at timeline frame 255839).

usage: python -I gen_mainstats_aha_clip5.py <template comp> <empty clip-5 comp> <out.comp>
"""
import re
import sys

tpl_path, empty_path, out_path = sys.argv[1:4]
s = open(tpl_path, encoding="utf-8").read()
e = open(empty_path, encoding="utf-8").read()
END = int(re.search(r"RenderRange = \{ 0, (\d+) \}", e).group(1))
g0, g1 = map(int, re.search(r"RenderRange = \{ (\d+), (\d+) \}", s).groups())   # 661, 7489

OPEN, CUT1, CLOSE = 880, 2110, 3510          # Main Stat said at c971, Substat c2137, Relic c3603
FAR = END + 1000                             # Cut2..Cut5: never reached in this clip
BLEND = 0.9
ICON = r"E:\Youtube\Image\hsr\Relic\Main Stats" + "\\"
SLOTS = {"Layer1": "Body", "Layer3": "Boot", "Layer4": "Orb", "Layer2": "Rope"}   # x .23 / .40 / .58 / .75
LABELS = {"Text1": "CRIT%", "Text1_1": "SPD", "Text1_2": "HP%\nDEF%", "Text1_3": "HP%\nDEF%"}
LABEL_SIZE = 0.068   # template labels had no Size (default 0.08); the Nihilux labels are longer
L_HEAD, R_HEAD = "Target Stat", "Sub Stat Priority"
L_BODY = "• SPD 150+\n   (ระดับปิติสุข +150% สูงสุด)\n• ใส่ Diviner » SPD 160\n   (ได้ CRIT Rate เต็ม)"
R_BODY = "1. SPD ให้ถึงเป้าก่อน\n2. CRIT Rate\n3. CRIT DMG\n• ATK / DMG% / ER ไม่มีผล"


def span(name, tabs=2):
    m = re.search(r"^\t{%d}%s = [\w.]+ \{" % (tabs, re.escape(name)), s, re.M)
    d = 0
    for j in range(s.index("{", m.start()), len(s)):
        d += {"{": 1, "}": -1}.get(s[j], 0)
        if d == 0:
            return m.start(), j + 1


def edit(name, fn):
    global s
    a, b = span(name)
    s = s[:a] + fn(s[a:b]) + s[b:]


def lit(t):
    return t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


# ---- ranges (template is a cut piece 661..7489; clip 5 runs 0..END)
s = s.replace(f"RenderRange = {{ {g0}, {g1} }}", f"RenderRange = {{ 0, {END} }}")
s = s.replace(f"GlobalRange = {{ {g0}, {g1} }}", f"GlobalRange = {{ 0, {END} }}")
s = s.replace(f"GlobalIn = Input {{ Value = {g0}, }}", "GlobalIn = Input { Value = 0, }")
s = s.replace(f"GlobalOut = Input {{ Value = {g1}, }}", f"GlobalOut = Input {{ Value = {END}, }}")
s = s.replace(f"GlobalStart = {g0}", "GlobalStart = 0").replace(f"GlobalEnd = {g0}", f"GlobalEnd = {END}")
s = s.replace(f"GlobalEnd = {g1}", f"GlobalEnd = {END}")
# MediaIn1 from the clip-5 comp
ea = re.search(r"^\t\tMediaIn1 = Loader \{", e, re.M).start()
d = 0
for j in range(e.index("{", ea), len(e)):
    d += {"{": 1, "}": -1}.get(e[j], 0)
    if d == 0:
        break
mi = e[ea:j + 1]
# the template is a Fusion Composition (no MediaIn): add the clip's MediaIn1 and put the popup over it
a, b = span("MediaOut1")
mo = s[a:b]
src = re.search(r'Input = Input \{\s*SourceOp = "(\w+)"', mo).group(1)          # Merge5 = popup output
s = s[:a] + mo.replace(f'SourceOp = "{src}"', 'SourceOp = "MS_Over"', 1) + s[b:]
over = ("\t\tMS_Over = Merge {\n\t\t\tNameSet = true,\n\t\t\tInputs = {\n"
        "\t\t\t\tBackground = Input { SourceOp = \"MediaIn1\", Source = \"Output\", },\n"
        f"\t\t\t\tForeground = Input {{ SourceOp = \"{src}\", Source = \"Output\", }},\n"
        "\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n"
        "\t\t\tViewInfo = OperatorInfo { Pos = { 580, 112.677 } },\n\t\t},\n")   # left of MediaOut1, same row
if "ViewInfo" not in mi:
    mi = mi[:-1].rstrip().rstrip(",") + ",\n\t\t\tViewInfo = OperatorInfo { Pos = { 580, 46 } },\n\t\t}"
i = s.index("\tTools = {\n") + len("\tTools = {\n")
s = s[:i] + mi + ",\n" + over + s[i:]

# ---- PopCtrl cuts
for k, v in (("Cut1", CUT1), ("Cut2", FAR), ("Cut3", FAR + 1), ("Cut4", FAR + 2), ("Cut5", FAR + 3)):
    edit("PopCtrl", lambda t, k=k, v=v: re.sub(r"(%s = Input \{ Value = )\d+(, \})" % k, r"\g<1>%d\2" % v, t, count=1))
# ---- open / close keys of the popup (Main_CCVisible: 0 -> 1 over 90 f, 1 -> 0 over 90 f)
a, b = span("Main_CCVisible")
keys = [(OPEN, 0), (OPEN + 90, 1), (CLOSE, 1), (CLOSE + 90, 0)]
rows = []
for i, (f, v) in enumerate(keys):
    parts = [str(float(v))]
    if i:
        parts.append(f"LH = {{ {f - (f - keys[i - 1][0]) / 3:.3f}, {float(v)} }}")
    if i < 3:
        parts.append(f"RH = {{ {f + (keys[i + 1][0] - f) / 3:.3f}, {float(v)} }}")
    rows.append(f"\t\t\t\t[{f}] = {{ {', '.join(parts)} }},")
blk = s[a:b]
ka = blk.index("KeyFrames = {")
kb = blk.index("\n\t\t\t}", ka)
s = s[:a] + blk[:ka] + "KeyFrames = {\n" + "\n".join(rows) + blk[kb:] + s[b:]

# ---- page 1 labels + icons
for t, txt in LABELS.items():
    edit(t, lambda x, txt=txt: re.sub(r'StyledText = Input \{ Value = "(?:[^"\\]|\\.)*", \}',
                                       lambda m, txt=txt: 'StyledText = Input { Value = "%s", },\n\t\t\t\tSize = Input { Value = %s, }' % (lit(txt), LABEL_SIZE), x, count=1))
# labels share one centre line (template had CRIT at y .298, the rest at .31) and one line spacing
LABEL_Y, LABEL_LS = 0.305, 0.7
for t in LABELS:
    edit(t, lambda x: re.sub(r"LineSpacing = Input \{ Value = [\d.]+, \}", "LineSpacing = Input { Value = %s, }" % LABEL_LS,
                             re.sub(r"(Center = Input \{ Value = \{ [\d.]+, )[\d.]+( \}, \})", lambda m: m.group(1) + str(LABEL_Y) + m.group(2), x, count=1), count=1))
icons = []
for layer, f in SLOTS.items():
    name = f"MS_Icon{f}"
    fn = (ICON + f + ".png").replace("\\", "\\\\")
    icons.append(f"\t\t{name} = Loader {{\n\t\t\tNameSet = true,\n\t\t\tClips = {{\n\t\t\t\tClip {{\n\t\t\t\t\tID = \"Clip1\",\n"
                 f"\t\t\t\t\tFilename = \"{fn}\",\n\t\t\t\t\tFormatID = \"PNGFormat\",\n\t\t\t\t\tStartFrame = -1,\n"
                 "\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n\t\t\t\t\tTrimOut = 0,\n\t\t\t\t\tExtendFirst = 0,\n"
                 "\t\t\t\t\tExtendLast = 0,\n\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n"
                 f"\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = {END}\n\t\t\t\t}}\n\t\t\t}},\n\t\t\tInputs = {{\n"
                 "\t\t\t\tLoop = Input { Value = 1, },\n\t\t\t\tPostMultiplyByAlpha = Input { Value = 1, },\n\t\t\t},\n"
                 f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ 300, {len(icons) * 35 + 300} }} }},\n\t\t}},\n")
    edit("MultiMerge1", lambda x, layer=layer, name=name: x.replace(
        f'["{layer}.Center"] = Input {{',
        f'["{layer}.Foreground"] = Input {{ SourceOp = "{name}", Source = "Output", }},\n\t\t\t\t["{layer}.Center"] = Input {{', 1))
i = s.index("\tTools = {\n") + len("\tTools = {\n")
s = s[:i] + "".join(icons) + s[i:]

# ---- page 2: target (left) + sub stats (right)
for t, txt in (("PopA_LHead", L_HEAD), ("PopA_RHead", R_HEAD), ("PopA_LBody", L_BODY), ("PopA_RBody", R_BODY)):
    edit(t, lambda x, txt=txt: re.sub(r'StyledText = Input \{ Value = "(?:[^"\\]|\\.)*", \}',
                                       lambda m, txt=txt: 'StyledText = Input { Value = "%s", }' % lit(txt), x, count=1))   # function repl: keep \n literal
# title: Main Stats -> Target & Sub Stats
old = 'time < PopCtrl.Cut1 and \\"Main Stats\\" or time < PopCtrl.Cut2 and \\"Target Stats\\" or time < PopCtrl.Cut5 and \\"Relic Set\\" or \\"Planar Set\\"'
assert s.count(old) >= 1, s.count(old)
s = s.replace(old, 'time < PopCtrl.Cut1 and \\"Main Stats\\" or \\"Target & Sub Stats\\"')

# ---- relic / planar pages: not built yet -> disable their merges (don't delete)
for n in ("PopR_Img_Merge", "PopR_Title_Merge", "PopR_Body_Merge"):
    edit(n, lambda x, n=n: x.replace(f"{n} = Merge {{\n", f"{n} = Merge {{\n\t\t\tPassThrough = true,\n", 1))

# ---- 90 % navy fill (BoxRing: border ring + outer shadow under the fill, fill blended at BLEND)
T8 = "\t" * 8
old = (f"{T8}Merge1_1 = Merge {{\n{T8}\tCtrlWShown = false,\n{T8}\tInputs = {{\n"
       f"{T8}\t\tBackground = Input {{\n{T8}\t\t\tSourceOp = \"Shadow1_1\",")
assert s.count(old) == 1, s.count(old)      # main box stroke (the title box has its own fill)
for ring in ("BoxRing",):
    s = s.replace(old,
              f"{T8}{ring} = Merge {{\n{T8}\tInputs = {{\n"
              f"{T8}\t\tBackground = Input {{ SourceOp = \"PipeRouter1_1\", Source = \"Output\", }},\n"
              f"{T8}\t\tForeground = Input {{ SourceOp = \"Shadow1_1\", Source = \"Output\", }},\n"
              f"{T8}\t\tOperator = Input {{ Value = FuID {{ \"Held Out\" }}, }},\n"
              f"{T8}\t\tPerformDepthMerge = Input {{ Value = 0, }},\n{T8}\t}},\n"
              f"{T8}\tViewInfo = OperatorInfo {{ Pos = {{ 0, 115.087 }} }},\n{T8}}},\n"
              f"{T8}Merge1_1 = Merge {{\n{T8}\tCtrlWShown = false,\n{T8}\tInputs = {{\n"
              f"{T8}\t\tBlend = Input {{ Value = {BLEND}, }},\n"
              f"{T8}\t\tBackground = Input {{\n{T8}\t\t\tSourceOp = \"{ring}\",", 1)
assert s.count(old) == 0


# ---- the template is a "Fusion Generator" comp: keep the Adjustment Clip's own comp header/prefs and
# swap in only the Tools block (an Adjustment Clip import of the generator comp came out empty)
def tools_span(t):
    i = t.index("\n\tTools = ") + 1
    j0 = t.index("{", i)
    d = 0
    for j in range(j0, len(t)):
        d += {"{": 1, "}": -1}.get(t[j], 0)
        if d == 0:
            return j0, j + 1


ta, tb = tools_span(s)
ea2, eb2 = tools_span(e)
s = e[:ea2] + s[ta:tb] + e[eb2:]

assert s.count("{") == s.count("}")
open(out_path, "w", encoding="utf-8", newline="\n").write(s)
print("ok end", END)
