"""Shared code for the generated graph Groups (V_BarGraph(Picture), Graph_CharacterPanel, Graph_InfoPanel).

tools: name -> dict(type, inputs, controls, pos); inputs are made with V (value), E (expression), L (link).
write + check the .setting, evaluate every expression with Resolve's own Lua (fuscript, Resolve need not run),
and render() the node network with PIL/numpy. render() follows my understanding of the nodes, it is not Fusion.
"""
import json
import math
import os
import re
import subprocess

FONT, LINE, BASE = "Open Sans Sukhumvit", 1.747, 0.3555   # Size x canvas width per em / centre-to-baseline, in em (checked in Resolve)
THEMES = [("Red", 18, .125, .35), ("Orange", 38, .115, .39), ("Gold", 80, .010, .34), ("Green", 155, .075, .36), ("Teal", 200, .068, .38),
          ("Blue", 258, .105, .37), ("Purple", 300, .115, .37), ("Pink", 355, .125, .43), ("Silver", 275, .008, .40)]


def ok(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l, m, s = ((L + .3963377774 * a + .2158037573 * b) ** 3, (L - .1055613458 * a - .0638541728 * b) ** 3,
               (L - .0894841775 * a - 1.2914855480 * b) ** 3)
    rgb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
           -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)
    return [round(min(1, max(0, 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)), 4) for v in rgb]


def pick(vals):
    """Lua: the value for the chosen theme (combo index starts at 0)"""
    return "({" + ", ".join(f"{v:g}" for v in vals) + "})[math.floor(Theme + 1.5)]"


def V(v):
    return dict(value=v)


def E(expr, v=0):
    assert "--" not in expr, expr      # would start a Lua comment
    return dict(value=v, expr=expr)


def L(src, out="Output"):
    return dict(src=src, out=out)


def raw(s):
    return dict(raw=s)


def fuid(s):
    return raw('FuID { "%s" }' % s)


def slider(name, default, lo, hi, page="Controls", integer=False, amin=None, amax=None):
    return dict(LINKS_Name=name, LINKID_DataType="Number", INPID_InputControl="SliderControl", INP_Default=default,
                INP_MinScale=lo, INP_MaxScale=hi, INP_MinAllowed=lo if amin is None else amin,
                INP_MaxAllowed=hi if amax is None else amax, INP_Integer=integer, ICS_ControlPage=page)


def combo(name, strings):
    return dict(LINKS_Name=name, LINKID_DataType="Number", INPID_InputControl="ComboControl", INP_Default=0, INP_Integer=True,
                ICS_ControlPage="Controls", CC_LabelPosition="Horizontal", _strings=strings)


def checkbox(name, default):
    return dict(slider(name, default, 0, 1, integer=True), INPID_InputControl="CheckboxControl")


def textbox(name, default="", lines=1):
    """one-line text; an expression reads it with .Value"""
    return dict(LINKS_Name=name, LINKID_DataType="Text", INPID_InputControl="TextEditControl", INP_Default=default, TEC_Lines=lines,
                TEC_Wrap=False, ICS_ControlPage="Controls")


def PT(x=.5, y=.5):
    return f"{{ {x:.6g}, {y:.6g} }}"


def point(name):
    """X and Y in one row like a Center; 0.5, 0.5 = the designed place"""
    return dict(LINKS_Name=name, LINKID_DataType="Point", INPID_InputControl="OffsetControl", INP_DefaultX=.5, INP_DefaultY=.5, ICS_ControlPage="Controls")


def header(name, count, open_=True):
    return dict(LINKS_Name=name, LINKID_DataType="Number", INPID_InputControl="LabelControl", LBLC_DropDownButton=True,
                LBLC_NumInputs=count, INP_Integer=False, INP_External=False, INP_Passive=True, INP_Default=1 if open_ else 0, ICS_ControlPage="Controls")


# ------------------------------------------------------------------ write
def lit(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return v if v.startswith("{") else json.dumps(v, ensure_ascii=False)
    return f"{v:.10g}"


def input_text(d):
    if "raw" in d:
        return f"Input {{ Value = {d['raw']}, }}"
    if "src" in d:
        return f'Input {{ SourceOp = "{d["src"]}", Source = "{d["out"]}", }}'
    e = f" Expression = {json.dumps(d['expr'], ensure_ascii=False)}," if "expr" in d else ""
    return f"Input {{ Value = {lit(d['value'])},{e} }}"


def loader_text(name, t):
    """a still PNG with transparency, held for the whole comp"""
    return [f"\t\t\t\t{name} = Loader {{", "\t\t\t\t\tNameSet = true,",
            f'\t\t\t\t\tClips = {{ Clip {{ ID = "Clip1", Filename = {lit(t["file"])}, FormatID = "PNGFormat", StartFrame = -1, LengthSetManually = true, TrimIn = 0, TrimOut = 0, ExtendFirst = 0, ExtendLast = 0, Loop = 1, AspectMode = 0, Depth = 0, TimeCode = 0, GlobalStart = 0, GlobalEnd = 100000 }} }},',
            '\t\t\t\t\tInputs = { PostMultiplyByAlpha = Input { Value = 1, }, ["Gamut.SLogVersion"] = Input { Value = FuID { "SLog2" }, }, },',
            f"\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {t['pos'][0]}, {t['pos'][1]} }} }},", "\t\t\t\t},"]


def bare(tools, n, key, expr):
    """names of the tool's own inputs that an expression uses without the tool in front"""
    return [w for w in re.findall(r"(?<![\w.\"])[A-Z]\w*", expr) if w in tools[n]["inputs"] and w != key]


def shared(tools, names):
    """The values of these tools move to linked Calculation modifiers. Fusion keeps the result of a link, so each value is worked out once per frame however many
    expressions read it; a plain expression runs again on every read (tested in Resolve 2026-12-27: 20 readers 25.5 -> 4 ms). Returns the tools as they are written."""
    out = dict(tools)
    for n in names:
        t = out[n] = dict(tools[n], inputs=dict(tools[n]["inputs"]))
        for k, d in tools[n]["inputs"].items():
            if "expr" in d:
                e = d["expr"]
                for w in set(bare(tools, n, k, e)):
                    e = re.sub(rf"(?<![\w.\"]){w}\b", f"{n}.{w}", e)
                out[f"{n}_{k}"] = dict(type="Calculation", inputs=dict(FirstOperand=E(e), SecondOperand=V(0)), controls={})
                t["inputs"][k] = L(f"{n}_{k}", "Result")
    if not names:
        return out
    # inputs of the other nodes: one that only passes a shared value on is linked straight to it, and an expression used more than once becomes a shared value too
    num = lambda n, k, d: "expr" in d and k not in ("Center", "StyledText", "Font", "Style", "Start", "End") and tools[n]["type"] != "Calculation"
    count = {}
    for n, t in tools.items():
        for k, d in t["inputs"].items():
            if n not in names and num(n, k, d):
                count[d["expr"]] = count.get(d["expr"], 0) + 1
    twice, first = {}, names[-1]
    for n, t in tools.items():
        if n in names:
            continue
        new = dict(t["inputs"])
        for k, d in t["inputs"].items():
            if num(n, k, d):
                m = re.fullmatch(r"([A-Z]{2}_\w+)\.(\w+)", d["expr"])
                if m and f"{m[1]}_{m[2]}" in out:
                    new[k] = L(f"{m[1]}_{m[2]}", "Result")
                elif count[d["expr"]] > 1:
                    if d["expr"] not in twice:
                        q = twice[d["expr"]] = f"{first}_Same{len(twice) + 1}"
                        out[q] = dict(type="Calculation", inputs=dict(FirstOperand=E(d["expr"]), SecondOperand=V(0)), controls={})
                    new[k] = L(twice[d["expr"]], "Result")
        out[n] = dict(t, inputs=new)
    return out


def write(path, group, tools, mains, pub, output, more=()):
    """mains: [(tool, input, name)] picture inputs; pub: [(tool, input, page, name, default)]"""
    o = ["{", "\tTools = ordered() {", f"\t\t{group} = GroupOperator {{", "\t\t\tCtrlWZoom = false,", "\t\t\tNameSet = true,", "\t\t\tInputs = ordered() {"]
    for i, (op, src, name) in enumerate(mains, 1):
        o.append(f'\t\t\t\tMainInput{i} = InstanceInput {{\n\t\t\t\t\tSourceOp = "{op}",\n\t\t\t\t\tSource = "{src}",\n\t\t\t\t\tName = "{name}",\n\t\t\t\t}},')
    fonts = list(dict.fromkeys(q[0] for q in pub if q[1] == "Font"))
    for k, (op, src, page, name, default) in enumerate(pub, 1):
        o.append(f'\t\t\t\tInput{k} = InstanceInput {{\n\t\t\t\t\tSourceOp = "{op}",\n\t\t\t\t\tSource = "{src}",\n\t\t\t\t\tPage = "{page}",'
                 + (f"\n\t\t\t\t\tControlGroup = {fonts.index(op) + 1}," if src in ("Font", "Style") else f'\n\t\t\t\t\tName = "{name}",' if name else "")      # Resolve draws font + style as one control
                 + (f"\n\t\t\t\t\tDefault = {lit(default)}," if default is not None else "") + "\n\t\t\t\t},")
    # extra outputs need ordered(): a plain table comes out in any order. On the closed tile the 1st output sits on the right side, the 2nd and 3rd below it, left to right. Resolve itself saves and copies them as a plain table, which came back in key order 3, 1, 2: hence the numbering (tested 2026-12-27)
    o += ["\t\t\t},", "\t\t\tOutputs = " + ("ordered() {" if more else "{"), f'\t\t\t\tMainOutput{len(more) + 1} = InstanceOutput {{\n\t\t\t\t\tSourceOp = "{output}",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}}' + "".join(f',\n\t\t\t\tMainOutput{k} = InstanceOutput {{\n\t\t\t\t\tSourceOp = "{op}",\n\t\t\t\t\tSource = "{src}",\n\t\t\t\t\tName = "{name}",\n\t\t\t\t}}' for k, (op, src, name) in enumerate(more, 1)), "\t\t\t},",
          "\t\t\tViewInfo = GroupInfo {", "\t\t\t\tPos = { 0, 0 },",
          "\t\t\t\tFlags = {\n\t\t\t\t\tAllowPan = false,\n\t\t\t\t\tAutoSnap = true,\n\t\t\t\t\tRemoveRouters = true\n\t\t\t\t},",
          "\t\t\t\tSize = { 1200, 420, 600, 24.2424 },", '\t\t\t\tDirection = "Horizontal",', '\t\t\t\tPipeStyle = "Direct",',
          "\t\t\t\tScale = 1,", "\t\t\t\tOffset = { 0, 0 }", "\t\t\t},", "\t\t\tTools = ordered() {"]
    for n, t in tools.items():
        if t["type"] == "Loader":
            o += loader_text(n, t)
            continue
        o += [f"\t\t\t\t{n} = {t['type']} {{", "\t\t\t\t\tCtrlWZoom = false,", "\t\t\t\t\tNameSet = true,", "\t\t\t\t\tInputs = {"]
        o += [f"\t\t\t\t\t\t{k} = {input_text(d)}," for k, d in t["inputs"].items()]
        o += ["\t\t\t\t\t},"] + ([f"\t\t\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {t['pos'][0]}, {t['pos'][1]} }} }},"] if "pos" in t else [])
        if t["controls"]:
            o.append("\t\t\t\t\tUserControls = ordered() {")
            for cid, c in t["controls"].items():
                items = [f"{{ CCS_AddString = {json.dumps(s)} }}" for s in c.get("_strings", [])]
                items += [f"{k} = {lit(v)}" for k, v in c.items() if k != "_strings"]
                o.append(f"\t\t\t\t\t\t{cid} = {{ {', '.join(items)} }},")
            o.append("\t\t\t\t\t}")
        o.append("\t\t\t\t},")
    o += ["\t\t\t}", "\t\t}", "\t},", f'\tActiveTool = "{group}"', "}"]
    s = "\n".join(o) + "\n"
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    check(s, tools, pub)
    print("wrote", path)


def check(s, tools, pub):
    bare = re.sub(r'"(?:[^"\\]|\\.)*"', '""', s)
    assert bare.count("{") == bare.count("}"), "braces"
    assert all(len(re.findall(r'(?<!\\)"', l)) % 2 == 0 for l in s.split("\n")), "quotes"
    for src in re.findall(r'SourceOp = "([^"]+)"', s):
        assert src in tools, src
    for op, src, *_ in pub:
        assert src in tools[op]["inputs"] or src in tools[op]["controls"], (op, src)
    back, deps = [], {n: set() for n in tools}
    for n, t in tools.items():
        for d in t["inputs"].values():
            if "src" in d and "pos" not in tools[d["src"]]:
                deps[n].add(d["src"])
            elif "src" in d:
                a, b = tools[d["src"]]["pos"], t["pos"]
                if b[0] < a[0] or b[1] < a[1]:
                    back.append((d["src"], n))
                deps[n].add(d["src"])
            if "expr" in d:
                refs = set(re.findall(r"\b([A-Z]{2}_\w+)\.(\w+)", d["expr"]))
                for r, c in refs:
                    assert c in tools[r]["inputs"], (n, r, c)
                deps[n] |= {r for r, _ in refs if r != n}
    pos = [t["pos"] for t in tools.values() if "pos" in t]
    assert len(set(pos)) == len(pos), "two nodes on one spot"
    # values that live on a modifier: the modifier reads other values of the same tool, so only the values themselves must not go round in a circle
    mods = {n for n, t in tools.items() if "pos" not in t}
    host = {n.rsplit("_", 1)[0] for n in mods}
    for n in mods:
        deps[n] = {f"{r}_{c}" if f"{r}_{c}" in mods else r for r, c in re.findall(r"\b([A-Z]{2}_\w+)\.(\w+)", tools[n]["inputs"]["FirstOperand"]["expr"])} - host
    seen, stack = set(), set()

    def walk(n):
        assert n not in stack, "cycle at " + n
        if n not in seen:
            stack.add(n)
            [walk(m) for m in deps[n]]
            stack.discard(n)
            seen.add(n)
    [walk(n) for n in tools]
    print(f"file ok: {len(tools) - len(mods)} nodes + {len(mods)} shared values, {len(pub)} controls, {sum('expr' in d for t in tools.values() for d in t['inputs'].values())} expressions, backward links {back}, no cycles")


# ------------------------------------------------------------------ evaluate with Resolve's Lua
def evaluate(tools, ctrl, sets, scratch, pic=(1024, 1024)):
    """every input value for several control settings. A set maps "Control" or "Tool.Input" to a value."""
    lua = ["local function Point(x, y) return {X = x, Y = y} end", "local D, X = {}, {}"]
    two = lambda v: isinstance(v, str) and re.fullmatch(r"\{ ([-\d.e]+), ([-\d.e]+) \}", v)
    val = lambda v: "Point(%s, %s)" % two(v).groups() if two(v) else lit(v)
    for n, t in tools.items():
        lua.append(f"D[{lit(n)}], X[{lit(n)}] = {{}}, {{}}")
        for k, d in t["inputs"].items():
            if "expr" in d:
                lua.append(f"X[{lit(n)}].{k} = {json.dumps(d['expr'])}")
            elif "value" in d and (two(d["value"]) or not str(d["value"]).startswith("{")):
                lua.append(f"D[{lit(n)}].{k} = {val(d['value'])}")
    lua.append("local TXT = {" + ", ".join(f"[{lit(n + '.' + c)}] = true" for n, t in tools.items() for c, d in t.get("controls", {}).items() if d.get("LINKID_DataType") == "Text") + "}")
    lua.append("local PW, PH = %d, %d" % pic + """
local function run(set)
  local env, cache = setmetatable({Point = Point, math = math, string = string}, {__index = _G}), {}
  for n in pairs(D) do
    cache[n] = {}
    env[n] = setmetatable({}, {__index = function(_, k)
      if k == "Foreground" then return {Width = PW, Height = PH} end
      if cache[n][k] ~= nil then return cache[n][k] end
      local v = set[n .. "." .. k]
      if v == nil and n == "CTRL" then v = set[k] end
      if v == nil then
        local e = X[n][k]
        if e then
          local f = assert(loadstring("return " .. e))
          setfenv(f, setmetatable({}, {__index = function(_, q) local r = env[n][q]; if r ~= nil then return r end; return env[q] end}))
          v = f(); assert(v ~= nil, n .. "." .. k)
        else v = D[n][k] end
      end
      if (k == "StyledText" or k == "Font" or k == "Style" or TXT[n .. "." .. k]) and v ~= nil then v = {Value = type(v) == "table" and v.Value or v} end
      cache[n][k] = v; return v end})
  end
  for n in pairs(D) do
    for _, T in ipairs({X, D}) do for k in pairs(T[n]) do
      local v = env[n][k]
      if type(v) == "table" then v = v.Value or (v.X .. "," .. v.Y) end
      print("@" .. n .. "|" .. k .. "|" .. (string.gsub(tostring(v), "\\n", "\\\\n"))) end end end
  print("@@")
end""".replace("CTRL", ctrl))
    lua += ["run({" + ", ".join(f"[{lit(k)}] = {val(v)}" for k, v in s.items()) + "})" for s in sets]
    f = os.path.join(scratch, "group_test.lua")
    open(f, "w", encoding="utf-8").write("\n".join(lua))
    r = subprocess.run([r"C:\Program Files\Blackmagic Design\DaVinci Resolve\fuscript.exe", "-l", "lua", f], capture_output=True, text=True, encoding="utf-8")
    parts = r.stdout.split("@@")[:-1]
    assert len(parts) == len(sets), r.stdout[-800:] + r.stderr
    return [{(a, b): c.replace("\\n", "\n") for a, b, c in (l[1:].split("|", 2) for l in p.splitlines() if l.startswith("@"))} for p in parts]


# ------------------------------------------------------------------ draw the network
def render(tools, vals, output, pictures):
    """premultiplied float RGBA of one node; pictures: {(tool, input): PIL image} for unplugged picture inputs"""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    fonts = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts\OpenSansSukhumvit-")
    done, left = {}, {}
    for t in tools.values():
        for d in t["inputs"].values():
            if "src" in d:
                left[d["src"]] = left.get(d["src"], 0) + 1
    g8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).round().astype("uint8"))

    def node(n):
        if n not in done:
            done[n] = make(n)
        left[n] = left.get(n, 0) - 1
        return done[n] if left[n] > 0 else done.pop(n)             # the last user takes it: pictures don't pile up in memory

    def make(n):
        t = tools[n]
        I, ty = t["inputs"], t["type"]
        def num(k, d=0.0):
            return float(vals.get((n, k), d))
        def ids(k):
            return re.search(r'"(.+)"', I[k]["raw"])[1] if k in I else ""
        def pt():
            if "Center" not in I:
                return .5, .5
            return tuple(map(float, vals[n, "Center"].split(","))) if (n, "Center") in vals else tuple(map(float, re.findall(r"[-\d.]+", I["Center"]["value"])))
        def src(k):
            if k in I:
                return node(I[k]["src"])
            p = pictures.get((n, k))
            if p is None:
                return None
            a = np.asarray(p.convert("RGBA"), "float32") / 255
            a = a.copy(); a[..., :3] *= a[..., 3:]
            return a
        def mask(h, w):
            if "EffectMask" not in I:
                return 1.0
            m = node(I["EffectMask"]["src"])
            m = m[..., 3] if m.ndim == 3 else m
            assert m.shape == (h, w), (n, m.shape, (h, w))
            return m[..., None]
        def join(m):            # masks in a row add up, or cut out with PaintMode Subtract
            if "EffectMask" not in I:
                return m
            b = node(I["EffectMask"]["src"])
            if ids("PaintMode") == "Multiply":
                return b * m * num("Level", 1)
            return b * (1 - m) if ids("PaintMode") == "Subtract" else np.maximum(m, b)
        if ty == "PolylineMask":
            w, h = int(num("MaskWidth")), int(num("MaskHeight"))
            q = [(float(a), float(b)) for a, b in re.findall(r"X = ([-\d.e]+), Y = ([-\d.e]+)", I["Polyline"]["raw"])]
            cx, cy = pt(); k = num("Size", 1)
            im = Image.new("L", (w * 4, h * 4)); ImageDraw.Draw(im).polygon([((a * k + cx) * w * 4, (1 - cy - b * k) * h * 4) for a, b in q], fill=255)
            im = im.resize((w, h), Image.BOX); s = num("SoftEdge") * w
            m = np.asarray(im.filter(ImageFilter.GaussianBlur(s)) if s else im, "float32") / 255
            return join(m)
        if ty == "Loader":
            return src("Clip")
        if ty in ("RectangleMask", "EllipseMask"):
            w, h = int(num("MaskWidth")), int(num("MaskHeight"))
            cx, cy = pt(); bw = num("Width", .5) * w; bh = num("Height", .5) * (h if ty == "RectangleMask" else w)
            y, x = np.mgrid[0:h, 0:w].astype("float32")
            x, y = x + .5 - cx * w, (h - cy * h) - (y + .5)
            a = math.radians(num("Angle")); x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
            if ty == "RectangleMask":
                r = num("CornerRadius") * min(bw, bh) / 2
                qx, qy = abs(x) - bw / 2 + r, abs(y) - bh / 2 + r
                d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r
            else:
                d = np.hypot(x, y) - bw / 2
                if "BorderWidth" in I:      # an arc: starts at 3 o'clock, runs counterclockwise, the line is centred on the ellipse (checked in Resolve)
                    b = num("BorderWidth") * w; d = np.abs(d) - b / 2
                    f = (np.arctan2(y, x) / (2 * math.pi) - num("WritePosition")) % 1; ln = num("WriteLength", 1); c = 2 * math.pi * np.hypot(x, y)
                    e = np.where(f < ln, -np.minimum(f, ln - f), np.minimum(f - ln, 1 - f)) * c if ln < 1 else -1e6
                    d = np.maximum(d, e) if ln > 0 and b > 0 else d * 0 + 9; bw = bh = 1
            m = np.clip(.5 - d, 0, 1) if bw > 0 and bh > 0 else np.zeros((h, w), "float32")
            s = num("SoftEdge") * w
            m = np.asarray(g8(m).filter(ImageFilter.GaussianBlur(s)), "float32") / 255 if s else m
            return join(m)
        if ty == "Background":
            w, h = int(num("Width")), int(num("Height"))
            c = lambda k: np.array([num(k + q, 1.0 if q == "Alpha" else 0.0) for q in ("Red", "Green", "Blue", "Alpha")], "float32")
            kind = ids("Type")
            if kind == "Vertical":
                f = ((np.arange(h) + .5) / h)[:, None, None]; a = c("TopLeft") * (1 - f) + c("BottomLeft") * f
            elif kind == "Horizontal":
                f = ((np.arange(w) + .5) / w)[None, :, None]; a = c("TopLeft") * (1 - f) + c("TopRight") * f
            elif kind == "Corner":
                y, x = ((np.arange(h) + .5) / h)[:, None, None], ((np.arange(w) + .5) / w)[None, :, None]
                a = (c("TopLeft") * (1 - x) + c("TopRight") * x) * (1 - y) + (c("BottomLeft") * (1 - x) + c("BottomRight") * x) * y
            elif kind == "Gradient" and "Start" in I and "Colour" in t:       # any direction, in colour
                st = [(float(q[0]), [float(v) for v in q[1:]]) for q in re.findall(r"\[([\d.]+)\] = \{ ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+) \}", I["Gradient"]["raw"])]
                (x0, y0), (x1, y1) = [tuple(map(float, re.findall(r"[-\d.]+", vals.get((n, q)) or I[q]["value"]))) for q in ("Start", "End")]
                y, x = np.mgrid[0:h, 0:w]; x = (x + .5) - x0 * w; y = (h - y - .5) - y0 * h; dx, dy = (x1 - x0) * w, (y1 - y0) * h
                f = (x * dx + y * dy) / (dx * dx + dy * dy)
                a = np.dstack([np.interp(f, [q for q, _ in st], [v[j] for _, v in st]) for j in range(4)])
            elif kind == "Gradient":        # left to right, alpha only
                st = re.findall(r"\[([\d.]+)\] = \{ [\d.]+, [\d.]+, [\d.]+, ([\d.]+) \}", I["Gradient"]["raw"])
                f = np.interp((np.arange(w) + .5) / w, [float(p) for p, _ in st], [float(v) for _, v in st])
                a = np.repeat(f[None, :, None], 4, 2)
            else:
                a = c("TopLeft")[None, None]
            return np.broadcast_to(a, (h, w, 4)).astype("float32") * mask(h, w)
        if ty == "Crop":
            return src("Input")
        if ty == "Transform":           # only the left-right flip is drawn
            return src("Input")[:, ::-1] if num("FlipHoriz") > .5 else src("Input")
        if ty == "Dissolve":
            f = src("Foreground")
            if "expr" in I["Mix"] and num("Mix") < .5:
                return src("Background")
            return src("Background") if f is None else f
        if ty in ("ErodeDilate", "Blur"):
            a = src("Input")
            if ty == "Blur":
                m = g8(a[..., 3]).filter(ImageFilter.GaussianBlur(num("XBlurSize") / 2))
            else:
                r = num("XAmount") * a.shape[1]; m = g8(a[..., 3])
                if num("Filter") == 3:
                    from scipy.ndimage import distance_transform_edt
                    k = a[..., 3]
                    if r < -.3:         # shrink
                        return np.repeat(np.clip(distance_transform_edt(k >= .5) + r, 0, 1)[..., None], 4, 2).astype("float32")
                    return np.repeat((np.clip(r + .5 - distance_transform_edt(k < .5), 0, 1) if r > .3 else k)[..., None], 4, 2).astype("float32")
                r = round(r)
                m = m.filter(ImageFilter.MaxFilter(2 * r + 1)) if r else m     # Pillow crashes on size 1
            return np.dstack([a[..., :3], np.asarray(m, "float32") / 255])
        if ty == "TextPlus":
            w, h = int(num("Width")), int(num("Height")); e = num("Size") * w / LINE
            im = Image.new("L", (w, h)); s = vals.get((n, "StyledText"), "")
            if s:
                ff = fonts + (vals.get((n, "Style")) or "Bold") + ".ttf"
                x, y = pt(); side = num("HorizontalLeftCenterRight")
                rows, pitch = s.split("\n"), LINE * e * num("LineSpacing", 1)
                for j, row in enumerate(rows):
                    base, one, k = h - y * h + BASE * e + (j - (len(rows) - 1) / 2) * pitch, Image.new("L", (w, h)), num("CharacterShearX")
                    ImageDraw.Draw(one).text((x * w, base), row, font=ImageFont.truetype(ff, max(e, 1)), fill=255, anchor="ls" if side == -1 else "rs" if side == 1 else "ms")
                    if k:           # 0.2 leans 0.2 px to the left per px above the baseline (checked in Resolve); minus = italic
                        one = one.transform((w, h), Image.AFFINE, (1, -k, k * base, 0, 1, 0), Image.BICUBIC)
                    im.paste(255, (0, 0), one)
            c = np.array([num("Red1", 1), num("Green1", 1), num("Blue1", 1), 1], "float32")
            return np.asarray(im, "float32")[..., None] / 255 * c * mask(h, w)
        if ty == "Merge":
            bg, fg, bl = src("Background"), src("Foreground"), num("Blend", 1)
            if fg is None or bl == 0:
                return bg
            H, W = bg.shape[:2]; k = num("Size", 1); x, y = pt()
            if k != 1:
                size = max(1, round(fg.shape[1] * k)), max(1, round(fg.shape[0] * k))
                fg = np.dstack([np.asarray(Image.fromarray(fg[..., i]).resize(size, Image.BILINEAR if k > 1 else Image.LANCZOS)) for i in range(4)]).clip(0, 1)
            h, w = fg.shape[:2]; X, Y = round(x * W - w / 2), round(H - y * H - h / 2)
            lay = np.zeros((H, W, 4), "float32"); x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X + w, W), min(Y + h, H)
            if x1 > x0 and y1 > y0:
                lay[y0:y1, x0:x1] = fg[y0 - Y:y1 - Y, x0 - X:x1 - X]
            lay *= bl * mask(H, W)
            a = lay[..., 3:]
            return lay * bg[..., 3:] + bg * (1 - a) if ids("Operator") == "Atop" else lay * (1 - bg[..., 3:]) if ids("Operator") == "Held Out" else lay + bg * (1 - a)
        raise ValueError(ty)
    return node(output)


def over(ground, *layers):
    """layers (premultiplied) on a PIL picture"""
    import numpy as np
    from PIL import Image
    a = np.asarray(ground.convert("RGB"), "float32") / 255
    for l in layers:
        a = l[..., :3] + a * (1 - l[..., 3:])
    return Image.fromarray((a.clip(0, 1) * 255).round().astype("uint8"))


def cost(tools, calc, once=()):
    """how many expressions Fusion runs per frame: it keeps no results, so values that read each other multiply. once: tools whose values are shared()"""
    memo = {}

    def one(n, key):
        if (n, key) not in memo:
            e = tools.get(n, {}).get("inputs", {}).get(key, {}).get("expr")
            memo[n, key] = 0 if e is None else 1 + sum(r[0] not in once and one(*r) for r in re.findall(r"([A-Z]{2}_\w+)\.(\w+)", e)) + (
                sum(one(n, w) for w in re.findall(r"(?<![\w.])[A-Z]\w*", e) if w in tools[n]["inputs"] and w != key) if n == calc and n not in once else 0)
        return memo[n, key]
    a = sorted(((one(n, q), n, q) for n, t in tools.items() for q in t.get("inputs", {})), reverse=True)
    print("expressions run per frame:", sum(x[0] for x in a), " heaviest:", a[:3])


def keys_text(name, ks):
    """a spline with straight keys [(frame, value), ...]; the Groups do the easing"""
    o = []
    for i, (t, v) in enumerate(ks):
        h = ""
        if i:
            q, w = ks[i - 1]; h += f"LH = {{ {t - (t - q) / 3:.6g}, {v - (v - w) / 3:.6f} }}, "
        if i < len(ks) - 1:
            q, w = ks[i + 1]; h += f"RH = {{ {t + (q - t) / 3:.6g}, {v + (w - v) / 3:.6f} }}, "
        o.append(f"\t\t\t\t\t\t[{t}] = {{ {v}, {h}Flags = {{ Linear = true }} }}")
    return (f"\t\t\t\t{name} = BezierSpline {{\n\t\t\t\t\tSplineColor = {{ Red = 232, Green = 208, Blue = 142 }},\n\t\t\t\t\tKeyFrames = {{\n"
            + ",\n".join(o) + "\n\t\t\t\t\t}\n\t\t\t\t},\n")
