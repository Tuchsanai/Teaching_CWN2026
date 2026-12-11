# Serving Benchmark & Failover Report · SiteFleet (C5 · `hw-0a-k2rnzj`)

- **Tag:** `hw-0a-k2rnzj` · **Instance ID:** `65186183` (`2 × NVIDIA GeForce RTX 5090`, 32,607 MiB VRAM/GPU)
- **Model:** `best.pt` (`yolo11s.pt` fine-tuned 3 classes, `imgsz=640`, `conf_threshold=0.2`, `raw_conf_floor=0.10`, `nms_iou=0.7`)
- **SLO (Track A · SiteFleet):** `p95(latency_ms) ≤ 500 ms` และ `error_rate < 1%`
- **หมายเหตุการย่อเวลาช่วงวัด (Shortened Window Note):** เพื่อให้งานช่วง `load` ครบทั้ง 3 แบบ (`c1`, `c2`, `c3` รวม 35 ขั้น) ภายในเพดาน **25 นาที** ของข้อตัวอย่างนี้ ตัวอย่างนี้คง `warm-up = 10 s` ตาม protocol และย่อช่วงวัด `measure_s` จาก `60 s` เหลือ **`25 s`** ต่อขั้น (ทุกขั้นยังเก็บคำขอจริง `2,035–37,934` คำขอต่อขั้น และรันครบตามลำดับ `1..256` จนถึงกติกาหยุด)

---

## 1. ค่าที่ตั้งจริงของระบบ (Actual Serving Configuration)

| พารามิเตอร์ | แบบที่ 1 (`c1`) | แบบที่ 2 (`c2`) | แบบที่ 3 (`c3`) |
|---|---|---|---|
| จำนวน GPU ที่ใช้ | 1 (GPU 0) | 1 (GPU 0) | 2 (GPU 0 + GPU 1) |
| จำนวน process (workers) | 1 (`8101`) | 1 (`8101`) | 8 (GPU 0: `8101–8104` · GPU 1: `8201–8204`) |
| โหมด (`MODE`) | `single` | `micro` | `micro` |
| `MAX_BATCH` | `1` | `32` | `32` |
| `MAX_WAIT_MS` | `0 ms` | `5 ms` | `5 ms` |
| `GPU_MEM_FRACTION` | ไม่จำกัด | ไม่จำกัด | `0.2125` ต่อ process (~16,050 MiB/GPU รวม 4 workers) |
| NGINX Load Balancing | `least_conn` | `least_conn` | `least_conn` (`zone detect_servers 64k`) |
| NGINX Passive Failover | `max_fails=1 fail_timeout=10s` | `max_fails=1 fail_timeout=10s` | `max_fails=1 fail_timeout=10s` |
| NGINX Retry (`proxy_next_upstream`) | `error timeout non_idempotent` (`tries=2`) | `error timeout non_idempotent` (`tries=2`) | `error timeout non_idempotent` (`tries=0` / ครบทุก upstream) |
| NGINX Keepalive / Workers | `worker_processes 4`, `keepalive 64` | `worker_processes 4`, `keepalive 64` | `worker_processes 4`, `keepalive 64` |
| ไฟล์ config ที่ส่ง | `nginx_c1.conf` | `nginx_c2.conf` | `nginx.conf` |

---

## 2. สรุปความจุและอัตราส่วนทั้ง 3 แบบ (อ้างอิง `summary.json`)

| แบบ | ความจุ (Capacity N) | ที่ความจุ: `p95_ms` | ที่ความจุ: `throughput_rps` | Peak Throughput (`rps`) | Error Rate | เหตุผลที่หยุด |
|---|---:|---:|---:|---:|---:|---|
| **`c1`** (1 GPU · 1 proc · single) | **`96`** | `479 ms` | `247.36 rps` | `260.96 rps` (ที่ N=2, p95=`8 ms`) | `0.0%` | ไม่ผ่าน SLO 2 ขั้นติดกัน (N=128 p95=`603 ms`, N=192 p95=`867 ms`) |
| **`c2`** (1 GPU · 1 proc · micro) | **`192`** | `403 ms` | `590.24 rps` | `593.92 rps` (ที่ N=64, p95=`194 ms`) | `0.0%` | ถึงขั้นสูงสุด N=256 (p95=`506 ms` FAIL) |
| **`c3`** (2 GPUs · 8 procs · micro) | **`256`** | `201 ms` | `1,483.20 rps` | **`1,517.36 rps`** (ที่ N=128, p95=`114 ms`) | `0.0%` | ผ่านครบทุกขั้นจนถึงเพดาน ladder N=256 (`p95=201 ms < 500 ms`) |

### อัตราส่วนเปรียบเทียบ (Scaling Ratios)
- **อัตราส่วนความจุ (Capacity Ratio):**
  - **`c2 ÷ c1`** = `192 ÷ 96` = **`2.00×`**
  - **`c3 ÷ c2`** = `256 ÷ 192` = **`1.33×`** *(หมายเหตุ: `c3` ชนเพดานขั้นสูงสุดของ ladder ที่ N=256 โดย p95 ยังอยู่ที่ `201 ms` ต่ำกว่า SLO `500 ms` เกินครึ่ง)*
  - **`c3 ÷ c1`** = `256 ÷ 96` = **`2.67×`**
- **อัตราส่วน Peak Throughput:**
  - **`c2 ÷ c1`** = `593.92 ÷ 260.96` = **`2.28×`**
  - **`c3 ÷ c2`** = `1,517.36 ÷ 593.92` = **`2.55×`**
  - **`c3 ÷ c1`** = `1,517.36 ÷ 260.96` = **`5.81×`**

### ตารางผลทุกระดับ (Ladder Summary จาก `summary.json`)

| N | `c1` p95 (ms) / rps / ผล | `c2` p95 (ms) / rps / ผล | `c3` p95 (ms) / rps / ผล |
|---:|---|---|---|
| 1 | `6` / `201.36` / PASS | `11` / `93.36` / PASS | `13` / `81.40` / PASS |
| 2 | `8` / `260.96` / PASS | `12` / `175.52` / PASS | `14` / `155.00` / PASS |
| 4 | `17` / `256.96` / PASS | `15` / `285.92` / PASS | `18` / `272.68` / PASS |
| 8 | `32` / `257.32` / PASS | `21` / `392.32` / PASS | `19` / `452.36` / PASS |
| 16 | `65` / `256.40` / PASS | `35` / `472.96` / PASS | `24` / `706.88` / PASS |
| 32 | `128` / `254.44` / PASS | `65` / `519.68` / PASS | `33` / `1,045.48` / PASS |
| 48 | `200` / `251.52` / PASS | `174` / `538.88` / PASS | `40` / `1,269.84` / PASS |
| 64 | `260` / `249.84` / PASS | `194` / `593.92` / PASS | `52` / `1,315.52` / PASS |
| 96 | `479` / `247.36` / **PASS** | `244` / `593.92` / PASS | `73` / `1,437.76` / PASS |
| 128 | `603` / `247.24` / FAIL | `298` / `591.80` / PASS | `114` / **`1,517.36`** / PASS |
| 192 | `867` / `249.36` / FAIL (หยุด) | `403` / `590.24` / **PASS** | `152` / `1,440.96` / PASS |
| 256 | — | `506` / `586.24` / FAIL | `201` / `1,483.20` / **PASS** |

- **ความสมดุลระหว่าง 2 กลุ่ม GPU ใน `c3`:** ที่ N=256 GPU 0 (`8101–8104`) ได้ `18,824` คำขอ (`50.8%`) และ GPU 1 (`8201–8204`) ได้ `18,256` คำขอ (`49.2%`) กระจายตัวเกือบเท่ากันทุก worker

---

## 3. การวิเคราะห์คอขวด (Bottleneck Analysis — อ้างตัวเลขจาก `summary.json` และ `heartbeat.jsonl`)

1. **คอขวดของ `c1` (Batch=1 Serialization & Under-utilized GPU):**
   - ใน `summary.json` Throughput ของ `c1` อิ่มตัวทันทีตั้งแต่ N=2 (`260.96 rps`, p95=`8 ms`) และคงที่ราว `247–257 rps` ตลอดช่วง N=4 ถึง N=192 ทำให้เวลาคิวเพิ่มขึ้นเชิงเส้นตาม N จน p95 ทะลุ SLO ที่ N=128 (`603 ms > 500 ms`)
   - จาก `heartbeat.jsonl` ช่วง `c1` ค่ามัธยฐาน GPU 0 utilization อยู่ที่เพียง **`53%`** (สูงสุด `58%`, VRAM `1,656 MiB`, พลังงานสูงสุด `209.5 W`) ยืนยันว่า RTX 5090 ยังเหลือกำลังคำนวณอีกเกือบครึ่ง แต่ติดคอขวดจากการเรียก forward pass ทีละ 1 ภาพ (CUDA kernel launch + Python/OpenCV overhead ต่อภาพ)
2. **คอขวดของ `c2` (Single-Process CPU/GIL Overhead แม้อยู่ในโหมด Micro-batching):**
   - เมื่อเปิด `MAX_BATCH=32, MAX_WAIT_MS=5` Throughput เพิ่มขึ้น `2.28×` ไปอิ่มตัวที่ **`593.92 rps`** (N=64–96) และ p95 ทะลุ SLO เล็กน้อยที่ N=256 (`506 ms`)
   - จาก `heartbeat.jsonl` ช่วง `c2` GPU 0 utilization สูงสุดอยู่ที่ **`69%`** (มัธยฐาน `37%`, VRAM `4,016 MiB`, พลังงานสูงสุด `338.3 W`) แสดงว่า GPU 0 ยังไม่เต็ม 100% เพราะมี worker เพียง 1 process ที่ต้องทำ HTTP parsing, OpenCV JPEG decode, และ Ultralytics pre/post-processing บน CPU ควบคู่ไปกับการจัดคิว batch
3. **คอขวดของ `c3` (GPU Compute Saturation + Host CPU/NGINX Overhead ที่ >1,500 RPS):**
   - การกระจายเป็น 8 workers บน 2 × RTX 5090 ปลดล็อกคอขวด single-process ทำให้ GPU utilization จาก `heartbeat.jsonl` พุ่งถึง **`92%`** บน GPU 0 (`393.2 W`) และ **`94%`** บน GPU 1 (`388.9 W`) โดยใช้ VRAM `16,050 MiB` ต่อใบ
   - Throughput ทำจุดสูงสุดที่ **`1,517.36 rps`** (N=128, p95=`114 ms`) แล้วทรงตัวที่ `1,440.96–1,483.20 rps` ที่ N=192–256 ขณะที่ p95 เพิ่มเป็น `152–201 ms` ชี้ว่าที่ระดับ ~1,500 RPS ระบบเริ่มแตะเพดานกำลังประมวลผลของ GPU ทั้ง 2 ใบพร้อมกับการสลับบริบท CPU ของ 8 uvicorn workers + 4 NGINX workers + multi-process loadgen บนเครื่องเดียวกัน

---

## 4. ผลการทดสอบ Failover (C4 · `failover_timeline.json`)

- **ผู้ใช้จำลอง:** `N_f = max(1, ⌊256 × 0.5⌋) = 128` users · ระยะเวลา `90 s` (ไม่มี warm-up)
- **เวลาเหตุการณ์ (UTC):**
  - `t0_utc`: `2026-12-11T01:32:25.528Z`
  - `stop_utc`: `2026-12-11T01:32:55.528Z` (**วินาทีที่ `30.000 s`** — หยุด `127.0.0.1:8201–8204` ทั้ง 4 workers ด้วย `cluster.sh kill-gpu 1`)
  - `restart_utc`: `2026-12-11T01:33:57.975Z` (หลังครบ 90 วินาที)

| ช่วงเวลา | จำนวนคำขอ | จำนวน Error | Throughput เฉลี่ย | สถานะ GPU (จาก `heartbeat.jsonl`) |
|---|---:|---:|---:|---|
| `[0, 30)` วินาที (ปกติ 2 GPU) | `44,577` | **`0`** | `1,485.9 rps` | GPU 0: util med `80%`, `16,050 MiB` · GPU 1: util med `75%`, `16,050 MiB` |
| `[30, 40)` วินาที (กำลัง Failover) | `7,794` | **`0`** | `779.4 rps` | GPU 1 VRAM ลดจาก `16,050 → 1 MiB` (util `0%`) ทันที · `nginx_error.log` บันทึก `Connection refused` ของ `8201–8204` |
| `[40, 90)` วินาที (เหลือ GPU 0 ใบเดียว) | `39,067` | **`0`** | `781.3 rps` | GPU 0 รับภาระ 100% (util med `80.5%`, max `89%`, `417.6 W`) · GPU 1 `1 MiB` |

- **ผล Failover:** **`PASS`** (`errors_40_90 = 0`, และมี `0` error ตลอด 91,438 คำขอ) เนื่องจาก `proxy_next_upstream error timeout non_idempotent` + `proxy_next_upstream_tries 0` + `max_fails=1 fail_timeout=10s` ทำให้ NGINX ย้ายคำขอที่ชน upstream GPU 1 ไปยัง GPU 0 ได้ทันทีโดยไม่คืน 502 ให้ผู้เรียก
- **หลักฐาน GIF:** `hw/evidence/gif/gpu-load.gif` (`130 KB`) · `hw/evidence/gif/gpu-failover.gif` (`227 KB`)
