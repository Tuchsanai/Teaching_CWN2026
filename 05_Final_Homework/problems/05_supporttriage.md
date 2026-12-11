# โจทย์ 5 · SupportTriage — จัดหมวดคำขอความช่วยเหลือและร่างคำตอบ

![เจ้าหน้าที่ดูแลลูกค้า 2 คนสวมหูฟังมองจอผนังที่แสดงการ์ดข้อความเรียงเป็น 3 คอลัมน์ สีเขียว สีเหลือง และสีแดง](image/05-cover.jpg)
*ภาพจำลอง*

อ่าน [โจทย์กลาง](../README.md) ก่อน · ไฟล์นี้บอกเฉพาะสิ่งที่ต่างกันของโจทย์ข้อนี้ · **แทร็ก B**

## 1. เรื่องราวและบทบาท

**บทสัมภาษณ์ลูกค้า:** [05_supporttriage_interview.md](interview/05_supporttriage_interview.md) · อ่านก่อนเขียน User Story (ระยะ A1)

ร้านค้าออนไลน์ที่ขายไปต่างประเทศได้ข้อความขอความช่วยเหลือภาษาอังกฤษวันละหลายพันข้อความ เจ้าหน้าที่ต้องอ่านทุกข้อความเพื่อส่งต่อให้ทีมที่ถูก เรื่องยกเลิก คืนเงิน และการชำระเงินจึงถูกตอบช้า
ร้านต้องการเว็บ **SupportTriage**: วางข้อความเป็นชุด → ระบบบอกหมวดและเจตนา แล้วสตรีมคำตอบร่างให้เจ้าหน้าที่เห็นทีละคำ → เรื่องเงินขึ้นให้จัดการก่อน → หัวหน้ากะแก้ผลได้ → รายงานรายวันต่อทีม

| บัญชี | บทบาทในโจทย์กลาง | ในเรื่องนี้คือ |
|---|---|---|
| `staff1` · `staff2` | ผู้ส่งงาน 2 บัญชี | เจ้าหน้าที่ทีมอีเมล (`U1`) และทีมแชต (`U2`) |
| `reviewer1` | ผู้ตรวจทาน | หัวหน้ากะของศูนย์ดูแลลูกค้า |
| `admin1` | ผู้ดูแลระบบ | เจ้าหน้าที่ไอทีของร้าน |
| งานด่วน | — | ข้อความของลูกค้าที่รอสายอยู่ |

รายการ 1 รายการ = ข้อความ 1 ข้อความ (1 บรรทัดใน `submit-text`)

## 2. Dataset

| เรื่อง | ค่า |
|---|---|
| ชื่อ | [`bitext/Bitext-customer-support-llm-chatbot-training-dataset`](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset) บน Hugging Face · มี split `train` อย่างเดียว **26,872 แถว** · ตรวจสัญญาอนุญาตในหน้า Dataset แล้วบันทึกใน `DATA-CARD.md` |
| คอลัมน์ | `instruction` (ข้อความของลูกค้า ยาว 6–92 ตัวอักษร) · `category` (11 หมวด) · `intent` (27 เจตนา) · `response` (คำตอบตัวอย่าง ยาวเฉลี่ย 634 ตัวอักษร) · `flags` |
| การแบ่ง | ใช้เลขแถว i (เริ่มที่ 0) ของ split `train`: i mod 10 = 0–7 เป็น **กองเทรน** (21,498 แถว) · i mod 10 = 8 เป็น **กอง validation** (2,687 แถว) · i mod 10 = 9 **ห้ามใช้** (2,687 แถว) |
| ชุดเทรน | **8,000 แถว** จากกองเทรน เลือกด้วย `sorted(random.Random(SEED).sample(กองเทรน, 8000))` โดยกองเทรนเป็นรายการเลขแถวเรียงจากน้อยไปมาก |
| Validation | **800 แถว** จากกอง validation เลือกด้วย `sorted(random.Random(SEED).sample(กอง validation, 800))` |
| ข้อห้าม | **ห้ามใช้แถวที่ i mod 10 = 9** และแถวนอกรายการที่เลือก ในการเทรน เลือก checkpoint หรือปรับ prompt |
| ลำดับของข้อมูล | ไฟล์เรียงตาม `intent` การแบ่งด้วย i mod 10 จึงได้ทุกเจตนาในทุกกอง |
| ชุดวัดผลลับ | **200 ข้อความ** ภาษาอังกฤษ ไฟล์ `<id>.txt` (UTF-8) ไฟล์ละ 1 ข้อความ ยาว 5–500 ตัวอักษร (ผู้สอนแจกวัน T0) |

ข้อความใน Dataset มีตัวแทนค่า เช่น `{{Order Number}}` ให้ใช้ตามที่เป็น ไม่ต้องแทนค่า

**หมวดและเจตนา** (ตัวเลขคือจำนวนแถวทั้ง Dataset)

| `category` | จำนวนแถว | `intent` |
|---|---|---|
| `ACCOUNT` | 5,986 | `create_account` · `delete_account` · `edit_account` · `recover_password` · `registration_problems` · `switch_account` |
| `ORDER` | 3,988 | `cancel_order` · `change_order` · `place_order` · `track_order` |
| `REFUND` | 2,992 | `check_refund_policy` · `get_refund` · `track_refund` |
| `CONTACT` | 1,999 | `contact_customer_service` · `contact_human_agent` |
| `INVOICE` | 1,999 | `check_invoice` · `get_invoice` |
| `PAYMENT` | 1,998 | `check_payment_methods` · `payment_issue` |
| `FEEDBACK` | 1,997 | `complaint` · `review` |
| `DELIVERY` | 1,994 | `delivery_options` · `delivery_period` |
| `SHIPPING` | 1,970 | `change_shipping_address` · `set_up_shipping_address` |
| `SUBSCRIPTION` | 999 | `newsletter_subscription` |
| `CANCEL` | 950 | `check_cancellation_fee` |

### ตัวอย่างข้อมูลจริง

ข้อความจริงจาก Dataset (มีคำสะกดผิดตามต้นฉบับ)

| `category` | `intent` | `instruction` |
|---|---|---|
| `ORDER` | `cancel_order` | question about cancelling order {{Order Number}} |
| `ORDER` | `change_order` | I try to edit order {{Order Number}} |
| `PAYMENT` | `check_payment_methods` | how can I check your payment methods? |
| `CONTACT` | `contact_human_agent` | is it possdible to talk with someone |
| `DELIVERY` | `delivery_options` | I need assistance to see the delivery methods |
| `INVOICE` | `get_invoice` | can you help me getting bill #85632? |
| `ACCOUNT` | `recover_password` | where to recover the pass og my user account |
| `SHIPPING` | `set_up_shipping_address` | there are problems submitting my new shipping address |
| `REFUND` | `track_refund` | where do i track the refund |

> หมายเหตุ: ข้อนี้ **ยังไม่มีภาพ "ตัวอย่างข้อมูลจริง"** เพราะภาพชนิดนี้ต้องทำจาก Dataset จริง ไม่ใช้ภาพที่สร้างด้วย AI · ตารางด้านบนคัดจากแถวจริงของ Dataset

## 3. โมเดล

| เรื่อง | ค่า |
|---|---|
| แทร็ก | B |
| โมเดลตั้งต้น | `Qwen/Qwen3-4B-Instruct-2507` |
| วิธีเทรน | QLoRA หรือ LoRA (เลือกเอง) ด้วยชุดเทรน 8,000 แถว · คำตอบเป้าหมายคือ JSON ที่มี `category` · `intent` · `reply` (ใช้ `response` ของ Dataset ตัดเหลือไม่เกิน 300 ตัวอักษรแรกเป็น `reply`) |
| **Baseline** | โมเดลตั้งต้นตัวเดียวกัน **ไม่ใส่ adapter** · ใช้ system prompt · `temperature = 0` · `max_tokens` ชุดเดียวกับโมเดลที่เทรน · เปิดด้วย vLLM และเรียกผ่าน NGINX เหมือนกัน |
| เวลาเทรน | ช่วง `train` ไม่เกิน 60 นาที |
| seed | `SEED` ตามสูตรใน [โจทย์กลาง](../README.md#ค่าที่ได้จาก-nonce) |
| ค่าที่เลือกเอง (บันทึกใน `train-config.json`) | `method` · `lora_rank` · จำนวน epoch · `batch_size` · `learning_rate` |
| `max_tokens` | **256** |
| asset ใน Release | `adapter.tar.gz` |

system prompt ต้องมีรายชื่อ 11 หมวดและ 27 เจตนา เพื่อให้ Baseline ตอบด้วยชื่อชุดเดียวกันได้

## 4. Input / Output ของระบบ

| เรื่อง | ค่า |
|---|---|
| Input | ข้อความ 1–500 ตัวอักษร (G2) |
| คำตอบของโมเดล (`raw.text`) | JSON 1 ก้อน ช่องเรียงตามนี้: `{"category": "REFUND", "intent": "get_refund", "reply": "..."}` |
| ช่องคำตอบหลัก | `category` (ใช้คิด `conf_pct` ตาม [กติกากลาง](../README.md#กติกากลาง-ใช้ทุกข้อ)) |
| `answer` | แปลงจากคำตอบของโมเดล · JSON แปลงไม่ได้ = `answer` เป็น `null` และรายการเป็น `ERROR` ตาม G5 |
| การสตรีม | Dispatcher เรียก AI ด้วย `stream: true` · หน้ารายละเอียดของรายการแสดงคำตอบร่างที่ `data-testid="reply-draft"` โดยข้อความเพิ่มขึ้นระหว่างที่โมเดลยังตอบไม่จบ (SSE จากเว็บถึงเบราว์เซอร์) · element เดียวกันมี `data-ttft-ms` เป็นเวลาจากที่ Dispatcher ส่งคำขอถึง chunk แรก (จำนวนเต็ม) |

**JSON schema ของ `answer`**

| ช่อง | ชนิด | ช่วงค่า |
|---|---|---|
| `category` | string | ค่าที่โมเดลตอบ (ตัวพิมพ์ใหญ่ ตัดช่องว่างหัวท้าย) · ค่าที่ไม่อยู่ใน 11 หมวดให้เก็บตามจริง (เข้า R4) |
| `intent` | string | ค่าที่โมเดลตอบ (ตัวพิมพ์เล็ก) |
| `conf_pct` | integer | 0–100 |
| `reply_len` | integer | จำนวนตัวอักษรของ `reply` หลังตัดช่องว่างหัวท้าย (0–2,000) |

ตัวอย่าง 2 รายการ

```json
{"category": "REFUND", "intent": "get_refund", "conf_pct": 91, "reply_len": 212}
{"category": "DELIVERY", "intent": "delivery_period", "conf_pct": 55, "reply_len": 148}
```

กำหนดให้ L = จำนวนตัวอักษรของข้อความของลูกค้าหลังตัดช่องว่างหัวท้าย · **หมวดเรื่องเงิน** = `CANCEL` · `REFUND` · `PAYMENT`

### รูปแบบจำลอง (AI_MODE=mock)

ข้อความขึ้นต้นด้วย `[[<CATEGORY>:<conf_pct>:<reply_len>]]` ตามด้วยช่องว่าง 1 ตัวและข้อความ เช่น `[[REFUND:90:120]] I want my money back`
ข้อความที่ไม่มีส่วนนำ = `ORDER` กับ `conf_pct` 90 และ `reply_len` 120 · `intent` ในโหมดจำลอง = เจตนาแรกของหมวดตามตารางในหัวข้อ 2 · ส่วนนำและช่องว่างที่ตามมา **ไม่นับ** ใน L และไม่นับในเพดาน 500 ตัวอักษร
ตัวประมวลผลจำลองสตรีมคำตอบร่างเป็นตัวอักษร `x` จำนวน `reply_len` ตัว แบ่งเป็น chunk ละ 10 ตัวอักษร ห่างกัน 100 ms

## 5. กติกาสถานะ R1–R4

| รหัส | เรื่อง | เงื่อนไข | สถานะ |
|---|---|---|---|
| R1 | เรื่องเงิน | หมวดเรื่องเงิน และ `conf_pct` ≥ 75 | `ALERT` |
| | | หมวดเรื่องเงิน และ `conf_pct` < 75 | `WARN` |
| R2 | ไม่มั่นใจ | หมวดอื่น 8 หมวด และ `conf_pct` < 60 | `WARN` |
| | | หมวดอื่น 8 หมวด และ `conf_pct` ≥ 60 | `OK` |
| R3 | คำตอบร่างสั้น | `reply_len` < 20 | อย่างน้อย `WARN` |
| R4 | ข้อความใช้ไม่ได้ | L < 5 หรือ `category` ไม่อยู่ใน 11 หมวด | `INVALID` |

**ตารางค่าขอบ**

| กติกา | เส้น | ต่ำกว่าเส้น | เท่ากับเส้น | สูงกว่าเส้น |
|---|---|---|---|---|
| R1 | `conf_pct` = 75 | `[[REFUND:74:120]] refund please` → `WARN` | `[[REFUND:75:120]] refund please` → `ALERT` | `[[REFUND:76:120]] refund please` → `ALERT` |
| R2 | `conf_pct` = 60 | `[[ORDER:59:120]] where is it` → `WARN` | `[[ORDER:60:120]] where is it` → `OK` | `[[ORDER:61:120]] where is it` → `OK` |
| R3 | `reply_len` = 20 | `[[ORDER:90:19]] where is it` → `WARN` | `[[ORDER:90:20]] where is it` → `OK` | `[[ORDER:90:21]] where is it` → `OK` |
| R4 | L = 5 | `help` (L 4) → `INVALID` | `helps` (L 5) → `OK` | `help!!` (L 6) → `OK` |

**เมื่อหลายกติกาชนกัน** ใช้ G7: `INVALID` > `ALERT` > `WARN` > `OK` เช่น `[[PAYMENT:90:10]] card declined` เข้าทั้ง R1 และ R3 → `ALERT` · `[[REFUND:90:120]] hi` (L 2) → `INVALID` · `[[BILLING:90:120]] refund please` → `INVALID`

**เกณฑ์สีแดงของรายงาน (G10):** อัตราปกติ < 60.0

## 6. ตัวชี้วัดคุณภาพ

จำนวนข้อความของชุดที่วัด = M · บรรทัดที่ `answer` เป็น `null` หรือ `category` ไม่อยู่ใน 11 หมวด นับเป็นคำตอบผิด (เป็น FN ของหมวดในเฉลย และไม่เป็น FP ของหมวดใด)

| ตัวชี้วัด | สูตร | ปัด |
|---|---|---|
| **`macro_f1_category`** (ตัวชี้วัดหลัก) | F1 ของหมวด c = 2·TP ÷ (2·TP + FP + FN) · ค่าเฉลี่ยของ F1 ของทุกหมวดที่มีในเฉลยของชุดที่วัด | ทศนิยม 3 ตำแหน่ง |
| `acc_intent` | จำนวนข้อความที่ `intent` ตรงเฉลย ÷ M × 100 | ทศนิยม 1 ตำแหน่ง |
| `json_valid_pct` | จำนวนบรรทัดที่ `answer` ไม่เป็น `null` ÷ M × 100 | ทศนิยม 1 ตำแหน่ง |

คุณภาพของข้อความใน `reply` ไม่คิดเป็นตัวชี้วัด (ผู้ตรวจดูด้วยตาใน GIF ของการสตรีมเท่านั้น)

**ตัวอย่างคำนวณด้วยมือ** (6 ข้อความ · ในเฉลยมี 3 หมวด)

| ข้อความ | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| เฉลย | `ORDER` | `ORDER` | `REFUND` | `REFUND` | `PAYMENT` | `PAYMENT` |
| `answer.category` | `ORDER` | `REFUND` | `REFUND` | `REFUND` | `PAYMENT` | `ORDER` |

| หมวด | TP | FP | FN | F1 |
|---|---|---|---|---|
| `ORDER` | 1 | 1 | 1 | 2 ÷ 4 = 0.500 |
| `REFUND` | 2 | 1 | 0 | 4 ÷ 5 = 0.800 |
| `PAYMENT` | 1 | 0 | 1 | 2 ÷ 3 = 0.667 |

- `macro_f1_category` = (0.5000 + 0.8000 + 0.6667) ÷ 3 = **0.656** (เฉลี่ยจากค่าที่ยังไม่ปัด แล้วปัดครั้งเดียว)
- ถ้า `intent` ตรงเฉลย 3 ข้อความ → `acc_intent` = 3 ÷ 6 × 100 = **50.0**
- ถ้าทุกบรรทัดแปลง JSON ได้ → `json_valid_pct` = **100.0**

## 7. เกณฑ์คุณภาพ

| เรื่อง | ค่า | คะแนนที่เกี่ยว |
|---|---|---|
| ค่าเป้าหมายบนชุดวัดผลลับ | `macro_f1_category` ของโมเดลที่เทรน ≥ **0.850** | C2c (1 คะแนน) |
| เทรนแล้วดีกว่า Baseline | `macro_f1_category` ของโมเดลที่เทรน − ของ Baseline ≥ **0.050** | C2b (2 คะแนน) |
| การวัดถูกและรายงานตรง | ไฟล์ predictions ครบและสอดคล้อง · ค่าบน validation ใน `COMPARE.md` คำนวณซ้ำได้ตรง | M3a · M3b · M4a · M4b · C2a (9 คะแนน ไม่ขึ้นกับค่าของตัวชี้วัด) |

ข้อความในชุดวัดผลลับเขียนต่างจากข้อความใน Dataset ค่าบนชุดลับจึงมักต่ำกว่าค่าบน validation

## 8. Serving benchmark

วัดตาม [การวัด Serving ของแทร็ก B](../README.md#การวัด-serving) · ข้อความที่ยิงมาจากชุดวัดผลลับ · `max_tokens` = 256

| SLO ของข้อนี้ | ค่า |
|---|---|
| p95 ของ `ttft_ms` | ≤ **2,000 ms** |
| p5 ของ `speed_tps` | ≥ **15.0 token ต่อวินาที** |
| error rate | < 1% |

## 9. Test Case ขั้นต่ำเฉพาะข้อ

Test Plan ต้องมีอย่างน้อย 18 ข้อนี้ (เพิ่มจาก Test Case ของกติกากลาง)

| รหัส | ทดสอบ | ผลที่คาดหวัง |
|---|---|---|
| TC-R1-1 ถึง TC-R1-3 | `[[REFUND:74:120]]` · `[[REFUND:75:120]]` · `[[REFUND:76:120]]` ตามด้วยข้อความ | `WARN` · `ALERT` · `ALERT` |
| TC-R1-4 · TC-R1-5 | `[[CANCEL:75:120]]` · `[[PAYMENT:75:120]]` ตามด้วยข้อความ | `ALERT` · `ALERT` |
| TC-R2-1 ถึง TC-R2-3 | `[[ORDER:59:120]]` · `[[ORDER:60:120]]` · `[[ORDER:61:120]]` ตามด้วยข้อความ | `WARN` · `OK` · `OK` |
| TC-R3-1 ถึง TC-R3-3 | `[[ORDER:90:19]]` · `[[ORDER:90:20]]` · `[[ORDER:90:21]]` ตามด้วยข้อความ | `WARN` · `OK` · `OK` |
| TC-R4-1 ถึง TC-R4-3 | `help` · `helps` · `help!!` (L = 4 · 5 · 6) | `INVALID` · `OK` · `OK` |
| TC-R4-4 | `[[BILLING:90:120]] refund please` (หมวดนอกรายการ) | `INVALID` |
| TC-PRI-1 | `[[PAYMENT:90:10]] card declined` (R1 และ R3) | `ALERT` (G7) |
| TC-PRI-2 | `[[REFUND:90:120]] hi` (L 2) | `INVALID` (G7) |
| TC-SSE-1 | เปิดหน้ารายละเอียดของรายการ `[[ORDER:90:120]] where is it` ระหว่างประมวลผล | ข้อความใน `reply-draft` ยาวขึ้นอย่างน้อย 3 ครั้งก่อนสถานะสุดท้ายปรากฏ · `data-ttft-ms` เป็นจำนวนเต็ม > 0 |

## 10. ไฟล์ที่ต้องส่งเฉพาะข้อ

| ไฟล์ | เนื้อหา |
|---|---|
| `results/train/prompt.md` | system prompt และรูปแบบข้อความที่ส่งให้โมเดล (ชุดเดียวที่ใช้ทั้ง Baseline · โมเดลที่เทรน · Serving benchmark) |
| `results/train/split.json` | เลขแถวของชุดเทรน 8,000 แถวและ validation 800 แถว (คำนวณซ้ำจาก `SEED` ได้ตรง) |
| `evidence/gif/TC-SSE-1.gif` | GIF ของการสตรีมคำตอบร่างในโหมดจำลอง |
