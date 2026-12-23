"""Convert HotpotQA dev distractor JSON to lab QAExample format."""

from __future__ import annotations

import json
from pathlib import Path

import typer

app = typer.Typer(add_completion=False)

LEVEL_MAP = {"easy": "easy", "medium": "medium", "hard": "hard"}


def convert_item(item: dict) -> dict:
    context = []
    for title, sentences in item["context"]:
        text = " ".join(sentences) if isinstance(sentences, list) else str(sentences)
        context.append({"title": title, "text": text})
    return {
        "qid": item["_id"],
        "difficulty": LEVEL_MAP.get(item.get("level", "medium"), "medium"),
        "question": item["question"],
        "gold_answer": item["answer"],
        "context": context,
    }


@app.command()
def main(
    input_path: str = "hotpot_dev_distractor_v1.json",
    output_path: str = "data/hotpot_50.json",
    limit: int = 50,
) -> None:
    raw = json.loads(Path(input_path).read_text(encoding="utf-8"))
    converted = [convert_item(item) for item in raw[:limit]]
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(converted, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(converted)} examples to {out}")


if __name__ == "__main__":
    app()
