# simple-web (BeanDoctor ตัวอย่างแบบง่าย)

ล็อกอินปลอม → อัปโหลดภาพ 1 ภาพ → `/api/predict` (AI จำลองตามชื่อไฟล์ ตาม spec หัวข้อ 4) → แสดง JSON + สถานะ R1–R4 (`data-testid="status"`)

## วิธีเปิด
```bash
docker compose up -d --build     # project bdb, พอร์ต 3451
# เปิด http://localhost:3451
docker compose down
```
หมายเหตุ: จากเครื่อง dev นี้ `http://host.docker.internal:3451` เชื่อมต่อไม่ได้ (IPv6 ใช้ไม่ได้และ IPv4 ปฏิเสธการเชื่อมต่อ) จึงทดสอบผ่าน `http://localhost:3451` แทน ซึ่งชี้ไปที่ container ตัวเดียวกัน

## วิธีรันเทสต์
```bash
npm install && npx playwright install chromium
BASE_URL=http://localhost:3451 npx playwright test
# แปลงวิดีโอ: ffmpeg -i test-results/<test>/video.webm -vf "fps=6,scale=960:-1" evidence/TC-n.gif
```

## ผล (3/3 ผ่าน)
| TC | สิ่งที่ทดสอบ | ผล | หลักฐาน |
|---|---|---|---|
| TC-1 | เปิดหน้าแรก เห็นปุ่มล็อกอิน | ✅ ผ่าน | evidence/TC-1.gif |
| TC-2 | ล็อกอิน + อัปโหลด `ok90.png` (500×500) → `OK` | ✅ ผ่าน | evidence/TC-2.gif |
| TC-3 | อัปโหลด `rust85.png` (500×500) → `ALERT` | ✅ ผ่าน | evidence/TC-3.gif |

รวมทุกข้อ: evidence/demo.gif
