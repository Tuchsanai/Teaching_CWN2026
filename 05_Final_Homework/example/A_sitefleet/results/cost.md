# Cost Report · SiteFleet (`hw-0a-k2rnzj`)

- **Instance ID:** `65186183` (Offer `58660424`, Pennsylvania, US, verified)
- **Label:** `hw-0a-k2rnzj` · **Nonce:** `k2rnzjehjiy9w2qw`
- **Hardware:** `2 × NVIDIA GeForce RTX 5090` (32,607 MiB VRAM each) · 32 vCPU · 191 GB RAM · 150 GB disk
- **Image:** `vastai/pytorch:cuda-13.2.1-auto` (`vastai/pytorch:@vastai-automatic-tag`)
- **Status:** **DESTROYED** (verified absent in `vastai show instances`, saved in `evidence/live/instances_empty.txt`)

## ช่วงเวลาเช่าและอัตราค่าบริการ

| รายการ | ค่า |
|---|---|
| เวลาสร้างเครื่อง (`start_date` UTC) | `2026-12-11T00:09:38Z` |
| เวลาเก็บ `vast_instance_end.json` และลบเครื่อง (UTC) | `2026-12-11T01:48:49Z` |
| ระยะเวลาเช่ารวม (`duration` จาก Vast.ai) | **`5,950.1 s` = `99.17 นาที` = `1.6528 ชั่วโมง`** |
| อัตราค่าเช่า GPU (`dph_base`) | `$1.3333 / ชั่วโมง` |
| อัตราค่าดิสก์ 150 GB (`storage_total_cost`) | `$0.0417 / ชั่วโมง` |
| อัตรารวมต่อชั่วโมง (`dph_total`) | **`$1.3750 / ชั่วโมง`** |
| อัตราแบนด์วิดท์ดาวน์โหลด (`inet_down_cost`) | `$0.002604 / GB` (`644,096 KB ≈ 0.614 GB`) |
| อัตราแบนด์วิดท์อัปโหลด (`inet_up_cost`) | `$0.003906 / GB` (`115,712 KB ≈ 0.110 GB`) |

## สรุปค่าใช้จ่าย

| หมวดค่าใช้จ่าย | สูตรคำนวณ | ค่าใช้จ่าย (USD) |
|---|---|---:|
| GPU + Storage (เวลาเช่า × ราคา) | `1.6528 h × $1.3750/h` | `$2.2726` |
| Bandwidth (Download + Upload) | `0.614 GB × $0.002604 + 0.110 GB × $0.003906` | `$0.0020` |
| **รวมตามสูตร (เวลาเช่า × ราคา + แบนด์วิดท์)** | | **`$2.2746`** (~`$2.27`) |
| **ยอดเรียกเก็บจริงจาก Vast.ai (`invoices-v1`)** | `Instance 65186183 Charges - 1 day` (คิดค่า GPU หลัง boot เสร็จ ~2.3 นาที) | **`$2.2120`** (~`$2.21`) |

- **เทียบเพดานงบและเวลา:**
  - งบที่ใช้ `$2.21` (ตามสูตร `$2.27`) / เพดาน **`$12.00`** (**18.4%** — ผ่านเกณฑ์)
  - เวลาเช่า `1.65 ชั่วโมง` (`99.17 นาที`) / เพดาน **`3.00 ชั่วโมง`** (**55.1%** — ผ่านเกณฑ์)

## การกระจายเวลาตาม Phase (จาก `heartbeat.jsonl`, 505 บรรทัด)

| Phase | ช่วงเวลา (UTC) | ระยะเวลา (นาที) | ประมาณการค่าเช่า (`$1.375/h`) |
|---|---|---:|---:|
| Provision / Boot (ก่อนเปิด recorder) | `00:09:38` – `00:14:02` | `4.40` | `$0.10` |
| `setup` (M1 เตรียมข้อมูล + ชุดลับ) | `00:14:02` – `00:15:45` | `1.72` | `$0.04` |
| `train` (M2 เทรน YOLO11s 25 นาที) | `00:15:45` – `00:49:08` | `33.37` | `$0.76` |
| `eval` (M3 Validation + C2 ชุดลับ 100 ภาพ) | `00:49:08`–`00:49:59`, `01:03:59`–`01:05:35` | `2.46` | `$0.06` |
| `serve` (C1 Deploy + รอและบันทึก Playwright โหมด GPU) | `00:49:59`–`01:03:59`, `01:34:18`–`01:47:46` | `27.47` | `$0.63` |
| `load` (C3 วัดความจุ `c1` · `c2` · `c3`) | `01:05:35` – `01:32:19` | `26.73` | `$0.61` |
| `failover` (C4 ทดสอบ Failover 90s) | `01:32:19` – `01:34:18` | `1.98` | `$0.05` |
| `teardown` (E1 ปิด recorder + rsync + destroy) | `01:47:46` – `01:48:49` | `1.05` | `$0.02` |
| **รวมทั้งหมด** | `00:09:38` – `01:48:49` | **`99.17`** | **`$2.27`** |

## หลักฐานที่เก็บไว้
- `hw/evidence/live/vast_instance_start.json` (scrubbed)
- `hw/evidence/live/vast_instance_end.json` (scrubbed)
- `hw/evidence/live/instances_empty.txt` (ยืนยันว่าไม่พบเครื่อง `65186183` แล้ว)
- `hw/evidence/live/heartbeat.jsonl` (505 บรรทัด · จบที่ `seq=504`, `phase=teardown`, `event=stop`)
- `hw/evidence/live/timelapse/train.mp4` (`2.0 MB`) · `eval.mp4` (`86 KB`)
- `hw/release/best.pt` (`sha256: e720b7edc76590adb414cabc2facddfc62805dec228f36764560f6d6ccfb1ab6`) · `hw/release/baseline.pt` (`sha256: 5d3690dbb57428a871ea3a60a81b86431c3cb785343dd06fc1b0c6ab4f413483`)
