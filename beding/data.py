"""CUAD v1 download, split loading and the dev list."""
from __future__ import annotations

import csv
import json
import random
import zipfile
from pathlib import Path

import requests
import yaml

from beding.common import CLAUSE_TYPES, Contract, Span

BASE_URL = "https://raw.githubusercontent.com/TheAtticusProject/cuad/main/"
FILES = ["data.zip", "category_descriptions.csv"]
ZIP_MEMBERS = ["CUADv1.json", "test.json"]
DEV_FILE = Path("results/dev_contracts.txt")

# CUAD's spelling of each category name, in CLAUSE_TYPES order.
CUAD_NAMES = {
    "Change of Control": "Change Of Control",
    "Anti-Assignment": "Anti-Assignment",
    "Exclusivity": "Exclusivity",
    "Non-Compete": "Non-Compete",
}

# Filled by the last load_split call: how many label offsets were wrong.
STATS = {"labels": 0, "mismatch": 0, "fixed": 0, "dropped": 0}


def fetch(data_dir: str = "data") -> None:
    """Download CUAD v1 data.zip and category_descriptions.csv and unzip. Skips what is there."""
    d = Path(data_dir)
    d.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        target = d / name
        if target.exists():
            continue
        r = requests.get(BASE_URL + name, timeout=300)
        r.raise_for_status()
        target.write_bytes(r.content)
    with zipfile.ZipFile(d / "data.zip") as z:
        for member in ZIP_MEMBERS:
            if not (d / member).exists():
                z.extract(member, d)


def _read(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))["data"]


def fix_span(context: str, text: str, start: int) -> Span | None:
    """Span of `text` in `context`. Uses `start` if it is right, else the nearest occurrence, else None."""
    end = start + len(text)
    if context[start:end] == text:
        return Span(start, end)
    best = None
    i = context.find(text)
    while i != -1:
        if best is None or abs(i - start) < abs(best - start):
            best = i
        i = context.find(text, i + 1)
    return None if best is None else Span(best, best + len(text))


def _labels_of(entry: dict, stats: dict) -> tuple[Contract, dict[str, list[Span]]]:
    para = entry["paragraphs"][0]
    context = para["context"]
    by_type = {t: [] for t in CLAUSE_TYPES}
    wanted = {CUAD_NAMES[t]: t for t in CLAUSE_TYPES}
    for qa in para["qas"]:
        cat = qa["id"].rsplit("__", 1)[-1]
        if cat not in wanted:
            continue
        for a in qa["answers"]:
            stats["labels"] += 1
            text, start = a["text"], a["answer_start"]
            if context[start:start + len(text)] != text:
                stats["mismatch"] += 1
            span = fix_span(context, text, start)
            if span is None:
                stats["dropped"] += 1
                continue
            if context[start:start + len(text)] != text:
                stats["fixed"] += 1
            by_type[wanted[cat]].append(span)
    for spans in by_type.values():
        spans.sort(key=lambda s: (s.start, s.end))
    return Contract(entry["title"], context), by_type


def read_dev_list(path: str | Path = DEV_FILE) -> list[str]:
    return [t for t in Path(path).read_text(encoding="utf-8").splitlines() if t.strip()]


def make_dev_list(labels: dict[str, dict[str, list[Span]]], titles: list[str], n: int = 30,
                  seed: int = 42, min_per_type: int = 8) -> list[str]:
    """Pick n titles with random.Random(seed): draw samples of `titles` (in the given order)
    until every clause type has at least min_per_type labeled contracts. Deterministic."""
    rng = random.Random(seed)
    for _ in range(100000):
        pick = rng.sample(titles, n)
        if all(sum(bool(labels[t][c]) for t in pick) >= min_per_type for c in CLAUSE_TYPES):
            return pick
    raise ValueError("no sample meets the per type minimum")


def load_split(split: str, data_dir: str = "data", dev_file: str | Path = DEV_FILE):
    """Return (contracts, labels) for "test", "train" or "dev". Offset check stats go to STATS."""
    if split not in ("test", "train", "dev"):
        raise ValueError(f"unknown split {split!r}")
    d = Path(data_dir)
    test_titles = [e["title"] for e in _read(d / "test.json")]
    allc = _read(d / "CUADv1.json")
    by_title = {e["title"]: e for e in allc}
    if split == "test":
        titles = test_titles
    else:
        test_set = set(test_titles)
        train = [e["title"] for e in allc if e["title"] not in test_set]
        titles = train if split == "train" else read_dev_list(dev_file)
    for k in STATS:
        STATS[k] = 0
    contracts, labels = [], {}
    for t in titles:
        c, lab = _labels_of(by_title[t], STATS)
        contracts.append(c)
        labels[c.id] = lab
    return contracts, labels


def load_clauses(path: str = "clauses.yaml") -> list[dict]:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))
