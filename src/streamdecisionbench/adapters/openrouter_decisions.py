"""OpenRouter's Decisions API, normalized to the benchmark's System One contract.

``POST /api/v1/decisions`` sends one request to a decision model from any of
several vendors (Liquid, NVIDIA, Microsoft, Baseten, ...). The request is
already in System One form: a ``state`` and a keyed map of noul, choice and score
questions. The adapter therefore sends the state unchanged, with only the type,
instructions and criteria of each question. Answers come back under the same
keys. The adapter keeps the committed answer, confidence and probabilities and
drops the extras (score legend, evidence). A refused question commits to no
option and scores as wrong wherever the decision uses it.

The response names the served model, which may be a dated snapshot of the
requested slug, and the upstream provider that answered; both are recorded with
every response. Retries belong to the benchmark runner.
"""

from __future__ import annotations

import math
import os
import re
from typing import Any

import httpx

from streamdecisionbench.adapters.base import FatalAdapterError, RetryableHTTPError, StatelessAdapter
from streamdecisionbench.adapters.fastino import retry_after_seconds
from streamdecisionbench.jev import ContractError, validate_request

BASE_URL = "https://openrouter.ai/api/v1"
_SLUG = re.compile(r"[a-z0-9][a-z0-9._-]*/[a-z0-9][a-z0-9._-]*", re.I)


def model_error(model: str) -> str | None:
    """Why ``model`` cannot be run, or None when it can."""
    # A moving alias could switch model partway through a run; a variant such as :free or
    # :nitro changes the routing or rate limits.
    if model.startswith("~") or model.endswith("-latest"):
        return "OpenRouter Decisions model must be a fixed slug, not a moving alias (~vendor/model, *-latest)"
    if not _SLUG.fullmatch(model):
        return "OpenRouter Decisions model must be a vendor/model slug without a variant, e.g. liquid/d1.3-ultra"
    return None


class OpenRouterDecisionsAPIError(FatalAdapterError):
    def __init__(self, status_code: int, request_id: str | None,
                 accepted_question_types: tuple[str, ...] | None = None):
        self.status_code, self.request_id = status_code, request_id
        self.accepted_question_types = accepted_question_types
        detail = f"; the provider accepts {', '.join(accepted_question_types)}" if accepted_question_types else ""
        super().__init__(f"OpenRouter Decisions rejected the request (HTTP {status_code}{detail})")


def _accepted_question_types(response: httpx.Response) -> tuple[str, ...] | None:
    """The question types a provider accepts, from a capability rejection.

    The error message is never kept because it may echo inputs.
    """
    try:
        metadata = response.json()["error"]["metadata"]
        accepted = metadata["accepted_question_types"]
    except (ValueError, KeyError, TypeError):
        return None
    if isinstance(accepted, list) and accepted and all(isinstance(t, str) and t.isidentifier() for t in accepted):
        return tuple(accepted)
    return None


def to_native(request: dict[str, Any], model: str) -> dict[str, Any]:
    questions = {key: {field: q[field] for field in ("type", "instructions", "criteria") if field in q}
                 for key, q in request["questions"].items()}
    return {"model": model, "state": request["state"], "questions": questions}


def from_native(result: dict[str, Any], questions: dict[str, dict[str, Any]]) -> dict[str, Any]:
    native = result.get("answers")
    if not isinstance(native, dict) or set(native) != set(questions):
        raise ContractError("OpenRouter Decisions must answer exactly the requested questions")
    answers = {}
    for key, question in questions.items():
        answer = native[key]
        kind = answer.get("type") if isinstance(answer, dict) else None
        if kind == "refusal":
            # The provider declined this question; the others in the request can still be answered.
            answers[key] = {"type": question["type"], "refusal": True}
        elif kind != question["type"]:
            raise ContractError(f"answer {key!r}: type does not match its question")
        elif kind == "noul":
            answers[key] = {"type": "noul", "noul": answer.get("noul")}
        else:
            probs = answer.get("probabilities")
            if not isinstance(probs, dict):
                raise ContractError(f"answer {key!r}: probabilities must be a map")
            answers[key] = {"type": kind, kind: answer.get(kind), "confidence": answer.get("confidence"),
                            "probabilities": {str(k): v for k, v in probs.items()}}
    return answers


class OpenRouterDecisionsAdapter(StatelessAdapter):
    def __init__(self, model: str, *, api_key: str | None = None,
                 base_url: str | None = None, timeout: float = 20.0,
                 transport: httpx.BaseTransport | None = None):
        if error := model_error(model):
            raise ValueError(error)
        key = api_key if api_key is not None else os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise ValueError("OPENROUTER_API_KEY is required")
        endpoint = base_url if base_url is not None else os.environ.get("OPENROUTER_BASE_URL") or BASE_URL
        self.model, self.name = model, f"openrouter-decisions:{model}"
        # The requested slug, or a dated snapshot of it such as vendor/model-20261130.
        self.served = re.compile(re.escape(model) + r"(-\d{4}-?\d{2}-?\d{2})?")
        self.client = httpx.Client(
            base_url=endpoint.rstrip("/"), headers={"Authorization": f"Bearer {key}"}, timeout=timeout,
            transport=transport if transport is not None else httpx.HTTPTransport(retries=0),
        )

    def system_one(self, request: dict[str, Any]) -> dict[str, Any]:
        validate_request(request)
        try:
            response = self.client.post("/decisions", json=to_native(request, self.model))
        except httpx.TimeoutException as error:
            raise TimeoutError("OpenRouter Decisions request timed out") from error
        except (httpx.NetworkError, httpx.RemoteProtocolError) as error:
            raise ConnectionError("OpenRouter Decisions connection failed") from error
        request_id = response.headers.get("x-request-id")
        # 429 is the rate limit; 502, 503, 524 and 529 are upstream failures or overload, which are not billed.
        if response.status_code == 429 or response.status_code >= 500:
            raise RetryableHTTPError(response.status_code, retry_after_seconds(response.headers.get("Retry-After")),
                                     request_id)
        if not response.is_success:
            raise OpenRouterDecisionsAPIError(response.status_code, request_id, _accepted_question_types(response))
        try:
            result = response.json()
        except ValueError:
            raise ContractError("OpenRouter Decisions returned invalid JSON") from None
        if not isinstance(result, dict):
            raise ContractError("OpenRouter Decisions response must be an object")
        served = result.get("model")
        if not isinstance(served, str) or not self.served.fullmatch(served):
            raise ContractError("OpenRouter Decisions response must echo the requested model")
        usage = result.get("usage")
        details = usage.get("input_tokens_details") if isinstance(usage, dict) else None
        counts = {"input_tokens": usage.get("input_tokens") if isinstance(usage, dict) else None,
                  "cached_tokens": details.get("cached_tokens") if isinstance(details, dict) else 0,
                  "output_tokens": usage.get("output_tokens") if isinstance(usage, dict) else None}
        if any(type(v) is not int or v < 0 for v in counts.values()):
            raise ContractError("OpenRouter Decisions response must include nonnegative token counts")
        counts["reasoning_tokens"] = 0
        # What OpenRouter charged, in credits (US dollars); kept alongside the token counts.
        cost = usage.get("cost")
        if isinstance(cost, (int, float)) and not isinstance(cost, bool) and math.isfinite(cost) and cost >= 0:
            counts["cost"] = cost
        out = {"model": served, "answers": from_native(result, request["questions"]), "usage": counts,
               "request_id": result["id"] if isinstance(result.get("id"), str) else request_id}
        if isinstance(result.get("provider"), str):
            out["provider"] = result["provider"]
        if result.get("truncated") is True:
            # The provider read only a prefix of the state.
            out["truncated"] = True
        return out

    def close(self) -> None:
        self.client.close()
