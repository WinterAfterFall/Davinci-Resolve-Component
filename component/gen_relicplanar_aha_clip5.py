# -*- coding: utf-8 -*-
"""Relic Set -> Planar Set bar graph for Aha guide clip 5, on the V2 Adjustment Clip 01:04:19:10 (frame 259570).

Built from the user's horizontal "Light Cone" bar-graph template (V3 Adjustment Clip 01:24:45):
5 bars (Bnew + B2..B5, all driven by Bnew / GC_3Visibility), Nihilux portrait, title, hidden NoteBox.
  - Relic page: Dreamlit Actor 100 / Magical Girl 96.7 / Sacerdos 96.3 / Diviner 95.6 / SPD 2+2 95.3
  - Planar page: Broken Keel 100.9 / God's Moment of Joy 100 / Sprightly Vonwacq 99.5 / Lushaka 98.1 (4 rows)
    (values: Aeon_Aha_Script Complete.md; relic vs Dreamlit = 100, planar vs God's Moment = 100)
  - swap: GC_3Visibility 1 -> 0, names / values / images / title switch at SWAP, then 0 -> 1 (user)
  - the whole graph slides in from the right and out to the right like the explainer board
    (smoothstep + directional motion blur), no gold frame (user)
Comp frame 0 = timeline 259570 (= clip-5 frame 3731); SRT seconds -> frame: t*60 - 43570.

usage: python -I gen_relicplanar_aha_clip5.py <LC template comp> <empty comp of the new V2 clip> <out.comp>
"""
import re
import sys

tpl_path, empty_path, out_path = sys.argv[1:4]
s = open(tpl_path, encoding="utf-8").read()
e = open(empty_path, encoding="utf-8").read()
END = int(re.search(r"RenderRange = \{ 0, (\d+) \}", e).group(1))          # 7589
OLD = int(re.search(r"RenderRange = \{ 0, (\d+) \}", s).group(1))          # 4579

SLIDE = 50
IN_AT, OUT_AT = 0, END - SLIDE - 10           # board in at the clip start, gone before the 5 -> 6 transition
VIS_IN = (60, 180)                            # relic bars build (Dreamlit said at f67)
VIS_OUT = (4220, 4340)                        # relic bars out (planar talk starts f4341)
SWAP = 4342
VIS_IN2 = (4345, 4465)                        # planar bars build
MIN, MAX = 70, 101   # longer bars so the set names fit
REL = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Relic\\\\Set Relic\\\\"
PLA = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Relic\\\\Set Planar\\\\"
BOOT = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Relic\\\\Main Stats\\\\Boot.png"
# bar group: (GC tool, LeftText tool, image loader, relic (name, value, image), planar (name, value, image) or None)
BARS = [
    ("Bnew", "GC_3", "LeftText_3", "LC_Pearl", ("Dreamlit Actor", 100.0, REL + "Dreamlit Actor.png"),
     ("Broken Keel", 100.9, PLA + "Broken Keel.png")),
    ("B2", "GC_2", "LeftText_2", "LC_Evanescia", ("Magical Girl", 96.7, REL + "Magical Girl.png"),
     ("God's Moment of Joy", 100.0, PLA + "God's Moment of Joy.png")),
    ("B3", "GC_2_1", "LeftText_2_1", "LC_YaoGuang", ("Sacerdos", 96.3, REL + "Sacerdos.png"),
     ("Sprightly Vonwacq", 99.5, PLA + "vonwacq.png")),
    ("B4", "GC_2_2", "LeftText_2_2", "LC_Mushy", ("Diviner", 95.6, REL + "Diviner of Distant.png"),
     ("Lushaka", 98.1, PLA + "Lushaka.png")),
    ("B5", "GC_2_3", "LeftText_2_3", "LC_Tomorrow", ("SPD 2pc + Any 2pc", 95.3, BOOT), None),
]


def span(name, tabs=2, text=None):
    t = s if text is None else text
    m = re.search(r"^\t{%d}%s = [\w.]+ \{" % (tabs, re.escape(name)), t, re.M)
    d = 0
    for j in range(t.index("{", m.start()), len(t)):
        d += {"{": 1, "}": -1}.get(t[j], 0)
        if d == 0:
            return m.start(), j + 1


def edit(name, fn, tabs=2):
    global s
    a, b = span(name, tabs)
    s = s[:a] + fn(s[a:b]) + s[b:]


def q(t):          # text inside a "..." expression that itself sits in a "..." comp string
    return t.replace("\\", "\\\\").replace('"', '\\\\\\"')


def clamp(x):
    return f"min(max({x},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


# ---- ranges + MediaIn1 of the new clip
s = s.replace(f"RenderRange = {{ 0, {OLD} }}", f"RenderRange = {{ 0, {END} }}")
s = s.replace(f"GlobalRange = {{ 0, {OLD} }}", f"GlobalRange = {{ 0, {END} }}")
s = s.replace(f"GlobalOut = Input {{ Value = {OLD}, }}", f"GlobalOut = Input {{ Value = {END}, }}")
s = s.replace(f"GlobalEnd = {OLD}", f"GlobalEnd = {END}")
ea, eb = span("MediaIn1", text=e)
a, b = span("MediaIn1")
vi = re.search(r"\t\t\tViewInfo = OperatorInfo \{[^}]*\} \},", s[a:b])
mi = e[ea:eb]
if vi and "ViewInfo" not in mi:
    mi = mi[:-1].rstrip().rstrip(",") + ",\n" + vi.group(0) + "\n\t\t}"
s = s[:a] + mi + s[b:]

# ---- board-style slide: the graph is built on a transparent canvas, moved, blurred, then laid over MediaIn1
edit("Merge1", lambda x: x.replace('SourceOp = "MediaIn1"', 'SourceOp = "RP_Canvas"', 1))
edit("MediaOut1", lambda x: re.sub(r'(Input = Input \{\s*SourceOp = ")\w+(")', r"\1RP_Over\2", x, count=1))
pin = smooth(clamp(f"(time-{IN_AT})/{SLIDE}"))
pout = smooth(clamp(f"(time-{OUT_AT})/{SLIDE}"))
w = f"({pin}-{pout})"
speed = "+".join(f"{c}*(1-{c})" for c in (clamp(f"(time-{IN_AT})/{SLIDE}"), clamp(f"(time-{OUT_AT})/{SLIDE}")))
new_tools = f"""		RP_Canvas = Background {{
			NameSet = true,
			Inputs = {{
				Width = Input {{ Value = 1920, }},
				Height = Input {{ Value = 1080, }},
				UseFrameFormatSettings = Input {{ Value = 1, }},
				TopLeftAlpha = Input {{ Value = 0, }},
			}},
			ViewInfo = OperatorInfo {{ Pos = {{ -110, 0 }} }},
		}},
		RP_Move = Transform {{
			NameSet = true,
			Inputs = {{
				Input = Input {{ SourceOp = "Merge3", Source = "Output", }},
				Center = Input {{ Value = {{ 1.52, 0.5 }}, Expression = "Point(0.5+(1-{w})*1.02, 0.5)", }},
			}},
			ViewInfo = OperatorInfo {{ Pos = {{ 0, 300 }} }},
		}},
		RP_MoBlur = DirectionalBlur {{
			NameSet = true,
			Inputs = {{
				Input = Input {{ SourceOp = "RP_Move", Source = "Output", }},
				Type = Input {{ Value = 0, }},
				Angle = Input {{ Value = 0, }},
				Length = Input {{ Value = 0, Expression = "1.02*6*({speed})/{SLIDE}", }},
				Blend = Input {{ Value = 0, Expression = "({speed}) > 0.001 and 1 or 0", }},
			}},
			ViewInfo = OperatorInfo {{ Pos = {{ 110, 300 }} }},
		}},
		RP_Over = Merge {{
			NameSet = true,
			Inputs = {{
				Background = Input {{ SourceOp = "MediaIn1", Source = "Output", }},
				Foreground = Input {{ SourceOp = "RP_MoBlur", Source = "Output", }},
				PerformDepthMerge = Input {{ Value = 0, }},
				Blend = Input {{ Value = 0, Expression = "(time >= {IN_AT} and time <= {OUT_AT + SLIDE + 2}) and 1 or 0", }},
			}},
			ViewInfo = OperatorInfo {{ Pos = {{ 220, 300 }} }},
		}},
"""

# ---- master visibility: relic in, out, swap, planar in
a, b = span("GC_3Visibility")
keys = [(VIS_IN[0], 0), (VIS_IN[1], 1), (VIS_OUT[0], 1), (VIS_OUT[1], 0), (VIS_IN2[0], 0), (VIS_IN2[1], 1)]
rows = []
for i, (f, v) in enumerate(keys):
    parts = [str(float(v))]
    if i:
        parts.append(f"LH = {{ {f - (f - keys[i - 1][0]) / 3:.3f}, {float(v)} }}")
    if i < len(keys) - 1:
        parts.append(f"RH = {{ {f + (keys[i + 1][0] - f) / 3:.3f}, {float(v)} }}")
    rows.append(f"\t\t\t\t[{f}] = {{ {', '.join(parts)} }},")
blk = s[a:b]
ka = blk.index("KeyFrames = {")
kb = blk.index("\n\t\t\t}", ka)
s = s[:a] + blk[:ka] + "KeyFrames = {\n" + "\n".join(rows) + blk[kb:] + s[b:]


def set_input(text, name, value, expr=None):
    """replace (or add) one input on a tool block at 4-tab tool / 6-tab input level"""
    line = f"{name} = Input {{ Value = {value}, " + (f'Expression = "{expr}", ' if expr else "") + "},"
    pat = re.compile(r"\n\t\t\t\t\t\t%s = Input \{[^\n]*\}," % name + r"|\n\t\t\t\t\t\t%s = Input \{\n.*?\n\t\t\t\t\t\t\}," % name, re.S)
    if pat.search(text):
        return pat.sub(lambda m: "\n\t\t\t\t\t\t" + line, text, count=1)
    return text.replace("\t\t\t\t\tInputs = {\n", "\t\t\t\t\tInputs = {\n\t\t\t\t\t\t" + line + "\n", 1)


# ---- per bar: name, value, image (relic -> planar at SWAP)
loaders = []
for grp, gc, lt, ld, rel, pla in BARS:
    a, b = span(grp)
    g = s[a:b]
    ga, gb = span(gc, 4, g)
    tool = g[ga:gb]
    val = f"time < {SWAP} and {rel[1]} or {pla[1] if pla else MIN}"
    tool = set_input(tool, "Value", rel[1], val)
    if gc == "GC_3":
        tool = set_input(tool, "Max", MAX)
        tool = set_input(tool, "Min", MIN)
        tool = set_input(tool, "Rows", 5, f"time < {SWAP} and 5 or 4")
    g = g[:ga] + tool + g[gb:]
    ta, tb = span(lt, 4, g)
    tool = g[ta:tb]
    nm = f'time < {SWAP} and \\"{q(rel[0])}\\" or \\"{q(pla[0]) if pla else ""}\\"'
    tool = re.sub(r'StyledText = Input \{ Value = "(?:[^"\\]|\\.)*", \}',
                  lambda m: 'StyledText = Input { Value = "%s", Expression = "%s", }' % (rel[0].replace('"', '\\"'), nm),
                  tool, count=1)
    g = g[:ta] + tool + g[tb:]
    # image: the group's Foreground input reads the loader; point it at a Dissolve relic -> planar
    sw = f"RP_Img_{grp}"
    g = g.replace(f'SourceOp = "{ld}"', f'SourceOp = "{sw}"')
    s = s[:a] + g + s[b:]
    # relic image into the old loader, planar image into a new one
    edit(ld, lambda x, f=rel[2]: re.sub(r'Filename = "[^"]*"', lambda m: 'Filename = "%s"' % f, x, count=1))
    edit(ld, lambda x: x.replace("Loop = 0,", "Loop = 1,", 1))
    pl = f"RP_Planar_{grp}"
    if pla:
        la, lb = span(ld)
        blk = s[la:lb].replace(f"{ld} = Loader", f"{pl} = Loader", 1)
        blk = re.sub(r'Filename = "[^"]*"', lambda m: 'Filename = "%s"' % pla[2], blk, count=1)
        loaders.append("\t\t" + blk.lstrip("\t") + ",\n")
        fg = f'\t\t\t\tForeground = Input {{ SourceOp = "{pl}", Source = "Output", }},\n'
    else:
        fg = ""
    loaders.append(f"""		{sw} = Dissolve {{
			NameSet = true,
			Transitions = {{ [0] = "DFTDissolve" }},
			Inputs = {{
				Mix = Input {{ Value = 0, Expression = "time >= {SWAP} and 1 or 0", }},
				Background = Input {{ SourceOp = "{ld}", Source = "Output", }},
{fg}			}},
			ViewInfo = OperatorInfo {{ Pos = {{ -1540, {len(loaders) * 20 - 240} }} }},
		}},
""")
# the 5th bar has no planar entry: hide it on the planar page (4 rows)
edit("MultiMerge1", lambda x: x.replace('["Layer6.Foreground"] = Input {',
                                         f'["Layer6.Blend"] = Input {{ Value = 1, Expression = "time < {SWAP} and 1 or 0", }},\n\t\t\t\t["Layer6.Foreground"] = Input {{', 1))
# ---- title
edit("CharName_4_1", lambda x: x.replace('StyledText = Input { Value = "Light Cone", }',
                                          f'StyledText = Input {{ Value = "Relic Set", Expression = "time < {SWAP} and \\"Relic Set\\" or \\"Planar Set\\"", }}', 1))

# still images: hold for the whole clip (template loaders had GlobalEnd 0 / Loop 0)
s = re.sub(r"(Filename = \"E:\\\\\\\\Youtube\\\\\\\\Image[^\"]*\",(?:\n[^\n]*?){0,14}?\n\t+GlobalEnd = )0\b", lambda m: m.group(1) + str(END), s)
# old Robin header loader (file gone, nothing reads it): point at an existing image and disable, don't delete
edit("MediaIn1_1", lambda x: re.sub(r'Filename = "[^"]*"', lambda m: 'Filename = "%s"' % (PLA + "Broken Keel.png"), x, count=1)
     .replace("MediaIn1_1 = Loader {\n", "MediaIn1_1 = Loader {\n\t\t\tPassThrough = true,\n", 1))

# ---- NoteBox: one note per set, timed to the SRT (frame = t*60 - 43570); content cross-fades at each change
NOTES = [  # (start frame, title, Thai info, image loader) -- bullet pattern + fonts copied from the clip-4 Eidolon note
    (0, "Dreamlit Actor", "• เป้าหมายได้ระดับปิติสุข +16%\n  นาน 3 เทิร์น (รวม Emanator 36%)\n• แต้มเจ๋งแจ๋ว 10 ขึ้นไป\n  ทั้งทีม CRIT DMG +12%\n• ดาเมจ 100%", "LC_Pearl"),
    (1082, "Diviner of\nDistant Reach", "• CRIT Rate +10% (SPD 120)\n  และ +18% (SPD 160)\n• ทั้งทีมระดับปิติสุข +10%\n• ใส่คนเดียวในทีม\n  ดาเมจ ~95.3-95.6%", "LC_Mushy"),
    (3350, "Magical Girl", "• ทางเลือกเมื่อเล่นคู่ EMC\n  เป็นตัวทำดาเมจหลัก\n• ดาเมจ ~96.7%", "LC_Evanescia"),
    (4075, "SPD 2pc + Any 2pc", "• ยังไม่ได้ฟาร์มเซตไหน\n  ใช้เซตยำไปก่อนได้\n• ดาเมจ ~95.3%", "LC_Tomorrow"),
    (SWAP, "Broken Keel", "• Effect RES ถึง 30%\n  ทั้งทีม CRIT DMG +10%\n• ต้องเก็บ Effect RES ให้ถึงก่อน\n• ดาเมจ ~100.9%", "RP_Planar_Bnew"),
    (5200, "God's Moment\nof Joy", "• SPD +6%\n• ปิติสุขถึง 40% เข้าไฟต์\n  เร่งแอคชัน 40% (รวม Trace 70%)\n• แทบได้เล่นก่อนทุกครั้ง\n• ดาเมจ 100%", "RP_Planar_B2"),
    (6096, "Sprightly Vonwacq", "• SPD ถึง 120 เข้าไฟต์\n  เร่งแอคชัน 40%\n• Energy Regen ไม่มีผล\n  (ใช้ Wishpower แทนพลังงาน)\n• ดาเมจ ~99.5%", "RP_Planar_B3"),
    (6727, "Sprightly Vonwacq", "• 3 เซตแรกต่างกันไม่ถึง 1.5%\n• เลือกจากสเตตัสที่ดีที่สุด", "RP_Planar_B3"),
    (7144, "Lushaka", "• ใช้ได้ถ้าช่องซ้ายสุด\n  เป็นทีมของ Sparxie\n• ดาเมจ ~98.1%", "RP_Planar_B4"),
]
NOTES = [(f, ti.replace("\n", "\\n"), inf.replace("\n", "\\n"), ld) for f, ti, inf, ld in NOTES]
NOTE_IN = (60, 100)
FADE = 12


def pick(i_field):
    # nested from the last change backwards so it reads: time>=Cn and Tn or (time>=Cn-1 and ... )
    ex = f'\\"{q(NOTES[0][i_field])}\\"'
    for n in NOTES[1:]:
        ex = f'(time >= {n[0]}) and \\"{q(n[i_field])}\\" or ({ex})'
    return ex


fade = "1"
for n in NOTES[1:]:
    fade = f"min({fade}, min(abs(time-{n[0]})/{FADE},1))"
a, b = span("NoteAreaSwitch")
s = s[:a] + f"""NoteAreaSwitch = BezierSpline {{
			SplineColor = {{ Red = 242, Green = 111, Blue = 29 }},
			KeyFrames = {{
				[0] = {{ 0, RH = {{ 20, 0 }} }},
				[{NOTE_IN[0]}] = {{ 0, LH = {{ 40, 0 }}, RH = {{ {NOTE_IN[0] + 13.3:.1f}, 0 }} }},
				[{NOTE_IN[1]}] = {{ 1, LH = {{ {NOTE_IN[1] - 13.3:.1f}, 1 }} }}
			}}
		}}""" + s[b:]
edit("NoteTitle", lambda x: x.replace('StyledText = Input { Value = "Title", }',
                                       f'StyledText = Input {{ Value = "{NOTES[0][1]}", Expression = "{pick(1)}", }}', 1)
     .replace("Size = Input { Value = 0.06, }", "Size = Input { Value = 0.042, }", 1)
     .replace('Font = Input { Value = "Open Sans", }', 'Font = Input { Value = "Open Sans Sukhumvit", }', 1))
edit("NoteInfo", lambda x: x.replace('StyledText = Input { Value = "Info line 1\\nInfo line 2", }',
                                      f'StyledText = Input {{ Value = "", Expression = "{pick(2)}", }}', 1)
     .replace('Font = Input { Value = "Open Sans", }', 'Font = Input { Value = "Quark", }', 1)
     .replace('Style = Input { Value = "Regular", }', 'Style = Input { Value = "Bold", }', 1)
     .replace("Size = Input { Value = 0.035, }", "Size = Input { Value = 0.032, }", 1))
for m in ("NoteImage_Merge", "NoteTitle_Merge", "NoteInfo_Merge"):
    edit(m, lambda x: x.replace("PerformDepthMerge = Input { Value = 0, }",
                                f'PerformDepthMerge = Input {{ Value = 0, }},\n\t\t\t\tBlend = Input {{ Value = 1, Expression = "{fade}", }}', 1))
# note image: chain of Dissolves over the set loaders, MediaIn3 (old media-pool Tengoku) disabled
prev = NOTES[0][3]
for k, n in enumerate(NOTES[1:], 1):
    nm = f"RP_NImg{k}"
    loaders.append(f"""		{nm} = Dissolve {{
			NameSet = true,
			Transitions = {{ [0] = "DFTDissolve" }},
			Inputs = {{
				Mix = Input {{ Value = 0, Expression = "time >= {n[0]} and 1 or 0", }},
				Background = Input {{ SourceOp = "{prev}", Source = "Output", }},
				Foreground = Input {{ SourceOp = "{n[3]}", Source = "Output", }},
			}},
			ViewInfo = OperatorInfo {{ Pos = {{ {k * 110 - 1000}, -400 }} }},
		}},
""")
    prev = nm
edit("NoteImage", lambda x: x.replace('SourceOp = "MediaIn3"', f'SourceOp = "{prev}"', 1))
edit("MediaIn3", lambda x: x.replace("MediaIn3 = Loader {\n", "MediaIn3 = Loader {\n\t\t\tPassThrough = true,\n", 1))

# info sits below however many lines the current title has
lines = "1"
for n in NOTES:
    lines = f"((time >= {n[0]}) and {n[1].count(chr(92) + 'n') + 1} or {lines})"
edit("NoteInfo", lambda x: x.replace("NoteTitle.Size*NoteArea.TitleLineH", f"NoteTitle.Size*NoteArea.TitleLineH*{lines}", 1))
# left-align note title + info, flush with the image's left edge (user)
LEFT = "NoteArea.Center.X+NoteFrame.Width/2-NoteArea.ImgWidth*(NoteArea.Width-NoteFrame.Width)/2"
for tn in ("NoteTitle", "NoteInfo"):
    edit(tn, lambda x: x.replace('Expression = "Point(NoteArea.Center.X+NoteFrame.Width/2,', f'Expression = "Point({LEFT},', 1)
         .replace("HorizontalJustificationNew = Input { Value = 3, }",
                  "HorizontalJustificationNew = Input { Value = 0, },\n\t\t\t\tHorizontalLeftCenterRight = Input { Value = -1, }", 1))

i = s.index("\tTools = {\n") + len("\tTools = {\n")
s = s[:i] + new_tools + "".join(loaders) + s[i:]
assert s.count("{") == s.count("}")
open(out_path, "w", encoding="utf-8", newline="\n").write(s)
print("ok end", END, "out at", OUT_AT)
