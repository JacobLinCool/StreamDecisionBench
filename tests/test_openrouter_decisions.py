"""OpenRouter Decisions wire format, error handling and CLI provenance."""

import json
import sys

import httpx
import pytest

from streamdecisionbench.adapters.base import RetryableHTTPError
from streamdecisionbench.adapters.openrouter_decisions import (
    OpenRouterDecisionsAdapter,
    OpenRouterDecisionsAPIError,
    model_error,
)
from streamdecisionbench.jev import INVALID, ContractError, committed_answer, validate_response

MODEL = "liquid/d1.3-ultra"
REQUEST = {"state": {"message": "An outage"}, "questions": {
    "team": {"type": "choice", "instructions": "Who handles it?",
             "criteria": {"K2": "support: Outages", "K1": None}},
    "urgent": {"type": "noul", "instructions": "Is it urgent?", "criteria": {"true": "act now"}},
    "severity": {"type": "score", "instructions": "Impact?", "criteria": ["Minor", "Major", "Critical"]},
}}


def result(model=MODEL):
    # Shaped like the documented response, including fields the adapter drops.
    return {"id": "gen-dec-1", "model": model, "provider": "Liquid", "truncated": False, "answers": {
        "team": {"type": "choice", "choice": "K2", "probabilities": {"K2": 0.9, "K1": 0.1}, "confidence": 0.53,
                 "evidence": [{"text": "outage"}]},
        "urgent": {"type": "noul", "noul": 0.92, "confidence": 0.84},
        "severity": {"type": "score", "score": 1.86, "legend": {"0": "Minor", "1": "Major", "2": "Critical"},
                     "probabilities": {"0": 0, "1": 0.14, "2": 0.86}, "confidence": 0.79},
    }, "usage": {"input_tokens": 477, "output_tokens": 0, "input_tokens_details": {"cached_tokens": 12},
                 "cost": 0.00002, "is_byok": False}}


def call(handler, request=REQUEST, model=MODEL):
    adapter = OpenRouterDecisionsAdapter(model, api_key="test", base_url="https://router.test/api/v1/",
                                         transport=httpx.MockTransport(handler))
    try:
        return adapter.system_one(request)
    finally:
        adapter.close()


def test_request_keeps_system_one_form_and_answers_pass_the_contract():
    def handler(request):
        assert request.method == "POST" and str(request.url) == "https://router.test/api/v1/decisions"
        assert request.headers["authorization"] == "Bearer test"
        assert json.loads(request.content) == {"model": MODEL, **REQUEST}
        return httpx.Response(200, json=result())
    extra = {**REQUEST, "gold": "never send",
             "questions": {**REQUEST["questions"], "team": {**REQUEST["questions"]["team"], "gold": "K2"}}}
    response = call(handler, extra)
    validate_response(response, REQUEST["questions"])
    assert response["model"] == MODEL and response["provider"] == "Liquid" and response["request_id"] == "gen-dec-1"
    assert "truncated" not in response
    assert response["usage"] == {"input_tokens": 477, "cached_tokens": 12, "output_tokens": 0,
                                 "reasoning_tokens": 0, "cost": 0.00002}
    assert response["answers"]["severity"] == {"type": "score", "score": 1.86, "confidence": 0.79,
                                               "probabilities": {"0": 0, "1": 0.14, "2": 0.86}}
    assert response["answers"]["urgent"] == {"type": "noul", "noul": 0.92}
    committed = {k: committed_answer(q, response["answers"][k]) for k, q in REQUEST["questions"].items()}
    assert committed == {"team": "K2", "urgent": True, "severity": 2}


def test_a_refused_question_commits_to_no_option():
    payload = result()
    payload["answers"]["team"] = {"type": "refusal"}
    response = call(lambda request: httpx.Response(200, json=payload))
    validate_response(response, REQUEST["questions"])
    assert committed_answer(REQUEST["questions"]["team"], response["answers"]["team"]) == INVALID


def test_a_truncated_state_is_flagged():
    payload = {**result(), "truncated": True}
    assert call(lambda request: httpx.Response(200, json=payload))["truncated"] is True


@pytest.mark.parametrize("served", [MODEL, MODEL + "-20261130", MODEL + "-2026-11-30"])
def test_a_dated_snapshot_of_the_requested_model_is_accepted(served):
    assert call(lambda request: httpx.Response(200, json=result(served)))["model"] == served


@pytest.mark.parametrize("model,served", [(MODEL, "liquid/d1.3"), ("liquid/d1.3", "liquid/d1.3-ultra"),
                                          ("liquid/d1.3", "liquid/d1.3-ultra-20261130"), (MODEL, "")])
def test_another_served_model_is_a_contract_error(model, served):
    with pytest.raises(ContractError):
        call(lambda request: httpx.Response(200, json=result(served)), model=model)


@pytest.mark.parametrize("model", ["nvidia/nemotron-3.5-decision-8b", "liquid/d1.3", "liquid/d1.3-ultra",
                                   "liquid/d1.3-ultra-20261130", "microsoft/microsoft-decision-1.1",
                                   "baseten/bison-1"])
def test_fixed_slugs_are_accepted(model):
    assert model_error(model) is None


@pytest.mark.parametrize("model", ["~typesafe/jev-latest", "typesafe/jev-latest", "d1.3-ultra",
                                   "liquid/d1.3:free", "liquid/", "a/b/c", ""])
def test_moving_aliases_variants_and_malformed_slugs_are_rejected(model):
    assert model_error(model)
    with pytest.raises(ValueError):
        OpenRouterDecisionsAdapter(model, api_key="test")


@pytest.mark.parametrize("status", [429, 500, 502, 503, 524, 529])
def test_rate_limits_and_upstream_failures_are_retryable(status):
    body = {"error": {"code": status, "message": "private body"}}
    with pytest.raises(RetryableHTTPError) as caught:
        call(lambda request: httpx.Response(status, json=body, headers={"x-request-id": "req_2"}))
    assert caught.value.status_code == status and caught.value.retry_after_s is None
    assert caught.value.request_id == "req_2" and "private" not in str(caught.value)


def test_a_retry_after_header_is_honored_if_sent():
    with pytest.raises(RetryableHTTPError) as caught:
        call(lambda request: httpx.Response(429, headers={"Retry-After": "2"}))
    assert caught.value.retry_after_s == 2


@pytest.mark.parametrize("status,body,accepted", [
    (400, {"error": {"code": 400, "message": "private body does not accept score",
                     "metadata": {"accepted_question_types": ["noul", "choice"]}}}, ("noul", "choice")),
    (400, {"error": {"code": 400, "message": "private body",
                     "metadata": {"accepted_question_types": ["private body"]}}}, None),
    (401, {"error": {"code": 401, "message": "private body"}}, None),
    (402, {"error": {"code": 402, "message": "private body", "metadata": None}}, None),
    (403, "private body", None), (404, {"error": {"code": 404, "message": "private body"}}, None),
    (413, "private body", None)])
def test_rejections_stop_the_run_without_leaking_the_body(status, body, accepted):
    kwargs = {"json": body} if isinstance(body, dict) else {"text": body}
    with pytest.raises(OpenRouterDecisionsAPIError) as caught:
        call(lambda request: httpx.Response(status, **kwargs))
    assert caught.value.status_code == status and caught.value.accepted_question_types == accepted
    assert "private" not in str(caught.value)


def without(field):
    payload = result()
    del payload[field]
    return payload


def edited(edit):
    payload = result()
    edit(payload)
    return payload


@pytest.mark.parametrize("payload", [
    [], without("model"), without("usage"), without("answers"),
    edited(lambda p: p["answers"].pop("team")),
    edited(lambda p: p["answers"].update(extra={"type": "noul", "noul": 0.5})),
    edited(lambda p: p["answers"].update(team={"type": "score", "score": 1})),
    edited(lambda p: p["answers"].update(team={"type": "choice", "choice": "K2"})),
    edited(lambda p: p["usage"].pop("output_tokens")),
    edited(lambda p: p["usage"].update(input_tokens=-1)),
    edited(lambda p: p["usage"].update(input_tokens_details={"cached_tokens": 1.5}))])
def test_malformed_envelopes_are_rejected(payload):
    with pytest.raises(ContractError):
        call(lambda request: httpx.Response(200, json=payload))


def test_missing_optional_fields_are_tolerated():
    payload = without("provider")
    del payload["id"], payload["usage"]["input_tokens_details"], payload["usage"]["cost"]
    response = call(lambda request: httpx.Response(200, json=payload, headers={"x-request-id": "req_3"}))
    assert "provider" not in response and response["request_id"] == "req_3"
    assert response["usage"] == {"input_tokens": 477, "cached_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}


def test_invalid_json_is_a_contract_error():
    with pytest.raises(ContractError):
        call(lambda request: httpx.Response(200, text="not json"))


def test_the_runner_records_the_upstream_provider():
    from streamdecisionbench.lite.runtime import run_episode
    from test_lite_core import example
    from test_lite_runtime_retries import answer

    ep = example(0.01)

    class Adapter:
        def start_episode(self, session):
            pass

        def close(self):
            pass

        def system_one(self, request):
            t = request["state"]["event"]
            return {**answer(ep, request), "model": MODEL, "provider": "Liquid", **({"truncated": True} if t == 1 else {})}

    records, _ = run_episode(ep, Adapter, lambda event: None, max_attempts=1, retry_delay_s=0)
    assert all(r["provider"] == "Liquid" for r in records)
    assert [r.get("truncated") for r in records] == [None, True, None]


def test_cli_records_native_settings(monkeypatch, tmp_path):
    import streamdecisionbench.adapters.openrouter_decisions as openrouter
    import streamdecisionbench.cli as cli
    import streamdecisionbench.lite.runtime as runtime
    from streamdecisionbench.lite import __main__ as lite_cli
    captured = {}
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.delenv("OPENROUTER_BASE_URL", raising=False)
    monkeypatch.setattr(cli, "load_dotenv", lambda: None)
    monkeypatch.setattr(lite_cli, "load_dataset", lambda path: ([], {}))
    monkeypatch.setattr(openrouter, "OpenRouterDecisionsAdapter", lambda **kwargs: kwargs)
    def run(episodes, manifest, factory, output, config):
        captured.update(config, adapter=factory())
        return {}
    monkeypatch.setattr(runtime, "run_dataset", run)
    monkeypatch.setattr(sys, "argv", ["lite", "run", "--data", str(tmp_path), "--out", str(tmp_path / "out"),
                                    "--provider", "openrouter-decisions", "--model", MODEL])
    lite_cli.main()
    assert captured["provider"] == "openrouter-decisions" and captured["model"] == MODEL
    assert captured["reasoning_effort"] is None
    assert captured["request_timeout_s"] == 20 and captured["workers"] == 32 and not captured["custom_endpoint"]
    assert captured["rate_limit_policy"] == "http429_5xx_retry_after_shared_cooldown_v1"
    assert captured["adapter"] == {"model": MODEL, "timeout": 20}


@pytest.mark.parametrize("extra", [["--model", "~typesafe/jev-latest"], ["--model", "liquid/d1.3:free"],
                                   ["--model", MODEL, "--effort", "low"]])
def test_cli_rejects_moving_aliases_and_generation_settings(monkeypatch, tmp_path, extra):
    import streamdecisionbench.cli as cli
    from streamdecisionbench.lite import __main__ as lite_cli
    monkeypatch.setenv("OPENROUTER_API_KEY", "test")
    monkeypatch.setattr(cli, "load_dotenv", lambda: None)
    monkeypatch.setattr(sys, "argv", ["lite", "run", "--data", str(tmp_path), "--out", str(tmp_path / "out"),
                                    "--provider", "openrouter-decisions", *extra])
    with pytest.raises(SystemExit):
        lite_cli.main()
