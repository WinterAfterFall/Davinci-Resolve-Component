# config for gen_hbar_pages.py: Light Cone (clip 5, V2 b12f8d4d, timeline 267308; comp frame = timeline - 267308)
# notes for B6-B8 read RP_Planar_B6..8 (copies): the cloned LC_B* loaders didn't show in the note dissolves
# values: Aha Guide.xlsx "Light Cone" (% vs Mushy S5)
SLIDE = 50
IN_AT, OUT_AT = 0, END - SLIDE - 10
VIS_IN = (50, 170)                  # user: bars started too late; "ส่วนของ Light Cone ที่ดีที่สุด" 855.9s
VIS_OUT = (END + 100, END + 110)    # one page, 8 bars (user): no swap inside the clip
SWAP = END + 120
VIS_IN2 = (END + 130, END + 140)
MIN, MAX = 20, 127
TITLES = ("Light Cone", "Light Cone")
RING = ("#982B34", "#D1C0CA")   # portrait ring gradient (user)
LC = "E:\\\\Youtube\\\\Image\\\\hsr\\\\LC\\\\Mini\\\\Elation\\\\"
R = lambda name, v, f: (name, v, LC + f)
SLC = "E:\\\\Youtube\\\\Image\\\\hsr\\\\LC\\\\Standard\\\\Elation\\\\"   # NoteBox uses the standard art (user)
BARS = [
    ("Bnew", "GC_3", "LeftText_3", "LC_Pearl", R("Nihilux's Signature S1", 126.1, "Nihilux.png"), None),
    ("B2", "GC_2", "LeftText_2", "LC_Evanescia", R("Evanescia's Signature S1", 107.7, "Evanescia.png"), None),
    ("B3", "GC_2_1", "LeftText_2_1", "LC_YaoGuang", R("Sparxie's Signature S1", 100.5, "Hibana LC.png"), None),
    ("B4", "GC_2_2", "LeftText_2_2", "LC_Mushy", R("Today's Good Luck S5", 100.0, "Today's Good Luck.png"), None),
    ("B5", "GC_2_3", "LeftText_2_3", "LC_Tomorrow", R("Mushy Shroomy's Adventures S5", 100.0, "Mushy Shroomy's Adventures.png"), None),
    ("B6", "S6_GC_2_3", "S6_LeftText_2_3", "LC_B6", R("See You at World's End S5", 97.1, "World's End.png"), R("See You at World's End S5", 97.1, "World's End.png")),
    ("B7", "S7_GC_2_3", "S7_LeftText_2_3", "LC_B7", R("Herta Shop LC S5", 96.2, "HertaShop.png"), R("Herta Shop LC S5", 96.2, "HertaShop.png")),
    ("B8", "S8_GC_2_3", "S8_LeftText_2_3", "LC_B8", R("Tomorrow, Together S5", 95.8, "Tomorrow, Together.png"), R("Tomorrow, Together S5", 95.8, "Tomorrow, Together.png")),
]

NOTE_IMGW = 0.68   # standard LC art is tall: keep the Nihilux note text inside the box
NOTE_IN = (172, 212)   # NoteBox stays off until the per-item talk starts (user): "Light Cone ประจำตัวของ Nihilux" 858.0s
NOTE_OUT = (2132, 2172)   # user: no NoteBox from Sparxie's Signature on (no details said)
NOTES = [  # (start frame, title, Thai info, image loader)
    (0, "Upon the First Echo\nof “Aha”", "• Base SPD +12\n  ช่วงเวลา Aha มาเร็วขึ้น\n• กดสกิลใส่เพื่อน ทีมได้จุดขำขัน 10 แต้ม\n• ทั้งทีมเจาะ DEF 16% จนจบไฟต์\n• ดาเมจ ~126.1%", SLC + "nihilux.png"),
    (1158, "Evanescia's Signature", "• Nihilux ใช้ Energy Regen ไม่ได้\n• CRIT DMG + ศัตรูรับดาเมจ +15%\n  ช่วยทั้ง Nihilux และทั้งทีมปิติสุข\n• ดาเมจ ~107.7%", SLC + "Evanescia.png"),
]
