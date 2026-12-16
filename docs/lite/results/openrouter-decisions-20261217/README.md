# Decision models through OpenRouter on StreamDecisionBench Lite v1

We ran four decision models from three vendors through OpenRouter's Decisions API with one key. Liquid d1.3 Ultra scored **81.66% ± 0.59 percentage points** on normalized log-AUC, the highest score on the [leaderboard](../four-family/README.md). It is 0.95 points above [Gemini Decision 2](../gemini-decision-2-20261216/README.md), which is less than one sample SD of either model across its three passes, so these measurements do not settle the order of the two. Liquid d1.3 followed at 77.90%. Nemotron 3.5 Decision 8B and Microsoft Decision 1.1 answered just as quickly but were wrong more often.

| Model | Served version | Upstream | Mean log-AUC ± SD (%) | Untimed accuracy (%) | Mean p50 / p95 latency (ms) |
|---|---|---|---:|---:|---:|
| [Liquid d1.3 Ultra](liquid-d1-3-ultra/repeats.json) | `liquid/d1.3-ultra-20261130` | Liquid | 81.66 ± 0.59 | 92.50 | 420 / 837 |
| [Liquid d1.3](liquid-d1-3/repeats.json) | `liquid/d1.3-20261210` | Liquid | 77.90 ± 0.81 | 89.79 | 463 / 928 |
| [Nemotron 3.5 Decision 8B](nemotron-3-5-decision-8b/repeats.json) | `nvidia/nemotron-3.5-decision-8b-20261208` | DeepInfra | 53.52 ± 3.52 | 60.42 | 393 / 2,016 |
| [Microsoft Decision 1.1](microsoft-decision-1-1/repeats.json) | `microsoft/microsoft-decision-1.1-20261117` | Azure | 48.19 ± 0.24 | 52.92 | 370 / 471 |

The primary score averages the fraction of time the active decision was correct over update intervals from 0.5 to 8 seconds, weighting each doubling equally. Both accuracy measures range from 0% to 100%, with higher values better. We averaged the two scenarios in each family, gave the four families equal weight, then averaged the three passes. SD describes variation across passes on these fixed states. Latency summaries average within-pass percentiles of successful attempts and include OpenRouter's routing, the upstream service and the network path from the benchmark client.

## d1.3 Ultra and Gemini Decision 2

The two leaders win at different update rates. d1.3 Ultra answers sooner (median 0.42 s against 0.68 s), while Gemini Decision 2 is right more often without a time limit (97.08% against 92.50%). When the state changes faster than about once every 1.8 s, the faster answer matters more and d1.3 Ultra leads; when it changes more slowly, Gemini Decision 2 leads. At a 0.5 s interval, d1.3 Ultra's active decision is correct 61.2% of the time against 50.0%; at 8 s, it is 90.5% against 94.0% ([interval curves](../../../figures/interval-curves.svg)). The primary score weights both sides of the 2 s recording interval equally, which is why the two models end up within one point of each other.

## What separates the four

All four models answer within half a second at the median, so their scores differ mainly in how often they are right. The two Liquid models lose 10–12 points between untimed accuracy and log-AUC, because a correct answer sometimes arrives after the state it answers has changed. Microsoft Decision 1.1 loses only about 5 points, since many of its answers are wrong whether or not they arrive in time.

| Family | d1.3 Ultra log-AUC (%) | d1.3 log-AUC (%) | Nemotron log-AUC (%) | Microsoft log-AUC (%) |
|---|---:|---:|---:|---:|
| IDE debugging | 77.58 | 81.54 | 57.93 | 26.35 |
| Assembly | 77.40 | 71.10 | 50.63 | 64.65 |
| Support | 86.38 | 84.68 | 52.35 | 35.39 |
| Presenter voice control | 85.29 | 74.31 | 53.20 | 66.36 |

d1.3 Ultra leads d1.3 in assembly and presenter control, while d1.3 is ahead in IDE debugging. Microsoft Decision 1.1 scores above Nemotron in assembly and presenter control, but it is correct on fewer than two in five IDE and support states without a time limit (28.33% and 38.33%). Family values are means over three passes; the per-family SDs are in each `repeats.json`.

## Variation across passes

d1.3 Ultra returned the same answers and probabilities for every state in all three passes, so its 0.59-point SD comes from latency alone. d1.3 and Microsoft Decision 1.1 each changed a committed answer in 2 of 480 states; for Microsoft Decision 1.1, no composed decision changed. Nemotron 3.5 Decision 8B varied more: 91 states had a different committed answer in at least one pass, and 38 of them changed the composed decision, yet untimed accuracy stayed between 60.21% and 60.83%.

Most of Nemotron's 3.52-point SD comes from one scenario. In its first pass, the first IDE scenario had a median latency of 3.65 s, and 55 of its 60 responses took longer than 1.5 s. The later scenarios returned to about 0.4 s. That pass began 12 minutes after two earlier Nemotron sessions were rejected with HTTP 429 (see below). Its IDE untimed accuracy matched the second pass (69.17%), so the 19.75-point IDE gap between the two passes reflects latency rather than a change in how often its answers were right.

| Model | Pass | Log-AUC (%) | Untimed (%) | p50 / p95 (s) | Max attempts | Failed attempts | Billed cost (USD) | Report |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| d1.3 Ultra | 1 | 82.32 | 92.50 | 0.420 / 0.658 | 5 | 5 | 0.061 | [report](liquid-d1-3-ultra/REPORT.md) |
| d1.3 Ultra | 2 | 81.50 | 92.50 | 0.417 / 0.906 | 5 | 7 | 0.061 | [report](liquid-d1-3-ultra/pass2/REPORT.md) |
| d1.3 Ultra | 3 | 81.17 | 92.50 | 0.425 / 0.947 | 5 | 3 | 0.061 | [report](liquid-d1-3-ultra/pass3/REPORT.md) |
| d1.3 | 1 | 76.97 | 89.79 | 0.487 / 1.026 | 5 | 0 | 0.029 | [report](liquid-d1-3/REPORT.md) |
| d1.3 | 2 | 78.38 | 89.58 | 0.449 / 0.909 | 5 | 0 | 0.029 | [report](liquid-d1-3/pass2/REPORT.md) |
| d1.3 | 3 | 78.36 | 90.00 | 0.454 / 0.848 | 5 | 0 | 0.029 | [report](liquid-d1-3/pass3/REPORT.md) |
| Nemotron | 1 | 49.52 | 60.21 | 0.410 / 4.440 | 10 | 0 | 0.303 | [report](nemotron-3-5-decision-8b/REPORT.md) |
| Nemotron | 2 | 56.13 | 60.83 | 0.376 / 0.670 | 10 | 0 | 0.303 | [report](nemotron-3-5-decision-8b/pass2/REPORT.md) |
| Nemotron | 3 | 54.92 | 60.21 | 0.392 / 0.938 | 10 | 0 | 0.303 | [report](nemotron-3-5-decision-8b/pass3/REPORT.md) |
| Microsoft | 1 | 48.03 | 52.92 | 0.374 / 0.490 | 5 | 0 | 0.067 | [report](microsoft-decision-1-1/REPORT.md) |
| Microsoft | 2 | 48.46 | 52.92 | 0.369 / 0.459 | 5 | 0 | 0.067 | [report](microsoft-decision-1-1/pass2/REPORT.md) |
| Microsoft | 3 | 48.06 | 52.92 | 0.366 / 0.465 | 5 | 0 | 0.067 | [report](microsoft-decision-1-1/pass3/REPORT.md) |

## Recording and reliability

We requested `liquid/d1.3-ultra`, `liquid/d1.3`, `nvidia/nemotron-3.5-decision-8b` and `microsoft/microsoft-decision-1.1` at `POST /api/v1/decisions` of OpenRouter's [Decisions API](https://openrouter.ai/docs/guides/features/decisions). Its requests already have the System One form, so each state and its keyed questions were sent unchanged, with the opaque option labels as choice keys, and the returned probabilities and confidence were kept. Each response named the served model and the upstream provider. Every response for a model named the same dated version and the same provider, listed in the first table. No question was refused and no provider reported reading only part of a state.

All recordings ran on 16 December 2026 between 16:10 and 17:10 UTC (17 December in local time). The four models were recorded at overlapping times, each with its three passes back to back, so every model received one state every 2 s. The two Liquid models overlapped on the same upstream service. Each pass used 32 workers and a 20-second timeout.

All 5,760 requests returned valid responses. d1.3 Ultra received 15 HTTP 429 responses across its three passes, and each of those requests succeeded on its second attempt. The other three models had no failed attempts in the published passes. Before them, two Nemotron sessions stopped after about ten seconds each, when every attempt for the first states received HTTP 429, so the published Nemotron passes allowed ten attempts per request instead of five. The failed attempts, retry waits and dispatch queueing are excluded from the primary score and retained in each report. The two stopped sessions are kept unpublished.

A fifth model, `baseten/bison-1`, is not on the leaderboard. Its upstream service returned HTTP 429 on more than half of all attempts even at one request every 2 s. We stopped a five-attempt pass early as the rejections mounted, and two ten-attempt passes each stopped when one request was rejected ten times.

The costs in the per-pass table are the charges OpenRouter reported for each response. Nemotron counted 7.20M input tokens per pass on the same states, about five times the 1.45M of the Liquid models (1.60M for Microsoft Decision 1.1). It therefore cost the most per pass, although its listed input price per token is the same as that of d1.3 Ultra and Microsoft Decision 1.1.

Each model's `repeats.json`, linked from the first table, records its configuration, source hashes, event hashes and per-pass results, and the reports link to each frozen dataset, run configuration and event log. To regenerate the individual reports from the repository root without calling the API, run

```bash
while IFS='|' read -r slug label; do
  for i in 1 2 3; do
    out=docs/lite/results/openrouter-decisions-20261217/$slug
    if [ "$i" -gt 1 ]; then out="$out/pass$i"; fi
    uv run python paper/analysis/lite_reports.py \
      --run "runs/lite-v1-$slug-20261217-pass${i}-retry-v1" --out "$out" --label "$label — pass $i"
  done
done <<'EOF'
liquid-d1-3-ultra|Liquid d1.3 Ultra (OpenRouter)
liquid-d1-3|Liquid d1.3 (OpenRouter)
nemotron-3-5-decision-8b|Nemotron 3.5 Decision 8B (OpenRouter)
microsoft-decision-1-1|Microsoft Decision 1.1 (OpenRouter)
EOF
```
