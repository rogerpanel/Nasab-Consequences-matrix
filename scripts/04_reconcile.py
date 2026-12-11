"""Build data/coding/matrix_final.csv from coder C1's sheet plus the resolved disagreements.

Fill 'resolved_value' and 'resolved_score' (and a note) for every row in disagreements.csv first.
Usage: python scripts/04_reconcile.py
"""
from __future__ import annotations

import sys

import utils


def main() -> None:
    c = utils.path("coding")
    base = utils.read_csv(c / "matrix_C1.csv")
    dis = {(d["jurisdiction"], d["var_id"]): d for d in utils.read_csv(c / "disagreements.csv")}
    open_rows = [k for k, d in dis.items() if not d["resolved_value"].strip()]
    if open_rows:
        print(f"{len(open_rows)} disagreements unresolved, e.g. {open_rows[:5]}. Resolve them first.")
        sys.exit(1)
    for r in base:
        d = dis.get((r["jurisdiction"], r["var_id"]))
        if d:
            r["value"] = d["resolved_value"]
            r["crc_score"] = d["resolved_score"]
            r["notes"] = (r["notes"] + " | reconciled: " + d["resolution_note"]).strip(" |")
        r["coder"] = "C1+C2"
    utils.write_csv(c / "matrix_final.csv", base, utils.FIELDS)
    print(f"wrote {c / 'matrix_final.csv'}; now run scripts/02_validate.py on it")


if __name__ == "__main__":
    main()
