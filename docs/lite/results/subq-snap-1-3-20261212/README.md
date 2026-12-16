# SubQ Snap 1.3: three benchmark passes

Mean normalized log-AUC over 0.5–8 s: **46.16% ± 0.78 percentage points** (sample SD across three passes).
Mean untimed decision accuracy: **71.67%** (identical in every pass).

The model is `subq-snap-1.3` through Subquadratic's [Decisions API](https://docs.subq.ai/endpoints/decisions-api/) (`POST /v1/systemone`). The API accepts System One requests as they are, so each state and its keyed questions are sent unchanged, with the opaque option labels as choice keys. It returns a probability distribution and a confidence per question; the benchmark keeps both. The API has no generation settings and reports no output tokens. Every response named `subq-snap-1.3` as the served model; the moving alias `subq-snap-latest` was not used.

Each pass uses the same frozen dataset and recording source versions: four families, eight scenarios, 480 requests, one release every 2 s, 32 workers and a 20 s request timeout. HTTP client retries are disabled; HTTP 429 and 5xx responses would be retried within the attempt budget. The three passes ran back to back from 2026-12-11 23:24 to 2026-12-12 00:12 (UTC).

| Pass | Log-AUC (%) | Untimed (%) | p50 latency (s) | p95 latency (s) | Max attempts | Failed attempts | Retried requests | Report |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 45.37 | 71.67 | 1.678 | 2.172 | 5 | 0 | 0 | [report](REPORT.md) |
| 2 | 46.19 | 71.67 | 1.661 | 2.199 | 5 | 0 | 0 | [report](pass2/REPORT.md) |
| 3 | 46.93 | 71.67 | 1.630 | 2.209 | 5 | 0 | 0 | [report](pass3/REPORT.md) |

| Family | Mean log-AUC (%) | Sample SD (points) | Mean untimed (%) |
|---|---:|---:|---:|
| live_debugging | 53.73 | 2.07 | 80.83 |
| presenter_voice_control | 54.93 | 3.49 | 86.67 |
| procedural_coaching | 27.62 | 1.90 | 43.33 |
| support_call_assist | 48.38 | 0.97 | 75.83 |

1440/1440 logical requests produced valid responses on the first attempt, with no refused question. The committed answers and the reported probabilities were identical across passes, so pass-to-pass variation comes from latency alone. Each pass used 1.37M input tokens, about $0.055 at the standard rate of $0.04 per million text input tokens; the model is currently offered free of charge.

## Latency

Untimed accuracy is close to that of Gemini Decision 1 and Perplexity Decider v1 27B, the two highest-scoring hosted settings on the [leaderboard](../four-family/README.md) when we recorded SubQ on December 12, but the log-AUC is much lower because answers arrive late: the median response takes about 1.7 s against a 2 s recording cadence, so a large share of each scenario is spent acting on an answer to an earlier state. The reports' secondary estimate assigns about 1 s of each response to a part that does not grow with input length. That part covers the network round trip and any queueing at the service; the benchmark cannot separate the two. This estimate is secondary and does not enter the primary score.

Scores are equal means of independently integrated per-pass log-AUC, with equal scenario weights within each family and equal family weights. Latency means average the within-pass quantiles; they are not pooled-request quantiles. The primary timeline excludes failed attempts, retry waits and dispatch queueing; each report also retains raw wall-clock diagnostics.

These repeated measurements describe variation on the fixed dataset. Sample SD is not a confidence interval or evidence of population-level ranking stability. Served model identifiers and exact execution provenance remain in the individual analyses.

[Machine-readable aggregate and evidence hashes](repeats.json)

## Reproduce the individual reports

```bash
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-subq-snap-1-3-20261212-pass1-retry-v1 --out docs/lite/results/subq-snap-1-3-20261212 --label 'SubQ Snap 1.3'
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-subq-snap-1-3-20261212-pass2-retry-v1 --out docs/lite/results/subq-snap-1-3-20261212/pass2 --label 'SubQ Snap 1.3 — pass 2'
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-subq-snap-1-3-20261212-pass3-retry-v1 --out docs/lite/results/subq-snap-1-3-20261212/pass3 --label 'SubQ Snap 1.3 — pass 3'
```
