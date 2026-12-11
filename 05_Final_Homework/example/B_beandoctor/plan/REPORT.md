# REPORT · beandoctor

**run:** `beandoctor-20261211-070107` · `/workspace/.agent-team/beandoctor-20261211-070107` · โจทย์: สร้างระบบ BeanDoctor ครบชุด (แทร็ก B · ป้ายเครื่อง hw-0b-oz4hsf · nonce oz4hsf2zhnlildgf · SEED 3606914778): เว็บ Next.js พอร์ต 3430 + PostgreSQL Outbox + Dispatcher + โหมดจำลอง nginx/mock-ai-0/1 ใน docker compose, ชุดเทรนและวัด validation ใต้ ai/train/, ชุด Serving vLLM 2 GPU + NGINX ใต้ ai/serving/, ชุดวัดคุณภาพ/loadgen/failover ใต้ ai/bench/ และ Live Dashboard ใต้ dashboard/

## ตารางบล็อก (แผน vs จริง)

| บล็อก | สกิล | บัญชีแผน | บัญชีจริง | นาทีแผน | นาทีจริง | tokens (ไม่รวม cache read) | ครั้ง | สถานะ | ไฟล์ผล |
|---|---|---|---|---|---|---|---|---|---|
| **B01** | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 7.50 | 0.62 | 9,102 | 1 | ok | ✅ docker-compose.yml |
| B02 | 🖼️ image | cyolo1(ทำ) | cyolo1(ทำ) | 7.50 | 0.62 | 27,549 | 1 | ok | ✅ web/public/logo.png |
| **B03** | 🔍 review | yolo2(ทำ), cyolo1(ตรวจ) | yolo2(ทำ), cyolo1(ตรวจ) | 18.12 | 5.80 | 220,935 | 4 | ok | ✅ web/lib/rules.ts |
| B04 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 1.10 | 11,437 | 1 | ok | ✅ mock-ai/server.mjs |
| B05 | 🔍 review | yolo2(ทำ), cyolo1(ตรวจ) | yolo2(ทำ), cyolo1(ตรวจ) | 18.12 | 10.67 | 290,879 | 4 | ok | ✅ web/dispatcher/index.ts |
| **B06** | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ) | 25.00 | 0.72 | 34,251 | 1 | ok | ✅ web/app/api/health/route.ts |
| **B07** | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ) | 25.00 | 0.40 | 30,345 | 1 | ok | ✅ web/app/layout.tsx |
| B08 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 1.30 | 12,733 | 1 | ok | ✅ ai/train/prepare_data.py |
| B09 | 🔍 review | yolo2(ทำ), cyolo1(ตรวจ) | yolo2(ทำ), cyolo1(ตรวจ) | 36.25 | 16.98 | 513,199 | 5 | ok | ✅ ai/train/train_lora.py |
| B10 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 0.68 | 11,183 | 1 | ok | ✅ ai/serving/nginx.conf |
| B11 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 1.90 | 18,056 | 1 | ok | ✅ ai/bench/loadgen.py |
| **B12** | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 4.17 | 45,194 | 1 | ok | ✅ TEST.md |

- tokens รวมของบล็อก **1,224,863** = ผลรวมจาก ledger ของ run (22 การเรียก) **1,224,863** ✅ ตรงกัน
- การเรียกที่ไม่ใช่บล็อก (ตรวจความพร้อม ฯลฯ): 0 ครั้ง · 0 tokens (ไม่นับในตาราง)
- เวลารวม: แผน 94.4 นาที · จริง 48.9 นาที
- บล็อกเสร็จ 12/12

## ภาพ

![Gantt จริง](gantt-actual.png)

![แผน vs จริง](compare.png)

## ความต่างระหว่างแผนกับของจริง

- บัญชีจริงตรงกับแผนทุกบล็อก
- (export ส่งเป็นฝั่ง yolo/cyolo ไม่ผูกบัญชี เพื่อให้ failover ของ agent-team ทำงาน → agent-team เลือกบัญชีในฝั่งเองตามโหลด/โควตา ดู references/run.md)

## ตัวปรับเวลา k (calib.json)

`/workspace/plans/calib.json`: {"cyolo": 0.0965, "image": 0.0822, "review": 0.4614, "yolo": 0.0223}

k = นาทีจริง ÷ นาทีแผน (ก่อนคูณ k) แยกตามสกิล · `plan` ครั้งถัดไปคูณเวลาแต่ละบล็อกด้วย k ของสกิลนั้น
