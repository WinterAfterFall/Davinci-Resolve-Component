# -*- coding: utf-8 -*-
"""Info Box (title-box variant) for Aha Guide clip 3 (skills section), built as a whole comp.

    python -I gen_infobox_clip3.py <clip3 comp export> <52-min info box comp export> <out.comp>

Takes the clip-3 Adjustment Clip comp (MediaIn1 / MediaOut1 with the right frame ranges, plus the
old RS_* RightSlideTextBox nodes), disables the RS_* main-line merges, appends the Info Box tools from
the 52-minute Adjustment Clip (template), rewrites its splines + StyledText expressions for the states
below, and wires MediaIn1 -> Merge1 (info box) -> MediaOut1.
Frames are comp frames; comp frame 0 = first frame of 3.mp4 (timeline 218767).
"""
import re, sys

L, W, LEAD = 60, 30, 3          # switch move, write-on, ready-before-narration
WIDTH = 0.272
H_BASE, H_LINE = 0.1395, 0.065
BLEND = 0.9                     # navy body (Color_1) + title box (HeadColor) opacity, as Blend on Merge3 + HeadBoxMerge
                                # (not on the Background tools: the stroke shadow under them keeps it opaque)

# topics: (title, close_frame or None if the next topic follows straight on, [(start, text), ...])
TOPICS = [
    ("ตีปกติ & สกิลต่อสู้", None, [
        (670,  "- ตีปกติ: 50% ศัตรู 1 ตัว\n- ธาตุควอนตัม (ปิติสุข)"),
        (960,  "- สกิลต่อสู้ ใช้ 1 แต้มสกิล\n- เลือกเพื่อน 1 คน » Emanator\n- ระดับปิติสุข +20%\n  อยู่ตลอดทั้งไฟต์"),
        (1822, "- ยิง 50% ใส่ศัตรูทั้งหมด\n- +20% เป็นธาตุของ Emanator\n- คืน 1 แต้มสกิล\n  » ไม่เสียแต้มสกิลเลย"),
    ]),
    ("Wishpower", None, [
        (2998, "- ไม่ใช้พลังงาน\n- ครบ 8 แต้ม » กดท่าไม้ตาย\n- สะสมได้สูงสุด 10 แต้ม"),
        (4042, "- หาได้ 4 ทาง (ทางละ +1)\n- 1. ตีปกติ / สกิลต่อสู้ /\n  สกิลปิติสุข\n- 2. Emanator เริ่มเทิร์น"),
        (4951, "- 3. จุดขำขันแตะ 40 ครั้งแรก\n  ทั้งทีม CRIT DMG +40%\n- 4. ได้ฮีล / โล่จากเพื่อน\n  (1 ครั้งต่อการกดอัลติ)"),
    ]),
    ("Eidolon 1", 6950, [
        (6403, "- เข้าไฟต์ได้ Wishpower 5 แต้ม\n- อยู่ในสนาม » ทั้งทีม\n  เสียงหัวเราะ +15%"),
    ]),
    ("สกิลปิติสุข", None, [
        (21610, "- ไม่สนหมายเลขผู้แสดง\n- ออกเป็นคนสุดท้าย\n  ในช่วงเวลา Aha เสมอ"),
        (22174, "- 60% ใส่ศัตรูทั้งหมด\n- + True DMG 20% ของดาเมจ\n  ทั้งทีมในรอบนั้น\n- แบ่งเท่าๆ กันให้มอนทุกตัว"),
        (22771, "- ออกคนสุดท้าย » รับดาเมจ\n  ของเพื่อนทั้งรอบ\n- เพื่อนตีแรง » ก้อนนี้แรงตาม\n- ใช้แล้ว Wishpower +1"),
        (23691, "- E4: True DMG +25%\n- นับแต้มเจ๋งแจ๋วเพื่อน +100%"),
    ]),
]
TOPICS[3] = (TOPICS[3][0], 24365, TOPICS[3][2])
TOPICS += [
    ("ได้ฟรีแค่มีในไอดี", None, [
        (28095, "- Nihilux นำช่วงเวลา Aha แทน\n- กดข้ามแอนิเมชัน Aha ได้"),
        (28543, "- Speed ช่วงเวลา Aha\n  80 » 94\n- Aha มาถี่ขึ้นตลอดไฟต์"),
        (29273, "- สปีด 125 / 150\n  » ระดับปิติสุข 120% / 150%\n- เข้าไฟต์ เร่งแอคชันตัวเอง 30%"),
    ]),
    ("เทคนิค", 31027, [
        (29940, "- มิติพิเศษรอบตัว 20 วินาที\n- มอนติด Misjudgment\n  มองไม่เห็นเรา"),
        (30521, "- เข้าไฟต์: ช่วงเวลา Aha\n  ได้ Extra Turn ทันที\n- จุดขำขันคงที่ 20 แต้ม\n- = ได้ Aha ฟรี 1 รอบ"),
    ]),
]


def height(text):
    return round(H_BASE + (text.count("\n")) * H_LINE, 4)


def build_keys():
    sw, hh, ws, we = [(0, 0.0)], [], [(0, 0.0)], [(0, 1.0)]
    swaps = []  # (frame, title, text)
    prev = None          # (height) of the state on screen
    box_open = False
    for title, close, states in TOPICS:
        for k, (S, text) in enumerate(states):
            Hb = height(text)
            if k == 0:   # new topic
                if box_open:      # switch out the previous topic, then in
                    cs, ce = S - 2 * L - 5, S - L - 5
                    sw += [(cs, 1.0), (ce, 0.0)]
                    hh += [(cs, prev), (ce, Hb)]
                    swaps.append((S - L - 4, title, text))
                    sw += [(S - L - 3, 0.0), (S - LEAD, 1.0)]
                else:
                    o0 = S - L
                    swaps.append((o0 - 5, title, text))
                    hh += [(o0 - 5, Hb)]
                    sw += [(o0, 0.0), (S, 1.0)]
                ws += [(S - L - 4, 0.0)]; we += [(S - L - 4, 1.0)]
            else:        # sub-state: wipe out, swap, type on
                a, b = S - 2 * W - 3, S - W - 3
                swp = S - W - 2
                ws += [(a, 0.0), (b, 1.0), (swp, 0.0), (S - 1, 0.0)]
                we += [(b, 1.0), (swp, 0.0), (S - W - 1, 0.0), (S - 1, 1.0)]
                hh += [(a, prev), (b, Hb)]
                swaps.append((swp, title, text))
            prev, box_open = Hb, True
        if close is not None:
            sw += [(close, 1.0), (close + L, 0.0)]
            box_open = False
    return sw, hh, ws, we, sorted(swaps)


def spline(name, color, keys, ease):
    d = {}
    for f, v in sorted(keys):
        d[int(f)] = float(v)
    fr = sorted(d)
    rows = []
    for i, f in enumerate(fr):
        v = d[f]
        parts = ["%r" % v]
        if i > 0:
            p = fr[i - 1]
            ly = v if ease else v + (d[p] - v) / 3
            parts.append("LH = { %.4f, %r }" % (f - (f - p) / 3, ly))
        if i < len(fr) - 1:
            n = fr[i + 1]
            ry = v if ease else v + (d[n] - v) / 3
            parts.append("RH = { %.4f, %r }" % (f + (n - f) / 3, ry))
        rows.append("\t\t\t\t[%d] = { %s }," % (f, ", ".join(parts)))
    return ("\t\t%s = BezierSpline {\n\t\t\tSplineColor = { Red = %d, Green = %d, Blue = %d },\n"
            "\t\t\tKeyFrames = {\n%s\n\t\t\t}\n\t\t},\n") % (name, *color, "\n".join(rows))


def esc(t):
    return t.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def expr(swaps, idx):
    parts = ['time < %d and "%s"' % (swaps[k + 1][0], esc(swaps[k][idx])) for k in range(len(swaps) - 1)]
    parts.append('"%s"' % esc(swaps[-1][idx]))
    # the expression itself sits inside a Lua "..." string in the .comp file
    return " or ".join(parts).replace("\\", "\\\\").replace('"', '\\"')


def tools_block(comp_text):
    """Return the text inside 'Tools = ordered() { ... }' or 'Tools = { ... }' at depth 1, and its span."""
    m = re.search(r"\n\tTools = (ordered\(\) )?\{\n", comp_text)
    i = m.end()
    depth, j = 1, i
    while depth:
        c = comp_text[j]
        if c == "{": depth += 1
        elif c == "}": depth -= 1
        j += 1
    return i, j - 1


def top_tools(block):
    """Split a Tools block into {name: text} for 2-tab-indented tools."""
    out, pos = {}, 0
    for m in re.finditer(r"^\t\t(\w+) = [\w.]+ \{", block, re.M):
        if m.start() < pos:
            continue
        depth, j = 0, block.index("{", m.start())
        while True:
            c = block[j]
            if c == "{": depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out[m.group(1)] = block[m.start():j + 1]
        pos = j + 1
    return out


def main(clip3_path, tpl_path, out_path):
    clip3 = open(clip3_path, encoding="utf-8").read()
    tpl = open(tpl_path, encoding="utf-8").read()
    ti, tj = tools_block(tpl)
    T = top_tools(tpl[ti:tj])
    skip = {"MediaIn1", "MediaOut1", "Left", "Right", "rectSwitch", "rectWidth", "rectHeight",
            "Text1WriteOnStart", "Text1WriteOnEnd"}
    sw, hh, ws, we, swaps = build_keys()
    new = []
    for name, txt in T.items():
        if name in skip:
            continue
        txt = re.sub(r"\n\t+Global(In|Out) = Input \{ Value = -?\d+, \},", "", txt)
        if name == "rect":
            txt = txt.replace('Width = Input {\n\t\t\t\t\tSourceOp = "rectWidth",\n\t\t\t\t\tSource = "Value",\n\t\t\t\t},',
                              "Width = Input { Value = %r, }," % WIDTH)
        if name in ("Text1", "HeadText"):
            e = expr(swaps, 2 if name == "Text1" else 1)
            txt, n = re.subn(r'(StyledText = Input \{\s*Value = )"(?:[^"\\]|\\.)*",(\s*Expression = )"(?:[^"\\]|\\.)*",',
                             lambda m: m.group(1) + '"",' + m.group(2) + '"%s",' % e, txt, flags=re.S)
            if n != 1:
                sys.exit("StyledText not replaced in " + name)
        if name in ("Merge3", "HeadBoxMerge"):   # box layers only; the text is merged on top afterwards
            txt = txt.replace("\t\t\tInputs = {\n", "\t\t\tInputs = {\n\t\t\t\tBlend = Input { Value = %r, },\n" % BLEND, 1)
        new.append(txt + ",\n")
    new.append(spline("rectSwitch", (242, 111, 29), sw, True))
    new.append(spline("rectHeight", (0, 255, 255), hh, False))
    new.append(spline("Text1WriteOnStart", (249, 211, 150), ws, False))
    new.append(spline("Text1WriteOnEnd", (218, 249, 145), we, False))

    ci, cj = tools_block(clip3)
    block = clip3[ci:cj]
    # MediaOut1 <- Merge1 (info box), and disable the old RS_* main-line merges
    block = re.sub(r'(MediaOut1 = Saver \{.*?Input = Input \{\s*SourceOp = ")RS_Mrg_Tech(")', r"\1Merge1\2", block, flags=re.S)
    block = re.sub(r"(\t\t(RS_Mrg_\w+|RS_\w+) = (Merge|GroupOperator) \{\n)", r"\1\t\t\tPassThrough = true,\n", block)
    out = clip3[:ci] + block.rstrip().rstrip(",") + ",\n" + "".join(new).rstrip().rstrip(",") + "\n\t" + clip3[cj:]
    if out.count("{") != out.count("}"):
        sys.exit("brace mismatch")
    open(out_path, "w", encoding="utf-8").write(out)
    print(len(swaps), "states written to", out_path)


if __name__ == "__main__":
    main(*sys.argv[1:4])
