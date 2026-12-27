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

usage: python -I gen_hbar_pages.py <LC template comp> <empty comp of the new clip> <out.comp> <config .py>
"""
import re
import sys

tpl_path, empty_path, out_path = sys.argv[1:4]
s = open(tpl_path, encoding="utf-8").read()
e = open(empty_path, encoding="utf-8").read()
END = int(re.search(r"RenderRange = \{ 0, (\d+) \}", e).group(1))          # 7589
OLD = int(re.search(r"RenderRange = \{ 0, (\d+) \}", s).group(1))          # 4579

exec(open(sys.argv[4], encoding="utf-8").read())   # data: SLIDE IN_AT OUT_AT VIS_IN VIS_OUT SWAP VIS_IN2 MIN MAX BARS TITLES NOTES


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
show_all = globals().get("NO_SLIDE")   # optional: graph simply sits there, no board-style slide
if show_all:
    w, speed = "1", "0"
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
				Blend = Input {{ Value = 0, Expression = "{'1' if show_all else f'(time >= {IN_AT} and time <= {OUT_AT + SLIDE + 2}) and 1 or 0'}", }},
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


# ---- extra bars (B6, B7, B8 ...): clone group B5 (+ its image loader) at Position n, each merged over the stack
#      (every tool inside the clone is renamed S<n>_*, incl. ofx.* DropShadows, or Fusion links it to B5's)
prev_out = "MultiMerge1"
for n in sorted(int(x[0][1:]) for x in BARS if re.fullmatch(r"B\d+", x[0]) and int(x[0][1:]) >= 6):
    a, b = span("B5")
    g = s[a:b]
    skip_t = {"Input", "InstanceInput", "InstanceOutput", "OperatorInfo", "GroupInfo", "Number", "Polyline", "Clip"}
    names = [nm for nm, ty in re.findall(r"\n\t+(\w+) = ([\w.]+) \{", g) if (ty[0].isupper() or "." in ty) and ty not in skip_t]
    for nm in sorted(set(names), key=len, reverse=True):
        g = re.sub(r"\b%s\b" % re.escape(nm), f"S{n}_" + nm, g)
    g = g.replace("B5 = GroupOperator", f"B{n} = GroupOperator", 1).replace('SourceOp = "LC_Tomorrow"', f'SourceOp = "LC_B{n}"')
    ga, gb = span(f"S{n}_GC_2_3", 4, g)
    g = g[:ga] + set_input(g[ga:gb], "Position", n) + g[gb:]
    la, lb = span("LC_Tomorrow")
    ldr = s[la:lb].replace("LC_Tomorrow = Loader", f"LC_B{n} = Loader", 1)
    s = s[:b] + ",\n\t\t" + g.lstrip("\t") + ",\n\t\t" + ldr.lstrip("\t") + s[b:]
    over = f"RP_B{n}Over"
    # whoever read the stack so far now reads this merge
    s = re.sub(r'(Foreground = Input \{\s*SourceOp = ")%s(")' % prev_out, r"\g<1>%s\2" % over, s, count=1)
    show = [x for x in BARS if x[0] == f"B{n}"][0]
    blend = "1" if show[4] and show[5] else (f"time < {SWAP} and 1 or 0" if show[4] else f"time < {SWAP} and 0 or 1")
    new_tools += f"""		{over} = Merge {{
			NameSet = true,
			Inputs = {{
				Background = Input {{ SourceOp = "{prev_out}", Source = "Output", }},
				Foreground = Input {{ SourceOp = "S{n}_Merge8_3_2_3", Source = "Output", }},
				PerformDepthMerge = Input {{ Value = 0, }},
				Blend = Input {{ Value = 1, Expression = "{blend}", }},
			}},
			ViewInfo = OperatorInfo {{ Pos = {{ {(n - 6) * 110}, 400 }} }},
		}},
"""
    prev_out = over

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
        tool = set_input(tool, "Rows", 5, f"time < {SWAP} and {sum(1 for x in BARS if x[4])} or {globals().get('ROWS2') or sum(1 for x in BARS if x[5])}")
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
# bars with no page-2 entry are hidden on page 2 (MultiMerge1 layer of each bar group)
LAYER = {"Bnew": 8, "B2": 7, "B3": 1, "B4": 4, "B5": 6}
for grp, gc, lt, ld, rel, pla in BARS:
    if pla is None and grp in LAYER:
        L = LAYER[grp]
        edit("MultiMerge1", lambda x, L=L: x.replace(f'["Layer{L}.Foreground"] = Input {{',
                                                 f'["Layer{L}.Blend"] = Input {{ Value = 1, Expression = "time < {SWAP} and 1 or 0", }},\n\t\t\t\t["Layer{L}.Foreground"] = Input {{', 1))
# ---- title
edit("CharName_4_1", lambda x: x.replace('StyledText = Input { Value = "Light Cone", }',
                                          f'StyledText = Input {{ Value = "{TITLES[0]}", Expression = "time < {SWAP} and \\"{TITLES[0]}\\" or \\"{TITLES[1]}\\"", }}', 1))

if globals().get("TITLE_SIZE"):   # optional: long titles
    edit("CharName_4_1", lambda x: re.sub(r"\bSize = Input \{ Value = [\d.]+, \}", f"Size = Input {{ Value = {TITLE_SIZE}, }}", x, count=1))
# optional: page-2 title pushed right so a long title clears the Nihilux portrait (user: "SW 999 + Huohuo")
if globals().get("TITLE2_DX") or globals().get("TITLE1_DX"):
    _old = 'Point(0.5+((1-NoteArea.Width)/2-CharName_4_1.Center.X)*NoteArea.Switch, 0.5)'
    assert s.count(_old) == 1
    s = s.replace(_old, f'Point(0.5+((1-NoteArea.Width)/2-CharName_4_1.Center.X)*NoteArea.Switch+(time >= {SWAP} and {globals().get('TITLE2_DX') or 0} or {globals().get('TITLE1_DX') or 0})*(1-NoteArea.Switch), 0.5)')
# optional: portrait ring colours. The rotating ring's segments read MC (main colour) and the STR
# group's colour (its inner Background1_2_1_1_1); every other segment links to those by expression.
RING = globals().get("RING")   # ("#982B34", "#D1C0CA") = (MC, STR) (user)
if RING:
    _rgb = lambda h: tuple(int(h.lstrip("#")[k:k + 2], 16) / 255 for k in (0, 2, 4))

    def _ring(x, c):
        for ch, v in zip(("Red", "Green", "Blue"), c):
            x, k = re.subn(r"TopLeft%s = Input \{ Value = [\d.]+, \}" % ch, "TopLeft%s = Input { Value = %.6f, }" % (ch, v), x, count=1)
            assert k == 1
        return x
    edit("MC", lambda x: _ring(x, _rgb(RING[0])))
    _a, _b = span("STR")
    _g = s[_a:_b]
    _ia, _ib = span("Background1_2_1_1_1", 4, _g)
    s = s[:_a] + _g[:_ia] + _ring(_g[_ia:_ib], _rgb(RING[1])) + _g[_ib:] + s[_b:]
# portrait pop (Transform1Pop, template 0..60) starts with the board slide-in at IN_AT
if IN_AT:
    _a = s.index("Transform1Pop = BezierSpline {")
    _b = s.index("\n\t\t}", _a)
    _blk = re.sub(r"\[(-?[\d.]+)\] = \{", lambda m: "[%g] = {" % (float(m.group(1)) + IN_AT), s[_a:_b])
    _blk = re.sub(r"\b(LH|RH) = \{ (-?[\d.]+),", lambda m: "%s = { %g," % (m.group(1), float(m.group(2)) + IN_AT), _blk)
    s = s[:_a] + _blk + s[_b:]
# still images: hold for the whole clip (template loaders had GlobalEnd 0 / Loop 0)
s = re.sub(r"(Filename = \"E:\\\\\\\\Youtube\\\\\\\\Image[^\"]*\",(?:\n[^\n]*?){0,14}?\n\t+GlobalEnd = )0\b", lambda m: m.group(1) + str(END), s)
# old Robin header loader (file gone, nothing reads it): point at an existing image and disable, don't delete
edit("MediaIn1_1", lambda x: re.sub(r'Filename = "[^"]*"', lambda m: 'Filename = "%s"' % BARS[0][4][2], x, count=1)
     .replace("MediaIn1_1 = Loader {\n", "MediaIn1_1 = Loader {\n\t\t\tPassThrough = true,\n", 1))

# ---- NoteBox: one note per set, timed to the SRT (frame = t*60 - 43570); content cross-fades at each change
NOTES = [(f, ti.replace("\n", "\\n"), inf.replace("\n", "\\n"), ld) for f, ti, inf, ld in NOTES]
NOTE_IN = globals().get("NOTE_IN") or (60, 100)   # cfg may delay the slide-in until the narration reaches the notes (user)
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
_NO = globals().get("NOTE_OUT")   # optional (start, end): note box slides out and stays hidden
if _NO:
    _r = (_NO[1] - _NO[0]) / 3
    _out_keys = (f", RH = {{ {NOTE_IN[1] + 13.3:.1f}, 1 }} }},\n"
                 f"\t\t\t\t[{_NO[0]}] = {{ 1, LH = {{ {_NO[0] - 13.3:.1f}, 1 }}, RH = {{ {_NO[0] + _r:.1f}, 1 }} }},\n"
                 f"\t\t\t\t[{_NO[1]}] = {{ 0, LH = {{ {_NO[1] - _r:.1f}, 0 }} }}")
else:
    _out_keys = " }"
a, b = span("NoteAreaSwitch")
s = s[:a] + f"""NoteAreaSwitch = BezierSpline {{
			SplineColor = {{ Red = 242, Green = 111, Blue = 29 }},
			KeyFrames = {{
				[0] = {{ 0, RH = {{ 20, 0 }} }},
				[{NOTE_IN[0]}] = {{ 0, LH = {{ 40, 0 }}, RH = {{ {NOTE_IN[0] + 13.3:.1f}, 0 }} }},
				[{NOTE_IN[1]}] = {{ 1, LH = {{ {NOTE_IN[1] - 13.3:.1f}, 1 }}{_out_keys}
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
# a note image may be a file path instead of a loader name: it gets its own loader (clone of the first bar's)
_tpl = BARS[0][3]
for _k, _n in enumerate(NOTES):
    if _n[3].lower().endswith((".png", ".jpg", ".jpeg")):
        _nm = f"NoteLd{_k}"
        _la, _lb = span(_tpl)
        _blk = s[_la:_lb].replace(f"{_tpl} = Loader", f"{_nm} = Loader", 1)
        _blk = re.sub(r'Filename = "[^"]*"', lambda m, f=_n[3]: 'Filename = "%s"' % f, _blk, count=1)
        _blk = _blk.replace("PassThrough = true,", "", 1)
        loaders.append("\t\t" + _blk.lstrip("\t") + ",\n")
        NOTES[_k] = (_n[0], _n[1], _n[2], _nm)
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

if globals().get("NOTE_IMGW"):   # optional: narrower note image (tall standard LC art)
    edit("NoteArea", lambda x: x.replace("\t\t\tInputs = {\n", f"\t\t\tInputs = {{\n\t\t\t\tImgWidth = Input {{ Value = {NOTE_IMGW}, }},\n", 1))
# info sits below however many lines the current title has
lines = "1"
for n in NOTES:
    lines = f"((time >= {n[0]}) and {n[1].count(chr(92) + 'n') + 1} or {lines})"
edit("NoteInfo", lambda x: x.replace("NoteTitle.Size*NoteArea.TitleLineH", f"NoteTitle.Size*NoteArea.TitleLineH*{lines}", 1))
# left-align note title + info, flush with the image's left edge (user)
# text left edge = where an 0.85-wide image starts, so a narrower NOTE_IMGW image does not push the text right
LEFT = "NoteArea.Center.X+NoteFrame.Width/2-0.85*(NoteArea.Width-NoteFrame.Width)/2"
for tn in ("NoteTitle", "NoteInfo"):
    edit(tn, lambda x: x.replace('Expression = "Point(NoteArea.Center.X+NoteFrame.Width/2,', f'Expression = "Point({LEFT},', 1)
         .replace("HorizontalJustificationNew = Input { Value = 3, }",
                  "HorizontalJustificationNew = Input { Value = 0, },\n\t\t\t\tHorizontalLeftCenterRight = Input { Value = -1, }", 1))

if globals().get("LEFT_SIDEPAD") is not None:   # optional: row-title side padding (all rows follow Bnew.Input23)
    _k = s.index("LeftText_3 = TextPlus {")
    _m = re.compile(r"SidePadding = Input \{ Value = [\d.]+, \}").search(s, _k)
    s = s[:_m.start()] + f"SidePadding = Input {{ Value = {LEFT_SIDEPAD}, }}" + s[_m.end():]
i = s.index("\tTools = {\n") + len("\tTools = {\n")
s = s[:i] + new_tools + "".join(loaders) + s[i:]
# still images incl. the loaders added just above: hold for the whole clip
for _m in list(re.finditer(r"^\t\t(\w+) = Loader \{", s, re.M))[::-1]:
    if _m.group(1) == "MediaIn1":
        continue
    _a, _b = span(_m.group(1))
    s = s[:_a] + re.sub(r"(\n\t+GlobalEnd = )0\b", lambda m: m.group(1) + str(END), s[_a:_b]) + s[_b:]
assert s.count("{") == s.count("}")
open(out_path, "w", encoding="utf-8", newline="\n").write(s)
print("ok end", END, "out at", OUT_AT)
