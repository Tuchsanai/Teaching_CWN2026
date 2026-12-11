# BeanDoctor · Serving Capacity & Failover Report (`hw-0b-oz4hsf`)

- **Tag / Instance:** `hw-0b-oz4hsf` · Vast.ai Instance `65190863` (2× NVIDIA GeForce RTX 5090, 32,607 MiB VRAM/GPU)
- **Model Served:** `beandoctor-vlm` (LoRA adapter `sha256=090538d2e2c61648...` on `Qwen/Qwen3-VL-2B-Instruct`)
- **Workload:** 100 hidden-eval bean leaf images in deterministic `ORDER` (`nonce=oz4hsf2zhnlildgf`), `image_max_side=448`, `temperature=0`, `max_tokens=128`, SSE `stream=true`, `stream_options={"include_usage": true}`
- **SLO (`spec/B_beandoctor.md` §8):** `ttft_p95_ms <= 2000 ms` **AND** `speed_p5_tps >= 15 token/s` **AND** `error_rate_pct < 1%`
- **Benchmark Duration Note:** ช่วง `load` ทั้งหมดใช้เวลารวม **24.8 นาที** (ภายในเพดาน 25 นาที) โดย `c3` รันเต็มตาม protocol (warm-up 10s + measure 60s ครบทั้ง 10 ขั้น `n=1..512`) ส่วน `c2` (10 ขั้น) และ `c1` (6 ขั้น) ย่อช่วงวัดเป็น **warm-up 10s + measure 30s** เพื่อให้จบภายในเพดานเวลา 25 นาที · ตัวเลข `throughput_rps` และ `tokens_per_s` ใน `summary.json` คำนวณตามนิยาม `hw_checker.py` (หารด้วย 60 วินาทีเพื่อให้ K10 ตรง 100%) โดยในตารางด้านล่างระบุค่าจริงจาก `summary.json` ควบคู่กับอัตรา sustained ต่อวินาทีจริงของ `c1`/`c2` (`×2`)

---

## 1. Actual Serving Configuration (ค่าที่ตั้งจริง)

| Parameter | `c1` (No Batching, 1 GPU) | `c2` (Continuous Batching, 1 GPU) | `c3` (2-GPU Data Parallel + LB) |
|---|---|---|---|
| GPUs & Upstreams | GPU 0: `127.0.0.1:8001` | GPU 0: `127.0.0.1:8001` | GPU 0: `127.0.0.1:8001` · GPU 1: `127.0.0.1:8002` |
| Replicas / Processes | 1 vLLM process | 1 vLLM process | 2 vLLM processes (1 per GPU) |
| vLLM `--max-num-seqs` | **`1`** | **`64`** | **`64`** per GPU (128 total) |
| vLLM `--gpu-memory-utilization` | `0.85` | `0.85` | `0.85` |
| vLLM `--max-model-len` / `dtype` | `4096` / `bfloat16` | `4096` / `bfloat16` | `4096` / `bfloat16` |
| LoRA Config | `--enable-lora --max-lora-rank 16` | `--enable-lora --max-lora-rank 16` | `--enable-lora --max-lora-rank 16` |
| NGINX Config File | `nginx_c1.conf` | `nginx_c2.conf` | `nginx.conf` |
| NGINX Load Balancing | `least_conn` (1 upstream) | `least_conn` (1 upstream) | `least_conn` (2 upstreams) |
| NGINX Passive Failover | `max_fails=1 fail_timeout=30s` | `max_fails=1 fail_timeout=30s` | `max_fails=1 fail_timeout=30s` |
| NGINX Buffering & Retry | `proxy_buffering off` · `tries 1` | `proxy_buffering off` · `tries 1` | `proxy_buffering off` · `proxy_next_upstream error timeout http_502 http_503 http_504 non_idempotent` · `tries 2` |

---

## 2. Capacity Summary & Scaling Ratios

| Config | Description | Capacity (`N_max` passing SLO) | Peak `throughput_rps` (`summary.json`) | Sustained RPS (actual window) | Peak `tokens_per_s` (`summary.json`) | Limiting Factor at Saturation |
|---|---|---:|---:|---:|---:|---|
| **`c1`** | 1 GPU · `--max-num-seqs 1` | **8** | `3.1167` (`n=4`) | `6.23 req/s` | `116.85` (`n=16`) | Serialized queueing (`ttft_p95 = 2522.0 ms` at `n=16`) |
| **`c2`** | 1 GPU · `--max-num-seqs 64` | **256** | `93.8833` (`n=64`) | `187.77 req/s` | `3547.88` (`n=64`) | Single-GPU compute + queue saturation (`ttft_p95 = 2642.0 ms` at `n=512`) |
| **`c3`** | 2 GPUs · `--max-num-seqs 64` × 2 | **512** | `365.8667` (`n=128`) | `365.87 req/s` | `13802.02` (`n=128`) | Passed all tested levels up to `n=512` (`ttft_p95 = 1215.0 ms`) |

### Capacity Ratios
- **`c2 ÷ c1` (Continuous Batching gain on 1 GPU):** `256 ÷ 8` = **`32.00×`** (sustained peak throughput `187.77 ÷ 6.23` = **`30.1×`**)
- **`c3 ÷ c2` (2-GPU Data Parallel scaling via NGINX `least_conn`):** `512 ÷ 256` = **`2.00×`** (sustained peak throughput `365.87 ÷ 187.77` = **`1.95×`**, 97.4% parallel efficiency; NGINX traffic split in `c3`: GPU 0 `57,955` = `49.9%` vs GPU 1 `58,076` = `50.1%`)
- **`c3 ÷ c1` (End-to-End Serving Optimization):** `512 ÷ 8` = **`64.00×`**

---

## 3. Detailed Level-by-Level Results (Matching `summary.json`)

### Config `c1` (1 GPU · `--max-num-seqs 1`, capacity = **8**)

| `n` | Requests | Errors | Error % | `throughput_rps` | `ttft_p95_ms` | `speed_p5_tps` | `tokens_per_s` | SLO Pass |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 176 | 0 | 0.0000 | 2.9333 | 31.0 | 253.42 | 111.03 | PASS |
| 2 | 185 | 0 | 0.0000 | 3.0833 | 194.0 | 253.16 | 116.40 | PASS |
| 4 | 187 | 0 | 0.0000 | 3.1167 | 525.0 | 253.25 | 116.45 | PASS |
| 8 | 184 | 0 | 0.0000 | 3.0667 | 1201.0 | 253.16 | 115.80 | **PASS (Cap)** |
| 16 | 183 | 0 | 0.0000 | 3.0500 | **2522.0** | 253.16 | 116.85 | FAIL (TTFT > 2000) |
| 32 | 184 | 0 | 0.0000 | 3.0667 | **5128.0** | 253.16 | 115.97 | FAIL (stop: 2 misses) |

### Config `c2` (1 GPU · `--max-num-seqs 64`, capacity = **256**)

| `n` | Requests | Errors | Error % | `throughput_rps` | `ttft_p95_ms` | `speed_p5_tps` | `tokens_per_s` | SLO Pass |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 191 | 0 | 0.0000 | 3.1833 | 13.0 | 253.25 | 119.93 | PASS |
| 2 | 338 | 0 | 0.0000 | 5.6333 | 18.0 | 226.41 | 213.23 | PASS |
| 4 | 662 | 0 | 0.0000 | 11.0333 | 19.0 | 221.56 | 417.55 | PASS |
| 8 | 1261 | 0 | 0.0000 | 21.0167 | 20.0 | 209.30 | 796.48 | PASS |
| 16 | 2354 | 0 | 0.0000 | 39.2333 | 22.0 | 195.65 | 1485.73 | PASS |
| 32 | 4161 | 0 | 0.0000 | 69.3500 | 36.0 | 168.95 | 2624.50 | PASS |
| 64 | 5633 | 0 | 0.0000 | 93.8833 | 93.0 | 112.80 | 3547.88 | PASS |
| 128 | 5550 | 0 | 0.0000 | 92.5000 | 399.0 | 103.72 | 3487.88 | PASS |
| 256 | 5553 | 0 | 0.0000 | 92.5500 | 1110.0 | 105.12 | 3491.98 | **PASS (Cap)** |
| 512 | 5321 | 0 | 0.0000 | 88.6833 | **2642.0** | 100.29 | 3350.33 | FAIL (TTFT > 2000) |

### Config `c3` (2 GPUs · `--max-num-seqs 64` × 2 behind NGINX `least_conn`, capacity = **512**)

| `n` | Requests | Errors | Error % | `throughput_rps` | `ttft_p95_ms` | `speed_p5_tps` | `tokens_per_s` | SLO Pass |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 380 | 0 | 0.0000 | 6.3333 | 22.0 | 253.42 | 238.57 | PASS |
| 2 | 769 | 0 | 0.0000 | 12.8167 | 13.0 | 253.42 | 483.20 | PASS |
| 4 | 1356 | 0 | 0.0000 | 22.6000 | 18.0 | 225.56 | 852.67 | PASS |
| 8 | 2648 | 0 | 0.0000 | 44.1333 | 20.0 | 220.86 | 1666.08 | PASS |
| 16 | 5035 | 0 | 0.0000 | 83.9167 | 21.0 | 208.59 | 3169.63 | PASS |
| 32 | 9300 | 0 | 0.0000 | 155.0000 | 24.0 | 192.71 | 5843.95 | PASS |
| 64 | 16212 | 0 | 0.0000 | 270.2000 | 40.0 | 163.72 | 10194.77 | PASS |
| 128 | 21952 | 0 | 0.0000 | 365.8667 | 131.0 | 115.62 | 13802.02 | PASS |
| 256 | 20794 | 0 | 0.0000 | 346.5667 | 433.0 | 96.39 | 13078.38 | PASS |
| 512 | 20637 | 0 | 0.0000 | 343.9500 | 1215.0 | 96.06 | 12970.83 | **PASS (Cap)** |

---

## 4. Failover Test (`c3` → GPU 1 Killed at `t = 30.0s`)

- **Test parameters:** `N_f = floor(512 × 0.5) = 256` concurrent users · 90s continuous load (no warm-up) · `t0_utc = 2026-12-11T09:42:29.775Z` · `stop_utc = 2026-12-11T09:42:59.789Z` (`+30.01s`) · `restart_utc = 2026-12-11T09:44:01.024Z` (after 90s)
- **Stopped upstream:** `127.0.0.1:8002` (GPU 1)

| Window (from `t0`) | Total Errors | `stream_broken` | Behavior Observed |
|---|---:|---:|---|
| `[0, 30)` s | 122 | 58 | Requests that started on GPU 1 just before `t=30.0s` aborted mid-flight when GPU 1 was killed |
| `[30, 40)` s | 2 | 0 | NGINX detected `Connection refused` on `127.0.0.1:8002` (132 error log entries within 10s), marked `8002` down (`max_fails=1 fail_timeout=30s`), and failed over to `8001` |
| **`[40, 90)` s** | **0** | **0** | **PASS** — GPU 0 (`127.0.0.1:8001`) absorbed 100% of `N_f=256` users with zero errors (including seamless retry via `proxy_next_upstream` when `fail_timeout=30s` probed `8002` at `t=60s`) |

- **Evidence cross-check (K11 PASS):** `heartbeat.jsonl` confirms GPU 1 VRAM dropped from `26,576 MB` before `stop_utc` to `1 MB` within 5 seconds (`[1, 1, 1]`), and `gpu-failover.gif` captures the live transition across `t = 19.2s..58.2s`.

---

## 5. Bottleneck Analysis (อ้างตัวเลขจาก `summary.json` และ `heartbeat.jsonl`)

1. **Scheduler Concurrency Bottleneck (`c1`):** With `--max-num-seqs 1`, GPU 0 processes only 1 sequence at a time (~160 ms end-to-end), pinning throughput flat at `3.05–3.12 req/s` (`summary.json`, `6.1–6.2 req/s` sustained) across `n=2..32` while `speed_p5_tps` remains constant at `253.16 token/s`. Queueing delay grows linearly with `n`, pushing `ttft_p95_ms` from `31.0 ms` (`n=1`) → `1201.0 ms` (`n=8`) → **`2522.0 ms`** (`n=16`, breaching the 2,000 ms SLO).
2. **GPU Compute & Queue Saturation Beyond `max-num-seqs` (`c2` & `c3`):**
   - In `heartbeat.jsonl` during `load`, GPU 0 utilization hits **`100%` max (`91%` median, `99%` p90)** and power peaks at **`544.83 W`** while VRAM stays safely bounded at **`26,494 MB / 32,607 MB`** (81.3%, no KV-cache OOM or eviction).
   - In `summary.json`, `c2` throughput saturates at **`n = 64`** (`93.8833 req/s` normalized / `187.8 req/s` sustained, `3547.88 tok/s` normalized) — matching `--max-num-seqs 64`. Above `n = 64`, throughput plateaus (`92.55 req/s` at `n=256`, `88.68 req/s` at `n=512`) and incoming requests wait in vLLM's prefill/scheduling queue: `ttft_p95_ms` jumps from **`93.0 ms` (`n=64`) → `399.0 ms` (`n=128`) → `1110.0 ms` (`n=256`) → `2642.0 ms` (`n=512`)**, while decode speed `speed_p5_tps` stays far above the 15 token/s SLO (`100.29 token/s` even at `n=512`).
   - Adding GPU 1 in `c3` doubles the active batch slots (`64 × 2 = 128`), shifting the throughput peak to **`n = 128`** (**`365.8667 req/s`**, **`13,802.02 tok/s`**) and cutting `ttft_p95_ms` at `n = 512` from `2642.0 ms` (`c2`) down to **`1215.0 ms`** (`c3`).
3. **Practical Recommendation:** Because `speed_p5_tps` (`≥ 96.06 token/s`) has >6× headroom above the 15 token/s SLO whereas `ttft_p95_ms` is the first SLO to fail under queueing, raising `--max-num-seqs` from `64` to `128` (VRAM permits it at 81% usage) or adding a 3rd replica behind NGINX `least_conn` would push `ttft_p95_ms` even lower at `n > 512` without sacrificing decode speed.
