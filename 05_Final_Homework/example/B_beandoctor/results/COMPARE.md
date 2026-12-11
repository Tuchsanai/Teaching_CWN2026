# BeanDoctor · Model Comparison & Error Analysis — M4 (`hw-0b-oz4hsf`)

- **Base Model:** `Qwen/Qwen3-VL-2B-Instruct`
- **Fine-Tuned Model:** `beandoctor-vlm` (LoRA `r=16`, `alpha=32`, language-side projections, DDP 2× RTX 5090, `seed=3606914778`, selected checkpoint = **Epoch 8 / step 520**, `adapter.tar.gz` `sha256=090538d2e2c61648...`)
- **Evaluation Protocol:** Identical prompt (`prompt_sha256=1bf0e0a33561d474498442e10bc23fd06d313b3468844ddddbf0ae2307513f6a`), `image_max_side=448`, `temperature=0`, `max_tokens=128`, `logprobs=true`, `top_logprobs=1`, concurrency=4, retries=0 via NGINX `c3` (`127.0.0.1:8080`).

---

## 1. Validation & Hidden Test Set Metrics (M4a)

### Validation Set (`val_predictions.jsonl` — 133 images, recomputed from `truth.label`)

| Model | Served Name | N | `macro_f1` | `accuracy_pct` | Correct | Invalid (`null`) | `advice_len` 20–200 | Mean `conf_pct` | p50 ms | p95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Baseline** | `Qwen/Qwen3-VL-2B-Instruct` | 133 | **0.211** | **34.6%** | 46 / 133 | 4 | 129 / 133 | 95.68 | 282.6 | 401.4 |
| **Trained (LoRA)** | `beandoctor-vlm` | 133 | **0.977** | **97.7%** | 130 / 133 | 0 | 133 / 133 | 95.95 | 204.9 | 230.5 |
| **Delta (Trained − Baseline)** | — | — | **`+0.766`** | **`+63.1%`** | +84 | −4 | +4 | +0.27 | −77.7 | −170.9 |

**Per-class Validation F1:**
- `angular_leaf_spot`: Baseline `0.5059` (43/44 recall, 34.1% precision — baseline over-predicted `angular_leaf_spot` on 126/133 images) → Trained **`0.9647`** (41/44 recall, 100.0% precision)
- `bean_rust`: Baseline `0.0000` (0/45 predicted) → Trained **`0.9783`** (45/45 recall, 95.7% precision)
- `healthy`: Baseline `0.1277` (3/44 recall) → Trained **`0.9888`** (44/44 recall, 97.8% precision)

**Validation misclassifications of Trained model (only 3/133):**
- `val-0010`: truth `angular_leaf_spot` → predicted `healthy` (`conf_pct=38`, caught as `WARN` by R2)
- `val-0016`: truth `angular_leaf_spot` → predicted `bean_rust` (`conf_pct=79`, caught as `WARN` by R1)
- `val-0033`: truth `angular_leaf_spot` → predicted `bean_rust` (`conf_pct=79`, caught as `WARN` by R1)

### Hidden Test Set Reference (`results/quality/SCORE.md` — 100 images)

| Model | N | `macro_f1` | `accuracy_pct` | Invalid | C2c (`≥ 0.850`) | C2b (`Δ ≥ +0.100`) |
|---|---:|---:|---:|---:|---|---|
| Baseline | 100 | **0.225** | **35.0%** | 3 | — | — |
| Trained (LoRA) | 100 | **0.941** | **94.0%** | 0 | **PASS** | **PASS (`+0.716`)** |

---

## 2. Error & Borderline Analysis on Hidden Test Set (M4b)

> **Transparency note:** On the 100-image hidden test set, `beandoctor-vlm` achieved **94.0% accuracy (`macro_f1 = 0.941`, 0 invalid JSON)**, making only **6 actual misclassifications** out of 100 images. To provide a thorough 10-item inspection without fabricating errors on correct predictions, the table below lists **all 6 true misclassifications** (#1–#6) followed by the **4 lowest-confidence / borderline hidden predictions** (#7–#10, correctly classified but showing visual/confidence ambiguity).

| # | Hidden `id` | Status | Truth (`answers.jsonl`) | Trained Pred | `conf_pct` | BeanDoctor Status | Visual Signal (`500×500`) | Root-Cause Group |
|---:|---|---|---|---|---:|---|---|---|
| 1 | `242f4d63d2` | **Error** | `angular_leaf_spot` | `bean_rust` | 59 | `WARN` | `green=37.3%, brown=38.3%, dark=1.1%` | **G1** — Disease-vs-Disease Overlap |
| 2 | `90aa7e565a` | **Error** | `bean_rust` | `angular_leaf_spot` | 56 | `WARN` | `green=44.2%, brown=24.4%, dark=7.9%` | **G1** — Disease-vs-Disease Overlap |
| 3 | `8ab861a733` | **Error** | `bean_rust` | `angular_leaf_spot` | 89 | `ALERT` | `green=29.5%, brown=48.0%, dark=2.8%` | **G1** — Severe Coalescing Necrosis |
| 4 | `1fbd79caa6` | **Error** | `bean_rust` | `angular_leaf_spot` | 87 | `ALERT` | `green=45.4%, brown=48.1%, dark=3.5%` | **G1** — Severe Coalescing Necrosis |
| 5 | `6514e41ff9` | **Error** | `healthy` | `bean_rust` | 68 | `WARN` | `green=30.1%, brown=39.3%, dark=16.5%` | **G2** — Brown Soil / Shadow False Positive |
| 6 | `4738573ae3` | **Error** | `healthy` | `bean_rust` | 85 | `ALERT` | `green=66.9%, brown=15.4%, meanRGB=(149,149,120)` | **G2** — Bright Specular / Edge Artifacts |
| 7 | `16d58ddb37` | Borderline (OK) | `bean_rust` | `bean_rust` | 53 | `WARN` | `green=65.3%, brown=23.6%` | **G3** — Early Sparse Rust Spots (Low Conf) |
| 8 | `ee84c8e2c6` | Borderline (OK) | `bean_rust` | `bean_rust` | 85 | `ALERT` | `green=35.4%, brown=36.6%` | **G3** — Mixed Soil Background + Rust |
| 9 | `e910510285` | Borderline (OK) | `bean_rust` | `bean_rust` | 89 | `ALERT` | `green=52.3%, brown=34.4%` | **G3** — Borderline Spot Density |
| 10 | `f143041ac3` | Borderline (OK) | `bean_rust` | `bean_rust` | 89 | `ALERT` | `green=30.3%, brown=43.1%, dark=8.6%` | **G3** — Heavy Brown Background Overlap |

### Root-Cause Grouping Summary
- **Group G1 — Disease-vs-Disease Lesion Overlap (`242f4d63d2`, `90aa7e565a`, `8ab861a733`, `1fbd79caa6` — 4/6 errors):** All 4 disease confusions happen exclusively between `bean_rust` and `angular_leaf_spot` (zero diseased leaves were ever missed as `healthy` on the hidden set!). When rust pustules coalesce into large brown/necrotic patches (`brown=48.0%–48.1%` in `8ab861a733` and `1fbd79caa6`), they closely resemble angular leaf spot necrosis. Encouragingly, the two ambiguous mid-stage cases (`242f4d63d2` conf `59%`, `90aa7e565a` conf `56%`) fall below R1's 80% threshold and are automatically routed to `WARN` for reviewer inspection.
- **Group G2 — Background Soil / Specular Lighting False Positives on Healthy Leaves (`6514e41ff9`, `4738573ae3` — 2/6 errors):** Healthy leaves photographed over dense reddish-brown soil (`6514e41ff9`: `brown=39.3%, dark=16.5%`) or harsh bright lighting (`4738573ae3`: `meanRGB=(149,149,120)`) caused the frozen vision encoder + language LoRA to mistake brown background/edge spots for `bean_rust`.
- **Group G3 — Low-Confidence Borderline `bean_rust` (`16d58ddb37`, `ee84c8e2c6`, `e910510285`, `f143041ac3`):** Early-stage rust with high green ratio (`16d58ddb37`, `green=65.3%`, `conf_pct=53%`) or heavy brown background (`f143041ac3`, `brown=43.1%`) shows calibration sensitivity near the `bean_rust` boundary, reinforcing why the R1 `WARN` band (`conf_pct < 80`) is operationally valuable.

---

## 3. Overfitting Analysis (M4c — From `train-log.csv` and `val-log.csv`)

**พบอาการ Overfitting ชัดเจนหลัง Epoch 8** เมื่อดูคู่ `train_loss` (จาก `train-log.csv`) และ `val_loss` / `val_metric` (จาก `val-log.csv`):

| Epoch | Step | `train_loss` (epoch mean / last step) | `val_loss` | `val_metric` (`macro_f1`) | Diagnosis |
|---:|---:|---|---:|---:|---|
| 1 | 65 | `0.642134` (ep 0–1) / `0.044193` (step 64) | `0.057066` | `0.8177` | Rapid initial adaptation |
| 2 | 130 | `0.048600` / `0.049032` | `0.046271` | `0.9400` | Strong generalization gain |
| 5 | 325 | `0.038486` / `0.041670` | `0.038822` | `0.9775` | Approaching optimum |
| **8** | **520** | **`0.031522` / `0.038012`** | **`0.038195`** | **`0.9850`** | **Best checkpoint (selected)** |
| 11 | 715 | `0.016164` / `0.012709` | `0.055929` | `0.9699` | Overfitting begins (`val_loss` +46% vs ep 8) |
| 14 | 910 | `0.000933` / `0.001346` | `0.079963` | `0.9772` | Memorization (`train_loss` < 0.001, `val_loss` > 2×) |
| 18 | 1170 | `0.000353` (step 1170) | **`0.084657`** | `0.9775` | Severe `val_loss` divergence (+121.6% vs ep 8) |

- **ข้อสรุป:** ระหว่าง **Epoch 8 → Epoch 18**, `train_loss` ลดลงจาก `0.031522` เหลือ `0.000353` (ลดลง ~89× จนจำตัวอย่างเทรน) ในขณะที่ `val_loss` พุ่งขึ้นจาก **`0.038195`** → **`0.084657`** (+121.6%) และ `val_metric` ลดจาก `0.9850` เหลือ `0.9624–0.9775` · ระบบเทรนเลือก checkpoint ของ **Epoch 8 (step 520)** โดยอัตโนมัติ จึงไม่เกิดความเสื่อมจาก Overfitting ในโมเดลที่นำไปใช้งานจริง (`val macro_f1 = 0.977`, `hidden macro_f1 = 0.941`)

### Next Steps / Recommendations (สิ่งที่ควรทำต่อ)
1. **Early Stopping & Shorter Cosine Schedule (8–10 epochs):** หยุดเทรนอัตโนมัติเมื่อ `val_loss` ไม่ลดลงติดต่อกัน 3 epochs และเพิ่ม `weight_decay=0.05` + LoRA dropout `0.1` เพื่อลดการจำข้อมูลและประหยัดเวลาเทรนลง ~45%
2. **Vision-Side Adaptation & Background Augmentation:** ขยาย LoRA ไปยัง vision projector / last ViT blocks (จากปัจจุบัน `language`-only) ร่วมกับ data augmentation (random crop/scale, color jitter, background blur) เพื่อลด false positive จากพื้นดินสีน้ำตาลและแสงจ้าในกลุ่ม **G2** (`6514e41ff9`, `4738573ae3`)
3. **Hard-Example Reweighting & Temperature Scaling Calibration:** เพิ่มน้ำหนักตัวอย่างที่แยกยากระหว่าง `bean_rust` กับ `angular_leaf_spot` ระยะลุกลาม (กลุ่ม **G1**) และทำ post-hoc temperature scaling บน token logprobs เพื่อลดความมั่นใจเกินจริงในกรณีผิด (`8ab861a733` conf 89%, `1fbd79caa6` conf 87%) ให้เข้าสู่คิวตรวจทาน `WARN` มากขึ้น
