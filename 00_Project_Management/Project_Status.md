# Aureole Group BI & Data Science Initiative — Project Status

- **Last Updated:** `2026-12-05` *(Batch 4, Slice 4 Closure & Workstream A Prep Completion — `DEC-024`)*
- **Verified Git Commit (Slice 4):** `10d5d9c155a86996035458ea1429e4c46554454b` (`main`, local only; parent `42cf4942b908edb7f8244053cd0d057330ed8da0` `DEC-023`; preceded by `Slice 3` `6709d34858d861657f34b28e308bf9898e5af4fb`, `DEC-022` `61473e064caa525ba4104a6246913602302635fe`, & onboarding `a8e39d2b92b265b7bde9b4d6719b4616656a8d25`)
- **Current Phase:** **Stage 3A Complete (Technical Validation PostgreSQL `16.14` PASS)** | **Batches 1–3 Complete (Workstream A Prep)** | **Stage 3B `BLOCKED`** | **Stage 5 `NOT STARTED`** | **Batch 4 (`Slices 1–4` Accepted & Closed — Workstream A Prep Complete; `0/52` Reqs & `0/9` KPIs Approved)**
- **Pilot Target (Proposed):** Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE) — Service Operations, Warranty, AMC & Spare Parts Analytics
- **Intended Target Stack (`Track 1`):** `FastAPI + Python` backend, `React + TypeScript` frontend, `PostgreSQL 16` (`ape_service` schema)

---

## 1. Dual-Track Repository Governance (`DEC-016` & `DEC-017`)

| Track | Directories | Scope & Architecture | Current Status |
|---|---|---|---|
| **Track 1 (Authoritative APE Project)** | `00_Project_Management/`, `01_Requirements_and_Stakeholders/`, `02_Business_Problems_and_Requirements/`, `02_Data_Readiness/`, `03_Database_Architecture/`, `03_Data_Requirements/`, `docs/`, `source_docs/`, `scripts/` | Verified Stage 1–2 research, `MC-01`–`MC-06` governance, Batch 1–3 requirements/source/field engineering baselines (`01`–`07`, `16`), and authoritative `ape_service` schema (`14` base tables, `130` columns, `14` PKs, `16` FKs, `1` `UNIQUE`, `38` `CHECK`s, `15` `idx_*` reporting indexes, `2` views, `4` triggers). | Stage 3A technical validation **`COMPLETE` (`ISS-3A-03 = PASS` on isolated PG `16.14`)**; Batches 1–3 **`COMPLETE` (`0` reqs approved, `0` data files received)**; **Stage 3B `BLOCKED`**; Batch 4 Slices 1–4 **`APPROVED SCOPE`** (`DEC-020`). |
| **Track 2 (Synthetic Development Sandbox)** | `AureoleBI_Project_Handover/` | Isolated synthetic prototype (`aureole_synth`: `29` synthetic CSV datasets, `208` columns, `14,861` canonical synthetic rows across fictional packaging machinery, `6` messy raw exports, `1,107` injected defects, `14,792` loaded into SQLite, `69` quarantined, `12` SQL KPI queries, HTML dashboard, 1 ML resolution-time benchmark test, illustrative Sizing/ROI workbook). | **Remediated Historical SQLite Checkpoint (`03d911a`: `15/15` unit tests, `88/88` manifest hashes).** PostgreSQL DDL **unexecuted**; SQLite `julianday()` portability, persisted staging CSVs (`REQ-19`), unverified live browser HTML test, workbook cache & runtime-log manifest caveats remain unresolved. **Never authoritative APE data or approval proof.** |

---

## 2. Technical Readiness vs. Management & Data Readiness

- **Workstream A (Technical & Analytical Preparation — Unblocked in Isolated Env):**
  - PostgreSQL `16.14` technical DDL validation (`ISS-3A-03`) passed cleanly (`17/17` groups, `0` failed).
  - Batch 1–3 engineering baselines (`01`–`07`, `16`) and automated Batch 3 QA (`91/91` passed) are complete and committed at `a7cd02b`.
  - Four sequential technical/governance prep slices (**Batch 4 Slices 1–4**, `DEC-020` / `DEC-021` / `DEC-022` / `DEC-023` / `DEC-024`) are approved as scoped work (`Slices 1–4` formally accepted & closed as pre-validation Workstream A prep — **`0/9` KPIs management-approved**).
  - **Next Authorized Scope (Narrow — `DEC-024`):** Strictly limited to local governance closure commit review, `MC-01`–`MC-06` and requested `PM01`/`PM05`/`PM06`/documentary `PM04` onboarding facilitation (`02_Data_Readiness/`), and non-mutating QA/isolated diagnostics when directed.
- **Workstream B (Company Validation, Approvals & Real Data — Strictly `BLOCKED`):**
  - **`MC-01`–`MC-06`:** All **`6/6` remain `PENDING MANAGEMENT RESPONSE`**.
  - **Requirements & KPI Sign-Off:** **`0/52` requirements approved** and **`0/9` KPIs approved** (Batch 1 `REQ-SIM-01`–`24` remain `E4` hypothetical; Batch 2 `52` requirements remain unapproved `E3`/`E4`; Slice 4 `REQ-KPI-01`–`09` remain pre-validation specs only — `7` `PROPOSED — TECHNICAL SPEC ONLY`, `REQ-KPI-03` `MTBF` = `BLOCKED — PENDING DEFINITION`, `REQ-KPI-09` = `CONDITIONAL TIER 2` disabled pending `PM12` & `SCR`).
  - **Company Data Receipt:** **`0` operational files received** (`PM01` Equipment Master, `PM06` Service Tickets, `PM05` AMC Register, and documentary `PM04` Warranty Terms all unreceived; `PM11`/`PM12`/`M01`–`M18`/`I01`–`I14` excluded absent formal `SCR`).
  - **Real-Data Ingestion & Stage 3B:** **`NOT STARTED` / `BLOCKED`** (`1/10` Stage 3B entry gates `MET`, `4/10` `PARTIAL/PREPARED`, `5/10` `NOT MET`).
  - **KPI Promotion / Dashboard Implementation (`Stage 5`) / Production Deployment / Least-Privilege DB Users / Protected-Baseline Edits / Git Push:** **`NOT AUTHORISED`** *(Stages `4–9` remain `NOT STARTED`; `10/10` protected baselines unchanged)*.

---

## 3. Verified Completed Milestones & Supporting Evidence

1. **Stage 1 & Stage 2 Research and Data Readiness (`COMPLETE` — Verdict `NO` for Real Data):**
   - `company-register.md`, `evidence-register.md`, `opportunity-matrix.md`, `data-inventory.md`, `Updated_Data_Readiness_Report.md`, verbatim `6/6` Research Pack recovery (`source_docs/research_pack/`), `Aureole_Data_Inventory.xlsx`, and `Data_Access_and_Authorisation_Register.xlsx`.
2. **Track 2 Governance & Sandbox Remediation (`03d911a0d7a60dd544c34ad75af8856e1b3cbd65`, `DEC-016`/`DEC-017`):**
   - Separated Track 1 & Track 2 permanently; remediated sandbox SQLite ETL/tests (`15/15` unit tests, `14,861` synthetic records -> `14,792` loaded + `69` quarantined, `1,107` defects, `12` KPI queries, `88/88` manifest hashes at checkpoint). Historical Track 2 caveats (unexecuted PG DDL, `julianday()` SQLite syntax, unpersisted staging CSVs, unverified browser rendering, formula-cache/manifest caveats) remain preserved.
3. **Stage 3A PostgreSQL `16.14` Validation (`f19a0e885f2ac38eae417279629279dbcd8cc7e3`, `DEC-018`/`DEC-019`):**
   - Executed [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0`) on isolated PostgreSQL `16.14` (`aureole_ape_dev`, schema `ape_service`): `14` base tables, `130` columns (`14/14` & `130/130` parity with [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx)), `16` FKs, `15` `idx_*` indexes, `2` views, `4` triggers, and `17/17` test groups (`PG-T01`–`11` + `PG-S01`–`06`) **PASS (`ISS-3A-03` closed)**. Zero company or synthetic data loaded; production least-privilege DB roles (`REM-TECH-01`) remain pending.
4. **Management Walkthrough & Data Collection Package (`1b9e292490c1203f68a3bd60d6650d8e2ebd2d7e`):**
   - Prepared [Management_Walkthrough_Guide.md](file:///D:/AureoleBI/00_Project_Management/Management_Walkthrough_Guide.md), [Management_Meeting_Agenda.md](file:///D:/AureoleBI/00_Project_Management/Management_Meeting_Agenda.md), [Stakeholder_Responsibility_Matrix.md](file:///D:/AureoleBI/00_Project_Management/Stakeholder_Responsibility_Matrix.md), [Data_Collection_Execution_Guide.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Execution_Guide.md), [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx) (`14` Excel formulas, `14` actions, `10` gates: `1` `MET`, `4` `PARTIAL`, `5` `NOT MET`), [Data_Request_Communication_Templates.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Request_Communication_Templates.md), and [Stage_3B_Management_Readiness_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Management_Readiness_Report.md).
5. **Batches 1–3 Traceable Requirements & Data Baselines (`a7cd02bacf9deceac784a1cd98899d7a4602887d`):**
   - **Batch 1 (`01_Requirements_and_Stakeholders/`):** `01`, `02`, `03`, `16`, `Batch1_Final_Verification_Report.md` — `6/6` simulated personas, `6/6` simulated interviews, `24/24` simulated `REQ-SIM-01`–`24` (`E4` & pending).
   - **Batch 2 (`02_Business_Problems_and_Requirements/`):** `04`, `05`, `Batch2_*` — `14` BPs, `18` OPPs, `23` `MAP-*` rows, `52` unique requirements (`0` approved), `22` open questions, `REQ-KPI-03` (`MTBF`) blocked on `4` `MC-04` criteria, `965` COM-verified Excel formulas (`0` errors).
   - **Batch 3 (`03_Data_Requirements/` + `scripts/qa/validate_batch3_remediation.py`):** `06`, `07`, `Batch3_*` — `30` sources (`SRC-01`–`30`), `195` active `SMAP` rows (`SMAP-001`–`197` with `SMAP-123` & `SMAP-125` retired), `174` field requirements (`FLD-001`–`174`: `130` DDL + `15` view + `14` proposed extensions + `9` deferred + `6` unknown), `48` unmixed validation rules across `9` canonical categories, `130/130` 3-way column parity, `52/52` traceability synced (`0` drift), `2,545` COM formulas (`0` errors), and **`91/91` QA checks PASS** (historical checkpoint hashes preserved untouched).

---

## 4. Stage-by-Stage Status Tracker (Track 1 — Authoritative)

| Stage | Name | Status | Prerequisites Met? | Current Scope & Blockers |
|---|---|---|---|---|
| **Stage 1** | Research & Business Understanding | `COMPLETE` | Yes | Public/registry baseline + Batch 1 simulated personas (`E4`); `REM-DOC-01`/`02` preserved. |
| **Stage 2** | Data Inventory & Readiness Assessment | `COMPLETE` | Yes | `MC-01`–`MC-06` `PENDING`; `0` internal files received; Batches 2 & 3 complete (`0` reqs approved). |
| **Stage 3A** | Minimum Viable Database Architecture (`PROPOSED`) | `COMPLETE (Technical Validation PASS)` | Yes (Workstream A) | PG `16.14` (`ISS-3A-03`) closed (`14` tables, `130` cols, `17/17` groups); least-privilege `ROLE`s (`REM-TECH-01`), Stage 3B calibration & upstream errata (`REM-TECH-02`, DD/ERD/PM typos) remain pending/deferred. |
| **Stage 3B** | Management Validation & Schema Finalisation | **`BLOCKED`** | **No** | Walkthrough package ready; execution strictly `BLOCKED` (`1 MET`, `4 PARTIAL`, `5 NOT MET` — `MC-01`–`MC-06`, pilot mandate, Data Owner release, `0` samples). |
| **Stage 4** | Data Engineering & ETL Pipeline | `NOT STARTED` | **No** | Blocked on Stage 3B sign-off & `MC-03` systems (`T01`–`T07`); Batch 4 Slices 2–3 prepared isolated DDL & gatekeeper CLI only. |
| **Stage 5** | Business Intelligence & Dashboards | `NOT STARTED` | **No** | Blocked on Stage 4 curated data & `MC-02`/`MC-04` KPI sign-off; Batch 4 Slice 4 prepared pre-validation KPI spec only (`DEC-024`; `0/9` approved). |
| **Stage 6** | Advanced Analytics & Data Science | `NOT STARTED` | **No** | Blocked on linked historical data (`PM14` PLC telemetry deferred per `DEC-006`). |
| **Stage 7** | Business Impact & Pilot Validation | `NOT STARTED` | **No** | Blocked on Stage 5/6 deployment & `MC-05` sponsor evaluation. |
| **Stage 8** | Management Proposal & Executive Presentation | `NOT STARTED` | **No** | Pending verified Stage 7 pilot outcomes. |
| **Stage 9** | Group-Wide Expansion | `NOT STARTED` | **No** | Blocked on APE pilot success & `MC-01` (`APT`, `MAH`, disputed entities excluded). |

---

## 5. Batch 4 Approved Scope & Current Execution Position (`DEC-020`)

Batch 4 comprises **four sequential Workstream A preparation slices** using existing directories (`DEC-020` approved scope only — **not** approval of business requirements or Stage 3B):

1. **Slice 1 — Project Management & Governance Synchronisation:** **`ACCEPTED & COMPLETED (Closed 2026-12-03 — DEC-021; commit `5ea69bbed1455c8bdb0ed134ed68d873d54231de`)`** *(Reconciled under Gate 1 Option B `2026-12-04` via [Batch4_Slice1_Final_Verification_Report.md](file:///D:/AureoleBI/00_Project_Management/Batch4_Slice1_Final_Verification_Report.md): **`139/139`** PM QA PASS incl. live Excel `16.0` COM `B25:B30` — historically `137/137` pre-`DEC-021` & `124/124` pre-remediation — `91/91` Batch 3 QA PASS, `208/208` baseline hashes intact).*
2. **Slice 2 — Proposed PostgreSQL Staging & RBAC SQL Extensions (`REM-TECH-01`, `EXT-01/02`):** **`ACCEPTED & CLOSED (2026-12-05 — DEC-022; commit `b161c69092d2ee690fa6ad2414ea6407af5449bb`)`** *(Isolated PG `16.14` dev validation PASS: `14/14` test matrix, `9/9` drift probes, `17/17` Stage 3A non-regression, `11/11` zero-count catalog security invariants, and `ape_etl_writer` trigger/ACL checks; `Database_Schema.sql` `v2.0` untouched; shared/prod deploy blocked pending `Gate 8`).*
3. **Slice 3 — Pre-Ingestion Export Receipt & PII Gatekeeper CLI (`Stage 3B Steps 2 & 5`):** **`ACCEPTED & CLOSED (2026-12-05 — DEC-023; commit `6709d34858d861657f34b28e308bf9898e5af4fb`)`** *(Synchronized `DEC-022` closure `61473e064caa525ba4104a6246913602302635fe` + [Batch4_Slice3_Final_Security_Audit_Report.md](file:///D:/AureoleBI/00_Project_Management/Batch4_Slice3_Final_Security_Audit_Report.md); `AUD-01`–`07` & `NEW-01`–`03` fixed, `62/62` `pytest`, pre-commit `17/17` CLI matrix, `91/91` Batch 3 QA, `149/149` PM QA, `10/10` protected hashes unchanged; synthetic only — `PM11`/`PM12` rejected absent `SCR`, Stage 3B `BLOCKED`).*
4. **Slice 4 — Proposed Pre-Validation KPI & Analytical Specification (`REQ-KPI-01`–`09`):** **`ACCEPTED & CLOSED (2026-12-05 — DEC-024; commit `10d5d9c155a86996035458ea1429e4c46554454b`, parent `42cf4942b908edb7f8244053cd0d057330ed8da0`)`** *(Exact 5 deliverables: [Batch4_Slice4_Verification_and_Audit_Report.md](file:///D:/AureoleBI/00_Project_Management/Batch4_Slice4_Verification_and_Audit_Report.md), [Batch4_Slice4_KPI_Spec_Registry.json](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Batch4_Slice4_KPI_Spec_Registry.json), [Batch4_Slice4_PreValidation_KPI_Specification.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Batch4_Slice4_PreValidation_KPI_Specification.md), [03_PreValidation_KPI_Reconciliation_Contracts.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/03_PreValidation_KPI_Reconciliation_Contracts.sql), and [validate_slice4_kpi_spec.py](file:///D:/AureoleBI/scripts/qa/validate_slice4_kpi_spec.py). Post-commit verification: `148/148` Slice 4 QA, `11/11` adversarial `--self-test`, `155/155` PM consistency incl. Excel COM `B25:B30`, `91/91` Batch 3 QA, `62/62` `pytest` [4 expected ZIP warnings], `10/10` protected baseline hashes + Slice 2 SQL unchanged; plus pre-commit isolated PG `16.14` SQL run `13/13` contract blocks [`17` `SELECT`s] + `4/4` negative `ape_bi_reader` RBAC checks on synthetic rows. Preserves `7` `PROPOSED — TECHNICAL SPEC ONLY`, `REQ-KPI-03` [`MTBF`] = `BLOCKED — PENDING DEFINITION` [`0` SQL], and `REQ-KPI-09` = `CONDITIONAL TIER 2` disabled pending `PM12` & `SCR` while retaining `quantity` and `line_cost_inr` per `DEC-023`; Slice 4 closure does **not** approve any KPI [`0/9` approved]; Stage 3B `BLOCKED`, Stage 5 `NOT STARTED`, zero real APE data, production deployment, or Git push).*

---

## 6. Management Confirmations & Outstanding Blockers

| ID | Confirmation Item | Target Scope | Current Status |
|---|---|---|---|
| **MC-01** | Group legal-entity ownership & isolation boundaries | Group / APE vs `APT`, `MAH`, `Adyukta`, `Mackea`, `Horus` | **`PENDING MANAGEMENT RESPONSE`** |
| **MC-02** | Formal APE AMC programme & service-ticket / call-logging rules | APE Operations & Service | **`PENDING MANAGEMENT RESPONSE`** |
| **MC-03** | Exact ERP, accounting & operational software (`T01`–`T07`) per entity | Group Finance / IT / APE | **`PENDING MANAGEMENT RESPONSE`** |
| **MC-04** | Formal APE Service Operations Pilot #1 mandate & `4` `MTBF` criteria | MD / APE Leadership | **`PENDING MANAGEMENT RESPONSE`** |
| **MC-05** | Named internal Management Sponsor | Group Executive | **`PENDING MANAGEMENT RESPONSE`** |
| **MC-06** | Authorised Data Owner(s) & offline anonymisation release authority | Legal / Ops / Data Owner | **`PENDING MANAGEMENT RESPONSE`** |

- **Initial Data Requests (`0` Files Received; Track 1 Onboarding Commit `a8e39d2b92b265b7bde9b4d6719b4616656a8d25`):** `PM01` (Installed Base), `PM06` (Service Tickets), `PM05` (AMC Register), and documentary `PM04` (Warranty Terms) all remain `PENDING MANAGEMENT AUTHORISATION`; optional/excluded sets (`PM11`, `PM12`, `M01`–`M18`, `I01`–`I14`) require a separate formal `SCR`.

---

## 7. Complete Workspace Inventory (`Track 1` & `Track 2`)

- `00_Project_Management/` — `Project_Charter.md`, `Project_Status.md`, `Decision_Log.md` (`DEC-001`–`025`), `Master_Roadmap.xlsx`, `Remaining_Work_Register.md`, `Immediate_Execution_Summary.md`, `Management_Walkthrough_Guide.md`, `Management_Meeting_Agenda.md`, `Stakeholder_Responsibility_Matrix.md`, `Workspace_Inspection_Report.md`, `Batch4_Slice1_QA_Report.md` *(Slice 1)*, `Batch4_Slice1_Final_Verification_Report.md` *(Slice 1 Acceptance)*, `Batch4_Slice3_Final_Security_Audit_Report.md` *(Slice 3 Audit)*, `Batch4_Slice4_Verification_and_Audit_Report.md` *(Slice 4 Audit)*, & `archive/`
- `01_Requirements_and_Stakeholders/` — Batch 1 deliverables `01`, `02`, `03`, `16`, & `Batch1_Final_Verification_Report.md`
- `02_Business_Problems_and_Requirements/` — Batch 2 deliverables `04`, `05`, `Batch2_QA_Report.md`, `Batch2_Independent_Audit_Report.md`, `Batch2_Final_Correction_Report.md`
- `02_Data_Readiness/` — `Management_Confirmation_Request.md`, `Initial_Data_Request_Checklist.xlsx`, `Data_Collection_Execution_Guide.md`, `Data_Collection_Tracker.xlsx`, `Data_Governance_and_Anonymisation_Checklist.md`, `Data_Request_Communication_Templates.md`, `Batch4_MC_Confirmation_Register.md`, `Batch4_PM_Data_Request_Package.md` *(Track 1 Onboarding)*, & `Stage_3B_Specifications/` (`PM01`, `PM04`, `PM05`, `PM06`)
- `03_Database_Architecture/` — `SQL/` (`Database_Schema.sql` v2.0, `02_Staging_and_RBAC_Extensions.sql` *(Slice 2)*, `03_PreValidation_KPI_Reconciliation_Contracts.sql` *(Slice 4)*, `PostgreSQL_Validation_Test_Suite.sql`), `Data_Dictionary/Data_Dictionary.xlsx`, `ERD/Database_ERD.mmd`, `Documentation/` (incl. `Batch4_Slice4_PreValidation_KPI_Specification.md` & `Batch4_Slice4_KPI_Spec_Registry.json` *(Slice 4)*), `Validation/` (`PostgreSQL_16_Validation_Report.md`, `PostgreSQL_Supplemental_Validation_Tests.sql`, `Slice2_Implementation_and_Test_Report.md`, `Slice2_Independent_DB_Verification_Report.md`, `Slice2_SHA256_Manifest.md`, `Slice2_SQL_Execution_Log.md`, `Slice2_Staging_and_RBAC_Tests.sql`), `Stage_3B_Preparation/` (workflows, checklists, readiness reports, 6 Templates A–F), & `archive/`
- `03_Data_Requirements/` — Batch 3 deliverables `06`, `07`, `Batch3_QA_Report.md`, `Batch3_Independent_Audit_Report.md`, `Batch3_Correction_Report.md`
- `docs/` & `source_docs/` — Stage 1/2 registers, opportunity matrix, data inventory/readiness reports, & recovered `6/6` Research Pack
- `scripts/qa/` — `validate_batch3_remediation.py` (`91/91` Batch 3 QA), `validate_pm_consistency.py` *(Slice 1/DEC-022/DEC-023/DEC-024)*, & `validate_slice4_kpi_spec.py` *(Slice 4 Closed `10d5d9c`: `148/148` QA + `11/11` self-test)*; `scripts/ingestion/` *(Slice 3 Gatekeeper — Closed `6709d34`)*
- `AureoleBI_Project_Handover/` — Track 2 isolated synthetic sandbox (`DEC-016` / `DEC-017` quarantined)
