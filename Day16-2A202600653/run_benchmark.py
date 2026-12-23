from __future__ import annotations
import json
import os
from pathlib import Path
import typer
from rich import print
from src.reflexion_lab.agents import ReActAgent, ReflexionAgent
from src.reflexion_lab.reporting import build_report, save_report
from src.reflexion_lab.schemas import RunRecord
from src.reflexion_lab.utils import dump_json, load_dataset, save_jsonl
app = typer.Typer(add_completion=False)

def _append_jsonl(path: Path, record: RunRecord) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(dump_json(record) + "\n")

def _load_jsonl(path: Path) -> list[RunRecord]:
    if not path.exists():
        return []
    records: list[RunRecord] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if hasattr(RunRecord, "model_validate"):
            records.append(RunRecord.model_validate(json.loads(line)))  # type: ignore[attr-defined]
        else:
            records.append(RunRecord.parse_raw(line))  # type: ignore[attr-defined]
    return records

def _sync_checkpoint(react_records: list[RunRecord], reflexion_records: list[RunRecord]) -> tuple[list[RunRecord], list[RunRecord]]:
    n = min(len(react_records), len(reflexion_records))
    return react_records[:n], reflexion_records[:n]

@app.command()
def main(
    dataset: str = "data/hotpot_mini.json",
    out_dir: str = "outputs/sample_run",
    reflexion_attempts: int = 3,
    mode: str = "",
    limit: int = 0,
    resume: bool = True,
) -> None:
    if not mode:
        mode = "mock" if os.getenv("REFLEXION_USE_MOCK", "0") == "1" else "groq"
    examples = load_dataset(dataset)
    if limit > 0:
        examples = examples[:limit]
    react = ReActAgent()
    reflexion = ReflexionAgent(max_attempts=reflexion_attempts)
    out_path = Path(out_dir)
    react_path = out_path / "react_runs.jsonl"
    reflexion_path = out_path / "reflexion_runs.jsonl"
    if not resume:
        react_path.unlink(missing_ok=True)
        reflexion_path.unlink(missing_ok=True)
        react_records, reflexion_records, start_idx = [], [], 0
    else:
        react_records, reflexion_records = _sync_checkpoint(_load_jsonl(react_path), _load_jsonl(reflexion_path))
        start_idx = len(react_records)
    total = len(examples)
    for idx in range(start_idx, total):
        example = examples[idx]
        print(f"[cyan]({idx + 1}/{total})[/cyan] ReAct: {example.qid}")
        react_record = react.run(example)
        react_records.append(react_record)
        _append_jsonl(react_path, react_record)
        print(f"[cyan]({idx + 1}/{total})[/cyan] Reflexion: {example.qid}")
        reflexion_record = reflexion.run(example)
        reflexion_records.append(reflexion_record)
        _append_jsonl(reflexion_path, reflexion_record)
    all_records = react_records + reflexion_records
    save_jsonl(react_path, react_records)
    save_jsonl(reflexion_path, reflexion_records)
    report = build_report(all_records, dataset_name=Path(dataset).name, mode=mode)
    json_path, md_path = save_report(report, out_path, records=all_records)
    print(f"[green]Saved[/green] {json_path}")
    print(f"[green]Saved[/green] {md_path}")
    print(json.dumps(report.summary, indent=2))

if __name__ == "__main__":
    app()
