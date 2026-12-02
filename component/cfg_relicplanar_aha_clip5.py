# config for gen_hbar_pages.py: Relic -> Planar (clip 5, V2 01:04:19:10)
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
TITLES = ("Relic Set", "Planar Set")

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
