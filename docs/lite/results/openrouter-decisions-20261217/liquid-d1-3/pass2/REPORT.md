# SDB log-AUC: Liquid d1.3 (OpenRouter) — pass 2

Primary normalized log-AUC over 0.5–8 s: **78.38%**; untimed accuracy: 89.58%.
Equal multiplicative interval ranges receive equal weight. This is a benchmark weighting rule, not an empirical usage distribution.

| Family | Log-AUC (%) |
|---|---:|
| live_debugging | 81.55 |
| procedural_coaching | 71.05 |
| support_call_assist | 85.77 |
| presenter_voice_control | 75.15 |

Quadrature: 256 log-spaced subintervals; maximum change from the preceding grid 0.000443 percentage points across all scenario metrics.
This is numerical convergence, not statistical uncertainty. One recorded pass per setting.

The following diagnostics use the fixed **2 s recording cadence**, not the integrated primary score.

## SDB recording-cadence diagnostics: liquid/d1.3

4 families, 8 scenarios; duration 120 s per scenario, evidence releases every 2 s, 480 logical requests. One final valid response per state; transport failures are retried as configured. HTTP 429 and 5xx honor Retry-After through a shared cooldown within the attempt budget. Requested model: liquid/d1.3. All model scores use recorded responses.

**Untimed decision accuracy: 89.58%; In-force accuracy (failed attempts and retry waits excluded): 81.29%.**

These are recording-cadence diagnostics. The published leaderboard uses normalized log-AUC over 0.5–8 s.

Network-removed in-force accuracy (secondary estimate): 85.89% (range 85.74%–86.09%).

## Family results

| Family | Untimed decision | In-force accuracy | Segment-balanced accuracy | All questions exact (diagnostic) |
|---|---:|---:|---:|---:|
| IDE debugging | 91.67% | 84.18% | 81.47% | 70.83% |
| Assembly | 80.83% | 73.60% | 68.28% | 59.17% |
| Support | 97.50% | 88.87% | 85.76% | 36.67% |
| Presenter voice control | 88.33% | 78.50% | 77.38% | 88.33% |

The application decision contains the model's own route, globally required answers and fields used by that route. Incorrect inactive fields do not lower decision accuracy. The reconstructed timeline anchors each successful attempt's duration at its evidence release, retains postprocessing commit lag, excludes failed attempts, retry waits and dispatch queueing, and recomputes arrival order and acceptance. This differs from observed deployment time; raw-clock results appear separately. Family and overall recording-cadence scores give scenarios equal weight.

## Fitted-remainder removal (secondary)

Approximate send-to-receipt latency by a token-independent intercept plus slopes for uncached input tokens and, for text-generating models, output tokens. This secondary replay removes the intercept of a 10th-percentile regression with nonnegative token slopes. The range uses 500 within-scenario bootstrap samples with blocks of 10 consecutive releases.

Fitted remainder 0.273 s (range 0.264–0.284 s); prefill 41.0 ms/1k tokens; no decode term (the model does not generate text); fastest response 0.326 s; 0 requests clamped at receipt.

| Scope | Recorded-cadence score | Remainder removed (estimate) | Range | Untimed accuracy |
|---|---:|---:|---:|---:|
| Overall | 81.29% | 85.89% | 85.74%–86.09% | 89.58% |
| IDE debugging | 84.18% | 88.39% | 88.25%–88.57% | 91.67% |
| Assembly | 73.60% | 77.69% | 77.56%–77.86% | 80.83% |
| Support | 88.87% | 93.98% | 93.82%–94.20% | 97.50% |
| Presenter voice control | 78.50% | 83.50% | 83.34%–83.71% | 88.33% |

This secondary estimate leaves the primary score unchanged. The token-independent remainder can include network delay, fixed server time and model misspecification; it does not identify network delay or guarantee an upper bound on its effect. The range reflects estimator uncertainty, not variation across repeated model runs. Untimed accuracy is a state-level diagnostic, not an upper bound for arbitrary in-force trajectories.

## Scenario results

| Scenario | Reference transitions | Untimed | In-force accuracy | Response p50 / p95 (s) | Failed requests |
|---|---:|---:|---:|---:|---:|
| lite_debugging_a | 20 | 91.67% | 84.76% | 0.43 / 0.63 | 0 |
| lite_debugging_b | 21 | 91.67% | 83.61% | 0.43 / 0.77 | 0 |
| lite_assembly_a | 21 | 81.67% | 74.47% | 0.48 / 0.64 | 0 |
| lite_assembly_b | 23 | 80.00% | 72.72% | 0.48 / 0.76 | 0 |
| lite_support_a | 22 | 95.00% | 87.34% | 0.39 / 0.61 | 0 |
| lite_support_b | 24 | 100.00% | 90.39% | 0.42 / 0.90 | 0 |
| lite_presenter_a | 24 | 96.67% | 86.07% | 0.47 / 0.92 | 0 |
| lite_presenter_b | 22 | 80.00% | 70.92% | 0.48 / 0.99 | 0 |

## Execution and scoring checks

- Completed 480 states in 8 scenarios; 0 failed logical requests.
- Successful-attempt latency: p50 0.449 s, p95 0.909 s; includes client processing and the recorded service/network path.
- Maximum recorded release lag 0.0101 s; maximum dispatch lag 0.0000 s.
- 124 states have only inactive-field errors, leaving the application decision correct.
- 480 updates accepted on the reconstructed timeline; rejected responses: {}.
- Pipelined execution dispatches a request at every release. A complete newer-source response becomes active atomically; older arrivals cannot overwrite it. Scenarios execute serially.
- Untimed accuracy uses the same responses without another model pass. SDK retries: 0; network timeout: 20 s.
- Protocol: retry_excluded_successful_attempt_v1; at most 32 request workers; scenario concurrency 1.
- The analysis re-scores original events. Recorded-run and analysis-source manifests remain separate for traceability.

Error duration grouped by the source of the decision in force: no decision 4.48 s; correct for its source but wrong for current evidence 77.22 s; wrong for both source and current evidence 97.96 s. These sums span all scenarios; source groups are not causal attribution.

## Transport reliability and raw-clock diagnostics

- Attempt error rate: 0.00% (0 failed attempts / 480 total attempts, including final successes).
- Logical request retry rate: 0.00% (0 retried requests / 480 logical requests).
- Failed attempt types: {}.
- Failed attempts took 0.000 s in total; excluded failures and retry waits total 0.000 s, and excluded dispatch queueing totals 0.188 s. Requests can overlap, so these sums are not the recording's wall-clock duration.
- At most 5 attempts per request; the first retry is immediate, then backoff starts at 0.5 s and is capped at 8 s. SDK retries are disabled.
- The immediate-first-retry rule above applies to transport failures. HTTP 429 and 5xx uses Retry-After (delay-seconds or HTTP-date) as a minimum wait, with a shared episode cooldown. Without that header, bounded backoff starts at 1 s. The server's delay is not capped at 8 s. Concurrency is limited to 32 workers; rate-limit attempts count toward the same attempt budget.

The raw clock retains failures, waits and actual late deliveries. It is a separate diagnostic:

| Scope | Raw in-force accuracy | Raw segment-balanced accuracy |
|---|---:|---:|
| Overall | 81.28% | 78.21% |
| IDE debugging | 84.18% | 81.46% |
| Assembly | 73.59% | 68.27% |
| Support | 88.86% | 85.75% |
| Presenter voice control | 78.49% | 77.37% |

Raw logical request duration, including failed attempts and retry waits: p50 0.449 s, p95 0.909 s; 480 accepted raw-clock updates.

Exhausted retries or nonretryable errors make a run incomplete; no complete primary score is published. API and response validity determine success. Reference-answer correctness never triggers a retry.

## Simple baselines

Local offline baselines compare answer correctness; their duration scores were not measured.

| Family | First option | Lexical overlap | liquid/d1.3 decision |
|---|---:|---:|---:|
| IDE debugging | 0.00% | 0.00% | 91.67% |
| Assembly | 0.00% | 0.00% | 80.83% |
| Support | 1.67% | 0.00% | 97.50% |
| Presenter voice control | 0.00% | 0.00% | 88.33% |

## Error localization

Counts use fields active in the reference decision; a wrong route still makes the whole decision wrong. Several fields can be wrong at one state, so counts cannot be summed into error duration. Branch-field errors can coexist with route errors and do not establish independent capability deficits.

| Scenario | Wrong active fields and state counts | First error ticks |
|---|---|---|
| lite_debugging_a | rerun_scope: 3, inspect_file: 2 | 10, 14, 15, 34, 35 |
| lite_debugging_b | route: 4, owner: 3 | 20, 32, 33, 34, 45 |
| lite_assembly_a | route: 11, destination: 3, next_step: 1 | 12, 16, 17, 18, 31, 32, 39, 40, 47, 48, 49 |
| lite_assembly_b | route: 12, destination: 2, target: 2, method: 2, next_step: 1 | 10, 11, 24, 25, 38, 39, 40, 41, 42, 43, 48, 49 |
| lite_support_a | recorder: 3 | 50, 52, 53 |
| lite_support_b | None | None |
| lite_presenter_a | host_cue: 2 | 1, 2 |
| lite_presenter_b | host_cue: 10, slide: 4, mode: 3 | 0, 1, 3, 5, 6, 7, 8, 20, 21, 22, 24, 25 |

## Interpretation limits

One recorded model pass on development scenarios. Adjacent states are dependent; these observations do not establish general model discrimination, repeated-run stability or deployment validity. Release cadence is controlled and has no independent human-timing calibration. The language reference supports a finite authored expression set, rather than arbitrary natural language.

The difference between timed and untimed accuracy is descriptive, not a causal estimate of changing model speed. The current and v0 datasets differ in questions, composition, scenarios and timing rules; their score differences cannot be attributed solely to fan-out. Data and references were frozen before each pass; model mistakes did not trigger question edits or additional model calls for this analysis.

## Reproduction files

- [Task and execution protocol](../../../../PROTOCOL.md)
- [Debugging rules](../../../../debugging.md), [assembly rules](../../../../assembly.md), [support rules](../../../../support.md), [presenter rules](../../../../presenter.md)
- [Frozen run](../../../../../../runs/lite-v1-liquid-d1-3-20261217-pass2-retry-v1/run.json)
- [Frozen episodes](../../../../../../runs/lite-v1-liquid-d1-3-20261217-pass2-retry-v1/episodes.json)
- [Release and response events](../../../../../../runs/lite-v1-liquid-d1-3-20261217-pass2-retry-v1/events.jsonl)
- [Complete scores, errors and raw-clock diagnostics](analysis.json)

From the repository root, reproduce the report and local baselines without model calls:

```sh
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-liquid-d1-3-20261217-pass2-retry-v1 --out docs/lite/results/openrouter-decisions-20261217/liquid-d1-3/pass2 --label 'Liquid d1.3 (OpenRouter) — pass 2'
```

Token usage includes cached input. Only returned usage is summed; usage for failed requests that returned none is unknown. No cost estimate is inferred here.

```json
{
  "input_tokens": 1449011,
  "cached_tokens": 0,
  "output_tokens": 0,
  "reasoning_tokens": 0
}
```
