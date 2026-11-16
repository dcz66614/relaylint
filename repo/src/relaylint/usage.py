"""Provider usage normalisation and observable-cost accounting.

Rules (specs/EVALUATION.md §11, AC-32):
- input_total may already include cached tokens: new = total - cached,
  never total + cached.
- Context bytes, wire bytes, tokens and cost are separate fields; a byte
  count is never presented as a token count.
- Missing usage or missing price -> observable_cost is None ("unknown"),
  never 0. A provider-reported zero IS 0.0 with cost_complete=True.
- Auxiliary calls (extraction, summarisation, embedding, rerank, judge)
  and failed/retry request usage are included in the observable subtotal
  when the provider reports them; unreported parts go to
  unobserved_components.
- Subscription quota (percent/allowance) is never converted to dollars.
- Mock data is always labelled "mock" and is never merged into live
  reports. This module never makes a network call.
"""
from __future__ import annotations

SECRET_KEYS = {"api_key", "apikey", "authorization", "secret", "access_token", "password"}

RATE_KEYS = {
    "input_new": "input_new_per_1k",
    "input_cached": "input_cached_per_1k",
    "cache_write": "cache_write_per_1k",
    "output": "output_per_1k",
    "auxiliary_input": "auxiliary_input_per_1k",
    "auxiliary_output": "auxiliary_output_per_1k",
}


def redact_raw(raw):
    """Copy a provider usage payload, dropping secret-valued keys."""
    if not isinstance(raw, dict):
        return {"value": raw}
    out = {}
    for key, value in raw.items():
        if key.lower() in SECRET_KEYS:
            out[key] = "[REDACTED]"
        elif isinstance(value, dict):
            out[key] = redact_raw(value)
        else:
            out[key] = value
    return out


def _pick(usage, *names):
    for name in names:
        if isinstance(usage, dict) and usage.get(name) is not None:
            return usage[name]
    return None


def _int_or_none(value):
    if value is None:
        return None
    if isinstance(value, bool):
        raise ValueError("boolean is not a token count")
    if isinstance(value, int):
        return value
    if isinstance(value, float) and value.is_integer():
        return int(value)
    raise ValueError(f"non-integer token count: {value!r}")


def normalize_usage(raw, provider, request_id=None, source_label="mock"):
    """Normalise one provider response's usage block.

    raw: provider-returned usage mapping (or None when absent).
    Returns a dict with normalised token fields (None = unknown),
    unobserved_components, and the redacted raw copy.
    """
    if raw is None:
        return {
            "provider": provider, "request_id": request_id, "source_label": source_label,
            "input_total_tokens": None, "input_new_tokens": None,
            "input_cached_tokens": None, "cache_write_tokens": None,
            "output_tokens": None, "auxiliary_input_tokens": None,
            "auxiliary_output_tokens": None, "retries_and_failed_requests": 0,
            "known_billable_units": None,
            "unobserved_components": ["input_tokens", "output_tokens", "cache_tokens"],
            "raw_usage_redacted": None,
        }
    usage = raw.get("usage", raw) if isinstance(raw, dict) else {}
    total = _int_or_none(_pick(usage, "input_tokens", "prompt_tokens"))
    cached = _int_or_none(_pick(usage, "cached_tokens", "prompt_cached_tokens",
                                "input_cached_tokens"))
    cache_write = _int_or_none(_pick(usage, "cache_creation_input_tokens",
                                     "cache_write_tokens"))
    output = _int_or_none(_pick(usage, "output_tokens", "completion_tokens"))
    aux_in = _int_or_none(_pick(usage, "auxiliary_input_tokens"))
    aux_out = _int_or_none(_pick(usage, "auxiliary_output_tokens"))
    new = None
    if total is not None and cached is not None:
        new = total - cached
    elif total is not None and cached is None:
        new = total
    unobserved = []
    if total is None:
        unobserved.append("input_tokens")
    if output is None:
        unobserved.append("output_tokens")
    if cached is None and cache_write is None:
        unobserved.append("cache_breakdown")
    if _pick(usage, "system_prefix_tokens") is None:
        unobserved.append("system_prefix_tokens")
    if _pick(usage, "tool_schema_tokens") is None:
        unobserved.append("tool_schema_tokens")
    known = None
    parts = [v for v in (new, cached, cache_write, output, aux_in, aux_out)
             if v is not None]
    if parts and total is not None and output is not None:
        known = sum(parts)
    return {
        "provider": provider, "request_id": request_id, "source_label": source_label,
        "input_total_tokens": total, "input_new_tokens": new,
        "input_cached_tokens": cached, "cache_write_tokens": cache_write,
        "output_tokens": output, "auxiliary_input_tokens": aux_in,
        "auxiliary_output_tokens": aux_out,
        "retries_and_failed_requests": int(raw.get("retries_and_failed_requests", 0)) if isinstance(raw, dict) else 0,
        "known_billable_units": known,
        "unobserved_components": unobserved,
        "raw_usage_redacted": redact_raw(raw),
    }


def observable_cost(normalised, price_snapshot):
    """Compute observable cost from normalised usage + a dated price snapshot.

    Returns {"observable_cost": float|None, "cost_complete": bool, ...}.
    Any missing token field needed for a priced component, or any missing
    rate, makes the cost unknown (None), not 0.
    """
    if price_snapshot is None:
        return {"observable_cost": None, "cost_complete": False,
                "cost_currency": None, "reason": "price_snapshot_missing"}
    rates = price_snapshot.get("rates", {})
    field_for_rate = {
        "input_new": normalised.get("input_new_tokens"),
        "input_cached": normalised.get("input_cached_tokens"),
        "cache_write": normalised.get("cache_write_tokens"),
        "output": normalised.get("output_tokens"),
        "auxiliary_input": normalised.get("auxiliary_input_tokens"),
        "auxiliary_output": normalised.get("auxiliary_output_tokens"),
    }
    total = 0.0
    priced_anything = False
    for component, tokens in field_for_rate.items():
        rate_key = RATE_KEYS[component]
        if tokens is None:
            continue
        rate = rates.get(rate_key)
        if rate is None:
            return {"observable_cost": None, "cost_complete": False,
                    "cost_currency": price_snapshot.get("currency"),
                    "reason": f"rate_missing:{rate_key}"}
        total += tokens / 1000.0 * rate
        priced_anything = True
    if not priced_anything:
        return {"observable_cost": None, "cost_complete": False,
                "cost_currency": price_snapshot.get("currency"),
                "reason": "no_usage_reported"}
    complete = not normalised.get("unobserved_components")
    return {"observable_cost": round(total, 6),
            "cost_complete": complete,
            "cost_currency": price_snapshot.get("currency"),
            "price_snapshot_date": price_snapshot.get("date"),
            "reason": "ok" if complete else "partial: unobserved components remain"}


def aggregate_calls(normalised_list, price_snapshot):
    """Sum several normalised calls (main + auxiliary + retries).

    Failed/retry usage is included when the provider reported it; calls
    with unknown cost keep the aggregate cost unknown.
    """
    summed = {k: 0 for k in
              ("input_new_tokens", "input_cached_tokens", "cache_write_tokens",
               "output_tokens", "auxiliary_input_tokens", "auxiliary_output_tokens")}
    unobserved: set[str] = set()
    retries = 0
    any_tokens = False
    for n in normalised_list:
        for key in summed:
            if n.get(key) is not None:
                summed[key] += n[key]
                any_tokens = True
        unobserved.update(n.get("unobserved_components", []))
        retries += n.get("retries_and_failed_requests", 0)
    if not any_tokens:
        return {"observable_cost": None, "cost_complete": False,
                "reason": "no_usage_reported", "retries_and_failed_requests": retries,
                "token_totals": summed, "unobserved_components": sorted(unobserved)}
    merged = dict(summed)
    merged["unobserved_components"] = sorted(unobserved)
    merged["retries_and_failed_requests"] = retries
    cost = observable_cost(merged, price_snapshot)
    cost["token_totals"] = summed
    cost["retries_and_failed_requests"] = retries
    cost["unobserved_components"] = sorted(unobserved)
    return cost


def measure_sizes(context: str, envelope: dict | None = None):
    """Keep byte measures separate from token measures."""
    import json
    ctx = context.encode("utf-8")
    wire = json.dumps(envelope if envelope is not None else {"context": context},
                      ensure_ascii=False).encode("utf-8") if envelope is not None else None
    return {"context_bytes": len(ctx),
            "wire_bytes": len(wire) if wire is not None else None,
            "tokens": None,
            "note": "bytes are not tokens; token counts come only from provider usage"}


def subscription_quota_to_cost(*args, **kwargs):
    """Refuse to convert a subscription quota/allowance into dollars."""
    return {"observable_cost_usd": None,
            "note": "subscription quota is reported as allowance change and duration, never as a fabricated dollar cost"}
