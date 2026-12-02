# config for gen_hbar_pages.py: Teammate Score, Silver Wolf 999 team (clip 7; frames below = timeline - 271726)
# values: Aha Guide.xlsx "TM SW" (EMC = 100%). Same pattern as clip 8 (cfg_tmeva): bars use the
# CharComponent 400 x 400 art, NoteBox keeps the emotes and only covers the per-teammate talk (user)
SLIDE = 50
# the clip 7 Adjustment Clip on V2 (271783-278048) is a copy whose comp runs -1780..4484:
# generate in these frames (timeline - 271726), then shift_comp_time.py ... 1837 -1780 4484
ITEM = (57, 6321)                    # the clip's first / last frame in these frames
IN_AT, OUT_AT = ITEM[0], ITEM[1] - SLIDE - 10
VIS_IN = (99, 219)                  # user: bars start when the portrait circle is ~70% formed (pop IN_AT..IN_AT+60)
VIS_OUT = (4490, 4610)
SWAP = 4612                         # "ถ้าหากเราไม่มี Pearl" 276369
VIS_IN2 = (4615, 4735)
MIN, MAX = 50, 147
TITLES = ("SW 999 + Pearl", "SW 999 + Huohuo")
RING = ("#982B34", "#D1C0CA")   # portrait ring gradient (user)
TITLE1_DX = 0.06   # page-1 title shifted right too (user)
TITLE2_DX = 0.09   # page-2 title shifted right: "SW 999 + Huohuo" ran under the portrait (user)
EM = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\Emote\\\\Elation\\\\"
NIHI = EM + "Nihilux\\\\1.png"
C4 = "E:\\\\Youtube\\\\Image\\\\hsr\\\\Character\\\\CharComponent\\\\400 x 400\\\\Elation\\\\"   # bar images (user)
# after generating: swap_loader_image.py <out> <out2> '400 x 400.{1,4}Elation.{1,4}Pearl\.png' '.../400 x 400/Elation/Pearl New.png'
#   (user: Pearl bars use 'Pearl New'; the old-Pearl loaders stay as disabled *_Old copies)
BARS = [
    ("Bnew", "GC_3", "LeftText_3", "LC_Pearl", ("Nihilux", 146.2, C4 + "Nihilux.png"), ("Nihilux", 132.3, C4 + "Nihilux.png")),
    ("B2", "GC_2", "LeftText_2", "LC_Evanescia", ("Pearl", 128.8, C4 + "Pearl.png"), ("Yao Guang", 131.7, C4 + "Yao Guang.jpg")),
    ("B3", "GC_2_1", "LeftText_2_1", "LC_YaoGuang", ("Yao Guang", 122.1, C4 + "Yao Guang.jpg"), ("Pearl", 128.8, C4 + "Pearl.png")),
    ("B4", "GC_2_2", "LeftText_2_2", "LC_Mushy", ("Sparxie", 119.7, C4 + "Sparxie.png"), ("Sparxie", 114.7, C4 + "Sparxie.png")),
    ("B5", "GC_2_3", "LeftText_2_3", "LC_Tomorrow", ("EMC", 100.0, C4 + "EMC.png"), ("EMC", 100.0, C4 + "EMC.png")),
]

NOTE_IN = (720, 760)   # NoteBox stays off until the per-item talk starts (user): "สำหรับ Nihilux เนี่ยการเร่ง" ~940.8s
NOTE_OUT = (SWAP, SWAP + 40)   # user: NoteBox only while each teammate is explained; none on the Huohuo page
NOTES = [  # (start frame, title, Thai info, image: loader name or file path)
    (0, "Nihilux", "• ดันช่วงเวลา Aha + ปลดล็อค\n  ความสามารถลับให้พาร์ทปิติสุข\n• SW สะสม Hidden MMR เร็วขึ้นมาก\n  ดาเมจ SW +35–45%\n• ความสามารถลับคอมโบกับของ SW\n  SW เก็บอัลติได้เร็วขึ้นอีก\n• Score 146.2%", NIHI),
    (2137, "Pearl", "• ดันแอคชัน ใช้ท่าไม้ตายได้ไวขึ้น\n• แจกจุดขำขัน + แต้มเจ๋งแจ๋วชั่วคราว\n  Nihilux ช่วยยกระดับให้อีกขั้น\n• Score 128.8%", EM + "Pearl.png"),
    (2942, "Yao Guang", "• ซัพพอร์ตทีมปิติสุขตั้งแต่ 4.0\n• บัฟทีมปิติสุข\n  + ทริกเกอร์ช่วงเวลา Aha ได้\n• Score 122.1%", EM + "Yao Guang.png"),
    (3796, "Sparxie", "• ออกแบบมาเล่นคู่กับ Silver Wolf\n• ใช้แต้มสกิลแล้วได้จุดขำขัน\n  คอมโบกับพรสวรรค์ของ SW\n• Score 119.7%", EM + "Sparxie.png"),
]
