# DavinciResolveComponent

ที่เก็บ component / มาโคร Fusion สำหรับวิดีโอ WAF ใน DaVinci Resolve

## โฟลเดอร์
- `macros/<หมวด>/<Name>.setting`: **ต้นฉบับ**ของมาโครที่ใช้งานจริง โครงโฟลเดอร์ตรงกับ
  `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Macros\<หมวด>\`
  (หมวดตอนนี้: BarGraph, PieChart, Compare, TextBox, Transition, Basic, Other)
- `macros/<หมวด>/<Name>.md`: คู่มือการใช้มาโครตัวนั้น วางไว้ข้างไฟล์ `.setting`
- `component/`: ที่ทำงาน มีสคริปต์ `gen_*.py`, comp สำรอง และ `.setting` ฉบับร่าง
- `Instructor/`, `Skills/`: สเปกเชิงเทคนิคและสำเนาสกิล
- `tools/macros.py`: ซิงก์มาโคร และสร้างตารางพารามิเตอร์ในไฟล์ `.md`

## กฎ: สร้างหรือแก้มาโคร ต้องอัปเดตทั้งไฟล์และคู่มือเสมอ
ทุกครั้งที่สร้างมาโครใหม่ หรือแก้มาโครเดิม (เพิ่ม/ลบ/เปลี่ยนชื่อ control, เปลี่ยนพฤติกรรม, ย้ายหมวด):

1. เก็บไฟล์ `.setting` ล่าสุดไว้ที่ `macros/<หมวด>/<Name>.setting`
   ถ้าผู้ใช้แก้มาโครใน Fusion แล้วเซฟทับในโฟลเดอร์ Macros ให้ดึงกลับเข้า repo ด้วย `python tools/macros.py pull`
2. สร้างหรืออัปเดต `macros/<หมวด>/<Name>.md` ให้ตรงกับมาโครจริง โดยมีหัวข้อ:
   - มาโครทำอะไร และ**ใช้ตอนไหน** (ถ้ามีตัวคล้ายกัน ให้บอกว่าต่างกันยังไง)
   - **การต่อสาย**: input / output
   - **วิธีใช้**: ขั้นตอนตั้งค่า และวิธีคีย์เฟรมแอนิเมชัน
   - การปรับหน้าตา และ**ข้อควรระวัง**
   - ตารางพารามิเตอร์: **ห้ามเขียนเอง** ให้รัน `python tools/macros.py docs`
     สคริปต์จะสร้างตารางระหว่าง marker `PARAMS:BEGIN` / `PARAMS:END` จาก `InstanceInput` ในไฟล์ `.setting`
3. รัน `python tools/macros.py sync` เพื่อคัดลอก `.setting` ไปที่โฟลเดอร์ Macros ของ Fusion
   ผู้ใช้ต้องรีสตาร์ต Resolve มาโครถึงจะขึ้นในรายการ
4. รัน `python tools/macros.py check` ก่อนจบงาน ต้องได้ผลเป็น `ok`
5. ถ้าย้ายหมวดหรือเปลี่ยนชื่อไฟล์ ให้ย้ายทั้ง `.setting` และ `.md` คู่กัน แล้วแก้ path ที่อ้างถึงไฟล์นั้นในสกิลและสคริปต์

คู่มือ `.md` เขียนภาษาไทย ส่วนชื่อ control และชื่อ node ให้ใช้ตามที่แสดงใน Inspector จริง
