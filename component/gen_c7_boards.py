"""Clip 7 of the Extra Eidolon video: "who should get Extra Eidolon" boards on four V2 Adjustment Clips.
P1 decision steps, P2 Acheron / Dan Heng IL paths, P3 Jing Yuan + summary, P4 small warning box.

usage: python -I gen_c7_boards.py <ee_boards dir>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from board_lib import (Board, WHITE, FRAME_GOLD, ORANGE, BLUE, inp, smooth, clamp, SLIDE)  # noqa: E402

D = sys.argv[1]
TY = 0.855


def title(c, s, at):
    c.text("Title", s, 0.5, TY, 0.058, FRAME_GOLD, at)
    c.hline("TitleU", 0.2, 0.8, TY - 0.052, at + 0.3)


def arrow_down(c, name, x, y, at):
    bl = c.B.win(at)
    c.polyline(name + "S", [(x, y + 0.035), (x, y - 0.02)], FRAME_GOLD, 6, None, 0, bl)
    c.polyline(name + "H", [(x - 0.012, y), (x, y - 0.024), (x + 0.012, y)], FRAME_GOLD, 6, None, 0, bl)


# ================================================================ P1 (start 43611, len 3489)
B = Board(43611, "C7P1", 3489)
a = B.chain("C7P1_P1")
title(a, "ควรกด Extra Eidolon ให้ใครดี", 728.6)
a.card("S1", 0.5, 0.67, 0.5, 0.09, 731.5)
a.text("S1T", "1) ดูตัวซัพพอร์ตในบัญชีก่อน", 0.5, 0.67, 0.036, FRAME_GOLD, 731.5)
arrow_down(a, "Ar1", 0.32, 0.56, 737.6)
arrow_down(a, "Ar2", 0.68, 0.56, 742.5)
a.card("L", 0.32, 0.39, 0.34, 0.22, 737.6)
a.text("LH", "มี Mortenax Blade", 0.32, 0.43, 0.032, WHITE, 737.6)
a.text("LT", "» Acheron", 0.32, 0.355, 0.048, ORANGE, 740.1)
a.card("R", 0.68, 0.39, 0.34, 0.22, 742.5)
a.text("RH", "ไม่มี Blade แต่มี Hanabi / Sunday", 0.68, 0.43, 0.029, WHITE, 742.5)
a.text("RT", "» Dan Heng IL", 0.68, 0.355, 0.048, ORANGE, 744.5)
a.text("JY", "Jing Yuan เป็นอันดับ 3", 0.5, 0.17, 0.036, WHITE, 746.7)
B.page(None, 749.6, a)
b = B.chain("C7P1_P2")
title(b, "ถ้า Eidolon ของ 2 ตัวไม่เท่ากัน", 749.8)
steps = [("ตัวไหนมี E6 » เลือกตัวนั้นก่อน", 753.5), ("ไม่มี E6 ทั้งคู่ » เลือกตัวที่มี E2", 757.7),
         ("ไม่มี E2 ทั้งคู่ » กลับไปดูตัวซัพ", 759.5)]
for k, (s, at) in enumerate(steps):
    y = 0.67 - k * 0.14
    b.card(f"St{k}", 0.3, y, 0.42, 0.1, at)
    b.text(f"StN{k}", f"{k + 1})", 0.12, y, 0.034, FRAME_GOLD, at)
    b.text(f"StT{k}", s, 0.32, y, 0.03, WHITE, at)
b.card("J", 0.75, 0.53, 0.36, 0.38, 766.3, edge=ORANGE)
b.text("JH", "Jing Yuan E4 ขึ้นไป", 0.75, 0.665, 0.036, ORANGE, 766.3)
b.text("J1", "+ อีก 2 ตัวยัง E0", 0.75, 0.6, 0.03, WHITE, 768.2)
b.text("J2", "» เลือก Jing Yuan ได้", 0.75, 0.545, 0.032, WHITE, 770.0)
b.text("J3", "แต่ถ้า DHIL ถึง E2 แล้ว", 0.75, 0.465, 0.028, WHITE, 772.1)
b.text("J4", "» เลือกตัวที่มี E2 ก่อน", 0.75, 0.415, 0.028, WHITE, 774.6)
b.card("Bd", 0.5, 0.16, 0.66, 0.1, 776.8, edge=ORANGE)
b.text("BdT", "เพราะทีม Jing Yuan E6 ยังตามหลังอยู่ราว 1/4", 0.5, 0.16, 0.036, ORANGE, 776.8)
B.page(749.6, None, b)
B.finish(f"{D}/base_c7p1.comp", f"{D}/c7p1.comp", t_in=727.6, t_out=780.6, slide_in=True, slide_out=True)

# ================================================================ P2 (start 47100, len 3119)
B = Board(47100, "C7P2", 3119)
a = B.chain("C7P2_P1")
title(a, "อวย Acheron แต่ยังไม่มี Mortenax Blade", 785.5)
a.card("K", 0.5, 0.7, 0.56, 0.09, 792.6, edge=ORANGE)
a.text("KT", "เก็บทองไปกด Mortenax Blade ก่อน", 0.5, 0.7, 0.036, ORANGE, 792.6)
BX0, SC = 0.33, 0.4 / 120000
for k, (lab, v, txt, col, at) in enumerate([("ไม่มี Blade (ทุกตัว E2)", 75000, "~75,000 / ATV", WHITE, 798.4),
                                             ("มี Blade", 118000, "เกือบ 120,000 / ATV", BLUE, 801.2)]):
    y = 0.54 - k * 0.14
    a.text(f"BL{k}", lab, 0.2, y, 0.03, WHITE, at)
    a.rect(f"B{k}", BX0 + v * SC / 2, y, v * SC, 0.07, col if k else (0.8, 0.82, 0.88), at, radius=0.25, grow=30)
    a.text(f"BV{k}", txt, BX0 + v * SC + 0.1, y, 0.028, ORANGE if k else WHITE, at + 0.4)
a.text("N1", "ได้ Blade แล้วค่อยอัปเกรดอย่างอื่นต่อ", 0.5, 0.3, 0.034, WHITE, 806.0)
a.card("RS", 0.5, 0.15, 0.72, 0.1, 808.2)
a.text("RST", "ยังไม่มี Robin Summer » ใช้ Aventurine Waveflair คู่ Blade ไปก่อน", 0.5, 0.15, 0.032, WHITE, 810.5)
B.page(None, 815.3, a)
b = B.chain("C7P2_P2")
title(b, "อวย Dan Heng IL (ยัง E0 / E1)", 815.8)
b.card("K", 0.5, 0.7, 0.62, 0.09, 819.4, edge=ORANGE)
b.text("KT", "เล็ง E2 ก่อน » ดันดาเมจทีมได้ราวครึ่งหนึ่ง", 0.5, 0.7, 0.034, ORANGE, 819.4)
b.text("SH", "แล้วค่อยหาซัพพอร์ตตามมา", 0.5, 0.58, 0.036, FRAME_GOLD, 823.2)
pairs = [("Robin Summer + Hanabi", "ดีที่สุด", 825.8), ("Robin Summer + Aventurine Waveflair", "รองลงมา", 827.4),
         ("ยังไม่มี Robin Summer » Sunday / Hanabi ไปก่อน", "ทางเลือก", 831.8)]
for k, (s, tag, at) in enumerate(pairs):
    y = 0.46 - k * 0.15
    b.card(f"P{k}", 0.5, y, 0.7, 0.11, at, edge=ORANGE if k == 0 else (0.898, 0.694, 0.290))
    b.text(f"PN{k}", f"{k + 1})", 0.19, y, 0.036, FRAME_GOLD, at)
    b.text(f"PT{k}", s, 0.5, y, 0.031, WHITE, at)
    b.text(f"PG{k}", tag, 0.785, y, 0.026, ORANGE if k == 0 else WHITE, at)
B.page(815.3, None, b)
B.finish(f"{D}/base_c7p2.comp", f"{D}/c7p2.comp", t_in=0, t_out=999, slide_in=False, slide_out=False)

# ================================================================ P3 (start 50219, len 4620)
B = Board(50219, "C7P3", 4620)
a = B.chain("C7P3_P1")
title(a, "อวย Jing Yuan แต่ทีมยังไม่พร้อม", 837.4)
a.text("Q", "ดูเหตุผลที่อยากกดก่อน", 0.5, 0.735, 0.034, FRAME_GOLD, 839.4)
a.card("L", 0.28, 0.55, 0.4, 0.25, 841.5)
a.text("LH", "อยากให้ Lightning-Lord ออกท่าไว", 0.28, 0.615, 0.03, WHITE, 841.5)
a.text("LM", "เล่นสนุกขึ้น", 0.28, 0.565, 0.03, WHITE, 843.3)
a.text("LT", "» กด Extra Eidolon ได้เลย", 0.28, 0.485, 0.034, ORANGE, 845.1)
a.card("R", 0.72, 0.55, 0.4, 0.25, 847.3, edge=ORANGE)
a.text("RH", "อยากให้ทีมแรงขึ้น", 0.72, 0.62, 0.032, WHITE, 847.3)
a.text("RM", "เก็บ Eidolon ไว้ทีหลัง ลงทองที่", 0.72, 0.56, 0.028, WHITE, 849.2)
a.text("RT", "LC Anaxa · Robin Summer E2 · Huohuo E1", 0.72, 0.49, 0.027, ORANGE, 851.7)
a.card("W", 0.5, 0.33, 0.84, 0.1, 856.9)
a.text("WT", "เพราะทีม Ashveil ลง 16 ทอง ยังได้แค่ ~2/3 ของทีม Acheron / DHIL ที่ลงทองเท่ากัน", 0.5, 0.33, 0.029,
       WHITE, 856.9)
a.card("T", 0.5, 0.16, 0.84, 0.15, 862.8)
a.text("TH", "มี Aventurine Waveflair » สลับมาแทน Ashveil ได้ ทีมแรงขึ้น", 0.5, 0.19, 0.03, FRAME_GOLD, 862.8)
a.text("TT", "แต่ตัวทำดาเมจหลักจะเปลี่ยนจาก Jing Yuan เป็น Aventurine Waveflair", 0.5, 0.13, 0.028, WHITE, 869.2)
B.page(None, 878.5, a)
b = B.chain("C7P3_P2")
title(b, "สรุป: กด Extra Eidolon ให้ใครดี", 878.7)
b.text("Sub", "แนะนำ 2 ทางเลือก", 0.5, 0.735, 0.034, FRAME_GOLD, 882.5)
b.card("A", 0.28, 0.41, 0.4, 0.5, 884.9)
b.text("AH", "1) Acheron", 0.28, 0.59, 0.05, FRAME_GOLD, 884.9)
b.text("A1", "ขาด Mortenax Blade", 0.28, 0.5, 0.032, WHITE, 899.4)
b.text("A2", "» ดาเมจตกค่อนข้างเยอะ", 0.28, 0.45, 0.032, WHITE, 901.8)
b.text("A3", "ซัพครบทุกตัว", 0.28, 0.33, 0.032, WHITE, 903.8)
b.text("A4", "» แรงกว่า DHIL ระดับหนึ่ง", 0.28, 0.27, 0.034, ORANGE, 905.9)
b.card("B", 0.72, 0.41, 0.4, 0.5, 887.6)
b.text("BH", "2) Dan Heng IL", 0.72, 0.59, 0.05, FRAME_GOLD, 887.6)
b.text("B1", "ขอแค่มี Hanabi", 0.72, 0.5, 0.032, WHITE, 890.0)
b.text("B2", "+ ซัพอีกตัวเป็นใครก็ได้", 0.72, 0.45, 0.032, WHITE, 891.8)
b.text("B3", "ดีสุดคือ Robin Summer", 0.72, 0.33, 0.032, WHITE, 893.9)
b.text("B4", "» ทำผลงานได้ดีแล้ว", 0.72, 0.27, 0.034, ORANGE, 897.6)
B.page(878.5, None, b)
B.finish(f"{D}/base_c7p3.comp", f"{D}/c7p3.comp", t_in=0, t_out=911.0, slide_in=False, slide_out=True)

# ================================================================ P4 (start 54839, len 1316) small box, right side
B = Board(54839, "C7P4", 1316)
c = B.chain("C7P4_Box")
X0, W = 0.775, 0.36
c.card("Bx", X0, 0.6, W, 0.3, None, edge=ORANGE)
c.text("H", "ข้อควรระวัง", X0, 0.71, 0.036, ORANGE, 914.6)
c.text("L1", "หวังดาเมจใกล้ทีม meta (ปิติสุข)", X0, 0.645, 0.027, WHITE, 918.3)
c.text("L2", "» ต้องลงทองมากกว่าทีมปิติสุข", X0, 0.595, 0.027, ORANGE, 922.6)
c.text("L3", "ไม่ซีเรียส » กด Extra Eidolon", X0, 0.53, 0.027, WHITE, 929.2)
c.text("L4", "มาเล่นได้เลย", X0, 0.49, 0.027, WHITE, 929.6)
F = B.F
si = smooth(clamp(f"(time-{F(914.2)})/{SLIDE}"))
so = smooth(clamp(f"(time-{F(933.3)})/{SLIDE}"))
B.add("C7P4_Move", "Transform", [inp("Input", src=c.out),
                                 inp("Center", "{ 0.5, 0.5 }", f"Point(0.5+(1-({si}-{so}))*0.45, 0.5)")])
B.add("C7P4_BoardOver", "Merge", [inp("Background", src="MediaIn1"), inp("Foreground", src="C7P4_Move"),
                                  inp("PerformDepthMerge", 0)])
B._write(f"{D}/base_c7p4.comp", f"{D}/c7p4.comp")
