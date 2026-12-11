"""Check every DOI in a .bib file against Crossref and flag title mismatches.

Usage: python scripts/07_verify_references.py manuscript/references_seed.bib
Output: outputs/tables/reference_check.csv (status: ok | title_mismatch | doi_not_found | no_doi)
Entries without a DOI (statutes, cases, UN documents, books without DOI) must be checked by hand.
"""
from __future__ import annotations

import difflib
import os
import re
import sys
import time
import unicodedata

import requests

import utils


def norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", t).split())


def parse_bib(text: str) -> list[dict]:
    out = []
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, flags=re.S):
        fields = {k.lower(): re.sub(r"[{}]", "", v).strip()
                  for k, v in re.findall(r"(\w+)\s*=\s*\{(.*?)\}\s*,?\s*\n", m.group(3) + "\n", flags=re.S)}
        fields["key"], fields["type"] = m.group(2).strip(), m.group(1)
        out.append(fields)
    return out


def main() -> None:
    utils.load_env()
    bib = parse_bib(open(sys.argv[1], encoding="utf-8").read())
    mail = os.environ.get("CONTACT_EMAIL", "")
    s = requests.Session()
    s.headers["User-Agent"] = f"variant2-reference-check (mailto:{mail})" if mail else "variant2-reference-check"
    rows = []
    for e in bib:
        doi = (e.get("doi") or "").lower().replace("https://doi.org/", "").strip()
        if not doi:
            rows.append({"key": e["key"], "status": "no_doi", "bib_title": e.get("title", ""), "crossref_title": "", "similarity": ""})
            continue
        r = None
        for attempt in range(5):   # Crossref rate-limits bursts: pace requests and retry on 429/5xx
            time.sleep(1.0 + 3 * attempt)
            try:
                r = s.get(f"https://api.crossref.org/works/{doi}", timeout=30)
            except requests.RequestException:
                r = None
                continue
            if r.status_code not in (429, 500, 502, 503, 504):
                break
        if r is None or r.status_code != 200:
            status = "doi_not_found" if r is not None and r.status_code == 404 else "http_error_retry_later"
            rows.append({"key": e["key"], "status": status, "bib_title": e.get("title", ""), "crossref_title": "", "similarity": ""})
            continue
        ct = (r.json()["message"].get("title") or [""])[0]
        sim = difflib.SequenceMatcher(None, norm(ct), norm(e.get("title", ""))).ratio()
        rows.append({"key": e["key"], "status": "ok" if sim >= 0.85 else "title_mismatch",
                     "bib_title": e.get("title", ""), "crossref_title": ct, "similarity": round(sim, 2)})
    utils.write_csv(utils.path("tables") / "reference_check.csv", rows)
    for r in rows:
        if r["status"] != "ok":
            print(f"{r['status']:15} {r['key']}: {r['bib_title'][:70]}")
    print(f"checked {len(rows)} entries -> outputs/tables/reference_check.csv")


if __name__ == "__main__":
    main()
