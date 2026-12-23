from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from agent_advanced import AdvancedAgent
from agent_baseline import BaselineAgent
from config import LabConfig, load_config


@dataclass
class BenchmarkRow:
    agent_name: str
    agent_tokens_only: int
    prompt_tokens_processed: int
    recall_score: float
    response_quality: float
    memory_growth_bytes: int
    compactions: int


def load_conversations(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def recall_points(answer: str, expected: list[str]) -> float:
    if not expected:
        return 1.0
    answer_low = answer.lower()
    matched = sum(1 for item in expected if item.lower() in answer_low)
    if matched == len(expected):
        return 1.0
    if matched > 0:
        return 0.5
    return 0.0


def heuristic_quality(answer: str, expected: list[str]) -> float:
    recall = recall_points(answer, expected)
    if recall >= 1.0:
        return 1.0
    if recall >= 0.5:
        return 0.7
    if answer.strip() and answer.strip() != "Mình chưa có đủ thông tin trong phiên này.":
        return 0.3
    return 0.0


def _sum_prompt_tokens(agent, thread_ids: set[str]) -> int:
    return sum(agent.prompt_token_usage(thread_id) for thread_id in thread_ids)


def _sum_agent_tokens(agent, thread_ids: set[str]) -> int:
    if hasattr(agent, "sessions"):
        return sum(agent.token_usage(thread_id) for thread_id in thread_ids)
    return sum(agent.token_usage(thread_id) for thread_id in thread_ids)


def run_agent_benchmark(agent_name: str, agent, conversations: list[dict[str, Any]], config: LabConfig) -> BenchmarkRow:
    recall_scores: list[float] = []
    quality_scores: list[float] = []
    thread_ids: set[str] = set()
    memory_sizes: list[int] = []
    user_ids: set[str] = set()

    for conversation in conversations:
        user_id = conversation["user_id"]
        user_ids.add(user_id)
        thread_id = conversation["id"]
        thread_ids.add(thread_id)

        initial_memory = agent.memory_file_size(user_id) if hasattr(agent, "memory_file_size") else 0

        for turn in conversation["turns"]:
            result = agent.reply(user_id, thread_id, turn)
            thread_ids.add(thread_id)

        if hasattr(agent, "memory_file_size"):
            memory_sizes.append(agent.memory_file_size(user_id) - initial_memory)

        for idx, question in enumerate(conversation.get("recall_questions", []), start=1):
            recall_thread = f"recall-{conversation['id']}-{idx}"
            thread_ids.add(recall_thread)
            answer = agent.reply(user_id, recall_thread, question["question"])["response"]
            expected = question.get("expected_contains", [])
            recall_scores.append(recall_points(answer, expected))
            quality_scores.append(heuristic_quality(answer, expected))

    compactions = 0
    if hasattr(agent, "total_compactions"):
        compactions = agent.total_compactions()
    else:
        compactions = sum(agent.compaction_count(tid) for tid in thread_ids)

    return BenchmarkRow(
        agent_name=agent_name,
        agent_tokens_only=_sum_agent_tokens(agent, thread_ids),
        prompt_tokens_processed=_sum_prompt_tokens(agent, thread_ids),
        recall_score=sum(recall_scores) / len(recall_scores) if recall_scores else 0.0,
        response_quality=sum(quality_scores) / len(quality_scores) if quality_scores else 0.0,
        memory_growth_bytes=max(memory_sizes) if memory_sizes else 0,
        compactions=compactions,
    )


def format_rows(rows: list[BenchmarkRow]) -> str:
    headers = [
        "Agent",
        "Agent tokens only",
        "Prompt tokens processed",
        "Cross-session recall",
        "Response quality",
        "Memory growth (bytes)",
        "Compactions",
    ]
    table_rows = [
        [
            row.agent_name,
            row.agent_tokens_only,
            row.prompt_tokens_processed,
            f"{row.recall_score:.2f}",
            f"{row.response_quality:.2f}",
            row.memory_growth_bytes,
            row.compactions,
        ]
        for row in rows
    ]

    try:
        from tabulate import tabulate

        return tabulate(table_rows, headers=headers, tablefmt="github")
    except ImportError:
        lines = [" | ".join(headers), " | ".join(["---"] * len(headers))]
        for table_row in table_rows:
            lines.append(" | ".join(str(cell) for cell in table_row))
        return "\n".join(lines)


def main() -> None:
    config = load_config(Path(__file__).resolve().parent.parent)
    standard = load_conversations(config.data_dir / "conversations.json")
    stress = load_conversations(config.data_dir / "advanced_long_context.json")

    print("## Standard Benchmark")
    baseline_std = BaselineAgent(config, force_offline=True)
    advanced_std = AdvancedAgent(config, force_offline=True)
    std_rows = [
        run_agent_benchmark("Baseline", baseline_std, standard, config),
        run_agent_benchmark("Advanced", advanced_std, standard, config),
    ]
    print(format_rows(std_rows))

    print("\n## Long-Context Stress Benchmark")
    baseline_stress = BaselineAgent(config, force_offline=True)
    advanced_stress = AdvancedAgent(config, force_offline=True)
    stress_rows = [
        run_agent_benchmark("Baseline", baseline_stress, stress, config),
        run_agent_benchmark("Advanced", advanced_stress, stress, config),
    ]
    print(format_rows(stress_rows))


if __name__ == "__main__":
    main()
