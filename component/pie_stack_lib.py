"""Build a WAF pie-chart comp for an Adjustment Clip: PopupTextBoxWithTitle box holding
two PieChartV2 stacks (before / after) + caption texts. Usage: python build_pie.py spec.json"""
import re, sys, json, math, os

MAC = os.path.expandvars(r"%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Macros")
PIE = open(os.path.join(MAC, "PieChartV2.setting"), encoding="utf-8").read()
POP = open(os.path.join(MAC, "Popup Text Box With Title.setting"), encoding="utf-8").read()
COLORS = ["#C68D1C", "#E9AC30", "#FFB149", "#FFD48A", "#FFE7BF", "#FFF3DE"]
TITLE_SIZES = [0.05, 0.044, 0.04, 0.036]
LABEL_SIZES = [0.044, 0.04, 0.036, 0.034]


def match_brace(t, i):
    d = 0
    while True:
        c = t[i]
        if c == "{": d += 1
        elif c == "}":
            d -= 1
            if d == 0: return i
        elif c == '"':
            i += 1
            while t[i] != '"':
                if t[i] == "\\": i += 1
                i += 1
        i += 1


def group_body(macro):
    """Return '<Name> = GroupOperator { ... }' text of the macro's single group."""
    m = re.search(r"\n\t\t(\w+) = (GroupOperator|MacroOperator) \{", macro)
    s = m.start() + 1
    e = match_brace(macro, macro.index("{", m.end() - 1))
    return m.group(1), macro[s:e + 1]


def inner_names(block):
    return [n for n, _ in re.findall(r'^\t{3,}(\w+) = (?!Input\b|InstanceInput|InstanceOutput|OperatorInfo|GroupInfo|PipeRouterInfo|ordered)([\w.]+) \{$', block, re.M)]


def rename(block, mapping):
    # tool definitions
    def defn(m):
        return m.group(1) + mapping.get(m.group(2), m.group(2)) + m.group(3)
    block = re.sub(r'^(\t+)(\w+)( = [\w.]+ \{)$', lambda m: m.group(1) + (mapping.get(m.group(2), m.group(2)) if not m.group(2).startswith("Input") else m.group(2)) + m.group(3), block, flags=re.M)
    block = re.sub(r'SourceOp = "(\w+)"', lambda m: 'SourceOp = "%s"' % mapping.get(m.group(1), m.group(1)), block)
    # expressions
    def expr(m):
        s = m.group(0)
        return re.sub(r'\b(\w+)\.', lambda k: (mapping[k.group(1)] if k.group(1) in mapping else k.group(1)) + ".", s)
    block = re.sub(r'Expression = "(?:[^"\\]|\\.)*"', expr, block)
    return block


def set_input(block, tool, inp, value_src):
    """Set/replace `inp = Input { ... }` inside tool's Inputs (value_src is the inner text)."""
    i = block.index("\t%s = " % tool)
    ob = block.index("{", i)
    end = match_brace(block, ob)
    j = block.index("Inputs = {", i)
    assert j < end, (tool, inp)
    jb = block.index("{", j)
    je = match_brace(block, jb)
    body = block[jb + 1:je]
    key = inp if re.match(r"^\w+$", inp) else '["%s"]' % inp
    pat = re.compile(r'(\n\t+)%s = Input \{' % re.escape(key))
    m = pat.search(body)
    ind = re.search(r"\n(\t+)\w", body)
    ind = ind.group(1) if ind else "\t" * 6
    new = "%s = Input { %s }," % (key, value_src)
    if m:
        s = m.start() + len(m.group(1))
        e = match_brace(body, body.index("{", s))
        tail = e + 1
        if body[tail:tail + 1] == ",": tail += 1
        body = body[:s] + new + body[tail:]
    else:
        body = "\n" + ind + new + body
    return block[:jb + 1] + body + block[je:]


def val(v):
    if isinstance(v, str): return 'Value = "%s",' % v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    if isinstance(v, (list, tuple)): return "Value = { %s }," % ", ".join(repr(float(x)) for x in v)
    return "Value = %r," % float(v)


def spline(name, keys, color="{ Red = 240, Green = 160, Blue = 40 }"):
    keys = sorted(keys)
    out = []
    for i, (f, v) in enumerate(keys):
        p = ["%r" % float(v)]
        if i: p.append("LH = { %r, %r }" % (f - (f - keys[i-1][0]) / 3, float(v)))
        if i < len(keys) - 1: p.append("RH = { %r, %r }" % (f + (keys[i+1][0] - f) / 3, float(v)))
        out.append("\t\t\t\t[%d] = { %s }," % (f, ", ".join(p)))
    return "\t\t%s = BezierSpline {\n\t\t\tSplineColor = %s,\n\t\t\tKeyFrames = {\n%s\n\t\t\t}\n\t\t},\n" % (name, color, "\n".join(out))


def hexrgb(h):
    h = h.lstrip("#"); return [int(h[j:j+2], 16) / 255.0 for j in (0, 2, 4)]


def text_tool(name, text, center, size, color=(1, 1, 1), blend_src=None, font="Sukhumvit Set", style="Bold"):
    return ("\t\t%s = TextPlus {\n\t\t\tInputs = {\n\t\t\t\tWidth = Input { Value = 1920, },\n\t\t\t\tHeight = Input { Value = 1080, },\n"
            "\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n\t\t\t\tCenter = Input { Value = { %r, %r }, },\n"
            "\t\t\t\tStyledText = Input { %s },\n\t\t\t\tFont = Input { Value = \"%s\", },\n\t\t\t\tStyle = Input { Value = \"%s\", },\n"
            "\t\t\t\tSize = Input { Value = %r, },\n\t\t\t\tRed1 = Input { Value = %r, },\n\t\t\t\tGreen1 = Input { Value = %r, },\n\t\t\t\tBlue1 = Input { Value = %r, },\n"
            "\t\t\t\tVerticalJustificationNew = Input { Value = 3, },\n\t\t\t\tHorizontalJustificationNew = Input { Value = 3, },\n\t\t\t},\n\t\t},\n"
            ) % (name, center[0], center[1], val(text), font, style, size, color[0], color[1], color[2])


def merge(name, bg, fg, blend=None):
    b = ""
    if blend is not None:
        b = "\t\t\t\tBlend = Input { SourceOp = \"%s\", Source = \"Value\", },\n" % blend
    return ("\t\t%s = Merge {\n\t\t\tInputs = {\n%s\t\t\t\tBackground = Input { SourceOp = \"%s\", Source = \"Output\", },\n"
            "\t\t\t\tForeground = Input { SourceOp = \"%s\", Source = \"Output\", },\n\t\t\t\tPerformDepthMerge = Input { Value = 0, },\n\t\t\t},\n\t\t},\n") % (name, b, bg, fg)


def pie_stack(tag, slices, center, height, switch_spline, ccw=1, position=0.25, line1=0.07, line2=0.07):
    """slices: list of (label, percent, color?) sorted big->small. returns (tools_text, top_tool_name)."""
    slices = sorted(slices, key=lambda s: -s[1])
    total_before = 0.0
    tools, names = "", []
    for i, s in enumerate(slices):
        label, pct = s[0], s[1]
        value = 100.0 - total_before
        hi = value / 100.0
        lo = (100.0 - total_before - pct) / 100.0 if i < len(slices) - 1 else 0.0
        # pie drawn from Position (0.25 = 12 o'clock) CCW for 'value' fraction; this slice's own wedge = [lo, hi] of that sweep
        a_hi = position * 360 + hi * 360 * (1 if ccw else -1)
        a_lo = position * 360 + (100.0 - total_before - pct) / 100.0 * 360 * (1 if ccw else -1)
        if i == len(slices) - 1: a_lo = position * 360
        ang = (a_hi + a_lo) / 2.0 if len(s) < 4 or s[3] is None else s[3]
        total_before += pct
        gname, block = group_body(PIE)
        inn = inner_names(block)
        suf = "_%s%d" % (tag, i)
        mp = {n: n + suf for n in inn}
        block = rename(block, mp)
        new_g = gname + suf
        block = block.replace(gname + " = ", new_g + " = ", 1)
        col = hexrgb(s[2] if len(s) > 2 and s[2] else COLORS[min(i, len(COLORS) - 1)])
        R = lambda t, inp, v: set_input(block, mp[t], inp, v)
        block = block.replace("RW%s.Value" % suf, repr(float(value)))
        block = R("Ellipse1", "WritePosition", val(position))
        block = R("MatteControl1", "Garbage.MaskInverted", val(ccw))
        block = R("CC", "Height", val(height))
        block = R("CC", "Center", val(center))
        block = R("Ellipse1", "Center", val(center))
        block = R("Rectangle1", "Center", val(center))
        if i == 0:
            block = R("CC", "Switch", 'SourceOp = "%s", Source = "Value",' % switch_spline)
        else:
            block = R("CC", "Switch", 'Value = 0, Expression = "%s.Switch",' % ("CC_%s0" % tag))
        block = R("Color", "TopLeftRed", val(col[0]))
        block = R("Color", "TopLeftGreen", val(col[1]))
        block = R("Color", "TopLeftBlue", val(col[2]))
        block = R("LineAngle", "Angle", val(ang % 360))
        block = R("Line1", "Width", val(line1))
        block = R("Line2", "Width", val(line2))
        block = R("Title", "StyledText", val(label))
        block = R("Title", "Size", val(TITLE_SIZES[min(i, 3)]))
        block = R("PC", "Percent", val(pct))
        block = R("PC", "Size", val(LABEL_SIZES[min(i, 3)]))
        tools += "\t\t" + block.strip() + ",\n"
        names.append("Merge8" + suf)
    return tools, names


def build(spec):
    base = open(spec["base"], encoding="utf-8").read()
    clip_end = spec["clip_end"]
    # keep header + MediaIn1, Left, Right, MediaOut1 from base
    ti = base.index("\tTools = {") + len("\tTools = {")
    te = match_brace(base, base.index("{", base.index("\tTools = {")))
    tools_txt = base[ti:te]
    keep = ""
    for nm in ("MediaIn1", "Left", "Right", "MediaOut1"):
        i = tools_txt.index("\t\t%s = " % nm)
        e = match_brace(tools_txt, tools_txt.index("{", i))
        keep += tools_txt[i:e + 1] + ",\n"
    keep = keep.replace('SourceOp = "Merge1",', 'SourceOp = "FinalMerge",', 1)

    T = ""
    # popup
    pname, pblock = group_body(POP)
    close = clip_end - 60
    shift = close - 1335
    def shift_keys(m):
        f = int(m.group(1))
        return "[%d] =" % (f + shift if f >= 1000 else f)
    pblock = re.sub(r"\[(\d+)\] =", shift_keys, pblock)
    pblock = re.sub(r"(\{ )(\d{4}(?:\.\d+)?)(, )", lambda m: m.group(1) + (repr(float(m.group(2)) + shift) if float(m.group(2)) >= 1000 else m.group(2)) + m.group(3), pblock)
    pblock = set_input(pblock, "TextTitle", "StyledText", val(spec["header"]))
    pblock = set_input(pblock, "TextTitle", "Size", val(spec.get("header_size", 0.05)))
    if "box_w" in spec: pblock = set_input(pblock, "Main_CC", "MaxW", val(spec["box_w"]))
    if "box_h" in spec: pblock = set_input(pblock, "Main_CC", "MaxH", val(spec["box_h"]))
    if "title_w" in spec: pblock = set_input(pblock, "Title_CC", "MaxW", val(spec["title_w"]))
    # popup content input
    pblock = pblock.replace("\t\t\tInputs = ordered() {", "\t\t\tInputs = ordered() {", 1)
    T += "\t\t" + pblock.strip() + ",\n"

    # content
    T += ("\t\tContentBG = Background {\n\t\t\tInputs = {\n\t\t\t\tWidth = Input { Value = 1920, },\n\t\t\t\tHeight = Input { Value = 1080, },\n"
          "\t\t\t\tUseFrameFormatSettings = Input { Value = 1, },\n\t\t\t\tTopLeftAlpha = Input { Value = 0, },\n\t\t\t},\n\t\t},\n")
    prev = "ContentBG"
    k = 0
    for pi, pie in enumerate(spec["pies"]):
        sw = "PieSwitch%d" % pi
        T += spline(sw, [(0, 0), (pie["start"], 0), (pie["start"] + 150, 1)])
        tt, names = pie_stack("P%d" % pi, pie["slices"], pie["center"], pie["height"], sw,
                              line1=pie.get("line1", 0.07), line2=pie.get("line2", 0.07))
        T += tt
        for n in names:
            k += 1; m = "CM%d" % k
            T += merge(m, prev, n); prev = m
    for ti_, tx in enumerate(spec["texts"]):
        nm = "Cap%d" % ti_
        bl = "CapBlend%d" % ti_
        T += spline(bl, [(0, 0), (tx["start"], 0), (tx["start"] + 30, 1)])
        T += text_tool(nm, tx["text"], tx["center"], tx["size"], tuple(hexrgb(tx.get("color", "#FFFFFF"))))
        k += 1; m = "CM%d" % k
        T += merge(m, prev, nm, blend=bl); prev = m
    # wire popup insert
    T = T.replace("\t\t" + pname + " = GroupOperator {", "\t\t" + pname + " = GroupOperator {", 1)
    T += merge("FinalMerge", "MediaIn1", "Merge5")
    out = base[:ti] + "\n" + keep + T + "\t" + base[te:]
    out = set_input(out, "Merge2_1", "Foreground", 'SourceOp = "%s", Source = "Output",' % prev)
    out = re.sub(r'SourceOp = "((?:PieChartV2_P\d+)|PopupTextBoxWithTitle1)", Source = "Output"', r'SourceOp = "", Source = "Output1"', out)
    open(spec["out"], "w", encoding="utf-8", newline="\n").write(out)
    print("wrote", spec["out"])


if __name__ == "__main__":
    build(json.load(open(sys.argv[1], encoding="utf-8")))
