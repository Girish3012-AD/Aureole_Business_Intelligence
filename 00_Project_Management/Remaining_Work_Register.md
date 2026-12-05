# Aureole Group BI & Data Science Initiative — Updated Remaining Work Register

- **Date:** `2026-12-05` *(Batch 4, Slice 3 Closure & Slice 4 Authorisation — `DEC-023`)*
- **Authoritative Track:** Track 1 (APE Pilot Initiative — `ape_service` on PostgreSQL `16.14`)
- **Stage 3A Status:** **`COMPLETE (Technical Validation — PostgreSQL 16.14 PASS; ISS-3A-03 = CLOSED)`**
- **Batches 1–3 Status:** **`COMPLETE` (`01`–`07`, `16` + `91/91` QA PASS at `a7cd02b`; `0` approved reqs; `0` company files received)**
- **Stage 3B Status:** **`BLOCKED`** *(`1 MET`, `4 PARTIAL`, `5 NOT MET` — Pending `MC-01`–`MC-06` and authorised sample inputs)*
- **Batch 4 Status:** **`APPROVED SCOPE (Slices 1–4 Sequential Workstream A Prep — DEC-020 / DEC-021 / DEC-022 / DEC-023)`** | **`Slices 1–3` Accepted & Closed** | **`Slice 4` Approved Scope — Authorized to Start**
- **Overall Initiative Status:** **NOT COMPLETE** — Real-data ingestion has `NOT STARTED`; Stages 4–9 have `NOT STARTED`; zero dashboard implementation, zero production/shared DB deployment, and zero Git push authorised.

---

## 1. Open Technical, Preparation, Errata & Artifact Items (Workstream A)

| Item ID | Category | Description | Current Status | Blocking Dependency | Next Action |
|---|---|---|---|---|---|
| **`REM-TECH-01`** | Database Security (`Gate 8`) | Configure least-privilege PostgreSQL `ROLE`s (`ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader`; `0` `PUBLIC` grants) per [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md). | **`OPEN (Dev PG 16.14 PASS — Slice 2; Shared/Prod Gate 8 PENDING)`** | Batch 4 `Slice 2` isolated PG `16.14` DDL accepted (`b161c69092d2ee690fa6ad2414ea6407af5449bb`) + IT DBA / `Gate 8` before shared/prod deploy (`CP-01`) | Slice 2 standalone RBAC SQL extension validated & closed on isolated PG `16.14`; deploy to shared/prod env only after `Gate 8` sign-off. |
| **`REM-TECH-02`** | Upstream Errata (`DEFERRED`) | `PostgreSQL_Validation_Test_Suite.sql` line 4 comment states `(PG-T01 through PG-T16)` whereas implemented blocks are `PG-T01`–`PG-T11` + supplemental `PG-S01`–`PG-S06`; plus documented upstream alignment notes in `Batch1` & `07!Data_Dictionary_Alignment` (`Data_Dictionary.xlsx!Views_Summary` `18` vs `22` cols, `Database_ERD.mmd` `125` vs `130` attrs, `PM01`/`PM06` `VARCHAR` typos). | **`DOCUMENTED — DEFERRED`** (`DEC-020`) | Deferred until Stage 3B `Updated_*` revision cycle (`Updated_Database_Schema.sql` / `SCR`) | Preserve untouched per `DEC-020`; reconcile cleanly when Stage 3B `SCR`s unlock. |
| **`REM-DOC-01`** | Research Pack Artifact (`AV-03`) | Local copy of `Aureole_Process_Equipment.pdf` (`AV-03`) referenced in Research Pack is not yet archived under `source_docs/`. | **`OPEN`** (`LOW`) | External/manual download if needed | Optional archival without delaying Workstream A prep. |
| **`REM-DOC-02`** | Historical Stage 1 Originals (`ISS-3A-07`) | `aureole_stage1_report.md` and `data_requirement_.docx` were absent on disk; `6/6` Research Pack source files recovered cleanly (`RECOVERY_STATUS.md`). | **`UNAVAILABLE`** (Not Fabricated) | External user supply only | Preserve honest `UNAVAILABLE` status unless originals are supplied. |
| **`EXT-01` / `EXT-02`** | Proposed Staging DDL (`VR-STG-01`/`02`) | `staging.dq_quarantine` (`FLD-146`–`150`) and `staging.ingestion_batch_log` (`FLD-151`–`155`) from `Stage_3B_Ingestion_Workflow.md` Steps 2, 8, 10, 12 do **not** yet exist in `Database_Schema.sql` (`v2.0`). | **`PROPOSED — NOT IN PG DDL V2 (Slice 2 Dev Validated)`** | `Batch 4 - Slice 2` isolated PG `16.14` extension accepted (`b161c69092d2ee690fa6ad2414ea6407af5449bb`) + Stage 3B `SCR` promotion | Standalone non-invasive SQL extension validated & closed in `Slice 2`; promote into base schema only after Stage 3B `SCR` approval. |

---

## 2. Batch 4 Sequential Workstream A Implementation Slices (`DEC-020`)

*(Scope approved `2026-12-03` under `DEC-020`. Sequential execution with mandatory user review between slices; approval does **NOT** approve business requirements or unblock Stage 3B.)*

| Slice ID | Target Scope & Authorised Deliverables | Category | Current Status | Sequential Gate & Constraints |
|---|---|---|---|---|
| **`B4-SLICE-1` (`Slice 1`)** | **PM & Governance Synchronisation:** Update `Master_Roadmap.xlsx`, `Project_Status.md`, `Remaining_Work_Register.md`, `Decision_Log.md` (`DEC-020` / `DEC-021`) + create `scripts/qa/validate_pm_consistency.py`, `00_Project_Management/Batch4_Slice1_QA_Report.md`, & [Batch4_Slice1_Final_Verification_Report.md](file:///D:/AureoleBI/00_Project_Management/Batch4_Slice1_Final_Verification_Report.md). | Governance & Docs | **`ACCEPTED & COMPLETED (Closed 2026-12-03 — 139/139 Reconciled QA PASS; 137/137 pre-DEC-021; 124/124 historical; commit `5ea69bbed1455c8bdb0ed134ed68d873d54231de`)`** | Existing folders only; `91/91` Batch 3 PASS, `208/208` protected hashes unchanged, `Database_Schema.sql` `v2.0` untouched. |
| **`B4-SLICE-2` (`Slice 2`)** | **Proposed Staging & RBAC SQL Extensions (`REM-TECH-01`, `EXT-01/02`):** Standalone staging DDL (`staging.dq_quarantine`, `staging.ingestion_batch_log`) + least-privilege `ROLE` grants + isolated PostgreSQL `16.14` test suite. | Database Arch & Testing | **`ACCEPTED & CLOSED (2026-12-05 — DEC-022; commit `b161c69092d2ee690fa6ad2414ea6407af5449bb`)`** | Isolated PG `16.14` only (`14/14` matrix, `9/9` drift probes, `17/17` Stage 3A non-regression, `11/11` zero-count catalog invariants PASS); `Database_Schema.sql` `v2.0` untouched; Track 1 onboarding package committed (`a8e39d2b92b265b7bde9b4d6719b4616656a8d25`); no prod DB deploy. |
| **`B4-SLICE-3` (`Slice 3`)** | **Pre-Ingestion Receipt & PII Gatekeeper Utility:** Automated `SHA-256` receipt verifier, `^CUST_*`/`^ENG_*` surrogate validator, `ANON-01`–`05` PII scanner & synthetic fixture QA tests (`Stage 3B Steps 2 & 5`). | Data Engineering & Testing | **`ACCEPTED & CLOSED (2026-12-05 — DEC-023; commit `6709d34858d861657f34b28e308bf9898e5af4fb`)`** | `DEC-022` closure `61473e064caa525ba4104a6246913602302635fe` + [Batch4_Slice3_Final_Security_Audit_Report.md](file:///D:/AureoleBI/00_Project_Management/Batch4_Slice3_Final_Security_Audit_Report.md) (`AUD-01`–`07` & `NEW-01`–`03` fixed, `62/62` `pytest`, pre-commit `17/17` CLI matrix, `91/91` Batch 3, `149/149` PM QA, `10/10` hashes unchanged); strictly Track 1 (`PM01`, `PM04`, `PM05`, `PM06` — `PM11`/`PM12` rejected absent `SCR`); synthetic only (`0` real company files). |
| **`B4-SLICE-4` (`Slice 4`)** | **Proposed Pre-Validation KPI & Analytical Specification:** Bridge `05!KPI_Requirements` (`REQ-KPI-01`–`09`; `REQ-KPI-09` retains `quantity` & `line_cost_inr` as source fields for reconciliation & validation) & SQL views (`ISS-3A-04/06`) + structural QA validator, while isolating `MC-02`/`MC-04`-blocked metrics (`MTBF` 4 criteria, SLA calendar, GST). | Governance & BI Prep | **`APPROVED SCOPE — AUTHORIZED TO START (Authorized 2026-12-05 — DEC-023)`** | Limited strictly to pre-validation KPI spec & structural QA scope (`DEC-023`). Zero dashboard builds, zero unconfirmed formulas (`MTBF`, SLA, GST held `BLOCKED`), `0/9` KPIs approved; `MC-01`–`06` `PENDING`, Stage 3B `BLOCKED`. |

---

## 3. Blocked Management & Data Onboarding Gates (Workstream B)

All items below remain strictly **`PENDING`** / **`BLOCKED`** (`0` confirmed, `0` files received, `0/52` requirements approved, `SMAP-123` & `SMAP-125` permanently retired):

| Item ID | Gate / Deliverable | Current Status | Target Owner Role *(Proposed)* | Reference |
|---|---|---|---|---|
| **`MC-01`–`MC-06`** | Entity boundaries (`MC-01`), AMC/service workflow (`MC-02`), ERP/systems `T01`–`T07` (`MC-03`), Pilot #1 mandate & 4 `MTBF` criteria (`MC-04`), Sponsor (`MC-05`), Authorised Data Owner & transfer (`MC-06`). | **`PENDING MANAGEMENT RESPONSE`** (`0/6`) | MD / Company Sec / APE Ops & Finance Leads *(Unconfirmed)* | [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md) & [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx) |
| **`PM01`, `PM06`, `PM05`** | 20–50 row pre-anonymised sample extracts for Installed Base (`DS-APE-01`), Service Tickets (`DS-APE-02`), and AMC Register (`DS-APE-03`). | **`PENDING MANAGEMENT AUTHORISATION`** (`0` received) | Equipment / Service / AMC Data Owners *(Unconfirmed)* | [Data_Collection_Execution_Guide.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Execution_Guide.md) |
| **`PM04`** | Documentary Warranty Terms & Policy rules (**documentary evidence only**, not 20–50 CSV rows). | **`PENDING MANAGEMENT AUTHORISATION`** (`0` received) | APE Sales Head / Service Leadership *(Unconfirmed)* | [PM04_Warranty_Document_Extraction_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM04_Warranty_Document_Extraction_Checklist.md) |
| **`PM11`, `PM12`** | Supplementary Tier 2 engineer travel/assignments & spare-parts usage extracts. | **`PENDING MC-03 / MC-06 (Optional Tier 2)`** (`0` received) | Service Coordinator / Stores Lead *(Unconfirmed)* | [Initial_Data_Request_Checklist.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Initial_Data_Request_Checklist.xlsx) |
| **`Gate 1`–`Gate 10` (`ACT-01`–`ACT-14`)** | 10-Point Stage 3B Entry Gates (`1 MET` [Gate 9], `4 PARTIAL` [Gates 4, 6, 7, 8], `5 NOT MET` [Gates 1, 2, 3, 5, 10]) & `14` Walkthrough/Collection Actions (`0/14` done). | **`STAGE 3B BLOCKED`** | BI Team + Management Sponsor *(Proposed)* | [Stage_3B_Readiness_Checklist.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Readiness_Checklist.md) & [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx) |
| **`EXT-03`–`EXT-10`** | Conditional View CTE counts (`EXT-03`), Stage 4 SLA durations (`EXT-04`), Stage 6 deferred `PM14` `plc_cycle_logs` (`EXT-05`, `21 CFR Part 11` NDA scoping — **not certification**), blanket AMCs (`EXT-06`), visit labour (`EXT-07`), fault attribution (`EXT-08`), `MTBF` (`EXT-09`), GST/warranty start (`EXT-10`). | **`DEFERRED / BLOCKED ON MC-* & SAMPLES`** | Mgmt Sponsor + Process Owner (`MC-02`/`MC-04`) | [07_Field_Level_Data_Requirements.xlsx](file:///D:/AureoleBI/03_Data_Requirements/07_Field_Level_Data_Requirements.xlsx) (`Proposed_Schema_Extensions`) |

---

## 4. Downstream Initiative Roadmap (Not Started — Behind Stage 3B & Batch 4)

| Stage | Scope & Remaining Work | Status | Prerequisite Gate |
|---|---|---|---|
| **Stage 3B** | Execute 14-step `Stage_3B_Ingestion_Workflow.md` on real anonymised samples: provenance/PII verify, profile data, empirically map 130 cols in `Source_to_Target_Mapping.xlsx`, resolve `BA-01`–`BA-08` & `UNRESOLVED_BUSINESS_DEF` cols, raise `SCR`s, sign off `Stage_3B_Validation_Report.md`. | **`BLOCKED`** | All mandatory gates in [Stage_3B_Readiness_Checklist.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Readiness_Checklist.md) (`Gates 1–5, 7–10`) |
| **Stage 4** | Build repeatable ETL pipelines (`T01`–`T07` connectors per `MC-03`), staging DQ quarantine rules, automated PII scrubbing, idempotent upserts, and historical backfill into `ape_service`. | **`NOT STARTED`** | Stage 3B Sign-Off |
| **Stage 5** | Validate `KPI_Dictionary.xlsx` and deliver FastAPI/React or Power BI semantic model + dashboards (Executive, Fleet Health, Service Operations, Warranty/AMC Margin, Spare Parts). | **`NOT STARTED`** | Stage 4 Curated Data Layer + `MC-02`/`04` KPI sign-off |
| **Stage 6** | Reliability analysis (`MTBF`/Weibull, Pareto failure modes) + conditional predictive maintenance (**only if** `MC-02` & Client NDA confirm `PM14` PLC telemetry). | **`NOT STARTED`** | Stage 4/5 + `MC-02`/`MC-04` (`PM14`) |
| **Stage 7** | Pilot baseline measurement, KPI impact evaluation, and Sponsor business-impact review (`MC-05`). | **`NOT STARTED`** | Stage 5/6 Pilot Live |
| **Stage 8** | Final Executive Proposal, presentation, and ROI business case built strictly from verified pilot outcomes (zero synthetic Track 2 figures). | **`NOT STARTED`** | Stage 7 Sign-Off |
| **Stage 9** | Controlled expansion to confirmed sister entities (`APT`, `MAH`, `Auraazion`, etc.) strictly isolated unless approved (`MC-01`, `CP-04`). | **`NOT STARTED`** | Pilot Success + `MC-01` Confirmation |

---

## 5. Track 2 Isolated Historical Sandbox Caveats (`DEC-016` / `DEC-017`)

Track 2 (`AureoleBI_Project_Handover/`, `aureole_synth`: `29` tables, `208` cols, `14,861` synthetic records, `1,107` defects, `14,792` SQLite loaded, `69` quarantined, `12` KPI queries, `15/15` SQLite tests, `88/88` manifest hashes at historical checkpoint `03d911a`) remains **strictly quarantined** and **non-authoritative**. The following historical Track 2 sandbox caveats remain **UNRESOLVED** unless separately remediated inside Track 2 (zero Track 2 changes are authorised under Batch 4):

1. **`T2-CAV-01` (`PG DDL Unexecuted`):** `04_DATABASE/schema/` PostgreSQL scripts (`01_schema_postgres.sql`, `02_views_functions_triggers_postgres.sql`) remain unexecuted against PostgreSQL; SQLite validation does **not** prove PostgreSQL compatibility (`SYNTHETIC_SANDBOX_VALIDATION_REPORT.md` Step 8).
2. **`T2-CAV-02` (`SQLite Portability & Persisted Layers`):** Sandbox analytics/ETL rely on SQLite behavior (`julianday()` date math) and persisted raw/staging/curated incremental watermarks remain incomplete (`FINAL_NEXT_ACTION_PLAN.md` #5).
3. **`T2-CAV-03` (`Dashboard Browser, Formula Cache & Manifest Caveats`):** Static HTML dashboard (`management_dashboard.html`) has not been visually verified in a live browser (`SYNTHETIC_SANDBOX_VALIDATION_REPORT.md` Step 4); historical Excel workbook formula-cache limitations and excluded runtime-log manifest exclusions (`_runtime/`, `FILE_MANIFEST.xlsx` exclusion note in `tools/final_audit.py`) remain historical sandbox limitations.

**Non-Negotiable Rule:** Never import synthetic Track 2 data into `ape_service` (`Track 1`), never use Track 2 KPIs/ROI as Aureole business estimates, and preserve `SMAP-123` & `SMAP-125` retired without reuse.
