"""SubQ Decisions wire format, error handling and CLI provenance."""

import json
import sys

import httpx
import pytest

from streamdecisionbench.adapters.base import RetryableHTTPError
from streamdecisionbench.adapters.subq import MODEL, SubQAdapter, SubQAPIError
from streamdecisionbench.jev import ContractError, committed_answer, validate_response

REQUEST = {"state": {"message": "An outage"}, "questions": {
    "team": {"type": "choice", "instructions": "Who handles it?",
             "criteria": {"K2": "support: Outages", "K1": None}},
    "urgent": {"type": "noul", "instructions": "Is it urgent?", "criteria": {"true": "act now"}},
    "severity": {"type": "score", "instructions": "Impact?", "criteria": ["Minor", "Major", "Critical"]},
}}


def result():
    # Shaped like the documented example response.
    return {"model": MODEL, "answers": {
        "team": {"type": "choice", "choice": "K2", "probabilities": {"K2": 0.9, "K1": 0.1}, "confidence": 0.53},
        "urgent": {"type": "noul", "noul": 0.92},
        "severity": {"type": "score", "score": 1.86, "legend": {"0": "Minor", "1": "Major", "2": "Critical"},
                     "probabilities": {"0": 0, "1": 0.13, "2": 0.87}, "confidence": 0.79},
    }, "usage": {"input_tokens": 477, "output_tokens": 0}}


def adapter_for(handler):
    return SubQAdapter(api_key="test", base_url="https://subq.test/", transport=httpx.MockTransport(handler))


def call(handler, request=REQUEST):
    adapter = adapter_for(handler)
    try:
        return adapter.system_one(request)
    finally:
        adapter.close()


def test_request_goes_out_unchanged_and_answers_pass_the_contract():
    def handler(request):
        assert request.method == "POST" and str(request.url) == "https://subq.test/v1/systemone"
        assert request.headers["authorization"] == "Bearer test"
        assert json.loads(request.content) == {"model": MODEL, **REQUEST}
        return httpx.Response(200, json=result(), headers={"x-request-id": "req_1"})
    response = call(handler, {**REQUEST, "gold": "never send"})
    validate_response(response, REQUEST["questions"])
    assert response["model"] == MODEL and response["request_id"] == "req_1"
    assert response["usage"] == {"input_tokens": 477, "output_tokens": 0}
    committed = {k: committed_answer(q, response["answers"][k]) for k, q in REQUEST["questions"].items()}
    assert committed == {"team": "K2", "urgent": True, "severity": 2}


def test_only_the_pinned_version_is_accepted():
    with pytest.raises(ValueError):
        SubQAdapter("subq-snap-latest", api_key="test")


@pytest.mark.parametrize("status", [429, 500, 503, 529])
def test_rate_limits_and_server_errors_are_retryable_without_retry_after(status):
    body = {"detail": {"error_type": "rate_limit_error", "message": "private body"}}
    with pytest.raises(RetryableHTTPError) as caught:
        call(lambda request: httpx.Response(status, json=body, headers={"x-request-id": "req_2"}))
    assert caught.value.status_code == status and caught.value.retry_after_s is None
    assert caught.value.request_id == "req_2" and "private" not in str(caught.value)


def test_a_retry_after_header_is_honored_if_sent():
    with pytest.raises(RetryableHTTPError) as caught:
        call(lambda request: httpx.Response(429, headers={"Retry-After": "2"}))
    assert caught.value.retry_after_s == 2


@pytest.mark.parametrize("status,body,error_type", [
    (400, {"detail": {"error_type": "invalid_request_error", "message": "private body"}}, "invalid_request_error"),
    (401, {"detail": {"error_type": "authentication_error", "message": "private body"}}, "authentication_error"),
    (402, {"detail": {"error_type": "insufficient_credits", "message": "private body"}}, "insufficient_credits"),
    (403, "private body", None), (413, "private body", None),
    (422, {"detail": {"error_type": "validation_error", "message": "private body"}}, "validation_error"),
    (422, {"detail": {"error_type": "private body", "message": "x"}}, None)])
def test_rejections_stop_the_run_without_leaking_the_body(status, body, error_type):
    kwargs = {"json": body} if isinstance(body, dict) else {"text": body}
    with pytest.raises(SubQAPIError) as caught:
        call(lambda request: httpx.Response(status, **kwargs))
    assert caught.value.status_code == status and caught.value.error_type == error_type
    assert "private" not in str(caught.value)


def without(field):
    payload = result()
    del payload[field]
    return payload


def missing_answer():
    payload = result()
    del payload["answers"]["team"]
    return payload


@pytest.mark.parametrize("payload", [
    [], without("model"), {**result(), "model": ""}, missing_answer(), without("usage"),
    {**result(), "usage": {"input_tokens": 1}}, {**result(), "usage": {"input_tokens": -1, "output_tokens": 0}}])
def test_malformed_envelopes_are_rejected(payload):
    with pytest.raises(ContractError):
        call(lambda request: httpx.Response(200, json=payload))


def test_invalid_json_is_a_contract_error():
    with pytest.raises(ContractError):
        call(lambda request: httpx.Response(200, text="not json"))


def test_cli_records_native_settings(monkeypatch, tmp_path):
    import streamdecisionbench.adapters.subq as subq
    import streamdecisionbench.cli as cli
    import streamdecisionbench.lite.runtime as runtime
    from streamdecisionbench.lite import __main__ as lite_cli
    captured = {}
    monkeypatch.setenv("SUBQ_API_KEY", "test")
    monkeypatch.delenv("SUBQ_BASE_URL", raising=False)
    monkeypatch.setattr(cli, "load_dotenv", lambda: None)
    monkeypatch.setattr(lite_cli, "load_dataset", lambda path: ([], {}))
    monkeypatch.setattr(subq, "SubQAdapter", lambda **kwargs: kwargs)
    def run(episodes, manifest, factory, output, config):
        captured.update(config, adapter=factory())
        return {}
    monkeypatch.setattr(runtime, "run_dataset", run)
    monkeypatch.setattr(sys, "argv", ["lite", "run", "--data", str(tmp_path), "--out", str(tmp_path / "out"),
                                    "--provider", "subq", "--model", MODEL])
    lite_cli.main()
    assert captured["provider"] == "subq" and captured["reasoning_effort"] is None
    assert captured["request_timeout_s"] == 20 and captured["workers"] == 32 and not captured["custom_endpoint"]
    assert captured["rate_limit_policy"] == "http429_5xx_retry_after_shared_cooldown_v1"
    assert captured["adapter"] == {"model": MODEL, "timeout": 20}


@pytest.mark.parametrize("extra", [["--model", "subq-snap-latest"], ["--model", MODEL, "--effort", "low"]])
def test_cli_rejects_unpinned_models_and_generation_settings(monkeypatch, tmp_path, extra):
    import streamdecisionbench.cli as cli
    from streamdecisionbench.lite import __main__ as lite_cli
    monkeypatch.setenv("SUBQ_API_KEY", "test")
    monkeypatch.setattr(cli, "load_dotenv", lambda: None)
    monkeypatch.setattr(sys, "argv", ["lite", "run", "--data", str(tmp_path), "--out", str(tmp_path / "out"),
                                    "--provider", "subq", *extra])
    with pytest.raises(SystemExit):
        lite_cli.main()
