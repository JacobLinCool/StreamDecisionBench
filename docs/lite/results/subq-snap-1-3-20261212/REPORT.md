# SDB log-AUC: SubQ Snap 1.3

Primary normalized log-AUC over 0.5–8 s: **45.37%**; untimed accuracy: 71.67%.
Equal multiplicative interval ranges receive equal weight. This is a benchmark weighting rule, not an empirical usage distribution.

| Family | Log-AUC (%) |
|---|---:|
| live_debugging | 51.34 |
| procedural_coaching | 27.41 |
| support_call_assist | 49.45 |
| presenter_voice_control | 53.27 |

Quadrature: 256 log-spaced subintervals; maximum change from the preceding grid 0.000379 percentage points across all scenario metrics.
This is numerical convergence, not statistical uncertainty. One recorded pass per setting.

The following diagnostics use the fixed **2 s recording cadence**, not the integrated primary score.

## SDB recording-cadence diagnostics: subq-snap-1.3

4 families, 8 scenarios; duration 120 s per scenario, evidence releases every 2 s, 480 logical requests. One final valid response per state; transport failures are retried as configured. HTTP 429 and 5xx honor Retry-After through a shared cooldown within the attempt budget. Requested model: subq-snap-1.3. All model scores use recorded responses.

**Untimed decision accuracy: 71.67%; In-force accuracy (failed attempts and retry waits excluded): 50.09%.**

These are recording-cadence diagnostics. The published leaderboard uses normalized log-AUC over 0.5–8 s.

Network-removed in-force accuracy (secondary estimate): 62.59% (range 58.13%–66.37%).

## Family results

| Family | Untimed decision | In-force accuracy | Segment-balanced accuracy | All questions exact (diagnostic) |
|---|---:|---:|---:|---:|
| IDE debugging | 80.83% | 57.75% | 53.65% | 68.33% |
| Assembly | 43.33% | 31.07% | 27.25% | 43.33% |
| Support | 75.83% | 53.84% | 47.21% | 75.83% |
| Presenter voice control | 86.67% | 57.70% | 48.16% | 86.67% |

The application decision contains the model's own route, globally required answers and fields used by that route. Incorrect inactive fields do not lower decision accuracy. The reconstructed timeline anchors each successful attempt's duration at its evidence release, retains postprocessing commit lag, excludes failed attempts, retry waits and dispatch queueing, and recomputes arrival order and acceptance. This differs from observed deployment time; raw-clock results appear separately. Family and overall recording-cadence scores give scenarios equal weight.

## Fitted-remainder removal (secondary)

Approximate send-to-receipt latency by a token-independent intercept plus slopes for uncached input tokens and, for text-generating models, output tokens. This secondary replay removes the intercept of a 10th-percentile regression with nonnegative token slopes. The range uses 500 within-scenario bootstrap samples with blocks of 10 consecutive releases.

Fitted remainder 1.019 s (range 0.650–1.342 s); prefill 92.3 ms/1k tokens; no decode term (the model does not generate text); fastest response 0.526 s; 17 requests clamped at receipt.

| Scope | Recorded-cadence score | Remainder removed (estimate) | Range | Untimed accuracy |
|---|---:|---:|---:|---:|
| Overall | 50.09% | 62.59% | 58.13%–66.37% | 71.67% |
| IDE debugging | 57.75% | 70.86% | 66.10%–75.01% | 80.83% |
| Assembly | 31.07% | 38.58% | 35.94%–40.85% | 43.33% |
| Support | 53.84% | 66.42% | 62.10%–69.84% | 75.83% |
| Presenter voice control | 57.70% | 74.52% | 68.38%–79.79% | 86.67% |

This secondary estimate leaves the primary score unchanged. The token-independent remainder can include network delay, fixed server time and model misspecification; it does not identify network delay or guarantee an upper bound on its effect. The range reflects estimator uncertainty, not variation across repeated model runs. Untimed accuracy is a state-level diagnostic, not an upper bound for arbitrary in-force trajectories.

## Scenario results

| Scenario | Reference transitions | Untimed | In-force accuracy | Response p50 / p95 (s) | Failed requests |
|---|---:|---:|---:|---:|---:|
| lite_debugging_a | 20 | 80.00% | 59.33% | 1.68 / 2.07 | 0 |
| lite_debugging_b | 21 | 81.67% | 56.17% | 1.81 / 2.18 | 0 |
| lite_assembly_a | 21 | 56.67% | 41.17% | 1.65 / 2.31 | 0 |
| lite_assembly_b | 23 | 30.00% | 20.96% | 1.60 / 2.00 | 0 |
| lite_support_a | 22 | 91.67% | 65.69% | 1.69 / 2.39 | 0 |
| lite_support_b | 24 | 60.00% | 41.99% | 1.59 / 2.04 | 0 |
| lite_presenter_a | 24 | 100.00% | 62.65% | 1.88 / 2.33 | 0 |
| lite_presenter_b | 22 | 73.33% | 52.75% | 1.63 / 2.02 | 0 |

## Execution and scoring checks

- Completed 480 states in 8 scenarios; 0 failed logical requests.
- Successful-attempt latency: p50 1.678 s, p95 2.172 s; includes client processing and the recorded service/network path.
- Maximum recorded release lag 0.0052 s; maximum dispatch lag 0.0000 s.
- 15 states have only inactive-field errors, leaving the application decision correct.
- 475 updates accepted on the reconstructed timeline; rejected responses: {"older_than_active": 4, "after_horizon": 1}.
- Pipelined execution dispatches a request at every release. A complete newer-source response becomes active atomically; older arrivals cannot overwrite it. Scenarios execute serially.
- Untimed accuracy uses the same responses without another model pass. SDK retries: 0; network timeout: 20 s.
- Protocol: retry_excluded_successful_attempt_v1; at most 32 request workers; scenario concurrency 1.
- The analysis re-scores original events. Recorded-run and analysis-source manifests remain separate for traceability.

Error duration grouped by the source of the decision in force: no decision 12.56 s; correct for its source but wrong for current evidence 199.41 s; wrong for both source and current evidence 267.18 s. These sums span all scenarios; source groups are not causal attribution.

## Transport reliability and raw-clock diagnostics

- Attempt error rate: 0.00% (0 failed attempts / 480 total attempts, including final successes).
- Logical request retry rate: 0.00% (0 retried requests / 480 logical requests).
- Failed attempt types: {}.
- Failed attempts took 0.000 s in total; excluded failures and retry waits total 0.000 s, and excluded dispatch queueing totals 0.223 s. Requests can overlap, so these sums are not the recording's wall-clock duration.
- At most 5 attempts per request; the first retry is immediate, then backoff starts at 0.5 s and is capped at 8 s. SDK retries are disabled.
- The immediate-first-retry rule above applies to transport failures. HTTP 429 and 5xx uses Retry-After (delay-seconds or HTTP-date) as a minimum wait, with a shared episode cooldown. Without that header, bounded backoff starts at 1 s. The server's delay is not capped at 8 s. Concurrency is limited to 32 workers; rate-limit attempts count toward the same attempt budget.

The raw clock retains failures, waits and actual late deliveries. It is a separate diagnostic:

| Scope | Raw in-force accuracy | Raw segment-balanced accuracy |
|---|---:|---:|
| Overall | 50.08% | 44.06% |
| IDE debugging | 57.74% | 53.65% |
| Assembly | 31.06% | 27.25% |
| Support | 53.83% | 47.21% |
| Presenter voice control | 57.69% | 48.15% |

Raw logical request duration, including failed attempts and retry waits: p50 1.678 s, p95 2.172 s; 475 accepted raw-clock updates.

Exhausted retries or nonretryable errors make a run incomplete; no complete primary score is published. API and response validity determine success. Reference-answer correctness never triggers a retry.

## Simple baselines

Local offline baselines compare answer correctness; their duration scores were not measured.

| Family | First option | Lexical overlap | subq-snap-1.3 decision |
|---|---:|---:|---:|
| IDE debugging | 0.00% | 0.00% | 80.83% |
| Assembly | 0.00% | 0.00% | 43.33% |
| Support | 1.67% | 0.00% | 75.83% |
| Presenter voice control | 0.00% | 0.00% | 86.67% |

## Error localization

Counts use fields active in the reference decision; a wrong route still makes the whole decision wrong. Several fields can be wrong at one state, so counts cannot be summed into error duration. Branch-field errors can coexist with route errors and do not establish independent capability deficits.

| Scenario | Wrong active fields and state counts | First error ticks |
|---|---|---|
| lite_debugging_a | route: 6, rerun_scope: 3, owner: 3 | 5, 6, 9, 19, 34, 35, 41, 42, 44, 50, 51, 52 |
| lite_debugging_b | route: 9, owner: 6, process: 2, control_action: 1 | 7, 20, 21, 31, 32, 33, 34, 43, 44, 45, 54 |
| lite_assembly_a | route: 12, destination: 10, next_step: 9, method: 5, target: 2 | 0, 1, 3, 10, 12, 13, 14, 15, 16, 17, 18, 27 |
| lite_assembly_b | route: 25, destination: 16, next_step: 12, target: 8, method: 4 | 0, 1, 4, 5, 10, 11, 17, 19, 21, 22, 23, 24 |
| lite_support_a | recorder: 4, hold_action: 1 | 32, 50, 52, 53, 56 |
| lite_support_b | route: 23, repair_target: 13, repair_action: 13 | 26, 27, 28, 30, 31, 34, 36, 37, 38, 39, 40, 41 |
| lite_presenter_a | None | None |
| lite_presenter_b | mode: 9, host_cue: 8 | 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16 |

## Interpretation limits

One recorded model pass on development scenarios. Adjacent states are dependent; these observations do not establish general model discrimination, repeated-run stability or deployment validity. Release cadence is controlled and has no independent human-timing calibration. The language reference supports a finite authored expression set, rather than arbitrary natural language.

The difference between timed and untimed accuracy is descriptive, not a causal estimate of changing model speed. The current and v0 datasets differ in questions, composition, scenarios and timing rules; their score differences cannot be attributed solely to fan-out. Data and references were frozen before each pass; model mistakes did not trigger question edits or additional model calls for this analysis.

## Reproduction files

- [Task and execution protocol](../../PROTOCOL.md)
- [Debugging rules](../../debugging.md), [assembly rules](../../assembly.md), [support rules](../../support.md), [presenter rules](../../presenter.md)
- [Frozen run](../../../../runs/lite-v1-subq-snap-1-3-20261212-pass1-retry-v1/run.json)
- [Frozen episodes](../../../../runs/lite-v1-subq-snap-1-3-20261212-pass1-retry-v1/episodes.json)
- [Release and response events](../../../../runs/lite-v1-subq-snap-1-3-20261212-pass1-retry-v1/events.jsonl)
- [Complete scores, errors and raw-clock diagnostics](analysis.json)

From the repository root, reproduce the report and local baselines without model calls:

```sh
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-subq-snap-1-3-20261212-pass1-retry-v1 --out docs/lite/results/subq-snap-1-3-20261212 --label 'SubQ Snap 1.3'
```

Token usage includes cached input. Only returned usage is summed; usage for failed requests that returned none is unknown. No cost estimate is inferred here.

```json
{
  "input_tokens": 1373942,
  "cached_tokens": 0,
  "output_tokens": 0,
  "reasoning_tokens": 0
}
```
