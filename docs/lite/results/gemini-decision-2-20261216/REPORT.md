# SDB log-AUC: Gemini Decision 2 (Decisions API) — pass 1

Primary normalized log-AUC over 0.5–8 s: **81.68%**; untimed accuracy: 97.08%.
Equal multiplicative interval ranges receive equal weight. This is a benchmark weighting rule, not an empirical usage distribution.

| Family | Log-AUC (%) |
|---|---:|
| live_debugging | 84.31 |
| procedural_coaching | 77.95 |
| support_call_assist | 84.87 |
| presenter_voice_control | 79.60 |

Quadrature: 256 log-spaced subintervals; maximum change from the preceding grid 0.000559 percentage points across all scenario metrics.
This is numerical convergence, not statistical uncertainty. One recorded pass per setting.

The following diagnostics use the fixed **2 s recording cadence**, not the integrated primary score.

## SDB recording-cadence diagnostics: gemini-decision-2

4 families, 8 scenarios; duration 120 s per scenario, evidence releases every 2 s, 480 logical requests. One final valid response per state; transport failures are retried as configured. HTTP 429 and 5xx honor Retry-After through a shared cooldown within the attempt budget. Requested model: gemini-decision-2. All model scores use recorded responses.

**Untimed decision accuracy: 97.08%; In-force accuracy (failed attempts and retry waits excluded): 85.53%.**

These are recording-cadence diagnostics. The published leaderboard uses normalized log-AUC over 0.5–8 s.

Network-removed in-force accuracy (secondary estimate): 85.53% (range 85.53%–86.79%).

## Family results

| Family | Untimed decision | In-force accuracy | Segment-balanced accuracy | All questions exact (diagnostic) |
|---|---:|---:|---:|---:|
| IDE debugging | 96.67% | 87.53% | 85.70% | 94.17% |
| Assembly | 94.17% | 82.12% | 78.65% | 85.83% |
| Support | 98.33% | 88.43% | 85.09% | 98.33% |
| Presenter voice control | 99.17% | 84.02% | 79.59% | 99.17% |

The application decision contains the model's own route, globally required answers and fields used by that route. Incorrect inactive fields do not lower decision accuracy. The reconstructed timeline anchors each successful attempt's duration at its evidence release, retains postprocessing commit lag, excludes failed attempts, retry waits and dispatch queueing, and recomputes arrival order and acceptance. This differs from observed deployment time; raw-clock results appear separately. Family and overall recording-cadence scores give scenarios equal weight.

## Fitted-remainder removal (secondary)

Approximate send-to-receipt latency by a token-independent intercept plus slopes for uncached input tokens and, for text-generating models, output tokens. This secondary replay removes the intercept of a 10th-percentile regression with nonnegative token slopes. The range uses 500 within-scenario bootstrap samples with blocks of 10 consecutive releases.

Fitted remainder 0.000 s (range 0.000–0.069 s); prefill 149.1 ms/1k tokens; no decode term (the model does not generate text); fastest response 0.175 s; 0 requests clamped at receipt.

| Scope | Recorded-cadence score | Remainder removed (estimate) | Range | Untimed accuracy |
|---|---:|---:|---:|---:|
| Overall | 85.53% | 85.53% | 85.53%–86.79% | 97.08% |
| IDE debugging | 87.53% | 87.53% | 87.53%–88.69% | 96.67% |
| Assembly | 82.12% | 82.12% | 82.12%–83.33% | 94.17% |
| Support | 88.43% | 88.43% | 88.43%–89.73% | 98.33% |
| Presenter voice control | 84.02% | 84.02% | 84.02%–85.41% | 99.17% |

Unconstrained intercept -0.004385 s (range -0.075127–0.069194 s). Extrapolation to zero tokens can be negative; negative latency cannot be removed, so replay projects it to zero. analysis.json retains the unconstrained estimate. Scores and recordings are unchanged.

This secondary estimate leaves the primary score unchanged. The token-independent remainder can include network delay, fixed server time and model misspecification; it does not identify network delay or guarantee an upper bound on its effect. The range reflects estimator uncertainty, not variation across repeated model runs. Untimed accuracy is a state-level diagnostic, not an upper bound for arbitrary in-force trajectories.

## Scenario results

| Scenario | Reference transitions | Untimed | In-force accuracy | Response p50 / p95 (s) | Failed requests |
|---|---:|---:|---:|---:|---:|
| lite_debugging_a | 20 | 98.33% | 87.98% | 0.61 / 0.92 | 0 |
| lite_debugging_b | 21 | 95.00% | 87.09% | 0.46 / 0.80 | 0 |
| lite_assembly_a | 21 | 96.67% | 85.83% | 0.63 / 1.14 | 0 |
| lite_assembly_b | 23 | 91.67% | 78.41% | 0.79 / 1.06 | 0 |
| lite_support_a | 22 | 96.67% | 87.34% | 0.58 / 0.86 | 0 |
| lite_support_b | 24 | 100.00% | 89.53% | 0.45 / 0.79 | 0 |
| lite_presenter_a | 24 | 100.00% | 83.31% | 0.70 / 1.06 | 0 |
| lite_presenter_b | 22 | 98.33% | 84.74% | 0.73 / 1.17 | 0 |

## Execution and scoring checks

- Completed 480 states in 8 scenarios; 0 failed logical requests.
- Successful-attempt latency: p50 0.636 s, p95 0.986 s; includes client processing and the recorded service/network path.
- Maximum recorded release lag 0.0101 s; maximum dispatch lag 0.0000 s.
- 13 states have only inactive-field errors, leaving the application decision correct.
- 480 updates accepted on the reconstructed timeline; rejected responses: {}.
- Pipelined execution dispatches a request at every release. A complete newer-source response becomes active atomically; older arrivals cannot overwrite it. Scenarios execute serially.
- Untimed accuracy uses the same responses without another model pass. SDK retries: 0; network timeout: 20 s.
- Protocol: retry_excluded_successful_attempt_v1; at most 32 request workers; scenario concurrency 1.
- The analysis re-scores original events. Recorded-run and analysis-source manifests remain separate for traceability.

Error duration grouped by the source of the decision in force: no decision 3.74 s; correct for its source but wrong for current evidence 109.20 s; wrong for both source and current evidence 26.00 s. These sums span all scenarios; source groups are not causal attribution.

## Transport reliability and raw-clock diagnostics

- Attempt error rate: 30.84% (214 failed attempts / 694 total attempts, including final successes).
- Logical request retry rate: 26.25% (126 retried requests / 480 logical requests).
- Failed attempt types: {"RetryableHTTPError": 214}.
- Failed attempts took 92.898 s in total; excluded failures and retry waits total 9962.836 s, and excluded dispatch queueing totals 8884.556 s. Requests can overlap, so these sums are not the recording's wall-clock duration.
- At most 10 attempts per request; the first retry is immediate, then backoff starts at 0.5 s and is capped at 8 s. SDK retries are disabled.
- The immediate-first-retry rule above applies to transport failures. HTTP 429 and 5xx uses Retry-After (delay-seconds or HTTP-date) as a minimum wait, with a shared episode cooldown. Without that header, bounded backoff starts at 1 s. The server's delay is not capped at 8 s. Concurrency is limited to 32 workers; rate-limit attempts count toward the same attempt budget.

The raw clock retains failures, waits and actual late deliveries. It is a separate diagnostic:

| Scope | Raw in-force accuracy | Raw segment-balanced accuracy |
|---|---:|---:|
| Overall | 29.99% | 26.95% |
| IDE debugging | 45.43% | 44.25% |
| Assembly | 13.35% | 17.26% |
| Support | 55.11% | 43.69% |
| Presenter voice control | 6.07% | 2.61% |

Raw logical request duration, including failed attempts and retry waits: p50 0.713 s, p95 120.564 s; 166 accepted raw-clock updates.

Exhausted retries or nonretryable errors make a run incomplete; no complete primary score is published. API and response validity determine success. Reference-answer correctness never triggers a retry.

## Simple baselines

Local offline baselines compare answer correctness; their duration scores were not measured.

| Family | First option | Lexical overlap | gemini-decision-2 decision |
|---|---:|---:|---:|
| IDE debugging | 0.00% | 0.00% | 96.67% |
| Assembly | 0.00% | 0.00% | 94.17% |
| Support | 1.67% | 0.00% | 98.33% |
| Presenter voice control | 0.00% | 0.00% | 99.17% |

## Error localization

Counts use fields active in the reference decision; a wrong route still makes the whole decision wrong. Several fields can be wrong at one state, so counts cannot be summed into error duration. Branch-field errors can coexist with route errors and do not establish independent capability deficits.

| Scenario | Wrong active fields and state counts | First error ticks |
|---|---|---|
| lite_debugging_a | rerun_scope: 1 | 58 |
| lite_debugging_b | route: 3, rerun_scope: 1 | 11, 12, 49 |
| lite_assembly_a | route: 2 | 39, 40 |
| lite_assembly_b | route: 5, next_step: 1, destination: 1 | 38, 39, 43, 47, 51 |
| lite_support_a | recorder: 2 | 50, 53 |
| lite_support_b | None | None |
| lite_presenter_a | None | None |
| lite_presenter_b | host_cue: 1 | 20 |

## Interpretation limits

One recorded model pass on development scenarios. Adjacent states are dependent; these observations do not establish general model discrimination, repeated-run stability or deployment validity. Release cadence is controlled and has no independent human-timing calibration. The language reference supports a finite authored expression set, rather than arbitrary natural language.

The difference between timed and untimed accuracy is descriptive, not a causal estimate of changing model speed. The current and v0 datasets differ in questions, composition, scenarios and timing rules; their score differences cannot be attributed solely to fan-out. Data and references were frozen before each pass; model mistakes did not trigger question edits or additional model calls for this analysis.

## Reproduction files

- [Task and execution protocol](../../PROTOCOL.md)
- [Debugging rules](../../debugging.md), [assembly rules](../../assembly.md), [support rules](../../support.md), [presenter rules](../../presenter.md)
- [Frozen run](../../../../runs/lite-v1-gemini-decision-2-20261216-pass1-retry-v1/run.json)
- [Frozen episodes](../../../../runs/lite-v1-gemini-decision-2-20261216-pass1-retry-v1/episodes.json)
- [Release and response events](../../../../runs/lite-v1-gemini-decision-2-20261216-pass1-retry-v1/events.jsonl)
- [Complete scores, errors and raw-clock diagnostics](analysis.json)

From the repository root, reproduce the report and local baselines without model calls:

```sh
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-gemini-decision-2-20261216-pass1-retry-v1 --out docs/lite/results/gemini-decision-2-20261216 --label 'Gemini Decision 2 (Decisions API) — pass 1'
```

Token usage includes cached input. Only returned usage is summed; usage for failed requests that returned none is unknown. No cost estimate is inferred here.

```json
{
  "input_tokens": 1448920,
  "cached_tokens": 0,
  "output_tokens": 0,
  "reasoning_tokens": 0
}
```
