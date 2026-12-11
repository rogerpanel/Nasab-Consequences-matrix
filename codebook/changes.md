# Codebook change log

| Date | Version | Change | Reason | Cells re-coded |
|---|---|---|---|---|
| 2026-12-07 | 0.1 | Initial codebook | — | — |
| 2026-12-07 | 0.2 (draft) | Reference child narrowed to knowing *zina* with a citizen father; sub-national rules fixed (MY Federal Territories, ID national law with Aceh noted, PK federal/Punjab) | Deep-research review: Iran treats mistake and good-faith void marriage as legitimate; coders must not choose the sub-unit | none (no coding yet) |
| 2026-12-07 | 0.2 (draft) | V09: new value `offence_with_registration_firewall`, scored 2 | The 0-3 scale skipped level 2 for V09 | none |
| 2026-12-07 | 0.2 (draft) | V10: scoring note that *kafala* can reach 3 on substance | CRC art. 20(3) lists kafala; art. 21 binds only states permitting adoption | none |
| 2026-12-07 | 0.2 (draft) | Reservations recorded in `notes` (`RESERVATION:`), not scored | Score = alignment with the standard, not breach | none |
| 2026-12-07 | 0.2 (draft) | Scores never summed: `05_analysis.py` now writes `crc_score_distribution.csv` instead of a total out of 30 | Ordinal judgments on different variables cannot be added | none |
| 2026-12-07 | 0.2 (draft) | Reliability reported per variable with percentage agreement; second coder no longer described as a classmate | Reviewer objections on pooled alpha and local-law competence | none |
| 2026-12-08 | 0.3 | New value `not_determined` for every scored variable; such cells carry no score and give "n.d." in the typology. `unclear` may be left unscored | Malaysia's and Pakistan's statutes and case law, and some Iranian texts, could not be read; a guess would break the rule that a cell is coded only from a text read | 20 cells shown as not scored |
| 2026-12-08 | 0.3 | Coding design changed from two independent coders with reliability statistics to one documented coding (`A1`): AI-assisted first coding, checked by the authors against the quoted texts. Blank C1/C2 sheets kept for re-coding | No second coder was available; an invented agreement statistic would be false | all 84 rows of `matrix_final.csv` |
| 2026-12-08 | 0.3 | Reference date set to 8 December 2026: each rule coded in the latest version of its text read by then | The texts read are dated; a future reference date could not be verified | none |
| 2026-12-08 | 0.3 | T5 coded by hand in `config/variables.yaml`; T7 gives n.d. where V07 is `unclear` | T5 rests on provisions outside the reference case; Iran's V07 is not settled by the texts | typology table |
