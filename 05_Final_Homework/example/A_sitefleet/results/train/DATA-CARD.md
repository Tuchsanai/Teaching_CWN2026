# DATA-CARD · SiteFleet (hw-0a-k2rnzj)

- **Generated (UTC):** 2026-12-11T00:14:55Z
- **Dataset:** `Francesco/excavators-czvg9` (Hugging Face)
- **Splits used for training/selection:** `train` (2244 images) and `validation` (144 images)
- **Excluded split:** `test` (267 images) — strictly excluded from `data.yaml`, training, checkpoint selection, and `conf_threshold` selection. (100 items sampled separately into `~/secret/` with seed `20261211` as instructor hidden eval set.)

## 1. Class Mapping

| Train class (`data.yaml`) | Train ID | Raw HF `category` | Raw HF name | Action |
|---|---:|---:|---|---|
| `excavator` | 0 | 1 | `EXCAVATORS` | Keep |
| `dump_truck` | 1 | 2 | `dump truck` | Keep |
| `wheel_loader` | 2 | 3 | `wheel loader` | Keep |
| *(parent)* | — | 0 | `excavators` | Discard (`train`: 0, `validation`: 0) |

## 2. Image & Annotation Counts by Split and Class

| Split | Images | Total Boxes | Mean T/img | `excavator` boxes (imgs / mean / max) | `dump_truck` boxes (imgs / mean / max) | `wheel_loader` boxes (imgs / mean / max) |
|---|---:|---:|---:|---|---|---|
| `train` | 2244 | 3220 | 1.43 | 1475 (1180 / 0.66 / 6) | 934 (768 / 0.42 / 8) | 811 (794 / 0.36 / 3) |
| `validation` | 144 | 238 | 1.65 | 19 (17 / 0.13 / 2) | 128 (96 / 0.89 / 7) | 91 (87 / 0.63 / 4) |

## 3. Image Dimensions & Rule R4 Check

- **`train` sizes:** `{'640x640': 2244}` · images with min side < 320 px: **0**
- **`validation` sizes:** `{'640x640': 144}` · images with min side < 320 px: **0**

## 4. Machine Count (T) and Status Distribution (R1–R3 + G7)

| Split | `OK` | `WARN` | `ALERT` | Idle `dump_truck` = 1 (L=0) | Idle `dump_truck` ≥ 2 (L=0) |
|---|---:|---:|---:|---:|---:|
| `train` | 1797 (80.1%) | 370 (16.5%) | 77 (3.4%) | 235 | 46 |
| `validation` | 92 (63.9%) | 37 (25.7%) | 15 (10.4%) | 28 | 13 |

### Distribution of Total Machines `T` per Image

- **`train`:** `{'0': 10, '1': 1474, '2': 594, '3': 131, '4': 21, '5': 9, '6': 3, '7': 1, '11': 1}`
- **`validation`:** `{'0': 1, '1': 70, '2': 59, '3': 10, '4': 2, '5': 1, '7': 1}`

## 5. Notable Data Observations

- **Class distribution shift between `train` and `validation`:** `train` is dominated by `excavator` (1475 boxes, 45.8% of train boxes), whereas `validation` is dominated by `dump_truck` (128 boxes, 53.8% of val boxes) and `wheel_loader` (91 boxes), with only 19 `excavator` boxes.
- Because R2 triggers `WARN`/`ALERT` whenever `dump_truck >= 1` and `L = excavator + wheel_loader == 0`, recall on `wheel_loader` and `excavator` plus accurate `dump_truck` counting directly drive `status_agreement`.
