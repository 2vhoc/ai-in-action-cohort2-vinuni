from __future__ import annotations
import json
import re
from pathlib import Path
from typing import Iterable, TypeVar
from .schemas import QAExample, RunRecord

T = TypeVar("T")

def _validate_model(model_cls: type[T], data: dict) -> T:
    if hasattr(model_cls, "model_validate"):
        return model_cls.model_validate(data)  # type: ignore[attr-defined]
    return model_cls.parse_obj(data)  # type: ignore[attr-defined]

def _dump_json(record: RunRecord) -> str:
    if hasattr(record, "model_dump_json"):
        return record.model_dump_json()  # type: ignore[attr-defined]
    return record.json()

def dump_json(record: RunRecord) -> str:
    return _dump_json(record)

def normalize_answer(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9\s]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text

def load_dataset(path: str | Path) -> list[QAExample]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [_validate_model(QAExample, item) for item in raw]

def save_jsonl(path: str | Path, records: Iterable[RunRecord]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(_dump_json(record) + "\n")
