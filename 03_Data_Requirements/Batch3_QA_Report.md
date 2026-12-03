# Batch 3 Quality Assurance & Traceability Report — Enterprise Data Source Inventory & Field-Level Data Requirements (Post-Remediation)

- **Target Directory:** [03_Data_Requirements](file:///D:/AureoleBI/03_Data_Requirements)
- **Authoritative Baselines Referenced:** [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0`), [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx), [Database_ERD.mmd](file:///D:/AureoleBI/03_Database_Architecture/ERD/Database_ERD.mmd), [05_Comprehensive_Business_Requirements_Catalogue.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/05_Comprehensive_Business_Requirements_Catalogue.xlsx), [data-inventory.md](file:///D:/AureoleBI/docs/stage2/data-inventory.md), [Updated_Data_Readiness_Report.md](file:///D:/AureoleBI/docs/stage2/Updated_Data_Readiness_Report.md), [Stage_3B_Ingestion_Workflow.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Ingestion_Workflow.md), and Stage 3B Specifications (`PM01`, `PM04`, `PM05`, `PM06`)
- **Date / Revision:** `2026-12-03` (Post-remediation of `M-01`–`M-06` per [Batch3_Independent_Audit_Report.md](file:///D:/AureoleBI/03_Data_Requirements/Batch3_Independent_Audit_Report.md) & [Batch3_Correction_Report.md](file:///D:/AureoleBI/03_Data_Requirements/Batch3_Correction_Report.md))
- **Governance Status Preserved:** `MC-01`–`MC-06` = **`PENDING MANAGEMENT RESPONSE`** | **Stage 3B = `BLOCKED`** | `0` Company Files Received | `0` Approved Requirements | Track 2 ([AureoleBI_Project_Handover](file:///D:/AureoleBI/AureoleBI_Project_Handover)) Strictly Excluded | **`0` Git Commits / Pushes** | Batch 4 = **`NOT STARTED`**

---

## 1. Deliverables Created & Verified

| # | Deliverable Path | Size / Structure | Excel 16.0 COM + Repeatable QA Suite |
|---|---|---|---|
| **1** | [06_Enterprise_Data_Source_Inventory.xlsx](file:///D:/AureoleBI/03_Data_Requirements/06_Enterprise_Data_Source_Inventory.xlsx) | `101,742` bytes; `9` worksheets; `30` unique sources (`SRC-01`–`SRC-30`); `195` source-to-req mappings (`SMAP-001`–`122, 124, 126`–`130` preserved + `SMAP-131`–`197` appended; `SMAP-123/125` retired) | **PASS** (`1,036` formulas, `0` errors, `0` uncached, `0` clips) |
| **2** | [07_Field_Level_Data_Requirements.xlsx](file:///D:/AureoleBI/03_Data_Requirements/07_Field_Level_Data_Requirements.xlsx) | `126,116` bytes; `11` worksheets; `174` unique field reqs (`FLD-001`–`FLD-174`); `48` unmixed `VR-*` rules across `9` pure categories | **PASS** (`1,509` formulas, `0` errors, `0` uncached, `0` clips) |
| **3** | [validate_batch3_remediation.py](file:///D:/AureoleBI/scripts/qa/validate_batch3_remediation.py) | Repeatable read-only CLI QA suite enforcing all structural, SQL parity, ID preservation, evidence, OOXML, and baseline hash checks (`91` assertions) | **PASS** (`91/91` checks passed, exit code `0`) |
| **4** | [Batch3_QA_Report.md](file:///D:/AureoleBI/03_Data_Requirements/Batch3_QA_Report.md) | Updated post-remediation QA summary aligned 100% with verified Excel/Python telemetry *(this report)* | **COMPLETE** |
| **5** | [Batch3_Correction_Report.md](file:///D:/AureoleBI/03_Data_Requirements/Batch3_Correction_Report.md) | Complete 16-section remediation log documenting `M-01`–`M-06` fixes, SHA-256 hashes, ID preservation, and regression checks | **COMPLETE** |

---

## 2. Worksheet Inventory (`20` Worksheets Total Across Both Workbooks)

### Deliverable `06` — Enterprise Data Source Inventory (`9` Worksheets)
1. `Inventory_Summary` — Formula-driven dashboard (`5` vertically stacked single-dimension summary tables including Sec 5 Relationship Evidence Breakdown; freeze `A6`).
2. `Source_Inventory` — All `30` catalogued sources (`SRC-01`–`SRC-30`) with all `20` metadata columns, qualified `Inferred / TBD MC-02/03` update cadences (`M-05`), verified `PM04` documentary checklist & `PM11/PM12` Tier 2 optional status, and synced `Col P` (`A5:T35`, freeze `C6`, `2` dropdown lists).
3. `Source_to_Requirement_Mapping` — `195` defensible formula-linked mappings retaining original `SMAP-001`–`122, 124, 126`–`130` (`128` rows), retiring unsupported `SMAP-123` & `SMAP-125`, and appending `67` justified pairs as `SMAP-131`–`197` across `30/30` sources & `52/52` requirements, with explicit Col `L` `Relationship Evidence Class` & Col `M` rationale (`A5:M200`, `1` dropdown list, freeze `C6`).
4. `Source_Availability_Readiness` — Formula-linked availability, expected format, Stage 3B sample scope, gates & receipt count `0` (`A5:J35`, freeze `C6`).
5. `Extraction_Integration_Reqs` — Topological load order, anonymisation, staging cleanse & batch/quarantine protocol (`A5:J20`, freeze `C6`).
6. `Data_Ownership_Responsibility` — Strictly provisional roles (no invented personal names), accurate `DEC-006 / MC-02 / MC-04 / T09` Stage 6 gates on `R19` (`SRC-14`), `R20` (`SRC-15`), `R22` (`SRC-17`) (`M-02`), explicit non-certification `21 CFR Part 11` NDA scoping note on `SRC-14`, `CP-01`–`CP-04`, crosswalk custody & `REM-TECH-01` (`A5:I35`, freeze `C6`).
7. `Source_Quality_Assessment` — `10` documented/hypothetical DQ risk profiles (`SQ-01`–`SQ-10`) & Stage 3B profiling checks (`A5:H15`, freeze `C6`).
8. `Dependencies_and_Constraints` — `MC-01`–`MC-06`, `CP-01`–`CP-07`, `ANON-01`–`05`, `PM04` documentary checklist rule, `REM-TECH-01`, `DEC-016` Dual-Track & Role 4–10 boundary (`A5:H17`, freeze `B6`).
9. `Open_Questions_Validation` — `11` source open questions (`SQ-OQ-01`–`SQ-OQ-11`) cross-linked to Batch 2 `OQ-01`–`OQ-22` with `F16='E5'` strictly matching `E1`–`E5` dropdown (`M-05`, `A5:H16`, `2` dropdowns, freeze `B6`).

### Deliverable `07` — Field-Level Data Requirements (`11` Worksheets)
1. `Field_Catalogue_Summary` — Formula-driven dashboard (`6` vertically stacked summary tables totalling `174/174`, including Sec 6 Source-to-Target Relationship Evidence Breakdown, corrected `A49` label `'Total Fields Covered in DQ Dimensions Sum'`, and `B48`/`C48` `48`-rule reference; freeze `A6`).
2. `Field_Requirements` — All `174` field requirements (`FLD-001`–`FLD-174`) across all `21` columns (`A5:U179`, `3` dropdowns, freeze `E6`).
3. `Source_to_Target_Mapping` — `174/174` formula-linked mappings aligned with [TEMPLATE_Source_to_Target_Mapping.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Source_to_Target_Mapping.xlsx), Stage 3B topological load steps, plus explicit Col `K` `Relationship Evidence Class` & Col `L` rationale (`A5:L179`, `1` dropdown, freeze `C6`).
4. `Data_Dictionary_Alignment` — Object-by-object comparison (`ALN-01`–`ALN-19`) across `Database_Schema.sql` (`v2.0`), `Data_Dictionary.xlsx`, `Database_ERD.mmd`, and `PM01`/`PM06` specs (`A5:I24`, freeze `C6`).
5. `Data_Validation_Rules` — `48` unmixed `VR-*` rules (`A5:I53`) strictly categorized into the exact `9` pure categories (`Primary-key constraint`, `Foreign-key constraint`, `Unique constraint`, `SQL CHECK constraint`, `NOT NULL constraint`, `Trigger-enforced rule`, `Derived or analytical validation rule`, `Proposed staging validation rule`, `Business-level validation rule`) covering `100%` of `38` SQL `CHECK` constraints, `14` PKs, `16` FKs, `1` `UNIQUE`, mandatory `NOT NULL` + `GENERATED STORED` (`line_cost_inr`), `4` `BEFORE UPDATE` triggers (`fn_set_updated_at()`), `2` SQL views, `2` proposed non-DDL staging rules, and `2` business/governance rules across `174/174` fields (`A5:I53`, `1` dropdown, freeze `C6`).
6. `Data_Quality_Dimensions` — Dynamic `COUNTIF` rollup across `8` DQ dimensions reconciling `174/174` fields (`C14 = 174`, `G14 = '48 Unmixed Validation Rules Linked'`, freeze `C6`).
7. `Transformation_Requirements` — `16` end-to-end staging/ETL/view transformation rules (`TRF-01`–`TRF-16`, `A5:G21`, freeze `C6`).
8. `Sensitive_Data_Classification` — `7` security/privacy tiers (`SEN-01`–`SEN-07`) covering PII masking, `ANON-04` scrubbing, `CP-04` schema isolation, `21 CFR Part 11` NDA & `REM-TECH-01` roles (`A5:G12`, freeze `C6`).
9. `Requirement_Traceability` — Full `52/52` Batch 2 requirement parity (`52/52` uniform `COUNTIF` formulas in `Col F`, evaluating `>0` on `44` field-linked requirements and `0` on `8` schema/process-governance requirements; `0/52` drift between Col `I` `Governing Source IDs (06 SMAP)` and `06!SMAP`; `A5:J57`, freeze `C6`).
10. `Proposed_Schema_Extensions` — `10` consolidated non-DDL groups (`EXT-01`–`EXT-10`) covering all `29` proposed, deferred & unconfirmed fields (`A5:H15`, freeze `C6`).
11. `Open_Questions` — `12` field-level open questions (`FQ-01`–`FQ-12`) cross-referenced to `OQ-01`–`OQ-22` & `MC-01`–`MC-06` (`A5:H17`, `2` dropdowns, freeze `B6`).

---

## 3. Source Counts by Evidence, Scope & Readiness (`06_Enterprise_Data_Source_Inventory.xlsx`)

Verified live from `06!Inventory_Summary` & `06!Source_to_Requirement_Mapping` (Excel `16.0` COM recalculated):

- **Total Catalogued Sources:** **`30`** (`SRC-01`–`SRC-30`, preserving **`20/20`** `PM01`–`PM20` 1:1 in `SRC-01`–`SRC-20`)
- **By Scope & Request Tier:** `4` `STAGE3B_CORE_PILOT` (`13.3%`), `2` `STAGE3B_OPTIONAL_TIER2` (`6.7%`), `7` `ABSORBED_OR_DERIVED_IN_CORE` (`23.3%`), `3` `CONDITIONAL_OR_PREREQ` (`10.0%`), `7` `DEFERRED_STAGE_6` + `UNREQUESTED_CATALOGUE` (`23.3%`), `5` `OUT_OF_PILOT_EXCLUDED` (`16.7%`), `2` `PUBLIC_RESEARCH_OR_DEMO` (`6.7%`) -> **`30`** (`100.0%`).
- **By Source-Level Evidence Classification:** **`E1 = 2`** (`6.7%`), **`E5 = 28`** (`93.3%`), `E2/E3/E4 = 0`.
- **By Relationship-Level Evidence Classification (`195` `SMAP-*` rows):** **`Actual (E1/E2) = 51`** (`26.2%`), **`Inferred (E3) = 45`** (`23.1%`), **`Simulated (E4) = 71`** (`36.4%`), **`Unknown (E5) = 28`** (`14.4%`) -> **`195`** (`100.0%`).
- **By Availability & Readiness:** `23` `UNAVAILABLE`, `5` `OUT_OF_PILOT_*`, `2` `AVAILABLE` (public only), **`0` company files received**, and **`23` sources explicitly recording `UNKNOWN – MC-03 PENDING`** (with all inferred update cadences qualified as `Inferred / TBD MC-02/03`).

---

## 4. Field Requirement Counts by Status, Evidence & Entity (`07_Field_Level_Data_Requirements.xlsx`)

Verified live from `07!Field_Catalogue_Summary`:

- **Total Registered Field Requirements:** **`174`** (`FLD-001`–`FLD-174`, `0` duplicates, `0` overlaps)
- **By Implementation Status:** `EXISTING_DDL_V2_PROPOSED = 130` (`74.7%`), `EXISTING_VIEW_V2_PROPOSED = 15` (`8.6%`), `PROPOSED_SCHEMA_EXTENSION = 14` (`8.0%`), `DEFERRED = 9` (`5.2%`), `UNKNOWN_REQUIRES_CONFIRMATION = 6` (`3.4%`) -> **`174`** (`100.0%`).
- **By Field-Level Evidence Classification:** `E1 = 0`, **`E2 = 10`** (`5.7%`), **`E3 = 74`** (`42.5%`), **`E4 = 1`** (`0.6%`), **`E5 = 89`** (`51.1%`) -> **`174`** (`100.0%`).
- **By Source-to-Target Relationship Evidence Classification (`STM` `174/174`):** **`Actual (E1/E2) = 35`** (`20.1%`), **`Inferred (E3) = 34`** (`19.5%`), **`Simulated (E4) = 1`** (`0.6%`), **`Unknown (E5) = 104`** (`59.8%` — keeping unreceived business column mappings `Unknown (E5)` until `Gate 6` real samples arrive) -> **`174`** (`100.0%`).

---

## 5. Traceability Reconciliation

- **`06` Traceability (`195` active rows):** Retains original IDs `SMAP-001`–`122`, `SMAP-124`, `SMAP-126`–`130` (`128` rows), retires `SMAP-123` & `SMAP-125` without reassignment, and appends `67` justified source-to-requirement pairs as `SMAP-131`–`197`. Covers `30/30` sources and **`52/52`** Batch 2 requirements (`0` orphans, `0` `SI Col P` diffs).
- **`07` Traceability:**
  - `Field_Requirements` references strictly valid IDs across **`18/30` distinct `SRC-*` IDs** and **`44/52` distinct `REQ-*` IDs** (the remaining `8` schema/governance/boundary requirements — `REQ-NFR-01`, `REQ-SIM-01`–`03`, `REQ-SIM-24`, `REQ-BUS-01`, `REQ-SEC-01`, `REQ-SEC-03` — dynamically evaluate to `0` linked fields via `=COUNTIF(...)` on `Requirement_Traceability`).
  - `0` `(SRC, REQ)` pairs in `Field_Requirements` are absent from `06!SMAP`.
  - All **`52/52`** rows in `Requirement_Traceability!Col I` (`Governing Source IDs (06 SMAP)`) match `06!SMAP` verbatim (`0/52` drift).

---

## 6. Schema Alignment Results

Programmatic 3-way verification across [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql), [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx), and `07!Field_Requirements` confirms **`130/130` exact base-table column parity** (`diff_sql = set()`, `diff_dd = set()`), `14/14` base tables, `2/2` reporting views (`v_equipment_amc_status`, `v_ticket_cost_summary`), `14` PKs, `16` FKs, `1` `UNIQUE` constraint, `38` `CHECK` constraints, `4` `BEFORE UPDATE` triggers, and accurate documentation of all `4` upstream specification/DD/ERD discrepancies inside `Data_Dictionary_Alignment` (`ALN-01`–`ALN-19`) without modifying source files.

---

## 7. Proposed, Deferred & Unconfirmed Extension List (`EXT-01`–`EXT-10`)

| Ext ID | Gap Area | Objects / `FLD-*` Range | Status Classification | Governance Blocker / Gate |
|---|---|---|---|---|
| `EXT-01` | Data-quality quarantine | `staging.dq_quarantine` (`FLD-146`–`150`) | `PROPOSED_SCHEMA_EXTENSION` | Stage 3B/4 build + SCR + PG test |
| `EXT-02` | Ingestion batch logging | `staging.ingestion_batch_log` (`FLD-151`–`155`) | `PROPOSED_SCHEMA_EXTENSION` | Stage 3B/4 build + `MC-06` receipt audit |
| `EXT-03` | View CTE count outputs | `v_ticket_cost_summary.assignment_count`, `parts_line_count` (`FLD-156`–`157`) | `PROPOSED_SCHEMA_EXTENSION` | `MC-02`/`03` (`BA-07` `INR 0.00` check) + SCR |
| `EXT-04` | Stage 4 SLA durations | `first_response_hours`, `resolution_hours_mttr` (`FLD-158`–`159`) | `PROPOSED_SCHEMA_EXTENSION` | `MC-02` SLA calendar (`OQ-15`) |
| `EXT-05` | PLC cycle telemetry logs | `plc_cycle_logs` (`PM14`, `FLD-160`–`168`) | `DEFERRED` | `MC-02` + `T09` + Client NDA + Stage 6 (`DEC-006`) |
| `EXT-06` | AMC header structure | Blanket `amc_master_agreements` (`FLD-169`) | `UNKNOWN_REQUIRES_CONFIRMATION` | `MC-02` & `PM05` profiling (`OQ-12`) + SCR |
| `EXT-07` | Assignment labour cost | `service_assignments.labour_cost_inr` (`FLD-170`) | `UNKNOWN_REQUIRES_CONFIRMATION` | `MC-02`/`03` & `PM11` (`OQ-13`) + SCR |
| `EXT-08` | Fault attribution group | `ref_failure_modes.attribution_group` (`FLD-171`) | `UNKNOWN_REQUIRES_CONFIRMATION` | `MC-02` & `PM06`/`PM19` (`OQ-16`) + SCR |
| `EXT-09` | MTBF KPI 4 criteria | `MTBF` qualifying event, period, reset, unit (`FLD-172`) | `UNKNOWN_REQUIRES_CONFIRMATION` | Written `MC-04` sign-off (`OQ-07`–`OQ-10`) |
| `EXT-10` | Tax / GST & Warranty start | GST excl/incl rule (`FLD-173`) & `PM04` start trigger (`FLD-174`) | `UNKNOWN_REQUIRES_CONFIRMATION` | `MC-02`/`MC-03` (`OQ-14`, `OQ-17`, `PM04` #2) |

---

## 8. Data Quality & Validation Coverage (`07`)

- **Unmixed 9-Category Validation Rules:** **`48`** `VR-*` rules (`Data_Validation_Rules!A6:I53`) strictly separated across all `9` allowed categories:
  - `SQL CHECK constraint` (`24` rules covering `38/38` `chk_*` DDL constraints)
  - `Foreign-key constraint` (`8` rules covering `16/16` DDL FKs)
  - `Primary-key constraint` (`7` rules covering `14/14` DDL PKs)
  - `Business-level validation rule` (`2` rules: `VR-REF-02`, `VR-KPI-01`)
  - `Proposed staging validation rule` (`2` rules: `VR-STG-01`, `VR-STG-02` — explicitly non-DDL)
  - `Derived or analytical validation rule` (`2` rules: `VR-AMC-04`, `VR-TKT-08`)
  - `Unique constraint` (`1` rule: `VR-ASG-01` `uq_ticket_visit_engineer`)
  - `NOT NULL constraint` (`1` rule: `VR-NN-01` covering mandatory columns + `line_cost_inr` `GENERATED STORED` + `DEC-009`)
  - `Trigger-enforced rule` (`1` rule: `VR-TRG-01` covering all `4` `BEFORE UPDATE` `fn_set_updated_at()` triggers)
- **DQ Dimensions Coverage:** `8` dimensions sum dynamically to **`174 / 174 RECONCILED`** (`Data_Quality_Dimensions!C14`).
- **Transformations & Privacy:** `16` ETL specs (`TRF-01`–`TRF-16`) and `7` sensitivity classes (`SEN-01`–`SEN-07`) enforce offline `^CUST_*`/`^ENG_*` pseudonymisation, `ANON-04` scrubbing, zero `FLOAT` currency handling, and `IST (+05:30)` normalisation.

---

## 9. Excel Formula, COM & OOXML Verification

Verified post-final edit using **Excel `16.0` COM** (`CalculateFullRebuild()` + save + fresh COM read-only reopen) and [validate_batch3_remediation.py](file:///D:/AureoleBI/scripts/qa/validate_batch3_remediation.py):

- **Formulas & Caches:** `06` has **`1,036` formulas** (`0` errors, `0` uncached); `07` has **`1,509` formulas** (`0` errors, `0` uncached); combined **`2,545` formulas** with `0` errors.
- **OOXML Layout Integrity:** `0` grouped `<col min!=max>`, `0` missing widths, `0` `13.0` fallback columns, `0` hidden rows/columns, `0` unwrapped cells, **`0` clipped rows** across all `20/20` worksheets, `0` DataValidation errors (`<= 255` chars).
- **Repeatable QA Suite:** `python D:\AureoleBI\scripts\qa\validate_batch3_remediation.py` executed cleanly (`passed=91, failed=0`, exit code `0`).

---

## 10. Governance & Repository Integrity Checks

- `MC-01`–`MC-06` = `PENDING MANAGEMENT RESPONSE` | Stage 3B = `BLOCKED` | `0` files received | `0` requirements approved | `MTBF` blocked on `MC-04`.
- Track 2 ([AureoleBI_Project_Handover](file:///D:/AureoleBI/AureoleBI_Project_Handover) / `aureole_synth`): `0` leaks (`100%` exclusion-only compliance).
- `8/8` immutable upstream baselines SHA-256 verified unchanged; `0` Git commits or pushes executed.

---

## 11. Open Questions & Remaining Risks

1. **Blocked Stage 3B Execution (`E5`):** Zero real-data profiling, staging DDL creation (`EXT-01/02`), or ETL coding may begin until `MC-01`–`MC-06` receive written responses and pre-anonymised samples arrive under `CP-01`–`CP-04`.
2. **Unresolved Source Mechanics (`MC-02` / `MC-03`):** Unknown internal systems (`T01`–`T07`), blanket AMCs (`EXT-06`), per-visit labour (`EXT-07`), GST basis (`EXT-10`), `PM04` warranty trigger (`EXT-10`), and orphan `unit_id` rate (`BA-02`) may trigger controlled Stage 3B SCRs.
3. **`MTBF` & `PM14` Feasibility Risk:** Operating-hours `MTBF` remains blocked unless `MC-02`/`T09` confirm internal PLC exportability (`EXT-05`); calendar-time `MTBF` requires written `MC-04` rules (`EXT-09`).

---

## 12. Final Batch 3 QA Verdict

### **`PASS`**

All six minor findings (`M-01`–`M-06`) identified by the independent audit are resolved, verified by `91/91` automated checks (`exit 0`) and Excel `16.0` COM (`2,545` error-free formulas, `0` clips across `20/20` sheets), and ready for user review before authorizing Batch 4.
