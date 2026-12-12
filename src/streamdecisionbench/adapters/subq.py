"""Subquadratic's SubQ Decisions API, which speaks the System One wire format natively.

``POST /v1/systemone`` takes the benchmark's request unchanged: a ``state`` and a
keyed map of noul, choice and score questions, answered by a keyed map of typed
answers with probabilities and confidence. The adapter sends only the model, the
state and the questions, checks the envelope (served model, exactly the requested
answers, token counts) and leaves the answer contract to the runner. The API
documents no refusal, so every rejected request stops the run. Retries belong to
the benchmark runner.
"""

from __future__ import annotations

import os
from typing import Any

import httpx

from streamdecisionbench.adapters.base import FatalAdapterError, RetryableHTTPError, StatelessAdapter
from streamdecisionbench.adapters.fastino import retry_after_seconds
from streamdecisionbench.jev import ContractError, validate_request

MODEL = "subq-snap-1.3"
BASE_URL = "https://api.subq.ai"


class SubQAPIError(FatalAdapterError):
    def __init__(self, status_code: int, request_id: str | None, error_type: str | None):
        self.status_code, self.request_id, self.error_type = status_code, request_id, error_type
        detail = f", {error_type}" if error_type else ""
        super().__init__(f"SubQ rejected the request (HTTP {status_code}{detail})")


def _error_type(response: httpx.Response) -> str | None:
    """The documented error category; the message is never kept because it may echo inputs."""
    try:
        detail = response.json().get("detail")
    except (ValueError, AttributeError):
        return None
    kind = detail.get("error_type") if isinstance(detail, dict) else None
    return kind if isinstance(kind, str) and kind.isidentifier() else None


class SubQAdapter(StatelessAdapter):
    def __init__(self, model: str = MODEL, *, api_key: str | None = None,
                 base_url: str | None = None, timeout: float = 20.0,
                 transport: httpx.BaseTransport | None = None):
        # A pinned version only: the moving alias subq-snap-latest could change model mid-run.
        if model != MODEL:
            raise ValueError(f"SubQ decision model must be {MODEL}")
        key = api_key if api_key is not None else os.environ.get("SUBQ_API_KEY")
        if not key:
            raise ValueError("SUBQ_API_KEY is required")
        endpoint = base_url if base_url is not None else os.environ.get("SUBQ_BASE_URL") or BASE_URL
        self.model, self.name = model, f"subq:{model}"
        self.client = httpx.Client(
            base_url=endpoint.rstrip("/"), headers={"Authorization": f"Bearer {key}"}, timeout=timeout,
            transport=transport if transport is not None else httpx.HTTPTransport(retries=0),
        )

    def system_one(self, request: dict[str, Any]) -> dict[str, Any]:
        validate_request(request)
        body = {"model": self.model, "state": request["state"], "questions": request["questions"]}
        try:
            response = self.client.post("/v1/systemone", json=body)
        except httpx.TimeoutException as error:
            raise TimeoutError("SubQ request timed out") from error
        except (httpx.NetworkError, httpx.RemoteProtocolError) as error:
            raise ConnectionError("SubQ connection failed") from error
        request_id = response.headers.get("x-request-id")
        # 429 covers both the rate limit and a busy model; 503 and 529 ask for a backoff.
        # The API sends no Retry-After, so the runner's own backoff applies unless one appears.
        if response.status_code == 429 or response.status_code >= 500:
            raise RetryableHTTPError(response.status_code, retry_after_seconds(response.headers.get("Retry-After")),
                                     request_id)
        if not response.is_success:
            raise SubQAPIError(response.status_code, request_id, _error_type(response))
        try:
            result = response.json()
        except ValueError:
            raise ContractError("SubQ returned invalid JSON") from None
        if not isinstance(result, dict):
            raise ContractError("SubQ response must be an object")
        if not isinstance(result.get("model"), str) or not result["model"]:
            raise ContractError("SubQ response must identify the served model")
        answers = result.get("answers")
        if not isinstance(answers, dict) or set(answers) != set(request["questions"]):
            raise ContractError("SubQ response must answer exactly the requested questions")
        usage = result.get("usage")
        if not isinstance(usage, dict) or any(
            type(usage.get(key)) is not int or usage[key] < 0 for key in ("input_tokens", "output_tokens")
        ):
            raise ContractError("SubQ response must include nonnegative token counts")
        return {"model": result["model"], "answers": answers,
                "usage": {"input_tokens": usage["input_tokens"], "output_tokens": usage["output_tokens"]},
                "request_id": request_id}

    def close(self) -> None:
        self.client.close()
