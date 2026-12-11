"""Shared helpers for the Variant 2 pipeline (standard library + pandas, pyyaml)."""
from __future__ import annotations

import csv
import datetime as dt
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["jurisdiction", "var_id", "value", "crc_score", "summary", "source_ids", "pinpoint",
          "quote_original", "quote_en", "confidence", "coder", "date_coded", "notes"]


def load_env(path: Path = ROOT / ".env") -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def cfg() -> dict:
    load_env()
    return yaml.safe_load((ROOT / "config" / "config.yaml").read_text(encoding="utf-8"))


def variables() -> dict:
    return yaml.safe_load((ROOT / "config" / "variables.yaml").read_text(encoding="utf-8"))


def path(key: str) -> Path:
    p = ROOT / cfg()["paths"][key]
    p.mkdir(parents=True, exist_ok=True)
    return p


def read_csv(p: Path) -> list[dict]:
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_csv(p: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    fields = fields or (list(rows[0].keys()) if rows else FIELDS)
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def today() -> str:
    return dt.date.today().isoformat()
