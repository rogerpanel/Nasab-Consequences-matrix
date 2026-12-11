"""Create blank coding sheets (84 rows each) for every coder, plus an Excel copy with drop-downs.

Usage: python scripts/01_make_templates.py            # writes data/coding/matrix_C1.csv, matrix_C2.csv
       python scripts/01_make_templates.py --force    # overwrite existing sheets (careful)
"""
from __future__ import annotations

import sys

import utils


def main() -> None:
    force = "--force" in sys.argv
    v = utils.variables()
    out = utils.path("coding")
    for coder in utils.cfg()["coders"]:
        p = out / f"matrix_{coder}.csv"
        if p.exists() and not force:
            print(f"exists, skipped: {p} (use --force to overwrite)")
            continue
        rows = [{**{k: "" for k in utils.FIELDS}, "jurisdiction": j, "var_id": vid, "coder": coder}
                for j in v["jurisdictions"] for vid in v["variables"]]
        utils.write_csv(p, rows, utils.FIELDS)
        print(f"wrote {len(rows)} rows -> {p}")
        try:
            write_xlsx(rows, v, p.with_suffix(".xlsx"))
        except ImportError:
            print("openpyxl not installed: no .xlsx copy")


def write_xlsx(rows, v, p):
    from openpyxl import Workbook
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = Workbook(); ws = wb.active; ws.title = "matrix"
    ws.append(utils.FIELDS)
    for r in rows:
        ws.append([r[k] for k in utils.FIELDS])
    lists = wb.create_sheet("lists")
    for i, (vid, spec) in enumerate(v["variables"].items(), start=1):
        lists.cell(1, i, vid)
        vals = spec["values"] if isinstance(spec["values"], list) else []
        for k, val in enumerate(vals, start=2):
            lists.cell(k, i, str(val))
    conf = DataValidation(type="list", formula1='"high,medium,low"', allow_blank=True)
    score = DataValidation(type="list", formula1='"0,1,2,3"', allow_blank=True)
    ws.add_data_validation(conf); ws.add_data_validation(score)
    conf.add(f"J2:J{len(rows)+1}"); score.add(f"D2:D{len(rows)+1}")
    ws.freeze_panes = "C2"
    wb.save(p)
    print(f"wrote {p} (allowed values per variable on sheet 'lists'; save back as CSV before scripts 02-05)")


if __name__ == "__main__":
    main()
