"""Inter-coder reliability: Krippendorff's alpha (nominal on value, ordinal on crc_score),
percent agreement per variable, and a disagreement sheet for reconciliation.

Usage: python scripts/03_reliability.py data/coding/matrix_C1.csv data/coding/matrix_C2.csv
Outputs: outputs/tables/reliability.csv, data/coding/disagreements.csv
"""
from __future__ import annotations

import sys
from collections import Counter
from itertools import permutations
from pathlib import Path

import utils


def kalpha(units: list[list], metric: str = "nominal") -> float | None:
    """Krippendorff's alpha for two or more coders; units = list of value lists (missing removed).
    Ordinal metric follows Krippendorff (2011, 'Computing Krippendorff's alpha-reliability')."""
    units = [u for u in units if len(u) >= 2]
    if not units:
        return None
    o = Counter()
    for u in units:
        m = len(u)
        for a, b in permutations(range(m), 2):
            o[(u[a], u[b])] += 1 / (m - 1)
    vals = sorted({x for u in units for x in u}, key=lambda x: float(x) if metric != "nominal" else str(x))
    n_c = Counter()
    for (c, _k), w in o.items():
        n_c[c] += w
    n = sum(n_c.values())
    if n <= 1 or len(vals) < 2:
        return 1.0 if len(vals) == 1 else None

    def delta(c, k):
        if metric == "nominal":
            return 0.0 if c == k else 1.0
        i, j = sorted((vals.index(c), vals.index(k)))
        s = sum(n_c[vals[g]] for g in range(i, j + 1)) - (n_c[c] + n_c[k]) / 2
        return s ** 2

    d_o = sum(w * delta(c, k) for (c, k), w in o.items()) / n
    d_e = sum(n_c[c] * n_c[k] * delta(c, k) for c in vals for k in vals) / (n * (n - 1))
    return None if d_e == 0 else 1 - d_o / d_e


def main() -> None:
    a = {(r["jurisdiction"], r["var_id"]): r for r in utils.read_csv(Path(sys.argv[1]))}
    b = {(r["jurisdiction"], r["var_id"]): r for r in utils.read_csv(Path(sys.argv[2]))}
    v = utils.variables()
    scored = [k for k, s in v["variables"].items() if s["scored"]]
    keys = sorted(k for k in a.keys() & b.keys() if k[1] in scored)
    rows, dis = [], []

    def block(label, ks):
        val_units = [[a[k]["value"], b[k]["value"]] for k in ks if a[k]["value"] and b[k]["value"]]
        sc_units = [[a[k]["crc_score"], b[k]["crc_score"]] for k in ks if a[k]["crc_score"] and b[k]["crc_score"]]
        agree = sum(x == y for x, y in val_units)
        rows.append({"scope": label, "n_units": len(val_units),
                     "pct_agree_value": round(100 * agree / len(val_units), 1) if val_units else "",
                     "alpha_nominal_value": _r(kalpha(val_units, "nominal")),
                     "alpha_ordinal_crc_score": _r(kalpha(sc_units, "ordinal"))})

    block("ALL V01-V10", keys)
    for vid in scored:
        block(vid, [k for k in keys if k[1] == vid])
    for k in sorted(a.keys() & b.keys()):
        if a[k]["value"] != b[k]["value"] or a[k]["crc_score"] != b[k]["crc_score"]:
            dis.append({"jurisdiction": k[0], "var_id": k[1],
                        "value_C1": a[k]["value"], "value_C2": b[k]["value"],
                        "score_C1": a[k]["crc_score"], "score_C2": b[k]["crc_score"],
                        "sources_C1": a[k]["source_ids"], "sources_C2": b[k]["source_ids"],
                        "resolved_value": "", "resolved_score": "", "resolution_note": ""})
    utils.write_csv(utils.path("tables") / "reliability.csv", rows)
    dpath = utils.path("coding") / "disagreements.csv"
    if dpath.exists() and "--overwrite" not in sys.argv:
        dpath = dpath.with_name("disagreements_new.csv")
        print(f"disagreements.csv exists; wrote {dpath.name} instead (use --overwrite)")
    utils.write_csv(dpath, dis, ["jurisdiction", "var_id", "value_C1", "value_C2", "score_C1", "score_C2",
                                 "sources_C1", "sources_C2", "resolved_value", "resolved_score", "resolution_note"])
    t = utils.cfg()["reliability"]
    for r in rows:
        print(f"{r['scope']:12} n={r['n_units']:3} agree={r['pct_agree_value']}% "
              f"alpha(value)={r['alpha_nominal_value']} alpha(score)={r['alpha_ordinal_crc_score']}")
    overall = rows[0]["alpha_nominal_value"]
    if overall != "" and overall < t["minimum_alpha"]:
        print(f"Overall alpha {overall} < {t['minimum_alpha']}: revise the codebook and re-code (log in codebook/changes.md).")
    print(f"{len(dis)} disagreements -> {dpath}")


def _r(x):
    return "" if x is None else round(x, 3)


if __name__ == "__main__":
    main()
