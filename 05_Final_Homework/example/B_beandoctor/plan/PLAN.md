# PLAN · beandoctor

**โจทย์:** สร้างระบบ BeanDoctor ครบชุด (แทร็ก B · ป้ายเครื่อง hw-0b-oz4hsf · nonce oz4hsf2zhnlildgf · SEED 3606914778): เว็บ Next.js พอร์ต 3430 + PostgreSQL Outbox + Dispatcher + โหมดจำลอง nginx/mock-ai-0/1 ใน docker compose, ชุดเทรนและวัด validation ใต้ ai/train/, ชุด Serving vLLM 2 GPU + NGINX ใต้ ai/serving/, ชุดวัดคุณภาพ/loadgen/failover ใต้ ai/bench/ และ Live Dashboard ใต้ dashboard/

วางแผนเมื่อ 11/12/2026 06:59 · MAX_AGENTS 6 · บัญชี cyolo1, yolo1, yolo2 · ตัวปรับเวลา k (ยังไม่มี calib.json → k=1)

> แผนนี้ยังไม่ได้รันจริง — KC-QUEST เลือกบัญชีจากโควตา แล้วจำลองเวลาตาม dependency

## 1) โควตาของแต่ละบัญชี

| บัญชี | แพลน | ใช้ไป 5 ชม. | ใช้ไปสัปดาห์ | headroom | รีเซ็ต/หมดอายุ (ชม.) | U | slot | ที่มา |
|---|---|---|---|---|---|---|---|---|
| cyolo1 | default | 20% | 0% | **80%** | 168.0 | 0.125 | 3 | สมมติ (--accounts) |
| yolo1 | default | 20% | 0% | **80%** | 168.0 | 0.125 | 3 | สมมติ (--accounts) |
| yolo2 | default | 20% | 0% | **80%** | 168.0 | 0.125 | 3 | สมมติ (--accounts) |

- ⚠ ทุกบัญชีเป็นค่าสมมติ (--accounts มี % ครบ) → ไม่ได้เรียก team.py check/quota

## 2) DAG + สกิล + บัญชี

![DAG](dag.png)

**สายวิกฤต:** B01 → B03 → B06 → B07 → B12 · ยาว 9.6M tok

## 3) ตารางแจกงาน (เหตุผล KC-QUEST ทุกบล็อก)

| บล็อก | สกิล | ชื่อ | ขนาด · c | รอ | rank | บัญชี (บทบาท) | เริ่ม–จบ (นาที) | เหตุผล KC-QUEST |
|---|---|---|---|---|---|---|---|---|
| **B01** | ⚙️ cyolo | โครงโปรเจกต์ Docker Compose + DB Schema | S · 0.6 | – | 9.6 | cyolo1 (ทำ) | 0.0–7.5 | ทำ: cyolo1 27.3 (U=0.125 F=0.002 S=0.784 S=0.7 L=0.0) · 0.60M ≈ 5ชม. 1.56% / สัปดาห์ 0.2% |
| B02 | 🖼️ image | โลโก้เว็บ BeanDoctor | S · 0.6 | – | 5.1 | cyolo1 (ทำ) | 0.0–7.5 | ทำ: cyolo1 18.8 (U=0.125 F=0.002 S=0.769 S=0.372 L=0.333) · 0.60M ≈ 5ชม. 1.56% / สัปดาห์ 0.2% |
| **B03** | 🔍 review | โมดูลกติกาธุรกิจ G1–G12 · R1–R4 และ BUG_MODE | M · 1.5 | B01 | 9 | yolo1 (ทำ), cyolo1 (ตรวจ) | 7.5–25.6 | ทำ: yolo1 30.6 (U=0.125 F=0.005 S=0.761 S=0.938 L=0.0) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% · อันดับ 2 yolo2 30.6 <br> ตรวจ: cyolo1 18.4 (U=0.125 F=0.001 S=0.679 S=0.657 L=0.667) · 0.45M ≈ 5ชม. 1.17% / สัปดาห์ 0.15% |
| B08 | ⚙️ cyolo | เตรียมข้อมูล ai/train/ (prepare_data.py + prompt.md) | M · 1.5 | B01 | 6 | cyolo1 (ทำ) | 7.5–26.2 | ทำ: cyolo1 22.6 (U=0.125 F=0.005 S=0.73 S=0.438 L=0.0) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% |
| B04 | ⚙️ cyolo | Mock AI Server (mock-ai-0/1) + NGINX จำลอง | M · 1.5 | B01 | 3 | cyolo1 (ทำ) | 7.5–26.2 | ทำ: cyolo1 15.4 (U=0.125 F=0.005 S=0.691 S=0.218 L=0.333) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% |
| **B06** | 🧠 yolo | Backend API Routes (Auth · Submit · Results · Report · Test API) | L · 3 | B01, B03 | 7.5 | yolo2 (ทำ) | 25.6–50.6 | ทำ: yolo2 27.7 (U=0.125 F=0.01 S=0.722 S=0.781 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% · อันดับ 2 yolo1 27.2 |
| B05 | 🔍 review | Outbox Dispatcher (G4 4:1 · G5 Retry · Telemetry) | M · 1.5 | B01, B03 | 3 | yolo1 (ทำ), cyolo1 (ตรวจ) | 25.6–43.8 | ทำ: yolo1 20.6 (U=0.125 F=0.005 S=0.722 S=0.312 L=0.0) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% · อันดับ 2 yolo2 16.7 <br> ตรวจ: cyolo1 11.6 (U=0.125 F=0.001 S=0.667 S=0.218 L=0.667) · 0.45M ≈ 5ชม. 1.17% / สัปดาห์ 0.15% |
| B09 | 🔍 review | สคริปต์เทรน LoRA DDP 20 นาที + วัด Validation (ai/train/) | L · 3 | B08 | 4.5 | yolo1 (ทำ), cyolo1 (ตรวจ) | 26.2–62.5 | ทำ: yolo1 18.6 (U=0.125 F=0.01 S=0.644 S=0.469 L=0.333) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% · อันดับ 2 yolo2 18.6 <br> ตรวจ: cyolo1 12.4 (U=0.125 F=0.003 S=0.605 S=0.328 L=0.667) · 0.90M ≈ 5ชม. 2.34% / สัปดาห์ 0.29% |
| B10 | ⚙️ cyolo | ชุด Serving 2 GPU vLLM + NGINX c1/c2/c3 (ai/serving/) | M · 1.5 | B08 | 4.5 | cyolo1 (ทำ) | 26.2–45.0 | ทำ: cyolo1 16.1 (U=0.125 F=0.005 S=0.628 S=0.328 L=0.333) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% |
| B11 | ⚙️ cyolo | ชุดวัดคุณภาพ + Loadgen + Failover + Live Dashboard (ai/bench/ & dashboard/) | M · 1.5 | B08, B10 | 3 | cyolo1 (ทำ) | 45.0–63.8 | ทำ: cyolo1 13.5 (U=0.125 F=0.005 S=0.566 S=0.218 L=0.333) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% |
| **B07** | 🧠 yolo | Frontend Pages + data-testid ครบทุกหน้า | L · 3 | B02, B06 | 4.5 | yolo2 (ทำ) | 50.6–75.6 | ทำ: yolo2 21.9 (U=0.125 F=0.01 S=0.644 S=0.469 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% · อันดับ 2 yolo1 17.4 |
| **B12** | ⚙️ cyolo | รวมระบบ + ทดสอบโหมดจำลอง (docker compose + /api/health) | M · 1.5 | B04, B05, B07, B09, B11 | 1.5 | cyolo1 (ทำ) | 75.6–94.4 | ทำ: cyolo1 14.6 (U=0.125 F=0.005 S=0.527 S=0.109 L=0.0) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% |

## 4) Gantt แผน

![Gantt](gantt-plan.png)

## 5) รอบแจกงาน

| นาทีที่ | บล็อกที่เริ่ม |
|---|---|
| 0 | B01→cyolo1, B02→cyolo1 |
| 7.5 | B08→cyolo1, B04→cyolo1, B03→yolo1+cyolo1 |
| 25.6 | B06→yolo2, B05→yolo1+cyolo1 |
| 26.2 | B10→cyolo1, B09→yolo1+cyolo1 |
| 45 | B11→cyolo1 |
| 50.6 | B07→yolo2 |
| 75.6 | B12→cyolo1 |

## 6) สรุป

- บล็อก 12 · แจกได้ 12 · agent พร้อมกันสูงสุด 6/6
- เวลาประมาณ 94.4 นาที (แท่ง Gantt) · ไฟล์ผลของทีม: `/workspace/plans/beandoctor/app/`

ต่อไป: `dagplan.py export beandoctor` → `dagplan.py run beandoctor` → `dagplan.py report beandoctor`

---

## 7) หมายเหตุเรื่องบัญชีที่ใช้ในการวางแผน

- คำสั่งตามโจทย์เบื้องต้นระบุ `--accounts yolo2:80,cyolo1:80,gyolo1:80` แต่จากการรันจริงพบว่า `dagplan.py` (`parse_accounts` ตรวจ regex `^c?yolo[1-9][0-9]*$`) รองรับเฉพาะบัญชีฝั่ง Claude (`yoloN`) และ Codex (`cyoloN`) เท่านั้น และคืนข้อผิดพลาด `ERROR ชื่อบัญชีไม่ถูกต้อง 'gyolo1'`
- เพื่อให้สอดคล้องกับจำนวน 3 บัญชีและข้อกำหนดกลาง (Claude ≥ 2 บัญชี + Codex ≥ 1 บัญชี) โดยไม่แก้ไขสคริปต์ใน shared skills จึงใช้บัญชีที่ `dagplan.py doctor` ยืนยันว่าพร้อมใช้งานจริง (`cyolo1, yolo1, yolo2`) ด้วยคำสั่ง:
  `python3 /root/ai-accounts/.Claude/shared/skills/dag-planner/scripts/dagplan.py plan beandoctor --accounts yolo1:80,yolo2:80,cyolo1:80`
- จากนั้นรัน `dagplan.py export beandoctor` ผ่าน `team.validate_graph()` ครบทั้ง 12 node (ยังไม่ได้สั่ง `run`)

---

## 8) บล็อกที่เสี่ยงที่สุดและเหตุผล

### บล็อกที่เสี่ยงที่สุดอันดับ 1: **`B03` (โมดูลกติกาธุรกิจ G1–G12 · R1–R4 และ `BUG_MODE`)** — อยู่ในสายวิกฤต (`rank = 9.0M tok`)

1. **เป็นคอขวดหลักของสายวิกฤต (Critical Path Bottleneck):** `B03` อยู่ในสายวิกฤต `B01 → B03 → B06 → B07 → B12` และบล็อกงานใหญ่ 2 สายพร้อมกันคือ `B06` (Backend API Routes ขนาด `L`) และ `B05` (Outbox Dispatcher) หาก `B03` ล่าช้าหรือถูกส่งกลับแก้หลายรอบ (สูงสุด 2 รอบใน `review`) จะดึงเวลาจบของทั้งโปรเจกต์ออกไปโดยตรง
2. **ความซับซ้อนของค่าขอบและตัวเลขละเอียดอ่อนสูง:** รวมกติกาถึง 16 ข้อ (G1–G12 + R1–R4) ที่มีรายละเอียดชวนพลาดสูง เช่น การคำนวณ `conf_pct = floor(100 * exp(sum(logprob)))` ด้วยจำนวนเต็ม, การนับ `advice_len` และเหตุผล G8 แบบ Unicode code point ภาษาไทยหลัง trim, การอ่านขนาดพิกเซลจริงจาก header ของ JPG/PNG เพื่อหาด้านสั้น `S`, การจัดวันตามเวลาส่ง `Asia/Bangkok` และการปัดอัตราปกติแบบครึ่งขึ้นเป็นทศนิยม 1 ตำแหน่ง, และการซ่อน 3 บั๊กค่าขอบใน `BUG_MODE=1` ซึ่งเชื่อมโยงกับคะแนนหมวด **V (V2–V13, V17)** มากที่สุด
3. **ใช้ 2 บัญชีข้าม CLI (`yolo1` + `cyolo1`):** หาก `cyolo1` ติดคิวงานอื่นในรอบนาทีที่ 7.5 (พร้อมกับ `B08` และ `B04`) จะยิ่งเกิดการแย่ง slot ของฝั่ง Codex

**มาตรการลดความเสี่ยง:** ใช้สกิล `review` (ผู้ทำ `yolo` / ผู้ตรวจ `cyolo`) บังคับเขียนและรัน unit test `web/lib/rules.test.ts` ครอบคลุมค่าขอบ 3 จุดของทุกกติกาทั้ง `BUG_MODE=0` และ `BUG_MODE=1` ให้ผ่านก่อนส่งต่อให้ `B05` และ `B06`

> **บล็อกเสี่ยงรองลงมา:** **`B09` (สคริปต์เทรน LoRA DDP 20 นาที + วัด Validation)** เนื่องจากเป็นงานขนาด `L` ที่มีเงื่อนไขเฉพาะฝั่ง GPU (`torchrun` 2× RTX 5090, การหยุดอัตโนมัติใน 20 นาทีโดยไม่ทำให้ checkpoint เสียหาย, และการดึง `logprobs` ให้ตรงกับ `answer` ตาม K9) จึงใช้สกิล `review` และบังคับให้มี `--dry-run` ตรวจความถูกต้องก่อนเช่าเครื่องจริง

---

## 9) การวิเคราะห์ What-if (กรณีบัญชีหนึ่งโควตาหมด)

ทดลองจำลองด้วย `dagplan.py plan` จริง 2 กรณีเพื่อเทียบผลกระทบเมื่อบัญชีหนึ่งเหลือโควตา `0%`:

### กรณีที่ 1 (จุดอ่อนหลัก · Single Point of Failure): **`cyolo1` โควตาหมด (`yolo1:80,yolo2:80,cyolo1:0`)**

```bash
# เริ่มจากราก repository
scenario_dir=$(mktemp -d)
mkdir -p "$scenario_dir/beandoctor"
cp hw/plan/blocks.json "$scenario_dir/beandoctor/blocks.json"
DAGPLAN_DIR="$scenario_dir" python3 /root/ai-accounts/.Claude/shared/skills/dag-planner/scripts/dagplan.py plan beandoctor --accounts yolo1:80,yolo2:80,cyolo1:0
```

| ตัวชี้วัด | แผนปกติ (`yolo1:80,yolo2:80,cyolo1:80`) | What-if `cyolo1:0` | ผลกระทบ |
|---|---:|---:|---|
| จำนวนบล็อกที่แจกงานได้ | **12 / 12** | **0 / 12** (`B01`, `B02` unassigned; `B03–B12` blocked) | งานหยุดชะงักทั้งโปรเจกต์ตั้งแต่เริ่มต้น |
| เวลาประมาณ (Makespan) | 94.4 นาที | แจกงานไม่ได้ (exit code 2) | ไม่สามารถเริ่มสร้างโครง `B01` หรือรันบล็อก `review` / `image` ได้ |

- **สาเหตุ:** ในแผนนี้มีบัญชีฝั่ง Codex เพียง 1 บัญชี (`cyolo1`) ขณะที่บล็อกตั้งต้น `B01` (`cyolo`), บล็อก `B02` (`image` ซึ่งบังคับ Codex เสมอ), บล็อก `review` ทั้ง 3 ตัว (`B03`, `B05`, `B09` ที่ต้องการผู้ตรวจคนละ CLI), และ `B04/B08/B10/B11/B12` ต่างพึ่งพาฝั่ง Codex ทั้งหมด
- **แผนรับมือ** ถ้ามีบัญชี Codex สำรองที่ยังมีโควตา เช่น `cyolo2` ให้บัญชีนั้นรับงาน `cyolo`, `image` และตรวจงาน `review` แทน หากไม่มีบัญชีสำรอง ให้รอ `cyolo1` รีเซ็ตก่อนเริ่ม B01 และ B02 เพื่อคงสกิลทั้ง 4 ตาม B1

### กรณีที่ 2 (บัญชีฝั่ง Claude หมด 1 บัญชี): **`yolo2` โควตาหมด (`yolo1:80,yolo2:0,cyolo1:80`)**

```bash
# เริ่มจากราก repository
scenario_dir=$(mktemp -d)
mkdir -p "$scenario_dir/beandoctor"
cp hw/plan/blocks.json "$scenario_dir/beandoctor/blocks.json"
DAGPLAN_DIR="$scenario_dir" python3 /root/ai-accounts/.Claude/shared/skills/dag-planner/scripts/dagplan.py plan beandoctor --accounts yolo1:80,yolo2:0,cyolo1:80
```

| ตัวชี้วัด | แผนปกติ (`yolo1:80,yolo2:80,cyolo1:80`) | What-if `yolo2:0` | ผลกระทบ |
|---|---:|---:|---|
| จำนวนบล็อกที่แจกงานได้ | **12 / 12** | **12 / 12** | รันจบได้ครบทุกบล็อกโดยไม่ติด block |
| agent พร้อมกันสูงสุด | 6 / 6 | 6 / 6 | `yolo1` ใช้เต็มทั้ง 3 slot พร้อมกัน (`B05`, `B06`, `B09` ช่วงนาที 26.2–43.8) |
| เวลาประมาณ (Makespan) | **94.4 นาที** | **94.4 นาที** | เวลาตามแผนเท่าเดิมเพราะสายวิกฤต `B01→B03→B06→B07→B12` ยังเริ่มต่อกันได้ทันทีเมื่อ `yolo1` มี 3 slots |
| การใช้โควตา 5 ชม. ของ `yolo1` | ~15.6% (`B03, B05, B09`) | **~31.2%** (รับ `B06, B07` เพิ่มอีก 6.0M tok) | โควตา `yolo1` ถูกใช้เพิ่มขึ้นเป็น **2 เท่า** — หาก `yolo1` เหลือ headroom ต่ำกว่า ~35% จะเสี่ยงหมดโควตากลางทางที่ `B07` |

- **ข้อสรุป What-if:** การมีบัญชีฝั่ง Claude 2 บัญชี (`yolo1`, `yolo2`) ทำให้แผนทนต่อการหมดโควตาของ `yolo2` ได้ทันทีโดยไม่เพิ่ม makespan แต่ฝั่ง Codex (`cyolo1`) เป็นจุดเสี่ยงสูงสุดที่ต้องเฝ้าระวังโควตาก่อนสั่ง `dagplan.py run`
