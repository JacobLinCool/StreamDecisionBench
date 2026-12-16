# SDB log-AUC: Gemini Decision 2 (Decisions API) — pass 2

Primary normalized log-AUC over 0.5–8 s: **80.50%**; untimed accuracy: 97.08%.
Equal multiplicative interval ranges receive equal weight. This is a benchmark weighting rule, not an empirical usage distribution.

| Family | Log-AUC (%) |
|---|---:|
| live_debugging | 80.30 |
| procedural_coaching | 78.19 |
| support_call_assist | 81.63 |
| presenter_voice_control | 81.88 |

Quadrature: 256 log-spaced subintervals; maximum change from the preceding grid 0.000548 percentage points across all scenario metrics.
This is numerical convergence, not statistical uncertainty. One recorded pass per setting.

The following diagnostics use the fixed **2 s recording cadence**, not the integrated primary score.

## SDB recording-cadence diagnostics: gemini-decision-2

4 families, 8 scenarios; duration 120 s per scenario, evidence releases every 2 s, 480 logical requests. One final valid response per state; transport failures are retried as configured. HTTP 429 and 5xx honor Retry-After through a shared cooldown within the attempt budget. Requested model: gemini-decision-2. All model scores use recorded responses.

**Untimed decision accuracy: 97.08%; In-force accuracy (failed attempts and retry waits excluded): 84.75%.**

These are recording-cadence diagnostics. The published leaderboard uses normalized log-AUC over 0.5–8 s.

Network-removed in-force accuracy (secondary estimate): 87.49% (range 86.40%–89.41%).

## Family results

| Family | Untimed decision | In-force accuracy | Segment-balanced accuracy | All questions exact (diagnostic) |
|---|---:|---:|---:|---:|
| IDE debugging | 96.67% | 84.58% | 82.70% | 94.17% |
| Assembly | 94.17% | 82.36% | 79.69% | 85.83% |
| Support | 98.33% | 85.95% | 82.39% | 98.33% |
| Presenter voice control | 99.17% | 86.13% | 81.51% | 99.17% |

The application decision contains the model's own route, globally required answers and fields used by that route. Incorrect inactive fields do not lower decision accuracy. The reconstructed timeline anchors each successful attempt's duration at its evidence release, retains postprocessing commit lag, excludes failed attempts, retry waits and dispatch queueing, and recomputes arrival order and acceptance. This differs from observed deployment time; raw-clock results appear separately. Family and overall recording-cadence scores give scenarios equal weight.

## Fitted-remainder removal (secondary)

Approximate send-to-receipt latency by a token-independent intercept plus slopes for uncached input tokens and, for text-generating models, output tokens. This secondary replay removes the intercept of a 10th-percentile regression with nonnegative token slopes. The range uses 500 within-scenario bootstrap samples with blocks of 10 consecutive releases.

Fitted remainder 0.150 s (range 0.090–0.256 s); prefill 83.9 ms/1k tokens; no decode term (the model does not generate text); fastest response 0.154 s; 0 requests clamped at receipt.

| Scope | Recorded-cadence score | Remainder removed (estimate) | Range | Untimed accuracy |
|---|---:|---:|---:|---:|
| Overall | 84.75% | 87.49% | 86.40%–89.41% | 97.08% |
| IDE debugging | 84.58% | 87.08% | 86.08%–88.80% | 96.67% |
| Assembly | 82.36% | 84.99% | 83.93%–86.84% | 94.17% |
| Support | 85.95% | 88.77% | 87.64%–90.75% | 98.33% |
| Presenter voice control | 86.13% | 89.13% | 87.93%–91.24% | 99.17% |

This secondary estimate leaves the primary score unchanged. The token-independent remainder can include network delay, fixed server time and model misspecification; it does not identify network delay or guarantee an upper bound on its effect. The range reflects estimator uncertainty, not variation across repeated model runs. Untimed accuracy is a state-level diagnostic, not an upper bound for arbitrary in-force trajectories.

## Scenario results

| Scenario | Reference transitions | Untimed | In-force accuracy | Response p50 / p95 (s) | Failed requests |
|---|---:|---:|---:|---:|---:|
| lite_debugging_a | 20 | 98.33% | 84.68% | 0.81 / 1.05 | 0 |
| lite_debugging_b | 21 | 95.00% | 84.47% | 0.69 / 1.01 | 0 |
| lite_assembly_a | 21 | 96.67% | 84.26% | 0.70 / 1.00 | 0 |
| lite_assembly_b | 23 | 91.67% | 80.46% | 0.74 / 1.04 | 0 |
| lite_support_a | 22 | 96.67% | 86.90% | 0.45 / 0.90 | 0 |
| lite_support_b | 24 | 100.00% | 85.01% | 0.74 / 0.94 | 0 |
| lite_presenter_a | 24 | 100.00% | 86.56% | 0.61 / 0.90 | 0 |
| lite_presenter_b | 22 | 98.33% | 85.69% | 0.69 / 0.85 | 0 |

## Execution and scoring checks

- Completed 480 states in 8 scenarios; 0 failed logical requests.
- Successful-attempt latency: p50 0.691 s, p95 0.957 s; includes client processing and the recorded service/network path.
- Maximum recorded release lag 0.0113 s; maximum dispatch lag 0.0000 s.
- 13 states have only inactive-field errors, leaving the application decision correct.
- 480 updates accepted on the reconstructed timeline; rejected responses: {}.
- Pipelined execution dispatches a request at every release. A complete newer-source response becomes active atomically; older arrivals cannot overwrite it. Scenarios execute serially.
- Untimed accuracy uses the same responses without another model pass. SDK retries: 0; network timeout: 20 s.
- Protocol: retry_excluded_successful_attempt_v1; at most 32 request workers; scenario concurrency 1.
- The analysis re-scores original events. Recorded-run and analysis-source manifests remain separate for traceability.

Error duration grouped by the source of the decision in force: no decision 3.60 s; correct for its source but wrong for current evidence 115.91 s; wrong for both source and current evidence 26.86 s. These sums span all scenarios; source groups are not causal attribution.

## Transport reliability and raw-clock diagnostics

- Attempt error rate: 29.10% (197 failed attempts / 677 total attempts, including final successes).
- Logical request retry rate: 30.00% (144 retried requests / 480 logical requests).
- Failed attempt types: {"RetryableHTTPError": 197}.
- Failed attempts took 103.641 s in total; excluded failures and retry waits total 8844.316 s, and excluded dispatch queueing totals 10248.360 s. Requests can overlap, so these sums are not the recording's wall-clock duration.
- At most 10 attempts per request; the first retry is immediate, then backoff starts at 0.5 s and is capped at 8 s. SDK retries are disabled.
- The immediate-first-retry rule above applies to transport failures. HTTP 429 and 5xx uses Retry-After (delay-seconds or HTTP-date) as a minimum wait, with a shared episode cooldown. Without that header, bounded backoff starts at 1 s. The server's delay is not capped at 8 s. Concurrency is limited to 32 workers; rate-limit attempts count toward the same attempt budget.

The raw clock retains failures, waits and actual late deliveries. It is a separate diagnostic:

| Scope | Raw in-force accuracy | Raw segment-balanced accuracy |
|---|---:|---:|
| Overall | 19.19% | 16.11% |
| IDE debugging | 8.95% | 10.01% |
| Assembly | 14.91% | 18.13% |
| Support | 33.16% | 25.27% |
| Presenter voice control | 19.74% | 11.03% |

Raw logical request duration, including failed attempts and retry waits: p50 0.817 s, p95 61.891 s; 122 accepted raw-clock updates.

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

- [Task and execution protocol](../../../PROTOCOL.md)
- [Debugging rules](../../../debugging.md), [assembly rules](../../../assembly.md), [support rules](../../../support.md), [presenter rules](../../../presenter.md)
- [Frozen run](../../../../../runs/lite-v1-gemini-decision-2-20261216-pass2-retry-v1/run.json)
- [Frozen episodes](../../../../../runs/lite-v1-gemini-decision-2-20261216-pass2-retry-v1/episodes.json)
- [Release and response events](../../../../../runs/lite-v1-gemini-decision-2-20261216-pass2-retry-v1/events.jsonl)
- [Complete scores, errors and raw-clock diagnostics](analysis.json)

From the repository root, reproduce the report and local baselines without model calls:

```sh
uv run python paper/analysis/lite_reports.py --run runs/lite-v1-gemini-decision-2-20261216-pass2-retry-v1 --out docs/lite/results/gemini-decision-2-20261216/pass2 --label 'Gemini Decision 2 (Decisions API) — pass 2'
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
