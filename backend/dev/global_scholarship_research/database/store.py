"""database/store.json: every accepted row, its evidence, and the permanent IDs. Written to a temporary file first, so a crash cannot damage it."""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "database/store.json"
EMPTY = {"ids": {"scholarship": {}, "provider": {}, "source": {}}, "rows": {}, "providers": {}, "batches": {}}
PREFIX = {"scholarship": ("SCH", 6), "provider": ("PRV", 5), "source": ("SRC", 6)}


def load() -> dict:
    return json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else json.loads(json.dumps(EMPTY))


def save(store: dict):
    tmp = PATH.with_suffix(".tmp")
    tmp.write_text(json.dumps(store, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, PATH)


def id_for(store: dict, kind: str, key: str) -> str:
    ids = store["ids"][kind]
    if key not in ids:
        prefix, width = PREFIX[kind]
        ids[key] = f"{prefix}-{len(ids) + 1:0{width}d}"
    return ids[key]


def records(number: int) -> Path:
    return ROOT / f"records/batch_{number:03d}.json"
