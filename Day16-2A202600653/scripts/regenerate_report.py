"""Regenerate report.json and report.md from existing benchmark jsonl files."""

from __future__ import annotations

from pathlib import Path

import typer

from run_benchmark import _load_jsonl, _sync_checkpoint
from src.reflexion_lab.reporting import build_report, save_report

app = typer.Typer(add_completion=False)


@app.command()
def main(
    out_dir: str = "outputs/groq_run",
    dataset_name: str = "hotpot_50.json",
    mode: str = "groq",
) -> None:
    out_path = Path(out_dir)
    react, reflexion = _sync_checkpoint(
        _load_jsonl(out_path / "react_runs.jsonl"),
        _load_jsonl(out_path / "reflexion_runs.jsonl"),
    )
    all_records = react + reflexion
    report = build_report(all_records, dataset_name=dataset_name, mode=mode)
    json_path, md_path = save_report(report, out_path, records=all_records)
    print(f"Records: {len(all_records)}")
    print(f"Saved: {json_path}")
    print(f"Saved: {md_path}")


if __name__ == "__main__":
    app()
