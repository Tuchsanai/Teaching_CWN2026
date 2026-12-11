# TEST-REPORT — SiteFleet simple-web (10 Test Case)

- ระบบ: `docker compose` project **sfa** พอร์ต **3450** (Next.js 15.5.4 · AI_MODE=mock)
- คำสั่ง: `python3 scripts/make-fixtures.py` → `docker compose up -d --build` → `BASE_URL=http://localhost:3450 npx playwright test e2e/moretc.spec.js`
- ผลรวม: **10/10 ผ่าน** (Playwright 10 passed, 19.7 s) · วันที่ 2026-12-11
- ภาพทดสอบสร้างด้วยสคริปต์ `scripts/make-fixtures.py` ตั้งชื่อตามรูปแบบ mock `^e(\d+)_d(\d+)_w(\d+)` (640×640 ยกเว้น TC-09 = 640×319, TC-10 ใช้ `notes.txt` และ JPG 12.8 MB)

| รหัส | ทดสอบ | ผลที่คาด | ผลจริง | ผ่าน/ไม่ผ่าน | ไฟล์ GIF |
|---|---|---|---|---|---|
| TC-01 | เปิดหน้า login เห็นโลโก้และภาพ hero | แสดงหน้า login | เห็น `logo`, `hero` (โหลดภาพสำเร็จ naturalWidth > 0) และปุ่ม login | ✅ ผ่าน | [TC-01.gif](evidence/TC-01.gif) |
| TC-02 | ล็อกอินแล้วเข้าหน้าหลัก | เห็นกล่องอัปโหลด | เข้าหน้าหลัก เห็นกล่องอัปโหลด (`file`) ช่อง username หายไป | ✅ ผ่าน | [TC-02.gif](evidence/TC-02.gif) |
| TC-03 | e1_d1_w0.jpg (640×640) | OK (R1 T=2) | `OK` | ✅ ผ่าน | [TC-03.gif](evidence/TC-03.gif) |
| TC-04 | e1_d1_w1.jpg | WARN (R1 T=3) | `WARN` | ✅ ผ่าน | [TC-04.gif](evidence/TC-04.gif) |
| TC-05 | e2_d1_w1.jpg | ALERT (R1 T=4) | `ALERT` | ✅ ผ่าน | [TC-05.gif](evidence/TC-05.gif) |
| TC-06 | e0_d1_w0.jpg | WARN (R2) | `WARN` | ✅ ผ่าน | [TC-06.gif](evidence/TC-06.gif) |
| TC-07 | e0_d2_w0.jpg | ALERT (R2) | `ALERT` | ✅ ผ่าน | [TC-07.gif](evidence/TC-07.gif) |
| TC-08 | e0_d0_w0.jpg | WARN (R3 ไซต์ว่าง) | `WARN` | ✅ ผ่าน | [TC-08.gif](evidence/TC-08.gif) |
| TC-09 | e1_d1_w0.jpg ขนาด 640×319 | INVALID (R4) | `INVALID` (API ตอบ width 640 height 319 status INVALID) | ✅ ผ่าน | [TC-09.gif](evidence/TC-09.gif) |
| TC-10 | ไฟล์ .txt และไฟล์ JPG > 5 MB | ปฏิเสธ แสดง error (G2) | ทั้ง 2 ไฟล์แสดง `data-testid="error"` ไม่มีผลสถานะ · API ตอบ 415 กับ .txt | ✅ ผ่าน | [TC-10.gif](evidence/TC-10.gif) |

**demo.gif** ([evidence/demo.gif](evidence/demo.gif)) รวม 6 ข้อสำคัญ: TC-01 → TC-03 (OK) → TC-05 (ALERT) → TC-07 (R2) → TC-09 (R4) → TC-10 (G2)

GIF ทุกไฟล์: fps 6 · กว้าง 1100 px · แปลงจากวิดีโอ Playwright (1280×800) ด้วย ffmpeg

## สิ่งที่แก้ในโค้ด
- `app/api/predict/route.js` — ตรวจ G2 (นามสกุล JPG/PNG + magic bytes, ≤ 5 MB → 415/413), อ่านขนาดภาพจริงจาก header PNG/JPEG, คิดสถานะ R1–R4 + G7 คืนใน `status`
- `app/page.js` — ตรวจ G2 ก่อนส่ง แสดง `data-testid="error"`, ใช้ขนาดภาพจริงจาก API สำหรับ R4, เพิ่ม `data-testid="logo"` / `"hero"`
- `playwright.config.js` — baseURL ตั้งต้นเป็น `http://localhost:3450` (เครื่องนี้ `host.docker.internal` resolve เป็น IPv6 อย่างเดียวและต่อไม่ได้)
