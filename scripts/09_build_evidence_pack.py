"""Merge the verified extracts into one evidence pack for the coders.

Reads   data/processed/verified/<XX>.csv  (one per jurisdiction; schema in that folder's README)
Writes  codebook/evidence_pack.csv            all verified rows, sorted by jurisdiction and variable
        docs/evidence/<XX>.md                 the same rows as a readable sheet per jurisdiction
        outputs/tables/evidence_coverage.csv  jurisdiction x variable: rows and best evidence grade
and adds any source_id not yet in codebook/source_register.csv (never overwrites an existing row).

The pack holds legal text and a plain-language reading. It holds NO coded values: coders decide.
Usage: python scripts/09_build_evidence_pack.py
"""
from __future__ import annotations

import utils

GRADE_LEVEL = {"primary_official": "1", "primary_unofficial": "3", "secondary": "4", "press": "5"}
GRADE_RANK = {"primary_official": 0, "primary_unofficial": 1, "secondary": 2, "press": 3}
LANG = {"IR": "fa", "MA": "ar/fr", "TN": "fr", "DZ": "fr/ar", "ID": "id", "MY": "en/ms", "PK": "en"}
FIELDS = ["jurisdiction", "var_id", "source_id", "citation", "pinpoint", "quote_original", "quote_en",
          "translator", "url", "accessed", "evidence_grade", "proposed_reading", "notes"]


def main() -> None:
    v = utils.variables()
    vdir = utils.ROOT / "data" / "processed" / "verified"
    rows = []
    for j in v["jurisdictions"]:
        p = vdir / f"{j}.csv"
        if p.exists():
            rows += [r for r in utils.read_csv(p) if r.get("var_id")]
    rows.sort(key=lambda r: (list(v["jurisdictions"]).index(r["jurisdiction"]), r["var_id"], r["source_id"]))
    utils.write_csv(utils.ROOT / "codebook" / "evidence_pack.csv", rows, FIELDS)

    # source register: add missing ids only
    reg_path = utils.ROOT / "codebook" / "source_register.csv"
    reg = utils.read_csv(reg_path)
    reg_fields = list(reg[0].keys())
    known = {r["source_id"] for r in reg}
    added = 0
    for r in rows:
        if r["source_id"] in known:
            continue
        known.add(r["source_id"])
        added += 1
        reg.append({"source_id": r["source_id"], "jurisdiction": r["jurisdiction"],
                    "level": GRADE_LEVEL.get(r["evidence_grade"], ""), "type": "statute",
                    "citation": r["citation"], "url": r["url"], "language": LANG.get(r["jurisdiction"], ""),
                    "access": "free", "status": f"text_read_{r['evidence_grade']}",
                    "checked_on": r["accessed"],
                    "notes": "added from data/processed/verified by 09_build_evidence_pack.py; check type"})
    utils.write_csv(reg_path, reg, reg_fields)

    # readable sheets
    edir = utils.ROOT / "docs" / "evidence"
    edir.mkdir(parents=True, exist_ok=True)
    names = {k: s["name"] for k, s in v["variables"].items()}
    cover = []
    for j, jname in v["jurisdictions"].items():
        jr = [r for r in rows if r["jurisdiction"] == j]
        out = [f"# Evidence sheet: {jname}", "",
               "Legal text read on the source on the date shown. Translations are machine-assisted and "
               "unchecked unless a translator is named. `Reading` is a plain description, not a coded value.",
               ""]
        for vid in v["variables"]:
            vr = [r for r in jr if r["var_id"] == vid]
            best = min((GRADE_RANK.get(r["evidence_grade"], 9) for r in vr), default=None)
            cover.append({"jurisdiction": j, "var_id": vid, "variable": names[vid], "n_rows": len(vr),
                          "best_grade": next((g for g, k in GRADE_RANK.items() if k == best), "none")})
            out += [f"## {vid} {names[vid]}", ""]
            if not vr:
                out += ["_No verified text yet. See `codebook/coding_leads.csv` for unverified leads._", ""]
            for r in vr:
                out += [f"**{r['citation']}**, {r['pinpoint']} (`{r['source_id']}`, {r['evidence_grade']}, "
                        f"read {r['accessed']})", "",
                        f"> {r['quote_original']}", "",
                        f"English ({r['translator']}): {r['quote_en']}", "",
                        f"Reading: {r['proposed_reading']}", ""]
                if r["notes"]:
                    out += [f"Note: {r['notes']}", ""]
                out += [f"Source: <{r['url']}>", ""]
        other = [r for r in jr if r["var_id"] not in v["variables"]]
        if other:
            out += ["## Context rows (treaty status and treaty-body text; not a matrix variable)", ""]
            for r in other:
                out += [f"**{r['citation']}**, {r['pinpoint']} (`{r['source_id']}`, read {r['accessed']})", "",
                        f"> {r['quote_original']}", "", f"Reading: {r['proposed_reading']}", "",
                        f"Source: <{r['url']}>", ""]
        (edir / f"{j}.md").write_text("\n".join(out), encoding="utf-8")
    utils.write_csv(utils.path("tables") / "evidence_coverage.csv", cover)
    filled = sum(1 for c in cover if c["n_rows"])
    print(f"{len(rows)} verified rows; {filled}/{len(cover)} cells have verified text; "
          f"{added} sources added to the register")
    for j in v["jurisdictions"]:
        miss = [c["var_id"] for c in cover if c["jurisdiction"] == j and not c["n_rows"]]
        print(f"  {j}: missing {', '.join(miss) if miss else 'none'}")


if __name__ == "__main__":
    main()
