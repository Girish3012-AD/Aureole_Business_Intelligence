# Aureole Process Equipment (APE) — Stage 3B Real-Data Ingestion Workflow

- **Status:** `PREPARATION SPECIFICATION ONLY — DO NOT EXECUTE UNTIL STAGE 3B IS UNBLOCKED`
- **Target Environment:** Isolated APE Development Database (`aureole_ape_dev`, PostgreSQL `16.14`, schema `ape_service` + `staging`)
- **Related Governance:** [Stage_3B_Readiness_Checklist.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Readiness_Checklist.md) | [Data_Import_Strategy.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Import_Strategy.md) | [Stage_3B_Execution_Procedure.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Execution_Procedure.md)
- **Date:** `2026-12-02`

> [!IMPORTANT]
> This workflow defines the end-to-end onboarding pipeline for **real, authorised, pre-anonymised APE exports**. Never run this workflow on fabricated records or Track 2 synthetic sandbox datasets (`AureoleBI_Project_Handover/`).

---

## 1. End-to-End 14-Step Ingestion Pipeline

| Step | Stage Name | Detailed Control Action | Primary Artifact / Database Layer | Gate / Failure Handling |
|---|---|---|---|---|
| **1** | **Receive Authorised Source Exports** | Receive 20–50 row pre-anonymised pilot samples (`PM01`, `PM06`, `PM05`, plus optional `PM11`/`PM12`) and documentary policy (`PM04`) via approved secure transfer from Data Owner (`MC-06`). | Restricted landing path (`data/raw/`, git-ignored) | Reject any unapproved transfer or synthetic data mix (`DEC-016`). |
| **2** | **Record File Provenance & Receipt Details** | Assign deterministic `batch_id` (`BATCH_YYYYMMDD_NNN`), compute exact `SHA-256` checksum, log filename, file size, source system (`MC-03`), received timestamp, and row/column counts. | `Dataset_Receipt_Register.xlsx` (instantiated from template) | Mandatory provenance log before opening files for profiling. |
| **3** | **Verify Management Authorisation** | Confirm written `MC-01`–`MC-06` and `CP-01` Data Owner sign-off match the received dataset scope and entity (`APE` only per `CP-04`). | [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md) | **STOP** immediately if sign-off is missing or entity scope includes APT/MAH/unconfirmed entities. |
| **4** | **Preserve Read-Only Original Source Files** | Store unmodified original delivery under `data/raw/<batch_id>/` with read-only permissions; never overwrite raw source files in place during cleaning. | Immutable raw archive (`data/raw/`) | Enables exact forensic replay and hash audit. |
| **5** | **Apply & Verify Approved Anonymisation** | Execute [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md): verify surrogate keys (`^CUST_[A-Za-z0-9_-]+$`, `^ENG_[A-Za-z0-9_-]+$`), strip street addresses/emails/phones/GST, and regex-scrub free text (`ANON-04`). | Pre-staging PII gate (`CP-02`) | **HARD BLOCK:** Any residual PII triggers quarantine/rejection back to Data Owner for offline re-masking (`MD` / `T01`). |
| **6** | **Profile the Source Data** | Profile observed column headers, encodings, date formats (`DD/MM/YYYY` vs ISO), currency formatting (`₹`/commas), null distributions (`install_date`, cost fields), and distinct category vocabularies. | `Data_Profiling_Report.md` (from `TEMPLATE`) | Do **not** assume Stage 3A `PROPOSED` seeds match raw labels (`ISS-3A-02`). |
| **7** | **Identify Missing Values, Duplicates & Invalid Records** | Quantify duplicate PKs (`unit_id`, `ticket_id`, `amc_contract_id`), date inversions (`resolved_at < reported_at`, `install_date < dispatch_date`), negative costs, and overlapping active AMCs (`VR-AMC-04`). | `Data_Quality_Report.md` (from `TEMPLATE`) | Surface all findings honestly before transforming records. |
| **8** | **Apply Approved Transformations & Schema Change Requests** | Finalise column & category mappings (`Source_to_Target_Mapping.xlsx`); execute approved Schema Change Requests (`SCR`) to insert verified categories into `ref_*` tables without DDL hacks; normalise dates/currencies into `staging`. | `staging` schema (`ape_service` staging layer) | Any DDL change requires `SCR` approval & updated PG validation test run. |
| **9** | **Validate Primary-Key & Foreign-Key Relationships** | Load in strict topological order (`ref_*` -> `customer_reference` / `warranty_reference` / `engineer_reference` / `spare_parts_master` -> `equipment_master` -> `amc_contracts` -> `service_tickets` root-before-child -> `service_assignments` / `spare_parts_usage`). Check `unit_id` & `customer_id` join rates (`VR-TKT-02`). | `staging` -> pre-load RI validator | Verify root tickets (`parent_ticket_id IS NULL`) exist before repeat-visit child tickets. |
| **10** | **Quarantine Rejected Records** | Route orphan `service_tickets` (missing `unit_id`), duplicate PK collisions, inverted timestamps, or constraint violations into `staging.dq_quarantine` tagged with `batch_id`, `source_row_num`, `rule_id`, and `error_reason` (anonymised only). | `staging.dq_quarantine` | Zero silent drops; every rejected record remains traceable to its source batch & row. |
| **11** | **Load Accepted Records into Isolated APE Dev DB** | Execute batch load/upsert inside an explicit PostgreSQL transaction against **`aureole_ape_dev`** (`ape_service` schema) using least-privilege ETL role; let `fn_set_updated_at()` maintain `updated_at` and `line_cost_inr` compute automatically. | `aureole_ape_dev` (`ape_service` schema) | Commit batch only if threshold checks pass; keep strictly isolated from production. |
| **12** | **Reconcile Source, Accepted, Rejected & Loaded Counts** | Assert exact mass balance per dataset and batch: `Source_Rows == Accepted_Inserted + Accepted_Updated + Quarantined_Rows` (plus post-load cost sum parity via `v_ticket_cost_summary` and 1:1 grain check on `v_equipment_amc_status`). | SQL Reconciliation Query + `Data_Validation_Results.md` | **ABORT / ROLLBACK** batch if row or INR financial totals fail reconciliation tolerance. |
| **13** | **Produce Ingestion Execution Report** | Compile batch statistics (`batch_id`, `SHA-256`, timings, counts, quarantine summary by `rule_id`, view sanity outputs, zero PII verification). | `Stage_3B_Validation_Report.md` / Batch Execution Report | Store reproducible report alongside `Validation/` evidence (no raw company data in Git). |
| **14** | **Obtain Business-Owner & Sponsor Review** | Present reconciliation scorecard, quarantine patterns (e.g., unmatched equipment serials `GAP-004`/`GAP-010`), and category mappings to Data Owner (`MC-06`), APE Service Head (`MC-02`), and Management Sponsor (`MC-05`) for formal Stage 3B sign-off. | Written Sponsor / Data Owner Sign-Off | Unlocks Stage 4 automated ETL design; keeps Stage 4 blocked until signed. |

---

## 2. Rollback, Reprocessing & Audit-Trace Requirements

### 2.1 Rollback Controls
1. **Transaction Dry-Run First:** Every initial batch transform executes inside `BEGIN ... ROLLBACK` validation checks before any `COMMIT` to `aureole_ape_dev`.
2. **Batch-Level Rollback (`batch_id`):** Operational ingestion logs (`staging.ingestion_batch_log`) and staging lineage must map affected primary keys to `batch_id`, enabling deterministic rollback of a failed or disputed batch (and full database snapshot restore via `pg_dump` taken prior to any multi-table commit).
3. **Never Bypass Constraints to Force Load:** Failed rows are quarantined (`Step 10`), never loaded by disabling FKs, `CHECK` constraints, or triggers.

### 2.2 Reprocessing Controls
1. **Idempotent Upserts:** Reloading a corrected batch executes `INSERT ... ON CONFLICT (pk) DO UPDATE` on mutable masters (`customer_reference`, `equipment_master`, `amc_contracts`, `service_tickets`), automatically firing `trg_*_set_updated_at` (`ISS-3A-05`) while preserving original `created_at`.
2. **Child Line Reprocessing:** `service_assignments` (keyed by `uq_ticket_visit_engineer`) and `spare_parts_usage` must reconcile at `(ticket_id, batch_id)` scope to prevent duplicate line inflation.
3. **Quarantine Replay:** After source errors (e.g., missing serial in `PM01`) are corrected by the Data Owner in a new signed batch `BATCH_YYYYMMDD_NNN`, quarantined rows re-enter **Step 5 -> Step 12** cleanly and mark prior quarantine items `RESOLVED_BY_BATCH=<id>`.

### 2.3 Audit-Trace Requirements
- Retain immutable trace for every batch: `batch_id`, `dataset_id` (`PMxx`), `SHA-256` checksum of raw file, `MC-06` approver ref, `CP-02` PII check status, row reconciliation counts (`source = loaded + quarantined`), and timestamped operator/run log — with **zero customer/engineer PII or credentials** written to Git or plain-text reports.
