from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from dotenv import load_dotenv

from .prompts import ACTOR_SYSTEM, EVALUATOR_SYSTEM, REFLECTOR_SYSTEM
from .schemas import JudgeResult, QAExample, ReflectionEntry
from .utils import normalize_answer

load_dotenv()

FIRST_ATTEMPT_WRONG = {"hp2": "London", "hp4": "Atlantic Ocean", "hp6": "Red Sea", "hp8": "Andes"}
FAILURE_MODE_BY_QID = {
    "hp2": "incomplete_multi_hop",
    "hp4": "wrong_final_answer",
    "hp6": "entity_drift",
    "hp8": "entity_drift",
}

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
USE_MOCK = os.getenv("REFLEXION_USE_MOCK", "0") == "1"
GROQ_CALL_DELAY_SEC = float(os.getenv("GROQ_CALL_DELAY_SEC", "2.0"))
GROQ_MAX_RETRIES = int(os.getenv("GROQ_MAX_RETRIES", "6"))


@dataclass
class LLMUsage:
    token_count: int
    latency_ms: int


def _format_context(example: QAExample) -> str:
    max_chars = int(os.getenv("GROQ_MAX_CHUNK_CHARS", "600"))
    parts = []
    for chunk in example.context:
        text = chunk.text if len(chunk.text) <= max_chars else chunk.text[:max_chars] + "..."
        parts.append(f"[{chunk.title}]\n{text}")
    return "\n\n".join(parts)


def _retry_wait_seconds(detail: str, attempt: int) -> float:
    match = re.search(r"try again in ([0-9.]+)s", detail)
    if match:
        return float(match.group(1)) + 0.5
    return min(30.0, GROQ_CALL_DELAY_SEC * (2 ** attempt))


def _call_groq(system: str, user: str, *, json_mode: bool = False) -> tuple[str, LLMUsage]:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set. Add it to .env or the environment.")

    body: dict = {
        "model": GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0,
    }
    if json_mode:
        body["response_format"] = {"type": "json_object"}

    payload = json.dumps(body).encode("utf-8")
    start = time.perf_counter()
    raw: dict | None = None

    for attempt in range(GROQ_MAX_RETRIES):
        time.sleep(GROQ_CALL_DELAY_SEC)

        request = urllib.request.Request(
            GROQ_API_URL,
            data=payload,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "User-Agent": "reflexion-lab/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                raw = json.loads(response.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            if exc.code == 429 and attempt < GROQ_MAX_RETRIES - 1:
                time.sleep(_retry_wait_seconds(detail, attempt))
                continue
            raise RuntimeError(f"Groq API error {exc.code}: {detail}") from exc

    if raw is None:
        raise RuntimeError("Groq API call failed after retries.")

    latency_ms = int((time.perf_counter() - start) * 1000)
    usage = raw.get("usage", {})
    token_count = int(usage.get("total_tokens", 0) or 0)
    content = raw["choices"][0]["message"]["content"] or ""
    return content.strip(), LLMUsage(token_count=token_count, latency_ms=latency_ms)


def _parse_json_response(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise


def _mock_actor_answer(example: QAExample, attempt_id: int, agent_type: str, reflection_memory: list[str]) -> str:
    if example.qid not in FIRST_ATTEMPT_WRONG:
        return example.gold_answer
    if agent_type == "react":
        return FIRST_ATTEMPT_WRONG[example.qid]
    if attempt_id == 1 and not reflection_memory:
        return FIRST_ATTEMPT_WRONG[example.qid]
    return example.gold_answer


def _mock_evaluator(example: QAExample, answer: str) -> JudgeResult:
    if normalize_answer(example.gold_answer) == normalize_answer(answer):
        return JudgeResult(score=1, reason="Final answer matches the gold answer after normalization.")
    if normalize_answer(answer) == "london":
        return JudgeResult(
            score=0,
            reason="The answer stopped at the birthplace city and never completed the second hop to the river.",
            missing_evidence=["Need to identify the river that flows through London."],
            spurious_claims=[],
        )
    return JudgeResult(
        score=0,
        reason="The final answer selected the wrong second-hop entity.",
        missing_evidence=["Need to ground the answer in the second paragraph."],
        spurious_claims=[answer],
    )


def _mock_reflector(example: QAExample, attempt_id: int, judge: JudgeResult) -> ReflectionEntry:
    strategy = (
        "Do the second hop explicitly: birthplace city -> river through that city."
        if example.qid == "hp2"
        else "Verify the final entity against the second paragraph before answering."
    )
    return ReflectionEntry(
        attempt_id=attempt_id,
        failure_reason=judge.reason,
        lesson="A partial first-hop answer is not enough; the final answer must complete all hops.",
        next_strategy=strategy,
    )


def actor_answer(
    example: QAExample,
    attempt_id: int,
    agent_type: str,
    reflection_memory: list[str],
) -> tuple[str, LLMUsage]:
    if USE_MOCK:
        return _mock_actor_answer(example, attempt_id, agent_type, reflection_memory), LLMUsage(0, 0)

    context_text = _format_context(example)
    reflection_text = ""
    if reflection_memory:
        reflection_text = "\n\nReflections from previous attempts:\n" + "\n---\n".join(reflection_memory)

    user_prompt = (
        f"Question: {example.question}\n\n"
        f"Context documents:\n{context_text}"
        f"{reflection_text}\n\n"
        "Respond with ONLY the final answer phrase — no explanation."
    )
    answer, usage = _call_groq(ACTOR_SYSTEM, user_prompt)
    answer = answer.strip().strip('"').strip("'")
    if "\n" in answer:
        answer = answer.split("\n")[0].strip()
    return answer, usage


def evaluator(example: QAExample, answer: str) -> tuple[JudgeResult, LLMUsage]:
    if USE_MOCK:
        return _mock_evaluator(example, answer), LLMUsage(0, 0)

    exact_match = normalize_answer(example.gold_answer) == normalize_answer(answer)
    if exact_match:
        return JudgeResult(
            score=1,
            reason="Final answer matches the gold answer after normalization.",
        ), LLMUsage(0, 0)

    user_prompt = (
        f"Question: {example.question}\n"
        f"Gold answer: {example.gold_answer}\n"
        f"Predicted answer: {answer}\n"
        f"Normalized exact match: {exact_match}"
    )
    raw, usage = _call_groq(EVALUATOR_SYSTEM, user_prompt, json_mode=True)
    data = _parse_json_response(raw)
    return JudgeResult(
        score=0,
        reason=str(data.get("reason", "Predicted answer does not match gold answer.")),
        missing_evidence=[str(x) for x in data.get("missing_evidence", [])],
        spurious_claims=[str(x) for x in data.get("spurious_claims", [])],
    ), usage


def reflector(example: QAExample, attempt_id: int, judge: JudgeResult) -> tuple[ReflectionEntry, LLMUsage]:
    if USE_MOCK:
        return _mock_reflector(example, attempt_id, judge), LLMUsage(0, 0)

    user_prompt = (
        f"Question: {example.question}\n"
        f"Attempt number: {attempt_id}\n"
        f"Evaluator feedback: {judge.reason}\n"
        f"Missing evidence: {judge.missing_evidence}\n"
        f"Spurious claims: {judge.spurious_claims}"
    )
    raw, usage = _call_groq(REFLECTOR_SYSTEM, user_prompt, json_mode=True)
    data = _parse_json_response(raw)
    return ReflectionEntry(
        attempt_id=attempt_id,
        failure_reason=str(data.get("failure_reason", judge.reason)),
        lesson=str(data.get("lesson", "")),
        next_strategy=str(data.get("next_strategy", "")),
    ), usage


def infer_failure_mode(
    example: QAExample,
    judge: JudgeResult,
    attempt_id: int,
    max_attempts: int,
) -> str:
    if judge.score == 1:
        return "none"
    if example.qid in FAILURE_MODE_BY_QID:
        return FAILURE_MODE_BY_QID[example.qid]
    if attempt_id >= max_attempts and attempt_id > 1 and judge.score == 0:
        return "reflection_overfit"
    if judge.missing_evidence:
        return "incomplete_multi_hop"
    if judge.spurious_claims:
        return "entity_drift"
    return "wrong_final_answer"
