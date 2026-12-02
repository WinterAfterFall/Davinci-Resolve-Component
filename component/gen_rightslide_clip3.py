# Generate RightSlideTextBox groups for Aha Guide clip 3 (skills section).
# Note: Sukhumvit Set has no glyph for the arrow character; use > or = instead.
# Source macro: %APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Macros\TextBox\RightSlideTextBox.setting
# Frames are comp frames of an Adjustment Clip that starts exactly at the first frame of 3.mp4.
import os, re, sys

MACRO = os.path.expandvars(r"%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Macros\TextBox\RightSlideTextBox.setting")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rightslide_clip3.setting")

SLIDE = 20          # frames for the slide in / out
BLEND = 0.9         # background (Background1) opacity, title + content area
TITLE_SIZE = 0.045
BODY_SIZE = 0.032
LINE_H = 0.043      # one body line, frame-height units
TOP_PAD = 0.023
TITLE_GAP = 0.08    # top of box -> top of body
BOTTOM_PAD = 0.04

# (id, in, out, title, body)  in/out = comp frames where the box starts sliding in / finishes sliding out
BOXES = [
    ("Skill", 670, 2998, "ตีปกติ & สกิลต่อสู้",
     "ตีปกติ\n• 50% ใส่ศัตรู 1 ตัว\n\nสกิลต่อสู้ (ใช้ 1 แต้มสกิล)\n• เลือกเพื่อน 1 คนเป็น Emanator\n   ระดับปิติสุข +20% ตลอดไฟต์\n• ยิง 50% ใส่ศัตรูทั้งหมด\n   + 20% เป็นธาตุของ Emanator\n• คืน 1 แต้มสกิล = ไม่เสียแต้มเลย"),
    ("Wish", 2998, 6403, "Wishpower",
     "ไม่ใช้พลังงาน · ครบ 8 กดอัลติ · สูงสุด 10\n\nหาได้ 4 ทาง (ทางละ +1 แต้ม)\n1  กดตีปกติ / สกิลต่อสู้ / สกิลปิติสุข\n2  Emanator เริ่มเทิร์น\n3  จุดขำขันแตะ 40 ครั้งแรก\n    ทั้งทีม CRIT DMG +40% 3 เทิร์น\n4  ได้ฮีลหรือโล่จากเพื่อน\n    (1 ครั้งต่อการกดอัลติ 1 ครั้ง)"),
    ("E1", 6403, 7060, "Eidolon 1",
     "• เข้าไฟต์ได้ Wishpower 5 แต้มทันที\n• ตอนอยู่ในสนาม ทั้งทีมได้\n   เสียงหัวเราะ (Merrymake) +15%"),
    ("Elation", 21610, 24365, "สกิลปิติสุข",
     "• ออกเป็นคนสุดท้ายในช่วงเวลา Aha เสมอ\n• 60% ใส่ศัตรูทั้งหมด\n• + True DMG 20% ของดาเมจทั้งทีม\n   ในรอบนั้น แบ่งเท่ากันทุกตัว\n• ใช้แล้วได้ Wishpower +1\n\nE4\n• True DMG +25%\n• นับแต้มเจ๋งแจ๋วของเพื่อน +100%"),
    ("Free", 28095, 29945, "ได้ฟรีแค่มีในไอดี",
     "• Nihilux นำช่วงเวลา Aha แทน\n   กดข้ามแอนิเมชันได้\n• Speed ช่วงเวลา Aha  80 > 94\n• สปีด 125 / 150\n   ได้ระดับปิติสุข 120% / 150%\n• เข้าไฟต์ เร่งแอคชันตัวเอง 30%"),
    ("Tech", 29945, 31027, "เทคนิค",
     "• สร้างมิติรอบตัว 20 วินาที\n   มอนติด Misjudgment มองไม่เห็นเรา\n• เข้าไฟต์ ช่วงเวลา Aha ได้\n   Extra Turn ทันที (จุดขำขัน 20)\n• สรุป: ได้ Aha ฟรี 1 รอบตั้งแต่เปิดไฟต์"),
]

INNER = ["Line", "LineColor", "Text1", "DropShadow1", "Background1", "Merge1", "MrgTitle", "Box", "MrgText", "Transform1"]


def group_text(src):
    """Return the GroupOperator block of the macro (from 'RightSlideTextBox11 = GroupOperator {' to its closing brace)."""
    start = src.index("RightSlideTextBox11 = GroupOperator {")
    depth, i = 0, src.index("{", start)
    while True:
        c = src[i]
        if c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
        i += 1


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def make(g, bid, t_in, t_out, title, body, x_pos):
    p = f"RS{bid}_"
    # rename inner tools everywhere (SourceOp, expressions, tool definitions)
    for name in sorted(INNER, key=len, reverse=True):
        g = re.sub(rf'(?<![A-Za-z0-9_]){name}(?=[ .=\"])', p + name, g)
    g = g.replace("RightSlideTextBox11 = GroupOperator", f"RS_{bid} = GroupOperator", 1)
    # drop the published Content input (body is wired inside)
    g = re.sub(r'\t\t\t\tMainInput1 = InstanceInput \{[^{}]*\},\n', "", g)
    n_lines = body.count("\n") + 1
    height = TOP_PAD + TITLE_GAP + n_lines * LINE_H + BOTTOM_PAD
    # box size
    g = g.replace('Height = Input { Value = 0.455, },', f'Height = Input {{ Value = {height:.3f}, }},')
    g = g.replace('Default = 0.455,', f'Default = {height:.3f},')
    # title
    g = g.replace('StyledText = Input { Value = "dsdsds", },', f'StyledText = Input {{ Value = {lua_str(title)}, }},')
    g = g.replace('Size = Input { Value = 0.1043, },', f'Size = Input {{ Value = {TITLE_SIZE}, }},')
    # background blend
    g = g.replace(f'TopLeftBlue = Input {{ Value = 0.2705882352941, }}\n',
                  f'TopLeftBlue = Input {{ Value = 0.2705882352941, }},\n\t\t\t\t\t\tBlend = Input {{ Value = {BLEND}, }}\n', 1)
    # Switch animation
    g = g.replace('Switch = Input { Value = 1, }',
                  f'Switch = Input {{ SourceOp = "{p}SwitchSpline", Source = "Value", }}')
    # wire body into MrgText
    g = g.replace(f'{p}MrgText = Merge {{\n\t\t\t\t\tCtrlWShown = false,\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {{\n',
                  f'{p}MrgText = Merge {{\n\t\t\t\t\tCtrlWShown = false,\n\t\t\t\t\tNameSet = true,\n\t\t\t\t\tInputs = {{\n'
                  f'\t\t\t\t\t\tForeground = Input {{ SourceOp = "{p}Body", Source = "Output", }},\n')
    a, b = t_in, t_out
    spline = f'''				{p}SwitchSpline = BezierSpline {{
					SplineColor = {{ Red = 225, Green = 177, Blue = 74 }},
					NameSet = true,
					KeyFrames = {{
						[{a}] = {{ 0, RH = {{ {a + SLIDE / 3:.3f}, 0 }}, }},
						[{a + SLIDE}] = {{ 1, LH = {{ {a + SLIDE * 2 / 3:.3f}, 1 }}, RH = {{ {a + SLIDE + 10}, 1 }}, }},
						[{b - SLIDE}] = {{ 1, LH = {{ {b - SLIDE - 10}, 1 }}, RH = {{ {b - SLIDE * 2 / 3:.3f}, 1 }}, }},
						[{b}] = {{ 0, LH = {{ {b - SLIDE / 3:.3f}, 0 }}, }}
					}}
				}},
				{p}Body = TextPlus {{
					CtrlWShown = false,
					NameSet = true,
					Inputs = {{
						Width = Input {{ Value = 1920, }},
						Height = Input {{ Value = 1080, }},
						UseFrameFormatSettings = Input {{ Value = 1, }},
						["Gamut.SLogVersion"] = Input {{ Value = FuID {{ "SLog2" }}, }},
						Center = Input {{
							Value = {{ 0.7, 0.6 }},
							Expression = "Point({p}Box.Center.X-{p}Box.Width/2+{p}Line.Width+0.012, {p}Box.Center.Y+{p}Box.Height/2-{TOP_PAD + TITLE_GAP})",
						}},
						StyledText = Input {{ Value = {lua_str(body)}, }},
						Font = Input {{ Value = "Sukhumvit Set", }},
						Style = Input {{ Value = "Bold", }},
						Size = Input {{ Value = {BODY_SIZE}, }},
						VerticalTopCenterBottom = Input {{ Value = -1, }},
						VerticalJustificationNew = Input {{ Value = 3, }},
						HorizontalLeftCenterRight = Input {{ Value = -1, }},
						HorizontalJustificationNew = Input {{ Value = 3, }}
					}},
					ViewInfo = OperatorInfo {{ Pos = {{ 553, -15 }} }},
				}},
'''
    g = g.replace("\t\t\tTools = ordered() {\n", "\t\t\tTools = ordered() {\n" + spline, 1)
    g = g.replace("ViewInfo = GroupInfo { Pos = { 0, 0 } },", f"ViewInfo = GroupInfo {{ Pos = {{ {x_pos}, -100 }} }},", 1)
    return g


def main():
    src = open(MACRO, encoding="utf-8").read()
    base = group_text(src)
    groups = [make(base, bid, a, b, t, body, i * 165) for i, (bid, a, b, t, body) in enumerate(BOXES)]
    # main merge line: RS_Mrg_<id>, Background chained left -> right, each box drops in from above
    merges, prev = [], None
    for i, (bid, *_rest) in enumerate(BOXES):
        bg = f'\n\t\t\t\tBackground = Input {{ SourceOp = "{prev}", Source = "Output", }},' if prev else ""
        merges.append(f'''RS_Mrg_{bid} = Merge {{
			NameSet = true,
			Inputs = {{{bg}
				Foreground = Input {{ SourceOp = "RS{bid}_Transform1", Source = "Output", }},
				PerformDepthMerge = Input {{ Value = 0, }}
			}},
			ViewInfo = OperatorInfo {{ Pos = {{ {i * 165}, 0 }} }},
		}}''')
        prev = f"RS_Mrg_{bid}"
    out = "{\n\tTools = ordered() {\n\t\t" + ",\n\t\t".join(groups + merges) + "\n\t},\n\tActiveTool = \"RS_Skill\"\n}\n"
    if out.count("{") != out.count("}"):
        sys.exit("brace mismatch")
    open(OUT, "w", encoding="utf-8").write(out)
    for bid, a, b, t, body in BOXES:
        h = TOP_PAD + TITLE_GAP + (body.count("\n") + 1) * LINE_H + BOTTOM_PAD
        print(f"RS_{bid:8s} in {a:6d}  out {b:6d}  height {h:.3f}  {t}")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
