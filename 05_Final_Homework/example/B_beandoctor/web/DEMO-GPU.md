# DEMO-GPU — BeanDoctor ใช้โมเดลจริงบน GPU (AI_MODE=gpu)

- เว็บ: `next build` + `next start -p 3461` ในเครื่องนี้ · `AI_MODE=gpu` · `AI_BASE_URL=http://127.0.0.1:18081` (SSH tunnel → NGINX `:8080` บนเครื่อง Vast `65190863`) · `AI_API_KEY` ส่งผ่าน environment เท่านั้น
- โมเดล: `beandoctor-vlm` (LoRA บน Qwen3-VL-2B-Instruct) · OpenAI chat completions · ภาพเป็น base64 · `temperature=0` · `max_tokens=128` · `logprobs=true, top_logprobs=1` · prompt ตาม `hw/results/train/prompt.md`
- `conf_pct` = floor(100·exp(Σ logprob ของ token ที่ครอบค่า `label`)) · `advice_th` เป็นข้อความที่โมเดลเขียนเอง
- ภาพ: `AI-Lab-Makerere/beans` split `validation` จาก datasets-server `/rows` (revision `27aa014c…`) แถว 0–39 เป็น angular_leaf_spot ทั้งหมด จึงใช้ endpoint เดียวกันที่ offset 44 และ 89 เพื่อให้ได้ bean_rust และ healthy
- อัดด้วย `scripts/demo-gpu.mjs` (Playwright recordVideo 1100×700 → ffmpeg GIF fps 8 กว้าง 1100) แต่ละคลิปยาวประมาณ 9.3 วินาที: ล็อกอิน → อัปโหลด (เห็นพรีวิว) → กด "ตรวจภาพด้วยโมเดล AI (GPU)" → รอผลจริง → ค้างหน้าผล 3 วินาที

| # | ภาพ | เฉลยจาก dataset | ผลจากโมเดล (conf) | สถานะ | X-Upstream | เวลา ms | advice_th (จากโมเดล) | หลักฐาน |
|---|---|---|---|---|---|---|---|---|
| 1 | validation row 0 (`angular_leaf_spot_val.0.jpg`) | angular_leaf_spot | angular_leaf_spot (99%) ✅ | ALERT | 127.0.0.1:8001 (GPU 0) | 534 | บันทึกตำแหน่งต้นที่มีจุดบนใบเพื่อติดตามการกระจาย | `evidence/demo-gpu-1.gif` · `.png` |
| 2 | validation row 44 (`bean_rust_val.0.jpg`) | bean_rust | bean_rust (98%) ✅ | ALERT | 127.0.0.1:8001 (GPU 0) | 569 | จัดระยะต้นให้ลมผ่านเพื่อลดความชื้นในทรงพุ่ม | `evidence/demo-gpu-2.gif` · `.png` |
| 3 | validation row 89 (`healthy_val.0.jpg`) | healthy | healthy (99%) ✅ | OK | 127.0.0.1:8001 (GPU 0) | 600 | ตรวจความชื้นของดินก่อนรดน้ำที่โคนต้น | `evidence/demo-gpu-3.gif` · `.png` |

ตรงเฉลย 3/3 · X-Request-Id: `b18da8a9…`, `43cb969d…`, `a032f3e6…` (ค่าเต็มอยู่ใน `evidence/demo-gpu-results.json`)

## หมายเหตุ
- ระหว่างอัด เครื่อง GPU อยู่ในเฟส `load` ซึ่งงาน benchmark อีกตัวรีสตาร์ต vLLM และตั้ง NGINX ให้ชี้ไปที่ `127.0.0.1:8001` (GPU 0) อย่างเดียว ทั้ง 3 คำขอจึงไปที่ GPU 0 ไม่ได้กระจายไป GPU 1 ผมไม่ได้แก้ config ของงานนั้น และคำขอเดโม 3 ครั้ง (รวมคำขอทดสอบอีกไม่กี่ครั้ง) เข้าไปปนใน log ของ NGINX ช่วงนั้นด้วย
- เวลา ms คือเวลาที่ฝั่งเซิร์ฟเวอร์เว็บรอ NGINX ตอบ ซึ่งรวมเวลาวิ่งผ่าน SSH tunnel แล้ว
- หลังอัดเสร็จ ได้ย้ายตัวเช็คโหมดจาก `GET /api/predict` ไปเป็น `GET /api/mode` เพื่อให้ TC-09 (นับจำนวนคำขอไปที่ `/api/predict`) ผ่าน หน้าจอที่แสดงไม่เปลี่ยน ส่วนโหมด mock ผ่าน TC-01..TC-10 ครบ 10/10
