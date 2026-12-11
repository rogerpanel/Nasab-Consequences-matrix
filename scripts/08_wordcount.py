"""Word count against the IJLPF guideline (10,000 words including footnotes; abstract <= 220).

Draft in Markdown with '## Abstract' and Pandoc footnotes ([^1] in text, '[^1]: ...' definitions).
Usage: python scripts/08_wordcount.py manuscript/draft.md
"""
from __future__ import annotations

import re
import sys

import utils


def words(s: str) -> int:
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"\[\^[^\]]+\]", " ", s)
    s = re.sub(r"[#*_`>|\[\]()]", " ", s)
    return len(re.findall(r"\S+", s))


def main() -> None:
    lim = utils.cfg()["word_limits"]
    text = open(sys.argv[1], encoding="utf-8").read()
    notes = "\n".join(re.findall(r"^\[\^[^\]]+\]:.*(?:\n(?:    |\t).*)*", text, flags=re.M))
    body = re.sub(r"^\[\^[^\]]+\]:.*(?:\n(?:    |\t).*)*", "", text, flags=re.M)
    secs = re.split(r"^##\s+", body, flags=re.M)
    counts = {}
    for sec in secs[1:]:
        title, _, b = sec.partition("\n")
        counts[title.strip()] = words(b)
    abstract = next((v for k, v in counts.items() if k.lower().startswith("abstract")), 0)
    fn = words(notes)
    for k, v in counts.items():
        print(f"{v:6d}  {k}")
    n_notes = len(re.findall(r"^\[\^", notes, flags=re.M))
    print(f"{fn:6d}  footnotes ({n_notes} notes)")
    total = sum(counts.values()) + fn
    print(f"{'-'*34}\n{total:6d}  TOTAL incl. footnotes (guideline {lim['total_including_footnotes']:,})")
    if abstract > lim["abstract"]:
        print(f"Abstract is {abstract} words: over {lim['abstract']}.")
    if total > lim["total_including_footnotes"]:
        print(f"Over the guideline by {total - lim['total_including_footnotes']} words.")


if __name__ == "__main__":
    main()
