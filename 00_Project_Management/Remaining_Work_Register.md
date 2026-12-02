# Aureole Group BI & Data Science Initiative — Updated Remaining Work Register

- **Date:** `2026-12-02`
- **Authoritative Track:** Track 1 (APE Pilot Initiative)
- **Stage 3A Status:** **`COMPLETE (Technical Validation — PostgreSQL 16.14 PASS; ISS-3A-03 = CLOSED)`**
- **Stage 3B Status:** **`BLOCKED`** *(Pending `MC-01`–`MC-06` and authorised sample inputs)*
- **Overall Initiative Status:** **NOT COMPLETE** — Stages 4–9 have not started.

---

## 1. Open Technical, Preparation & Artifact Items (Workstream A / Pre-Production)

| Item ID | Category | Description | Current Status | Blocking Dependency | Next Action |
|---|---|---|---|---|---|
| **`REM-TECH-01`** | Database Security | Configure least-privilege PostgreSQL `ROLE`s (`ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader`) per [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md). | `OPEN` | Before shared/production deployment (`CP-01`) | Execute role-grant script cleanly upon Stage 3B/4 DB provisioning. |
| **`REM-TECH-02`** | PostgreSQL Test Suite Header Hygiene | `PostgreSQL_Validation_Test_Suite.sql` line 4 comment says `(PG-T01 through PG-T16)` whereas implemented blocks cover `PG-T01`–`PG-T11` (complemented by `PG-S01`–`PG-S06`). | `DOCUMENTED` (Non-Blocking) | Optional cleanup during Stage 3B DDL revision (`Updated_Database_Schema.sql`) | Keep transparent note in `PostgreSQL_16_Validation_Report.md`; consolidate if DDL updates in Stage 3B. |
| **`REM-DOC-01`** | Research Pack Artifact (`AV-03`) | Local copy of `Aureole_Process_Equipment.pdf` (`AV-03`) referenced in Research Pack has not been archived under `source_docs/`. | `OPEN` (`LOW`) | External/manual download if needed | Optional Stage 3B/5 documentation completion. |
| **`REM-DOC-02`** | Historical Stage 1 Originals (`ISS-3A-07`) | `aureole_stage1_report.md` and `data_requirement_.docx` were absent on disk; `6/6` Research Pack source files recovered cleanly (`RECOVERY_STATUS.md`). | `UNAVAILABLE` (Not Fabricated) | External supply only | Preserve honest `UNAVAILABLE` status unless user provides originals. |

---

## 2. Blocked Management & Data Onboarding Gates (Workstream B)

| Item ID | Gate / Deliverable | Current Status | Target Owner Role | Reference |
|---|---|---|---|---|
| **`MC-01`–`MC-06`** | All 6 Management Confirmations (entity boundaries, AMC/ticket process, ERP systems, APE Pilot #1 mandate, Sponsor, Data Owner) | **`PENDING MANAGEMENT RESPONSE`** | MD / Company Secretary / APE Ops & Finance Leads *(Proposed)* | [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md) & [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx) |
| **`PM01`, `PM06`, `PM05`** | 20–50 row pre-anonymised sample extracts for Installed Base, Service Tickets, and AMC Register | **`PENDING MANAGEMENT AUTHORISATION`** | Equipment / Service / AMC Data Owners *(Proposed)* | [Data_Collection_Execution_Guide.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Execution_Guide.md) & [Data_Request_Communication_Templates.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Request_Communication_Templates.md) |
| **`PM04`** | Documentary Warranty Terms & Policy rules (clarifying unknown storage format) | **`PENDING MANAGEMENT AUTHORISATION`** | APE Sales Head / Service Management *(Proposed)* | [PM04_Warranty_Document_Extraction_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM04_Warranty_Document_Extraction_Checklist.md) |
| **`PM11`, `PM12`** | Supplementary Tier 2 engineer assignment TA/DA & spare-parts usage extracts | **`PENDING MC-03 / MC-06`** | Service Coordinator / Stores Lead *(Proposed)* | [Initial_Data_Request_Checklist.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Initial_Data_Request_Checklist.xlsx) |
| **Walkthrough & Tracking** | Execute 40-min Management Walkthrough, confirm proposed stakeholder roles, and track gates/actions in unified 4-sheet workbook (avoids duplicate action workbooks) | **`PREPARED / READY FOR WALKTHROUGH`** | BI Team + Management Sponsor *(Proposed)* | [Management_Walkthrough_Guide.md](file:///D:/AureoleBI/00_Project_Management/Management_Walkthrough_Guide.md), [Management_Meeting_Agenda.md](file:///D:/AureoleBI/00_Project_Management/Management_Meeting_Agenda.md), [Stakeholder_Responsibility_Matrix.md](file:///D:/AureoleBI/00_Project_Management/Stakeholder_Responsibility_Matrix.md) |

---

## 3. Downstream Initiative Roadmap (Blocked Beyond Stage 3A)

| Stage | Scope & Remaining Work | Status | Prerequisite Gate |
|---|---|---|---|
| **Stage 3B** | Execute 14-step Stage 3B workflow on real anonymised samples: provenance/PII verify, profile data, empirically map 130 cols in `Source_to_Target_Mapping.xlsx`, resolve `BA-01`–`BA-08` & `UNRESOLVED_BUSINESS_DEF` cols, raise `SCR`s, sign off `Stage_3B_Validation_Report.md`. | **`BLOCKED`** | All 10 criteria in [Stage_3B_Readiness_Checklist.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Readiness_Checklist.md) |
| **Stage 4** | Build repeatable ETL pipelines (`T01`–`T07` connectors per `MC-03`), staging DQ quarantine rules, automated PII scrubbing, idempotent upserts, and historical backfill into `ape_service`. | **`NOT STARTED`** | Stage 3B Sign-Off |
| **Stage 5** | Validate `KPI_Dictionary.xlsx` and deliver Power BI semantic model + dashboards (Executive, Fleet Health, Service Operations, Warranty/AMC Margin, Spare Parts). | **`NOT STARTED`** | Stage 4 Curated Data Layer |
| **Stage 6** | Reliability analysis (MTBF/Weibull, Pareto failure modes) + conditional predictive maintenance (**only if** `MC-02` confirms `PM14` PLC telemetry history). | **`NOT STARTED`** | Stage 4/5 + `MC-02` (`PM14`) |
| **Stage 7** | Pilot baseline measurement, KPI impact evaluation, and Sponsor business-impact review (`MC-05`). | **`NOT STARTED`** | Stage 5/6 Pilot Live |
| **Stage 8** | Final Executive Proposal, presentation, and ROI business case built strictly from verified pilot outcomes (zero synthetic Track 2 figures). | **`NOT STARTED`** | Stage 7 Sign-Off |
| **Stage 9** | Controlled expansion to confirmed sister entities (`APT`, `MAH`, `Auraazion`, etc.) strictly isolated unless approved (`MC-01`, `CP-04`). | **`NOT STARTED`** | Pilot Success + `MC-01` Confirmation |

---

## 4. Strict Dual-Track Boundary Reminder (`DEC-016`)

Track 2 (`AureoleBI_Project_Handover/`, synthetic `aureole_synth` prototype with 29 tables and fictional packaging machinery) remains strictly quarantined from all Stage 3B–9 deliverables above. Never import synthetic records into `ape_service` or copy sandbox ROI/descriptions into Track 1.
