"""YOUR mitigation + observability layer."""
from __future__ import annotations

import time
import re
from telemetry.logger import logger
from telemetry.cost import cost_from_usage
from telemetry.redact import redact

def mitigate(call_next, question, config, context):
    t0 = time.time()
    
    # 1. Cache to mitigate latency
    cache_key = str(question)
    with context["cache_lock"]:
        if cache_key in context["cache"]:
            return context["cache"][cache_key]

    # 2. Call agent (with retry just in case, though config has it)
    max_retries = 10
    result = {"answer": "Error", "status": "wrapper_error", "steps": 0, "trace": [], "meta": {"error": "Max retries exceeded"}}
    for attempt in range(max_retries):
        try:
            result = call_next(question, config)
            break
        except Exception as e:
            err_str = str(e)
            if '429' in err_str:
                result = {"answer": "Error", "status": "wrapper_error", "steps": 0, "trace": [], "meta": {"error": str(e)}}
                time.sleep(10)
                continue
            if attempt == max_retries - 1:
                result = {"answer": "Error", "status": "wrapper_error", "steps": 0, "trace": [], "meta": {"error": str(e)}}
            time.sleep(0.1)

    meta = result.get("meta", {})
    
    # 3. Redact PII in the answer
    answer = result.get("answer")
    if answer:
        answer, _ = redact(answer)
        result["answer"] = answer

    # 4. Observability logging
    latency_ms = meta.get("latency_ms")
    if latency_ms is None:
        latency_ms = int((time.time() - t0) * 1000)
    
    usage = meta.get("usage", {})
    cost = cost_from_usage(meta.get("model", "gpt-5.4-nano"), usage)
    
    logger.log_event("CALL", {
        "qid": context.get("qid"),
        "wall_ms": int((time.time()-t0)*1000),
        "latency_ms": latency_ms,
        "usage": usage,
        "cost_usd": cost,
        "tools": meta.get("tools_used"),
        "steps": result.get("steps"),
        "status": result.get("status"),
    })

    # Update cache
    if result.get("status") == "ok":
        with context["cache_lock"]:
            context["cache"][cache_key] = result

    return result
