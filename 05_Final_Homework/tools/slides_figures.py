#!/usr/bin/env python3
"""ภาพใหม่ของสไลด์การบ้านปลายภาค (ภาพทั้งหมดอยู่ที่ image/slides/)

FIGS   = ภาพอธิบาย 1 ภาพต่อ 1 สไลด์ "ภาพ + ขั้นตอน"
  img    ชื่อไฟล์ใน image/slides/ (ไม่ใส่นามสกุล)
  title  หัวข้อของสไลด์ และข้อความบนป้ายชื่อของภาพ
  labels ข้อความสั้นบนภาพ
  scene  คำบรรยายภาพ (อังกฤษ)
  steps  ขั้นตอนข้างภาพ เรียบเรียงจาก README.md และไฟล์โจทย์เท่านั้น
PHOTOS = ภาพถ่ายสมจริงของหน้าคั่น (ไม่มีตัวอักษร · ฝั่งซ้ายมืดไว้วางหัวข้อ)

  python tools/slides_figures.py <โฟลเดอร์ใน container เช่น /workspace/hw_slides/gen> <ไฟล์ jobs.json บน host>
      เขียนรายการงานสร้างภาพสำหรับ gyolo.py batch (สร้างภาพผ่าน container multi-account)
"""
import json, os, sys

FIGS = [
    {"img": "n27-assign", "title": "1 คนส่ง 2 ข้อ: แทร็ก A 1 ข้อ + แทร็ก B 1 ข้อ ที่ผู้สอนสุ่มให้",
     "labels": ["แทร็ก A", "ข้อ 1 · 7 · 9 · 10", "แทร็ก B", "ข้อ 2 · 3 · 4 · 5 · 6 · 8", "สุ่ม",
                "Public repository ข้อ A", "Public repository ข้อ B", "ส่งพร้อมกัน"],
     "scene": "One person seen from behind stands in the middle. On the left a blue box holds 4 face-down cards; on the right an orange "
              "box holds 6 face-down cards; a dice icon with the label for random sits above each box. One blue card and one orange "
              "card fly from the boxes to the person. Below the person are two GitHub-style public repository cards (one blue, one "
              "orange), each drawn as a code repository window with a branch icon, a small globe icon and an open (unlocked) badge "
              "to show it is public, no padlock. Both repository cards move together into one green submission tray. "
              "Exactly 4 blue cards and 6 orange cards in the boxes.",
     "steps": ["ผู้สอนสุ่มให้คนละ 1 ข้อ: **แทร็ก A** 1 ข้อ · **แทร็ก B** 1 ข้อ",
               "ทำทั้ง 2 ข้อ **ครบทุกขั้นตอน** ตามเอกสาร",
               "ตรวจแยกกัน ข้อละเต็ม 100 · **คะแนน = (แทร็ก A + แทร็ก B) ÷ 2** เต็ม 100"]},
    {"img": "n01-goals", "title": "การบ้านนี้มี 4 เป้าหมาย",
     "labels": ["1 เทรนโมเดล", "2 เปิดบริการบน 2 GPU", "3 สร้างเว็บและทดสอบ", "4 เก็บหลักฐานบน GitHub"],
     "scene": "Four large panels left to right connected by arrows: (1) a GPU card with a loss curve going down on a small screen; "
              "(2) one server box with an NGINX switch splitting arrows into two GPU cards; (3) a browser window being tested by a small "
              "robot holding a checklist; (4) a GitHub-style repository folder full of log files and a video file, with a magnifying glass.",
     "steps": ["**เทรนโมเดล**: Fine-tune โมเดลสำเร็จรูปบน GPU ที่เช่า แล้ววัดว่าดีกว่าก่อนเทรนเท่าไรบนชุดวัดผลลับ",
               "**เปิดบริการ** แบบ Data Parallelism บน 1 เครื่อง × 2 GPU หลัง NGINX `least_conn` + Failover แล้ววัดความจุ",
               "**สร้างเว็บ** ด้วยทีม AI หลายบัญชี และ **ทดสอบ** ด้วย Playwright",
               "**เก็บหลักฐาน** บน GitHub ให้ผู้ตรวจยืนยันทุกข้อได้โดยไม่รันโมเดล · ทำครบทั้ง 4 ข้อนี้กับทั้งข้อแทร็ก A และข้อแทร็ก B"]},
    {"img": "n02-flow", "title": "ทุกโจทย์มีโครงเดียวกัน 5 ขั้น",
     "labels": ["1 ส่งรายการเป็นชุด", "2 โมเดลประมวลผลบน GPU", "3 แปลงผลเป็นสถานะ", "4 ผู้ตรวจทานแก้ผล", "5 รายงานรายวัน",
                "OK", "WARN", "ALERT", "INVALID"],
     "scene": "A left-to-right pipeline of five numbered stations: a person uploading a stack of photos and text cards; a GPU card "
              "processing them; a sorting machine dropping each item into four colored trays labelled OK (green), WARN (yellow), "
              "ALERT (red), INVALID (gray); a reviewer with a pen correcting one item; a daily report sheet with two unit rows.",
     "steps": ["ผู้ส่งงานส่งรายการเข้าเว็บเป็น **ชุด** (ภาพหรือข้อความ)",
               "โมเดลที่พนักงาน **เทรนเอง** ประมวลผลทีละรายการบน GPU ที่เช่า",
               "เว็บแปลงผลของโมเดลเป็น `OK` · `WARN` · `ALERT` · `INVALID` ตามกติกา R1–R4 ของโจทย์",
               "ผู้ตรวจทานดูรายการที่ต้องจัดการก่อน และ **แก้ผล** ที่โมเดลตอบผิดได้",
               "เว็บสรุปเป็น **รายงานรายวัน** ของแต่ละหน่วยงาน"]},
    {"img": "n03-tracks", "title": "ทั้ง 2 แทร็กใช้ Data Parallelism บน 2 GPU",
     "labels": ["แทร็ก A · YOLO11s", "แทร็ก B · Qwen3 + LoRA", "NGINX least_conn", "GPU 0", "GPU 1",
                "FastAPI :8101–8104", "FastAPI :8201–8204", "vLLM :8001", "vLLM :8002",
                "GPU ละ 4 process = 4 โมเดลเต็ม", "GPU ละ 1 replica = 1 โมเดลเต็ม",
                "Data Parallelism: ทุก process / replica มีโมเดลเต็ม · ไม่แบ่งโมเดลข้าม GPU"],
     "scene": "Two side-by-side halves divided by a vertical dashed line, same layout in both halves. Each half: on the left a gate box "
              "labelled NGINX least_conn with two arrows going right to two stacked GPU cards labelled GPU 0 (top) and GPU 1 (bottom). "
              "LEFT half (blue, track A): inside EACH GPU card sit 4 small identical service boxes in a row, every box holding its own "
              "complete small camera-eye robot (a full YOLO model copy); the top card is labelled FastAPI :8101–8104 and the bottom "
              "card FastAPI :8201–8204. RIGHT half (orange, track B): inside EACH GPU card sits ONE big complete friendly robot "
              "(the whole language model, not split), the top card labelled vLLM :8001 and the bottom card vLLM :8002. "
              "The two GPU cards are NOT connected to each other (no sync arrow between GPUs). Under the left column a small caption with the 4-process label; under the right column a small caption with the 1-replica label. A wide green banner along the bottom "
              "spanning both halves says the Data Parallelism label. Style like a cute classroom diagram with robots inside GPU cards.",
     "steps": ["**แทร็ก A** (ข้อ 1 · 7 · 9 · 10): Fine-tune `yolo11s.pt` · เปิดบริการด้วย FastAPI + Micro-batching 1–4 process ต่อ GPU (LAB 6)",
               "**แทร็ก B** (ข้อ 2 · 3 · 4 · 5 · 6 · 8): Qwen3-VL-2B / Qwen3-4B + LoRA · เปิดบริการด้วย vLLM 1 replica ต่อ GPU + Continuous Batching (LAB 7)",
               "**Data Parallelism**: ทุก process (แทร็ก A) และทุก replica (แทร็ก B) โหลดโมเดลเต็มของตัวเอง ไม่แบ่งโมเดลข้าม GPU · GPU 0 และ GPU 1 ตอบคำขอแยกกัน",
               "NGINX `least_conn` ส่งคำขอใหม่ไป GPU ที่งานค้างน้อยกว่า · GPU ใบหนึ่งหยุด อีกใบรับงานต่อ (Failover)"]},
    {"img": "n04-path", "title": "เส้นทางของงาน 1 ชุด",
     "labels": ["1 ส่งชุด", "2 บันทึก QUEUED", "3 Dispatcher หยิบงาน", "4 HTTP + API key", "5 ผล + X-Upstream",
                "6 บันทึกผล", "7 หน้า /results", "เว็บคิดสถานะ R1–R4", "เครื่องเรา", "เครื่องที่เช่า", "GPU 0", "GPU 1", "least_conn"],
     "scene": "Two zones side by side. Left zone 'เครื่องเรา' contains, from top to bottom: a browser window, a web server box, a "
              "PostgreSQL database cylinder holding a queue of item cards, and a dispatcher robot arm. Right zone 'เครื่องที่เช่า' contains an "
              "NGINX switch box connected to two GPU cards. Draw exactly these arrows, each carrying its numbered label: "
              "(1) browser -> web server; (2) web server -> database; (3) database -> dispatcher; (4) dispatcher -> NGINX (crossing into the right zone); "
              "(5) NGINX -> dispatcher (a return arrow coming back from the right zone into the dispatcher); (6) dispatcher -> database "
              "(saving the result); (7) web server -> browser. A short note 'เว็บคิดสถานะ R1–R4' sits next to the web server box. "
              "Inside the right zone, NGINX is vertically centered with two arrows labelled 'least_conn' going to two GPU cards labelled "
              "'GPU 0' and 'GPU 1'. Every arrow has an arrowhead and starts and ends exactly on the boxes named here; no other arrows.",
     "steps": ["เว็บตรวจ G1–G3 และ G6 แล้วบันทึก 1 แถวต่อ 1 รายการ สถานะ `QUEUED` (ผิดกติกา = ปฏิเสธทั้งชุด)",
               "Dispatcher หยิบรายการถัดไปตาม G4 ด้วย `FOR UPDATE SKIP LOCKED` แล้วส่ง HTTP 1 คำขอต่อ 1 รายการพร้อม API key",
               "NGINX เลือก upstream ด้วย `least_conn` แล้วส่งผลกลับพร้อม header `X-Upstream` และ `X-Request-Id`",
               "Dispatcher บันทึกผล · เว็บคิดสถานะตาม R1–R4 และ G7 · หน้า `/results` อ่านจากฐานข้อมูล"]},
    {"img": "n05-mustknow", "title": "3 เรื่องที่ต้องเข้าใจก่อนออกแบบ",
     "labels": ["1 เครื่องที่เช่าเรียกกลับไม่ได้", "2 กติกาคิดที่เว็บ", "3 ที่อยู่เครื่องเปลี่ยนทุกครั้ง", "AI_BASE_URL", "AI_API_KEY"],
     "scene": "Three panels. (1) An arrow from a local laptop to a rented server goes through, while a reverse arrow from the server back "
              "to the laptop is blocked by a wall with a red X. (2) A GPU returns only a raw result box; a web server holds the rule book "
              "and stamps the status. (3) A rented server with a changing address tag, and a .env file card containing two key names.",
     "steps": ["**เครื่องที่เช่าเรียกกลับมาหาเครื่องเราไม่ได้** Dispatcher จึงเป็นฝ่ายเรียก NGINX เสมอ",
               "**กติกาคิดที่เว็บ** ฝั่ง GPU ส่งกลับเฉพาะผลของโมเดล · โค้ดกติกาชุดเดียวกันทั้งโหมดจำลองและโหมด GPU",
               "**ที่อยู่ของเครื่องที่เช่าเปลี่ยนทุกครั้งที่เช่า** เว็บอ่านจาก `.env`: `AI_BASE_URL` และ `AI_API_KEY`"]},
    {"img": "n06-g4", "title": "G4 · หยิบงานด่วนก่อน แต่ติดกันไม่เกิน 4",
     "labels": ["ด่วน", "ปกติ", "ด่วนติดกันไม่เกิน 4", "ถัดไปต้องเป็นปกติ", "หยิบก่อน", "หยิบทีหลัง"],
     "scene": "A robot arm on the LEFT end of a conveyor belt picks boxes from the belt one by one; the belt moves LEFT toward the arm, so the "
              "box nearest the arm is picked first. On the belt, starting next to the arm, the boxes are in this exact order: four red "
              "boxes with a lightning icon, then one gray box, then four red lightning boxes, then one gray box (10 boxes). A bracket labelled "
              "'ด่วนติดกันไม่เกิน 4' spans the first four red boxes, another the next four. A green pointer labelled 'ถัดไปต้องเป็นปกติ' points "
              "exactly at the first gray box. Small legend: a red box labelled 'ด่วน' and a gray box labelled 'ปกติ'. Under the box next to the "
              "arm write 'หยิบก่อน' and under the last box at the far right write 'หยิบทีหลัง'. No long arrow under the belt. "
              "Do not draw any numbers on or above the boxes.",
     "steps": ["Dispatcher หยิบรายการ **ด่วน** ก่อนรายการปกติ",
               "เมื่อมีรายการปกติรออยู่ หยิบรายการด่วนติดกันได้ **ไม่เกิน 4** รายการ รายการถัดไปต้องเป็นปกติ",
               "ไม่มีรายการปกติรอ → ด่วนติดกันกี่รายการก็ได้ · ในกลุ่มเดียวกันเรียงตามเวลาที่รับ",
               "วัดจากเลขลำดับการหยิบ `data-seq` บนหน้า `/results`"]},
    {"img": "n07-g6", "title": "G6 · รายการปกติค้างเกิน 200 ตอบ 429",
     "labels": ["P + n ≤ 200 → รับ", "P + n = 201 → 429", "Retry-After: 60", "ชุดด่วนไม่ถูกนับ"],
     "scene": "A waiting room (queue) drawn as rows of gray item cards with a capacity line marked near the top. A new batch of gray cards "
              "arrives at the door: one version passes with a green check, another is stopped at the door by a guard holding a sign with "
              "a clock. A red lightning card walks past the guard through a separate fast lane.",
     "steps": ["P = จำนวนรายการ **ปกติ** ที่สถานะ `QUEUED` + `PROCESSING` ทั้งระบบ",
               "ชุดปกติใหม่ขนาด n ถูกรับเมื่อ **P + n ≤ 200** เกินแล้วปฏิเสธทั้งชุดด้วย HTTP 429",
               "header `Retry-After` = max(60, ⌈(P + n − 200) ÷ 8⌉ × 60) วินาที · ค่าขอบ 201 ได้ `Retry-After: 60`",
               "ชุดด่วนไม่ถูกนับและไม่ถูกปฏิเสธด้วยกติกานี้"]},
    {"img": "n08-g5", "title": "G5 · ลองซ้ำรวมไม่เกิน 3 ครั้ง",
     "labels": ["ครั้งที่ 1", "ครั้งที่ 2", "ครั้งที่ 3", "สำเร็จ → ได้ผลตามปกติ", "ล้มครบ 3 → ERROR"],
     "scene": "Two horizontal lanes. Top lane: three attempt arrows to a server, the first two hit a red X, the third gets a green check "
              "and produces a result card. Bottom lane: three attempt arrows all hit a red X and the item card is stamped with a red ERROR "
              "stamp; a closed gate after the third attempt shows there is no fourth attempt.",
     "steps": ["รายการที่ประมวลผลไม่สำเร็จ (HTTP ไม่ใช่ 200 หรือเกิน 60 วินาที) ถูกส่งรวม **ไม่เกิน 3 ครั้ง**",
               "ล้มเหลว 2 ครั้งแล้วครั้งที่ 3 สำเร็จ → ได้ผลตามปกติ",
               "ไม่สำเร็จครบ 3 ครั้ง → `ERROR` ไม่มีครั้งที่ 4 · `data-attempts` ไม่เกิน 3",
               "ผู้ส่งงานส่งรายการนั้นใหม่ได้"]},
    {"img": "n10-phaseA", "title": "ระยะ A · Requirement และ Design",
     "labels": ["A1 User Story ≥ 15", "A2 Requirement + ค่าขอบ", "A3 Mermaid 4 ภาพ", "A4 BUG_MODE 3 ข้อ"],
     "scene": "Four stacked documents on a desk, each with an icon: sticky-note user stories, a rules sheet with a ruler showing three "
              "tick marks (below, at, above a line), a sheet with four small diagrams (boxes, entity table, sequence arrows, state circles), "
              "and a sheet with a bug icon inside a locked envelope.",
     "steps": ["**A1** User Story ≥ 15 เรื่อง พร้อม Must / Should / Could → `docs/USER-STORIES.md`",
               "**A2** Requirement: BR ครบ G1–G12 และ R1–R4 พร้อมค่าขอบ 3 จุด · NFR ≥ 6 ข้อ → `docs/REQUIREMENTS.md`",
               "**A3** Mermaid 4 ภาพ · API contract · การออกแบบ Outbox และ Dispatcher → `docs/DESIGN.md`",
               "**A4** ข้อมูลทดสอบของทุกค่าขอบ · `BUG_MODE=1` ที่ทำให้กติกาผิด 3 ข้อ → `TEST-DATA.md` · `BUGS-SECRET.md`"]},
    {"img": "n11-phaseB", "title": "ระยะ B · ทีม AI วางแผนแล้วสร้างจริง",
     "labels": ["B1 10–14 บล็อก", "B2 DAG + Gantt", "B3 ทีม AI รันจริง", "agent-team"],
     "scene": "A planning board with 12 small task blocks connected as a directed graph, next to a Gantt chart with horizontal bars. "
              "On the right, three small robots of different colors (representing different AI accounts) work on blocks, and a reviewer "
              "robot checks one block with a magnifier.",
     "steps": ["**B1** แตกงานเป็น 10–14 บล็อก ใช้ ≥ 4 สกิล มีบล็อก `review` ≥ 1 → `plan/blocks.json`",
               "**B2** DAG และ Gantt · บล็อกที่เสี่ยงที่สุดพร้อมเหตุผล · What-if 1 กรณี → `plan/PLAN.md`",
               "**B3** ให้ทีมรันจริง แล้วรายงานแผนเทียบของจริง (เวลา · จำนวนรอบ · token) → `plan/REPORT.md` · `agent-team/` · `app/`"]},
    {"img": "n12-phaseM", "title": "ระยะ M · เทรนบนเครื่องที่เช่า",
     "labels": ["M1 แบ่งข้อมูล", "M2 เทรน ≤ 60 นาที", "M3 วัด validation", "M4 วิเคราะห์ผล"],
     "scene": "A rented server with two GPU cards. Four numbered stations around it: a dataset split into two piles (train and validation); "
              "a training run with a stopwatch and a falling loss curve; a scale comparing two model boxes (baseline vs trained); "
              "an analyst with a notebook listing wrong answers grouped by cause.",
     "steps": ["**M1** ดาวน์โหลด Dataset · สร้าง train และ validation ตามไฟล์โจทย์ → `DATA-CARD.md` · `split.json`",
               "**M2** เทรนไม่เกิน 60 นาที บันทึกทุก step จับภาพ timelapse ทุก 20 วินาที → `train-log.csv` · weights ใน Release",
               "**M3** วัด validation ด้วยสูตรของโจทย์ ทั้ง Baseline และโมเดลที่เทรน → `val_predictions.jsonl`",
               "**M4** วิเคราะห์ 10 รายการที่ตอบผิด และ Overfitting โดยอ้างตัวเลขจากล็อก → `COMPARE.md`"]},
    {"img": "n13-phaseC", "title": "ระยะ C · Deploy และวัดผลบน GPU จริง",
     "labels": ["C1 ต่อเว็บ 10 รายการ", "C2 วัดชุดลับ", "C3 ความจุ 3 แบบ", "C4 Failover", "C5 สรุป Serving"],
     "scene": "A rented server with NGINX in front of two GPU cards. Five numbered stations around it: a browser sending ten items; "
              "a sealed envelope of secret test items going through NGINX; three bench setups side by side (one GPU single item, "
              "one GPU batch, two GPUs); one GPU being unplugged while the other keeps serving; a summary report sheet.",
     "steps": ["**C1** เปิดระบบแบบที่ 3 หลัง NGINX ต่อกับเว็บ ส่ง 10 รายการแรกของ `ORDER` → `E2E.md` · `gpu-e2e.gif`",
               "**C2** วัดคุณภาพบนชุดวัดผลลับ → `baseline_predictions.jsonl` · `predictions.jsonl`",
               "**C3** วัดความจุ 3 แบบ → `loadgen_raw.jsonl` · `nginx_access.log` · `summary.json`",
               "**C4** ทดสอบ Failover → `failover_timeline.json` · **C5** สรุปผล → `SERVING.md`"]},
    {"img": "n14-phaseD", "title": "ระยะ D · ทดสอบเว็บในโหมดจำลอง",
     "labels": ["D1 Test Charter", "D2 Test Plan ≥ 30", "D3 ตรวจไขว้", "D4 Playwright + GIF", "D5 ล่าบั๊ก 3 ข้อ"],
     "scene": "A laptop showing a web app without any GPU. Around it: explorer cards with a compass; a long test plan list; two robots "
              "of different colors cross-checking the list; a browser automation robot recording an animated GIF; a hunter with a net "
              "catching three bug icons hidden in a locked box.",
     "steps": ["**D1** Test Charter ≥ 4 ใบ แล้วสำรวจเว็บด้วย `playwright-cli`",
               "**D2** Test Plan ≥ 30 Test Case · ทุก FR และ BR มี Test Case · Exit Criteria เป็นตัวเลข",
               "**D3** ให้ CLI อีกค่ายตรวจไขว้ Test Plan · **D4** เขียนและรัน Playwright ทุก Test Case พร้อม GIF",
               "**D5** รันชุดทดสอบกับเว็บที่เปิด `BUG_MODE=1` โดยยังไม่เปิดดู `BUGS-SECRET.md` แล้วสรุปว่าจับได้กี่ข้อจาก 3"]},
    {"img": "n15-phaseE", "title": "ระยะ E · ปิดงานและส่งมอบ",
     "labels": ["E1 ลบเครื่อง + บิล", "E2 precheck", "E3 DELIVERY.md"],
     "scene": "Three stations: a rented server being switched off with a trash bin icon and a billing receipt; a checklist scanner "
              "printing a report with green checks; a final handover folder with a ribbon given to a client.",
     "steps": ["**E1** เก็บ `vast_instance_end.json` · ลบเครื่อง · อัดวิดีโอย้อนตรวจ · export บิล · ลบ token → `results/cost.md`",
               "**E2** ตรวจตามรายการ \"ตรวจตัวเองก่อนส่ง\" ของ README แล้วแก้ข้อที่ไม่ผ่าน (`hw_checker precheck` ยกเลิก)",
               "**E3** รายงานส่งมอบ: ตาราง User Story → Requirement → Test Case → ผล และข้อสรุปว่าส่งมอบได้หรือไม่ → `DELIVERY.md`"]},
    {"img": "n16-hidden", "title": "วัดคุณภาพบนชุดวัดผลลับ",
     "labels": ["1 ผู้สอนแจกเฉพาะ input", "2 ยิงผ่าน NGINX ตาม ORDER", "3 baseline และ trained", "4 hw_checker ใช้เฉลยลับ", "เฉลยอยู่กับผู้สอน"],
     "scene": "Left: an instructor hands a box of unlabeled photos and text cards to a student team, while keeping a locked safe with the "
              "answer key. Middle: the items flow through an NGINX gate into two GPU cards, producing two output files side by side "
              "(one gray for baseline, one blue for trained). Right: a checker robot opens the safe and compares both files with the key.",
     "steps": ["วัน T0 ผู้สอนแจก `hidden_eval/` (เฉพาะ input) และ `manifest.csv` · **ไม่แจกเฉลย**",
               "รันบนเครื่องที่เช่า ส่งทุกรายการไป `http://127.0.0.1:8080` ตาม `ORDER` · 1 คำขอต่อ 1 รายการ · พร้อมกัน 4 คำขอ",
               "ทำ 2 รอบด้วย prompt และค่าชุดเดียวกัน: Baseline → `baseline_predictions.jsonl` · โมเดลที่เทรน → `predictions.jsonl`",
               "รายการที่ตอบไม่สำเร็จนับเป็นตอบผิด **ห้ามตัดทิ้ง ห้ามส่งซ้ำ** · `hw_checker` คำนวณคะแนนจากเฉลยลับ"]},
    {"img": "n17-configs", "title": "วัดความจุ 3 แบบ: c1 · c2 · c3",
     "labels": ["c1 ทีละรายการ · GPU 0", "c2 Batching · GPU 0", "c3 2 GPU หลัง NGINX", "loadgen"],
     "scene": "Three bench setups side by side, each fed by a load generator robot sending requests. Setup 1: one GPU handling a single "
              "request at a time. Setup 2: the same one GPU handling a grouped batch of requests. Setup 3: an NGINX switch spreading "
              "requests to two GPUs. Do not draw any bars, gauges or charts.",
     "steps": ["**c1** แทร็ก A: 1 process บน GPU 0 `MAX_BATCH=1` · แทร็ก B: 1 replica `--max-num-seqs 1`",
               "**c2** 1 process หรือ 1 replica บน GPU 0 เปิด Micro-batching หรือ Continuous Batching",
               "**c3** ทั้ง 2 GPU หลัง NGINX `least_conn`",
               "`loadgen` รันบนเครื่องที่เช่า ยิงไปที่ `http://127.0.0.1:8080` เสมอ เพื่อให้มี `request_id` ในล็อก"]},
    {"img": "n18-failover", "title": "Failover · หยุด GPU 1 ที่วินาทีที่ 30",
     "labels": ["0 s เริ่มยิง", "30 s หยุด GPU 1", "40–90 s error = 0", "GPU 0 รับงานต่อ"],
     "scene": "Three panels from left to right on a timeline, each panel shows the same setup: an NGINX switch on the left with two GPU "
              "cards on the right, GPU 0 on top and GPU 1 below. Panel 1 (label '0 s เริ่มยิง'): arrows from NGINX go to BOTH GPU cards, both lit. "
              "Panel 2 (label '30 s หยุด GPU 1'): a hand unplugs GPU 1, which turns dark gray; arrow to GPU 0 continues. Panel 3 (labels "
              "'40–90 s error = 0' and 'GPU 0 รับงานต่อ'): ALL arrows go only to GPU 0 with green check marks; GPU 1 stays dark with NO arrow "
              "pointing to it. Keep the two GPU paths clearly separate in every panel.",
     "steps": ["ผู้ใช้ N_f = max(1, ⌊ความจุของแบบที่ 3 × 0.5⌋) ยิง 90 วินาที ไม่มี warm-up",
               "วินาทีที่ 30 (±2) หยุด process ทั้งหมดของกลุ่ม GPU 1 และไม่เปิดกลับจนครบ 90 วินาที",
               "นับ error แยก 3 ช่วง: [0, 30) · [30, 40) · [40, 90) · **ผ่านเมื่อ error ของช่วง [40, 90) = 0**",
               "หลักฐาน: `failover_timeline.json` · `nginx_error.log` ภายใน 10 วินาที · หน่วยความจำ GPU 1 ลดลงใน heartbeat ภายใน 15 วินาที"]},
    {"img": "n19-before", "title": "ก่อนเช่าเครื่อง เตรียม 4 อย่างบนเครื่องเรา",
     "labels": ["1 branch evidence-live", "2 fine-grained token", "3 ตรวจ sha256 ของ recorder.py", "4 storage state ของ Playwright"],
     "scene": "A laptop at a desk with four numbered items around it: a new empty git branch drawn as a separate sprout not connected "
              "to the main trunk; a small key card that opens only one door; a file with a fingerprint being compared to a printed "
              "fingerprint; a browser session cookie jar locked in a drawer that stays on the desk.",
     "steps": ["สร้าง branch `evidence-live` แบบไม่มีประวัติร่วมกับ `main` แล้ว push 1 ครั้ง",
               "สร้าง **fine-grained token** ที่เขียนได้เฉพาะ repository นี้ อายุ 7 วัน · เก็บใน `.env` **ห้าม commit**",
               "ดาวน์โหลด `recorder.py` แล้วตรวจว่า `sha256sum` ตรงกับค่าที่ผู้สอนประกาศ",
               "เตรียม storage state ของ Playwright ที่ล็อกอิน Vast.ai แล้ว เก็บนอก repository · **ห้ามคัดลอกขึ้นเครื่องที่เช่า**"]},
    {"img": "n20-chain", "title": "heartbeat ทุกบรรทัดร้อยต่อกันเป็นโซ่",
     "labels": ["ทุก 60 วินาที", "prev_hash", "nvidia-smi", "push ทุก 10 นาที", "evidence-live"],
     "scene": "A chain of linked paper slips moving from a rented GPU server toward a GitHub cloud. Each slip shows a small GPU icon "
              "and a thermometer; each link between slips is a padlock connecting to the previous slip. Every few slips a delivery "
              "drone carries a bundle up to the cloud.",
     "steps": ["`recorder.py` เขียน `heartbeat.jsonl` 1 บรรทัดทุก **60 วินาที** (ทุก 5 วินาทีในช่วง `eval` `load` `failover`)",
               "แต่ละบรรทัดมี GPU ทุกใบจาก `/usr/bin/nvidia-smi` · `phase` · sha256 ของไฟล์ผลที่เพิ่งเขียน",
               "`prev_hash` = sha256 ของบรรทัดก่อนหน้า แก้บรรทัดใดโซ่ขาดทันที (K1)",
               "commit และ push branch `evidence-live` ทุก **10 นาที** จากเครื่องที่เช่าเท่านั้น · ห้าม force push"]},
    {"img": "n21-phase", "title": "เขียนชื่อช่วงงานลง PHASE ก่อนเริ่มทุกช่วง",
     "labels": ["setup", "train", "eval", "serve", "load", "failover", "teardown", "echo train > ~/hw/PHASE"],
     "scene": "A horizontal railway track with seven stations in order from left to right, each station a sign with one phase name. "
              "A small train labelled with a file icon moves along it. At the bottom a terminal window shows one command line.",
     "steps": ["ก่อนเริ่มงานแต่ละช่วง เขียนชื่อช่วงลง `~/hw/PHASE` เช่น `echo train > ~/hw/PHASE`",
               "ช่วง `train` และ `eval` ไม่เกิน 60 นาที นับจากบรรทัดแรกถึงบรรทัดสุดท้ายของช่วง",
               "ไฟล์ผลต้องเขียนลง `~/hw/results/` **ขณะรัน** ห้ามสร้างทีหลังแล้วคัดลอกเข้า",
               "ไฟล์ใน `results/` ที่ส่งต้องมี sha256 ตรงกับค่าล่าสุดใน heartbeat · แก้หลังลบเครื่องแม้ 1 ไบต์ = ไม่ตรง"]},
    {"img": "n22-gifs", "title": "ฉาก GPU 3 ไฟล์ที่ต้องอัด",
     "labels": ["gpu-e2e.gif", "gpu-load.gif", "gpu-failover.gif", "build-stamp"],
     "scene": "Three film frames side by side, each showing a web page. Frame 1: ten items turning into colored status chips. "
              "Frame 2: a telemetry page with two upstream rows whose counters are increasing. Frame 3: the same telemetry page where "
              "the second row turns red (down) while the first stays green. Each frame has a small footer strip at the bottom.",
     "steps": ["`gpu-e2e.gif` (ช่วง `serve`): ส่ง 10 รายการผ่านเว็บจนได้สถานะ · `/telemetry` มี upstream ทั้ง 2 กลุ่ม GPU สถานะ `up`",
               "`gpu-load.gif` (ช่วง `load` แบบที่ 3): ตัวนับของทั้ง 2 กลุ่ม GPU เพิ่มขึ้น",
               "`gpu-failover.gif` (ช่วง `failover` วินาทีที่ 25–45): กลุ่ม GPU 1 เป็น `down` และกลุ่ม GPU 0 ยังรับงาน",
               "ทุกฉากต้องเห็น `build-stamp`: ป้ายเครื่อง · `AI_MODE` · commit แบบสั้น · instance id · เวลา UTC"]},
    {"img": "n23-teardown", "title": "ปิดงานตามลำดับ ห้ามสลับ",
     "labels": ["1 phase teardown", "2 คัดลอกผลกลับ", "3 ลบเครื่องที่เช่า", "4 วิดีโอย้อนตรวจ", "5 export บิล", "6 push ปิดงาน", "7 ลบ token ของ GitHub"],
     "scene": "A numbered path of seven stepping stones from a rented server on the left to a laptop on the right: a flag, a folder "
              "being copied, a server going into a trash bin, a video camera recording a web page, a receipt CSV, an upload arrow to "
              "the cloud, and a key being cut in half.",
     "steps": ["`echo teardown > ~/hw/PHASE` · เก็บ `vast_instance_end.json` · คัดลอก `~/hw/results/` กลับโดยไม่แก้ไฟล์",
               "รอ recorder push รอบสุดท้าย แล้วลบเครื่อง เก็บ `instances_empty.txt`",
               "**ภายใน 60 นาทีหลังลบเครื่อง** อัด `vast_backcheck.mp4` · export `vast_billing.csv` หลังลบเครื่อง 1–24 ชั่วโมง",
               "push ไฟล์ปิดงานขึ้น `evidence-live` · ลบ fine-grained token · เขียน `cost.md` · ติด tag และสร้าง Release `hw-final`"]},
    {"img": "n24-backcheck", "title": "วิดีโอย้อนตรวจ 2 หน้าของ Vast.ai",
     "labels": ["1 หน้า Billing", "2 หน้า Instances ว่าง", "นาฬิกา UTC + nonce", "เบลออีเมลและยอดเงิน"],
     "scene": "A screen recording frame with two web pages shown in sequence with an arrow: first a billing list where one row is "
              "highlighted, then an empty instances list. Personal fields are covered by blur bars. A clock overlay sits in the corner. "
              "No real logos.",
     "steps": ["อัดวิดีโอต่อเนื่อง 1 ไฟล์ด้วย Playwright ภายใน 60 นาทีหลังลบเครื่อง ยาว ≤ 60 วินาที",
               "หน้า **Billing**: เห็นรายการของ instance ป้ายเครื่องของข้อนี้ (เวลาเริ่ม เวลาจบ ยอด)",
               "หน้า **Instances**: ว่าง · มุมจอมีนาฬิกา UTC และ nonce",
               "ฉีด CSS เบลออีเมล ยอดเงินคงเหลือ และ API key ก่อนอัด (ไม่เบลอ = หัก 2 คะแนน)"]},
    {"img": "n25-mock", "title": "โหมดจำลองตอบจากชื่อไฟล์",
     "labels": ["c12_b1_t3.jpg", "car 12 · bus 1 · truck 3", "poison → 500 ทุกครั้ง", "fail2 → 500 สองครั้งแรก", "mock-ai-0", "mock-ai-1"],
     "scene": "A laptop running containers (drawn as small boxes) with no GPU. Three file cards enter a mock server: the first returns a "
              "result card with three counts; the second hits a red error wall every time; the third hits the wall twice and passes on "
              "the third try. Two small mock server boxes sit behind an NGINX switch.",
     "steps": ["`mock-ai-0` และ `mock-ai-1` ใช้ API contract เดียวกับฝั่ง GPU · ผลมาจาก **ชื่อไฟล์หรือข้อความนำหน้า** ตามไฟล์โจทย์",
               "ตัวอย่างข้อ 1: `c12_b1_t3.jpg` = รถยนต์ 12 · รถบัส 1 · รถบรรทุก 3",
               "`poison` → HTTP 500 ทุกครั้ง · `fail2` → HTTP 500 ใน 2 ครั้งแรก แล้วตอบปกติในครั้งที่ 3 (ทดสอบ G5)",
               "ชุดทดสอบ Playwright ของผู้สอนรันกับโหมดนี้ใน GitHub Actions (หมวด V · K14)"]},
    {"img": "n26-redflag", "title": "ธงแดงแล้วเกิดอะไรขึ้น",
     "labels": ["hw_checker K1–K15", "ไม่มีธงแดง → ใช้คะแนนตามเกณฑ์", "ธงแดง 1–2 ข้อ → ชี้แจงใน 48 ชั่วโมง", "K1 · K5 · K7 · K8 · K13 → สาธิตสด 10 นาที"],
     "scene": "A decision path: a checker robot scans a repository and outputs one of three paths. Top path: green flag leading to a score "
              "sheet. Middle path: one or two red flags leading to a letter with a 48-hour clock. Bottom path: a large red flag leading "
              "to a live screen-share session where a student runs a GPU while an instructor watches.",
     "steps": ["`hw_checker` ตรวจ K1–K15 ใน GitHub Actions · ไม่มีธงแดง → คิดคะแนนตามเกณฑ์",
               "ธงแดง 1–2 ข้อที่ไม่ใช่ K1 · K5 · K7 · K8 · K13 → ส่งคำชี้แจงพร้อมหลักฐานภายใน **48 ชั่วโมง**",
               "ธงแดง K1 · K5 · K7 · K8 หรือ K13 หรือรวมเกิน 2 ข้อ → **สาธิตสด 10 นาที** กับรายการลับใหม่ 10 รายการ",
               "ไม่มีการสุ่มเรียกสาธิตสด · ไม่มาสาธิต หรือยืนยันว่าปลอม → 0 ทั้งการบ้าน"]},
]

PHOTOS = [
    {"img": "p01-problems", "scene": "A university project room at night: a small group of young adult students stands in front of a large wall "
                                     "covered with ten printed photo cards (traffic camera, receipts, satellite images, microscope slides, drink "
                                     "coolers), discussing which one to take. Cards are blurred, no readable text."},
    {"img": "p02-system", "scene": "Close-up of an open server chassis in a dim data center with exactly two large GPU cards glowing with cyan "
                                   "light, network cables leading to a switch with orange status lights."},
    {"img": "p03-phases", "scene": "Three students around a table with a laptop and a large paper timeline divided into six colored sections; "
                                   "one student moves a marker along the timeline. Warm desk lamp light."},
    {"img": "p04-measure", "scene": "A dark server room aisle where streams of light particles flow into two GPU servers, evoking many requests "
                                    "arriving at once; one rack shows calm green lights, a stopwatch rests on top of a server."},
    {"img": "p05-evidence", "scene": "A detective-style desk at night: printed log sheets, a magnifying glass, a laptop showing an abstract "
                                     "blurred timeline, and a small chain lying across the papers. Dramatic side light."},
    {"img": "p06-web", "scene": "A developer's desk with a laptop showing a blurred web dashboard with green, yellow and red status rows, "
                                "and a second monitor with an automated browser test running (abstract, no text)."},
    {"img": "p07-grading", "scene": "An instructor seen from behind sits at a desk reviewing a laptop with many green check marks and one red "
                                    "flag icon on an abstract blurred screen; no GPU or server in the room, only the laptop and coffee."},
    {"img": "p08-end", "scene": "A team of three students seen from behind walking out of a lab at sunset, a laptop under one arm, server "
                                "racks softly glowing behind them."},
]

CARTOON = """Create ONE clean flat vector infographic illustration, landscape 4:3.
Style: white background, rounded cards with soft shadows, thick navy outlines, palette of navy blue, sky blue, orange, green and red,
friendly flat icons (like a modern software documentation diagram), numbered circle badges in navy with white numbers.
Title banner at the top (exact text): {title}

Scene: {scene}

Text labels to place in the picture, each next to the element it names (exact text, one label per line):
{labels}

Strict text rules:
- Write every label EXACTLY as given, character by character. Thai stays Thai, English stays English, numbers and symbols stay as they are.
- Do NOT add any other words, numbers, captions, watermarks or logos beyond the title and the labels above.
- When a label starts with a number followed by a space (for example "3 gate"), draw that number ONLY inside a circle badge and write the rest next to it. Never show the same number twice.
- Thai text uses a traditional looped Thai font (like Sarabun or Noto Sans Thai Looped), never a loopless Latin-looking Thai font.
- Text must be large, bold and easy to read from the back of a classroom. Code-like labels (file names, commands, JSON) use a monospace font.
- Do not draw bar charts, gauges or graphs with values unless a label gives the value.
"""

PHOTO = """Create ONE photorealistic cinematic image, landscape 16:9.
Scene: {scene}
Requirements:
- Cinematic dark lighting, high contrast, accent colors cyan, orange and warm gold.
- People are fictional adults of Thai appearance seen from behind or in shadow; no real person's likeness.
- NO readable text anywhere: no letters, no numbers, no logos, no signs, no watermarks. Screens and papers must be blurred or abstract.
- Keep the left 45% of the frame dark, calm and empty (out-of-focus background); put the main subject on the right half,
  because a white title will be placed over the left side later.
"""

if __name__ == "__main__":
    out, jobs_path = sys.argv[1].rstrip("/"), sys.argv[2]
    only = set(sys.argv[3:])
    jobs = []
    for f in FIGS:
        if only and f["img"] not in only:
            continue
        jobs.append({"description": CARTOON.format(title=f["title"], scene=f["scene"], labels="\n".join(f["labels"])),
                     "out": "%s/%s.png" % (out, f["img"]), "aspect": "4:3"})
    for f in PHOTOS:
        if only and f["img"] not in only:
            continue
        jobs.append({"description": PHOTO.format(scene=f["scene"]), "out": "%s/%s.png" % (out, f["img"]), "aspect": "16:9"})
    json.dump(jobs, open(jobs_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d jobs -> %s" % (len(jobs), jobs_path))
