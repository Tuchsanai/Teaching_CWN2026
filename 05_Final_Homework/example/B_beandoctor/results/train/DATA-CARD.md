# BeanDoctor — DATA-CARD

- **Dataset:** [AI-Lab-Makerere/beans](https://huggingface.co/datasets/AI-Lab-Makerere/beans/tree/27aa014ce09b193e1a6f58112d4a66e0eddb69c5) (revision `27aa014ce09b193e1a6f58112d4a66e0eddb69c5`)
- **License:** MIT
- **Image format:** JPEG, 500 x 500 px (original bytes hashed with SHA-256 in `split.json`)
- **Splits used for training/selection:** `train` (1,034 images) and `validation` (133 images) only. Original `test` split (128 images) is strictly excluded from training and checkpoint selection.

## Class Distribution

| Split | Source Split | Total | `angular_leaf_spot` | `bean_rust` | `healthy` |
|---|---|---:|---:|---:|---:|
| `train` | `train` | 1034 | 345 | 348 | 341 |
| `val` | `validation` | 133 | 44 | 45 | 44 |
| **Total** | — | **1167** | **389** | **393** | **385** |

## Thai Advice Templates (`advice_th`) & Assignment Rule

The upstream dataset provides only image and class label (`labels` 0/1/2). For supervised LoRA training, each image is paired with a Thai advice string (`20-200` Unicode code points, satisfying R3) by cycling through 4 templates per class in original source-row order within each class (counter resets per split): `ADVICE[label][class_row_idx % 4]`.

### `angular_leaf_spot`
1. `สำรวจใบใกล้เคียงว่ามีจุดเหลี่ยมตามเส้นใบเพิ่มขึ้นหรือไม่` (56 chars)
2. `รดน้ำที่โคนต้นเพื่อลดเวลาที่ใบเปียกชื้น` (39 chars)
3. `หลีกเลี่ยงการสัมผัสต้นถั่วขณะที่ใบยังเปียก` (42 chars)
4. `บันทึกตำแหน่งต้นที่มีจุดบนใบเพื่อติดตามการกระจาย` (48 chars)

### `bean_rust`
1. `พลิกดูใต้ใบใกล้เคียงและสังเกตตุ่มสีน้ำตาลคล้ายสนิม` (50 chars)
2. `ตรวจต้นรอบข้างว่ามีตุ่มสนิมเพิ่มขึ้นหรือไม่` (43 chars)
3. `จัดระยะต้นให้ลมผ่านเพื่อลดความชื้นในทรงพุ่ม` (43 chars)
4. `ถ่ายภาพใบที่มีตุ่มสนิมเพื่อติดตามอาการครั้งถัดไป` (48 chars)

### `healthy`
1. `หมั่นตรวจสีใบและการเจริญเติบโตของต้นถั่ว` (40 chars)
2. `ตรวจความชื้นของดินก่อนรดน้ำที่โคนต้น` (36 chars)
3. `สำรวจใต้ใบเป็นระยะเพื่อติดตามความเปลี่ยนแปลง` (44 chars)
4. `เก็บภาพใบที่สมบูรณ์ไว้เปรียบเทียบในการตรวจครั้งถัดไป` (52 chars)
