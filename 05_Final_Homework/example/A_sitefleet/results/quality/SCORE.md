# Hidden Evaluation Score · SiteFleet (C2 · `hw-0a-k2rnzj`)

- **Tag:** `hw-0a-k2rnzj` · **Dataset:** ชุดวัดผลลับ 100 ภาพ (`~/secret/`, สุ่มจาก split `test` ด้วย seed `20261211`, ไม่เคยใช้ในการเทรนหรือเลือก threshold)
- **Serving Path:** `http://127.0.0.1:8080/v1/detect` (NGINX `least_conn` แบบที่ 3 · 8 workers บน 2 × RTX 5090 · concurrency = 4 · ลำดับ `ORDER`)
- **Inference Settings (เหมือนกันทั้ง 2 โมเดล):** `imgsz = 640`, `conf_threshold = 0.2`, `raw_conf_floor = 0.10`, `nms_iou = 0.7`
- **Upstream Distribution (K8):**
  - `trained` (`predictions.jsonl`): `100/100` HTTP 200 · `0` errors · GPU 0 = `51` (`51.0%`), GPU 1 = `49` (`49.0%`)
  - `baseline` (`baseline_predictions.jsonl`): `100/100` HTTP 200 · `0` errors · GPU 0 = `50` (`50.0%`), GPU 1 = `50` (`50.0%`)

## ตารางเปรียบเทียบตัวชี้วัดบนชุดวัดผลลับ (N = 100)

| ตัวชี้วัด | Baseline (`baseline.pt`, ep 3) | Trained (`best.pt`, ep 392) | ส่วนต่าง (Trained − Baseline) | เกณฑ์โจทย์ | ผล |
|---|---:|---:|---:|---|---|
| **`status_agreement`** (ตัวชี้วัดหลัก) | **7.0%** (7/100) | **85.0%** (85/100) | **+78.0 จุด** | ≥ 75.0% และ ≥ +5.0 จุด | **PASS** |
| `wape_excavator` | 153.3% | 40.0% | -113.3 จุด | — | ดีขึ้นชัดเจน |
| `wape_dump_truck` | 1030.4% | 31.6% | -998.8 จุด | — | ดีขึ้นมาก |
| `wape_wheel_loader` | 160.6% | 13.6% | -147.0 จุด | — | ดีขึ้นมาก |

## ตารางการเปลี่ยนสถานะ (Truth → Predicted)

### Baseline (`baseline.pt`)
- `ALERT->ALERT`: 7
- `OK->ALERT`: 72
- `WARN->ALERT`: 21

### Trained (`best.pt`)
- `ALERT->ALERT`: 2
- `ALERT->WARN`: 5
- `OK->ALERT`: 1
- `OK->OK`: 65
- `OK->WARN`: 6
- `WARN->ALERT`: 1
- `WARN->OK`: 2
- `WARN->WARN`: 18

- จำนวนภาพที่โมเดลที่เทรนทายสถานะผิด: **15 / 100** ภาพ (รายละเอียดวิเคราะห์ 10 `id` อยู่ใน `results/train/COMPARE.md`)
