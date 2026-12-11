# Consequences without status: coding matrix and replication files

Anonymised for peer review. This repository holds everything needed to check the article's coding of how
seven jurisdictions (Iran, Morocco, Tunisia, Algeria, Indonesia, Malaysia, Pakistan) treat a child born
outside marriage, and its scoring of each rule against articles 2, 3, 7 and 8 of the Convention on the
Rights of the Child.

## Status of this snapshot (2026-12-08)

The final matrix is included: 50 of 70 cells are scored.

- Evidence pack: 427 quoted passages; 72 of 84 matrix cells have at least one quoted text read
  on the source (Iran 12/12, Morocco 12/12, Tunisia 11/12, Algeria 10/12, Indonesia 12/12, Malaysia 4/12, Pakistan 11/12). The grade of each text (official, unofficial, secondary) is on every row.
- Source register: 119 sources, each with the date it was read.

## How to check a cell in five minutes

1. Open `data/coding/matrix_final.csv` and pick a row: jurisdiction + variable.
2. Read the rule for that variable in `codebook/codebook.md` and the meaning of scores 0-3 in
   `docs/05_crc_benchmark_anchors.md`.
3. Open `docs/evidence/<XX>.md` (XX = IR, MA, TN, DZ, ID, MY, PK) at that variable. It gives the legal
   text in the original language, the pinpoint, a working translation, the URL and the date read.
4. Follow the URL, or look the `source_id` up in `codebook/source_register.csv`.
5. If you disagree with the value or score, the blank sheets `data/coding/matrix_C1.csv` and
   `matrix_C2.csv` let you record your own coding; `scripts/03_reliability.py` compares two sheets.

## What is where

| Path | Content |
|---|---|
| `codebook/codebook.md` | The instrument: reference child, 12 variables, closed value lists, coding rules |
| `codebook/changes.md` | Every change to the codebook, with date and reason |
| `config/variables.yaml`, `config/config.yaml` | Machine-readable codebook; reference date; reliability thresholds |
| `docs/05_crc_benchmark_anchors.md` | The benchmark: what each score means for each variable, and the Committee paragraph behind it |
| `docs/06_crc_committee_passages.md` | The Committee paragraphs, verbatim |
| `codebook/source_register.csv` | All sources: level in the hierarchy, citation, URL, language, date read |
| `codebook/evidence_pack.csv`, `docs/evidence/` | Quoted legal text per jurisdiction and variable (same content, table and readable form) |
| `data/processed/verified/` | The extracts the evidence pack is built from, including UN treaty status and concluding observations |
| `data/coding/` | The coded matrix (`matrix_final.csv`) and two blank coding sheets for re-coding |
| `docs/04_literature_search.md` | The Crossref and OpenAlex search behind the article's statement of what is new |
| `outputs/tables/`, `outputs/figures/` | Score table, score distribution, typology table, evidence coverage, figure |
| `scripts/` | Code that validates the sheet, analyses it and checks sources; reliability and reconciliation scripts for a second coding |

## Reproducing the numbers

Python 3.10 or later.

```bash
pip install -r requirements.txt
```

```bash
python scripts/02_validate.py data/coding/matrix_final.csv
```

```bash
python scripts/05_analysis.py
```

`02` checks every row against the closed value lists. `05` writes the tables and the score figure.
`03` and `04` are not part of the published result: they compare and reconcile two coding sheets if the
matrix is coded again (per cent agreement and Krippendorff's alpha per variable). `09` rebuilds the evidence pack from `data/processed/verified/`.
`06`, `07` and `10` contact public servers (source links, Crossref, the OHCHR treaty-body database);
`06` and `07` read a contact address for polite API use from `.env` (see `.env.example`).

## Design choices a reviewer may want to test

- **One reference child.** Mother unmarried, citizen and Muslim; conception outside any marriage, known
  to both parents; father known, alive and a citizen. Children conceived by mistake or in a marriage
  later found void are a different case in several systems and are recorded only in notes.
- **Latest version read.** Each rule is coded in the most recent version of its text read by the date in
  `config/config.yaml`; where only an earlier or unofficial text was read, the row says so. Pending
  reforms are recorded in V12 and do not change any coded value.
- **Not determined.** A cell is coded only from a text that was read. 20 of 70 scored cells are
  `not_determined` or unscored, most of them for Malaysia and Pakistan.
- **Scores are ordinal and are never summed.** A score is the distance between a rule and the standard
  the Committee has stated. It is not a finding of breach; reservations are recorded beside the score.
- **One documented coding, AI-assisted.** The first coding of each cell (coder code `A1`) was prepared
  from the quoted texts with an AI tool and then checked by the authors against the quotation and
  pinpoint; the authors decided every value and score. The coding has not been repeated by an
  independent second coder and no inter-coder statistic is reported. The AI tool was also used to
  retrieve public texts, extract and translate passages (marked `machine-assisted` in the `translator`
  column) and prepare the sheets and code.
- **Source grades.** `primary_official` (gazette or government portal), `primary_unofficial`
  (consolidation by a third party), `secondary`, `press`. A cell resting only on the last is low confidence.

## Known limits

The study codes law in the books, not practice. Malaysia is scored on one variable and Pakistan on
three. Iran's leading decision is known only through the State's description of it. Some texts could be read only in unofficial
consolidations or in the wording originally enacted; the `notes` column says so for each. Downloaded
source files are not redistributed here: `data/raw/README.md` explains how to obtain them, and every
quoted passage carries its URL.

## Licence

Code: MIT (`LICENSE`). Codebook, benchmark, matrix and documentation: CC BY 4.0. Quoted statutes,
judgments and United Nations documents remain the works of their issuing bodies.
