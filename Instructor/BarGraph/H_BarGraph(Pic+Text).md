# H_BarGraph(Pic+Text) — กราฟแท่งแนวนอน (รุ่นที่ใช้อยู่ตอนนี้)

ไฟล์: `macros/BarGraph/H_BarGraph(Pic+Text).setting` · ชื่อ group ข้างใน `H_BarGraphPicText`
สกิลที่ใช้เติมข้อมูลกราฟนี้: `resolve-bar-graph` (ใช้ทำ comp "Compare Bar Graph" ร่วมกับ `resolve-hsr-compare-graph`)

> ✅ **นี่คือกราฟแท่งแนวนอนที่ใช้ในงานจริงตอนนี้**
> `BarGraph v1.0` คือรุ่นก่อนหน้า มีฟีเจอร์มากกว่าแต่เก็บไว้อ้างอิงเท่านั้น
> ถ้าต้องการแท่งแนวตั้ง ให้ใช้ `V_BarGraph`

## หน้าตา
**1 มาโคร = 1 แถว** ในแถวมีส่วนประกอบดังนี้:
- แท่งสีน้ำเงินเข้ม (#1325A3) ยืดจากซ้ายไปขวา ปลายแท่งเป็นครึ่งวงกลม มีเงาแข็ง
- **รูป 1–4 รูป** อยู่หัวแถว ตรงจุดเริ่มของแท่ง
- **LeftText**: ชื่อแถว อยู่ในแท่งชิดซ้าย
- **Label**: ตัวเลข % อยู่ที่ปลายแท่ง

กราฟหนึ่งชุดคือมาโครหลายตัวที่ใช้ `Rows` / `Max` / `Min` / margin ชุดเดียวกัน แต่ละตัวมี `Position` ต่างกัน แล้ว merge ซ้อนกัน

## ใช้ตอนไหน
- เทียบค่าของตัวเลือกหลายตัวแบบเรียงแถว เช่น % DMG ของ Light Cone, Relic, ทีม หรือ Teammate Score
- ต้องการรูปตัวละครหรือไอเท็มเป็นหัวแถว ทีมใช้ได้ถึง 4 รูปต่อแถว
- ถ้าเทียบแค่ไม่กี่ค่าแบบแท่งยืน ให้ใช้ `V_BarGraph`

## การต่อสาย
| ช่อง | ต่อกับอะไร |
|---|---|
| **Image 1–4** (input) | ต่อ Loader / MediaIn ของรูปเข้ามา**ตรง ๆ** ไม่ต้องผ่าน Merge หรือ Transform เพราะ group จัดขนาดและตำแหน่งให้เอง |
| **Output** | แถวนี้บนพื้นใส ต้องนำไป Merge ต่อกับแถวอื่นหรือทับฉาก |

- Image 1 อยู่ชิดแท่งที่สุด Image 2–4 เรียงต่อไปทางซ้าย
- **เสียบรูปช่องไหน ต้องติ๊ก `Use Image N` ของช่องนั้น** ช่องที่ไม่ติ๊กจะใช้รูปว่าง เสียบไม่ครบ 4 ช่องก็ไม่พัง

## แอนิเมชัน
คีย์เฟรมแค่ **Visibility** ช่องเดียว:
- **0 → 1** = แถวเล่นเข้า
- **1 → 0** = แถวเล่นออก (ย้อนลำดับเดิม)

ในช่วง Visibility 0 → 1 มีลำดับดังนี้ (`TotalTime = TitleTime + GraphTime` คิดเป็นสัดส่วน ไม่ใช่จำนวนเฟรม):
1. **ช่วง Title** (สัดส่วน `TitleTime`): รูปเด้งขึ้น
2. **ช่วง Graph** (สัดส่วน `GraphTime`): แท่งยืดออกแบบความเร็วคงที่
   - ปลายวงกลมโตเต็มภายในครึ่งแรกของช่วงนี้
   - ตัวเลข % นับขึ้นไปพร้อมกับแท่ง
   - **LeftText กับ Label ค่อย ๆ ชัดขึ้นระหว่าง 50% ถึง 75% ของช่วง Graph**

ค่าเริ่มต้น `TitleTime : GraphTime = 1 : 4` คือใช้ 20% แรกของ Visibility ให้รูปเด้ง และอีก 80% ให้แท่งยืด
ถ้ามีหลายแถว ให้คีย์ Visibility เหลื่อมกันแถวละไม่กี่เฟรม แถวจะได้ไล่ขึ้นทีละแถว

## ขั้นตอนทำกราฟ
1. **เรียงข้อมูล** โดยปกติเรียงจากค่ามากไปน้อย
2. **Rows** = จำนวนแถวที่จะแสดงจริง และต้องตั้งเท่ากันทุกแถว
   - พื้นที่ระหว่าง Top Margin กับ Bottom Margin ถูกแบ่งเป็น `Rows` ช่องเท่า ๆ กัน
   - ถ้า Rows มากเกินไป แถวจะบาง ตัวหนังสือกับรูปจะเล็กจนอ่านยาก ให้ตัดรายการหรือแบ่งเป็นสองฉากแทน
   - ⚠ ค่าในไฟล์มาโครค้างอยู่ที่ `1.65` ต้องตั้งใหม่ทุกครั้ง
3. **Position** ของแต่ละแถว: 1 = บนสุด ไล่ลงไปจนถึง Rows
4. **Max / Min** ให้ทุกแถวใช้ค่าเดียวกัน
   - `Max` = ค่าที่แท่งยาวเต็มพื้นที่ (ชนขอบขวา) ใช้ค่าสูงสุด หรือเลขกลม ๆ ที่สูงกว่าเล็กน้อย
   - `Min` = ค่าที่แท่งยาว 0 ถ้าใช้ 0 สัดส่วนจะตรงความจริง ถ้าตั้ง Min สูงขึ้น ความต่างระหว่างแท่งจะเห็นชัดขึ้น แต่แท่งที่ค่าน้อยสุดต้องยังมองเห็นได้
     (ตัวอย่างจาก Compare Bar Graph: Max 118.1, Min 50)
5. ใส่ค่าทีละแถว: **Value** (ความยาวแท่ง), **Left text → Text** (ชื่อแถว), เสียบรูปพร้อมติ๊ก Use Image
6. คีย์ **Visibility** 0 → 1 ของแต่ละแถว

### ตั้งค่าที่ใช้ร่วมกันไว้ที่แถวแรก (master)
ใน comp ที่มีหลายแถว (เช่น `B1`–`B7` ใน Compare Bar Graph) ให้แถวแรกเป็น **master**
แถวอื่นอ่านค่าที่ใช้ร่วมกันจากแถวแรกผ่าน expression เช่น `B1.Input1` … `B1.Input11` (margin, Rows, Padding, Max, Min, Visibility)
**เวลาจะแก้ค่าที่ใช้ร่วมกัน ให้แก้ที่ master เท่านั้น**

## แต่ละแท็บ
**Controls**
- `Left / Right / Top / Bottom Margin`: กรอบพื้นที่ของกราฟ
- `Padding`: สัดส่วนช่องว่างระหว่างแถว
- `Rows`, `Position`, `Max`, `Min`, `Value`, `Visibility`, `TitleTime`, `GraphTime`: ตามที่อธิบายในหัวข้อด้านบน
- `FullValue`: ⚠ **ยังไม่มี node ไหนใช้ค่านี้** (ดูหัวข้อข้อควรระวัง)

**Label** (ตัวเลขที่ปลายแท่ง)
- `Auto Value` ติ๊ก = แสดง `Value` เป็น `xx.x%` และนับขึ้นตามแท่ง / ไม่ติ๊ก = แสดงข้อความในช่อง `Text`
- `Font`, `Style`, `Color`
- `Text Padding`: ขนาดตัวหนังสือ คำนวณเป็น `ความสูงแถว × (1 − 2×Text Padding)` ค่ามากขึ้น = ตัวเล็กลง
- `Side Padding`: ระยะเยื้องจากปลายแท่ง
- `Thickness`: ความหนาของขอบตัวหนังสือ (ใช้ StrokeV1)

**Left text** (ชื่อแถว)
- `Text` = ชื่อแถว ส่วนช่องที่เหลือ (`Font`, `Style`, `Color`, `Text Padding`, `Side Padding`, `Thickness`) ทำงานแบบเดียวกับแท็บ Label

**Image**
- `Image Size`: ขนาดรูปเป็นจำนวนเท่าของความสูงแถว
- `Use Image 1–4`: เปิด/ปิดแต่ละช่องรูป

## ข้อควรระวัง
- **ยังไม่มี node ไหนใช้ค่า FullValue**: Label แสดง `Value` เสมอ
  ถ้าความยาวแท่งที่ดูสวยไม่ตรงกับตัวเลขจริง (เช่น 5% เทียบกับ 400%) ให้ใช้ `Value` คุมความยาวแท่ง
  แล้ว**ปิด Auto Value และพิมพ์ตัวเลขจริงในช่อง Label → Text** วิธีแก้ถาวรเขียนไว้ในสกิล `resolve-bar-graph` แต่ยังไม่ได้ใส่ลงมาโคร
- **สีแท่งไม่มีใน Inspector**: ถ้าจะเปลี่ยนสี ต้องเปิด group แล้วแก้ที่ node `Color` ข้างใน (ค่าปัจจุบัน #1325A3)
- **Text Padding ใส่ expression ไม่ได้** เพราะ control ตั้งเป็น `INP_Passive` ถ้าต้องการให้แถวอื่นใช้ค่าตาม master
  ให้ตั้ง `INP_External=true, INP_Passive=false` ที่ `Label` / `LeftText` ข้างใน group ก่อน แล้วใส่ expression ที่ tool ข้างใน
- **มาโครที่วางไว้ก่อน 2026-10-01** รูปจะเด้งที่กลางจอแทนหัวแถว ต้องแก้ `Transform1_1_3.Center` ของ group นั้นเป็น
  `Point(GC.LeftMargin, 1 - GC.TopMargin - (1 - GC.TopMargin - GC.BottomMargin) / GC.Rows*(GC.Position - 1)-GC.Height/2)`
- **ใช้คู่กับ NoteBox** (Compare Bar Graph): `RightMargin` ของ master ผูกกับ NoteBox
  (`0.08+NoteArea.Width*NoteArea.Switch*0.2`) แท่งจะสั้นลงเมื่อแผง Note เลื่อนเข้า เวลาเพิ่มแถวต้องรักษา expression นี้ไว้
- ชื่อ tool ข้างในแต่ละ group จะมี suffix เพิ่มเมื่อวางหลายตัว (`GC`, `GC_3_1`, …) เวลาเขียนสคริปต์ให้หา tool จาก group แม่ อย่าใช้ชื่อตรง ๆ

## Parameters

<!-- PARAMS:BEGIN (generated by tools/macros.py docs - do not edit by hand) -->

Macro tool: `H_BarGraphPicText`

| Node input / output | Connects to (inside) |
|---|---|
| in: Image 1 | `ConnectedImage.MainInput1` |
| in: Image 2 | `ConnectedImage.MainInput2` |
| in: Image 3 | `ConnectedImage.MainInput3` |
| in: Image 4 | `ConnectedImage.MainInput4` |
| out: MainOutput1 | `Merge8_3` |

| Tab | Control | Default | Inside node |
|---|---|---|---|
| Controls | Left Margin | 0.32 | `GC.LeftMargin` |
| Controls | Right Margin | 0.08 | `GC.RightMargin` |
| Controls | Top Margin | 0.2772 | `GC.TopMargin` |
| Controls | Bottom Margin | 0.062 | `GC.BottomMargin` |
| Controls | Rows | 1.65 | `GC.Rows` |
| Controls | Position | 1 | `GC.Position` |
| Controls | Padding | 0.3 | `GC.Padding` |
| Controls | Max | 100 | `GC.Max` |
| Controls | Min | 0 | `GC.Min` |
| Controls | Value | 100 | `GC.Value` |
| Controls | Visibility | 1 | `GC.Visibility` |
| Controls | FullValue | 0 | `GC.FullValue` |
| Controls | TitleTime | 1 | `GC.TitleTime` |
| Controls | GraphTime | 4 | `GC.GraphTime` |
| Label | Text | "Hello" | `Label.ManualText` |
| Label | Auto Value | 1 | `Label.AutoValue` |
| Label | Font | "Open Sans" | `Label.Font` |
| Label | Style | "Bold" | `Label.Style` |
| Label | Color (colour) | #E1E1E1 (225, 225, 225) | `Label` |
| Label | Text Padding | 0.27 | `Label.TextPadding` |
| Label | Side Padding | 0.3 | `Label.SidePadding` |
| Label | Thickness | 0.008 | `StrokeV1_3.TextThickness` |
| Left text | Text | "Title" | `LeftText.StyledText` |
| Left text | Font | "Open Sans" | `LeftText.Font` |
| Left text | Style | "Bold" | `LeftText.Style` |
| Left text | Color (colour) | #E1E1E1 (225, 225, 225) | `LeftText` |
| Left text | Text Padding | 0.2559 | `LeftText.TextPadding` |
| Left text | Side Padding | 0.65 | `LeftText.SidePadding` |
| Left text | Thickness | 0.008 | `StrokeV1_1.TextThickness` |
| Image | Image Size | 1 | `ConnectedImage.ImageSize` |
| Image | Use Image 1 | 0 | `ConnectedImage.UseImage1` |
| Image | Use Image 2 | 0 | `ConnectedImage.UseImage2` |
| Image | Use Image 3 | 0 | `ConnectedImage.UseImage3` |
| Image | Use Image 4 | 0 | `ConnectedImage.UseImage4` |

<!-- PARAMS:END -->
