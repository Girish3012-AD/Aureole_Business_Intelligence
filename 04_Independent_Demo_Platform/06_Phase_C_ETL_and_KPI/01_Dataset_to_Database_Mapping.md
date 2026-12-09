# AureoleBI Phase C — Dataset-to-Database & KPI Registry Mapping

- **Authoritative Schema:** `03_Database_Architecture/SQL/Database_Schema.sql` (`v2.0`, SHA-256 baseline-locked)
- **Authoritative Staging & RBAC Extension:** `03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql` (`PostgreSQL 16.14`, SHA-256 baseline-locked)
- **Authoritative KPI Registry:** `03_Database_Architecture/Documentation/Batch4_Slice4_KPI_Spec_Registry.json` (`0 / 9` management-approved)
- **Governance Mode:** `INDEPENDENT_DEMO` (`SYNTHETIC` data only; `MC-01`–`MC-06` `PENDING`; `SCR_AUTHORIZATION_ENABLED = False`)

---

## 1. Topological Load Sequence & Foreign-Key Dependencies

| Order | Dataset / Source | Target Schema & Table | Natural / Primary Key | Foreign Keys Enforced | Load Policy / Conflict Strategy |
|---|---|---|---|---|---|
| `0` | Seed DDL | `ape_service.ref_*` (`5` tables, `37` seed rows) | `*_code` | — | Pre-seeded by `Database_Schema.sql` |
| `1` | `PM04` (`PM04_SYNTHETIC_Warranty_Policies_Extracted.csv`) | `ape_service.warranty_reference` | `warranty_policy_id` | — | `ON CONFLICT DO UPDATE WHERE (...) IS DISTINCT FROM (...)` |
| `2a` | `PM01` (`PM01_SYNTHETIC_Customers_Reference.csv` + `PM01` equipment rows) | `ape_service.customer_reference` | `customer_id` (`^CUST_`) | `client_segment -> ref_client_segments` | Unknown segments coerced to `'UNCLASSIFIED'` with `UNMAPPED_CATEGORY` warning |
| `2b` | `PM01` (`PM01_BATCH_20261209_001_*.csv`) | `ape_service.equipment_master` | `unit_id` | `customer_id -> customer_reference`, `warranty_policy_id -> warranty_reference` | Nullable `install_date` / `sat_date` preserved (`DEC-009` / `ISS-3A-02`) |
| `3` | `PM05` (`PM05_BATCH_20261209_003_*.csv`) | `ape_service.amc_contracts` | `amc_contract_id` | `unit_id -> equipment_master`, `customer_id -> customer_reference`, `contract_type -> ref_amc_contract_types` | Unknown `contract_type` coerced to `'UNCLASSIFIED'`; concurrent active units flagged (`VR-AMC-04`) |
| `4` | `PM06` (`PM06_BATCH_20261209_005_*.csv`) | `ape_service.service_tickets` | `ticket_id` | `unit_id -> equipment_master`, `amc_contract_id -> amc_contracts`, `parent_ticket_id -> service_tickets`, `ticket_type -> ref_ticket_types`, `failure_mode -> ref_failure_modes` | `CF-05` `OPT_C3_EXCLUDE` strips `engineer_id`; parent rows loaded before child repeat-visit rows |
| `5a` *(Optional Demo-Isolated)* | `PM11` (`PM11_SYNTHETIC_Engineer_Reference.csv`) | `ape_service.engineer_reference` | `engineer_id` (`^ENG_`) | — | Loaded ONLY under `INDEPENDENT_DEMO` optional extension run |
| `5b` *(Optional Demo-Isolated)* | `PM11` (`PM11_BATCH_20261209_007_*.csv`) | `ape_service.service_assignments` | `assignment_id` + `UNIQUE(ticket_id, visit_number, engineer_id)` | `ticket_id -> service_tickets`, `engineer_id -> engineer_reference` | Upsert by `(ticket_id, visit_number, engineer_id)` |
| `6a` *(Optional Demo-Isolated)* | `PM12` (`PM12_SYNTHETIC_Spare_Parts_Master.csv`) | `ape_service.spare_parts_master` | `part_sku` | `part_category -> ref_part_categories` | Loaded ONLY under `INDEPENDENT_DEMO` optional extension run |
| `6b` *(Optional Demo-Isolated)* | `PM12` (`PM12_BATCH_20261209_009_*.csv`) | `ape_service.spare_parts_usage` | `usage_id` | `ticket_id -> service_tickets`, `part_sku -> spare_parts_master` | Excludes generated `line_cost_inr` (`quantity * unit_cost_inr` computed by PG) |

---

## 2. Slice 2 Staging & Quarantine Mapping (`02_Staging_and_RBAC_Extensions.sql`)

### 2.1 Lifecycle State Machine (`staging.ingestion_batch_log`)
1. **`RECEIVED` / `PENDING`**: Initial `INSERT` with `source_row_count = 0`, `accepted_inserted_count = 0`, `accepted_updated_count = 0`, `quarantined_row_count = 0`, `committed_at = NULL`.
2. **`RECEIVED` / `PASS_ZERO_PII`** *(or `ABORTED` / `FAIL_PII_REJECTED` on Gatekeeper PII rejection)*: Records Gatekeeper clearance while keeping row counts `0`.
3. **`DRY_RUN_PASS`** *(or `DRY_RUN_FAIL` -> `ABORTED`)*: Enforces `source_row_count = accepted_inserted_count + accepted_updated_count + quarantined_row_count`.
4. **`COMMITTED`**: Sets `committed_at = CURRENT_TIMESTAMP >= received_at` alongside core table transactional commits.
5. **`ROLLED_BACK`**: Valid transition strictly from `COMMITTED` via [rollback_batch.py](file:///D:/AureoleBI/scripts/ops/rollback_batch.py) with `rolled_back_at >= committed_at` and new non-blank justification in `notes`.

> [!NOTE]
> **Raw Path Provenance Mapping (`INDEPENDENT_DEMO` vs Slice 2 DDL Lock):**
> At the Gatekeeper and filesystem archive layers, `INDEPENDENT_DEMO` requires `demo/raw/<batch_id>/<filename>` so real `STAGE3B_AUTHORIZED` (`data/raw/...`) paths never collide with demo data. Because [02_Staging_and_RBAC_Extensions.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql) is SHA-256 baseline-locked (`chk_stg_batch_rawpath_fmt` checks `raw_storage_relpath = 'data/raw/' || batch_id || '/' || original_filename`), the ETL loader writes the canonical staging key `data/raw/<batch_id>/<filename>` in `raw_storage_relpath` without altering the locked DDL and preserves `raw_relpath=demo/raw/<batch_id>/<filename>` plus `demo_auth_ref` inside `notes`.

---

## 3. KPI Numbering Reconciliation (Authoritative Slice 4 vs Legacy Drafts)

| Authoritative ID (`05!KPI_Requirements` & Slice 4 Registry) | Metric Scope | Authoritative SQL Contract (`03_PreValidation_*`) | Execution Role (Slice 2 RBAC) | Legacy Onboarding File (`05_Production_Approved_KPI_Contracts.sql`) Discrepancy Note |
|---|---|---|---|---|
| **`REQ-KPI-01`** | Installed Fleet Denominator & Segment Mix | `Q-KPI-01-A`, `Q-KPI-01-B` | `ape_bi_reader` | `Q-KPI-01-PROD` combines fleet + AMC % using AMC view columns; kept separate cleanly in Slice 4 (`01` vs `07`) |
| **`REQ-KPI-02`** | Service Turnaround (MTTR & First-Response Calendar Diagnostic) | `Q-KPI-02-A` | `ape_etl_writer` | `Q-KPI-02-PROD` references unaligned draft view `v_bi_ticket_turnaround_diagnostics` |
| **`REQ-KPI-03`** | Reliability — Mean Time Between Failures (`MTBF`) | **NONE — HARD HOLD (`BLOCKED`)** | `BLOCKED` | Zero SQL authorized in authoritative file; Phase C executes a strictly non-policy **`DEMO-MTBF-PROBE`** under documented assumptions |
| **`REQ-KPI-04`** | First-Time Fix Rate (`FTFR`) & Repeat-Visit Rate | `Q-KPI-04-A` | `ape_etl_writer` | `Q-KPI-04-PROD` references unaligned draft view `v_bi_ftf_repeat_diagnostics` |
| **`REQ-KPI-05`** | Pareto Failure-Mode & Downtime Intensity | `Q-KPI-05-A` | `ape_etl_writer` | `Q-KPI-05-PROD` references `04_Curated_BI_Reporting_Views.sql` legacy column names (`total_ticket_cost_inr`, `cost_source_Precedence`) absent in `Database_Schema.sql` v2.0 |
| **`REQ-KPI-06`** | Warranty vs Chargeable Service Cost & Override Rate | `Q-KPI-06-A`, `Q-KPI-06-B` | `ape_bi_reader` | Legacy file splits service cost into `Q-KPI-06-PROD` & `Q-KPI-07-PROD` |
| **`REQ-KPI-07`** | AMC Fleet Coverage %, 30/60/90 Renewal Pipeline & Margin | `Q-KPI-07-A` (`ape_bi_reader`), `Q-KPI-07-B` (`ape_etl_writer`) | Split RBAC | Legacy file shifts AMC margin to `Q-KPI-08-PROD` |
| **`REQ-KPI-08`** | Data Quality & Governance Scorecard | `Q-KPI-08-A` (`ape_etl_writer`), `Q-KPI-08-B` (`ape_bi_reader`) | Split RBAC | Omitted in legacy `05_Production_Approved_KPI_Contracts.sql` |
| **`REQ-KPI-09`** | Spare Parts Consumption, Warranty Share & Lead-Time | `Q-KPI-09-A`, `Q-KPI-09-B` | `ape_etl_writer` *(Tier 2 Demo Extension Only)* | Disabled in Track 1 pre-SCR (`SCR_AUTHORIZATION_ENABLED = False`); verified in Phase C strictly inside isolated `PM12` demo extension |
