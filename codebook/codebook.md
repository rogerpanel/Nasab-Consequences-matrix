# Codebook: filiation of children born out of wedlock, seven jurisdictions

Version 0.3 (8 December 2026). Every change since 0.1 is logged in `codebook/changes.md`.

## Unit of analysis
One **jurisdiction × variable** cell, describing each rule **in the latest version of its text that was read by the reference date**
(`config/config.yaml: reference_date`, 8 December 2026). The version read is recorded for every source;
where only the wording originally enacted or an earlier consolidation was read, the cell says so. Pending
reforms (e.g. Morocco) are coded in V12 only, never in V1–V10.

Jurisdictions: IR Iran, MA Morocco, TN Tunisia, DZ Algeria, ID Indonesia, MY Malaysia, PK Pakistan.
Where the law differs for Muslims and non-Muslims (MY, ID, PK), code the rule **for Muslims** and note
the other in `notes`. In Malaysia, code **Federal Territories** law and note state variations (Johor
was the 2020 case).

The reference child: born to an unmarried mother who is a citizen and Muslim; conception outside
any marriage, **with both parents aware that they were not married** (in Iranian terms, knowing
*zina*; a child conceived by mistake or in a void marriage contracted in good faith is treated as
legitimate under Civil Code arts. 1165-1166 and is NOT the reference child); the biological father is
known, alive and a citizen. Variations (rape, *shubha*, engagement, unregistered religious marriage,
foreign father or mother) go in `notes` and are never coded in `value`.

Sub-national rules, fixed in advance so that coders do not choose: Malaysia = Federal Territories
statutes (note Johor where the 2020 Federal Court case arose); Indonesia = national law for Muslims
(note Aceh's separate *qanun jinayat* in V09 `notes`); Pakistan = federal law and the Punjab/Lahore
High Court line (note other provinces).

Reservations are recorded, not scored: `notes` for V01-V10 of a state with a CRC reservation in
force that touches the variable (Iran: general reservation; Malaysia: arts. 2 and 7) must begin
`RESERVATION:` and name it. The score still measures alignment with the CRC standard; it is not a
finding of breach.

## Fields in every row of `data/coding/matrix_<coder>.csv`

| Field | Content |
|---|---|
| `jurisdiction` | Two-letter code above |
| `var_id` | V01–V12 |
| `value` | One allowed value from the variable's list below |
| `crc_score` | 0–3 CRC-alignment score (rules below); blank for V11 and V12 |
| `summary` | One or two sentences in English stating the rule |
| `source_ids` | One or more `source_id`s from `codebook/source_register.csv`, separated by `;` |
| `pinpoint` | Article, section or paragraph number in the source |
| `quote_original` | The operative words in the original language (short) |
| `quote_en` | English translation; mark `[own translation]` or name the translator |
| `confidence` | high (primary text read) / medium (official translation or consolidation) / low (secondary only) |
| `coder` | Initials |
| `date_coded` | YYYY-MM-DD |
| `notes` | Variations, doubts, conflicting sources |

## CRC-alignment score (`crc_score`), applied to V01–V10

Benchmarks: CRC art. 2 (no discrimination on the ground of birth status), art. 3 (best interests),
art. 7 (registration, name, nationality, to know and be cared for by parents), art. 8 (identity
including family relations), art. 27(4) (maintenance from parents), art. 20 (alternative care).

| Score | Meaning |
|---|---|
| 3 | Child in the same position as a marital child on this variable |
| 2 | Child protected through a different route that delivers most of the substance (e.g. maintenance owed without *nasab*) |
| 1 | Partial or discretionary protection (e.g. only on court order with heavy proof burdens; only some consequences) |
| 0 | No protection, or the law imposes a detriment because of birth status |

Draft anchors per variable, with the authority each level rests on, are in
`docs/05_crc_benchmark_anchors.md`. They stay DRAFT until every pin-cite there is marked verified;
freeze them with the codebook at v1.0. Two choices must be stated openly in the article: inheritance
(V06) is scored under art. 2 as applied by the Committee and HRC General Comment 17, because the CRC
contains no inheritance right; and level 2 ("different route, same substance") reflects the
Committee's focus on effects, which is the authors' reading. **Scores are ordinal and are never
summed or averaged across variables**; report the per-variable profile.

## Variables

### V01 Maternal filiation
Does the child have full legal filiation to the mother, with all its effects?
Values: `full` / `full_with_conditions` / `limited` / `none` / `contested` (law or courts disagree).
Coding note: Iranian law on maternal filiation of a child of *zina* is contested in the literature
(see deck); code `contested` if courts and doctrine diverge and cite both.

### V02 Paternal acknowledgment (*iqrar*)
Can the biological father acknowledge the child so that *nasab* is created?
Values: `yes_creates_nasab` / `yes_if_zina_not_stated` (classical rule: acknowledgment valid unless the
child is known to be of *zina*) / `yes_limited_effects` / `no`.

### V03 DNA / scientific evidence
Is scientific evidence admissible to attach the child to the biological father, and with what effect?
Values: `admissible_creates_nasab` / `admissible_limited_effects` (e.g. maintenance, name, civil
relationship) / `admissible_only_to_deny` (only within marriage, to contest) / `not_admissible` /
`unclear`.

### V04 Paternal maintenance duty
Must the biological father maintain the child?
Values: `yes_statute` / `yes_case_law` / `discretionary` (e.g. *ta'zir* order, compensation in tort) /
`no`.

### V05 Name
What name can the child carry?
Values: `father_surname` / `mother_surname` / `neutral_assigned` (administratively chosen name) /
`stigmatising_marker` (a marker that reveals status, e.g. "bin Abdullah") / `no_rule`.

### V06 Inheritance
Values: `from_both` / `from_mother_only` / `from_mother_plus_bequest` (e.g. obligatory bequest to the
father's estate) / `none`.

### V07 Nationality transmission
Can the child acquire nationality through the mother (citizen mother, child born in the country)?
Values: `via_mother_equal` / `via_mother_conditional` / `via_father_only` / `birthplace_only` (foundling or
*jus soli* fallback) / `unclear`.
Note the separate question of a citizen father and foreign mother (e.g. Malaysia) in `notes`.

### V08 Registration route
How is the birth registered and what does the certificate show?
Values: `standard_no_marker` / `standard_with_marker` (certificate reveals status) /
`court_order_required` / `administrative_special_procedure` / `no_route`.

### V09 Criminal exposure of the mother
Can registration or the birth expose the mother to prosecution for sex outside marriage?
Values: `hadd_or_criminal_offence_active` / `criminal_offence_complaint_only` /
`offence_with_registration_firewall` (an offence exists, but a rule bars the use of the birth, the
registration or a paternity claim as evidence or as a trigger for prosecution) /
`no_offence_for_unmarried_adults` / `unclear`.
`crc_score` here = 0 if prosecution is possible on state initiative; 1 if complaint-based; 2 if an
offence exists but a firewall protects registration; 3 if none. A firewall must be a legal rule with
a pinpoint, not an observed practice of non-prosecution (put practice in `notes`).

### V10 *Kafala* or adoption
What alternative family care exists for a child not kept by the mother?
Values: `full_adoption` / `kafala_with_name_change` / `kafala_only` / `institutional_only`.
Scoring note: CRC art. 20(3) lists *kafala* as a form of alternative care and art. 21 binds only
states that permit adoption, so adoption is not the only route to a 3. Score the substance the child
receives (family care, name, maintenance, a secure legal tie), not the label.

### V11 Leading case (text field, not scored)
`value` = court, date, number/citation of the most important judgment. `summary` = holding in one
sentence. If none, write `none_identified` and list the search done in `notes`.

### V12 Latest reform (text field, not scored)
`value` = instrument and date (enacted, or `pending:` + status). `summary` = what changed for the
child. Record the date you checked status in `notes`.

## Technique typology (derived in `scripts/05_analysis.py`, checked by hand)
A jurisdiction uses a technique when the listed condition holds. One jurisdiction can use several.

| Code | Technique | Rule |
|---|---|---|
| T1 | Maternal-line full attachment | V01 = full |
| T2 | Duties without *nasab* | V04 in {yes_statute, yes_case_law} and V02 ≠ yes_creates_nasab for *zina* children |
| T3 | Evidentiary opening | V03 in {admissible_creates_nasab, admissible_limited_effects} |
| T4 | Name-only device | V05 in {father_surname, neutral_assigned} while V06 ≠ from_both |
| T5 | Presumption stretching | Rule in `notes` uses *shubha*, engagement or short-gestation devices (coded by hand) |
| T6 | Registration decoupling | V08 = standard_no_marker or administrative_special_procedure and V09 ≠ hadd_or_criminal_offence_active |
| T7 | Maternal nationality | V07 = via_mother_equal |

## Coding procedure and reliability (v0.3)
A cell is coded only where a text bearing on the reference child has been read. Where the texts read
do not settle the cell, `value` is `not_determined` and `crc_score` is left empty; `unclear` may also be
left without a score where the texts point both ways. In the typology such cells give "n.d.".

The matrix in `data/coding/matrix_final.csv` is a **single documented coding** (coder code `A1`): a first
coding prepared from the quoted texts with an AI tool, which the authors check cell by cell against the
quotation and pinpoint in `docs/evidence/` and for which they take responsibility. It has not been
repeated by an independent second coder, and **no inter-coder statistic is reported**.

The blank sheets `data/coding/matrix_C1.csv` and `matrix_C2.csv` are kept so that the matrix can be coded
again, by the authors or by any reader. If two independent codings are made, `scripts/03_reliability.py`
gives percentage agreement and Krippendorff's alpha per variable (nominal on `value`, ordinal on
`crc_score`), and `scripts/04_reconcile.py` builds a reconciled matrix from the disagreement log.
T5 is coded by hand in `config/variables.yaml` (`typology_T5`) from the provisions on mistake,
engagement, void marriage and marriage during pregnancy.
