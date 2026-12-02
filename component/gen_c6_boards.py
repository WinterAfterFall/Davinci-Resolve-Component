"""Clip 6 of the Extra Eidolon video: line-graph explainer boards on three V2 Adjustment Clips.
P1 (graph full, gold 1-3 / 4-9), P2 (graph left + reasons, gold 10-16 / Jing Yuan), P3 (vs Elation team).

usage: python -I gen_c6_boards.py <ee_boards dir>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from board_lib import (Board, WHITE, GOLD, FRAME_GOLD, ORANGE, GREY, BLUE, CARD)  # noqa: E402

D = sys.argv[1]
ACH = (0.66, 0.5, 1.0)
DHL = (0.25, 0.85, 0.75)
JYC = (1.0, 0.78, 0.25)
DATA = {
    "Acheron": [24601, 26981, 37792, 51551, 74868, 78814, 103127, 113466, 123885, 123885, 152961, 152961, 169032, 176781, 176781, 194499, 194499],
    "Dan Heng IL": [23950, 32637, 43377, 56293, 58795, 84357, 91379, 118689, 118689, 128801, 138365, 138365, 153835, 153835, 166616, 166616, 190600],
    "Jing Yuan": [18379, 25621, 34647, 42997, 55835, 67388, 78420, 81069, 83624, 83624, 85285, 85285, 96127, 96127, 98109, 98109, 123640],
}
COLORS = {"Acheron": ACH, "Dan Heng IL": DHL, "Jing Yuan": JYC}
YMAX = 200000
TITLE_Y = 0.855


def seg(vals, g0, g1, X, Y):
    """points of a line between fractional golds g0..g1 (interpolated ends)."""
    def at(g):
        i = min(int(g), 15)
        return vals[i] + (vals[i + 1] - vals[i]) * (g - i)
    gs = [g0] + [g for g in range(17) if g0 < g < g1] + [g1]
    return [(X(g), Y(at(g))) for g in gs]


def graph(B, c, gx0, gx1, gy0, gy1, draw_at, focus=None, small=False, glows=(), end_labels=True):
    """axes, ticks, legend, 3 lines. focus: list of (a, z, name) -> that line bright, others dim."""
    X = lambda g: gx0 + (gx1 - gx0) * g / 16
    Y = lambda v: gy0 + (gy1 - gy0) * v / YMAX
    ts = 0.024 if small else 0.028
    at_ax = draw_at - 1.0 if draw_at is not None else None
    c.rect("AxX", (gx0 + gx1) / 2 + 0.005, gy0, gx1 - gx0 + 0.01, 0.003, GREY, at_ax, grow=30 if at_ax else 0)
    c.rect("AxY", gx0, (gy0 + gy1) / 2 + 0.01, 0.0018, gy1 - gy0 + 0.02, GREY, at_ax)
    for v, lab in ((100000, "100k"), (200000, "200k")):
        c.rect(f"Grid{v}", (gx0 + gx1) / 2, Y(v), gx1 - gx0, 0.0015, (0.3, 0.38, 0.5), at_ax)
        c.text(f"YL{v}", lab, gx0 - 0.035, Y(v), ts, GREY, at_ax)
    for g in (0, 4, 8, 12, 16):
        c.text(f"XL{g}", str(g), X(g), gy0 - 0.035, ts, GREY, at_ax)
    c.text("XT", "ทอง", gx1 + 0.05, gy0 - 0.035, ts, GREY, at_ax)
    c.text("YT", "ดาเมจ/ATV", gx0 - 0.01, gy1 + 0.055, ts, GREY, at_ax)
    for j, (g0, g1, a, z) in enumerate(glows):      # highlight = soft wide glow along each line
        for k, (nm, vals) in enumerate(DATA.items()):
            c.polyline(f"G{j}_{k}", seg(vals, g0, g1, X, Y), COLORS[nm], 22 if not small else 18, a, 30,
                       f"({B.win(a, z)})*0.35")
    for k, (nm, vals) in enumerate(DATA.items()):
        pts = [(X(g), Y(v)) for g, v in enumerate(vals)]
        bl = "1"
        if focus:
            parts = []
            for a, z, who in focus:
                dim = "1" if who == nm else "0.25"
                w = f"min(max((time-{B.F(a)})/20,0),1)*min(max(({B.F(z)}-time)/20,0),1)"
                parts.append(f"{w}*(1-{dim})")
            bl = "1-(" + "+".join(parts) + ")"
        c.polyline(f"L{k}", pts, COLORS[nm], 6 if not small else 5, draw_at, 300 if draw_at else 0, bl)
        if end_labels:
          c.text(f"LN{k}", nm, X(16) + 0.008 + (0.05 if not small else 0.045), Y(vals[16]) + (0.022 if k == 0 else -0.022 if k == 1 else 0),
               ts, COLORS[nm], (draw_at + 5.2) if draw_at else None)
    return X, Y


def band(c, B, name, X, g0, g1, gy0, gy1, a, z):
    c.rect(name, (X(g0) + X(g1)) / 2, (gy0 + gy1) / 2 + 0.01, X(g1) - X(g0), gy1 - gy0 + 0.03, FRAME_GOLD, a,
           until=z, radius=0.03, alpha=0.14, rise=0)


def callout(c, name, txt, a, z, x=0.5, y=0.12, w=0.6, color=WHITE, size=0.03):
    c.card(name, x, y, w, 0.06, a, until=z)
    c.text(name + "T", txt, x, y, size, color, a, until=z)


# ================================================================ P1  (V2 piece start 25683, len 5486)
B = Board(25683, "C6P1", 5486)
c = B.chain("C6P1_A")
c.text("Title", "เทียบ 3 ทีม: เส้นทางอัปเกรด 16 ทอง", 0.5, TITLE_Y, 0.058, FRAME_GOLD, 429.0)
c.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.052, 429.3)
for k, nm in enumerate(DATA):
    y = 0.6 - k * 0.07
    tw = {"Acheron": 0.058, "Dan Heng IL": 0.08, "Jing Yuan": 0.064}[nm]
    c.rect(f"Lg{k}", 0.79, y, 0.03, 0.006, COLORS[nm], 432.0 + 0.3 * k)
    c.text(f"LgT{k}", nm, 0.815 + tw / 2, y, 0.028, WHITE, 432.0 + 0.3 * k)
GX0, GX1, GY0, GY1 = 0.12, 0.7, 0.28, 0.69
X, Y = graph(B, c, GX0, GX1, GY0, GY1, draw_at=434.0, glows=[(0, 3, 446.4, 477.6), (3, 9, 477.6, 519.4)],
             end_labels=False)
callout(c, "Info", "ดาเมจทั้งทีมต่อ ATV ที่ลงศัตรูตัวหลัก", 441.4, 446.4)
# gold 1-3
callout(c, "B1", "ทอง 1: Robin Summer E1 » DHIL +36%", 453.7, 458.8)
callout(c, "B2", "Acheron เริ่มที่ E1 (CRIT Rate) » +10%", 458.8, 464.9)
callout(c, "B3", "ทอง 2: Acheron E2 +40% แต่ DHIL ยังนำ ~15%", 464.9, 472.2)
callout(c, "B4", "ทอง 3: ห่างกันเหลือ ~9%", 472.2, 477.6)
# gold 4-9
callout(c, "C0", "ทอง 4–9: ผลัดกันนำแทบทุกทอง", 477.6, 484.1, color=FRAME_GOLD)
callout(c, "C1", "ทอง 4: Acheron ได้ Robin E2 » นำ 27%", 484.1, 489.0)
callout(c, "C2", "ทอง 5: DHIL E2 (แอคชันทันที) » นำ 7%", 489.0, 496.9)
callout(c, "C3", "ทอง 6: Blade E2 (FuA DMG +75%) » Acheron นำ 13%", 496.9, 507.0)
callout(c, "C4", "ทอง 7: Hanabi E2 » DHIL นำ 5%", 507.0, 512.1)
callout(c, "C5", "สรุป: สูสีมาก DHIL นำแค่ 4–7%", 512.1, 519.4, color=ORANGE)
for g, who, at in ((4, "Acheron", 484.1), (5, "Dan Heng IL", 489.0), (6, "Acheron", 496.9), (7, "Dan Heng IL", 507.0)):
    x, y, z = X(g), Y(DATA[who][g]) + 0.022, (at + 5.0 if g < 7 else 512.1)   # arrow pointing down at the point
    bl = f"({B.win(at, z)})"
    c.polyline(f"AS{g}", [(x, y + 0.085), (x, y + 0.004)], WHITE, 6, None, 0, bl)
    c.polyline(f"AH{g}", [(x - 0.011, y + 0.022), (x, y), (x + 0.011, y + 0.022)], WHITE, 6, None, 0, bl)
B.page(None, None, c)
B.finish(f"{D}/base_c6p1.comp", f"{D}/c6p1.comp", t_in=428.5, t_out=999, slide_in=True, slide_out=False)

# ================================================================ P2  (start 31169, len 6950)
B = Board(31169, "C6P2", 6950)
c = B.chain("C6P2_A")
GX0, GX1, GY0, GY1 = 0.1, 0.42, 0.165, 0.66
X, Y = graph(B, c, GX0, GX1, GY0, GY1, draw_at=None, focus=[(578.8, 640, "Jing Yuan")], small=True,
             glows=[(10, 16, 519.6, 578.8)])
B.page(None, None, c)
p = B.chain("C6P2_P1")
p.text("Title", "ทอง 10–16: Acheron นำจนจบ", 0.5, TITLE_Y, 0.058, FRAME_GOLD, 519.6)
p.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.052, 519.9)
p.text("Sub", "ห่างกันราว 2–17%", 0.75, 0.73, 0.036, ORANGE, 521.0)
p.card("R1", 0.75, 0.62, 0.4, 0.14, 527.6)
p.text("R1H", "1) Robin Summer E4 ช่วยทีม Acheron มากกว่า", 0.75, 0.65, 0.026, FRAME_GOLD, 527.6)
p.text("R1T", "ทีม Acheron +23%  ·  ทีม DHIL +8.5%", 0.75, 0.595, 0.028, WHITE, 529.7)
p.card("R2", 0.75, 0.43, 0.4, 0.14, 538.3)
p.text("R2H", "2) Acheron ยังมีของให้อัปช่วงท้าย", 0.75, 0.46, 0.026, FRAME_GOLD, 538.3)
p.text("R2T", "Blade E4 · LC · E6  vs  Hanabi +5–7%/ทอง", 0.75, 0.405, 0.026, WHITE, 540.0)
p.card("R3", 0.75, 0.24, 0.4, 0.14, 552.1, edge=ORANGE)
p.text("R3H", "ตีศัตรูหลายตัว » DHIL แรงกว่า", 0.75, 0.27, 0.026, ORANGE, 552.1)
p.text("R3T", "ทอง 16: 271,725 vs 264,571", 0.75, 0.215, 0.028, WHITE, 556.3)
B.page(519.4, 578.8, p)
q = B.chain("C6P2_P2")
q.text("Title", "ทำไม Jing Yuan อยู่อันดับ 3 ตลอด", 0.5, TITLE_Y, 0.058, FRAME_GOLD, 579.3)
q.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.052, 579.6)
q.card("J1", 0.75, 0.62, 0.4, 0.14, 583.2)
q.text("J1H", "1) เริ่มต้นต่ำกว่า: ทอง 0 = 18,379 (−25%)", 0.75, 0.65, 0.026, FRAME_GOLD, 583.2)
q.text("J1T", "E2S1: Jing Yuan 28k · Acheron 65k · DHIL 78k", 0.75, 0.595, 0.025, WHITE, 592.0)
q.card("J2", 0.75, 0.43, 0.4, 0.14, 604.4)
q.text("J2H", "2) Ashveil ทำดาเมจเองไม่เยอะ", 0.75, 0.46, 0.026, FRAME_GOLD, 604.4)
q.text("J2T", "แค่ 16–22% ของทีม (หน้าที่: ลด DEF + CRIT DMG)", 0.75, 0.405, 0.024, WHITE, 606.6)
q.card("J3", 0.75, 0.24, 0.4, 0.14, 615.8)
q.text("J3H", "3) ช่วงกลางอัปแล้วได้แค่ 2–3%/ขั้น", 0.75, 0.27, 0.026, FRAME_GOLD, 615.8)
q.text("J3T", "เฉลี่ยโต 12.6%/ทอง ต่ำสุดใน 3 ทีม", 0.75, 0.215, 0.026, ORANGE, 628.9)
B.page(578.8, None, q)
B.finish(f"{D}/base_c6p2.comp", f"{D}/c6p2.comp", t_in=0, t_out=999, slide_in=False, slide_out=False)

# ================================================================ P3  (start 38119, len 5424)
B = Board(38119, "C6P3", 5424)
a = B.chain("C6P3_P1")
a.text("Title", "เทียบกับทีมปิติสุข (SW999)", 0.5, TITLE_Y, 0.058, FRAME_GOLD, 635.5)
a.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.052, 635.8)
a.card("Rule", 0.5, 0.67, 0.6, 0.1, 640.7)
a.text("RuleT", "นับตัวละคร 5 ดาวในทีม = 1 ทอง  ·  EMC ได้ฟรี ไม่นับ", 0.5, 0.67, 0.032, WHITE, 640.7)
a.text("T0", "ตอนยังไม่อัปเกรดอะไร (ทอง 0)", 0.5, 0.53, 0.034, FRAME_GOLD, 652.0)
a.card("L", 0.3, 0.36, 0.3, 0.17, 654.2)
a.text("LH", "ทีม Extra Eidolon", 0.3, 0.395, 0.03, WHITE, 654.2)
a.text("LT", "5 ดาว 4 ตัว", 0.3, 0.33, 0.042, FRAME_GOLD, 654.2)
a.text("Eq", "≈", 0.5, 0.36, 0.07, WHITE, 657.0)
a.card("R", 0.7, 0.36, 0.3, 0.17, 658.7, edge=ORANGE)
a.text("RH", "ทีมปิติสุข", 0.7, 0.395, 0.03, WHITE, 658.7)
a.text("RT", "5 ดาว แค่ 2 ตัว", 0.7, 0.33, 0.042, ORANGE, 658.7)
a.text("JY", "ทีม Jing Yuan ห่างกว่านั้นอีก", 0.5, 0.17, 0.03, WHITE, 661.0)
B.page(635.3, 676.1, a)
b = B.chain("C6P3_P2")
b.text("Title", "ต้องลงทองมากกว่าทีมปิติสุขกี่ทอง", 0.5, TITLE_Y, 0.058, FRAME_GOLD, 676.4)
b.hline("TitleU", 0.2, 0.8, TITLE_Y - 0.052, 676.7)
BX0, UNIT = 0.33, 0.045
b.text("H8", "ทีม 8 ทอง", BX0 + 0.1, 0.735, 0.03, BLUE, 678.6)
b.text("H14", "ทีม 14 ทอง", BX0 + 0.37, 0.735, 0.03, ORANGE, 693.5)
rows = [("Acheron", 2, 6, 682.6), ("Dan Heng IL", 3, 6, 684.9), ("Jing Yuan", 4, 8, 687.0)]
for k, (nm, n8, n14, at) in enumerate(rows):
    y = 0.63 - k * 0.13
    b.text(f"N{k}", nm, 0.2, y, 0.032, WHITE, at)
    b.rect(f"A{k}", BX0 + n8 * UNIT / 2, y, n8 * UNIT, 0.05, BLUE, at, radius=0.25, grow=25)
    b.text(f"AT{k}", f"+{n8}", BX0 + n8 * UNIT + 0.03, y, 0.03, WHITE, at + 0.3)
    b.rect(f"B{k}", BX0 + 0.27 + n14 * UNIT / 2 * 0.5, y, n14 * UNIT * 0.5, 0.05, ORANGE, 695.8 + 0.4 * k, radius=0.25, grow=25)
    b.text(f"BT{k}", f"+{n14}", BX0 + 0.27 + n14 * UNIT * 0.5 + 0.03, y, 0.03, WHITE, 696.2 + 0.4 * k)
b.card("G", 0.3, 0.17, 0.42, 0.1, 707.4)
b.text("GT", "ทีม EE โต 7–13%/ทอง  vs  ปิติสุข 17–31%", 0.3, 0.17, 0.028, WHITE, 707.4)
b.card("SW", 0.76, 0.17, 0.3, 0.1, 718.0, edge=ORANGE)
b.text("SWT", "SW999 E2 » +62%", 0.76, 0.17, 0.038, ORANGE, 718.0)
B.page(676.1, None, b)
B.finish(f"{D}/base_c6p3.comp", f"{D}/c6p3.comp", t_in=0, t_out=724.8, slide_in=False, slide_out=True)
