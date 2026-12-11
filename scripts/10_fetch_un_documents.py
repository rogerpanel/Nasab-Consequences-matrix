"""Download UN treaty-body documents by symbol and pull the paragraphs relevant to the study.

For each symbol the script opens the public OHCHR treaty-body database page, follows the English PDF
link the page itself offers, saves the PDF and its text to data/raw/secondary/, and writes every
numbered paragraph that matches a keyword to data/processed/verified/UN_keyword_paragraphs.csv.

The CSV is a finding aid: paragraph numbers are read from the PDF text layer by pattern and must be
checked against the PDF before a pin-cite is printed.

Usage: python scripts/10_fetch_un_documents.py [SYMBOL ...]     (no arguments = the default list)
Needs: pdftotext (poppler-utils) or pypdf.
"""
from __future__ import annotations

import datetime as dt
import html
import re
import subprocess
import sys
import time

import requests

import utils

DEFAULT = ["CRC/C/IRN/CO/3-4", "CRC/C/MAR/CO/3-4", "CRC/C/TUN/CO/4-6", "CRC/C/TUN/CO/3",
           "CRC/C/DZA/CO/3-4", "CRC/C/IDN/CO/5-6", "CRC/C/IDN/CO/3-4", "CRC/C/MYS/CO/1",
           "CRC/C/PAK/CO/5", "CRC/C/GC/7/Rev.1", "CRC/C/GC/14", "E/C.12/GC/20"]
KEYWORDS = re.compile(
    r"wedlock|unmarried|illegitim|single mother|unwed|birth registration|birth certificate|"
    r"paternity|\bDNA\b|filiation|kafala|kafalah|nationality|stateless|inherit|born out of|"
    r"marital status|\bbirth\b[^.]{0,40}status|reservation|extramarital|adultery|zina|"
    r"right to a name|family name|surname|abandon", re.I)
PAGE = "https://tbinternet.ohchr.org/_layouts/15/treatybodyexternal/Download.aspx?symbolno={s}&Lang=en"
UA = {"User-Agent": "research-fetch/0.1 (academic legal research; polite, low volume)"}


def pdf_text(path) -> str:
    try:
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True,
                              text=True, check=True).stdout
    except (FileNotFoundError, subprocess.CalledProcessError):
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(str(path)).pages)


def paragraphs(text: str) -> list[tuple[str, str]]:
    """Split on lines that start with a paragraph number ('12.' ) and return (number, text)."""
    out, num, buf = [], None, []
    for line in text.splitlines():
        m = re.match(r"^\s{0,12}(\d{1,3})\.\s+(\S.*)$", line)
        if m and (num is None or 0 < int(m.group(1)) - int(num) <= 3):
            if num is not None:
                out.append((num, " ".join(buf)))
            num, buf = m.group(1), [m.group(2).strip()]
        elif num is not None and line.strip():
            buf.append(line.strip())
    if num is not None:
        out.append((num, " ".join(buf)))
    return [(n, re.sub(r"\s+", " ", t)) for n, t in out]


def main() -> None:
    symbols = sys.argv[1:] or DEFAULT
    raw = utils.ROOT / "data" / "raw" / "secondary"
    raw.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    rows = []
    for s in symbols:
        url = PAGE.format(s=s)
        stem = "UN_" + s.replace("/", "-")
        pdf = raw / f"{stem}.pdf"
        try:
            if not pdf.exists():
                page = requests.get(url, headers=UA, timeout=60).text
                m = next((re.search(r'href="([^"]+)"', tag) for tag in re.findall(r"<a\b[^>]*>", page)
                          if "English&#32;pdf" in tag or "English pdf" in tag), None)
                if not m:
                    print(f"{s}: no English PDF link on the database page"); continue
                time.sleep(1.5)
                r = requests.get(html.unescape(m.group(1)), headers=UA, timeout=120)
                if r.status_code != 200 or not r.content.startswith(b"%PDF"):
                    print(f"{s}: download refused or not a PDF (HTTP {r.status_code})"); continue
                pdf.write_bytes(r.content)
                time.sleep(1.5)
            text = pdf_text(pdf)
            (raw / f"{stem}.txt").write_text(text, encoding="utf-8")
            paras = paragraphs(text)
            hits = [(n, t) for n, t in paras if KEYWORDS.search(t)]
            for n, t in hits:
                rows.append({"symbol": s, "para": n, "text": t, "url": url, "accessed": today,
                             "file": pdf.name})
            print(f"{s}: {len(paras)} numbered paragraphs, {len(hits)} keyword hits")
        except requests.RequestException as e:
            print(f"{s}: {type(e).__name__}: {e}")
    if rows:
        out = utils.ROOT / "data" / "processed" / "verified" / "UN_keyword_paragraphs.csv"
        old = [r for r in utils.read_csv(out)] if out.exists() else []
        done = {r["symbol"] for r in rows}
        utils.write_csv(out, [r for r in old if r["symbol"] not in done] + rows,
                        ["symbol", "para", "text", "url", "accessed", "file"])
        print(f"-> {out}")


if __name__ == "__main__":
    main()
