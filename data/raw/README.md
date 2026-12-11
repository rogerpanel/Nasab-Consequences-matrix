# Source files

Downloaded statutes, judgments and UN documents are not redistributed. To obtain them:

- United Nations documents: `python scripts/10_fetch_un_documents.py` downloads them by symbol from the
  OHCHR treaty-body database into `data/raw/secondary/`.
- Statutes and judgments: each row of `codebook/source_register.csv` gives the citation and URL; save the
  file under `data/raw/statutes/` or `data/raw/cases/`. Some official portals refuse scripted access and
  must be opened in a browser.
