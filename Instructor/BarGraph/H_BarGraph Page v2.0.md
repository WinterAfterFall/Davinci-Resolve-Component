# H_BarGraph Page v2.0 — หัวข้อ + กราฟแนวนอน + แผงตัวละครซ้าย + แผง Info ขวา

ไฟล์: `macros/BarGraph/H_BarGraph Page v2.0.setting` · เป็น Group (เปิดดูข้างในได้) · ชื่อ node ข้างใน `HP_*` กราฟ, `GC_*` แผงซ้าย, `GI_*` แผงขวา

แพ็กเดียวได้ทั้งหน้า: หัวข้อกับคำอธิบายด้านบน, กราฟ 1–12 แท่งแบบเดียวกับ `H_BarGraph v2.0`, แผงตัวละครพื้นเอียงขอบทองฝั่งซ้าย และแผง Info ที่เลื่อนเข้าจากขอบขวา
**สถานะ:** ใช้อยู่ (เพิ่มเข้า Fusion 2026-12-26 ลองในไทม์ไลน์ `Graph Test H` ที่ 60 fps)

## ใช้ตอนไหน
- หน้าเทียบที่มีตัวละครอยู่ซ้าย และอาจเปิดอธิบายเพิ่มทางขวา
- ถ้าใช้แค่กราฟ ใช้ `H_BarGraph v2.0` จะมี node น้อยกว่า
- ทุกแท่งมีเงาดำขอบคม (ไม่เบลอ) เยื้องลงขวาล่าง 45° ระยะ 6% ของความหนาแท่ง เท่ากับ `H_BarGraph(Pic+Text)` ค่าคงที่ ไม่มีช่องให้ปรับ
- มีพื้นหลังสีเข้มตาม Theme และหัวข้อหน้าในตัว

## การต่อสาย
- **Input `Character`**: รูปตัวละครฝั่งซ้าย (จาก `Character\Portrait`)
- **Input `Info Picture`**: รูปในแผง Info
- **Input `Bar N Picture 1`–`4`**: รูปของแท่งที่ N
- **Output**: ภาพ 1920×1080 มีพื้นหลังแล้ว (ทึบ 90%) ต่อเข้า MediaOut ได้เลย ถ้าจะวางทับคลิป ให้ตั้ง `Background Blend` เป็น 0 แล้วค่อย Merge

## วิธีใช้
1. แท็บ **Controls** และ **Bars**: ตั้งจำนวนแท่ง ธีม ชื่อ และค่า (ธีมเดียวใช้ทั้งกราฟและสองแผง)
2. แท็บ **Title**: พิมพ์หัวข้อและคำอธิบาย
3. แท็บ **Left Panel**: จัดขนาดและตำแหน่งตัวละคร
4. แท็บ **Info Panel**: พิมพ์หัวข้อกับข้อความ 2 ช่อง เลือกภาพเต็มหรือวงกลม
5. คีย์ **Visibility** 0 → 1 ใน 120 เฟรม (2 วินาทีที่ 60 fps) เป็นคีย์แบบ Linear: ทุกส่วนมี ease in / ease out ในตัวแล้ว และเข้าตามจังหวะนี้ (% ของ Visibility)
   - 0–42: แผงสามเหลี่ยมซ้ายเลื่อนเข้า
   - 17–50: หัวข้อ (เฟรม 20–60) คำอธิบายตามมาที่ 25–50
   - 21–62: ตัวละครพุ่งขึ้นจากด้านล่าง 140 px พร้อม fade ขึ้นมา
   - 21–100: กราฟ แท่งบนสุดเริ่มพร้อมตัวละคร รูปในแท่ง fade พร้อมชื่อ แล้วไล่ลงมาจนแท่งล่างสุดจบที่ 100 (ระยะเหลื่อมปรับที่ `Bar Delay` ค่าเริ่มต้น 0.05, 0 = ขึ้นพร้อมกัน)
6. คีย์ **Info Panel** ในแท็บ Controls 0 → 1 (65 เฟรม): แผงขวาเลื่อนเข้า กราฟเลื่อนซ้าย และแผงตัวละครออกไปเอง คีย์กลับเป็น 0 เพื่อปิด
7. `Highlight` และ `Order` ในแท็บ **Bars** ใช้เหมือน `H_BarGraph v2.0`

## แต่ละแท็บ
- ลำดับแท็บ: Controls, Bars, Title, Left Panel, Info Panel, Pictures
- **Controls / Bars / Pictures**: ดูคู่มือ `H_BarGraph v2.0` ส่วน `Font` ในแท็บ Controls ใช้กับข้อความทั้งหน้ารวมหัวข้อและแผง Info
- ค่าเริ่มต้นใน Layout ต่างจาก `H_BarGraph v2.0`: `Left Margin` 765 (พ้นขอบทองและปลายผม), `Top Margin` 240 (เว้นที่ให้หัวข้อ) ถ้าไม่ใช้หัวข้อ ลด `Top Margin` ได้
- **Title**: หัวข้อ (`Title`) และคำอธิบายใต้หัวข้อ (`Description`) แต่ละอันมี Text, Size, Center, Colour (ขาว / ทอง), Italic และ Line Spacing
  - หัวข้อเอียงเป็นค่าเริ่มต้น มุมเท่าปลายแท่ง คำอธิบายเป็นตัวตรง
  - ใช้ขนาดตาม `Size` เสมอ ไม่ย่อให้เอง ส่วนที่เลยขอบจอจะไม่แสดง
  - กด Enter ขึ้นบรรทัดใหม่ได้ หัวข้อหลายบรรทัดดันคำอธิบายลง แต่ไม่ดันกราฟ ให้เพิ่ม `Top Margin` เอง (หัวข้อ 2 บรรทัดราว 380)
  - ลบข้อความให้ว่างคือไม่แสดง หัวข้อเลื่อนตามกราฟตอนเปิดแผง Info
- ช่อง `Center` ทุกช่องคุม X กับ Y ในบรรทัดเดียว 0.5, 0.5 = ตำแหน่งที่ออกแบบไว้ X มากขึ้นไปขวา Y มากขึ้นไปบน หน่วยเป็นสัดส่วนของจอ (0.01 = 19 px แนวนอน, 11 px แนวตั้ง) ยกเว้นในแท็บ Pictures ที่เป็นสัดส่วนของช่องรูป
- **Controls > Look > `Background Blend`**: ความทึบของพื้นหลัง 1 = ทึบ, 0 = โปร่งใส ค่าเริ่มต้น 0.9 (เห็นคลิปข้างล่างจางๆ) คีย์เฟรมได้ (พื้นหลังไม่ขยับตาม Visibility)
- **Left Panel**: `Show Character Panel` ปิดแผงซ้ายได้ ปิดแล้วกราฟไม่ขยายเอง ให้ลด `Left Margin` ในแท็บ Controls หัวข้อ Layout (เช่น 60)
  - `Soft Edge (px)`: ตัวละครเห็นเต็มจนถึงขอบในของเส้นทอง (ก่อนถึงเส้น) แล้วค่อยๆ จางหายในระยะนี้ ค่าเริ่มต้น 120, 0 = ตัดคมที่ขอบทอง, มากขึ้น = เห็นผมยาวขึ้น
- **Info Panel**
  - `Picture Position` > `Bottom Edge`: ขอบล่างของรูป 0 = ไม่เห็นรูปเลย, 1 = รูปเต็มทั้งแผง ค่าเริ่มต้น 0.433 ระหว่างนั้นรูปค่อยๆ จางที่ขอบล่าง ตัวรูปอยู่ที่เดิม มีผลเฉพาะแบบ Full ใกล้ 1 รูปจะอยู่หลังข้อความ อาจอ่านยาก
  - `Heading`: กด Enter ขึ้นบรรทัดใหม่ได้ บรรทัดล่างสุดอยู่เหนือเส้นทองเสมอ บรรทัดที่เพิ่มดันขึ้นข้างบน
  - `Colour` ของหัวข้อ: ขาว / ทอง (ค่าเริ่มต้นทอง ส่วน Text 1 และ Text 2 เป็นขาว)
  - `Padding (to gold line)`: ระยะจากหัวข้อถึงเส้นทอง (พิกเซล)
  - `Gold Line` > `Height`: ความสูงของเส้นทอง 0 = ล่างสุดของแผง, 1 = บนสุด ค่าเริ่มต้น 0.463 หัวข้อ Text 1 และ Text 2 เลื่อนตามเส้น (ใกล้ 1 หัวข้อจะหลุดขอบบน ใกล้ 0 ข้อความจะหลุดขอบล่าง) ถ้าเลื่อนเส้นในแบบ Full ให้ปรับ `Bottom Edge` ตามด้วย ไม่งั้นรูปอาจอยู่หลังหัวข้อ, `Thickness`: ความหนา ใส่ 0 คือซ่อนเส้น
  - `Text 1` / `Text 2`: พิมพ์อิสระ กี่บรรทัดก็ได้ แต่ละช่องมี Size, Center, Colour (ขาว / ทอง) และ Line Spacing ของตัวเอง บรรทัดแรกอยู่ที่เดิม บรรทัดที่เพิ่มต่อลงข้างล่าง
  - หนึ่งช่องมีได้สีเดียวและขนาดเดียว ถ้าอยากได้สองสีให้แยกคนละช่อง

## ข้อควรระวัง
- ข้อความในแผง Info ไม่ย่อหรือตัดบรรทัดเอง ให้ลด Size หรือกด Enter เอง
- Text 1 ที่ยาวเกิน 1 บรรทัดจะลงไปทับ Text 2 ให้เลื่อน Center ของ Text 2 ลง
- แบบ Circle ให้ตั้ง Gold Line `Height` ราว 0.29 เพราะที่ค่าเริ่มต้นหัวข้อจะทับวงกลม
- ถ้าใช้ Loader กับ PNG โปร่งใส ให้ติ๊ก Post-Multiply by Alpha
- แผง Info ที่ปิดอยู่และแผงซ้ายที่ปิดจะไม่ถูกคำนวณ
- ห้ามลบ `GI_Cut` และห้ามแก้ค่าใน `HP_Calc`
- ใน Resolve ลองธีม Red กับน้ำเงิน และแผง Info ทั้งแบบภาพเต็มกับวงกลม ธีมอื่นตรวจในภาพจำลอง

## สำหรับคนแก้ไฟล์
สร้างจาก `python -X utf8 component/gen_h_bar_picture.py` (ฟังก์ชัน `pack`) อย่าแก้ `.setting` ด้วยมือ
ไฟล์ลอง: `component/Graph_PagePack_Test.setting` (ต่อ `Page_Merge` เข้า `MediaOut1`)

## Parameters

<!-- PARAMS:BEGIN (generated by tools/macros.py docs - do not edit by hand) -->

Macro tool: `H_BarGraph_Page_v2`

| Node input / output | Connects to (inside) |
|---|---|
| in: Character | `GC_Slot.Foreground` |
| in: Info Picture | `GI_Slot.Foreground` |
| in: Bar 1 Picture 1 | `HP_Slot1.Foreground` |
| in: Bar 1 Picture 2 | `HP_Slot1_2.Foreground` |
| in: Bar 1 Picture 3 | `HP_Slot1_3.Foreground` |
| in: Bar 1 Picture 4 | `HP_Slot1_4.Foreground` |
| in: Bar 2 Picture 1 | `HP_Slot2.Foreground` |
| in: Bar 2 Picture 2 | `HP_Slot2_2.Foreground` |
| in: Bar 2 Picture 3 | `HP_Slot2_3.Foreground` |
| in: Bar 2 Picture 4 | `HP_Slot2_4.Foreground` |
| in: Bar 3 Picture 1 | `HP_Slot3.Foreground` |
| in: Bar 3 Picture 2 | `HP_Slot3_2.Foreground` |
| in: Bar 3 Picture 3 | `HP_Slot3_3.Foreground` |
| in: Bar 3 Picture 4 | `HP_Slot3_4.Foreground` |
| in: Bar 4 Picture 1 | `HP_Slot4.Foreground` |
| in: Bar 4 Picture 2 | `HP_Slot4_2.Foreground` |
| in: Bar 4 Picture 3 | `HP_Slot4_3.Foreground` |
| in: Bar 4 Picture 4 | `HP_Slot4_4.Foreground` |
| in: Bar 5 Picture 1 | `HP_Slot5.Foreground` |
| in: Bar 5 Picture 2 | `HP_Slot5_2.Foreground` |
| in: Bar 5 Picture 3 | `HP_Slot5_3.Foreground` |
| in: Bar 5 Picture 4 | `HP_Slot5_4.Foreground` |
| in: Bar 6 Picture 1 | `HP_Slot6.Foreground` |
| in: Bar 6 Picture 2 | `HP_Slot6_2.Foreground` |
| in: Bar 6 Picture 3 | `HP_Slot6_3.Foreground` |
| in: Bar 6 Picture 4 | `HP_Slot6_4.Foreground` |
| in: Bar 7 Picture 1 | `HP_Slot7.Foreground` |
| in: Bar 7 Picture 2 | `HP_Slot7_2.Foreground` |
| in: Bar 7 Picture 3 | `HP_Slot7_3.Foreground` |
| in: Bar 7 Picture 4 | `HP_Slot7_4.Foreground` |
| in: Bar 8 Picture 1 | `HP_Slot8.Foreground` |
| in: Bar 8 Picture 2 | `HP_Slot8_2.Foreground` |
| in: Bar 8 Picture 3 | `HP_Slot8_3.Foreground` |
| in: Bar 8 Picture 4 | `HP_Slot8_4.Foreground` |
| in: Bar 9 Picture 1 | `HP_Slot9.Foreground` |
| in: Bar 9 Picture 2 | `HP_Slot9_2.Foreground` |
| in: Bar 9 Picture 3 | `HP_Slot9_3.Foreground` |
| in: Bar 9 Picture 4 | `HP_Slot9_4.Foreground` |
| in: Bar 10 Picture 1 | `HP_Slot10.Foreground` |
| in: Bar 10 Picture 2 | `HP_Slot10_2.Foreground` |
| in: Bar 10 Picture 3 | `HP_Slot10_3.Foreground` |
| in: Bar 10 Picture 4 | `HP_Slot10_4.Foreground` |
| in: Bar 11 Picture 1 | `HP_Slot11.Foreground` |
| in: Bar 11 Picture 2 | `HP_Slot11_2.Foreground` |
| in: Bar 11 Picture 3 | `HP_Slot11_3.Foreground` |
| in: Bar 11 Picture 4 | `HP_Slot11_4.Foreground` |
| in: Bar 12 Picture 1 | `HP_Slot12.Foreground` |
| in: Bar 12 Picture 2 | `HP_Slot12_2.Foreground` |
| in: Bar 12 Picture 3 | `HP_Slot12_3.Foreground` |
| in: Bar 12 Picture 4 | `HP_Slot12_4.Foreground` |
| out: MainOutput1 | `HP_InfoM` |

| Tab | Control | Default | Inside node |
|---|---|---|---|
| Controls | **▸ Data** (section) | | |
| Controls | Bars | 7 | `HP_Ctrl.Bars` |
| Controls | Decimals | 1 | `HP_Ctrl.Decimals` |
| Controls | Unit | % | `HP_Ctrl.Unit` |
| Controls | Max (0 = auto) | 0 | `HP_Ctrl.MaxValue` |
| Controls | Min | 0 | `HP_Ctrl.MinValue` |
| Controls | **▸ Layout (pixels from each edge, 1920 x 1080)** (section) | | |
| Controls | Left Margin | 765 | `HP_Ctrl.LeftMargin` |
| Controls | Right Margin | 40 | `HP_Ctrl.RightMargin` |
| Controls | Top Margin | 240 | `HP_Ctrl.TopMargin` |
| Controls | Bottom Margin | 50 | `HP_Ctrl.BottomMargin` |
| Controls | Padding | 14 | `HP_Ctrl.BarGap` |
| Controls | **▸ Look** (section) | | |
| Controls | Theme | 0 | `HP_Ctrl.Theme` |
| Controls | Background Blend (0 = off) | 0.9 | `HP_Ctrl.BgBlend` |
| Controls | Show Pictures | 1 | `HP_Ctrl.ShowPic` |
| Controls | Pictures per Bar | 1 | `HP_Ctrl.Pics` |
| Controls | Picture Width (0 = auto) | 0 | `HP_Ctrl.PicW` |
| Controls | Move Name (pixels) | 0 | `HP_Ctrl.NameX` |
| Controls | **▸ Animation** (section) | | |
| Controls | Visibility (key 0 > 1) | 1 | `HP_Ctrl.Visibility` |
| Controls | Bar Delay | 0.05 | `HP_Ctrl.Stagger` |
| Controls | Info Panel (key 0 > 1) | 0 | `HP_Ctrl.Side` |
| Controls | **▸ Font** (section) | | |
| Controls | Font | "Open Sans Sukhumvit" | `HP_Font.Font` |
| Controls | Style | "Bold" | `HP_Font.Style` |
| Controls | **▸ Text Size (pixels)** (section) | | |
| Controls | Name | 43 | `HP_Ctrl.NamePx` |
| Controls | Value | 55 | `HP_Ctrl.ValuePx` |
| Controls | **▸ Highlight Strength** (section) | | |
| Controls | Bar Thicker | 0.28 | `HP_Ctrl.HLThick` |
| Controls | Text Bigger | 0.2 | `HP_Ctrl.HLText` |
| Controls | Dim Other Bars | 0.55 | `HP_Ctrl.HLDim` |
| Bars | **▸ Bar 1** (section) | | |
| Bars | Name | Name 1 | `HP_Ctrl.Name1` |
| Bars | Value | 114.5 | `HP_Ctrl.Value1` |
| Bars | Order (1 = top) | 1 | `HP_Ctrl.Ord1` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL1` |
| Bars | Colour | 0 | `HP_Ctrl.Col1` |
| Bars | **▸ Bar 2** (section) | | |
| Bars | Name | Name 2 | `HP_Ctrl.Name2` |
| Bars | Value | 105.5 | `HP_Ctrl.Value2` |
| Bars | Order (1 = top) | 2 | `HP_Ctrl.Ord2` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL2` |
| Bars | Colour | 0 | `HP_Ctrl.Col2` |
| Bars | **▸ Bar 3** (section) | | |
| Bars | Name | Name 3 | `HP_Ctrl.Name3` |
| Bars | Value | 102.7 | `HP_Ctrl.Value3` |
| Bars | Order (1 = top) | 3 | `HP_Ctrl.Ord3` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL3` |
| Bars | Colour | 0 | `HP_Ctrl.Col3` |
| Bars | **▸ Bar 4** (section) | | |
| Bars | Name | Name 4 | `HP_Ctrl.Name4` |
| Bars | Value | 102.5 | `HP_Ctrl.Value4` |
| Bars | Order (1 = top) | 4 | `HP_Ctrl.Ord4` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL4` |
| Bars | Colour | 0 | `HP_Ctrl.Col4` |
| Bars | **▸ Bar 5** (section) | | |
| Bars | Name | Name 5 | `HP_Ctrl.Name5` |
| Bars | Value | 100.5 | `HP_Ctrl.Value5` |
| Bars | Order (1 = top) | 5 | `HP_Ctrl.Ord5` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL5` |
| Bars | Colour | 0 | `HP_Ctrl.Col5` |
| Bars | **▸ Bar 6** (section) | | |
| Bars | Name | Name 6 | `HP_Ctrl.Name6` |
| Bars | Value | 100 | `HP_Ctrl.Value6` |
| Bars | Order (1 = top) | 6 | `HP_Ctrl.Ord6` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL6` |
| Bars | Colour | 0 | `HP_Ctrl.Col6` |
| Bars | **▸ Bar 7** (section) | | |
| Bars | Name | Name 7 | `HP_Ctrl.Name7` |
| Bars | Value | 95.7 | `HP_Ctrl.Value7` |
| Bars | Order (1 = top) | 7 | `HP_Ctrl.Ord7` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL7` |
| Bars | Colour | 0 | `HP_Ctrl.Col7` |
| Bars | **▸ Bar 8** (section) | | |
| Bars | Name | Name 8 | `HP_Ctrl.Name8` |
| Bars | Value | 0 | `HP_Ctrl.Value8` |
| Bars | Order (1 = top) | 8 | `HP_Ctrl.Ord8` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL8` |
| Bars | Colour | 0 | `HP_Ctrl.Col8` |
| Bars | **▸ Bar 9** (section) | | |
| Bars | Name | Name 9 | `HP_Ctrl.Name9` |
| Bars | Value | 0 | `HP_Ctrl.Value9` |
| Bars | Order (1 = top) | 9 | `HP_Ctrl.Ord9` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL9` |
| Bars | Colour | 0 | `HP_Ctrl.Col9` |
| Bars | **▸ Bar 10** (section) | | |
| Bars | Name | Name 10 | `HP_Ctrl.Name10` |
| Bars | Value | 0 | `HP_Ctrl.Value10` |
| Bars | Order (1 = top) | 10 | `HP_Ctrl.Ord10` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL10` |
| Bars | Colour | 0 | `HP_Ctrl.Col10` |
| Bars | **▸ Bar 11** (section) | | |
| Bars | Name | Name 11 | `HP_Ctrl.Name11` |
| Bars | Value | 0 | `HP_Ctrl.Value11` |
| Bars | Order (1 = top) | 11 | `HP_Ctrl.Ord11` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL11` |
| Bars | Colour | 0 | `HP_Ctrl.Col11` |
| Bars | **▸ Bar 12** (section) | | |
| Bars | Name | Name 12 | `HP_Ctrl.Name12` |
| Bars | Value | 0 | `HP_Ctrl.Value12` |
| Bars | Order (1 = top) | 12 | `HP_Ctrl.Ord12` |
| Bars | Highlight (0 > 1) | 0 | `HP_Ctrl.HL12` |
| Bars | Colour | 0 | `HP_Ctrl.Col12` |
| Title | **▸ Title** (section) | | |
| Title | Text | TITLE | `HP_Ctrl.TitleText` |
| Title | Size | 110 | `HP_Ctrl.TitlePx` |
| Title | Center | 0.5, 0.5 | `HP_Ctrl.TitleC` |
| Title | Colour | 0 | `HP_Ctrl.TitleGold` |
| Title | Italic | 1 | `HP_Ctrl.TitleIt` |
| Title | Line Spacing | 0.75 | `HP_Ctrl.TitleGap` |
| Title | **▸ Description** (section) | | |
| Title | Text | Description | `HP_Ctrl.SubText` |
| Title | Size | 44 | `HP_Ctrl.SubPx` |
| Title | Center | 0.5, 0.5 | `HP_Ctrl.SubC` |
| Title | Colour | 0 | `HP_Ctrl.SubGold` |
| Title | Italic | 0 | `HP_Ctrl.SubIt` |
| Title | Line Spacing | 0.9 | `HP_Ctrl.SubGap` |
| Left Panel | **▸ Character Panel** (section) | | |
| Left Panel | Show Character Panel | 1 | `HP_Ctrl.ShowL` |
| Left Panel | **▸ Character** (section) | | |
| Left Panel | Character Size | 1 | `GC_Ctrl.Zoom` |
| Left Panel | Character Center | 0.5, 0.5 | `GC_Ctrl.PC` |
| Left Panel | **▸ Character Edge** (section) | | |
| Left Panel | Soft Edge (px) | 120 | `GC_Ctrl.Fade` |
| Left Panel | Extra Black Outline (px) | 0 | `GC_Ctrl.Outline` |
| Left Panel | White Glow | 0.45 | `GC_Ctrl.Glow` |
| Left Panel | Shadow | 0.45 | `GC_Ctrl.Shade` |
| Info Panel | **▸ Info Panel** (section) | | |
| Info Panel | Picture | 0 | `GI_Ctrl.Circle` |
| Info Panel | **▸ Picture Position** (section) | | |
| Info Panel | Picture Zoom | 1.4 | `GI_Ctrl.Zoom` |
| Info Panel | Picture Center | 0.5, 0.5 | `GI_Ctrl.PC` |
| Info Panel | Bottom Edge | 0.433 | `GI_Ctrl.PicEdge` |
| Info Panel | **▸ Heading** (section) | | |
| Info Panel | Heading | Heading | `GI_Ctrl.Head` |
| Info Panel | Size | 100 | `GI_Ctrl.HeadPx` |
| Info Panel | Center | 0.5, 0.5 | `GI_Ctrl.HeadC` |
| Info Panel | Colour | 1 | `GI_Ctrl.HeadGold` |
| Info Panel | Padding (to gold line) | 46 | `GI_Ctrl.HeadPad` |
| Info Panel | Line Spacing | 0.75 | `GI_Ctrl.HeadGap` |
| Info Panel | **▸ Gold Line** (section) | | |
| Info Panel | Height | 0.463 | `GI_Ctrl.RuleY` |
| Info Panel | Thickness (px) | 6 | `GI_Ctrl.RuleH` |
| Info Panel | **▸ Text 1** (section) | | |
| Info Panel | Text | Text 1 | `GI_Ctrl.Text1` |
| Info Panel | Size | 50 | `GI_Ctrl.Size1` |
| Info Panel | Center | 0.5, 0.5 | `GI_Ctrl.TC1` |
| Info Panel | Colour | 0 | `GI_Ctrl.Gold1` |
| Info Panel | Line Spacing | 0.93 | `GI_Ctrl.Gap1` |
| Info Panel | **▸ Text 2** (section) | | |
| Info Panel | Text | Text 2 | `GI_Ctrl.Text2` |
| Info Panel | Size | 50 | `GI_Ctrl.Size2` |
| Info Panel | Center | 0.5, 0.5 | `GI_Ctrl.TC2` |
| Info Panel | Colour | 0 | `GI_Ctrl.Gold2` |
| Info Panel | Line Spacing | 0.93 | `GI_Ctrl.Gap2` |
| Pictures | Picture | 0 | `HP_Ctrl.PickPic` |
| Pictures | **▸ Bar 1** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom1` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC1` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom1_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC1_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom1_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC1_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom1_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC1_4` |
| Pictures | **▸ Bar 2** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom2` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC2` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom2_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC2_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom2_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC2_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom2_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC2_4` |
| Pictures | **▸ Bar 3** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom3` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC3` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom3_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC3_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom3_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC3_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom3_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC3_4` |
| Pictures | **▸ Bar 4** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom4` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC4` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom4_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC4_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom4_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC4_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom4_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC4_4` |
| Pictures | **▸ Bar 5** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom5` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC5` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom5_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC5_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom5_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC5_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom5_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC5_4` |
| Pictures | **▸ Bar 6** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom6` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC6` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom6_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC6_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom6_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC6_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom6_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC6_4` |
| Pictures | **▸ Bar 7** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom7` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC7` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom7_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC7_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom7_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC7_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom7_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC7_4` |
| Pictures | **▸ Bar 8** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom8` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC8` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom8_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC8_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom8_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC8_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom8_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC8_4` |
| Pictures | **▸ Bar 9** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom9` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC9` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom9_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC9_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom9_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC9_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom9_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC9_4` |
| Pictures | **▸ Bar 10** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom10` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC10` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom10_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC10_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom10_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC10_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom10_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC10_4` |
| Pictures | **▸ Bar 11** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom11` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC11` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom11_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC11_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom11_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC11_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom11_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC11_4` |
| Pictures | **▸ Bar 12** (section) | | |
| Pictures | Pic 1 Zoom | 1 | `HP_Ctrl.Zoom12` |
| Pictures | Pic 1 Center | 0.5, 0.5 | `HP_Ctrl.PC12` |
| Pictures | Pic 2 Zoom | 1 | `HP_Ctrl.Zoom12_2` |
| Pictures | Pic 2 Center | 0.5, 0.5 | `HP_Ctrl.PC12_2` |
| Pictures | Pic 3 Zoom | 1 | `HP_Ctrl.Zoom12_3` |
| Pictures | Pic 3 Center | 0.5, 0.5 | `HP_Ctrl.PC12_3` |
| Pictures | Pic 4 Zoom | 1 | `HP_Ctrl.Zoom12_4` |
| Pictures | Pic 4 Center | 0.5, 0.5 | `HP_Ctrl.PC12_4` |

<!-- PARAMS:END -->
