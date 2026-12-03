# Batch 2 Quality Assurance & Traceability Report — Deliverables 04 & 05

- **Target Directory:** [02_Business_Problems_and_Requirements](file:///D:/AureoleBI/02_Business_Problems_and_Requirements)
- **Baseline Integration Source:** [01_Requirements_and_Stakeholders](file:///D:/AureoleBI/01_Requirements_and_Stakeholders) (Verified against [Batch1_Final_Verification_Report.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/Batch1_Final_Verification_Report.md) — **0 discrepancies** between supplied Batch 1 files and final verification baseline)
- **Date:** `2026-12-02`
- **Repository Baseline Commit:** `1b9e292490c1203f68a3bd60d6650d8e2ebd2d7e` (`main`)
- **Governance Guardrails:** `MC-01`–`MC-06` = **`PENDING MANAGEMENT RESPONSE`** | **Stage 3B = `BLOCKED`** | Track 2 ([TRACK_BOUNDARY_AND_GOVERNANCE.md](file:///D:/AureoleBI/AureoleBI_Project_Handover/00_README/TRACK_BOUNDARY_AND_GOVERNANCE.md)) Strictly Excluded | `0` Git commits/pushes | Batch 3 = **`NOT STARTED`**

---

## 1. Files Created

| # | Deliverable File | Purpose | Excel COM Recalculation & Structural Check |
|---|---|---|---|
| **1** | [04_Business_Problem_and_Opportunity_Register.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/04_Business_Problem_and_Opportunity_Register.xlsx) | Business Problem & Analytics Opportunity Register with dynamic impact rollups, `E1`–`E5` evidence/assumptions, dependencies, flagged schema gaps, and open questions | **PASS** (`7` sheets; `0` formula errors; frozen headers; filters & dropdowns active) |
| **2** | [05_Comprehensive_Business_Requirements_Catalogue.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/05_Comprehensive_Business_Requirements_Catalogue.xlsx) | Comprehensive Requirements Catalogue preserving `REQ-SIM-01`–`24` + derived `E3`/`E4` requirements across all 6 requirement domains, prioritisation, acceptance criteria, dependencies, and open questions | **PASS** (`11` sheets; `0` formula errors; frozen headers; filters & dropdowns active) |
| **3** | [Batch2_QA_Report.md](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/Batch2_QA_Report.md) | Independent Batch 2 QA, schema-check, formula-recalc, traceability, and repository-integrity report | **COMPLETE** |

*(Existing authoritative directories — `00_Project_Management/`, `02_Data_Readiness/`, `03_Database_Architecture/`, `docs/`, `source_docs/`, `01_Requirements_and_Stakeholders/`, and Track 2 `AureoleBI_Project_Handover/` — sustained **`0`** modifications.)*

---

## 2. Worksheets Created (`18` Total Across Both Workbooks)

### Deliverable 04 (`7` Worksheets)
1. `Business_Problem_Register` (`BP-01`–`BP-14`, `16` columns, `3` dropdowns, AutoFilter `A5:P19`, freeze `C6`)
2. `Opportunity_Register` (`OPP-01`–`OPP-18`, `16` columns, `2` dropdowns, AutoFilter `A5:P23`, freeze `C6`)
3. `Problem_Opportunity_Mapping` (`MAP-01`–`MAP-22` formula-linked to `BP` & `OPP`, `11` columns, AutoFilter `A5:K27`, freeze `B6`)
4. `Impact_and_Priority` (Formula-driven summary tables across counts, evidence classes, priorities, pilot scope & domains; freeze `A5`)
5. `Evidence_and_Assumptions` (`16` entries: `EV-TIER-1..5`, `BA-01..08`, `KPI-MTBF-01`, `SCOPE-GUARD-01`, `TRACK-GUARD-01`; AutoFilter `A5:H21`, `1` dropdown, freeze `B6`)
6. `Dependencies_and_Constraints` (`18` entries: `MC-01..06`, `CP-01..04`, `ANON-01..05`, `REM-TECH-01`, Stage 3B Gates, Dual-Track & Roles 4–10 exclusions, `6` flagged schema gaps; AutoFilter `A5:H23`, freeze `B6`)
7. `Open_Questions_Validation` (`OQ-01`–`OQ-18`, `2` dropdowns, AutoFilter `A5:H23`, freeze `B6`)

### Deliverable 05 (`11` Worksheets)
1. `Requirements_Summary` (Dynamic live `COUNTA`/`COUNTIF`/`COUNTIFS`/`SUM` dashboard querying the 6 requirement sheets + `Requirement_Prioritisation`; freeze `A6`)
2. `Functional_Requirements` (`10` items: `6` `REQ-SIM-*` + `4` `REQ-FUN-*`; `16` cols; `4` dropdowns; AutoFilter `A5:P15`, freeze `C6`)
3. `Non_Functional_Requirements` (`5` items: `1` `REQ-SIM-*` + `4` `REQ-NFR-*`; `16` cols; `4` dropdowns; AutoFilter `A5:P10`, freeze `C6`)
4. `Business_Requirements` (`9` items: `5` `REQ-SIM-*` + `4` `REQ-BUS-*`; `16` cols; `4` dropdowns; AutoFilter `A5:P14`, freeze `C6`)
5. `Data_Requirements` (`12` items: `8` `REQ-SIM-*` + `4` `REQ-DAT-*`; `16` cols; `4` dropdowns; AutoFilter `A5:P17`, freeze `C6`)
6. `KPI_Requirements` (`9` items: `REQ-KPI-01`–`09`, incl. unconfirmed `MTBF` guardrail `REQ-KPI-03`; `16` cols; `4` dropdowns; AutoFilter `A5:P14`, freeze `C6`)
7. `Security_and_Governance` (`7` items: `4` `REQ-SIM-*` + `3` `REQ-SEC-*`; `16` cols; `4` dropdowns; AutoFilter `A5:P12`, freeze `C6`)
8. `Requirement_Prioritisation` (`52/52` rows formula-linked directly from the 6 Type sheets + delivery stage & pilot scope; AutoFilter `A5:K57`, freeze `C6`)
9. `Acceptance_Criteria` (`52/52` rows formula-linked directly from the 6 Type sheets + verification method, PG-16/DQ mapping, current verification status; AutoFilter `A5:I57`, freeze `C6`)
10. `Dependencies_and_Assumptions` (`20` entries covering `MC-01..06`, `BA-01..08`, `REM-TECH-01`, artifact limits & `4` consolidated flagged schema gap groups; AutoFilter `A5:H25`, freeze `B6`)
11. `Open_Questions` (`OQ-01`–`OQ-22` covering management confirmations, `4` MTBF criteria, Roles 4–10 exclusion & profiling checks; AutoFilter `A5:H27`, freeze `B6`, `1` dropdown)

---

## 3. Problem and Opportunity Counts (`04_Business_Problem_and_Opportunity_Register.xlsx`)

Verified dynamically via `Impact_and_Priority` (`Excel 16.0` evaluated results):

- **Total Business Problems:** **`14`** (`BP-01`–`BP-14`, `0` duplicates):
  - **By Evidence Classification:** `E1 = 2`, `E2 = 4`, `E3 = 0`, `E4 = 7` *(explicitly marked hypothetical/simulated)*, `E5 = 1` (`BP-14` unconfirmed KPI/MTBF & scope boundary blocker).
  - **By Priority:** `CRITICAL = 5`, `P1 - High = 6`, `P2 - Medium = 1`, `P3 - Low = 1`, `DEFERRED = 1`.
  - **Confirmed Company Problem Approvals:** **`0`** (all awaiting `MC-01`–`MC-06` / Stage 3B).
- **Total Analytics Opportunities:** **`18`** (`OPP-01`–`OPP-15` preserved verbatim from [opportunity-matrix.md](file:///D:/AureoleBI/docs/analysis/opportunity-matrix.md) + `3` newly derived `E3` Pilot governance/view opportunities `OPP-16`–`OPP-18`, `0` duplicates):
  - **By Pilot #1 Scope Tier:** `IN_PILOT_CORE = 5` (`OPP-02`, `OPP-05`, `OPP-16`, `OPP-17`, `OPP-18`), `CONDITIONAL_STAGE_6 = 2` (`OPP-01`, `OPP-04`), `OUT_OF_PILOT_EXPANSION = 9` *(explicitly excluding Sales/Production/QA Roles 4–10 & Phase 2 APT/MAH unless expanded)*, `STRICTLY_EXCLUDED_MC01 = 2` (`OPP-13` Mackea Protech, `OPP-15` Adyukta Foods).
- **Problem-to-Opportunity Mappings:** **`22`** (`MAP-01`–`MAP-22`), covering 100% of `BP-01`–`BP-14`.

---

## 4. Requirements Counts by Type, Provenance, Priority & Coverage (`05_Comprehensive_Business_Requirements_Catalogue.xlsx`)

Verified dynamically via `Requirements_Summary` (`Excel 16.0` evaluated results):

| Requirement Type Worksheet | Total | Batch 1 Original (`REQ-SIM-*`) | New Derived (`E3`/`E4`) | `E3` | `E4` | Approved |
|---|---|---|---|---|---|---|
| `Functional_Requirements` | `10` | `6` (`REQ-SIM-06, 07, 09, 11, 18, 20`) | `4` (`REQ-FUN-01..04`) | `3` | `7` | `0` |
| `Non_Functional_Requirements` | `5` | `1` (`REQ-SIM-23`) | `4` (`REQ-NFR-01..04`) | `4` | `1` | `0` |
| `Business_Requirements` | `9` | `5` (`REQ-SIM-01, 02, 03, 08, 12`) | `4` (`REQ-BUS-01..04`) | `3` | `6` | `0` |
| `Data_Requirements` | `12` | `8` (`REQ-SIM-05, 10, 13, 14, 15, 16, 17, 19`) | `4` (`REQ-DAT-01..04`) | `4` | `8` | `0` |
| `KPI_Requirements` | `9` | `0` *(KPI synthesis tracing `REQ-SIM-*`)* | `9` (`REQ-KPI-01..09`) | `3` | `6` | `0` |
| `Security_and_Governance` | `7` | `4` (`REQ-SIM-04, 21, 22, 24`) | `3` (`REQ-SEC-01..03`) | `3` | `4` | `0` |
| **TOTAL CATALOGUE** | **`52`** | **`24` (`REQ-SIM-01`–`24`)** | **`28`** | **`20`** | **`32`** | **`0`** |

- **By Priority Tier:** `P1 - Must Have (Pilot Core) = 36` (`69.2%`), `P2 - Should Have (Pilot Complete) = 12` (`23.1%`), `P3 - Could Have (Tier 2 / Enhancement) = 3` (`5.8%`), `Conditional / Deferred (Stage 6 / 9) = 1` (`1.9%`).
- **By Schema Coverage Status:** `COVERED_IN_DDL_V2 = 24`, `PARTIAL_VIEW_OR_STAGING_NEEDED = 15`, `MISSING_OR_DEFERRED_SCHEMA_OBJECT = 6`, `GOVERNANCE_PROCESS_CONTROL = 7`.
- **By Business Domain:** Domain 1 (`14`), Domain 2 (`3`), Domain 3 (`18`), Domain 4 (`11`), Domain 5 (`4`), Domain 6 (`2`) — sums cleanly to **`52/52` (`100.0%`)**.
- **Master Acceptance Criteria:** **`52/52`** non-empty, testable acceptance criteria (`0` missing).

---

## 5. Requirement ID, Persona & Session Traceability Results

- **Batch 1 Preservation:** **`24/24`** original IDs (`REQ-SIM-01`–`REQ-SIM-24`) exist intact without renaming, deletion, or duplication across sheets (`0` missing, `0` duplicate IDs).
- **New Derived Requirements (`28`):** Assigned unique prefix IDs (`REQ-BUS-01..04`, `REQ-FUN-01..04`, `REQ-DAT-01..04`, `REQ-NFR-01..04`, `REQ-KPI-01..09`, `REQ-SEC-01..03`) with explicit provenance back to Batch 1 & Stage 2/3A/3B docs.
- **Personas & Sessions:** All referenced personas map strictly to valid Batch 1 IDs `SIM-P01`–`SIM-P06` (`0` invalid persona IDs), and all `REQ-SIM-01`–`REQ-SIM-24` sessions map 1:1 to `SIM-INT-01`–`SIM-INT-06` (`0` invalid session IDs). Purely `E3` repo-derived items explicitly specify `Derived (No Separate Interview; ...)` so zero unconducted interviews are implied.
- **Prioritisation & Acceptance Parity:** `Requirement_Prioritisation` (`52/52`) and `Acceptance_Criteria` (`52/52`) match all 6 Type worksheets dynamically in exact order.

---

## 6. Schema-Reference Validation Results

Cross-checked programmatically against parsed [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`14` base tables, `130` columns, `2` views / `17` & `22` columns) and [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx):

- **Valid SQL Schema References:** **`0` invalid `table.column` or `view.column` references** across all 7 sheets of `04` and all 11 sheets of `05`.
- **Flagged Missing / Deferred Schema Objects (Never Silently Invented):**
  1. `plc_cycle_logs` (`PM14`/`DS-APE-06`) — flagged `[DEFERRED (Stage 6)]` (`REQ-SIM-08`, `REQ-KPI-03`, `GAP-SCHEMA-01`).
  2. `staging.dq_quarantine` and `staging.ingestion_batch_log` — flagged `[MISSING FROM DDL V2 / WORKFLOW SPEC ONLY]` (`REQ-SIM-13`, `REQ-DAT-02`, `GAP-SCHEMA-02`).
  3. Parent multi-unit blanket AMC agreement table (`amc_master_agreements`) — flagged `[MISSING FROM DDL V2 / POTENTIAL STAGE 3B SCR]` (`REQ-BUS-02`, `GAP-SCHEMA-03`).
  4. Visit-level `service_assignments.labour_cost_inr`, view output columns `assignment_count` & `parts_line_count` on `v_ticket_cost_summary`, `ref_failure_modes.attribution_group`, and pre-computed SLA duration view columns (`MTTR` / response duration) — all explicitly flagged (`REQ-FUN-01`, `02`, `04`, `REQ-DAT-03`, `GAP-SCHEMA-04`).

---

## 7. Evidence Classification & Track Separation Checks

- **`E1`–`E5` Discipline:** Every problem, opportunity, assumption, open question, and requirement carries explicit `E1`–`E5` tagging; all `52` catalogued requirements are exclusively **`E3`** (`20`) or **`E4`** (`32`), with **`0`** items falsely labelled confirmed company facts or management approvals (`0` Approved).
- **MTBF Guardrail Compliance:** `MTBF` (`REQ-BUS-04`, `REQ-KPI-03`, `BP-14`, `OQ-07..OQ-10`) is preserved strictly as a *proposed* `MC-04` KPI (`PENDING`) with zero assumed formula or failure-interval rule, explicitly requiring confirmation of all 4 conditions (qualifying failure event, operating period, repaired/replaced/repeated failure handling, and operating hours vs. calendar time).
- **Track 1 / Track 2 Separation (`DEC-016`):** All 13 occurrences of Track 2 terms (`aureole_synth`, `AureoleBI_Project_Handover`, `14,861`, packaging, illustrative `INR 3.0M-3.5M`) inside `04` and `05` occur solely within explicit exclusion safeguard banners/policies (`REQ-SEC-01`, `TRACK-GUARD-01`, `DEC-016-TRACK`). Zero synthetic data or ROI estimates leaked into Track 1 models.
- **Scope Boundary Guard:** Sales, Production, and QA Roles 4–10 remain outside Pilot #1 (`OPP-03, 07, 08, 11, 12`, `REQ-BUS-01`).

---

## 8. Discrepancies with Batch 1

- **Batch 1 Verification Sync Check:** Verified all 4 Batch 1 deliverables in [01_Requirements_and_Stakeholders](file:///D:/AureoleBI/01_Requirements_and_Stakeholders) against [Batch1_Final_Verification_Report.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/Batch1_Final_Verification_Report.md). All documented corrections (`REQ-SIM-02` & `REQ-SIM-12` domain assignments, `MTBF` Section 3 Item 3 & `SIM-P02`, `EV-004` `PUB-3P: justdial`, `OPP-05` exact title `Quality & Warranty Cost Analytics` + `OPP-14` `3.3/5` tie note, `PM01–PM20` catalogue range, and `F01` Sales Register distinction) are present and consistent (**`0` discrepancies**).
- **Batch 1-to-Batch 2 Synthesis Expansion:** Batch 1 modeled `24` elicited `E4` requirements (`REQ-SIM-01`–`24`); Batch 2 preserves all `24` intact and expands them cleanly with `28` explicitly prefixed `E3`/`E4` functional, NFR, business, data, KPI (`MTBF` guardrail + 8 pilot metrics), and security requirements aligned directly to Stage 2/3A/3B specs.

---

## 9. Missing Information, Unresolved Questions & Remaining Risks

1. **Zero Real Data / Confirmations (`E5` Hard Blockers):** All `6` Management Confirmations (`MC-01`–`MC-06`), all `8` Business Assumptions (`BA-01`–`BA-08`), `OQ-01`–`OQ-22`, exact ERP/accounting tools (`T01`–`T07`), and `PM01`–`PM20` company datasets remain unconfirmed and unreceived (**Stage 3B remains `BLOCKED`**).
2. **`MTBF` Technical & Data Feasibility Risk:** If APE does not export internal PLC operating-hour logs (`PM14`), calendar-time vs. cycle-based `MTBF` cannot be validated without explicit `MC-04`/`MC-02` sign-off.
3. **Staging & Schema Change Request (`SCR`) Readiness Risk:** Prior to Stage 3B real-data execution, `staging.dq_quarantine`, `staging.ingestion_batch_log`, least-privilege PostgreSQL roles (`REM-TECH-01`), and any sample-driven `SCR`s (blanket AMCs, zero-cost child assignments, `>120m` warranties, fault attribution) must be authored and PG-16 regression-tested.
4. **Repository & Historical Provenance Risks:** `aureole_stage1_report.md` and `data_requirement_.docx` remain `UNAVAILABLE` (`REM-DOC-02`), and `Aureole_Process_Equipment.pdf` (`AV-03`) remains unarchived locally (`REM-DOC-01`).

---

## 10. Repository Integrity & Next Gate

- **`git status --short`:** Shows only untracked folders `01_Requirements_and_Stakeholders/` and `02_Business_Problems_and_Requirements/`.
- **`git diff --stat`:** Empty (`0` modified tracked files across `Database_Schema.sql`, `Data_Dictionary.xlsx`, `Database_ERD.mmd`, `Stage_3B_Ingestion_Workflow.md`, `00_Project_Management/`, `02_Data_Readiness/`, `03_Database_Architecture/`, and `AureoleBI_Project_Handover/`).
- **Next Gate:** Stopping cleanly after Batch 2. **`0` Git commits or pushes executed; Batch 3 has NOT started.** Awaiting explicit user review and approval of Batch 2.
