# System Design Document · ข้อตัวอย่าง B · BeanDoctor

> **โปรเจกต์:** BeanDoctor — วินิจฉัยโรคใบถั่วจากภาพ (แทร็ก B: `Qwen/Qwen3-VL-2B-Instruct` + LoRA + vLLM + NGINX)  
> **ค่าประจำข้อ:** เลขผู้สอบ `0` · `nonce = oz4hsf2zhnlildgf` · ป้ายเครื่อง `hw-0b-oz4hsf` · `SEED = 3606914778`  
> **อ้างอิง:** [spec/README.md](../../spec/README.md) · [spec/B_beandoctor.md](../../spec/B_beandoctor.md) · [REQUIREMENTS.md](REQUIREMENTS.md)

---

## 1. แผนภาพสถาปัตยกรรมและการออกแบบ (Mermaid 4 ภาพ)

### 1.1 Architecture Diagram (ระบบ 2 ฝั่ง: เครื่องเรา ↔ เครื่องที่เช่า 2× RTX 5090)

ระบบแยกเป็น 2 ฝั่งที่สื่อสารกันด้วย HTTP โดยตรง (**ไม่มี message broker**): ฝั่งเครื่องเราเก็บฐานข้อมูล, Outbox, และกติกาธุรกิจทั้งหมด ส่วนฝั่ง GPU (หรือโหมดจำลอง `mock-ai-0`/`mock-ai-1`) คืนเฉพาะผลทำนายดิบจากโมเดลผ่าน NGINX `least_conn`

```mermaid
flowchart LR
    subgraph Local["เครื่องเรา (Docker Compose · โหมดจำลองและโหมดจริง)"]
        U["ผู้ใช้ 3 บทบาท (Browser)"]
        W["Next.js Web App :3430 · Auth · Submit · Rules R1-R4 · Results · Report · Telemetry"]
        PG[("PostgreSQL 16 · Users · Batches · Outbox Items · Overrides · Stats")]
        D["Dispatcher Worker · G4 4:1 · G5 Retry 3x · Logprobs Parser"]
        U -->|HTTP :3430| W
        W <-->|SQL + Atomic Tx| PG
        D <-->|FOR UPDATE SKIP LOCKED| PG
    end

    subgraph MockMode["โหมดจำลอง (AI_MODE=mock · ใน Docker Compose เดียวกัน)"]
        MN["NGINX 1.27 :8080 · least_conn + Failover + log_format hw"]
        M0["mock-ai-0 :8001 · Deterministic Mock"]
        M1["mock-ai-1 :8002 · Deterministic Mock"]
        MN -->|least_conn| M0
        MN -->|least_conn| M1
    end

    subgraph GpuNode["เครื่องที่เช่า 1 โหนด x 2 RTX 5090 (AI_MODE=gpu)"]
        GN["NGINX 1.27 :8080 · Bearer Auth · least_conn · Passive Failover"]
        V0["vLLM Replica GPU 0 · 127.0.0.1:8001 (CUDA 0) · Qwen3-VL-2B + LoRA"]
        V1["vLLM Replica GPU 1 · 127.0.0.1:8002 (CUDA 1) · Qwen3-VL-2B + LoRA"]
        GN -->|least_conn + proxy_buffering off| V0
        GN -->|least_conn + proxy_buffering off| V1
    end

    D -->|"HTTP POST /v1/chat/completions (AI_MODE=mock)"| MN
    D -->|"HTTP POST /v1/chat/completions + Bearer Key (AI_MODE=gpu)"| GN
```

---

### 1.2 Entity-Relationship Diagram (PostgreSQL Schema)

ฐานข้อมูลเก็บผู้ใช้, session, ชุดงาน (`batches`), รายการภาพที่ทำหน้าที่เป็น Outbox ในตัว (`items`), ประวัติการแก้สถานะ (`item_overrides`), สถิติสุขภาพของ upstream (`upstream_stats`), และสถานะระบบ (`system_state`)

```mermaid
erDiagram
    USERS ||--o{ SESSIONS : "has"
    USERS ||--o{ BATCHES : "submits"
    USERS ||--o{ ITEM_OVERRIDES : "overrides"
    BATCHES ||--|{ ITEMS : "contains"
    ITEMS ||--o{ ITEM_OVERRIDES : "has_history"

    USERS {
        uuid id PK
        text username UK
        text password_hash
        text display_name
        text role "staff | reviewer | admin"
        text unit "U1 | U2 | NULL"
    }

    SESSIONS {
        text token PK
        uuid user_id FK
        timestamptz expires_at
    }

    BATCHES {
        uuid id PK
        uuid submitted_by FK
        text unit "U1 | U2"
        boolean urgent
        integer item_count
        timestamptz created_at
    }

    ITEMS {
        uuid id PK
        uuid batch_id FK
        text unit "U1 | U2"
        boolean urgent
        bigint enqueue_order UK "Order accepted into the outbox"
        text file_name
        text file_path
        text mime_type
        integer size_bytes
        integer width_px
        integer height_px
        integer short_side_px
        text status "QUEUED | PROCESSING | OK | WARN | ALERT | INVALID | ERROR"
        text original_status "NULL until first final status"
        bigint dispatch_seq "First pickup seq starting at 1"
        integer attempts "0..3"
        text pred_label "angular_leaf_spot | bean_rust | healthy | NULL"
        integer conf_pct "0..100 | NULL"
        text advice_th
        integer advice_len
        jsonb raw_response
        text x_upstream
        text request_id
        text error_message
        timestamptz created_at
        timestamptz completed_at
    }

    ITEM_OVERRIDES {
        uuid id PK
        uuid item_id FK
        text prev_status
        text new_status
        text reason
        uuid overridden_by FK
        timestamptz created_at
    }

    UPSTREAM_STATS {
        text upstream PK "Same value as X-Upstream"
        integer response_count
        timestamptz last_response_at
        integer ok_count
        integer err_count
        boolean last_ok
        timestamptz last_ok_at
        timestamptz last_err_at
        timestamptz updated_at
    }

    SYSTEM_STATE {
        text key PK "dispatcher_paused | urgent_streak | last_dispatch_seq | vast_instance_id"
        text value
        timestamptz updated_at
    }
```

---

### 1.3 Sequence Diagram (เส้นทางของชุดภาพ 1 ชุด ตั้งแต่ส่งจนดูผลและรายงาน)

```mermaid
sequenceDiagram
    actor Staff as "ผู้ส่งงาน (staff1 / staff2)"
    participant Web as "Next.js Web (:3430)"
    participant DB as "PostgreSQL Outbox"
    participant Disp as "Dispatcher"
    participant Nginx as "NGINX least_conn (:8080)"
    participant AI as "vLLM (GPU 0/1) หรือ mock-ai-0/1"

    actor Reviewer as หัวหน้าฝ่ายวิชาการ

    Staff->>Web: "1. POST /api/batches (files[], urgent)"
    Web->>Web: "2. ตรวจสิทธิ์ G12, G1 (1-30), G2 (JPG/PNG <= 5MB), G3 (urgent <= 5), อ่าน S=min(w,h)"
    Web->>DB: "3. Tx LOCK batches/items -> ตรวจ G6 (P + n <= 200 หรือ 429 + Retry-After)"
    DB-->>Web: "บันทึก batches + items (QUEUED)"
    Web-->>Staff: "201 Created (รับทั้งชุด)"

    loop "วนจนกว่า Outbox ว่าง (เมื่อ dispatcher_paused = false)"
        Disp->>DB: "4. Tx Advisory Lock -> หยิบ 1 แถวตาม G4 (ด่วน 4 : ปกติ 1) + กำหนด seq ครั้งแรก -> PROCESSING"
        Disp->>Nginx: "5. POST /v1/chat/completions + Authorization Bearer + image base64"
        Nginx->>AI: "6. least_conn (passive failover หาก upstream ล่ม)"
        AI-->>Nginx: "JSON {label, advice_th} + token logprobs"
        Nginx-->>Disp: "7. Response + X-Request-Id + X-Upstream"
        alt "HTTP 200 และแปลง JSON/label สำเร็จ"
            Disp->>Disp: "8. คำนวณ conf_pct, advice_len -> ตัดสิน R1-R4 & G7"
            Disp->>DB: "9. บันทึก status, original_status, raw, x_upstream, request_id + อัปเดต upstream_stats"
        else "HTTP != 200 หรือ timeout > 60s หรือ JSON/label ผิด"
            Disp->>DB: "10. G5: attempts < 3 -> คืน QUEUED | attempts == 3 -> ERROR (answer=null)"
        end
    end

    Staff->>Web: "11. เปิด /results (ดูภาพ + คลาส + คำแนะนำ + สถานะ)"
    Web->>DB: "SELECT items WHERE unit = user.unit ORDER BY created_at DESC"
    DB-->>Web: "รายการทั้งหมดในหน้าเดียว"
    Web-->>Staff: "แสดง result-row พร้อม data-* ครบ"
    Reviewer->>Web: เปิด /report สำหรับวันที่ส่งตาม Asia/Bangkok
    Web->>DB: รวมสถานะล่าสุดของรายการที่เสร็จแล้วแยกตามอำเภอ
    Web-->>Reviewer: ยอดรายวันและอัตราปกติของแต่ละอำเภอ
```

---

### 1.4 State Diagram (วงจรชีวิตสถานะของ 1 รายการ)

```mermaid
stateDiagram-v2
    [*] --> QUEUED : รับทั้งชุดตาม G1–G3 และ G6
    QUEUED --> PROCESSING : หยิบตาม G4 และเพิ่ม attempts
    PROCESSING --> QUEUED : ล้มเหลวครั้งที่ 1 หรือ 2 คง seq เดิม
    PROCESSING --> ERROR : ล้มเหลวครั้งที่ 3 เก็บ answer เป็น null
    PROCESSING --> INVALID : R4 ด้านสั้นต่ำกว่า 100 px
    PROCESSING --> ALERT : ภาพผ่าน R4 และพบโรคที่ความมั่นใจตั้งแต่ 80
    PROCESSING --> WARN : ภาพผ่าน R4 และมีเงื่อนไขเตือนโดยไม่มี ALERT
    PROCESSING --> OK : ภาพผ่าน R4 ใบปกติมั่นใจตั้งแต่ 60 และคำแนะนำยาว 20–200
    WARN --> OK : ตัวอย่าง G8 ผู้ตรวจทานแก้ผลพร้อมเหตุผลอย่างน้อย 10 ตัวอักษร
    note right of OK : รายงานใช้สถานะล่าสุดและเก็บผลแรกใน data-original-status
```

---

## 2. API Contract ระหว่าง Dispatcher ↔ NGINX

ฝั่ง Dispatcher เรียก NGINX ด้วยมาตรฐาน OpenAI Chat Completions API ของ vLLM ชุดเดียวกันทั้งโหมด GPU (`AI_MODE=gpu`) และโหมดจำลอง (`AI_MODE=mock`)

### 2.1 Endpoints ที่ NGINX เปิดบนพอร์ต `8080`

| Method & Path | การยืนยันตัวตน | หน้าที่ |
|---|---|---|
| `POST /v1/chat/completions` | ต้องมี `Authorization: Bearer <AI_API_KEY>` (ไม่มี/ผิด → `401`) | ส่งภาพใบถั่ว 1 ภาพเพื่อรับ JSON `{label, advice_th}` + `logprobs` |
| `GET /v1/models` | ต้องมี `Authorization: Bearer <AI_API_KEY>` | ตรวจความพร้อมของ upstream vLLM / mock-ai |
| `GET /lb-health` | ต้องมี `Authorization: Bearer <AI_API_KEY>` | ตรวจว่า NGINX ทำงานอยู่ (`200 {"status":"ok",...}`) |

### 2.2 Request Contract (`POST /v1/chat/completions`)

**Headers:**
- `Content-Type: application/json`
- `Authorization: Bearer <AI_API_KEY>`
- `X-Item-Id: <uuid>` (สำหรับติดตามตัวรายการในโหมดจำลอง เช่น นับจำนวนครั้งของ `fail2`; vLLM เพิกเฉยอย่างปลอดภัย)
- `X-Item-Filename: <original_filename>` (ให้ `mock-ai-0`/`mock-ai-1` ใช้จับคู่ชื่อไฟล์ตามกติกาจำลอง; vLLM เพิกเฉยอย่างปลอดภัย)
- `X-Item-Attempt: <1|2|3>` (จำนวนครั้งปัจจุบันสำหรับการทดสอบ `fail2`)

**JSON Body (ใช้ prompt และพารามิเตอร์เดียวกันทั้ง Baseline, Trained, และ Serving):**
```json
{
  "model": "<AI_MODEL เช่น beandoctor-vlm>",
  "temperature": 0,
  "max_tokens": 128,
  "logprobs": true,
  "top_logprobs": 1,
  "messages": [
    {
      "role": "system",
      "content": "คุณคือผู้เชี่ยวชาญวินิจฉัยโรคใบถั่วของสหกรณ์ ตอบเป็น JSON 1 ก้อนเท่านั้น ห้ามมีข้อความอื่น รูปแบบ: {\"label\":\"angular_leaf_spot|bean_rust|healthy\",\"advice_th\":\"คำแนะนำสั้นภาษาไทย 20-200 ตัวอักษร\"}"
    },
    {
      "role": "user",
      "content": [
        { "type": "image_url", "image_url": { "url": "data:image/jpeg;base64,..." } },
        { "type": "text", "text": "วินิจฉัยภาพใบถั่วนี้และตอบเป็น JSON ที่มีคีย์ label และ advice_th เท่านั้น" }
      ]
    }
  ]
}
```

### 2.3 Response Contract จาก NGINX

**Response Headers (NGINX แนบทุกคำขอด้วย `always`):**
- `X-Request-Id`: ค่า `$request_id` ความยาว 32 ตัวอักษรฐาน 16 ที่ NGINX สร้าง
- `X-Upstream`: ค่า `$upstream_addr` (เช่น `127.0.0.1:8001` หรือ `127.0.0.1:8002` ในโหมด GPU, หรือ IP:port ของ `mock-ai-0`/`mock-ai-1` ในโหมดจำลอง)

**Response Body (HTTP 200):**
```json
{
  "id": "chatcmpl-...",
  "model": "beandoctor-vlm",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "{\"label\":\"bean_rust\",\"advice_th\":\"ถ่ายภาพบริเวณที่สงสัยราสนิมให้เห็นชัด\"}"
      },
      "logprobs": {
        "content": [
          { "token": "{\"label\":\"", "logprob": -0.0001 },
          { "token": "bean", "logprob": -0.0812 },
          { "token": "_rust", "logprob": -0.0753 },
          { "token": "\",\"advice_th\":\"...", "logprob": -0.0120 }
        ]
      }
    }
  ],
  "usage": { "prompt_tokens": 312, "completion_tokens": 24, "total_tokens": 336 }
}
```

### 2.4 การแปลงคำตอบและการดึง `logprobs` ของช่อง `label`

1. ตัดข้อความจาก `choices[0].message.content` (รองรับ JSON object ก้อนเดียว) และแปลงด้วย `JSON.parse`
2. ตรวจสอบ schema: ต้องเป็น object ที่มีคีย์ `label` (string อยู่ใน `{angular_leaf_spot, bean_rust, healthy}`) และ `advice_th` (string) หากผิดข้อใดถือว่า `answer = null` (เข้ากติกา retry ของ G5)
3. **การดึง token `logprobs` เฉพาะค่าของ `label`**:
   - ต่อสตริง `token` จาก `choices[0].logprobs.content` ทีละตัวพร้อมบันทึกช่วง offset `[start, end)` ของแต่ละ token
   - หาตำแหน่งสตริงค่า `"label"` ในข้อความที่ต่อได้ด้วย regex `/"label"\s*:\s*"([^"]+)"/` เพื่อหาช่วง `[valStart, valEnd)` ของเฉพาะค่าคลาส (ไม่รวมเครื่องหมายคำพูด `"` หรือคีย์ `"label"`)
   - คัดเลือกทุก token ที่ช่วง `[start, end)` ซ้อนทับภายใน `[valStart, valEnd)` เก็บเป็นรายการ `raw.logprobs = [{token, logprob}, ...]` (กรณีไม่มี `logprobs` ในคำตอบถือว่าผิดรูปแบบ)
   - คำนวณ `conf = Math.exp(sum(logprob))` และ `conf_pct = Math.max(0, Math.min(100, Math.floor(conf * 100)))` (จำนวนเต็ม `0–100`)
4. **ความยาวคำแนะนำ**: `advice_len = Array.from(advice_th.trim()).length` (นับ Unicode code point หลังตัดช่องว่างหัวท้าย)
5. **ด้านสั้นของภาพ**: `short_side_px = Math.min(width_px, height_px)` คำนวณจาก header ของไฟล์ JPG/PNG ต้นฉบับตั้งแต่ตอนอัปโหลด

### 2.5 รูปแบบล็อก NGINX (ใช้เหมือนกันทั้งโหมด GPU และโหมดจำลอง)

```nginx
log_format hw '$request_id|$msec|$upstream_addr|$upstream_response_time|$request_time|$status|$request_method|$uri|hw-0b-oz4hsf';
access_log /root/hw/results/serving/nginx_access.log hw;   # โหมดจำลองใช้ /var/log/nginx/nginx_access.log -> mount ที่ hw/app/logs/nginx_access.log
error_log  /root/hw/results/serving/nginx_error.log warn;
add_header X-Request-Id $request_id always;
add_header X-Upstream   $upstream_addr always;
```

- **พอร์ต upstream โหมด GPU (ตายตัวตามแทร็ก B):** GPU 0 = `127.0.0.1:8001` (`CUDA_VISIBLE_DEVICES=0`) · GPU 1 = `127.0.0.1:8002` (`CUDA_VISIBLE_DEVICES=1`)
- **การตั้งค่า Failover โหมด GPU (`c3`):** `least_conn`, `proxy_buffering off`, `max_fails=1 fail_timeout=30s`, `proxy_connect_timeout 2s`, `proxy_read_timeout 60s`, `proxy_next_upstream error timeout http_502 http_503 http_504 non_idempotent`

---

## 3. การออกแบบ Outbox และ Dispatcher สำหรับ G3, G4, G5, G6

### 3.1 การรับชุดงานแบบ Atomic (G1, G2, G3, G6)

เมื่อ `POST /api/batches` ได้รับคำขอจาก `staff1` (`U1`) หรือ `staff2` (`U2`):
1. **ตรวจเบื้องต้นก่อนเปิดธุรกรรมฐานข้อมูล**:
   - **G1**: จำนวนไฟล์ต้องอยู่ในช่วง `1..30` (หาก `0` หรือ `> 30` → HTTP `422` ปฏิเสธทั้งชุด)
   - **G2**: ตรวจ magic bytes ของทุกไฟล์ต้องเป็น JPG (`FF D8 FF`) หรือ PNG (`89 50 4E 47 0D 0A 1A 0A`) และขนาดแต่ละไฟล์ `<= 5 * 1024 * 1024` ไบต์ (`5,242,880`) พร้อมอ่าน `width_px`, `height_px` จริงจากไฟล์เพื่อคำนวณ `short_side_px = min(w, h)` (มีไฟล์ใดผิด → HTTP `422` ปฏิเสธทั้งชุด)
   - **G3**: หาก `urgent = true` จำนวนไฟล์ต้อง `<= 5` (หาก `> 5` → HTTP `422` ปฏิเสธทั้งชุด) *(ใน `BUG_MODE=1` BUG-03 ตรวจ `< 5` ทำให้ขนาด 5 ถูกปฏิเสธ)*
2. **เปิดธุรกรรม PostgreSQL (`BEGIN`) เพื่อตรวจ G6 และเขียน Outbox แบบ Atomic**:
   - `LOCK TABLE batches, items IN SHARE ROW EXCLUSIVE MODE` เพื่อป้องกัน race condition เมื่อส่งพร้อมกันหลายคำขอ
   - **G6 (เฉพาะชุดปกติ `urgent = false`)**:
     - นับ `P = SELECT count(*) FROM items WHERE urgent = false AND status IN ('QUEUED', 'PROCESSING')`
     - หาก `P + n > 200`: คำนวณ `retryAfter = Math.max(60, Math.ceil((P + n - 200) / 8) * 60)` → `ROLLBACK`, ลบไฟล์ที่เพิ่งเขียน, ตอบ HTTP `429` พร้อม header `Retry-After: <retryAfter>` และ JSON ข้อความผิดพลาด
     - ชุดด่วน (`urgent = true`) ข้ามการตรวจ G6 และไม่ถูกนับรวมใน `P`
   - ผ่านทุกเงื่อนไข → `INSERT INTO batches` + `INSERT INTO items` (สถานะ `QUEUED`, `attempts = 0`, `dispatch_seq = NULL`) ตามลำดับไฟล์ในชุด ให้ฐานข้อมูลออกเลข `enqueue_order` เพิ่มขึ้นระหว่างถือ lock นี้ → `COMMIT` → ตอบ `201`

### 3.2 การหยิบงานจาก Outbox ตามลำดับ 4 : 1 (G4)

Dispatcher ทำงานเป็น worker pool (4 concurrent HTTP requests เพื่อให้ชุด 30 รายการในโหมดจำลองเสร็จใน ~2 วินาที) โดยแยกขั้นตอน **Pick (Serialized ใน DB Tx)** ออกจาก **Invoke AI (Concurrent HTTP)**:

1. เปิดธุรกรรมสั้นและรับ `pg_advisory_xact_lock(42001)` ทุก worker รวมถึง API หยุด/เปิด Dispatcher ใช้ lock เดียวกัน หาก `dispatcher_paused = true` จบธุรกรรมโดยไม่หยิบงาน
2. เลือกแถว `QUEUED` ด้วย `FOR UPDATE SKIP LOCKED`
   - ถ้ามีแถวรอลองซ้ำ (`dispatch_seq IS NOT NULL`) ให้ส่งครั้งถัดไปตาม seq เดิม เฉพาะการหยิบครั้งแรกเท่านั้นที่ใช้วัด G4 และเปลี่ยนตัวนับลำดับ
   - สำหรับแถวที่ยังไม่เคยหยิบ ให้เลือกด่วนก่อน ยกเว้นเมื่อมีปกติรอและ `urgent_streak >= 4` ให้เลือกปกติ ถ้าคิวที่เลือกว่างให้หยิบจากอีกคิว ในแต่ละคิวเลือก `ORDER BY enqueue_order ASC` เพื่อรักษา FIFO แม้หลายไฟล์ในชุดเดียวกันมีเวลารับเท่ากัน
   - เมื่อหยิบด่วนครั้งแรกให้เพิ่ม `urgent_streak` เมื่อหยิบปกติให้ตั้งเป็น 0 จึงหยิบด่วนต่อเนื่องได้ตราบที่ไม่มีปกติรอ
   - เมื่อหยิบครั้งแรกให้เพิ่ม `system_state['last_dispatch_seq']` จากค่าเริ่มต้น 0 ทีละ 1 แล้วใช้ค่านั้นเป็น `dispatch_seq` บันทึกตัวนับและรายการในธุรกรรมเดียวกันเพื่อให้ rollback พร้อมกัน เมื่อหยิบซ้ำให้คงเลขเดิม
   - ตั้ง `status = 'PROCESSING'` และเพิ่ม `attempts` หนึ่งครั้งก่อนส่ง HTTP
3. `COMMIT` แล้วส่ง HTTP ไปยัง NGINX ทันที

### 3.3 การลองซ้ำ 3 ครั้งและอัปเดต Telemetry (G5)

- เรียก `POST ${AI_BASE_URL}/v1/chat/completions` โดยจับเวลาจนอ่านคำตอบครบ รับผลที่จบภายใน 60 วินาที ถ้าเกินกำหนดให้ยกเลิกคำขอและนับเป็นความล้มเหลวของครั้งนั้น
- เมื่อได้คำตอบจาก NGINX:
  - อ่าน `X-Upstream` (ถ้ามีค่าหลายตัวจาก NGINX failover คั่นด้วยจุลภาค เช่น `127.0.0.1:8002, 127.0.0.1:8001` ให้บันทึกค่าที่ได้รับและนับสถิติ upstream ตัวสุดท้ายที่ตอบสำเร็จ และบันทึก upstream ที่ล้มเหลวก่อนหน้าเป็น error)
  - อ่าน `X-Request-Id` จาก header โดยตรง (ห้ามสร้างเอง)
- **กรณีสำเร็จ (HTTP 200 + แปลง JSON/label/logprobs ผ่าน)**:
  - คำนวณ `conf_pct`, `advice_len` และประเมินกติกา R1–R4 + G7 ด้วย `web/lib/rules.ts`
  - บันทึก `status`, `original_status = status`, `pred_label`, `conf_pct`, `advice_th`, `advice_len`, `raw_response`, `x_upstream`, `request_id`, `completed_at = now()`
  - อัปเดต `upstream_stats`: `ok_count = ok_count + 1`, `last_ok = true`, `last_ok_at = now()`
- **กรณีล้มเหลว (HTTP ≠ 200, timeout > 60s, เครือข่ายล้ม, JSON เสีย, หรือ `label` นอก 3 ค่า)**:
  - อัปเดต `upstream_stats` (หากทราบ upstream): `err_count = err_count + 1`, `last_ok = false`, `last_err_at = now()`
  - ถ้า `attempts < 3`: ตั้ง `status = 'QUEUED'`, `error_message = reason` (คง `dispatch_seq`, `attempts`, `created_at` เดิมเพื่อให้ลองซ้ำ)
  - ถ้า `attempts >= 3`: ตั้ง `status = 'ERROR'`, `original_status = 'ERROR'`, `pred_label = NULL`, `conf_pct = NULL`, `raw_response = ...`, `x_upstream`, `request_id`, `completed_at = now()` และหยุดไม่ส่งครั้งที่ 4 ผู้ส่งงานส่งภาพนั้นใหม่จาก `/submit` เป็นรายการใหม่ได้

### 3.4 นิยามสถานะ `up` / `down` ของหน้า `/telemetry`

แสดงหนึ่งแถวต่อ upstream ที่กำหนดไว้ แม้ยังไม่มีคำตอบ ให้เริ่ม `response_count = 0` และ `last_ok = NULL`

- เมื่อได้รับ HTTP response จาก upstream ให้เพิ่ม `response_count` และเก็บเวลาใน `last_response_at` รวมถึงคำตอบที่เป็น HTTP error ส่วนการเชื่อมต่อที่ล้มเหลวก่อนมีคำตอบบันทึกว่าเรียกล้มเหลวโดยคงจำนวนคำตอบเดิม
- `data-state="down"` เมื่อคำขอล่าสุดไป upstream นั้นล้มเหลว หรือ upstream นั้นไม่มีคำตอบในช่วง 30 วินาทีล่าสุดขณะที่ upstream อื่นมีคำตอบในช่วงเดียวกัน กรณีอื่นแสดง `up`
- `data-count` แสดง `response_count` นับตั้งแต่ reset ตามส่วนที่ 3

---

## 4. ข้อกำหนดของเว็บเพื่อการตรวจ (ครบทั้ง 5 ส่วน)

> นำมาจาก [spec/README.md §ข้อกำหนดของเว็บเพื่อการตรวจ](../../spec/README.md#ข้อกำหนดของเว็บเพื่อการตรวจ) และปรับรายละเอียดเฉพาะข้อตัวอย่าง B · BeanDoctor

### ส่วนที่ 1 · การเปิดระบบ

ชุดทดสอบอัตโนมัติจะเปิดระบบด้วยคำสั่ง 3 บรรทัดโดยไม่แก้ไขไฟล์ใด:

```bash
cd hw/app
cp .env.example .env
docker compose up -d --build
```

- หลังคำสั่งที่ 3 จบ `GET http://127.0.0.1:3430/api/health` ต้องตอบ HTTP `200` พร้อม `{"status":"ok"}` ภายใน **600 วินาที**
- ค่าเริ่มต้นใน `hw/app/.env.example` (โหมดจำลอง):
  - `AI_MODE=mock`
  - `AI_BASE_URL=http://nginx:8080`
  - `AI_API_KEY=hw-mock-key`
  - `AI_MODEL=beandoctor-vlm`
  - `ENABLE_TEST_API=1`
  - `TEST_KEY=hw-test-key`
  - `BUG_MODE=0`
  - `MOCK_DELAY_MS=200`
  - `STUDENT_TAG=hw-0b-oz4hsf`
- ชื่อ service ใน `hw/app/docker-compose.yml` ต้องใช้ชื่อตายตัว: **`web` · `db` · `nginx` · `mock-ai-0` · `mock-ai-1`** (Dispatcher รันในโปรเซสเดียวกับ `web` หรือ entrypoint ของ `web` เพื่อให้โครง service ตรงตามข้อกำหนดเป๊ะ)
- NGINX ของโหมดจำลองใช้ `least_conn` + Passive Failover และ `log_format hw` ป้าย `hw-0b-oz4hsf` เขียนล็อกออกมาที่ `hw/app/logs/nginx_access.log` (bind mount)
- ชุดขนาด 30 รายการต้องได้สถานะสุดท้ายครบภายใน **60 วินาที**

### ส่วนที่ 2 · บัญชีทดสอบ

รหัสผ่านของทุกบัญชีในโหมดจำลองคือ **`Hw-test-pass`** (seed อัตโนมัติในฐานข้อมูลและคงไว้เมื่อเรียก `POST /api/test/reset`):

| ชื่อผู้ใช้ | บทบาท | หน่วยงาน | สิทธิ์ |
|---|---|---|---|
| `staff1` | ผู้ส่งงาน (`staff`) | `U1` (อำเภอเหนือ) | ส่งงาน `/submit` และดูผล `/results` ของ `U1` เท่านั้น |
| `staff2` | ผู้ส่งงาน (`staff`) | `U2` (อำเภอใต้) | ส่งงาน `/submit` และดูผล `/results` ของ `U2` เท่านั้น |
| `reviewer1` | ผู้ตรวจทาน (`reviewer`) | ทุกหน่วยงาน (`U1`, `U2`) | ดูผล `/results` ทุกอำเภอ, แก้ผลตาม G8, ดูรายงาน `/report` และส่งออก CSV |
| `admin1` | ผู้ดูแลระบบ (`admin`) | — | ดูหน้า `/telemetry` อย่างเดียว |

### ส่วนที่ 3 · ตัวประมวลผลจำลองและ API สำหรับทดสอบ

**กติกาของ `mock-ai-0` และ `mock-ai-1`** (หน่วงเวลา `MOCK_DELAY_MS` มิลลิวินาทีต่อคำขอ ใช้ API contract เดียวกับ vLLM):
1. ตรวจชื่อไฟล์ตามลำดับ:
   - พบคำว่า `poison` (ไม่สนตัวพิมพ์เล็ก/ใหญ่) → ตอบ HTTP `500` ทันทีทุกครั้ง
   - พบคำว่า `fail2` และเป็นครั้งที่ `1` หรือ `2` ของรายการนั้น → ตอบ HTTP `500` ทันที; ครั้งที่ `3` ดำเนินการต่อตามข้อถัดไป
2. ตัดนามสกุลไฟล์ แปลงชื่อเป็นตัวพิมพ์เล็ก แล้วจับคู่ตามลำดับ:
   1. `badjson` หรือขึ้นต้นด้วย `badjson_` → ตอบ HTTP `200` พร้อมเนื้อหา JSON ปิดวงเล็บไม่ครบ `{"label":"healthy"`
   2. `badlabel` หรือขึ้นต้นด้วย `badlabel_` → ตอบ HTTP `200` พร้อม `{"label":"other","advice_th":"คำแนะนำจำลอง other"}`
   3. จับคู่ regex `^(als|rust|ok)([0-9]{1,3})(?:_len([0-9]+))?(?:_.*)?$` เมื่อ `0 <= conf <= 100`:
      - `als` → `angular_leaf_spot`, `rust` → `bean_rust`, `ok` → `healthy`
      - สร้าง `raw.logprobs`: token แรกของค่า `label` มี `logprob = ln((conf + 0.5) / 100)` เมื่อ `conf < 100` หรือ `0.0` เมื่อ `conf = 100`, token ที่เหลือใช้ `0.0` (ทำให้ `floor(100 * exp(sum(logprob))) === conf`)
      - ไม่ระบุ `_len<N>`: `advice_th = "คำแนะนำจำลอง <label>"` (ได้ `advice_len` = 30 สำหรับ `als`, 22 สำหรับ `rust`, 20 สำหรับ `ok`)
      - ระบุ `_len<N>`: `advice_th = " " + "ก".repeat(N) + " "` (หลัง trim ได้ `advice_len = N`)
   4. กรณีอื่นทั้งหมด (รวม `conf > 100` หรือชื่อทั่วไปเช่น `leaf.png`) → ใช้ค่าตั้งต้น `ok90` (`healthy`, `conf_pct = 90`, `advice_th = "คำแนะนำจำลอง healthy"`)
3. ด้านสั้น `S` ไม่ได้อยู่ในชื่อไฟล์ เว็บอ่านจากไฟล์ภาพจริงที่อัปโหลดทุกครั้ง

**Test API** (เปิดเมื่อ `ENABLE_TEST_API=1` และตรวจ header `X-Test-Key: hw-test-key` ไม่เช่นนั้นตอบ `403`/`404`):

| API | พฤติกรรม |
|---|---|
| `POST /api/test/reset` | หยุดหยิบงานและรอคำขอที่ส่งแล้วจบก่อนล้างชุดงาน รายการ ประวัติแก้ไข และยอดรายงาน รีเซ็ตสถิติของ upstream ทั้งสอง คงบัญชีผู้ใช้ทั้ง 4 แล้วตั้ง `dispatcher_paused = false`, `urgent_streak = 0`, `last_dispatch_seq = 0` เลขหยิบครั้งถัดไปคือ 1 |
| `POST /api/test/dispatcher` | รับ body `{"paused": true}` หรือ `{"paused": false}` เพื่อหยุดหรือเปิดการทำงานของ Dispatcher (ใช้ทดสอบ G4 และ G6) |

### ส่วนที่ 4 · หน้าเว็บ, `data-testid` และ `data-*` Attributes

| หน้า | เส้นทาง | `data-testid` ที่ต้องมี |
|---|---|---|
| เข้าสู่ระบบ | `/login` | `login-username` · `login-password` · `login-submit` · `login-error` |
| ส่งงาน | `/submit` | `submit-files` (`<input type="file" multiple>`) · `submit-urgent` (`<input type="checkbox">`) · `submit-send` · `submit-error` |
| ผล | `/results` | `result-row` (1 แถวต่อ 1 รายการ) · ปุ่ม `override-open` ในแถว (แสดงเฉพาะ `reviewer1`) |
| แก้ผล | กล่องโต้ตอบ | `override-status` (`<select>`) · `override-reason` · `override-submit` · `override-error` |
| รายงานรายวัน | `/report` | `report-date` (`<input type="date">`) · `report-row` (1 แถวต่อ 1 หน่วยงาน) · `report-export-csv` |
| สถานะระบบ | `/telemetry` | `telemetry-pending` (จำนวนรายการปกติ `QUEUED` + `PROCESSING`) · `upstream-row` (1 แถวต่อ 1 upstream) |
| ทุกหน้า | ท้ายหน้า | `build-stamp` แสดง `STUDENT_TAG` (`hw-0b-oz4hsf`) · `AI_MODE` · รหัส commit แบบสั้น · เวลา UTC ของเซิร์ฟเวอร์ (และ Vast.ai instance id เมื่ออยู่ในโหมด GPU) |

**แอตทริบิวต์บังคับ:**

| องค์ประกอบ | แอตทริบิวต์ที่ต้องมีครบ |
|---|---|
| `result-row` | `data-item` (ชื่อไฟล์) · `data-unit` (`U1`/`U2`) · `data-urgent` (`true`/`false`) · `data-status` · `data-original-status` · `data-seq` (เลขลำดับการหยิบครั้งแรกเริ่มที่ 1 เพิ่มทีละ 1 ทั้งระบบ ว่างเมื่อยังไม่ถูกหยิบ) · `data-attempts` (`0`–`3`) · `data-upstream` · `data-request-id` |
| `report-row` | `data-unit` (`U1`/`U2`) · `data-ok-rate` (เช่น `60.0` หรือ `NA`) · `data-alert` (`red`/`none`) · `data-total` · `data-n-ok` · `data-n-warn` · `data-n-alert` · `data-n-invalid` · `data-n-error` |
| `upstream-row` | `data-upstream` (ค่าเดียวกับ `X-Upstream`) · `data-state` (`up`/`down`) · `data-count` (จำนวนคำตอบที่ได้จาก upstream นี้ตั้งแต่ reset) |

**พฤติกรรมบังคับเพิ่มเติม:**
- `/results` แสดงทุกรายการที่ผู้ใช้มีสิทธิ์เห็นในหน้าเดียว **ไม่แบ่งหน้า** (รองรับอย่างน้อย 300 แถว) เรียงรายการใหม่อยู่ด้านบน
- `/report` เปิดมาเป็นวันที่ปัจจุบันตามเวลา `Asia/Bangkok`; `total = ok + warn + alert + invalid + error` (เฉพาะรายการที่ได้สถานะสุดท้ายแล้ว)
- คำขอที่ถูกปฏิเสธต้องแสดงข้อความใน `submit-error` หรือ `override-error` และ **ไม่บันทึกรายการใดในชุดนั้น**; การปฏิเสธตาม G6 ต้องตอบ HTTP `429` พร้อม header `Retry-After`
- ผู้ใช้ที่ไม่มีสิทธิ์เข้าหน้าใดต้องถูกพากลับ `/login` หรือได้รหัส `403`

### ส่วนที่ 5 · สิ่งที่ชุดทดสอบของผู้สอนตรวจ (หมวด V · 22 คะแนน · K14)

| รหัส | สิ่งที่ชุดทดสอบตรวจ | กติกา | คะแนน |
|---|---|---|---:|
| **V1** | เปิดระบบได้ · `/api/health` ตอบ 200 · ล็อกอินครบ 4 บัญชี · รหัสผิดเข้าไม่ได้ · รายการปกติได้ `OK` | — | 1 |
| **V2** | ค่าขอบ 3 จุดของโรคใบจุดเหลี่ยม (`als79`/`als80`/`als81`) และราสนิม (`rust79`/`rust80`/`rust81`) | R1 | 2 |
| **V3** | ค่าขอบ 3 จุดของใบปกติ (`ok59`/`ok60`/`ok61`) | R2 | 2 |
| **V4** | ค่าขอบ 3 จุดของความยาวคำแนะนำเส้นล่าง (`19`/`20`/`21`) และเส้นบน (`199`/`200`/`201`) | R3 | 2 |
| **V5** | ค่าขอบ 3 จุดของด้านสั้นของภาพ (`99×128`, `100×128`, `101×128`) | R4 | 2 |
| **V6** | รายการที่เข้าหลายเงื่อนไขได้สถานะตามลำดับความสำคัญ (`INVALID > ALERT > WARN > OK`) | G7 | 1 |
| **V7** | ขนาดชุด `30` รับ / `31` ปฏิเสธ · ขนาดไฟล์พอดี 5 MB รับ / เกิน 1 ไบต์ปฏิเสธ | G1 · G2 | 1 |
| **V8** | ชุดด่วน `5` รายการรับ / `6` รายการปฏิเสธ · `data-urgent` ถูก | G3 | 1 |
| **V9** | หยุด Dispatcher → ส่งปกติ 10 + ด่วน 5 + 5 → เปิด → ตรวจ `data-seq` ไม่มีด่วนติดกันเกิน 4 ขณะมีปกติรอ และด่วนทุกรายการถูกหยิบก่อนปกติรายการที่ 3 | G4 | 1 |
| **V10** | `fail2` ได้ผลปกติ `data-attempts="3"` · `poison` ได้ `ERROR` `data-attempts="3"` · รายการอื่นในชุดได้ผลครบ | G5 | 1 |
| **V11** | หยุด Dispatcher → ค้างปกติ 200 รับ · รายการที่ 201 ได้ 429 + `Retry-After: 60` · ชุดด่วนยังรับได้ | G6 | 1 |
| **V12** | การแก้ผล: สิทธิ์ · เหตุผล `9` ปฏิเสธ / `10` รับ / `11` รับ · `data-original-status` ยังคงเดิม | G8 | 1 |
| **V13** | อัตราปกติและสีแดงที่ค่าขอบ `59.9`/`60.0`/`60.1` · ไม่นับ `INVALID` · เปลี่ยนตามการแก้ผล (1) · ไฟล์ CSV คอลัมน์และตัวเลขตรง `report-row` (1) | G9 · G10 · G11 | 2 |
| **V14** | `staff2` ไม่เห็นรายการ `U1` · `admin1` ส่งงานและแก้ผลไม่ได้ · `staff1` เปิด `/telemetry` ไม่ได้ | G12 | 1 |
| **V15** | ส่ง 30 รายการ → `upstream-row` 2 แถว `data-count > 0` ทั้งคู่ และ `nginx_access.log` มี upstream 2 ที่อยู่ | — | 1 |
| **V16** | `docker compose stop mock-ai-1` → รอ 10 วินาที → ส่ง 20 รายการ → ได้สถานะสุดท้ายที่ไม่ใช่ `ERROR` ครบ 20 | — | 1 |
| **V17** | เปิดเว็บด้วย `BUG_MODE=1` แล้วชุดทดสอบของผู้สอนไม่ผ่านอย่างน้อย 3 กติกา (ในกลุ่ม R1–R4 และ G3–G6) | — | 1 |
| | **รวมหมวด V** | | **22** |

ผู้สอนให้ V2–V5 ข้อละ 2 คะแนนเมื่อถูกครบ 3 จุด ผิด 1 จุดได้ 1 คะแนน ผิดตั้งแต่ 2 จุดได้ 0 ส่วน V13 แบ่ง 1 คะแนนให้รายงานและ 1 คะแนนให้ CSV ข้ออื่นต้องผ่านทุกเงื่อนไขของแถวนั้น
