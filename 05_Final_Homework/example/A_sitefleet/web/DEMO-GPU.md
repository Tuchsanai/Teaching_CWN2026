# DEMO-GPU · simple-web + โมเดลจริงบน GPU 2 ใบ (2 × RTX 5090)

- เว็บ: `next build` + `next start -p 3460` รันในเครื่องนี้ (`AI_MODE=gpu`, `AI_BASE_URL=http://127.0.0.1:18080` ผ่าน SSH tunnel ไปยัง NGINX :8080 → serving c3 8 workers ที่ GPU 0 `8101–8104` · GPU 1 `8201–8204`) · ส่ง `AI_API_KEY` ผ่าน environment เท่านั้น
- `/api/predict` (โหมด gpu): POST `{AI_BASE_URL}/v1/detect` (multipart `file`, `Authorization: Bearer`) → นับกรอบ `raw.boxes` ต่อคลาสที่ `conf ≥ 0.2` (ค่า `conf_threshold` ใน model-card) → ใช้กติกา R1–R4 เดิมคิดสถานะ · อ่าน `X-Upstream` / `X-Request-Id` และจับเวลาไป-กลับ (ms) แล้วแสดงบนการ์ดผล (`data-testid="ai-meta"`) · ถ้าไม่ตั้ง `AI_MODE` จะใช้โหมด mock เดิม (ทดสอบแล้ว: `e2_d1_w1.png` → ALERT)
- ภาพ: dataset `Francesco/excavators-czvg9` split `validation` (row_idx ตามลิงก์ datasets-server) · คัดลอกไว้ที่ `fixtures/gpu/`
- สคริปต์อัด: `scripts/demo-gpu.js` (Playwright chromium, viewport 1280×800, recordVideo → ffmpeg GIF fps 8 กว้าง 1100) · วิดีโอยาวประมาณ 9.2–9.3 วินาที
- ลำดับในเดโม: ล็อกอิน → อัปโหลดภาพ (รอให้เห็นพรีวิว) → รอผลจากโมเดลจริง → ค้างหน้าผล ~4 วินาที · **หมายเหตุ:** หน้าเว็บนี้ส่งภาพไปตรวจทันทีที่เลือกไฟล์ และไม่มีปุ่ม "ตรวจ" แยก จึงไม่มีขั้นตอนกดปุ่มตรวจในเดโม

| # | ภาพ | เฉลยจาก dataset (exc/dump/loader) | ผลจากโมเดล (exc/dump/loader, conf ≥ 0.2) | สถานะ | X-Upstream | เวลา ms | GIF / PNG |
|---|---|---|---|---|---|---|---|
| 1 | `val_09_id53.jpg` (row 9, image_id 53) | 1 / 1 / 0 (T=2 → OK) | 1 / 1 / 0 | **OK** ✅ | `127.0.0.1:8203` (GPU 1 · 8203) | 587 | `evidence/demo-gpu-1.gif` · `.png` |
| 2 | `val_12_id122.jpg` (row 12, image_id 122) | 0 / 2 / 1 (T=3 → WARN) | 0 / 2 / 1 | **WARN** ✅ | `127.0.0.1:8104` (GPU 0 · 8104) | 1059 | `evidence/demo-gpu-2.gif` · `.png` |
| 3 | `val_08_id74.jpg` (row 8, image_id 74) | 0 / 0 / 4 (T=4 → ALERT) | 0 / 0 / 4 | **ALERT** ✅ | `127.0.0.1:8204` (GPU 1 · 8204) | 588 | `evidence/demo-gpu-3.gif` · `.png` |

- โมเดลตรงกับเฉลยทั้ง 3 ภาพ · มีการประมวลผลทั้ง GPU 0 และ GPU 1 (NGINX `least_conn`)
- เวลา ms คือเวลาไป-กลับจากเว็บ → tunnel → NGINX → worker (ส่วนใหญ่เป็นเวลาเครือข่ายข้ามทวีปผ่าน SSH tunnel · `model_ms` บน GPU อยู่ที่ 13–21 ms)
- Request-Id: #1 `0518ac386cd27cfb44c1953ba0bcec73` · #2 `4554279566b750133bde85a59a6242f5` · #3 `a505dab31bfff8c9183c981dcb239f53`
- หยุด `next start` (พอร์ต 3460) แล้วตอนจบ
