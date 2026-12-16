# Four-family log-AUC results

Primary score: normalized area under in-force accuracy over 0.5–8 s, integrated with respect to log interval. Average scenarios equally within each family, then average the four families equally. All requests were recorded at 2 s; the replay retains each answer and measured latency.

The domain spans update rates four times faster and slower than the recording cadence, with equal log weight on each side. It defines a controlled evaluation domain; deployment-specific event rates can motivate other ranges.

## Hosted APIs

| Setting | Passes | IDE | Assembly | Support | Presenter | Mean log-AUC ± SD | Mean untimed | Report |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Liquid d1.3 Ultra (OpenRouter) | 3 | 77.58% | 77.40% | 86.38% | 85.29% | 81.66% ± 0.59 | 92.50% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Gemini Decision 2 (Decisions API) | 3 | 82.09% | 77.57% | 82.35% | 80.83% | 80.71% ± 0.89 | 97.08% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Liquid d1.3 (OpenRouter) | 3 | 81.54% | 71.10% | 84.68% | 74.31% | 77.90% ± 0.81 | 89.79% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Gemini Decision 1 (Decisions API) | 3 | 47.87% | 64.91% | 77.05% | 65.11% | 63.73% ± 0.46 | 72.71% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Perplexity Decider v1 27B | 3 | 47.22% | 66.75% | 79.94% | 59.58% | 63.37% ± 0.27 | 70.00% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Jev | 3 | 38.80% | 61.16% | 67.84% | 66.21% | 58.50% ± 1.10 | 62.36% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| GPT-5.6 Terra · none | 3 | 50.02% | 50.36% | 59.50% | 61.98% | 55.46% ± 1.29 | 81.88% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Nemotron 3.5 Decision 8B (OpenRouter) | 3 | 57.93% | 50.63% | 52.35% | 53.20% | 53.52% ± 3.52 | 60.42% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| GPT-5.6 Terra · low | 3 | 51.92% | 49.34% | 54.56% | 52.40% | 52.06% ± 3.48 | 95.76% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| GPT-6 Astra · low | 3 | 49.80% | 49.09% | 46.96% | 52.18% | 49.51% ± 4.44 | 99.86% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Microsoft Decision 1.1 (OpenRouter) | 3 | 26.35% | 64.65% | 35.39% | 66.36% | 48.19% ± 0.24 | 52.92% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| SubQ Snap 1.3 | 3 | 53.73% | 27.62% | 48.38% | 54.93% | 46.16% ± 0.78 | 71.67% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| GPT-5.6 Luna · low | 3 | 48.03% | 44.04% | 44.40% | 45.33% | 45.45% ± 0.70 | 89.93% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| GLiDE (Fastino) | 3 | 31.76% | 35.12% | 41.11% | 49.72% | 39.43% ± 2.11 | 80.49% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Claude Haiku 5.5 low | 3 | 37.45% | 32.26% | 39.93% | 36.61% | 36.56% ± 0.09 | 95.35% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| GPT-6 Luna · Decisions API | 3 | 21.27% | 20.39% | 54.84% | 33.06% | 32.39% ± 0.70 | 36.04% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Clef | 3 | 35.22% | 13.60% | 59.25% | 17.48% | 31.39% ± 0.41 | 38.96% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| GPT-5.6 Luna · none | 3 | 13.16% | 19.62% | 44.04% | 46.65% | 30.87% ± 1.12 | 43.54% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Clef Flash | 3 | 13.27% | 23.71% | 28.67% | 13.90% | 19.89% ± 0.19 | 21.67% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Claude Haiku 5.5 thinking off | 3 | 12.66% | 11.67% | 30.61% | 22.58% | 19.38% ± 1.09 | 25.56% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Wity-1 (off) | 1 | 0.00% | 3.01% | 22.59% | 8.85% | 8.61% (one pass) | 10.21% | [repeat reports](../hosted-api-repeats-20261003/README.md) |
| Wity-1 (auto) | 1 | 0.69% | 1.68% | 2.50% | 5.66% | 2.64% (one pass) | 27.50% | [repeat reports](../hosted-api-repeats-20261003/README.md) |

## Self-hosted settings

| Setting | IDE | Assembly | Support | Presenter | Macro log-AUC | Untimed | Report |
|---|---:|---:|---:|---:|---:|---:|---|
| Laya English | 0.00% | 0.00% | 1.67% | 0.00% | 0.42% | 0.42% | [report](../pro6000-lab-20261001/laya-english/REPORT.md) |
| Laya typed-decisions | 0.00% | 0.00% | 1.67% | 4.17% | 1.46% | 1.46% | [report](../pro6000-lab-20261001/laya-typed-decisions/REPORT.md) |
| Laya multilingual | 0.00% | 0.83% | 0.00% | 0.00% | 0.21% | 0.21% | [report](../pro6000-lab-20261001/laya-multilingual/REPORT.md) |
| DJev / DiffusionGemma | 25.72% | 5.65% | 25.91% | 25.15% | 20.61% | 22.92% | [report](../pro6000-lab-20261001/djev-diffusiongemma/REPORT.md) |
| Kev-4B | 17.77% | 12.76% | 35.96% | 18.29% | 21.20% | 22.08% | [report](../pro6000-lab-20261001/kev-4b/REPORT.md) |
| Kev-9B | 17.04% | 28.83% | 40.21% | 31.00% | 29.27% | 30.42% | [report](../pro6000-lab-20261001/kev-9b/REPORT.md) |
| Kev-27B | 41.41% | 67.38% | 71.69% | 67.38% | 61.97% | 72.50% | [report](../pro6000-lab-20261001/kev-27b/REPORT.md) |
| Bespoke Nimble-9B | 0.17% | 11.05% | 24.45% | 23.24% | 14.72% | 22.50% | [report](../pro6000-lab-20261001/nimble-9b/REPORT.md) |
| Qwen3.5-4B direct-logit | 0.00% | 12.40% | 27.09% | 22.36% | 15.46% | 17.71% | [report](../pro6000-lab-20261001/semif-qwen35-4b/REPORT.md) |
| Winnow-12B | 12.49% | 33.64% | 77.79% | 48.66% | 43.15% | 46.46% | [report](../winnow-pro6000-20261003/winnow-12b-pass1/REPORT.md) |
| Winnow-E4B | 11.18% | 16.22% | 11.35% | 37.09% | 18.96% | 19.79% | [report](../winnow-pro6000-20261003/winnow-e4b-pass1/REPORT.md) |
| Decision 2.0 Kai-0.6B | 5.62% | 2.50% | 2.42% | 3.98% | 3.63% | 3.75% | [report](../decision20-pro6000-20261003/kai-06b-pass1/REPORT.md) |
| Decision 2.0 Eos-0.8B | 3.80% | 0.83% | 9.82% | 5.63% | 5.02% | 5.21% | [report](../decision20-pro6000-20261003/eos-08b-pass1/REPORT.md) |
| Decision 2.0 Sol-2B | 2.71% | 1.31% | 8.36% | 1.99% | 3.59% | 3.54% | [report](../decision20-pro6000-20261003/sol-2b-pass1/REPORT.md) |
| Decision 2.0 Nox-4B | 2.13% | 6.50% | 32.76% | 22.02% | 15.85% | 18.33% | [report](../decision20-pro6000-20261003/nox-4b-pass1/REPORT.md) |
| Decision 2.0 Lux-9B | 7.24% | 23.98% | 41.10% | 25.24% | 24.39% | 29.58% | [report](../decision20-pro6000-20261003/lux-9b-pass1/REPORT.md) |
| Decision 2.0 Vega-27B | 5.57% | 10.06% | 7.48% | 6.78% | 7.47% | 68.54% | [report](../decision20-pro6000-20261003/vega-27b-pass1/REPORT.md) |

Wity auto/off each have one pass with 16 workers and Retry-After recovery. All other hosted scores average three passes, each over all 480 states with 32 workers. SD is the sample standard deviation across passes in percentage points and is unavailable for a single pass. The original Luna, Terra and Jev passes combine disjoint six-scenario and presenter sessions.

GLiDE, GPT-6-Luna through the Decisions API, SubQ Snap 1.3 and Claude Haiku 5.5 with thinking off completed three passes without failed attempts. Claude Haiku 5.5 low recovered from one timeout. Clef Flash's original pass retains its two recovered timeout attempts. Both Gemini Decision models recovered from all HTTP 429 responses. The retry budget allowed ten attempts per request in the second pass of Decision 1 and in all three passes of Decision 2. The four OpenRouter Decisions models completed three passes each; Liquid d1.3 Ultra recovered from 15 HTTP 429 responses, and Nemotron 3.5 Decision 8B allowed ten attempts per request.

The self-hosted table shows the referenced individual recordings; the public leaderboard averages their three passes. No model query is made by this analysis.

Each analysis contains `auc.primary`, six `auc.sensitivity` conditions, and fixed 2 s diagnostics in `scores`. The physical wall-clock trace and secondary network-removal estimate are separate. The integration rule was adopted after inspecting the recorded passes; comparisons are descriptive and do not establish stable rankings.

The self-hosted settings use their respective GPU runtime and native decision interface. See the [deployment and composition analysis](../../../research/openweight-hybrids/README.md).

[Evaluation policy](../../../../paper/analysis/evaluation_policy.json). Regenerate: `uv run python paper/analysis/lite_reports.py`.
