# BeanDoctor Validation · hw-0b-oz4hsf

val rows: 133 · endpoint: http://127.0.0.1:8080/v1/chat/completions · temperature=0, max_tokens=128, logprobs=true, top_logprobs=1

| model | served_model | n | macro_f1 | accuracy_pct | invalid | http_errors | advice_len_20_200 | mean_conf_pct | p50 ms | p95 ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | Qwen/Qwen3-VL-2B-Instruct | 133 | 0.211 | 34.6 | 4 | 0 | 129 | 95.68 | 282.6 | 401.4 |
| trained | beandoctor-vlm | 133 | 0.977 | 97.7 | 0 | 0 | 133 | 95.95 | 204.9 | 230.5 |

trained − baseline: macro_f1 +0.766 · accuracy_pct +63.1
