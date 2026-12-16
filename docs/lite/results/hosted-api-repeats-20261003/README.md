# Hosted API repeated measurements

Wity auto and off each have one complete pass; all other hosted settings have three. Wity uses 16 workers and the recorded Retry-After policy; other hosted settings use 32 workers. Each pass covers the same 480 states in eight scenarios and four families. The original repeat cohort's 7,200 additional requests succeeded without retries. Astra low has a further third pass; its transport attempts are preserved in the individual report. Wity auto recovered 26 HTTP 429 rejections and one timeout; Wity off had no failed attempts. Perplexity's first pass recovered 12 timeouts and three HTTP 503 failures; its second and third passes had no failed attempts. GLiDE completed all 1,440 logical requests across three passes without failed attempts or retries. GPT-6-Luna through the Decisions API also completed 1,440 of 1,440 without failed attempts; its six refused questions never entered a composed decision. Claude Haiku 5.5 low recovered one timeout across its three passes; Claude Haiku 5.5 with thinking off had no failed attempts, and neither setting returned a safeguard refusal. Gemini Decision 1 through Google's Decisions API recovered 886 HTTP 429 rejections from the key's rate limit across its three passes, all retried after Retry-After; its second pass allowed ten attempts per request after two five-attempt sessions stopped on exhausted 429 retries. No request was safety-blocked.

[Gemini Decision 2](../gemini-decision-2-20261216/README.md) returned valid responses for all 1,440 requests. Of these, 405 required retries after a total of 622 HTTP 429 responses. All three passes allowed up to ten attempts per request. SubQ Snap 1.3 through Subquadratic's Decisions API completed 1,440 of 1,440 logical requests without failed attempts or retries.

[Four decision models through OpenRouter's Decisions API](../openrouter-decisions-20261217/README.md) returned valid responses for all 5,760 requests. Liquid d1.3 Ultra recovered 15 HTTP 429 responses, each on the second attempt; Liquid d1.3, Nemotron 3.5 Decision 8B and Microsoft Decision 1.1 had no failed attempts. Nemotron allowed ten attempts per request after two earlier sessions stopped on HTTP 429; the others allowed five.

Scores are equal means of independently integrated log-AUC over 0.5–8 s. SD is sample standard deviation across passes, in percentage points; it is unavailable for a single pass. Latency values average within-pass quantiles.

| Setting | Passes | Mean log-AUC ± SD (%) | Mean untimed (%) | Mean p50 / p95 (s) | Individual log-AUC (%) |
|---|---:|---:|---:|---:|---|
| Liquid d1.3 Ultra (OpenRouter) | 3 | 81.66 ± 0.59 | 92.50 | 0.420 / 0.837 | [82.32](../openrouter-decisions-20261217/liquid-d1-3-ultra/REPORT.md), [81.50](../openrouter-decisions-20261217/liquid-d1-3-ultra/pass2/REPORT.md), [81.17](../openrouter-decisions-20261217/liquid-d1-3-ultra/pass3/REPORT.md) |
| Gemini Decision 2 (Decisions API) | 3 | 80.71 ± 0.89 | 97.08 | 0.677 / 1.000 | [81.68](../gemini-decision-2-20261216/REPORT.md), [80.50](../gemini-decision-2-20261216/pass2/REPORT.md), [79.95](../gemini-decision-2-20261216/pass3/REPORT.md) |
| Liquid d1.3 (OpenRouter) | 3 | 77.90 ± 0.81 | 89.79 | 0.463 / 0.928 | [76.97](../openrouter-decisions-20261217/liquid-d1-3/REPORT.md), [78.38](../openrouter-decisions-20261217/liquid-d1-3/pass2/REPORT.md), [78.36](../openrouter-decisions-20261217/liquid-d1-3/pass3/REPORT.md) |
| Gemini Decision 1 (Decisions API) | 3 | 63.73 ± 0.46 | 72.71 | 0.533 / 0.837 | [63.97](../gemini-decision-1-20261112/REPORT.md), [63.20](../gemini-decision-1-20261112/pass2/REPORT.md), [64.03](../gemini-decision-1-20261112/pass3/REPORT.md) |
| Perplexity Decider v1 27B | 3 | 63.37 ± 0.27 | 70.00 | 0.379 / 0.554 | [63.07](../perplexity-20261003/pass1/REPORT.md), [63.60](../perplexity-20261003/pass2/REPORT.md), [63.45](../perplexity-20261003/pass3/REPORT.md) |
| Jev | 3 | 58.50 ± 1.10 | 62.36 | 0.232 / 0.366 | [59.63](../four-family/jev-latest/REPORT.md), [57.43](pass2/jev-latest/REPORT.md), [58.45](pass3/jev-latest/REPORT.md) |
| GPT-5.6 Terra · none | 3 | 55.46 ± 1.29 | 81.88 | 1.360 / 1.824 | [54.11](../four-family/gpt-5.6-terra-none/REPORT.md), [55.62](pass2/gpt-5.6-terra-none/REPORT.md), [56.67](pass3/gpt-5.6-terra-none/REPORT.md) |
| Nemotron 3.5 Decision 8B (OpenRouter) | 3 | 53.52 ± 3.52 | 60.42 | 0.393 / 2.016 | [49.52](../openrouter-decisions-20261217/nemotron-3-5-decision-8b/REPORT.md), [56.13](../openrouter-decisions-20261217/nemotron-3-5-decision-8b/pass2/REPORT.md), [54.92](../openrouter-decisions-20261217/nemotron-3-5-decision-8b/pass3/REPORT.md) |
| GPT-5.6 Terra · low | 3 | 52.06 ± 3.48 | 95.76 | 2.134 / 3.251 | [48.04](../four-family/gpt-5.6-terra-low/REPORT.md), [54.03](pass2/gpt-5.6-terra-low/REPORT.md), [54.10](pass3/gpt-5.6-terra-low/REPORT.md) |
| GPT-6 Astra · low | 3 | 49.51 ± 4.44 | 99.86 | 2.353 / 3.668 | [45.15](../four-family/gpt-6-astra-low/REPORT.md), [49.35](pass2/gpt-6-astra-low/REPORT.md), [54.03](pass3/gpt-6-astra-low/REPORT.md) |
| Microsoft Decision 1.1 (OpenRouter) | 3 | 48.19 ± 0.24 | 52.92 | 0.370 / 0.471 | [48.03](../openrouter-decisions-20261217/microsoft-decision-1-1/REPORT.md), [48.46](../openrouter-decisions-20261217/microsoft-decision-1-1/pass2/REPORT.md), [48.06](../openrouter-decisions-20261217/microsoft-decision-1-1/pass3/REPORT.md) |
| SubQ Snap 1.3 | 3 | 46.16 ± 0.78 | 71.67 | 1.656 / 2.193 | [45.37](../subq-snap-1-3-20261212/REPORT.md), [46.19](../subq-snap-1-3-20261212/pass2/REPORT.md), [46.93](../subq-snap-1-3-20261212/pass3/REPORT.md) |
| GPT-5.6 Luna · low | 3 | 45.45 ± 0.70 | 89.93 | 2.443 / 3.976 | [45.26](../four-family/gpt-5.6-luna-low/REPORT.md), [46.23](pass2/gpt-5.6-luna-low/REPORT.md), [44.86](pass3/gpt-5.6-luna-low/REPORT.md) |
| GLiDE (Fastino) | 3 | 39.43 ± 2.11 | 80.49 | 5.546 / 17.324 | [39.50](../glide-20261003/REPORT.md), [37.28](../glide-20261003/pass2/REPORT.md), [41.50](../glide-20261003/pass3/REPORT.md) |
| Claude Haiku 5.5 low | 3 | 36.56 ± 0.09 | 95.35 | 3.660 / 7.001 | [36.49](../claude-haiku-5-5-20261009/low/REPORT.md), [36.53](../claude-haiku-5-5-20261009/low/pass2/REPORT.md), [36.67](../claude-haiku-5-5-20261009/low/pass3/REPORT.md) |
| GPT-6 Luna · Decisions API | 3 | 32.39 ± 0.70 | 36.04 | 0.344 / 0.609 | [31.59](../gpt-6-luna-decisions-20261007/REPORT.md), [32.66](../gpt-6-luna-decisions-20261007/pass2/REPORT.md), [32.92](../gpt-6-luna-decisions-20261007/pass3/REPORT.md) |
| Clef | 3 | 31.39 ± 0.41 | 38.96 | 0.885 / 1.349 | [30.96](../four-family/clef/REPORT.md), [31.76](pass2/clef/REPORT.md), [31.44](pass3/clef/REPORT.md) |
| GPT-5.6 Luna · none | 3 | 30.87 ± 1.12 | 43.54 | 1.312 / 1.777 | [30.67](../four-family/gpt-5.6-luna-none/REPORT.md), [32.08](pass2/gpt-5.6-luna-none/REPORT.md), [29.86](pass3/gpt-5.6-luna-none/REPORT.md) |
| Clef Flash | 3 | 19.89 ± 0.19 | 21.67 | 0.437 / 0.954 | [19.69](../four-family/clef-flash/REPORT.md), [19.92](pass2/clef-flash/REPORT.md), [20.06](pass3/clef-flash/REPORT.md) |
| Claude Haiku 5.5 thinking off | 3 | 19.38 ± 1.09 | 25.56 | 1.439 / 1.683 | [20.50](../claude-haiku-5-5-20261009/nothink/REPORT.md), [18.31](../claude-haiku-5-5-20261009/nothink/pass2/REPORT.md), [19.33](../claude-haiku-5-5-20261009/nothink/pass3/REPORT.md) |
| Wity-1 (off) | 1 | 8.61 (one pass) | 10.21 | 1.291 / 6.214 | [8.61](../wity-20261003/off/REPORT.md) |
| Wity-1 (auto) | 1 | 2.64 (one pass) | 27.50 | 63.534 / 124.721 | [2.64](../wity-20261003/auto/REPORT.md) |

These are descriptive measurements on a fixed dataset; two or three passes do not establish stable rankings. Served model identifiers are preserved in each analysis; Jev returned `jev-1.13.0` on every pass. Matching identifiers do not guarantee immutable provider backends.

The manuscript evaluates six hosted and nine self-hosted settings with three passes each, pairing matching pass indices for composition. Historical composition reports retain their original single-pass controls.

Regenerate from frozen evidence without API calls:

```bash
uv run python paper/analysis/lite_hosted.py --reports
```
