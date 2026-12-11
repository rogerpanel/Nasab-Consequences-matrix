# Verified extracts (one CSV per source family)

Each CSV holds operative legal text that was READ ON THE SOURCE PAGE OR DOCUMENT on the access date.
Columns:
jurisdiction,var_id,source_id,citation,pinpoint,quote_original,quote_en,translator,url,accessed,evidence_grade,proposed_reading,notes

- evidence_grade: `primary_official` (official gazette / government portal / UN server),
  `primary_unofficial` (faithful reproduction on a non-official site, e.g. Wikisource, jurisitetunisie),
  `secondary` (scholarship), `press`. Anything not opened does not belong in these files.
- quote_original: verbatim, original script. quote_en: English; translator = `machine-assisted (Claude), unchecked`
  unless a published translation is quoted (then name it).
- proposed_reading: a plain-language description of the rule. It is NOT a coded value. Coders decide values.
