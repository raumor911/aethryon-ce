"""LLM-neutral boundary: require a complete SPEKTR JSON object from any vendor.

GPT and Claude may suggest structured records. The model must never run financial
arithmetic or mark a gate passed; the deterministic validator decides eligibility.
"""
from __future__ import annotations
import json
from typing import Any
from .core import ContractError, canonical_bytes, sha256

def normalize_model_response(response: Any, *, provider: str) -> dict:
    if provider not in {"openai", "anthropic", "human", "other"}:
        raise ContractError("unsupported provider identifier")
    if isinstance(response, str):
        try:
            obj = json.loads(response, parse_float=str)
        except (ValueError, TypeError) as exc:
            raise ContractError("model output must be valid JSON, no markdown or code fences") from exc
    elif isinstance(response, dict):
        obj = response
    else:
        raise ContractError("response must be a JSON object or JSON text")
    if not isinstance(obj, dict) or obj.get("model_provenance", {}).get("provider") != provider:
        raise ContractError("provider mismatch in model_provenance")
    return json.loads(canonical_bytes(obj).decode("utf-8"))
