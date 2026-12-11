# REPORT · sitefleet

**run:** `sitefleet-20261211-065740` · `/workspace/.agent-team/sitefleet-20261211-065740` · โจทย์: สร้างระบบ SiteFleet (แทร็ก A · ป้ายเครื่อง hw-0a-k2rnzj) ครบทั้งเว็บ Next.js + PostgreSQL Outbox + Dispatcher + โหมดจำลอง NGINX/mock-ai พอร์ต 3430 และชุด AI เทรน YOLO11s (หยุดอัตโนมัติ 20 นาที), GPU Serving FastAPI Micro-batching (8101-8104 / 8201-8204) + NGINX c1/c2/c3, Benchmark (eval/loadgen/failover) และ Live Training Dashboard

## ตารางบล็อก (แผน vs จริง)

| บล็อก | สกิล | บัญชีแผน | บัญชีจริง | นาทีแผน | นาทีจริง | tokens (ไม่รวม cache read) | ครั้ง | สถานะ | ไฟล์ผล |
|---|---|---|---|---|---|---|---|---|---|
| **B01** | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 7.50 | 0.73 | 13,906 | 1 | ok | ✅ docker-compose.yml |
| B02 | 🖼️ image | cyolo1(ทำ) | cyolo1(ทำ) | 7.50 | 0.77 | 15,770 | 1 | ok | ✅ web/public/logo.png |
| **B03** | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 1.40 | 22,628 | 1 | ok | ✅ web/db/schema.sql |
| B04 | 🔍 review | yolo2(ทำ), cyolo1(ตรวจ) | yolo2(ทำ), cyolo1(ตรวจ) | 18.12 | 11.42 | 319,360 | 4 | ok | ✅ web/lib/rules.ts |
| B05 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 7.50 | 0.80 | 14,610 | 1 | ok | ✅ nginx/nginx.conf |
| B06 | 🔍 review | yolo2(ทำ), cyolo1(ตรวจ) | yolo2(ทำ), cyolo1(ตรวจ) | 36.25 | 10.92 | 268,342 | 4 | ok | ✅ web/dispatcher/index.ts |
| **B07** | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ) | 25.00 | 2.70 | 98,624 | 1 | ok | ✅ web/app/api/submit/route.ts |
| **B08** | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ) | 25.00 | 4.52 | 107,197 | 1 | ok | ✅ web/app/results/page.tsx |
| B09 | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ) | 25.00 | 7.20 | 124,754 | 1 | ok | ✅ ai/train/train.py |
| B10 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 1.67 | 27,740 | 1 | ok | ✅ ai/serving/cluster.sh |
| B11 | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ) | 12.50 | 3.52 | 87,390 | 1 | ok | ✅ ai/bench/loadgen.py |
| **B12** | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 18.75 | 4.85 | 53,470 | 1 | ok | ✅ TEST.md |

- tokens รวมของบล็อก **1,153,791** = ผลรวมจาก ledger ของ run (18 การเรียก) **1,153,791** ✅ ตรงกัน
- การเรียกที่ไม่ใช่บล็อก (ตรวจความพร้อม ฯลฯ): 0 ครั้ง · 0 tokens (ไม่นับในตาราง)
- เวลารวม: แผน 95.0 นาที · จริง 37.5 นาที
- บล็อกเสร็จ 12/12

## ภาพ

![Gantt จริง](gantt-actual.png)

![แผน vs จริง](compare.png)

## ความต่างระหว่างแผนกับของจริง

- บัญชีจริงตรงกับแผนทุกบล็อก
- (export ส่งเป็นฝั่ง yolo/cyolo ไม่ผูกบัญชี เพื่อให้ failover ของ agent-team ทำงาน → agent-team เลือกบัญชีในฝั่งเองตามโหลด/โควตา ดู references/run.md)

## ตัวปรับเวลา k (calib.json)

`/workspace/plans/calib.json`: {"cyolo": 0.1326, "image": 0.1022, "review": 0.4107, "yolo": 0.2049}

k = นาทีจริง ÷ นาทีแผน (ก่อนคูณ k) แยกตามสกิล · `plan` ครั้งถัดไปคูณเวลาแต่ละบล็อกด้วย k ของสกิลนั้น
