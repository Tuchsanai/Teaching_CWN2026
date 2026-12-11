# System Design Document · SiteFleet (ข้อตัวอย่าง A)

**ระบบ:** SiteFleet — นับเครื่องจักรหนักในไซต์ก่อสร้าง (`excavator`, `dump_truck`, `wheel_loader`)  
**แทร็ก:** A · YOLO11s Fine-tune · FastAPI Micro-batching · NGINX `least_conn` + Passive Failover  
**เลขผู้สอบ:** 0 · **Nonce:** `k2rnzjehjiy9w2qw` · **SEED:** `1220489962` · **ป้ายเครื่อง (`STUDENT_TAG`):** `hw-0a-k2rnzj`  
**อ้างอิง:** [REQUIREMENTS.md](REQUIREMENTS.md) · [USER-STORIES.md](USER-STORIES.md) · [A_sitefleet.md](../../spec/A_sitefleet.md) · [README.md](../../spec/README.md)

---

## 1. สถาปัตยกรรมระบบ (Architecture · Mermaid 1/4)

ระบบแบ่งเป็น 2 ฝั่งที่สื่อสารกันด้วย HTTP โดยตรง (**ไม่มี message broker**):
1. **เครื่องเรา (`hw/app/docker-compose.yml`)**: เว็บ Next.js (พอร์ต `3430`), PostgreSQL 16 (เก็บข้อมูลหลัก + Outbox Queue), Outbox Dispatcher, และชุดโหมดจำลอง (`nginx`, `mock-ai-0`, `mock-ai-1`)
2. **เครื่องเช่า GPU (`2× RTX 5090` บน Vast.ai, โหมด `AI_MODE=gpu`)**: NGINX 1.27 (พอร์ต `8080`, พอร์ตเดียวที่เปิดออกอินเทอร์เน็ต) กระจายโหลดด้วย `least_conn` + Passive Failover ไปยัง FastAPI Micro-batching 8 process (`8101–8104` บน GPU 0 และ `8201–8204` บน GPU 1)

```mermaid
flowchart LR
    U["Browser / Playwright"] -->|"HTTP :3430"| WEB["Next.js Web (:3430) + Rule Engine (lib/rules.ts)"]

    subgraph LOCAL["Local Machine (docker-compose.yml)"]
        WEB <-->|"SQL + Advisory Lock"| DB["PostgreSQL 16 (Outbox + Audit Trail)"]
        WEB -->|"Save Uploads"| VOL["Volume: /data/uploads"]
        DISP["Outbox Dispatcher (G4 4:1, G5 Retry)"] <-->|"FOR UPDATE SKIP LOCKED"| DB
        DISP -->|"Read Images"| VOL
        MOCKNGX["Mock NGINX (:8080 least_conn + Failover)"]
        M0["mock-ai-0 (:8101)"]
        M1["mock-ai-1 (:8201)"]
        MOCKNGX --> M0
        MOCKNGX --> M1
        MOCKNGX -->|"access_log"| MLOG["hw/app/logs/nginx_access.log"]
    end

    subgraph GPU["Rented Node (2x RTX 5090 · Vast.ai · hw-0a-k2rnzj)"]
        NGX["NGINX 1.27 (:8080 least_conn + Failover)"]
        G0["GPU 0: FastAPI Micro-batch (:8101-:8104)"]
        G1["GPU 1: FastAPI Micro-batch (:8201-:8204)"]
        NGX -->|"CUDA_VISIBLE_DEVICES=0"| G0
        NGX -->|"CUDA_VISIBLE_DEVICES=1"| G1
        NGX -->|"log_format hw"| GLOG["results/serving/nginx_access.log"]
    end

    DISP -->|"AI_MODE=mock · HTTP + Bearer"| MOCKNGX
    DISP -->|"AI_MODE=gpu · HTTP + Bearer"| NGX
```

**หลักการออกแบบสำคัญ:**
- เครื่องที่เช่าไม่สามารถเรียกกลับมาหาเครื่องเราได้ → **Dispatcher เป็นฝ่ายเรียก NGINX เสมอ** (pull จาก PostgreSQL Outbox → push ผ่าน HTTP ไป NGINX)
- **กติกา R1–R4 และ G7 คิดที่ฝั่งเว็บ/Dispatcher เสมอ** (`web/lib/rules.ts` เป็น Single Source of Truth) ฝั่ง GPU/Mock คืนเฉพาะผลตรวจจับของโมเดล
- สลับโหมดด้วย `.env`: `AI_MODE=mock` ชี้ `AI_BASE_URL=http://nginx:8080` · `AI_MODE=gpu` ชี้ `AI_BASE_URL=http://<VAST_IP>:<PORT>`

---

## 2. แบบจำลองข้อมูล (ER Diagram · Mermaid 2/4)

```mermaid
erDiagram
    UNITS |o--o{ USERS : assigns
    UNITS ||--o{ BATCHES : owns
    UNITS ||--o{ ITEMS : belongs_to
    USERS ||--o{ SESSIONS : holds
    USERS ||--o{ BATCHES : submits
    USERS ||--o{ OVERRIDES : performs
    BATCHES ||--|{ ITEMS : contains
    ITEMS ||--o{ DETECTIONS : produces
    ITEMS ||--o{ OVERRIDES : audited_by

    UNITS {
        text code PK
        text name
    }
    USERS {
        int id PK
        text username UK
        text password_hash
        text role
        text unit_code FK
    }
    SESSIONS {
        text token_hash PK
        int user_id FK
        timestamptz expires_at
    }
    BATCHES {
        uuid id PK
        text unit_code FK
        int submitted_by FK
        boolean urgent
        int item_count
        timestamptz created_at
    }
    ITEMS {
        uuid id PK
        uuid batch_id FK
        text unit_code FK
        date submit_date
        text original_filename
        text mime_type
        bigint size_bytes
        text storage_path
        int image_w
        int image_h
        boolean urgent
        text status
        text original_status
        bigint enqueue_order UK
        int seq
        int attempts
        int cnt_excavator
        int cnt_dump_truck
        int cnt_wheel_loader
        text x_upstream
        text x_request_id
        text last_error
        timestamptz created_at
        timestamptz picked_at
        timestamptz finished_at
    }
    DETECTIONS {
        bigint id PK
        uuid item_id FK
        text cls
        numeric conf
        int x1
        int y1
        int x2
        int y2
    }
    OVERRIDES {
        bigint id PK
        uuid item_id FK
        int edited_by FK
        text status_before
        text status_after
        text reason
        timestamptz edited_at
    }
    DISPATCHER_STATE {
        int id PK
        boolean paused
        int consecutive_urgent
        int next_seq
        timestamptz heartbeat_at
    }
    UPSTREAM_STATS {
        text upstream PK
        int response_count
        timestamptz last_response_at
        int fail_count
        timestamptz last_ok_at
        timestamptz last_fail_at
    }
```

**ดัชนีหลัก (Indexes) และข้อบังคับฐานข้อมูล:**
- `items_outbox_idx ON items (status, urgent DESC, created_at ASC, enqueue_order ASC) WHERE status = 'QUEUED'` — ให้ Dispatcher หยิบรายการด่วน/ปกติที่เก่าที่สุดได้แบบ $O(\log N)$
- `items_unit_date_idx ON items (unit_code, submit_date, status)` — สำหรับคำนวณรายงานรายวัน G9–G11
- `items_created_desc_idx ON items (created_at DESC, id DESC)` — สำหรับหน้า `/results` แสดงรายการใหม่อยู่บน (≥ 300 แถวไม่แบ่งหน้า)
- `overrides` เป็นตาราง append-only และ `items.original_status` ถูกเขียนครั้งเดียวเมื่อได้ผลครั้งแรกจากโมเดล/R4 ไม่ถูกเขียนทับเมื่อมีการแก้ผล (G8)
- `items.submit_date` คำนวณจาก `(now() AT TIME ZONE 'Asia/Bangkok')::date` เสมอ (G9)

---

## 3. ลำดับการทำงานของระบบ (Sequence Diagram · Mermaid 3/4)

```mermaid
sequenceDiagram
    actor S as Staff (U1/U2)
    participant W as Next.js Web (:3430)
    participant DB as PostgreSQL Outbox
    participant D as Outbox Dispatcher
    participant N as NGINX least_conn (:8080)
    participant G as FastAPI GPU 0/1 or Mock
    actor R as Reviewer

    S->>W: 1. POST /api/submit (files[], urgent)
    W->>W: 2. Validate G1 (1-30), G2 (JPG/PNG <=5MB), G3 (urgent <=5)
    W->>DB: 3. Advisory lock + Check G6 (P + n <= 200 if normal)
    alt G6 exceeded
        W-->>S: HTTP 429 + Retry-After header (0 rows saved)
    else Valid batch
        W->>DB: 4. INSERT batch + items (status=QUEUED, attempts=0, seq=NULL)
        W-->>S: HTTP 201 Created
    end

    loop Dispatcher Worker Loop (when not paused)
        D->>DB: 5. Claim next item via G4 4:1 (FOR UPDATE SKIP LOCKED)
        Note over D,DB: Assign seq on first claim only, set PROCESSING and attempts to 1
        D->>D: 6. Read actual image dimensions (width, height) for R4
        loop While item has no result and sends remain (at most 3)
            D->>N: 7. POST /v1/detect (Bearer AI_API_KEY, X-Attempt, file)
            N->>G: 8. least_conn forward (failover on error/timeout)
            alt HTTP 200 OK
                G-->>N: raw boxes (conf>=0.10) + answer counts
                N-->>D: 200 + X-Upstream + X-Request-Id
                D->>D: 9. Evaluate R1-R4 & G7 via lib/rules.ts
                D->>DB: 10. Save status, original_status, counts, detections, upstream_stats
            else Non-200 or Timeout (60s)
                N-->>D: 5xx / timeout
                D->>DB: 11. Record failure, retry same item if attempts below 3, else set ERROR
            end
        end
    end

    S->>W: 12. GET /results (own unit only)
    R->>W: 13. POST /api/results/:id/override (reason >= 10 chars)
    W->>DB: 14. INSERT overrides + UPDATE items.status (keep original_status)
    R->>W: 15. GET /report and /api/report/csv
```

---

## 4. แผนภาพสถานะของรายการ (State Diagram · Mermaid 4/4)

```mermaid
stateDiagram-v2
    [*] --> QUEUED : Batch passes G1, G2, G3, G6

    QUEUED --> PROCESSING : First claim under G4, assign seq and set attempts to 1

    PROCESSING --> PROCESSING : Failed send and attempts below 3, increment attempts and retry
    PROCESSING --> ERROR : Third send failed (G5)

    PROCESSING --> INVALID : min(width, height) < 320 px (R4, G7 highest priority)
    PROCESSING --> ALERT : Valid size and either T >= 4 or idle trucks >= 2
    PROCESSING --> WARN : Valid size, no ALERT and either T == 3, one idle truck or T == 0
    PROCESSING --> OK : T in [1, 2] and not R2 and min(w, h) >= 320

    OK --> OK : Reviewer override G8 (original_status preserved)
    OK --> WARN : Reviewer override G8
    OK --> ALERT : Reviewer override G8
    OK --> INVALID : Reviewer override G8

    WARN --> OK : Reviewer override G8
    WARN --> ALERT : Reviewer override G8
    WARN --> INVALID : Reviewer override G8

    ALERT --> OK : Reviewer override G8
    ALERT --> WARN : Reviewer override G8
    ALERT --> INVALID : Reviewer override G8

    INVALID --> OK : Reviewer override G8
    INVALID --> WARN : Reviewer override G8
    INVALID --> ALERT : Reviewer override G8

    ERROR --> [*] : Final (Staff may re-submit new item)
```

---

## 5. API Contract · Dispatcher ↔ NGINX ↔ Upstream

ใช้สัญญาเดียวกันทั้ง **โหมด GPU (`AI_MODE=gpu`)** และ **โหมดจำลอง (`AI_MODE=mock`)**

### 5.1 Endpoints

| Method & Path | ผู้ตอบ | Auth | วัตถุประสงค์ |
|---|---|---|---|
| `GET /lb/health` | NGINX เอง | ไม่ต้อง | ตรวจว่า NGINX เปิดรับที่พอร์ต `8080` → `200 {"status":"ok","service":"nginx"}` |
| `GET /health` | Upstream (`8101–8104`, `8201–8204` หรือ `mock-ai-0/1`) | ไม่ต้อง | ตรวจความพร้อมของแต่ละ process พร้อม `X-Upstream` |
| `POST /v1/detect` | NGINX → Upstream (`least_conn`) | `Authorization: Bearer <AI_API_KEY>` | รับภาพ 1 ไฟล์และคืนผลตรวจจับเครื่องจักร 3 คลาส |

### 5.2 Request (`POST /v1/detect`)

- **Headers:**
  - `Authorization: Bearer <AI_API_KEY>` (NGINX ตรวจค่า key ก่อนส่งต่อ ตอบ `401` เมื่อไม่มีหรือค่าไม่ตรง ส่วน Upstream ตรวจซ้ำ)
  - `Content-Type: multipart/form-data`
  - `X-Attempt: <1|2|3>` (Dispatcher ส่งเลขรอบความพยายาม เพื่อให้ `mock-ai-0` และ `mock-ai-1` ตอบกรณี `fail2` ได้สม่ำเสมอแม้โหลดบาลานซ์สลับ container)
  - `X-Item-Id: <uuid>` (สำหรับ trace ภายใน)
- **Body:** form field `file` = ไบต์ของภาพ JPG/PNG พร้อม `filename` ดั้งเดิม (เช่น `e2_d1_w1.jpg`)
- **Timeout:** ฝั่ง Dispatcher ตั้ง `60,000 ms` · ฝั่ง NGINX `proxy_connect_timeout 2s; proxy_send_timeout 30s; proxy_read_timeout 60s;`

### 5.3 Response (`200 OK`)

- **Response Headers (NGINX บังคับแนบด้วย `always`):**
  - `X-Request-Id: <32-hex-chars>` (`$request_id`)
  - `X-Upstream: <upstream_addr>` (`$upstream_addr` เช่น `127.0.0.1:8101` ในโหมด GPU หรือ `172.x.x.x:8101` ใน Docker Compose mock mode)
- **Response Body (JSON):**

```json
{
  "server": "gpu0-8101",
  "mode": "micro",
  "batch_size": 4,
  "queue_ms": 2.15,
  "model_ms": 18.42,
  "image": { "width": 640, "height": 640 },
  "raw": {
    "boxes": [
      { "cls": "excavator", "conf": 0.9134, "xyxy": [12, 40, 118, 96] },
      { "cls": "dump_truck", "conf": 0.8512, "xyxy": [210, 140, 390, 310] }
    ],
    "conf_threshold": 0.25,
    "imgsz": 640
  },
  "answer": {
    "excavator": 1,
    "dump_truck": 1,
    "wheel_loader": 0
  }
}
```

- **ข้อกำหนด `raw` และ `answer` (แทร็ก A):**
  - `raw.boxes` เก็บทุกกรอบที่ `conf ≥ 0.10` (`conf` ทศนิยม 4 ตำแหน่ง, `xyxy` พิกเซลภาพต้นฉบับ)
  - `raw.conf_threshold` อยู่ในช่วง 0.10–0.90 ใช้ค่าเดียวกันตลอดการวัด Baseline และโมเดลที่เทรน
  - `answer` นับเฉพาะกรอบที่ `conf ≥ raw.conf_threshold` แยก 3 คลาส (`excavator`, `dump_truck`, `wheel_loader`, จำนวนเต็ม `0–999`)
- **Error Responses:** `400` (ภาพอ่านไม่ได้), `401` (API key ขาด/ผิด), `413` (ไฟล์ใหญ่เกิน), `500` (inference ล้มเหลว หรือ mock `poison`/`fail2`), `502`/`503`/`504` (upstream ล้มหรือ timeout)

### 5.4 NGINX Configuration & Log Format (`hw-0a-k2rnzj`)

```nginx
log_format hw '$request_id|$msec|$upstream_addr|$upstream_response_time|$request_time|$status|$request_method|$uri|hw-0a-k2rnzj';
access_log /root/hw/results/serving/nginx_access.log hw;   # โหมดจำลอง: /var/log/nginx/nginx_access.log -> hw/app/logs/nginx_access.log
error_log  /root/hw/results/serving/nginx_error.log warn;

upstream detect_servers {
    zone detect_servers 64k;
    least_conn;
    server 127.0.0.1:8101 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8201 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8102 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8202 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8103 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8203 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8104 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8204 max_fails=1 fail_timeout=10s;
    keepalive 64;
}
```

- ใน `location /v1/`: ตั้ง `proxy_next_upstream error timeout non_idempotent;` + `add_header X-Request-Id $request_id always;` + `add_header X-Upstream $upstream_addr always;`
- โหมด Serving ทั้ง 3 แบบ:
  - `nginx_c1.conf`: upstream `127.0.0.1:8101` ตัวเดียว (GPU 0, `MAX_BATCH=1`)
  - `nginx_c2.conf`: upstream `127.0.0.1:8101` ตัวเดียว (GPU 0, `MAX_BATCH=32`, `MAX_WAIT_MS=5`)
  - `nginx.conf` (แบบที่ 3): 8 upstreams (`8101–8104` บน GPU 0 และ `8201–8204` บน GPU 1) + `least_conn` + Failover

---

## 6. การออกแบบ Outbox และ Dispatcher (G3 · G4 · G5 · G6)

### 6.1 G3 · ชุดงานด่วน (Urgent Batch)
- ฝั่ง `POST /api/submit` ตรวจสิทธิ์ (`staff1`/`staff2` เท่านั้น) และอ่าน flag `urgent` (boolean)
- หาก `urgent = true`: ใช้เพดาน `1 ≤ n ≤ 5` (หาก `BUG_MODE=1` ดู `BUGS-SECRET.md`) หากเกินให้ตอบ `400` ทันทีโดยไม่บันทึกแถวใด
- หาก `urgent = false`: ใช้เพดาน `1 ≤ n ≤ 30` (G1)
- ทุกไฟล์ในชุดถูกตรวจชนิดไฟล์ (magic bytes ของ JPEG `FF D8 FF` หรือ PNG `89 50 4E 47`) และขนาด `≤ 5,242,880` ไบต์ (G2) ก่อนเริ่ม `INSERT`

### 6.2 G6 · เพดานคิว 200 รายการและ HTTP 429
- ทำงานภายใน PostgreSQL transaction พร้อม `SELECT pg_advisory_xact_lock(710006)` เพื่อกัน race condition เมื่อ `staff1` และ `staff2` ส่งพร้อมกัน:
  1. หาก `urgent = true` → **ข้ามการตรวจ G6** (ไม่ถูกนับและไม่ถูกปฏิเสธ)
  2. หาก `urgent = false` → นับ `P = SELECT COUNT(*)::int FROM items WHERE urgent = false AND status IN ('QUEUED', 'PROCESSING')`
  3. ตรวจ `if (P + n > 200)`:
     - คำนวณ `excess = (P + n) - 200`
     - `retryAfter = Math.max(60, Math.ceil(excess / 8) * 60)`
     - `ROLLBACK` (ไม่บันทึกรายการใดและลบไฟล์ชั่วคราว)
     - ตอบ `HTTP 429 Too Many Requests` พร้อม header `Retry-After: <retryAfter>` และ JSON `{ "error": "คิวงานปกติเต็ม (เกิน 200 รายการ)", "retry_after": retryAfter }`
  4. ชุดด่วนที่ผ่าน G1–G3 หรือชุดปกติที่ `P + n ≤ 200` → `INSERT` ลง `batches` และ `items` (สถานะ `QUEUED`) แล้ว `COMMIT`

### 6.3 G4 · การจัดลำดับคิว 4 : 1 และ `data-seq`
- ตาราง `dispatcher_state` (1 แถว `id = 1`) เก็บ `paused`, `consecutive_urgent`, `next_seq`
- ทุกรอบการหยิบงาน (claim transaction) ใช้ `SELECT ... FROM dispatcher_state WHERE id = 1 FOR UPDATE`:
  1. หาก `paused = true` → `COMMIT` และรอ 100 ms (ไม่หยิบงานใหม่)
  2. ตรวจว่ามีรายการปกติรออยู่หรือไม่: `EXISTS (SELECT 1 FROM items WHERE status = 'QUEUED' AND urgent = false)`
  3. ตัดสินใจเลือกกลุ่ม:
     - **กรณี A:** มีรายการปกติรออยู่ **และ** `consecutive_urgent >= 4` → เลือกรายการปกติที่เก่าที่สุด (`WHERE status = 'QUEUED' AND urgent = false ORDER BY created_at ASC, enqueue_order ASC FOR UPDATE SKIP LOCKED LIMIT 1`) แล้วตั้ง `consecutive_urgent = 0`
     - **กรณี B:** มิฉะนั้น ลองเลือกรายการด่วนที่เก่าที่สุดก่อน (`urgent = true`) → ถ้าเจอ เพิ่ม `consecutive_urgent = consecutive_urgent + 1` · ถ้าไม่เจอ เลือกรายการปกติที่เก่าที่สุดแล้วตั้ง `consecutive_urgent = 0`
  4. ทั้งสองกลุ่มเรียงตาม `created_at, enqueue_order` โดยกำหนด `enqueue_order` เพิ่มตามลำดับรับไฟล์ในชุด เมื่อหยิบครั้งแรกให้เพิ่ม `next_seq` ทีละ 1 ใช้ค่านั้นเป็น `seq` ตั้ง `status = 'PROCESSING'`, `attempts = 1` และ `picked_at = now()`
  5. `COMMIT` แล้วส่ง HTTP ออกไปนอก transaction (รองรับ concurrency เช่น 4–8 worker โดยลำดับ `data-seq` ถูก serialize อย่างแม่นยำใน claim transaction!)

### 6.4 G5 · ลองซ้ำสูงสุด 3 ครั้ง และ Telemetry Failover
- Dispatcher ส่งคำขอ `POST /v1/detect` ไป `AI_BASE_URL` พร้อม header `Authorization: Bearer <AI_API_KEY>` และ `X-Attempt: <item.attempts>` (timeout 60 วินาที)
- เก็บ `X-Request-Id` และ `X-Upstream` ของคำตอบตามที่ NGINX ส่งจริง รวมรายชื่อทุก upstream หากเกิด failover เก็บในรายการทั้งเมื่อสำเร็จและล้มเหลว ถ้าไม่ได้รับ header ให้เว้นว่าง
- สำหรับ `upstream_stats` แยกที่อยู่ตามลำดับใน `X-Upstream` จับคู่กับสถานะและเวลารับ header รายครั้งจาก `$upstream_status` และ `$upstream_header_time` ที่ NGINX ส่งเพิ่มให้ Dispatcher แต่ละ upstream ที่ตอบ HTTP เพิ่ม `response_count` และอัปเดต `last_response_at` แม้ตอบ 500 ส่วนความพยายามที่ไม่ได้คำตอบไม่นับ ตั้ง `last_ok_at` เมื่อสำเร็จ หรือ `last_fail_at` เมื่อคำขอล้มเหลว
- **เมื่อสำเร็จ (HTTP 200 และแปลง JSON ได้):**
  - ใช้ความกว้าง×สูงที่อ่านจากไฟล์ภาพต้นฉบับทั้งโหมดจำลองและ GPU
  - เรียก `evaluateStatus({ excavator, dump_truck, wheel_loader, width, height })` จาก `web/lib/rules.ts` (R1–R4 + G7)
  - บันทึก `status = computed`, `original_status = computed`, `cnt_*`, `detections`, `finished_at = now()`
- **เมื่อล้มเหลว (HTTP ≠ 200 หรือ timeout 60s หรือ network error):**
  - หาก `attempts < 3` ให้ worker เดิมบันทึก `last_error` คงสถานะ `PROCESSING` เพิ่ม `attempts` ในฐานข้อมูลก่อนส่งซ้ำ แล้วส่ง `X-Attempt` ตามเลขใหม่นั้น รอบลองซ้ำคง `seq` และตัวนับ G4 ไว้สำหรับการหยิบรายการใหม่
  - หาก `attempts >= 3`: ตั้ง `status = 'ERROR'`, `original_status = 'ERROR'`, `finished_at = now()` ผู้ส่งงานส่งภาพใหม่ได้เป็นรายการใหม่

### 6.5 การคำนวณ `data-state` ของ `upstream-row` บนหน้า `/telemetry`
- สำหรับแต่ละ upstream ที่ลงทะเบียนหรือเคยตอบใน `upstream_stats`:
  - `data-upstream` = ค่าเดียวกับ `X-Upstream`
  - `data-count` = `response_count` ตั้งแต่ reset ล่าสุด
  - `data-state` = `"down"` เมื่อ **(ก)** คำขอล่าสุดที่ส่งไป upstream นี้ล้มเหลว (`last_fail_at > last_ok_at` หรือไม่เคย `ok` เลยแต่มี `fail`) **หรือ (ข)** ไม่มีคำตอบจาก upstream นี้ใน 30 วินาทีล่าสุดตาม `last_response_at` ขณะที่ upstream อื่นมีคำตอบในช่วงนั้น · มิฉะนั้นเป็น `"up"`

---

## 7. ข้อกำหนดของเว็บเพื่อการตรวจ (ครบ 5 ส่วน)

### ส่วนที่ 1 · การเปิดระบบ
```bash
cd hw/app
cp .env.example .env
docker compose up -d --build
```
- หลังคำสั่งที่สามจบ `GET http://127.0.0.1:3430/api/health` ตอบ `200` พร้อม `{"status":"ok"}` ภายใน **600 วินาที** โดยไม่ต้องแก้ไฟล์ใด
- ค่าใน `hw/app/.env.example` (โหมดจำลอง):
  - `AI_MODE=mock`
  - `AI_BASE_URL=http://nginx:8080`
  - `AI_API_KEY=hw-mock-api-key`
  - `ENABLE_TEST_API=1`
  - `TEST_KEY=hw-test-key`
  - `BUG_MODE=0`
  - `MOCK_DELAY_MS=200`
  - `STUDENT_TAG=hw-0a-k2rnzj`
  - เว็บอ่าน short commit จริงของ checkout จาก Git metadata ที่ Compose ส่งให้ตอน build หรือ mount ให้อ่านตอนเริ่มระบบ
  - `VAST_INSTANCE_ID=` (ว่างในโหมด mock, ใส่ id ในโหมด GPU)
  - `TZ=Asia/Bangkok`
- ชื่อ service ใน `docker-compose.yml` ตรงตามข้อกำหนด: `web`, `db`, `nginx`, `mock-ai-0`, `mock-ai-1` (โดย `web` รัน Next.js พอร์ต `3430` และสตาร์ต Dispatcher loop ภายใน process หรือ worker พร้อมกันเพื่อไม่เพิ่มชื่อ service นอกข้อกำหนด)
- NGINX โหมดจำลองใช้ `least_conn` + Failover (`max_fails=1 fail_timeout=10s`, `proxy_next_upstream error timeout non_idempotent`) และเขียนล็อกด้วย `log_format hw` (`hw-0a-k2rnzj`) ลงไฟล์ที่ mount ออกมาที่ `hw/app/logs/nginx_access.log`
- ชุดขนาด 30 รายการประมวลผลจนได้สถานะสุดท้ายครบภายใน **60 วินาที** (ด้วย `MOCK_DELAY_MS=200` และ Dispatcher concurrency = 4–6 ใช้เวลาราว 2–3 วินาที)

### ส่วนที่ 2 · บัญชีทดสอบ
รหัสผ่านของทุกบัญชีในโหมดจำลองคือ `Hw-test-pass` (seed อัตโนมัติตอนเริ่ม `web` เมื่อฐานข้อมูลพร้อม):

| ชื่อผู้ใช้ | บทบาท (`role`) | หน่วยงาน (`unit`) | สิทธิ์ |
|---|---|---|---|
| `staff1` | `staff` (ผู้ส่งงาน) | `U1` (โซนตะวันออก) | `/submit`, `/results` (เฉพาะ `U1`) |
| `staff2` | `staff` (ผู้ส่งงาน) | `U2` (โซนตะวันตก) | `/submit`, `/results` (เฉพาะ `U2`) |
| `reviewer1` | `reviewer` (ผู้ตรวจทาน) | ทุกหน่วยงาน (`NULL`) | `/results` (ทุกหน่วย + แก้ผล), `/report` (+ CSV) |
| `admin1` | `admin` (ผู้ดูแลระบบ) | — (`NULL`) | `/telemetry` เท่านั้น |

### ส่วนที่ 3 · ตัวประมวลผลจำลองและ API สำหรับทดสอบ
- **`mock-ai-0` และ `mock-ai-1`:**
  - ใช้ API contract เดียวกับฝั่ง GPU (`GET /health`, `POST /v1/detect`, ตรวจ `Authorization: Bearer <AI_API_KEY>`)
  - หน่วงเวลา `MOCK_DELAY_MS` มิลลิวินาที (ค่าเริ่มต้น 200 ms) ต่อคำขอ
  - ตรวจชื่อไฟล์หลังตัด path และนามสกุลสุดท้าย รูปแบบอ่านเลขฐานสิบทั้งสามกลุ่มจนหมดและอนุญาตส่วนต่อท้าย เช่น `e2_d3_w1_a.jpg` ให้นับได้ 2, 3, 1 คันตามลำดับ
    1. ถ้าชื่อไฟล์มีคำว่า `poison` (case-insensitive) → ตอบ `HTTP 500` ทุกครั้ง
    2. ถ้าชื่อไฟล์มีคำว่า `fail2` (case-insensitive) → ใช้เลขความพยายาม `X-Attempt` ของรายการนั้น: รอบ 1 และ 2 ตอบ `HTTP 500`, รอบ ≥ 3 ตอบ `HTTP 200` ปกติ
    3. แยกจำนวนเครื่องจักรด้วย regex `^e([0-9]+)_d([0-9]+)_w([0-9]+)` หากไม่ตรงรูปแบบหรือค่าใดเกิน `999` ให้ใช้ค่าตั้งต้น `{"excavator": 1, "dump_truck": 1, "wheel_loader": 0}` (`e1_d1_w0`)
    4. สร้าง `raw.boxes` จำนวนตรงตาม `answer` (แต่ละกล่องมี `conf: 0.9000` ≥ `conf_threshold: 0.25`) และคืนขนาดภาพจริง
- **Test APIs** (เปิดเมื่อ `ENABLE_TEST_API=1` และตรวจ header `X-Test-Key: hw-test-key`, ถ้าไม่ตรงตอบ `403`):
  - `POST /api/test/reset`: ล้างตาราง `detections`, `overrides`, `items`, `batches`, `upstream_stats` และไฟล์อัปโหลดชั่วคราว คงบัญชีผู้ใช้ `users` และ `units`, ตั้ง `dispatcher_state` (`paused = false`, `consecutive_urgent = 0`, `next_seq = 0`) → `200 {"ok":true}`
  - `POST /api/test/dispatcher`: รับ JSON `{"paused": true}` หรือ `{"paused": false}` เพื่อหยุดหรือเปิดการหยิบงานของ Dispatcher → `200 {"paused": ...}`

### ส่วนที่ 4 · หน้าเว็บ, `data-testid` และแอตทริบิวต์ `data-*`

| หน้า | เส้นทาง | `data-testid` ที่ต้องมี | ข้อกำหนดเพิ่มเติม |
|---|---|---|---|
| เข้าสู่ระบบ | `/login` | `login-username`, `login-password`, `login-submit`, `login-error` | เมื่อรหัสผิดแสดงข้อความใน `login-error` |
| ส่งงาน | `/submit` | `submit-files` (`<input type="file" multiple>`), `submit-urgent` (checkbox), `submit-send`, `submit-error` | ผิด G1/G2/G3/G6 ปฏิเสธทั้งชุดและแสดงใน `submit-error` |
| ผล | `/results` | `result-row` (1 แถว/รายการ), ปุ่ม `override-open` ในแถว (เฉพาะ `reviewer1`) | หน้าเดียวไม่แบ่งหน้า (≥ 300 แถว), ใหม่อยู่บน |
| แก้ผล | กล่องโต้ตอบใน `/results` | `override-status` (`<select>`), `override-reason`, `override-submit`, `override-error` | เหตุผล < 10 ตัวอักษร (หลัง trim) แสดง `override-error` |
| รายงานรายวัน | `/report` | `report-date` (`<input type="date">`), `report-row` (1 แถว/หน่วย), `report-export-csv` | เปิดมาเป็นวันนี้ตาม `Asia/Bangkok` และ `total = OK + WARN + ALERT + INVALID + ERROR` นับเฉพาะสถานะสุดท้าย |
| สถานะระบบ | `/telemetry` | `telemetry-pending`, `upstream-row` (1 แถว/upstream) | อัปเดตสด (polling ทุก 2s) |
| ทุกหน้า | Footer | `build-stamp` | แสดง `STUDENT_TAG`, `AI_MODE`, short commit, เวลา UTC เซิร์ฟเวอร์ (+ Vast instance id ในโหมด GPU) |

**แอตทริบิวต์บังคับ:**
- `result-row`: `data-item` (ชื่อไฟล์เดิม) · `data-unit` (`U1`/`U2`) · `data-urgent` (`true`/`false`) · `data-status` (`QUEUED`/`PROCESSING`/`OK`/`WARN`/`ALERT`/`INVALID`/`ERROR`) · `data-original-status` · `data-seq` (เลขลำดับเริ่มที่ 1 หรือว่าง `""` เมื่อยังไม่ถูกหยิบ) · `data-attempts` (`0`–`3`) · `data-upstream` · `data-request-id`
- `report-row`: `data-unit` (`U1`/`U2`) · `data-ok-rate` (เช่น `70.0` หรือ `NA`) · `data-alert` (`red`/`none`) · `data-total` · `data-n-ok` · `data-n-warn` · `data-n-alert` · `data-n-invalid` · `data-n-error`
- `upstream-row`: `data-upstream` · `data-state` (`up`/`down`) · `data-count`
- ผู้ใช้ที่ไม่มีสิทธิ์เข้าหน้าใด ถูก redirect ไป `/login` หรือตอบ `403 Forbidden`

### ส่วนที่ 5 · การรองรับชุดทดสอบของผู้สอน (หมวด V · 22 คะแนน · K14)

| รหัส | สิ่งที่ตรวจ | กลไกที่ออกแบบรองรับ |
|---|---|---|
| **V1** | เปิดระบบ `/api/health` · ล็อกอิน 4 บัญชี · รหัสผิดไม่ได้ · ภาพปกติ `OK` | `docker-compose.yml` พอร์ต 3430 · auto-migrate + seed · `/api/auth/login` · `mock-ai` |
| **V2–V5** | ค่าขอบ 3 จุดของ R1, R2, R3, R4 | `web/lib/rules.ts` (Single Source of Truth) + อ่านขนาดภาพจริงก่อน/ระหว่างประมวลผล |
| **V6** | ลำดับความสำคัญ G7 | `INVALID > ALERT > WARN > OK` ใน `evaluateStatus()` |
| **V7** | G1 (30/31) และ G2 (5,242,880 ไบต์รับ เพิ่ม 1 ไบต์ปฏิเสธทั้งชุด) | ตรวจก่อนบันทึกแบบ atomic ใน `POST /api/submit` |
| **V8** | G3 ชุดด่วน 5 รับ / 6 ปฏิเสธ · `data-urgent` | ตรวจ `MAX_URGENT_BATCH = 5` ใน `web/lib/rules.ts` |
| **V9** | G4 หยุด Dispatcher → ปกติ 10 + ด่วน 5+5 → เปิด → เรียงตาม `data-seq` ขณะมีปกติรอ ด่วนติดกันได้ ≤ 4 และด่วนครบทั้ง 10 ก่อนปกติรายการที่ 3 | `POST /api/test/dispatcher` + serialized claim transaction ใน `dispatcher_state` |
| **V10** | G5 `fail2` สำเร็จ `attempts=3` · `poison` `ERROR` `attempts=3` · รายการอื่นในชุดได้ผลครบ | Header `X-Attempt` + loop retry สูงสุด 3 ครั้ง |
| **V11** | G6 หยุด Dispatcher → ค้าง 200 รับ · 201 ได้ 429 + `Retry-After: 60` · ด่วนยังรับ | `pg_advisory_xact_lock` + สูตร `max(60, ceil((P+n-200)/8)*60)` |
| **V12** | G8 แก้ผล: สิทธิ์ `reviewer1` · เหตุผล 9/10/11 ตัวอักษร · คง `original_status` | `[...reason.trim()].length >= 10` (Unicode code points) + append-only `overrides` |
| **V13** | G9/G10/G11 อัตราปกติ สีแดง 3 จุด (69.9/70.0/70.1) ไม่นับ `INVALID` อัปเดตหลังแก้ผล + CSV | ปัดอัตราตาม G9 เป็นหน่วย 0.1% แล้วเทียบจำนวนเต็ม `rate10 < 700` ตาม G10 + `/api/report/csv` 9 คอลัมน์ |
| **V14** | G12 RBAC (`staff2` ไม่เห็น `U1`, `admin1` ไม่ส่ง/แก้, `staff1` ไม่เห็น `/telemetry`) | `lib/access.ts` ตรวจทั้ง middleware/page และทุก API route |
| **V15** | ส่ง 30 รายการ → `upstream-row` 2 แถว `data-count > 0` + `nginx_access.log` 2 upstream | NGINX `least_conn` + `mock-ai-0`/`mock-ai-1` + `upstream_stats` |
| **V16** | `docker compose stop mock-ai-1` → รอ 10s → ส่ง 20 รายการ → ไม่ใช่ `ERROR` ครบ 20 | `proxy_next_upstream error timeout non_idempotent` + `max_fails=1 fail_timeout=10s` |
| **V17** | `BUG_MODE=1` ทำให้ผิดอย่างน้อย 3 กติกาใน R1–R4 และ G3–G6 | `web/lib/rules.ts` อ่าน `BUG_MODE` ฝังบั๊กขอบ 3 จุด (R1, R4, G3) ตาม `BUGS-SECRET.md` |

---

## 8. โครงสร้างซอร์สโค้ดเป้าหมายใต้ `hw/app/`

```text
hw/app/
├── docker-compose.yml        # web (:3430), db, nginx (:8080), mock-ai-0, mock-ai-1
├── .env.example              # AI_MODE=mock, STUDENT_TAG=hw-0a-k2rnzj, TEST_KEY=hw-test-key
├── logs/                     # mount nginx_access.log & nginx_error.log (โหมดจำลอง)
├── nginx/nginx.conf          # NGINX โหมดจำลอง (least_conn + failover + log_format hw)
├── mock-ai/server.js         # Deterministic mock server (e{E}_d{D}_w{W}, poison, fail2)
├── web/                      # Next.js 15 + TypeScript + Tailwind + Dispatcher + PostgreSQL
│   ├── db/                   # schema.sql, migrate.ts, seed.ts
│   ├── lib/                  # rules.ts (SSOT + BUG_MODE), db.ts, auth.ts, access.ts, report.ts
│   ├── dispatcher/           # index.ts (Outbox G4/G5 + upstream_stats)
│   ├── app/                  # /login, /submit, /results, /report, /telemetry, /api/*
│   ├── components/           # BuildStamp, NavBar, OverrideModal, ...
│   ├── public/logo.png       # โลโก้ SiteFleet (สร้างด้วย skill image)
│   └── tests/                # Vitest unit tests (rules, report, access)
├── ai/
│   ├── train/                # prepare_data.py, train.py (หยุดอัตโนมัติ 20 นาที), eval_val.py
│   ├── serving/              # server.py (FastAPI micro-batch), nginx.conf, nginx_c1.conf, nginx_c2.conf, cluster.sh
│   └── bench/                # eval_hidden.py, loadgen.py, failover_test.py
├── dashboard/                # Live Training Dashboard (1280x720, 4 ช่อง) + timelapse script
└── TEST.md                   # ผล smoke test และ verification โหมดจำลอง
```
