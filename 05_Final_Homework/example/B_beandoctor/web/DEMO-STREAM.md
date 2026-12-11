# DEMO-STREAM — BeanDoctor ตอบแบบ streaming จากโมเดลจริงบน GPU

- เว็บ: `next build` + `next start -p 3461` ในเครื่องนี้ · `AI_MODE=gpu` · `AI_BASE_URL=http://127.0.0.1:18081` (SSH tunnel → NGINX → vLLM) · `AI_API_KEY` ส่งผ่าน environment เท่านั้น
- Route ใหม่ `app/api/predict-stream/route.js`: เรียก `/v1/chat/completions` ด้วย `stream: true`, `stream_options.include_usage`, `logprobs: true, top_logprobs: 1`, `temperature: 0`, `max_tokens: 256` แล้วส่งต่อให้เบราว์เซอร์เป็น SSE (`event: meta` → `event: token` ทีละ token ตาม `logprobs.content` → `event: done` พร้อม raw + meta) **ไม่มีการหน่วงหรือแต่งจังหวะทั้งฝั่งเซิร์ฟเวอร์และหน้าเว็บ** หน้าเว็บเอา token ไปต่อท้ายตอนที่ chunk มาถึงเท่านั้น
- หน้าเว็บ (โหมด GPU): อัปโหลด → กด `predict` → กล่อง `stream-box` "BeanDoctor กำลังวิเคราะห์…" แสดง advice_th ที่แกะออกมาระหว่างทาง (`stream-advice` ตัวใหญ่) + JSON ดิบที่ไหลมา (`stream-raw`) พร้อมเคอร์เซอร์กระพริบ → จบ stream แสดงการ์ดผลเดิม (label, conf_pct, สถานะ R1–R4, X-Upstream) และเพิ่ม `TTFT ms · tok/s · tokens` ในแถบ `upstream` · data-testid เดิมยังอยู่ครบ (เพิ่ม `stream-box`, `stream-raw`, `stream-advice`, `stream-count`, `ttft`, `tps`) · โหมด mock ยังใช้ `/api/predict` เหมือนเดิม
- นิยาม: **TTFT** = ms ตั้งแต่ route ส่งคำขอถึง NGINX จนได้ token แรกที่มีข้อความ (รวม tunnel และการประมวลผลภาพ) · **tokens/s** = (จำนวน token − 1) / (เวลา token สุดท้าย − token แรก) วัดที่ฝั่ง route · **จำนวน token** = `usage.completion_tokens` (รวม token จบ 1 ตัว ส่วนตัวนับในกล่องนับเฉพาะ token ที่มีข้อความ จึงน้อยกว่า 1)
- ภาพ: 3 ภาพเดิมจาก `AI-Lab-Makerere/beans` split validation (แถว 0, 44, 89) · อัดด้วย `scripts/demo-stream.mjs` (Playwright recordVideo 1100×760 → ffmpeg GIF fps 10 กว้าง 1000)

| ภาพ | เฉลย | label (conf) | TTFT ms | tokens/s | จำนวน token | advice_th (จากโมเดล) | หลักฐาน |
|---|---|---|---|---|---|---|---|
| `val000_angular_leaf_spot.jpg` | angular_leaf_spot | angular_leaf_spot (99%) ✅ ALERT | 1464 | 145.2 | 37 | บันทึกตำแหน่งต้นที่มีจุดบนใบเพื่อติดตามการกระจาย | `evidence/demo-stream-1.gif` · `-1-mid.png` · `-1.png` |
| `val044_bean_rust.jpg` | bean_rust | bean_rust (98%) ✅ ALERT | 1560 | 140.2 | 38 | จัดระยะต้นให้ลมผ่านเพื่อลดความชื้นในทรงพุ่ม | `evidence/demo-stream-2.gif` · `-2-mid.png` · `-2.png` |
| `val089_healthy.jpg` | healthy | healthy (99%) ✅ OK | 1474 | 243.9 | 31 | ตรวจความชื้นของดินก่อนรดน้ำที่โคนต้น | `evidence/demo-stream-3.gif` · `-3-mid.png` · `-3.png` |

ตรงเฉลย 3/3 · X-Upstream `127.0.0.1:8001` (GPU 0) ทั้ง 3 ครั้ง · request id: `68fdc721…`, `d7b8f763…`, `77bfbf90…` (ค่าเต็มและจังหวะ DOM อยู่ใน `evidence/demo-stream-results.json`)

## Prompt
ใช้ prompt **เดิม** (ตาม `hw/results/train/prompt.md`):
- system: `คุณคือผู้เชี่ยวชาญวินิจฉัยโรคใบถั่วของสหกรณ์ ตอบเป็น JSON 1 ก้อนเท่านั้น ห้ามมีข้อความอื่น รูปแบบ: {"label":"angular_leaf_spot|bean_rust|healthy","advice_th":"คำแนะนำสั้นภาษาไทย 20-200 ตัวอักษร"}`
- user: `วินิจฉัยภาพใบถั่วนี้และตอบเป็น JSON ที่มีคีย์ label และ advice_th เท่านั้น`

ลองขอ advice_th ยาวขึ้นแล้ว (ทดสอบกับภาพ bean_rust ผ่าน tunnel ก่อนลงมือ) แต่โมเดล LoRA ไม่ทำตาม ยังตอบประโยคเดียวยาวพอ ๆ กับเดิม จึงไม่ได้ใช้:
1. user เพิ่ม `โดย advice_th ให้เขียนคำแนะนำการดูแลแปลงอย่างละเอียด 3 ประโยค (ประมาณ 150-200 ตัวอักษร) อธิบายอาการที่เห็น วิธีจัดการ และการป้องกัน` → `ตรวจต้นรอบข้างว่ามีตุ่มสนิมเพิ่มขึ้นหรือไม่`
2. system เปลี่ยนคำอธิบายเป็น `คำแนะนำภาษาไทยละเอียด 2-3 ประโยค 120-200 ตัวอักษร: อาการที่พบ วิธีจัดการ และการป้องกัน` + user `…โดย advice_th ต้องยาว 2-3 ประโยค` → ได้คำตอบเดิม

## ข้อจำกัดที่ควรรู้ (ตัวอักษรวิ่งเห็นได้สั้นมาก)
- โมเดลเขียน 31–38 token ในเวลาประมาณ 120–260 ms ขณะที่ TTFT ราว 1.5 วินาที ในคลิปจึงเห็นกล่อง "กำลังวิเคราะห์…" กับเคอร์เซอร์รอ token แรกนานกว่า และข้อความวิ่งแค่ 2–4 จังหวะ (เช่น bean_rust: DOM อัปเดตที่ +0, +141, +141, +266 ms ได้ 55→59→76→79 ตัวอักษร) ที่ fps 10 เห็นเป็น 2–3 เฟรมเท่านั้น
- token มาเป็นก้อน (chunk หนึ่งมีหลาย token) เพราะ vLLM/NGINX/SSH tunnel รวม chunk กัน ค่า tokens/s จึงวัดจากระยะ token แรกถึงสุดท้ายที่ฝั่งเว็บ ไม่ใช่ความเร็ว decode แท้บน GPU
- ไม่ได้หน่วงให้ช้าลงเพื่อให้ดูสวย ตามข้อกำหนดที่ห้ามจำลองการพิมพ์ ภาพ `demo-stream-N-mid.png` ถ่ายทันทีที่ token แรกขึ้นจอ (รอเฟรมด้วย `requestAnimationFrame`) ทั้ง 3 ภาพถ่ายได้ก่อนจบ stream (ได้ 46/55/50 ตัวอักษรของ JSON ส่วนตัวนับในภาพ bean_rust แสดง 22 token)
- คลิป GIF ยาว 9.7 / 9.7 / 9.3 วินาที (ต่ำกว่าเป้า 10–12 วินาทีเล็กน้อย)
- ไม่ได้รันชุดทดสอบ TC-01..TC-10 (โหมด mock) ซ้ำหลังแก้ แต่เส้นทาง mock ไม่ถูกแตะ (`runPredict` จะเปลี่ยนไปใช้ stream เฉพาะ `mode === 'gpu'`)
- หยุด `next start` พอร์ต 3461 แล้วหลังอัดเสร็จ
