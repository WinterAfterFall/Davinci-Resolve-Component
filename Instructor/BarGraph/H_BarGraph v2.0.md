# H_BarGraph v2.0 — กราฟแท่งแนวนอน (1 ก้อน = กราฟทั้งชุด)

ไฟล์: `macros/BarGraph/H_BarGraph v2.0.setting` · เป็น Group (เปิดดูข้างในได้) · ชื่อ node ข้างใน `HP_*`

กราฟแท่งแนวนอน 1–12 แท่ง มีรูป 1–4 รูปที่ปลายซ้ายของแท่ง ตามด้วยชื่อ และตัวเลขชิดขวา
**สถานะ:** ใช้อยู่ (เพิ่มเข้า Fusion 2026-12-26 ลองในไทม์ไลน์ `Graph Test H` ที่ 60 fps)

## ใช้ตอนไหน
- เทียบหลายตัวเลือกที่มีชื่อ เช่น Light Cone, Teammate Score, ดาเมจของแต่ละทีม
- ต่างจาก `H_BarGraph(Pic+Text)`: ตัวนั้น 1 ก้อนคือ 1 แท่ง ตัวนี้ก้อนเดียวได้ทั้งกราฟ (ใส่ได้ 4 รูปต่อแท่งเท่ากัน) จึง Highlight แล้วหรี่แท่งอื่นได้
- `BarGraph v1.0` เก็บไว้อ้างอิงเท่านั้น
- ไม่รวมพื้นหลัง แผงตัวละคร หัวข้อหน้า และแผง Info ถ้าอยากได้พื้นหลังและแผงซ้ายขวาด้วย ใช้ `H_BarGraph Page v2.0`
- ทุกแท่งมีเงาดำขอบคม (ไม่เบลอ) เยื้องลงขวาล่าง 45° ระยะ 6% ของความหนาแท่ง เท่ากับ `H_BarGraph(Pic+Text)` ค่าคงที่ ไม่มีช่องให้ปรับ
- ขอบแท่งและขอบรูปตั้งตรง (ตัว Page เป็นขอบเฉียง ให้รับกับแผงตัวละคร)

## การต่อสาย
- **Input `Bar N Picture 1`–`Bar N Picture 4`**: รูปของแท่งที่ N เรียงจากซ้ายไปขวา ไม่ต่อก็ได้ (ช่องนั้นเห็นสีแท่ง)
- **Output**: กราฟพื้นโปร่งใส 1920×1080 เอาไป Merge ทับพื้นหลัง ถ้ามีแผงตัวละคร ให้กราฟอยู่**ใต้**แผง

## วิธีใช้
1. แท็บ **Controls**: ตั้งจำนวน Bars, Decimals, Unit และ Theme
2. แท็บ **Bars**: ใส่ Name, Value ของแต่ละแท่ง แล้วจัดรูปในแท็บ **Pictures**
   ถ้าจะใส่หลายรูป ตั้ง `Pictures per Bar` ในแท็บ Controls เป็น 2–4 แล้วลบ Name ออกถ้าไม่ใช้ชื่อ
3. คีย์ **Visibility** 0 → 1 แบบ Linear ให้แท่งยืดออกและตัวเลขวิ่ง ใช้ 95 เฟรมที่ 60 fps จะได้ความเร็วเท่าตัว Page (มี ease in / ease out ในตัวแล้ว) รูปในแท่ง fade ขึ้นมาพร้อมชื่อ แล้วตัวเลขตามมา
4. แท็บ **Bars**: คีย์ `Highlight` ของแท่งที่จะเน้น 0 → 1 ใน 20 เฟรมเพื่อเน้น แล้วคีย์กลับ 1 → 0

5. สลับอันดับ: แท็บ **Bars** คีย์ `Order` ของแท่งที่จะสลับในช่วงเฟรมเดียวกัน เช่น Bar 1 จาก 1 → 2 และ Bar 2 จาก 2 → 1 (ตัวอย่างใช้ 30 เฟรม)

ใช้คีย์แบบเส้นตรงได้ทุกอัน สูตรทำให้นุ่มให้แล้ว ยกเว้น Order ที่ต้องทำคีย์ให้นุ่มเองใน Spline (เลือกคีย์แล้วกด S)

## แต่ละแท็บ
- **Controls**
  - `Unit`: พิมพ์หน่วยท้ายตัวเลขเอง เช่น `%`, `K` ถ้าอยากให้เว้นวรรคให้พิมพ์ช่องว่างนำหน้า เช่น ` วินาที` เว้นว่างไว้คือไม่มีหน่วย
  - `Max`: ค่าที่แท่งยาวเต็ม ใส่ 0 คือใช้แท่งที่ค่ามากสุด (เหมือน Max ของตัวเก่า แต่ตั้งครั้งเดียว)
  - `Min`: ค่าที่แท่งยาวเป็น 0 ปกติใช้ 0
  - `Show Pictures`: ปิดแล้วรูปหายทั้งกราฟ และชื่อขยับมาชิดซ้าย
  - `Pictures per Bar`: จำนวนรูปต่อแท่ง 1–4 ใช้เท่ากันทั้งกราฟ ตั้งแต่ 2 รูปขึ้นไปตัวเลขจะอยู่ขวานอกแท่งทุกแท่ง รูปต่อกันสนิทไม่มีเส้นกั้น และรูปสุดท้ายจางเข้าแท่งเล็กน้อย (28 px)
  - `Picture Width`: ความกว้างของรูปหนึ่งช่อง ใส่ 0 คืออัตโนมัติ (รูปเดียว 195 px หลายรูปช่องละ 130 px)
  - `Move Name`: ขยับชื่อทุกแท่งไปขวา (บวก) หรือซ้าย (ลบ) เป็นพิกเซล
  - `Bar Delay`: ระยะเหลื่อมของแต่ละแท่ง ค่าเริ่มต้น 0.05, 0 คือขึ้นพร้อมกัน
  - `Info Panel`: คีย์ 0 → 1 ให้กราฟเลื่อนซ้าย 640 px หลบแผงขวา ให้คีย์พร้อมกับ Open ของ Graph_InfoPanel
- **Bars**: `Name` กด Enter ขึ้นบรรทัดใหม่ได้ ขนาดเป็นไปตาม Text Size เสมอ ส่วนที่สูงเกินแท่งถูกตัด
  - `Colour` = Same as Graph คือใช้สีธีมที่ไล่ความเข้มตามค่า ถ้าเลือกสีอื่น แท่งนั้นจะเป็นสีสดตลอด
  - `Order (1 = top)`: ตำแหน่งจากบนของแต่ละแท่ง ชื่อ รูป ค่า และสีเลื่อนไปกับแท่ง ห้ามให้ 2 แท่งใช้เลขเดียวกัน ไม่งั้นจะทับกัน
  - `Highlight (0 > 1)`: แท่งหนาขึ้นแต่ไม่ยาวขึ้น ตัวเลขเป็นสีทอง แท่งอื่นหรี่ลง
- **Pictures**: เลือกรูปที่ 1–4 จาก Dropdown `Picture` แล้วปรับ `Zoom` และ `Center` (X กับ Y อยู่บรรทัดเดียวกัน) ของรูปนั้นในแต่ละหัวข้อ Bar ช่องของรูปอื่นถูกซ่อนไว้แต่ค่ายังอยู่
  - Zoom 1 = ช่องแสดง 80% ของความกว้างภาพ จัดกึ่งกลางภาพ ถ้าอยากเห็นเต็มความกว้างใช้ 0.8 (ภาพที่แบนมากจะซูมมากกว่านี้เองเพื่อให้เต็มความสูงช่อง)
  - `Center` 0.5, 0.5 = กึ่งกลางช่อง หน่วยเป็นสัดส่วนของช่องรูป X มากขึ้นไปขวา Y มากขึ้นไปบน
  - รูปที่ 2–4 มี Expression ให้ตามรูปที่ 1 ของแท่งเดียวกัน ถ้าจะปรับแยก ให้คลิกขวาที่ช่องแล้วเอา Expression ออกก่อน ไม่งั้นค่าจะไม่เปลี่ยน
  - ห้ามคีย์เฟรมที่ Dropdown มันมีไว้เลือกช่องที่โชว์เท่านั้น ไม่มีผลกับภาพ
  - เปิดโปรเจกต์ใหม่หรือก๊อปก้อน ช่องที่โชว์จะกลับเป็น Pic 1 แม้ Dropdown ค้างที่รูปอื่น ให้ดูชื่อหน้าช่อง แล้วเลือก Dropdown ใหม่อีกครั้ง
- **Controls > Layout** (อยู่ใต้หัวข้อ Data): `Left / Right / Top / Bottom Margin` ระยะห่างจากขอบจอแต่ละด้านถึงกราฟ เป็นพิกเซลบนจอ 1920×1080 (ตัวเก่าใส่เป็นสัดส่วน 0–1: ซ้ายขวาคูณ 1920, บนล่างคูณ 1080)
- **Controls > Layout > `Padding`**: ช่องว่างระหว่างแท่ง (พิกเซล) ความหนาแท่งคำนวณเองจากพื้นที่ที่เหลือ สูงสุด 128 px แท่งที่หนาถึง 128 แล้ว ลด Padding จะทำให้แท่งชิดกันแต่ไม่หนาขึ้น
- **Controls > Font**: ฟอนต์และน้ำหนักของตัวหนังสือทั้งหมด การวัดความกว้างชื่อตั้งไว้สำหรับ Open Sans Sukhumvit Bold ฟอนต์ที่กว้างกว่านี้อาจล้นหรือเกือบชนตัวเลข ให้ลด Text Size และฟอนต์ที่ไม่มีภาษาไทย (เช่น Arial ใน Resolve) จะขึ้นเป็นกล่องสี่เหลี่ยม
- **Controls > Text Size / Highlight Strength**: ขนาดตัวหนังสือและความแรงของ Highlight ปกติไม่ต้องแตะ

## ข้อควรระวัง
- `Min` มากกว่า 0 ทำให้เห็นความต่างชัดขึ้น แต่ความยาวแท่งจะไม่ตรงสัดส่วนจริง ควรบอกคนดู
- แท่งสั้นจนชื่อกับตัวเลขไม่พอ ตัวเลขจะย้ายไปอยู่ขวานอกแท่งเอง ชื่อไม่ย่อเอง ถ้ายังยาวเกินจะถูกตัดตรงหน้าตัวเลข ให้ลด Text Size เอง (ตัวหนังสือยังเล็กลงตามความหนาแท่งเมื่อแท่งบางลงจากการใส่หลายแท่ง)
- ปิดรูปแล้วชื่อจะอยู่ชิดซ้าย ถ้าแผงตัวละครมีผมหรือแขนยื่นมาทับชื่อ ให้เพิ่ม `Left Margin`
- ตอนแท่งสลับผ่านกันจะทับกันแวบหนึ่ง แท่งเลขมากอยู่ด้านหน้า
- แท่งที่เกินค่า Bars ไม่ถูกคำนวณ (มี node `HP_On` คั่นไว้) อยากให้เบาให้ลด Bars ไม่ใช่ใส่ค่า 0
- ค่าติดลบใช้ไม่ได้
- แท่งที่สั้นกว่าความกว้างรูปรวม รูปท้ายๆ จะโดนตัดตามปลายแท่ง ให้ลด Picture Width หรือเพิ่มความยาวแท่งด้วย Max / Min
- ใส่หลายรูปพร้อมชื่อ ชื่ออาจล้นแท่งหรือถูกตัด ให้ใช้ Move Name หรือเว้น Name ว่าง
- รูปเดียวแสดงในช่อง 195 × 108 px รูปที่มีกรอบให้เพิ่ม Zoom (Light Cone แบบ Mini ใช้ 1.24)
- ห้ามแก้ค่าใน `HP_Calc` เพราะเป็นค่าที่คำนวณ
- ยังไม่มีแอนิเมชันออก (คีย์ Visibility ย้อนกลับแทนได้) และเส้นอ้างอิง
- ลองใน Resolve แล้วเฉพาะ 7 แท่งรูปเดียว 4 แท่ง 4 รูป และ 12 แท่งพร้อมสลับลำดับ ธีม Red ธีมอื่นและจำนวนแท่งอื่นตรวจในภาพจำลอง เวลาเรนเดอร์ตอนกราฟขยับ (วัดใน Resolve 12 เฟรม รวมค่าพื้นราว 64 ms คลาดเคลื่อนได้ราว 30%): 2 แท่ง 190, 4 แท่ง 315, 6 แท่ง 490, 8 แท่ง 570, 10 แท่ง 690, 12 แท่ง 940 ms ต่อเฟรม

## สำหรับคนแก้ไฟล์
สร้างจาก `python -X utf8 component/gen_h_bar_picture.py` อย่าแก้ `.setting` ด้วยมือ
แบบอ้างอิง: `reference/graph/horizontal-light-cone.png` · ไฟล์ลองทั้งหน้า: `component/Graph_PageH_Test.setting` (รูปเดียว) `Graph_PageH4_Test.setting` (4 รูป) และ `Graph_PageH12_Test.setting` (12 แท่ง + สลับลำดับ)

## Parameters

<!-- PARAMS:BEGIN (generated by tools/macros.py docs - do not edit by hand) -->

Macro tool: `H_BarGraph_v2`

| Node input / output | Connects to (inside) |
|---|---|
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
| out: MainOutput1 | `HP_M12` |

| Tab | Control | Default | Inside node |
|---|---|---|---|
| Controls | **▸ Data** (section) | | |
| Controls | Bars | 7 | `HP_Ctrl.Bars` |
| Controls | Decimals | 1 | `HP_Ctrl.Decimals` |
| Controls | Unit | % | `HP_Ctrl.Unit` |
| Controls | Max (0 = auto) | 0 | `HP_Ctrl.MaxValue` |
| Controls | Min | 0 | `HP_Ctrl.MinValue` |
| Controls | **▸ Layout (pixels from each edge, 1920 x 1080)** (section) | | |
| Controls | Left Margin | 702 | `HP_Ctrl.LeftMargin` |
| Controls | Right Margin | 40 | `HP_Ctrl.RightMargin` |
| Controls | Top Margin | 190 | `HP_Ctrl.TopMargin` |
| Controls | Bottom Margin | 50 | `HP_Ctrl.BottomMargin` |
| Controls | Padding | 14 | `HP_Ctrl.BarGap` |
| Controls | **▸ Look** (section) | | |
| Controls | Theme | 0 | `HP_Ctrl.Theme` |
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
