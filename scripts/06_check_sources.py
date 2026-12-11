"""Check that every URL in codebook/source_register.csv responds, and log the result with the date.
Optionally download open documents listed with --download IDS (comma-separated source_ids) into data/raw/.

Usage: python scripts/06_check_sources.py
       python scripts/06_check_sources.py --download TN-L98-75,SEC-RAHBARI2022
Some official portals block scripts or non-local IPs: those show as errors; open them by hand.
Never use this to scrape subscription databases (Springer, CLJ/MLJ, Westlaw, Lexis).
"""
from __future__ import annotations

import re
import sys
import time

import requests

import utils


def main() -> None:
    reg_path = utils.ROOT / "codebook" / "source_register.csv"
    reg = utils.read_csv(reg_path)
    utils.load_env()
    mail = __import__("os").environ.get("CONTACT_EMAIL", "")
    s = requests.Session()
    s.headers["User-Agent"] = f"variant2-source-check ({mail})" if mail else "variant2-source-check"
    want = set()
    if "--download" in sys.argv:
        want = set(sys.argv[sys.argv.index("--download") + 1].split(","))
    log = []
    for r in reg:
        url = r["url"].strip()
        if not url:
            log.append({"source_id": r["source_id"], "url": "", "http": "", "checked": utils.today(), "note": "no URL"})
            continue
        try:
            resp = s.get(url, timeout=30, allow_redirects=True, stream=r["source_id"] in want)
            code = resp.status_code
            note = resp.url if resp.url != url else ""
            if r["source_id"] in want and code == 200:
                ext = ".pdf" if "pdf" in resp.headers.get("content-type", "") else ".html"
                sub = "cases" if r["type"] == "case" else "statutes" if r["type"] in {"statute", "regulation", "constitution"} else "secondary"
                out = utils.path("raw") / sub / (re.sub(r"[^A-Za-z0-9_-]", "_", r["source_id"]) + ext)
                out.write_bytes(resp.content)
                note = f"saved {out.relative_to(utils.ROOT)}"
        except requests.RequestException as e:
            code, note = "error", type(e).__name__
        log.append({"source_id": r["source_id"], "url": url, "http": code, "checked": utils.today(), "note": note})
        time.sleep(1.0)
    utils.write_csv(utils.path("tables") / "source_check.csv", log)
    bad = [x for x in log if x["http"] not in (200, "")]
    print(f"checked {len(log)} sources; {len(bad)} need a manual look -> outputs/tables/source_check.csv")


if __name__ == "__main__":
    main()
