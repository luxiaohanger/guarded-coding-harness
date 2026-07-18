from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class MemoryRecord:
    timestamp: str
    kind: str
    task: str
    content: str
    tags: list[str]


class JsonlMemoryStore:
    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / "memory.jsonl"

    def append(self, kind: str, task: str, content: str, tags: list[str] | None = None) -> MemoryRecord:
        record = MemoryRecord(
            timestamp=datetime.now(timezone.utc).isoformat(),
            kind=kind,
            task=task,
            content=content,
            tags=tags or [],
        )
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")
        return record

    def search(self, query: str, limit: int = 5) -> list[MemoryRecord]:
        if not self.path.exists():
            return []
        terms = {term.lower() for term in query.split() if term}
        scored: list[tuple[int, MemoryRecord]] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            data = json.loads(line)
            record = MemoryRecord(**data)
            haystack = " ".join([record.kind, record.task, record.content, *record.tags]).lower()
            score = sum(1 for term in terms if term in haystack)
            if score:
                scored.append((score, record))
        scored.sort(key=lambda item: item[0], reverse=True)
        return [record for _, record in scored[:limit]]
