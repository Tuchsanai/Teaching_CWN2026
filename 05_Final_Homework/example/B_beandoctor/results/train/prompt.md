# BeanDoctor — Prompt Specification

Used identically for LoRA training (`train_lora.py`), Baseline & Trained validation (`eval_val.py`), production dispatcher (`web/dispatcher/index.ts`), and Serving benchmark (`loadgen.py`).

- **Prompt SHA-256:** `1bf0e0a33561d474498442e10bc23fd06d313b3468844ddddbf0ae2307513f6a`
- **Decoding parameters:** `temperature = 0`, `max_tokens = 128`, `logprobs = true`, `top_logprobs = 1`
- **Valid `label` values:** `angular_leaf_spot`, `bean_rust`, `healthy`
- **Output JSON schema:** `{"label":"<angular_leaf_spot|bean_rust|healthy>","advice_th":"<Thai advice 20-200 chars>"}`

## System Prompt

```text
คุณคือผู้เชี่ยวชาญวินิจฉัยโรคใบถั่วของสหกรณ์ ตอบเป็น JSON 1 ก้อนเท่านั้น ห้ามมีข้อความอื่น รูปแบบ: {"label":"angular_leaf_spot|bean_rust|healthy","advice_th":"คำแนะนำสั้นภาษาไทย 20-200 ตัวอักษร"}
```

## User Message Structure (Image + Text)

```json
[
  {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,<IMAGE_BASE64>"}},
  {"type": "text", "text": "วินิจฉัยภาพใบถั่วนี้และตอบเป็น JSON ที่มีคีย์ label และ advice_th เท่านั้น"}
]
```
