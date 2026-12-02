import csv
import json
import os
from typing import Optional


def read_csv(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path: str, data: list[dict], fieldnames: Optional[list[str]] = None):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if not data:
        return
    fieldnames = fieldnames or list(data[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)


def append_csv(path: str, data: list[dict], fieldnames: Optional[list[str]] = None):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    if not data:
        return
    exists = os.path.exists(path)
    fieldnames = fieldnames or list(data[0].keys())
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not exists:
            writer.writeheader()
        writer.writerows(data)


def read_jsonl(path: str) -> list[dict]:
    if not os.path.exists(path):
        return []
    result = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                result.append(json.loads(line))
    return result


def append_jsonl(path: str, data: list[dict]):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        for item in data:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")


def deduplicate_words(data: list[dict]) -> list[dict]:
    seen: set[str] = set()
    result = []
    for row in data:
        sense_id = row.get("sense_id", "").strip().lower()
        if sense_id and sense_id not in seen:
            seen.add(sense_id)
            result.append(row)
    return result
