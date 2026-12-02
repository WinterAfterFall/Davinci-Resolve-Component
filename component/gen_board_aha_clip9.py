"""Board for clip 9 of the Aha guide ("Should you pull Nihilux?"), V2 Adjustment Clip 01:18:45:38
(timeline frame 283538). Copied from gen_board_aha_recap.py; 5 pages, emotes illustrate every point
(user: use pictures where possible). Times are SRT seconds; comp frame = t*60 - 67538.
Facecam (chibi) sits bottom centre: nothing below y 0.27 in x 0.45-0.7.

usage: python -I gen_board_aha_clip9.py <empty comp exported from the clip-9 V2 clip> <out.comp>
"""
import re
import sys

ADJ_START = 67538          # V2 Adjustment Clip starts at timeline frame 283538
FPS = 60
FONT = "Open Sans Sukhumvit"
NAVY = (0.031, 0.157, 0.318)
FRAME_GOLD = (0.988, 0.8, 0.216)
WHITE = (1, 1, 1)
GOLD = (0.898039215686275, 0.694117647058824, 0.290196078431373)
ORANGE = (1.0, 0.62, 0.1)
GREY = (0.55, 0.6, 0.68)
BLUE = (0.12, 0.58, 1.0)
CARD = (0.06, 0.22, 0.42)
PINK = (1.0, 0.45, 0.45)
EMOTE = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\Elation\\\\"
COMP_LEN = 7077


def ts(mm, ss):
    return mm * 60 + ss


def F(t):
    return int(round(t * FPS)) - ADJ_START


def clamp(e):
    return f"min(max({e},0),1)"


def smooth(p):
    return f"({p}*{p}*(3-2*{p}))"


SLIDE = 50
REVEAL = 15
BOARD_ALPHA = 0.9          # navy fill only; frame, cards and text stay opaque (user default)
ROUNDS = [(1126.0, 1242.05)]   # out done before the 9->10 transition (comp 7043)

tools = []
loaders = {}


def inp(name, value=None, expr=None, src=None, out="Output"):
    if src:
        return f'{name} = Input {{ SourceOp = "{src}", Source = "{out}", }},'
    parts = []
    if value is not None:
        parts.append(f"Value = {value},")
    if expr is not None:
        parts.append(f'Expression = "{expr}",')
    return f"{name} = Input {{ {' '.join(parts)} }},"


FRAME = [inp("Width", 1920), inp("Height", 1080), inp("UseFrameFormatSettings", 1),
         inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }')]
MASK = [inp("Filter", 'FuID { "Fast Gaussian" }'), inp("MaskWidth", 1920), inp("MaskHeight", 1080),
        inp("PixelAspect", "{ 1, 1 }"), inp("UseFrameFormatSettings", 1), inp("ClippingMode", 'FuID { "None" }')]


def add(name, ttype, inputs):
    tools.append((name, ttype, inputs, 0, 0))


class Chain:
    def __init__(self, prefix, canvas_color=None, alpha=1.0):
        self.p = prefix
        self.out = prefix + "Canvas"
        if canvas_color:
            add(self.out, "Background", FRAME + [inp("TopLeftRed", canvas_color[0]),
                                                 inp("TopLeftGreen", canvas_color[1]),
                                                 inp("TopLeftBlue", canvas_color[2]),
                                                 inp("TopLeftAlpha", alpha)])
        else:
            add(self.out, "Background", FRAME + [inp("TopLeftAlpha", 0)])

    def merge(self, src, blend_expr, extra=()):
        m = f"{src}_M"
        add(m, "Merge", [inp("Background", src=self.out), inp("Foreground", src=src),
                         inp("Blend", 0, blend_expr), inp("PerformDepthMerge", 0)] + list(extra))
        self.out = m

    def text(self, name, s, x, y, size, color, at, style="Bold", rise=0.025):
        name = self.p + name
        s = s.replace("\n", "\\n")
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        add(name, "TextPlus", FRAME + [
            inp("StyledText", f'"{s}"'), inp("Font", f'"{FONT}"'), inp("Style", f'"{style}"'),
            inp("Size", size), inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"),
            inp("Red1", color[0]), inp("Green1", color[1]), inp("Blue1", color[2]),
        ])
        self.merge(name, clamp(f"(time-{F(at)})/{REVEAL}"))

    def rect(self, name, x, y, w, h, color, at, radius=0.0, grow=0, solid=True, border=0.0, rise=0.025):
        name = self.p + name
        if grow:
            g = smooth(clamp(f"(time-{F(at)})/{grow}"))
            size = [inp("Center", f"{{ {x - w / 2}, {y} }}", f"Point({x - w / 2}+{w}*{g}/2, {y})"),
                    inp("Width", w, f"{w}*{g}")]
        elif at is None:
            size = [inp("Center", f"{{ {x}, {y} }}"), inp("Width", w)]
        else:
            e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
            size = [inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"), inp("Width", w)]
        extra = [] if solid else [inp("Solid", 0), inp("BorderWidth", border)]
        add(name + "Mask", "RectangleMask", MASK + size + [inp("Height", h), inp("CornerRadius", radius)] + extra)
        add(name, "Background", FRAME + [
            inp("EffectMask", src=name + "Mask", out="Mask"),
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
        self.merge(name, "1" if grow or at is None else clamp(f"(time-{F(at)})/{REVEAL}"))

    def hline(self, name, x0, x1, y, at, color=GOLD):
        self.rect(name, (x0 + x1) / 2, y, x1 - x0, 0.004, color, at, grow=20)

    def card(self, name, x, y, w, h, at, edge=GOLD):
        self.rect(name + "E", x, y, w + 0.004, h + 0.007, edge, at, radius=0.08)
        self.rect(name + "F", x, y, w, h, CARD, at, radius=0.08)

    def dot(self, name, x, y, d, color, at):
        name = self.p + name
        e = smooth(clamp(f"(time-{F(at)})/10"))
        add(name + "Mask", "EllipseMask", MASK + [inp("Center", f"{{ {x}, {y} }}"),
                                                  inp("Width", d, f"{d}*{e}"),
                                                  inp("Height", d, f"{d}*{e}")])
        add(name, "Background", FRAME + [
            inp("EffectMask", src=name + "Mask", out="Mask"),
            inp("TopLeftRed", color[0]), inp("TopLeftGreen", color[1]), inp("TopLeftBlue", color[2])])
        self.merge(name, "1")

    def img(self, name, file, px, x, y, w, at, rise=0.025):
        """PNG emote, w = width as a fraction of the frame, rises + fades in like text."""
        name = self.p + name
        loaders[name] = file
        add(name, "Loader", [inp("Loop", 1), inp("PostMultiplyByAlpha", 1),
                             inp('["Gamut.SLogVersion"]', 'FuID { "SLog2" }')])
        e = smooth(clamp(f"(time-{F(at)})/{REVEAL}"))
        self.merge(name, clamp(f"(time-{F(at)})/{REVEAL}"),
                   [inp("Center", f"{{ {x}, {y} }}", f"Point({x}, {y}-{rise}*(1-{e}))"),
                    inp("Size", round(w * 1920 / px, 4))])


# ================================================================ the board
board = Chain("RC_Board", NAVY, alpha=BOARD_ALPHA)
board.rect("Frame", 0.5, 0.5, 1 - 2 * 0.01316, 1 - 2 * 0.0229, FRAME_GOLD, None, radius=0.02,
           solid=False, border=0.0025)

pages = []
TITLE_Y, TITLE_S = 0.855, 0.064


def page(prefix, title, t_title):
    c = Chain(prefix)
    c.text("Title", title, 0.5, TITLE_Y, TITLE_S, FRAME_GOLD, t_title)
    c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.055, t_title + 0.3)
    return c


EMO_ROOT = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\"
SW, EVA, PEARL, YAO = (EMOTE + "SW999.png", 256), (EMOTE + "Evanescia.png", 256), (EMOTE + "Pearl.png", 256), (EMOTE + "Yao Guang.png", 238)
NIHI, HUO = (EMOTE + "Nihilux\\\\2.png", 510), (EMO_ROOT + "HuoHuo.png", 390)
GREYBAR = (0.55, 0.6, 0.68)


def hbar(c, name, x0, y, pct, full, color, at, label_at, value):
    """bar growing from x0 (width = BW * pct / full) + its value right of the bar end"""
    BW = 0.4
    w = BW * pct / full
    c.rect(name, x0 + w / 2, y, w, 0.05, color, at, radius=0.3, grow=30)
    c.text(name + "V", value, x0 + w + 0.055, y, 0.038, WHITE, label_at, rise=0)


# ---- 1: how much she adds
c = page("RC_P1", "สรุป: Nihilux ควรกดไหม?", 1126.6)
for k, (team, emo, num, at, nat) in enumerate([("ทีม Silver Wolf", SW, "+146.2%", 1137.9, 1140.5),
                                               ("ทีม Evanescia", EVA, "+156.7%", 1141.5, 1143.7)]):
    x = 0.29 + k * 0.42
    c.card(f"C{k}", x, 0.52, 0.36, 0.44, at)
    c.img(f"I{k}", emo[0], emo[1], x, 0.635, 0.1, at)
    c.text(f"T{k}", team, x, 0.5, 0.04, FRAME_GOLD, at)
    c.text(f"S{k}", "Nihilux เพิ่มดาเมจทีมได้", x, 0.44, 0.03, GREY, at + 0.4)
    c.text(f"N{k}", num, x, 0.365, 0.075, ORANGE, nat)
pages.append((1126.0, 1146.3, c.out))

# ---- 2: weaker without Pearl
c = page("RC_P2", "แต่... ไม่มี Pearl ประสิทธิภาพลดลงชัดเจน", 1146.8)
c.text("Cap", "ดาเมจที่ Nihilux เพิ่มให้ทีม", 0.5, 0.735, 0.032, GREY, 1148.3)
X0 = 0.36
for g, (team, emo, gy, at, rows) in enumerate([
        ("ทีม Silver Wolf", SW, 0.62, 1150.6, [("Pearl", PEARL, 46.2, "46.2%", 1153.2, 1153.8), ("Huohuo", HUO, 32.25, "32.25%", 1155.1, 1157.8)]),
        ("ทีม Evanescia", EVA, 0.41, 1160.2, [("Pearl", PEARL, 52.7, "52.7%", 1160.4, 1160.9), ("Huohuo", HUO, 35.2, "35.2%", 1161.5, 1162.9)])]):
    c.img(f"G{g}I", emo[0], emo[1], 0.1, gy - 0.06, 0.075, at)
    c.text(f"G{g}T", team, 0.1, gy - 0.135, 0.026, FRAME_GOLD, at)
    for r, (who, wemo, pct, val, bat, vat) in enumerate(rows):
        y = gy - r * 0.085
        c.img(f"G{g}R{r}I", wemo[0], wemo[1], 0.225, y, 0.045, bat)
        c.text(f"G{g}R{r}T", who, 0.29, y, 0.028, WHITE, bat)
        hbar(c, f"G{g}R{r}B", X0, y, pct, 55, BLUE if r == 0 else GREYBAR, bat, vat, val)
pages.append((1146.3, 1165.8, c.out))

# ---- 3: Nihilux's team buff, Silver Wolf team
c = page("RC_P3", "บัฟที่ Nihilux แจกทั้งทีม (ทีม Silver Wolf)", 1166.2)
c.img("Nihi", NIHI[0], NIHI[1], 0.13, 0.55, 0.13, 1166.4)
for r, (who, wemo, pct, val, bat, vat) in enumerate([("มี Pearl", PEARL, 67.2, "+67.2%", 1168.3, 1170.3),
                                                     ("ไม่มี Pearl", HUO, 53.5, "+53.5%", 1174.6, 1176.4)]):
    y = 0.62 - r * 0.13
    c.img(f"R{r}I", wemo[0], wemo[1], 0.285, y, 0.055, bat)
    c.text(f"R{r}T", who, 0.375, y, 0.03, WHITE, bat)
    hbar(c, f"R{r}B", 0.44, y, pct, 80, BLUE if r == 0 else GREYBAR, bat, vat, val)
c.card("Badge", 0.5, 0.33, 0.6, 0.1, 1178.6, edge=PINK)
c.text("BadgeT", "บัฟหายไป ~20% (ราวๆ 1 ใน 5)", 0.5, 0.33, 0.044, PINK, 1178.6)
pages.append((1165.8, 1183.4, c.out))

# ---- 4: where it goes
c = page("RC_P4", "หายไปตรงไหนบ้าง?", 1183.9)
for k, (head, emo, at, lines) in enumerate([
        ("ช่วงเวลา Aha", PEARL, 1184.0, [("ขาด Pearl ตัวปิติสุขคนสำคัญ", 1189.9, WHITE),
                                         ("สกิลปิติสุขต่อรอบ -1 คน", 1194.7, ORANGE),
                                         ("Aha มาถี่ขึ้น แต่คุ้มน้อยลง", 1197.2, GREY)]),
        ("ความสามารถลับ", HUO, 1199.5, [("Huohuo ไม่ใช่ตัวปิติสุข", 1202.4, WHITE),
                                        ("» ไม่มีความสามารถลับให้ปลด", 1205.2, GREY),
                                        ("แค่ของ Pearl ก็ ~10% แล้ว", 1209.1, ORANGE)])]):
    x = 0.29 + k * 0.42
    c.card(f"C{k}", x, 0.5, 0.38, 0.46, at, edge=ORANGE if k else GOLD)
    c.dot(f"D{k}", x, 0.73, 0.04, FRAME_GOLD, at)
    c.text(f"DT{k}", str(k + 1), x, 0.726, 0.034, NAVY, at, rise=0)
    c.text(f"H{k}", head, x, 0.66, 0.04, FRAME_GOLD, at)
    c.img(f"I{k}", emo[0], emo[1], x, 0.555, 0.08, at)
    for j, (t, tat, col) in enumerate(lines):
        c.text(f"L{k}{j}", t, x, 0.445 - j * 0.06, 0.03, col, tat)
pages.append((1183.4, 1214.0, c.out))

# ---- 5: still worth it
c = page("RC_P5", "สรุป: ยังแนะนำให้กด Nihilux", 1214.3)
for k, (team, emo, at, lines) in enumerate([
        ("ทีม Silver Wolf", SW, 1219.8, [("มี Pearl » อันดับ 1", 1219.9, WHITE),
                                        ("ใช้ Huohuo » ก็ยังอันดับ 1", 1222.4, ORANGE)]),
        ("ทีม Evanescia", EVA, 1224.1, [("มี Pearl » รองแค่ Pearl", 1226.7, WHITE),
                                        ("ใช้ Huohuo » รองแค่เหยากวง", 1229.0, WHITE)])]):
    x = 0.29 + k * 0.42
    c.card(f"C{k}", x, 0.6, 0.38, 0.26, at)
    c.img(f"I{k}", emo[0], emo[1], x - 0.12, 0.6, 0.085, at)
    c.text(f"T{k}", team, x + 0.04, 0.665, 0.036, FRAME_GOLD, at)
    for j, (t, tat, col) in enumerate(lines):
        c.text(f"L{k}{j}", t, x + 0.04, 0.59 - j * 0.062, 0.028, col, tat)
c.text("Best", "Nihilux = ตัวเลือกที่ดีที่สุดในรอบนี้", 0.5, 0.4, 0.042, WHITE, 1231.2)
c.card("Badge", 0.5, 0.3, 0.66, 0.09, 1235.3, edge=ORANGE)
c.text("BadgeT", "ยังแรงขึ้นได้อีก ~14-22% เมื่อมี Pearl ในทีม", 0.5, 0.3, 0.038, ORANGE, 1235.3)
pages.append((1214.0, 1242.05, c.out))

# page gates
last = board.out
for k, (a, z, out) in enumerate(pages):
    gate = f"{clamp(f'(time-{F(a)})/15')}*{clamp(f'({F(z)}-time)/20')}"
    name = f"RC_Page{k + 1}"
    add(name, "Merge", [inp("Background", src=last), inp("Foreground", src=out),
                        inp("PerformDepthMerge", 0), inp("Blend", 0, gate)])
    last = name

ws = []
for a, z in ROUNDS:
    ws.append(f"({smooth(clamp(f'(time-{F(a)})/{SLIDE}'))}-{smooth(clamp(f'(time-{F(z)})/{SLIDE}'))})")
w = "+".join(ws)
add("RC_BoardMove", "Transform", [inp("Input", src=last), inp("Center", "{ 1.52, 0.5 }",
                                                                 f"Point(0.5+(1-({w}))*1.02, 0.5)")])
speed = "+".join(f"{c}*(1-{c})" for a, z in ROUNDS
                 for c in (clamp(f"(time-{F(a)})/{SLIDE}"), clamp(f"(time-{F(z)})/{SLIDE}")))
add("RC_MoBlur", "DirectionalBlur", [inp("Input", src="RC_BoardMove"), inp("Type", 0), inp("Angle", 0),
                                      inp("Length", 0, f"1.02*6*({speed})/{SLIDE}"),
                                      inp("Blend", 0, f"({speed}) > 0.001 and 1 or 0")])
visible = " or ".join(f"(time >= {F(a)} and time <= {F(z) + SLIDE + 2})" for a, z in ROUNDS)
add("RC_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="RC_MoBlur"),
                              inp("PerformDepthMerge", 0), inp("Blend", 0, f"({visible}) and 1 or 0")])

# ================================================================ layout (resolve-basic §1)
COL, ROW, GAP = 110, 33, 1
comps = ["RC_Board"] + [p for p in dict.fromkeys(n.rsplit("Canvas", 1)[0] for n, *_ in tools
                                                    if n.endswith("Canvas")) if p != "RC_Board"]
spines = {pre: [n for n, t, *_ in tools if n.startswith(pre) and t == "Merge" and n.endswith("_M")]
          for pre in comps}
MAIN = (max(len(s) for s in spines.values()) + 3) * ROW
pos, cols, x0 = {}, [], 0
for pre in comps:
    spine = spines[pre]
    xm = x0 + 2 * COL
    top = MAIN - (len(spine) - 1) * ROW if pre == "RC_Board" else 0
    pos[pre + "Canvas"] = (xm, top - ROW)
    for k, m in enumerate(spine):
        y = top + k * ROW
        pos[m] = (xm, y)
        pos[m[:-2]] = (xm - COL, y)
        if m[:-2] + "Mask" in {n for n, *_ in tools}:
            pos[m[:-2] + "Mask"] = (xm - 2 * COL, y)
    cols.append(xm)
    x0 = xm + (GAP + 1) * COL
tail = [n for n, *_ in tools if n not in pos]
gates = [n for n in tail if n.startswith("RC_Page")]
for k, n in enumerate(gates):
    pos[n] = (cols[k + 1], MAIN)
x = cols[-1]
for n in [n for n in tail if n not in gates]:
    x += COL
    pos[n] = (x, MAIN)
pos_media = {"MediaIn1": (pos["RC_BoardOver"][0], MAIN - 2 * ROW), "MediaOut1": (x + COL, MAIN)}
tools = [(n, t, i, *pos[n]) for n, t, i, *_ in tools]


def tool_text(name, ttype, inputs, x, y):
    body = "\n".join("\t\t\t\t" + i for i in inputs)
    clips = ""
    if ttype == "Loader":
        clips = ("\t\t\tClips = {\n\t\t\t\tClip {\n\t\t\t\t\tID = \"Clip1\",\n"
                 f"\t\t\t\t\tFilename = \"{loaders[name]}\",\n\t\t\t\t\tFormatID = \"PNGFormat\",\n"
                 "\t\t\t\t\tStartFrame = -1,\n\t\t\t\t\tLengthSetManually = true,\n\t\t\t\t\tTrimIn = 0,\n"
                 "\t\t\t\t\tTrimOut = 0,\n\t\t\t\t\tExtendFirst = 0,\n\t\t\t\t\tExtendLast = 0,\n"
                 "\t\t\t\t\tLoop = 1,\n\t\t\t\t\tAspectMode = 0,\n\t\t\t\t\tDepth = 0,\n\t\t\t\t\tTimeCode = 0,\n"
                 f"\t\t\t\t\tGlobalStart = 0,\n\t\t\t\t\tGlobalEnd = {COMP_LEN}\n\t\t\t\t}}\n\t\t\t}},\n")
    return (f"\t\t{name} = {ttype} {{\n\t\t\tNameSet = true,\n{clips}\t\t\tInputs = {{\n{body}\n\t\t\t}},\n"
            f"\t\t\tViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},\n\t\t}},\n")


comp = open(sys.argv[1], encoding="utf-8").read()
for name, (x, y) in pos_media.items():
    a = comp.index(f"\t\t{name} = ")
    z = comp.index("\n\t\t}", a)
    vi = f"ViewInfo = OperatorInfo {{ Pos = {{ {x}, {y} }} }},"
    block = comp[a:z]
    if "ViewInfo = OperatorInfo" in block:      # newer skeletons already carry a position: replace it
        block = re.sub(r"ViewInfo = OperatorInfo \{ Pos = \{[^}]*\} \},", vi, block)
        comp = comp[:a] + block + comp[z:]
    else:
        sep = "" if comp[z - 1] == "," else ","
        comp = comp[:z] + f"{sep}\n\t\t\t{vi}" + comp[z:]
comp = comp.replace('SourceOp = "MediaIn1",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},',
                    'SourceOp = "RC_BoardOver",\n\t\t\t\t\tSource = "Output",\n\t\t\t\t}\n\t\t\t},', 1)
assert 'SourceOp = "RC_BoardOver"' in comp, "MediaOut1 rewire failed"
i = comp.index("\tTools = {") + len("\tTools = {\n")
comp = comp[:i] + "".join(tool_text(*t) for t in tools) + comp[i:]
open(sys.argv[2], "w", encoding="utf-8", newline="\n").write(comp)
print("tools", len(tools))
for a, z in ROUNDS:
    print("round in", F(a), "out", F(z), "gone", F(z) + SLIDE)
for a, z, _ in pages:
    print("page", F(a), F(z))
