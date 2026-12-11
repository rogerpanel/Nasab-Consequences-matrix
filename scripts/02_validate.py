"""Check a coding sheet against the codebook and the source register.

Usage: python scripts/02_validate.py data/coding/matrix_C1.csv
Writes outputs/tables/validation_<name>.csv and prints a summary. Exit code 1 if errors.
"""
from __future__ import annotations

import sys
from pathlib import Path

import utils


def main() -> None:
    p = Path(sys.argv[1])
    rows = utils.read_csv(p)
    v = utils.variables()
    reg = {r["source_id"]: r for r in utils.read_csv(utils.ROOT / "codebook" / "source_register.csv")}
    issues = []

    def add(r, level, msg):
        issues.append({"jurisdiction": r.get("jurisdiction"), "var_id": r.get("var_id"), "level": level, "issue": msg})

    seen = set()
    for r in rows:
        key = (r["jurisdiction"], r["var_id"])
        if key in seen:
            add(r, "error", "duplicate row")
        seen.add(key)
        spec = v["variables"].get(r["var_id"])
        if r["jurisdiction"] not in v["jurisdictions"] or spec is None:
            add(r, "error", "unknown jurisdiction or variable"); continue
        if not r["value"].strip():
            add(r, "todo", "not coded yet"); continue
        if isinstance(spec["values"], list) and r["value"] not in [str(x) for x in spec["values"]]:
            add(r, "error", f"value '{r['value']}' not in codebook list")
        if r["value"] == "not_determined":
            if r["crc_score"]:
                add(r, "error", "not_determined cells carry no score")
            add(r, "warning", "not determined from the sources read")
            continue
        if spec["scored"]:
            if r["value"] == "unclear" and not r["crc_score"]:
                add(r, "warning", "law unclear on the texts read: no score")
            elif r["crc_score"] not in {"0", "1", "2", "3"}:
                add(r, "error", "crc_score must be 0-3")
        elif r["crc_score"]:
            add(r, "warning", "crc_score given for an unscored variable")
        ids = [s.strip() for s in r["source_ids"].split(";") if s.strip()]
        if not ids:
            add(r, "error", "no source_ids")
        for s in ids:
            if s not in reg:
                add(r, "error", f"source_id '{s}' not in codebook/source_register.csv")
        if ids and all(reg.get(s, {}).get("level") in {"4", "5"} for s in ids):
            add(r, "warning", "coded from secondary sources only: find the primary text")
        if not r["pinpoint"].strip():
            add(r, "warning", "no pinpoint (article/section/paragraph)")
        if r["confidence"] not in {"high", "medium", "low"}:
            add(r, "error", "confidence must be high/medium/low")
        if r["confidence"] == "low":
            add(r, "warning", "low confidence: keep on the open list")
        if not r["summary"].strip():
            add(r, "warning", "no summary")
    missing = {(j, vid) for j in v["jurisdictions"] for vid in v["variables"]} - seen
    for j, vid in sorted(missing):
        issues.append({"jurisdiction": j, "var_id": vid, "level": "error", "issue": "row missing"})
    out = utils.path("tables") / f"validation_{p.stem}.csv"
    utils.write_csv(out, issues or [{"jurisdiction": "", "var_id": "", "level": "ok", "issue": "no issues"}],
                    ["jurisdiction", "var_id", "level", "issue"])
    counts = {}
    for i in issues:
        counts[i["level"]] = counts.get(i["level"], 0) + 1
    print(f"{p.name}: {counts or 'no issues'} -> {out}")
    sys.exit(1 if counts.get("error") else 0)


if __name__ == "__main__":
    main()
