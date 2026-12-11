# BeanDoctor · Hidden Test Set Quality Score (`hw-0b-oz4hsf`)

- **Evaluated UTC:** `2026-12-11T09:14:26.514Z` · **Phase:** `eval` · **Endpoint:** `http://127.0.0.1:8080/v1/chat/completions` (NGINX `c3` · 2× RTX 5090)
- **Items:** 100 hidden images in deterministic `ORDER` (`nonce=oz4hsf2zhnlildgf`), concurrency=4, retries=0
- **Prompt SHA-256:** `1bf0e0a33561d474498442e10bc23fd06d313b3468844ddddbf0ae2307513f6a` · `temperature=0`, `max_tokens=128`, `image_max_side=448`, `logprobs=true`, `top_logprobs=1`

## Main Quality Metrics vs Spec Criteria

| Model | Served Name | N | `macro_f1` | `accuracy_pct` | Correct | Invalid (`null`) | HTTP Err | `advice_len` 20–200 | Mean `conf_pct` | p50 ms | p95 ms | Upstreams |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline | `Qwen/Qwen3-VL-2B-Instruct` | 100 | **0.225** | 35.0% | 35/100 | 3 | 0 | 97/100 | 96.68 | 275.0 | 358.2 | `{'127.0.0.1:8002': 51, '127.0.0.1:8001': 49}` |
| Trained (LoRA) | `beandoctor-vlm` | 100 | **0.941** | 94.0% | 94/100 | 0 | 0 | 100/100 | 96.11 | 206.6 | 228.8 | `{'127.0.0.1:8001': 50, '127.0.0.1:8002': 50}` |

### Criteria Check (`spec/B_beandoctor.md` §7)

- **C2c Target (`trained macro_f1 >= 0.850`):** `0.941` → **PASS**
- **C2b Margin (`trained − baseline >= +0.100`):** `+0.716` (`accuracy_pct`: `+59.0%`) → **PASS**

## Per-Class Breakdown (Trained vs Baseline)

| Class | Baseline F1 (TP/FP/FN) | Trained F1 (TP/FP/FN) |
|---|---|---|
| `angular_leaf_spot` | 0.5039 (32/62/1) | 0.9412 (32/3/1) |
| `bean_rust` | 0.0000 (0/0/35) | 0.9143 (32/3/3) |
| `healthy` | 0.1714 (3/0/29) | 0.9677 (30/0/2) |

## Confusion Matrix — Trained Model (Rows = Truth, Cols = Predicted)

| Truth \ Pred | `angular_leaf_spot` | `bean_rust` | `healthy` | `null` |
|---|---:|---:|---:|---:|
| `angular_leaf_spot` | 32 | 1 | 0 | 0 |
| `bean_rust` | 3 | 32 | 0 | 0 |
| `healthy` | 0 | 2 | 30 | 0 |

## Trained Model Misclassifications on Hidden Set (6 items)

| # | id | truth | predicted | conf_pct | advice_len | note |
|---:|---|---|---|---:|---:|---|
| 1 | `242f4d63d2` | `angular_leaf_spot` | `bean_rust` | 59 | 43 | class confusion |
| 2 | `4738573ae3` | `healthy` | `bean_rust` | 85 | 43 | class confusion |
| 3 | `90aa7e565a` | `bean_rust` | `angular_leaf_spot` | 56 | 39 | class confusion |
| 4 | `8ab861a733` | `bean_rust` | `angular_leaf_spot` | 89 | 56 | class confusion |
| 5 | `6514e41ff9` | `healthy` | `bean_rust` | 68 | 43 | class confusion |
| 6 | `1fbd79caa6` | `bean_rust` | `angular_leaf_spot` | 87 | 39 | class confusion |
