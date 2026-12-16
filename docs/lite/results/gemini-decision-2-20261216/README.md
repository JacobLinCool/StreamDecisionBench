# Gemini Decision 2 on StreamDecisionBench Lite v1

Gemini Decision 2 scored **80.71% ± 0.89 percentage points** on normalized log-AUC, 16.98 points above [Gemini Decision 1](../gemini-decision-1-20261112/README.md). Each model made the same decisions across its three passes. Without a time constraint, Decision 2 was correct on **466 of 480 states** (97.08%) and Decision 1 on 349 (72.71%).

| Model | Mean log-AUC ± SD (%) | Untimed accuracy (%) | Mean p50 latency (ms) | Mean p95 latency (ms) |
|---|---:|---:|---:|---:|
| [Gemini Decision 1](../gemini-decision-1-20261112/repeats.json) | 63.73 ± 0.46 | 72.71 | 533 | 837 |
| [Gemini Decision 2](repeats.json) | 80.71 ± 0.89 | 97.08 | 677 | 1,000 |

The primary score averages the fraction of time the active decision was correct over update intervals from 0.5 to 8 seconds, weighting each doubling equally. Both accuracy measures range from 0% to 100%, with higher values better. We averaged the two scenarios in each family, gave the four families equal weight, then averaged the three passes. SD describes variation across passes on these fixed states. Latency summaries average within-pass percentiles of successful attempts. The November and December recordings include the client and network path, so the observed latency difference does not isolate model execution time.

## Where the decisions differed

We matched states by scenario and time step and verified identical request hashes across both models. Of the 480 states, both models were correct on 347, only Decision 2 was correct on 119, only Decision 1 was correct on 2, and both were wrong on 12. In [assembly scenario B](../../../../data/lite/v1/lite_assembly_b.json), Decision 2 chose `repair` at steps 47 and 51. Decision 1 matched the reference actions `advance` and `release` at those steps.

| Family | Decision 1 log-AUC (%) | Decision 2 log-AUC ± SD (%) | Change (points) | Decision 2 untimed correct |
|---|---:|---:|---:|---:|
| IDE debugging | 47.87 | 82.09 ± 2.04 | +34.23 | 116/120 |
| Assembly | 64.91 | 77.57 ± 0.86 | +12.67 | 113/120 |
| Support | 77.05 | 82.35 ± 2.25 | +5.29 | 118/120 |
| Presenter voice control | 65.11 | 80.83 ± 1.15 | +15.72 | 119/120 |

Changes use unrounded scores. The largest gain was in IDE debugging, where Decision 2 made 52 more correct decisions than Decision 1.

## Timing and rate limits

Google returned a valid answer for every request. Of 1,440 requests, 405 required retries after 622 HTTP 429 responses. The benchmark honored the server's retry delay and allowed up to ten attempts per request. No request exhausted that budget or received a safety block.

At the recorded two-second interval, the active decision was correct for **84.89%** of the reconstructed timeline and **23.16%** of the observed wall-clock time. The primary replay starts each successful attempt at the recorded evidence release and retains the time to commit the response. The wall clock also includes failed attempts, retry waits and dispatch queueing under this key's rate limit. Late answers could arrive after a newer decision had taken effect or after the scenario ended.

| Pass | Log-AUC (%) | Untimed (%) | p50 / p95 (s) | Failed attempts | Retried requests | At 2 s, retries excluded (%) | At 2 s, wall clock (%) |
|---|---:|---:|---:|---:|---:|---:|---:|
| [1](REPORT.md) | 81.68 | 97.08 | 0.636 / 0.986 | 214 | 126 | 85.53 | 29.99 |
| [2](pass2/REPORT.md) | 80.50 | 97.08 | 0.691 / 0.957 | 197 | 144 | 84.75 | 19.19 |
| [3](pass3/REPORT.md) | 79.95 | 97.08 | 0.705 / 1.057 | 211 | 135 | 84.39 | 20.31 |

## Recording and verification

We requested `gemini-decision-2` through Google's [Decisions API](https://aistudio.google.com/docs/decisions-api) at `POST /v1beta/decisions`. The recorded ID is the requested model. We sent the state as JSON text and preserved the question types, keys and opaque option labels. The three passes ran sequentially on 16 December 2026 from 02:45 to 04:05 UTC with 32 workers and a 20-second timeout. The four preliminary test requests are excluded.

The [aggregate and hashes](repeats.json) cover all eight scenarios in each pass. Recorded option probabilities varied in 158 of the 480 states, with a maximum absolute difference below 0.000000024. No committed answer changed. An independent replay reproduced the overall and family scores within the [integration tolerance](../../../../paper/analysis/evaluation_policy.json). The reports link to each frozen dataset, run configuration and event log.

To regenerate the individual reports from the repository root without calling the API, run

```bash
for i in 1 2 3; do
  out=docs/lite/results/gemini-decision-2-20261216
  if [ "$i" -gt 1 ]; then out="$out/pass$i"; fi
  uv run python paper/analysis/lite_reports.py \
    --run "runs/lite-v1-gemini-decision-2-20261216-pass${i}-retry-v1" \
    --out "$out" --label "Gemini Decision 2 (Decisions API) — pass $i"
done
```
