# TEST-REPORT — simple-web (BeanDoctor)

รันวันที่ 2026-12-11 · `docker compose` project `bdb` พอร์ต 3451 · Playwright 1.56.1 (`e2e/tc.spec.js`) · ผลรวม **10/10 ผ่าน**
ภาพทดสอบสร้างด้วย `python3 scripts/make-fixtures.py` → `e2e/fixtures/` (500×500 เว้นแต่ TC-08 = 99×500, TC-10 = notes.txt + ok90_big.jpg 10.9 MB)
GIF: fps 6 กว้าง 1100 · `evidence/demo.gif` รวม TC-01, 02, 03, 05, 08, 10

| รหัส | ทดสอบ | ผลที่คาด | ผลจริง | ผ่าน/ไม่ผ่าน | ไฟล์ GIF |
|---|---|---|---|---|---|
| TC-01 | เปิดหน้า login เห็นโลโก้และภาพ hero | แสดงหน้า login | เห็น logo, hero (naturalWidth > 0) และปุ่ม login | ผ่าน | [TC-01.gif](evidence/TC-01.gif) |
| TC-02 | ล็อกอินแล้วเข้าหน้าหลัก | เห็นกล่องอัปโหลด | เห็นกล่อง "ลากและวางภาพใบถั่วที่นี่" + input file | ผ่าน | [TC-02.gif](evidence/TC-02.gif) |
| TC-03 | rust85.jpg (500×500) | ALERT (R1 โรค conf ≥ 80) | ALERT | ผ่าน | [TC-03.gif](evidence/TC-03.gif) |
| TC-04 | als60.jpg | WARN (R1 โรค conf < 80) | WARN | ผ่าน | [TC-04.gif](evidence/TC-04.gif) |
| TC-05 | ok90.jpg | OK | OK | ผ่าน | [TC-05.gif](evidence/TC-05.gif) |
| TC-06 | ok50.jpg | WARN (R2 healthy conf < 60) | WARN | ผ่าน | [TC-06.gif](evidence/TC-06.gif) |
| TC-07 | ok90_len10.jpg | อย่างน้อย WARN (R3) | WARN (advice_len = 10) | ผ่าน | [TC-07.gif](evidence/TC-07.gif) |
| TC-08 | ok90.jpg ขนาด 99×500 | INVALID (R4) | INVALID (S = 99 วัดจากภาพจริง) | ผ่าน | [TC-08.gif](evidence/TC-08.gif) |
| TC-09 | badjson.jpg | ERROR (JSON แปลงไม่ได้) | ERROR (เรียก /api/predict 3 ครั้งตาม G5) | ผ่าน | [TC-09.gif](evidence/TC-09.gif) |
| TC-10 | ไฟล์ .txt และไฟล์ JPG > 5 MB | ปฏิเสธ แสดง error (G2) | data-testid="error" แสดง "ไม่ใช่ภาพ JPG/PNG" และ "10.9 MB เกิน 5 MB" ไม่มีผลสถานะ | ผ่าน | [TC-10.gif](evidence/TC-10.gif) |

## สิ่งที่แก้ในเว็บ
- `app/api/predict/route.js`: mock ครบหัวข้อ 4 (poison, fail2 ครั้งที่ 1–2 → 500, badjson, badlabel, regex `als|rust|ok`, `_len<N>`, ค่าตั้งต้น ok90, logprobs token แรก `ln((conf+0.5)/100)` ที่เหลือ 0.0) + ตรวจ G2 ฝั่งเซิร์ฟเวอร์ (415 ไม่ใช่ JPG/PNG, 413 เกิน 5 MB)
- `app/page.js`: ตรวจ G2 ก่อนส่ง แสดง `data-testid="error"`; สถานะ R1–R4 + G7 (`INVALID > ALERT > WARN > OK`) โดย S = ด้านสั้นของภาพจริง; เพิ่ม `data-testid` `logo`/`hero` ในหน้า login

## วิธีรันซ้ำ
```
docker compose up -d --build
python3 scripts/make-fixtures.py
npx playwright test
docker compose down
```
