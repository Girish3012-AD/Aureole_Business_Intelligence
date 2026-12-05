# Workstream A — Phase 1 Source & Environment Discovery Report

**Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`  
**Date:** `2026-12-05`  
**Repository:** `D:\AureoleBI` (`main` @ `d8f0a1edcdfd9f2e9681d0de42da51ea38798318`, clean working tree synchronized `0/0` with `origin/main`)  
**Isolation Guarantee:** Read-only discovery completed with zero mutations to Track 1 baselines, Track 1 governance documents, or Track 2 (`AureoleBI_Project_Handover/` / `aureole_synth`).

---

## 1. Repository & Git Verification State

- **Active Branch:** `main`
- **HEAD Commit:** `d8f0a1edcdfd9f2e9681d0de42da51ea38798318` (parent `fade44a31573fa0a60afb32bb4a56fcea962daff`)
- **Remote Sync:** Synchronized `0 0` with `origin/main`
- **Track 1 Authoritative Status (Preserved Unchanged):**
  - `MC-01`–`MC-06`: `PENDING`
  - Real APE source files received: `0`
  - Requirements approved: `0/52` | KPIs approved: `0/9`
  - Stage 3A Technical Validation: `COMPLETE (PostgreSQL 16.14 PASS; ISS-3A-03 closed)`
  - Stage 3B: `BLOCKED` | Stage 5: `NOT STARTED`
  - `PM12` & `PM11`: excluded from automated ingestion scope absent approved `SCR` (`contracts.SCR_AUTHORIZATION_ENABLED = False`)

---

## 2. Located Authoritative Specifications, Schemas & Tooling

| Artifact Area | Verified Files Inspected | Key Findings |
|---|---|---|
| **Stage 3B Source Specs** | `02_Data_Readiness/Stage_3B_Specifications/PM01_Equipment_Master_Specification.md`, `PM04_Warranty_Document_Extraction_Checklist.md`, `PM05_AMC_Register_Specification.md`, `PM06_Service_Tickets_Specification.md` | Priority Tier 1/1B scope locked to `PM01`, `PM04`, `PM05`, `PM06`. `PM04` is documentary policy evidence (not CSV rows), parsed via 9-point checklist. `PM06` lists optional inline `engineer_id` deferred unless `PM11` / Stage 4 route is authorized. |
| **Data Readiness & Governance** | `02_Data_Readiness/Batch4_PM_Data_Request_Package.md`, `Data_Governance_and_Anonymisation_Checklist.md`, `Initial_Data_Request_Checklist.xlsx` | Enforces `CP-01`–`CP-04`, `ANON-01`–`ANON-05`, surrogate key formats (`^CUST_[A-Za-z0-9_-]+$`, `^ENG_[A-Za-z0-9_-]+$`), entity lock `APE`, and least-privilege PG roles (`ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader`). |
| **Workflow & Templates** | `03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Ingestion_Workflow.md`, `Stage_3B_Execution_Procedure.md`, `Stage_3B_Readiness_Checklist.md`, `TEMPLATE_Source_to_Target_Mapping.xlsx`, `TEMPLATE_Dataset_Receipt_Register.xlsx`, `TEMPLATE_Data_Profiling_Report.md`, `TEMPLATE_Data_Quality_Report.md`, `TEMPLATE_Data_Validation_Results.md` | Authoritative 14-step ingestion sequence (`Steps 1–14`), mandatory rollback/reprocessing rules, mass-balance equation (`Source_Rows == Accepted_Inserted + Accepted_Updated + Quarantined_Rows`), and `SYNTHETIC — NOT COMPANY DATA` boundary rule. |
| **Database Schema & RBAC/Staging SQL** | `03_Database_Architecture/SQL/Database_Schema.sql` (`v2.0`), `03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql`, `PostgreSQL_Validation_Test_Suite.sql` | `Database_Schema.sql` (`v2.0`): `14` base tables (`5` `ref_*` + `9` operational), `130` columns, `16` FKs, `38` CHECKs, `15` reporting indexes, `4` `updated_at` triggers, `2` views (`v_equipment_amc_status`, `v_ticket_cost_summary`). `02_Staging_and_RBAC_Extensions.sql`: `staging.ingestion_batch_log` (`21` cols), `staging.dq_quarantine` (`14` cols), audit immutability/lifecycle triggers, and `3` `NOLOGIN` RBAC roles. |
| **Slice 3 Pre-Ingestion Gatekeeper** | `scripts/ingestion/contracts.py`, `receipt_verifier.py`, `pii_scanner.py`, `gatekeeper_cli.py`, `tests/test_gatekeeper_cli.py` | Fail-closed receipt & zero-PII gatekeeper supporting `PM01`, `PM04` (`pdf`/`txt`/`xlsx`/`csv`), `PM05`, `PM06`; blocks `PM11`/`PM12` even with `--approved-scr`; enforces `PERMITTED_FIXTURES_DIR` containment (`D:\AureoleBI\scripts\ingestion\fixtures`); blocks `data/raw`, `data/staging`, `data/processed`; validates XLSX OOXML/ZIP/merged cells & PDF filters/FlateDecode/hex/UTF-16BE. |
| **Requirements Workbooks & QA Suites** | `03_Data_Requirements/06_Enterprise_Data_Source_Inventory.xlsx`, `07_Field_Level_Data_Requirements.xlsx`, `scripts/qa/{validate_pm_consistency.py,validate_slice4_kpi_spec.py,validate_batch3_remediation.py}` | `07` documents `FLD-001`–`FLD-174` and explicitly flags `Audit O-03` spec-vs-DDL overrides plus `staging.*` as proposed extensions. QA scripts enforce untouched `10/10` protected baselines and no `04_Batch_4` folder. |

---

## 3. Environment & Isolation Boundaries Verified

- **Python Runtime:** `Python 3.13.7` with `openpyxl 3.1.5`, `pandas 3.0.5`, `psycopg2 2.9.11`, `pytest 9.1.1`, `PyYAML 6.0.3` (`reportlab`/`pypdf`/`fitz` not installed; pure-Python RFC/PDF `FlateDecode` writer matches `test_gatekeeper_cli.py` design).
- **Track 2 (`AureoleBI_Project_Handover/`):** Verified isolated SQLite synthetic runtime (`aureole_synth.sqlite`) and unexecuted `aureole_synth` Postgres scripts (`ISS-3A-03` open there). Dry-run scripts and databases must never read or write inside `AureoleBI_Project_Handover/`.
- **Prohibited Folders Verified Absent:** No `data/raw/`, `data/staging/`, `data/processed/`, or `04_Batch_4/` directories exist in `D:\AureoleBI`.
- **Docker / PostgreSQL Readiness:** Docker CLI (`29.7.2`) installed; daemon currently stopped. During Phase 7, an ephemeral disposable loopback `postgres:16-alpine` container (`aureole_ape_pg16_dryrun`, bound exclusively to `127.0.0.1`) will be started, initialized cleanly from `Database_Schema.sql` + `02_Staging_and_RBAC_Extensions.sql`, tested with synthetic data only, inspected, and destroyed before clean shutdown.
