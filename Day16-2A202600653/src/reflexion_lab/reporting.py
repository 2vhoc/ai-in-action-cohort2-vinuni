from __future__ import annotations
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from .schemas import ReportPayload, RunRecord

FAILURE_MODE_LABELS = {
    "none": "Correct answer",
    "entity_drift": "Wrong entity selected on second hop",
    "incomplete_multi_hop": "Stopped after first hop",
    "wrong_final_answer": "Final answer does not match gold",
    "looping": "Repeated the same wrong reasoning",
    "reflection_overfit": "Failed after all reflection attempts",
}


def summarize(records: list[RunRecord]) -> dict:
    grouped: dict[str, list[RunRecord]] = defaultdict(list)
    for record in records:
        grouped[record.agent_type].append(record)
    summary: dict[str, dict] = {}
    for agent_type, rows in grouped.items():
        summary[agent_type] = {
            "count": len(rows),
            "em": round(mean(1.0 if r.is_correct else 0.0 for r in rows), 4),
            "avg_attempts": round(mean(r.attempts for r in rows), 4),
            "avg_token_estimate": round(mean(r.token_estimate for r in rows), 2),
            "avg_latency_ms": round(mean(r.latency_ms for r in rows), 2),
        }
    if "react" in summary and "reflexion" in summary:
        summary["delta_reflexion_minus_react"] = {
            "em_abs": round(summary["reflexion"]["em"] - summary["react"]["em"], 4),
            "attempts_abs": round(summary["reflexion"]["avg_attempts"] - summary["react"]["avg_attempts"], 4),
            "tokens_abs": round(summary["reflexion"]["avg_token_estimate"] - summary["react"]["avg_token_estimate"], 2),
            "latency_abs": round(summary["reflexion"]["avg_latency_ms"] - summary["react"]["avg_latency_ms"], 2),
        }
    return summary


def failure_breakdown(records: list[RunRecord]) -> dict:
    grouped: dict[str, Counter] = defaultdict(Counter)
    aggregate: Counter = Counter()
    for record in records:
        grouped[record.agent_type][record.failure_mode] += 1
        aggregate[record.failure_mode] += 1
    breakdown = {agent: dict(counter) for agent, counter in grouped.items()}
    breakdown["aggregate"] = dict(aggregate)
    return breakdown


def _pick_highlight_examples(records: list[RunRecord], limit: int = 6) -> list[RunRecord]:
    highlights: list[RunRecord] = []
    seen: set[str] = set()

    def add(record: RunRecord) -> None:
        key = f"{record.qid}:{record.agent_type}"
        if key not in seen and len(highlights) < limit:
            seen.add(key)
            highlights.append(record)

    react_by_qid = {r.qid: r for r in records if r.agent_type == "react"}
    reflexion_by_qid = {r.qid: r for r in records if r.agent_type == "reflexion"}
    for qid in react_by_qid:
        react_row = react_by_qid[qid]
        reflexion_row = reflexion_by_qid.get(qid)
        if react_row and reflexion_row and not react_row.is_correct and reflexion_row.is_correct:
            add(react_row)
            add(reflexion_row)
    for record in records:
        if not record.is_correct and record.failure_mode != "none":
            add(record)
    for record in records:
        add(record)
    return highlights


def build_discussion(records: list[RunRecord], dataset_name: str, mode: str) -> str:
    summary = summarize(records)
    failures = failure_breakdown(records)
    aggregate = failures.get("aggregate", {})
    react = summary.get("react", {})
    reflexion = summary.get("reflexion", {})
    delta = summary.get("delta_reflexion_minus_react", {})

    improved = 0
    regressed = 0
    react_by_qid = {r.qid: r for r in records if r.agent_type == "react"}
    reflexion_by_qid = {r.qid: r for r in records if r.agent_type == "reflexion"}
    for qid, react_row in react_by_qid.items():
        reflexion_row = reflexion_by_qid.get(qid)
        if not reflexion_row:
            continue
        if not react_row.is_correct and reflexion_row.is_correct:
            improved += 1
        elif react_row.is_correct and not reflexion_row.is_correct:
            regressed += 1

    failure_lines = []
    for mode_key, count in sorted(aggregate.items(), key=lambda item: item[1], reverse=True):
        if mode_key == "none":
            continue
        label = FAILURE_MODE_LABELS.get(mode_key, mode_key)
        failure_lines.append(f"- **{mode_key}** ({count} cases): {label}")

    return (
        f"This report evaluates ReAct and Reflexion agents on **{dataset_name}** using **{mode}** mode "
        f"with Groq `llama-3.3-70b-versatile`. Across {len(records)} runs, ReAct reached "
        f"**{react.get('em', 0):.1%} EM** with {react.get('avg_attempts', 1)} attempt on average, while Reflexion "
        f"reached **{reflexion.get('em', 0):.1%} EM** with {reflexion.get('avg_attempts', 1)} attempts. "
        f"Reflexion improved {improved} questions that ReAct missed and regressed on {regressed}.\n\n"
        f"**Failure mode analysis** (aggregate):\n"
        + "\n".join(failure_lines)
        + "\n\n"
        f"`wrong_final_answer` usually means the actor returned an overly verbose phrase or a related but "
        f"non-matching entity (e.g. answering 'Yes, they were both American.' when gold is 'yes'). "
        f"`incomplete_multi_hop` appears when the model stops after the first hop. `reflection_overfit` "
        f"means reflection memory did not fix the answer within three attempts — often on comparison or "
        f"bridge questions with long distractor paragraphs.\n\n"
        f"**Cost tradeoff:** Reflexion used about {delta.get('tokens_abs', 0):.0f} more tokens and "
        f"{delta.get('latency_abs', 0):.0f} ms more latency per question than ReAct. The structured JSON "
        f"evaluator and reflection memory extensions make failures easier to audit in `report.json`."
    )


def build_report(records: list[RunRecord], dataset_name: str, mode: str = "mock") -> ReportPayload:
    examples = [
        {
            "qid": r.qid,
            "agent_type": r.agent_type,
            "question": r.question,
            "gold_answer": r.gold_answer,
            "predicted_answer": r.predicted_answer,
            "is_correct": r.is_correct,
            "attempts": r.attempts,
            "failure_mode": r.failure_mode,
            "reflection_count": len(r.reflections),
            "token_estimate": r.token_estimate,
            "latency_ms": r.latency_ms,
        }
        for r in records
    ]
    return ReportPayload(
        meta={
            "dataset": dataset_name,
            "mode": mode,
            "num_records": len(records),
            "agents": sorted({r.agent_type for r in records}),
        },
        summary=summarize(records),
        failure_modes=failure_breakdown(records),
        examples=examples,
        extensions=[
            "structured_evaluator",
            "reflection_memory",
            "benchmark_report_json",
            "mock_mode_for_autograding",
        ],
        discussion=build_discussion(records, dataset_name, mode),
    )


def _format_example_block(record: RunRecord) -> str:
    status = "CORRECT" if record.is_correct else "WRONG"
    reflections = ""
    if record.reflections:
        last = record.reflections[-1]
        reflections = (
            f"\n- Reflection lesson: {last.lesson}\n"
            f"- Next strategy: {last.next_strategy}"
        )
    return (
        f"### {record.agent_type.upper()} — `{record.qid}` ({status})\n"
        f"- Question: {record.question}\n"
        f"- Gold: `{record.gold_answer}`\n"
        f"- Predicted: `{record.predicted_answer}`\n"
        f"- Attempts: {record.attempts} | Failure mode: `{record.failure_mode}` | "
        f"Tokens: {record.token_estimate} | Latency: {record.latency_ms} ms"
        f"{reflections}\n"
    )


def save_report(report: ReportPayload, out_dir: str | Path, records: list[RunRecord] | None = None) -> tuple[Path, Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "report.json"
    md_path = out_dir / "report.md"
    payload = report.model_dump() if hasattr(report, "model_dump") else report.dict()
    json_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    s = report.summary
    react = s.get("react", {})
    reflexion = s.get("reflexion", {})
    delta = s.get("delta_reflexion_minus_react", {})
    ext_lines = "\n".join(f"- {item}" for item in report.extensions)

    failure_analysis = []
    for mode_key, count in sorted(report.failure_modes.get("aggregate", {}).items(), key=lambda x: x[1], reverse=True):
        label = FAILURE_MODE_LABELS.get(mode_key, mode_key)
        failure_analysis.append(f"| `{mode_key}` | {count} | {label} |")
    failure_table = "\n".join(failure_analysis)

    if records:
        highlight_md = "\n".join(_format_example_block(r) for r in _pick_highlight_examples(records))
    else:
        highlight_md = "\n".join(
            f"- **{ex['agent_type']}** `{ex['qid']}`: gold=`{ex['gold_answer']}` → pred=`{ex['predicted_answer']}` "
            f"({'✓' if ex['is_correct'] else '✗'} {ex['failure_mode']})"
            for ex in report.examples[:12]
        )

    md = f"""# Lab 16 — Reflexion Agent Benchmark Report

## 1. Metadata
| Field | Value |
|---|---|
| Dataset | `{report.meta['dataset']}` |
| Mode | `{report.meta['mode']}` |
| Total records | {report.meta['num_records']} |
| Agents | {', '.join(report.meta['agents'])} |

## 2. Summary
| Metric | ReAct | Reflexion | Δ (Reflexion − ReAct) |
|---|---:|---:|---:|
| Exact Match (EM) | {react.get('em', 0)} | {reflexion.get('em', 0)} | {delta.get('em_abs', 0)} |
| Avg attempts | {react.get('avg_attempts', 0)} | {reflexion.get('avg_attempts', 0)} | {delta.get('attempts_abs', 0)} |
| Avg tokens | {react.get('avg_token_estimate', 0)} | {reflexion.get('avg_token_estimate', 0)} | {delta.get('tokens_abs', 0)} |
| Avg latency (ms) | {react.get('avg_latency_ms', 0)} | {reflexion.get('avg_latency_ms', 0)} | {delta.get('latency_abs', 0)} |

## 3. Failure Mode Analysis
| Mode | Count | Description |
|---|---:|---|
{failure_table}

## 4. Highlighted Examples
{highlight_md}

## 5. Extensions Implemented
{ext_lines}

## 6. Discussion
{report.discussion}

---
*Generated by `reflexion_lab.reporting` — submit `report.json` for autograding.*
"""
    md_path.write_text(md, encoding="utf-8")
    return json_path, md_path
