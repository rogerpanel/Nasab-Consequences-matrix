"""Tables and figure from the final matrix, plus the technique typology (T1-T7).

Usage: python scripts/05_analysis.py [data/coding/matrix_final.csv]
Outputs (outputs/tables): matrix_wide.csv, matrix_wide.md, crc_scores.csv,
         crc_score_distribution.csv (profile per jurisdiction; scores are never summed), typology.csv,
         jurisdiction_profile.csv; (outputs/figures): crc_heatmap.png
T5 (presumption stretching) cannot be derived from codes: it is set by hand in config/variables.yaml
(typology_T5). Cells coded not_determined give 'n.d.' in the typology and a blank in crc_scores.csv.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

import utils


def main() -> None:
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else utils.path("coding") / "matrix_final.csv"
    df = pd.read_csv(src, dtype=str).fillna("")
    v = utils.variables()
    names = {k: s["name"] for k, s in v["variables"].items()}
    order = list(v["jurisdictions"])
    t = utils.path("tables")
    wide = df.pivot(index="var_id", columns="jurisdiction", values="value").reindex(columns=order)
    wide.index = [f"{i} {names[i]}" for i in wide.index]
    wide.to_csv(t / "matrix_wide.csv")
    (t / "matrix_wide.md").write_text(wide.to_markdown() if _has_tabulate() else wide.to_string(), encoding="utf-8")
    sc = df[df["crc_score"] != ""].copy()
    sc["crc_score"] = sc["crc_score"].astype(int)
    scored = [k for k, x in v["variables"].items() if x["scored"]]
    scores = sc.pivot(index="var_id", columns="jurisdiction", values="crc_score").reindex(index=scored, columns=order)
    scores.astype("Int64").to_csv(t / "crc_scores.csv")  # blank = not determined
    # Scores are ordinal judgments on different variables: report the profile, never a sum or mean.
    dist = pd.DataFrame({j: scores[j].value_counts().reindex([0, 1, 2, 3], fill_value=0) for j in order}).T
    dist.columns = [f"n_score_{int(c)}" for c in dist.columns]
    dist["n_not_scored"] = [int(scores[j].isna().sum()) for j in order]
    dist.index.name = "jurisdiction"
    dist.to_csv(t / "crc_score_distribution.csv")
    g = {(r.jurisdiction, r.var_id): r.value for r in df.itertuples()}
    typ = []
    t5 = v.get("typology_T5", {})
    for j in order:
        val = lambda vid: g.get((j, vid), "")
        nd = lambda *vids: any(val(x) in {"not_determined", ""} for x in vids)
        flag = lambda cond, *vids: "n.d." if nd(*vids) else ("yes" if cond else "no")
        typ.append({
            "jurisdiction": j,
            "T1_maternal_full": flag(val("V01") == "full", "V01"),
            "T2_duties_without_nasab": flag(val("V04") in {"yes_statute", "yes_case_law"}
                                            and val("V02") != "yes_creates_nasab", "V04"),
            "T3_evidentiary_opening": flag(val("V03") in {"admissible_creates_nasab", "admissible_limited_effects"}, "V03"),
            "T4_name_device": flag(val("V05") in {"father_surname", "neutral_assigned"} and val("V06") != "from_both", "V05"),
            "T5_presumption_stretching": {True: "yes", False: "no"}.get(t5.get(j), "n.d."),
            "T6_registration_decoupling": flag(val("V08") in {"standard_no_marker", "administrative_special_procedure"}
                                               and val("V09") != "hadd_or_criminal_offence_active", "V08", "V09"),
            "T7_maternal_nationality": "n.d." if val("V07") == "unclear" else flag(val("V07") == "via_mother_equal", "V07"),
        })
    utils.write_csv(t / "typology.csv", typ)
    prof = df[df["var_id"].isin(["V11", "V12"])][["jurisdiction", "var_id", "value", "summary", "source_ids"]]
    prof.to_csv(t / "jurisdiction_profile.csv", index=False)
    heatmap(scores, names, utils.path("figures") / "crc_heatmap.png")
    print(f"tables -> {t}; figure -> outputs/figures/crc_heatmap.png")


def heatmap(scores, names, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7, 5))
    data = scores.astype(float).values
    im = ax.imshow(data, cmap="Greys", vmin=0, vmax=3, aspect="auto")
    ax.set_xticks(range(len(scores.columns)), scores.columns)
    ax.set_yticks(range(len(scores.index)), [f"{i} {names[i]}" for i in scores.index], fontsize=8)
    for y in range(data.shape[0]):
        for x in range(data.shape[1]):
            val = data[y, x]
            if val != val:
                ax.text(x, y, "n.d.", ha="center", va="center", color="0.45", fontsize=7)
            else:
                ax.text(x, y, int(val), ha="center", va="center", color="white" if val >= 2 else "black", fontsize=8)
    fig.colorbar(im, ax=ax, label="CRC-alignment score (0-3)")
    ax.set_title("CRC alignment by variable and jurisdiction")
    fig.tight_layout(); fig.savefig(out, dpi=300)
    # Editable data for the journal: the same numbers are in outputs/tables/crc_scores.csv


def _has_tabulate() -> bool:
    try:
        import tabulate  # noqa: F401
        return True
    except ImportError:
        return False


if __name__ == "__main__":
    main()
