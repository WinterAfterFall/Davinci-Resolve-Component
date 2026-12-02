# config for gen_hbar_pages.py: Teammate Score, Evanescia team (V2 574848d3, timeline 278162; comp frame = timeline - 278162)
# values: Aha Guide.xlsx "TM Eva" (EMC = 100%). 6 bars (B6 = clone of B5); Pearl shown on both pages (user)
SLIDE = 50
IN_AT, OUT_AT = 0, END - SLIDE - 10
VIS_IN = (42, 162)                  # user: bars start when the portrait circle is ~70% formed (pop 0..60)
VIS_OUT = (3260, 3380)
SWAP = 3382                         # "พอเราเปลี่ยน Pearl กลับไปใส่ Huohuo" 281570
VIS_IN2 = (3385, 3505)
MIN, MAX = 0, 165
TITLES = ("Eva + Pearl", "Eva + Huohuo")
TITLE2_DX = 0.04   # page-2 title a bit right of the portrait (user)
RING = ("#982B34", "#D1C0CA")   # portrait ring gradient (user)
EM = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\"
NIHI = EM + "Elation\\\\Nihilux\\\\1.png"
C4 = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\CharComponent\\\\400 x 400\\\\"   # bar images (user)
# after generating: swap_loader_image.py <out> <out2> '400 x 400.{1,4}Elation.{1,4}Pearl\.png' '.../400 x 400/Elation/Pearl New.png'
#   (user: Pearl bars use 'Pearl New'; the old-Pearl loaders stay as disabled *_Old copies)
BARS = [
    ("Bnew", "GC_3", "LeftText_3", "LC_Pearl", ("Pearl", 164.2, C4 + "Elation\\\\Pearl.png"), ("Pearl", 164.2, C4 + "Elation\\\\Pearl.png")),
    ("B2", "GC_2", "LeftText_2", "LC_Evanescia", ("Nihilux", 156.7, C4 + "Elation\\\\Nihilux.png"), ("Yao Guang", 149.5, C4 + "Elation\\\\Yao Guang.jpg")),
    ("B3", "GC_2_1", "LeftText_2_1", "LC_YaoGuang", ("Yao Guang", 153.5, C4 + "Elation\\\\Yao Guang.jpg"), ("Nihilux", 135.2, C4 + "Elation\\\\Nihilux.png")),
    ("B4", "GC_2_2", "LeftText_2_2", "LC_Mushy", ("Sparxie", 106.1, C4 + "Elation\\\\Sparxie.png"), ("Sparxie", 105.1, C4 + "Elation\\\\Sparxie.png")),
    ("B5", "GC_2_3", "LeftText_2_3", "LC_Tomorrow", ("EMC", 100.0, C4 + "Elation\\\\EMC.png"), ("EMC", 100.0, C4 + "Elation\\\\EMC.png")),
    ("B6", "S6_GC_2_3", "S6_LeftText_2_3", "LC_B6", ("Sunday", 68.8, C4 + "Harmony\\\\Sunday.png"), ("Sunday", 83.0, C4 + "Harmony\\\\Sunday.png")),
]

LEFT_SIDEPAD = 1.2   # row-title side padding (user)
NOTE_IN = (838, 878)   # NoteBox stays off until the per-item talk starts (user): "สำหรับ Pearl อย่างที่..." 1050.0s
NOTE_OUT = (SWAP, SWAP + 40)   # user: no NoteBox on the Eva + Huohuo page
NOTES = [  # (start frame, title, Thai info, image loader)
    (0, "Pearl", "• แต้มเจ๋งแจ๋วชั่วคราวให้ Evanescia\n  เพิ่มดาเมจ + เก็บพลังงานเร็วขึ้น\n• Deep Learning เป็น AOE\n  เข้ากับมอนหมู่\n• Score 164.2%", EM + "Elation\\\\Pearl.png"),
    (1930, "Nihilux", "• บัฟทั้งทีม ~48.4%\n  ปลดล็อคความสามารถลับ 18.4%\n  ระดับปิติสุข + CRIT DMG 13%\n• ทำดาเมจเกือบ 30% ของทีม\n• Score 156.7%", NIHI),
]
