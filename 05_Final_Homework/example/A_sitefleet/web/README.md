# simple-web — SiteFleet แบบง่าย (ตัวอย่างวิธีการ)

ล็อกอินปลอม → อัปโหลดภาพ 1 ภาพ → `/api/predict` (mock ตามชื่อไฟล์ `eX_dY_wZ` ตาม spec/A_sitefleet.md หัวข้อ 4 ถ้าจับคู่ไม่ได้ใช้ `e1_d1_w0`)
→ แสดง JSON + สถานะ (`data-testid="status"`) ตาม R1 (T≤2 OK · T=3 WARN · T≥4 ALERT) และมี R2–R4 แบบย่อ

## วิธีเปิด
```bash
docker compose up -d --build     # project sfa, พอร์ต 3450
# เปิด http://localhost:3450  (หรือ http://host.docker.internal:3450)
docker compose down
```

## วิธีรันเทสต์
```bash
npm install
PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright BASE_URL=http://localhost:3450 npx playwright test
# แปลงวิดีโอเป็น GIF: ffmpeg -i test-results/<TC>/video.webm -vf "fps=6,scale=960:-1" evidence/TC-n.gif
```
หมายเหตุ: ในเครื่องนี้ `host.docker.internal:3450` ต่อไม่ติด (connection refused/timeout) แต่ `localhost:3450` ใช้ได้ จึงรันเทสต์กับ `BASE_URL=http://localhost:3450`

## ผล 3 ข้อ (3/3 ผ่าน)
| TC | ขั้นตอน | ผล | หลักฐาน |
|---|---|---|---|
| TC-1 | เปิดหน้าแรก เห็นหัวข้อ Login | ✅ ผ่าน | evidence/TC-1.gif |
| TC-2 | ล็อกอิน → อัปโหลด `e1_d1_w0.png` (640×640) → `OK` | ✅ ผ่าน | evidence/TC-2.gif |
| TC-3 | ล็อกอิน → อัปโหลด `e2_d1_w1.png` (640×640) → `ALERT` | ✅ ผ่าน | evidence/TC-3.gif |

รวมทั้งหมด: evidence/demo.gif
