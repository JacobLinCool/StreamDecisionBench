# SDB log-AUC: Microsoft Decision 1.1 (OpenRouter) — pass 3

Primary normalized log-AUC over 0.5–8 s: **48.06%**; untimed accuracy: 52.92%.
Equal multiplicative interval ranges receive equal weight. This is a benchmark weighting rule, not an empirical usage distribution.

| Family | Log-AUC (%) |
|---|---:|
| live_debugging | 25.59 |
| procedural_coaching | 64.58 |
| support_call_assist | 35.49 |
| presenter_voice_control | 66.60 |

Quadrature: 256 log-spaced subintervals; maximum change from the preceding grid 0.000301 percentage points across all scenario metrics.
This is numerical convergence, not statistical uncertainty. One recorded pass per setting.

The following diagnostics use the fixed **2 s recording cadence**, not the integrated primary score.

## SDB recording-cadence diagnostics: microsoft/microsoft-decision-1.1

4 families, 8 scenarios; duration 120 s per scenario, evidence releases every 2 s, 480 logical requests. One final valid response per state; transport failures are retried as configured. HTTP 429 and 5xx honor Retry-After through a shared cooldown within the attempt budget. Requested model: microsoft/microsoft-decision-1.1. All model scores use recorded responses.

**Untimed decision accuracy: 52.92%; In-force accuracy (failed attempts and retry waits excluded): 49.27%.**

These are recording-cadence diagnostics. The published leaderboard uses normalized log-AUC over 0.5–8 s.

Network-removed in-force accuracy (secondary estimate): 51.82% (range 51.78%–51.87%).

## Family results

| Family | Untimed decision | In-force accuracy | Segment-balanced accuracy | All questions exact (diagnostic) |
|---|---:|---:|---:|---:|
| IDE debugging | 28.33% | 26.06% | 26.87% | 6.67% |
| Assembly | 70.83% | 66.21% | 57.59% | 23.33% |
| Support | 38.33% | 36.23% | 32.95% | 16.67% |
| Presenter voice control | 74.17% | 68.57% | 63.19% | 15.83% |

The application decision contains the model's own route, globally required answers and fields used by that route. Incorrect inactive fields do not lower decision accuracy. The reconstructed timeline anchors each successful attempt's duration at its evidence release, retains postprocessing commit lag, excludes failed attempts, retry waits and dispatch queueing, and recomputes arrival order and acceptance. This differs from observed deployment time; raw-clock results appear separately. Family and overall recording-cadence scores give scenarios equal weight.

## Fitted-remainder removal (secondary)

Approximate send-to-receipt latency by a token-independent intercept plus slopes for uncached input tokens and, for text-generating models, output tokens. This secondary replay removes the intercept of a 10th-percentile regression with nonnegative token slopes. The range uses 500 within-scenario bootstrap samples with blocks of 10 consecutive releases.

Fitted remainder 0.291 s (range 0.287–0.298 s); prefill 13.1 ms/1k tokens; no decode term (the model does not generate text); fastest response 0.307 s; 0 requests clamped at receipt.

| Scope | Recorded-cadence score | Remainder removed (estimate) | Range | Untimed accuracy |
|---|---:|---:|---:|---:|
| Overall | 49.27% | 51.82% | 51.78%–51.87% | 52.92% |
| IDE debugging | 26.06% | 26.91% | 26.90%–26.93% | 28.33% |
| Assembly | 66.21% | 69.61% | 69.55%–69.68% | 70.83% |
| Support | 36.23% | 38.05% | 38.02%–38.09% | 38.33% |
| Presenter voice control | 68.57% | 72.69% | 72.63%–72.78% | 74.17% |

This secondary estimate leaves the primary score unchanged. The token-independent remainder can include network delay, fixed server time and model misspecification; it does not identify network delay or guarantee an upper bound on its effect. The range reflects estimator uncertainty, not variation across repeated model runs. Untimed accuracy is a state-level diagnostic, not an upper bound for arbitrary in-force trajectories.

## Scenario results

| Scenario | Reference transitions | Untimed | In-force accuracy | Response p50 / p95 (s) | Failed requests |
|---|---:|---:|---:|---:|---:|
| lite_debugging_a | 20 | 30.00% | 26.52% | 0.37 / 0.48 | 0 |
| lite_debugging_b | 21 | 26.67% | 25.60% | 0.37 / 0.51 | 0 |
| lite_assembly_a | 21 | 73.33% | 68.82% | 0.38 / 0.44 | 0 |
| lite_assembly_b | 23 | 68.33% | 63.60% | 0.37 / 0.46 | 0 |
| lite_support_a | 22 | 61.67% | 57.99% | 0.34 / 0.41 | 0 |
| lite_support_b | 24 | 15.00% | 14.48% | 0.34 / 0.42 | 0 |
| lite_presenter_a | 24 | 85.00% | 78.41% | 0.36 / 0.47 | 0 |
| lite_presenter_b | 22 | 63.33% | 58.73% | 0.37 / 0.44 | 0 |

## Execution and scoring checks

- Completed 480 states in 8 scenarios; 0 failed logical requests.
- Successful-attempt latency: p50 0.366 s, p95 0.465 s; includes client processing and the recorded service/network path.
- Maximum recorded release lag 0.0101 s; maximum dispatch lag 0.0000 s.
- 179 states have only inactive-field errors, leaving the application decision correct.
- 479 updates accepted on the reconstructed timeline; rejected responses: {"older_than_active": 1}.
- Pipelined execution dispatches a request at every release. A complete newer-source response becomes active atomically; older arrivals cannot overwrite it. Scenarios execute serially.
- Untimed accuracy uses the same responses without another model pass. SDK retries: 0; network timeout: 20 s.
- Protocol: retry_excluded_successful_attempt_v1; at most 32 request workers; scenario concurrency 1.
- The analysis re-scores original events. Recorded-run and analysis-source manifests remain separate for traceability.

Error duration grouped by the source of the decision in force: no decision 6.02 s; correct for its source but wrong for current evidence 32.11 s; wrong for both source and current evidence 448.89 s. These sums span all scenarios; source groups are not causal attribution.

## Transport reliability and raw-clock diagnostics

- Attempt error rate: 0.00% (0 failed attempts / 480 total attempts, including final successes).
- Logical request retry rate: 0.00% (0 retried requests / 480 logical requests).
- Failed attempt types: {}.
- Failed attempts took 0.000 s in total; excluded failures and retry waits total 0.000 s, and excluded dispatch queueing totals 0.202 s. Requests can overlap, so these sums are not the recording's wall-clock duration.
- At most 5 attempts per request; the first retry is immediate, then backoff starts at 0.5 s and is capped at 8 s. SDK retries are disabled.
- The immediate-first-retry rule above applies to transport failures. HTTP 429 and 5xx uses Retry-After (delay-seconds or HTTP-date) as a minimum wait, with a shared episode cooldown. Without that header, bounded backoff starts at 1 s. The server's delay is not capped at 8 s. Concurrency is limited to 32 workers; rate-limit attempts count toward the same attempt budget.

The raw clock retains failures, waits and actual late deliveries. It is a separate diagnostic:

| Scope | Raw in-force accuracy | Raw segment-balanced accuracy |
|---|---:|---:|
| Overall | 49.26% | 45.14% |
| IDE debugging | 26.06% | 26.87% |
| Assembly | 66.21% | 57.58% |
| Support | 36.23% | 32.95% |
| Presenter voice control | 68.56% | 63.18% |

Raw logical request duration, including failed attempts and retry waits: p50 0.366 s, p95 0.465 s; 479 accepted raw-clock updates.

Exhausted retries or nonretryable errors make a run incomplete; no complete primary score is published. API and response validity determine success. Reference-answer correctness never triggers a retry.

## Simple baselines

Local offline baselines compare answer correctness; their duration scores were not measured.

| Family | First option | Lexical overlap | microsoft/microsoft-decision-1.1 decision |
|---|---:|---:|---:|
| IDE debugging | 0.00% | 0.00% | 28.33% |
| Assembly | 0.00% | 0.00% | 70.83% |
| Support | 1.67% | 0.00% | 38.33% |
| Presenter voice control | 0.00% | 0.00% | 74.17% |

## Error localization

Counts use fields active in the reference decision; a wrong route still makes the whole decision wrong. Several fields can be wrong at one state, so counts cannot be summed into error duration. Branch-field errors can coexist with route errors and do not establish independent capability deficits.

| Scenario | Wrong active fields and state counts | First error ticks |
|---|---|---|
| lite_debugging_a | route: 33, process: 26, rerun_scope: 4, owner: 2 | 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16 |
| lite_debugging_b | route: 35, process: 16, target_result: 9, owner: 6 | 1, 5, 6, 9, 10, 11, 12, 15, 16, 17, 18, 19 |
| lite_assembly_a | route: 13, stage: 4, destination: 3 | 0, 1, 8, 9, 14, 16, 17, 18, 37, 38, 39, 40 |
| lite_assembly_b | route: 19, next_step: 3, destination: 2, target: 2, method: 2, stage: 1 | 6, 7, 8, 10, 11, 22, 23, 32, 33, 38, 39, 40 |
| lite_support_a | recorder: 19, payment_stage: 6, hold_action: 1 | 12, 13, 16, 17, 20, 21, 29, 34, 35, 37, 42, 43 |
| lite_support_b | route: 51, cancellation_action: 2 | 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 |
| lite_presenter_a | slide: 3, question_card: 3, mode: 1, clip_state: 1, host_cue: 1 | 15, 26, 36, 37, 39, 45, 46, 50, 52 |
| lite_presenter_b | slide: 12, mode: 8, question_card: 4, host_cue: 1 | 5, 6, 8, 28, 30, 31, 36, 37, 38, 39, 40, 48 |

## Interpretation limits

One recorded model pass on development scenarios. Adjacent states are dependent; these observations do not establish general model discrimination, repeated-run stability or deployment validity. Release cadence is controlled and has no independent human-timing calibration. The language reference supports a finite authored expression set, rather than arbitrary natural language.

The difference between timed and untimed accuracy is descriptive, not a causal estimate of changing model speed. The current and v0 datasets differ in questions, composition, scenarios and timing rules; their score differences cannot be attributed solely to fan-out. Data and references were frozen before each pass; model mistakes did not trigger question edits or additional model calls for this analysis.

## Reproduction files

- [Task and execution protocol](../../../../PROTOCOL.md)
- [Debugging rules](../../../../debugging.md), [assembly rules](../../../../assembly.md), [support rules](../../../../support.md), [presenter rules](../../../../presenter.md)
- [Frozen run](../../../../../../runs/lite-v1-microsoft-decision-1-1-20261217-pass3-retry-v1/run.json)
- [Frozen episodes](../../../../../../runs/lite-v1-microsoft-decision-1-1-20261217-pass3-retry-v1/episodes.json)
- [Release and response events](../../../../../../runs/lite-v1-microsoft-decision-1-1-20261217-pass3-retry-v1/events.jsonl)
- [Complete scores, errors and raw-clock diagnostics](analysis.json)

From the repository root, reproduce the report and local baselines without model calls:

```sh
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-microsoft-decision-1-1-20261217-pass3-retry-v1 --out docs/lite/results/openrouter-decisions-20261217/microsoft-decision-1-1/pass3 --label 'Microsoft Decision 1.1 (OpenRouter) — pass 3'
```

Token usage includes cached input. Only returned usage is summed; usage for failed requests that returned none is unknown. No cost estimate is inferred here.

```json
{
  "input_tokens": 1604988,
  "cached_tokens": 0,
  "output_tokens": 3120,
  "reasoning_tokens": 0
}
```
