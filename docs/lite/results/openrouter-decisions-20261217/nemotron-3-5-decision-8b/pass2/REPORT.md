# SDB log-AUC: Nemotron 3.5 Decision 8B (OpenRouter) — pass 2

Primary normalized log-AUC over 0.5–8 s: **56.13%**; untimed accuracy: 60.83%.
Equal multiplicative interval ranges receive equal weight. This is a benchmark weighting rule, not an empirical usage distribution.

| Family | Log-AUC (%) |
|---|---:|
| live_debugging | 65.46 |
| procedural_coaching | 52.76 |
| support_call_assist | 53.01 |
| presenter_voice_control | 53.29 |

Quadrature: 256 log-spaced subintervals; maximum change from the preceding grid 0.000359 percentage points across all scenario metrics.
This is numerical convergence, not statistical uncertainty. One recorded pass per setting.

The following diagnostics use the fixed **2 s recording cadence**, not the integrated primary score.

## SDB recording-cadence diagnostics: nvidia/nemotron-3.5-decision-8b

4 families, 8 scenarios; duration 120 s per scenario, evidence releases every 2 s, 480 logical requests. One final valid response per state; transport failures are retried as configured. HTTP 429 and 5xx honor Retry-After through a shared cooldown within the attempt budget. Requested model: nvidia/nemotron-3.5-decision-8b. All model scores use recorded responses.

**Untimed decision accuracy: 60.83%; In-force accuracy (failed attempts and retry waits excluded): 57.38%.**

These are recording-cadence diagnostics. The published leaderboard uses normalized log-AUC over 0.5–8 s.

Network-removed in-force accuracy (secondary estimate): 59.30% (range 59.21%–59.35%).

## Family results

| Family | Untimed decision | In-force accuracy | Segment-balanced accuracy | All questions exact (diagnostic) |
|---|---:|---:|---:|---:|
| IDE debugging | 69.17% | 66.50% | 67.05% | 27.50% |
| Assembly | 57.50% | 54.00% | 49.05% | 18.33% |
| Support | 57.50% | 54.21% | 50.48% | 27.50% |
| Presenter voice control | 59.17% | 54.82% | 49.43% | 43.33% |

The application decision contains the model's own route, globally required answers and fields used by that route. Incorrect inactive fields do not lower decision accuracy. The reconstructed timeline anchors each successful attempt's duration at its evidence release, retains postprocessing commit lag, excludes failed attempts, retry waits and dispatch queueing, and recomputes arrival order and acceptance. This differs from observed deployment time; raw-clock results appear separately. Family and overall recording-cadence scores give scenarios equal weight.

## Fitted-remainder removal (secondary)

Approximate send-to-receipt latency by a token-independent intercept plus slopes for uncached input tokens and, for text-generating models, output tokens. This secondary replay removes the intercept of a 10th-percentile regression with nonnegative token slopes. The range uses 500 within-scenario bootstrap samples with blocks of 10 consecutive releases.

Fitted remainder 0.202 s (range 0.193–0.207 s); prefill 8.6 ms/1k tokens; no decode term (the model does not generate text); fastest response 0.264 s; 0 requests clamped at receipt.

| Scope | Recorded-cadence score | Remainder removed (estimate) | Range | Untimed accuracy |
|---|---:|---:|---:|---:|
| Overall | 57.38% | 59.30% | 59.21%–59.35% | 60.83% |
| IDE debugging | 66.50% | 68.35% | 68.27%–68.40% | 69.17% |
| Assembly | 54.00% | 55.85% | 55.77%–55.90% | 57.50% |
| Support | 54.21% | 56.15% | 56.06%–56.20% | 57.50% |
| Presenter voice control | 54.82% | 56.85% | 56.76%–56.90% | 59.17% |

This secondary estimate leaves the primary score unchanged. The token-independent remainder can include network delay, fixed server time and model misspecification; it does not identify network delay or guarantee an upper bound on its effect. The range reflects estimator uncertainty, not variation across repeated model runs. Untimed accuracy is a state-level diagnostic, not an upper bound for arbitrary in-force trajectories.

## Scenario results

| Scenario | Reference transitions | Untimed | In-force accuracy | Response p50 / p95 (s) | Failed requests |
|---|---:|---:|---:|---:|---:|
| lite_debugging_a | 20 | 61.67% | 59.80% | 0.37 / 0.66 | 0 |
| lite_debugging_b | 21 | 76.67% | 73.19% | 0.37 / 0.68 | 0 |
| lite_assembly_a | 21 | 53.33% | 50.61% | 0.39 / 0.61 | 0 |
| lite_assembly_b | 23 | 61.67% | 57.39% | 0.40 / 0.66 | 0 |
| lite_support_a | 22 | 88.33% | 83.11% | 0.35 / 0.47 | 0 |
| lite_support_b | 24 | 26.67% | 25.31% | 0.34 / 1.63 | 0 |
| lite_presenter_a | 24 | 73.33% | 67.72% | 0.40 / 0.66 | 0 |
| lite_presenter_b | 22 | 45.00% | 41.93% | 0.39 / 0.50 | 0 |

## Execution and scoring checks

- Completed 480 states in 8 scenarios; 0 failed logical requests.
- Successful-attempt latency: p50 0.376 s, p95 0.670 s; includes client processing and the recorded service/network path.
- Maximum recorded release lag 0.0101 s; maximum dispatch lag 0.0000 s.
- 152 states have only inactive-field errors, leaving the application decision correct.
- 480 updates accepted on the reconstructed timeline; rejected responses: {}.
- Pipelined execution dispatches a request at every release. A complete newer-source response becomes active atomically; older arrivals cannot overwrite it. Scenarios execute serially.
- Untimed accuracy uses the same responses without another model pass. SDK retries: 0; network timeout: 20 s.
- Protocol: retry_excluded_successful_attempt_v1; at most 32 request workers; scenario concurrency 1.
- The analysis re-scores original events. Recorded-run and analysis-source manifests remain separate for traceability.

Error duration grouped by the source of the decision in force: no decision 3.04 s; correct for its source but wrong for current evidence 36.58 s; wrong for both source and current evidence 369.51 s. These sums span all scenarios; source groups are not causal attribution.

## Transport reliability and raw-clock diagnostics

- Attempt error rate: 0.00% (0 failed attempts / 480 total attempts, including final successes).
- Logical request retry rate: 0.00% (0 retried requests / 480 logical requests).
- Failed attempt types: {}.
- Failed attempts took 0.000 s in total; excluded failures and retry waits total 0.000 s, and excluded dispatch queueing totals 0.211 s. Requests can overlap, so these sums are not the recording's wall-clock duration.
- At most 10 attempts per request; the first retry is immediate, then backoff starts at 0.5 s and is capped at 8 s. SDK retries are disabled.
- The immediate-first-retry rule above applies to transport failures. HTTP 429 and 5xx uses Retry-After (delay-seconds or HTTP-date) as a minimum wait, with a shared episode cooldown. Without that header, bounded backoff starts at 1 s. The server's delay is not capped at 8 s. Concurrency is limited to 32 workers; rate-limit attempts count toward the same attempt budget.

The raw clock retains failures, waits and actual late deliveries. It is a separate diagnostic:

| Scope | Raw in-force accuracy | Raw segment-balanced accuracy |
|---|---:|---:|
| Overall | 57.38% | 54.00% |
| IDE debugging | 66.49% | 67.04% |
| Assembly | 53.99% | 49.04% |
| Support | 54.21% | 50.47% |
| Presenter voice control | 54.82% | 49.43% |

Raw logical request duration, including failed attempts and retry waits: p50 0.376 s, p95 0.670 s; 480 accepted raw-clock updates.

Exhausted retries or nonretryable errors make a run incomplete; no complete primary score is published. API and response validity determine success. Reference-answer correctness never triggers a retry.

## Simple baselines

Local offline baselines compare answer correctness; their duration scores were not measured.

| Family | First option | Lexical overlap | nvidia/nemotron-3.5-decision-8b decision |
|---|---:|---:|---:|
| IDE debugging | 0.00% | 0.00% | 69.17% |
| Assembly | 0.00% | 0.00% | 57.50% |
| Support | 1.67% | 0.00% | 57.50% |
| Presenter voice control | 0.00% | 0.00% | 59.17% |

## Error localization

Counts use fields active in the reference decision; a wrong route still makes the whole decision wrong. Several fields can be wrong at one state, so counts cannot be summed into error duration. Branch-field errors can coexist with route errors and do not establish independent capability deficits.

| Scenario | Wrong active fields and state counts | First error ticks |
|---|---|---|
| lite_debugging_a | route: 20, rerun_scope: 2, owner: 1 | 5, 6, 8, 16, 17, 18, 19, 22, 25, 26, 27, 28 |
| lite_debugging_b | route: 12, rerun_scope: 3, control_action: 2, owner: 2, process: 1 | 11, 12, 18, 20, 21, 24, 26, 32, 37, 38, 44, 45 |
| lite_assembly_a | route: 27, target: 8, destination: 8, next_step: 6, method: 5, stage: 3 | 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 31, 32 |
| lite_assembly_b | route: 18, method: 8, target: 7, next_step: 4, destination: 3 | 1, 8, 9, 10, 11, 22, 24, 25, 26, 27, 32, 33 |
| lite_support_a | recorder: 7 | 50, 52, 53, 54, 55, 56, 57 |
| lite_support_b | route: 44 | 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16 |
| lite_presenter_a | mode: 16, clip_state: 9 | 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28 |
| lite_presenter_b | slide: 21, mode: 9, clip_state: 7, question_card: 3 | 10, 12, 13, 14, 15, 16, 17, 18, 19, 23, 25, 26 |

## Interpretation limits

One recorded model pass on development scenarios. Adjacent states are dependent; these observations do not establish general model discrimination, repeated-run stability or deployment validity. Release cadence is controlled and has no independent human-timing calibration. The language reference supports a finite authored expression set, rather than arbitrary natural language.

The difference between timed and untimed accuracy is descriptive, not a causal estimate of changing model speed. The current and v0 datasets differ in questions, composition, scenarios and timing rules; their score differences cannot be attributed solely to fan-out. Data and references were frozen before each pass; model mistakes did not trigger question edits or additional model calls for this analysis.

## Reproduction files

- [Task and execution protocol](../../../../PROTOCOL.md)
- [Debugging rules](../../../../debugging.md), [assembly rules](../../../../assembly.md), [support rules](../../../../support.md), [presenter rules](../../../../presenter.md)
- [Frozen run](../../../../../../runs/lite-v1-nemotron-3-5-decision-8b-20261217-pass2-retry-v1/run.json)
- [Frozen episodes](../../../../../../runs/lite-v1-nemotron-3-5-decision-8b-20261217-pass2-retry-v1/episodes.json)
- [Release and response events](../../../../../../runs/lite-v1-nemotron-3-5-decision-8b-20261217-pass2-retry-v1/events.jsonl)
- [Complete scores, errors and raw-clock diagnostics](analysis.json)

From the repository root, reproduce the report and local baselines without model calls:

```sh
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-nemotron-3-5-decision-8b-20261217-pass2-retry-v1 --out docs/lite/results/openrouter-decisions-20261217/nemotron-3-5-decision-8b/pass2 --label 'Nemotron 3.5 Decision 8B (OpenRouter) — pass 2'
```

Token usage includes cached input. Only returned usage is summed; usage for failed requests that returned none is unknown. No cost estimate is inferred here.

```json
{
  "input_tokens": 7204748,
  "cached_tokens": 0,
  "output_tokens": 3120,
  "reasoning_tokens": 0
}
```
