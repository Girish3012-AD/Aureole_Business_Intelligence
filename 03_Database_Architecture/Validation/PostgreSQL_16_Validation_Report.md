# Aureole Process Equipment (APE) — PostgreSQL 16 Validation Report (`ISS-3A-03`)

- **Project / Track:** Aureole Group BI & Data Science Initiative — **Track 1 (Authoritative APE Project)**
- **Issue Addressed:** `ISS-3A-03` (`PostgreSQL 15+/16 Runtime Validation` — `HIGH`)
- **Validation Date:** `2026-12-02`
- **Target Schema:** `ape_service` ([Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql), `v2.0`)
- **Updated `ISS-3A-03` Status:** **`PASS`** *(Technical PostgreSQL 16.14 Runtime Validation Complete; **Stage 3B Remains `BLOCKED`**)*

> [!IMPORTANT]
> **Strict Track Separation (`DEC-016`):** This validation covers **only Track 1** (`ape_service`, 14 tables, 130 columns, 16 FKs, 15 `idx_*` indexes, 4 triggers, 2 views) in an isolated PostgreSQL 16.14 development database (`aureole_ape_dev`). Track 2 (`AureoleBI_Project_Handover/` / `aureole_synth` / SQLite) was not used as PostgreSQL compatibility evidence, and zero synthetic sandbox or real company records were loaded into `aureole_ape_dev`.

---

## 1. PostgreSQL Environment Inspection Report

Pre-execution host, container, network, and client inspection on `2026-12-02`:

| Component | Inspection Command / Path | Observed Result | Resolution / Status |
|---|---|---|---|
| **Native Windows PostgreSQL** | `C:\Program Files\PostgreSQL\18\` & `Get-Service *post*` | Only an orphaned `18\data\` folder exists (last log `2026-05-03`); `18\bin\` (`psql.exe`, `postgres.exe`, `pg_ctl.exe`) is absent; 0 PostgreSQL services registered. | Unavailable natively |
| **WSL Ubuntu** | `wsl -l -v` & `which psql postgres` | `Ubuntu` Stopped (WSL 2); `no pg in wsl`. | Unavailable in Ubuntu |
| **TCP Port `5432`** | `Test-NetConnection 127.0.0.1 -Port 5432` | `TcpTestSucceeded = False` prior to container startup (pre-existing stopped container `aios-db` declares `5432` port binding). | Avoided collision by binding isolated dev container to `127.0.0.1:55432->5432` |
| **Docker Desktop & Engine** | `docker desktop start --timeout 120` & `docker info` | Docker CLI `29.7.2` installed (`desktop-linux`). After sanctioned CLI startup, Docker Engine `29.7.2` (`Docker Desktop (containerized)`) reported running; local image `postgres:16-alpine` (`57c72fd2a128`, 420 MB) present locally. | **AVAILABLE (`Docker Desktop`)** |
| **Python DB Clients** | `import psycopg2, sqlalchemy` | `psycopg2` and `sqlalchemy 2.0.52` installed locally. | **AVAILABLE** |

Pre-existing containers inspected via `docker ps -a` (`graphguard-ai`, `mock-api-1`, `interviewos-mysql`, `aios-db`) and existing named volumes were **untouched** to avoid altering or reusing any unknown database.

---

## 2. PostgreSQL Version & Isolated Database Details

- **PostgreSQL Engine Version:** `PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit`
- **Container Name:** `aureole_ape_pg16` (image: `postgres:16-alpine`, ephemeral container storage — zero shared volumes)
- **Host Binding:** `127.0.0.1:55432->5432/tcp` (loopback-only isolation)
- **Database Name:** `aureole_ape_dev`
- **Administrative Role (dev container):** `aureole_ape_admin` *(credentials passed transiently via secret file/env outside repository; never stored or logged)*
- **Pre-DDL Cleanliness Verified:** `\dn+` and `\dt *.*` confirmed only empty default `public` schema prior to executing `Database_Schema.sql`.
- **Safe Container Teardown:** After completing schema validation and cleanup checks, the temporary container was stopped gracefully via `docker stop aureole_ape_pg16` and the Docker Desktop daemon process exited cleanly (`0` background containers left running).

---

## 3. Actual Schema Execution Log

Executed [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) verbatim with `psql -U aureole_ape_admin -d aureole_ape_dev -v ON_ERROR_STOP=1`:

- **Initial Run (`DDL_EXIT=0`):**
  ```text
  CREATE SCHEMA
  SET
  CREATE TABLE        (x5: ref_client_segments, ref_ticket_types, ref_failure_modes, ref_amc_contract_types, ref_part_categories)
  INSERT 0 7          (ref_client_segments)
  INSERT 0 7          (ref_ticket_types)
  INSERT 0 9          (ref_failure_modes)
  INSERT 0 5          (ref_amc_contract_types)
  INSERT 0 9          (ref_part_categories)
  CREATE TABLE        (x9: customer_reference, warranty_reference, equipment_master, amc_contracts, engineer_reference, service_tickets, service_assignments, spare_parts_master, spare_parts_usage)
  CREATE INDEX        (x15: idx_*)
  CREATE FUNCTION     (ape_service.fn_set_updated_at())
  DROP TRIGGER / CREATE TRIGGER  (x4: notices for non-existent triggers on first run, then 4 triggers created)
  CREATE VIEW         (x2: v_equipment_amc_status, v_ticket_cost_summary)
  ```
- **Idempotency Re-Run (`IDEM_EXIT=0`):** Re-executed `Database_Schema.sql` against populated `aureole_ape_dev`. Every `CREATE SCHEMA/TABLE/INDEX IF NOT EXISTS`, `INSERT ... ON CONFLICT DO NOTHING` (`INSERT 0 0` x5), `CREATE OR REPLACE FUNCTION`, `DROP TRIGGER IF EXISTS; CREATE TRIGGER`, and `CREATE OR REPLACE VIEW` completed cleanly with exit code `0` and zero duplicate seed rows.

---

## 4. Database Object Inventory (Verified Live in `aureole_ape_dev`)

### 4.1 Summary Counts

| Object Type | Expected (`Database_Architecture.md`) | Observed in PG 16.14 (`aureole_ape_dev`) | Match? |
|---|---|---|---|
| **Schema** | `1` (`ape_service`) | `1` (`ape_service`, owner `aureole_ape_admin`) | `PASS` |
| **Base Tables** | `14` (`5` `ref_*` + `9` core/operational) | `14` | `PASS` |
| **Base Columns** | `130` (`25` `ref_*` + `105` core/operational) | `130` | `PASS` |
| **Primary Keys** | `14` (`1` per base table) | `14` | `PASS` |
| **Foreign Keys** | `16` | `16` | `PASS` |
| **Unique Constraints** | `1` (`uq_ticket_visit_engineer`) | `1` (`service_assignments(ticket_id, visit_number, engineer_id)`) | `PASS` |
| **Explicit CHECK Constraints** | `38` | `38` | `PASS` |
| **Reporting Indexes (`idx_*`)** | `15` | `15` (`30` total B-tree indexes incl. `14` PK + `1` UNIQUE) | `PASS` |
| **Views** | `2` | `2` (`v_equipment_amc_status`, `v_ticket_cost_summary`) | `PASS` |
| **Triggers** | `4` (`BEFORE UPDATE FOR EACH ROW`) | `4` | `PASS` |
| **PL/pgSQL Functions** | `1` (`fn_set_updated_at()`) | `1` | `PASS` |

### 4.2 Base Tables & Seeded Reference Counts (Post-DDL & Post-Cleanup)

| Table Name | Role | Seed / Post-Test Row Count | Columns |
|---|---|---|---|
| `ape_service.ref_client_segments` | Extensible Reference (`PROPOSED`) | `7` | `5` |
| `ape_service.ref_ticket_types` | Extensible Reference (`PROPOSED`) | `7` | `5` |
| `ape_service.ref_failure_modes` | Extensible Reference (`PROPOSED`) | `9` | `5` |
| `ape_service.ref_amc_contract_types` | Extensible Reference (`PROPOSED`) | `5` | `5` |
| `ape_service.ref_part_categories` | Extensible Reference (`PROPOSED`) | `9` | `5` |
| `ape_service.customer_reference` | Core Dimension (Surrogate `CUST_*`) | `0` | `8` |
| `ape_service.warranty_reference` | Policy Reference | `0` | `12` |
| `ape_service.equipment_master` | Core Installed Base (`install_date` nullable) | `0` | `16` |
| `ape_service.amc_contracts` | AMC Contracts (`0..N` per unit) | `0` | `11` |
| `ape_service.engineer_reference` | Engineer Dimension (Surrogate `ENG_*`) | `0` | `6` |
| `ape_service.service_tickets` | Ticket Fact / Header | `0` | `21` |
| `ape_service.service_assignments` | Visit-Level Engineer Assignments | `0` | `12` |
| `ape_service.spare_parts_master` | Spare Parts Catalog | `0` | `9` |
| `ape_service.spare_parts_usage` | Part Replacement Lines (`line_cost_inr` `GENERATED STORED NOT NULL`) | `0` | `10` |

**Live PG 16.14 <-> Excel Data Dictionary Parity:** Verified directly via `psycopg2` against `127.0.0.1:55432` and [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx): `14/14` tables, `130/130` columns, `0` missing columns, `0` extra columns, `0` data type mismatches, `0` nullability mismatches.

### 4.3 All 16 Foreign Keys (`NO ACTION` Update/Delete)

1. `amc_contracts.contract_type` -> `ref_amc_contract_types.contract_type_code` (`amc_contracts_contract_type_fkey`)
2. `amc_contracts.customer_id` -> `customer_reference.customer_id` (`amc_contracts_customer_id_fkey`)
3. `amc_contracts.unit_id` -> `equipment_master.unit_id` (`amc_contracts_unit_id_fkey`)
4. `customer_reference.client_segment` -> `ref_client_segments.segment_code` (`customer_reference_client_segment_fkey`)
5. `equipment_master.customer_id` -> `customer_reference.customer_id` (`equipment_master_customer_id_fkey`)
6. `equipment_master.warranty_policy_id` -> `warranty_reference.warranty_policy_id` (`equipment_master_warranty_policy_id_fkey`)
7. `service_assignments.engineer_id` -> `engineer_reference.engineer_id` (`service_assignments_engineer_id_fkey`)
8. `service_assignments.ticket_id` -> `service_tickets.ticket_id` (`service_assignments_ticket_id_fkey`)
9. `service_tickets.amc_contract_id` -> `amc_contracts.amc_contract_id` (`service_tickets_amc_contract_id_fkey`)
10. `service_tickets.failure_mode` -> `ref_failure_modes.failure_mode_code` (`service_tickets_failure_mode_fkey`)
11. `service_tickets.parent_ticket_id` -> `service_tickets.ticket_id` (`service_tickets_parent_ticket_id_fkey`)
12. `service_tickets.ticket_type` -> `ref_ticket_types.ticket_type_code` (`service_tickets_ticket_type_fkey`)
13. `service_tickets.unit_id` -> `equipment_master.unit_id` (`service_tickets_unit_id_fkey`)
14. `spare_parts_master.part_category` -> `ref_part_categories.part_category_code` (`spare_parts_master_part_category_fkey`)
15. `spare_parts_usage.part_sku` -> `spare_parts_master.part_sku` (`spare_parts_usage_part_sku_fkey`)
16. `spare_parts_usage.ticket_id` -> `service_tickets.ticket_id` (`spare_parts_usage_ticket_id_fkey`)

### 4.4 All 15 Reporting Indexes (`idx_*`) + Unique Index (`uq_ticket_visit_engineer`)

- `equipment_master`: `idx_equip_customer(customer_id)`, `idx_equip_model(model_type)`, `idx_equip_status(lifecycle_status)`, `idx_equip_warranty_end(warranty_end_date)`
- `amc_contracts`: `idx_amc_unit(unit_id)`, `idx_amc_dates_status(end_date, renewal_status)`
- `service_tickets`: `idx_tickets_unit(unit_id)`, `idx_tickets_reported(reported_at)`, `idx_tickets_status_type(ticket_status, ticket_type)`, `idx_tickets_failure_mode(failure_mode)`, `idx_tickets_warranty(is_warranty_claim)`
- `service_assignments`: `idx_assign_ticket(ticket_id)`, `idx_assign_engineer(engineer_id)`, plus unique index `uq_ticket_visit_engineer(ticket_id, visit_number, engineer_id)`
- `spare_parts_usage`: `idx_parts_usage_ticket(ticket_id)`, `idx_parts_usage_sku(part_sku)`

### 4.5 Reporting Views (`2`)

- **`ape_service.v_equipment_amc_status`** (`17` columns, `is_updatable=NO`, depends on `equipment_master`, `amc_contracts`): Empty `SELECT` returned `0` rows without error; multi-contract precedence (`Active > Upcoming > Expired > Unavailable`), inclusive `CURRENT_DATE` boundaries, and `has_overlapping_active_contracts` verified on synthetic fixtures.
- **`ape_service.v_ticket_cost_summary`** (`22` columns, `is_updatable=NO`, depends on `service_tickets`, `service_assignments`, `spare_parts_usage`): Empty `SELECT` returned `0` rows without error; child-over-header precedence, header fallback on `0.00`/absent child costs, and variance columns (`travel_cost_variance_inr`, `parts_cost_variance_inr`) verified on synthetic fixtures.

### 4.6 Triggers & Functions (`4` Triggers, `1` Function)

- Function: `ape_service.fn_set_updated_at()` (`LANGUAGE plpgsql`, sets `NEW.updated_at := CURRENT_TIMESTAMP; RETURN NEW;`).
- Triggers (`BEFORE UPDATE`, `FOR EACH ROW`):
  1. `trg_customer_reference_set_updated_at` on `ape_service.customer_reference`
  2. `trg_equipment_master_set_updated_at` on `ape_service.equipment_master`
  3. `trg_amc_contracts_set_updated_at` on `ape_service.amc_contracts`
  4. `trg_service_tickets_set_updated_at` on `ape_service.service_tickets`

### 4.7 Governance & Security Verification (`CP-01` to `CP-04`)

- **`CP-01` (Written Authorisation):** `ape_service` owned by `aureole_ape_admin`; `PUBLIC` has `0` table privileges in `information_schema.role_table_grants`. Production deployment must define explicit least-privilege ETL/BI roles after `MC-06` sign-off.
- **`CP-02` (Mandatory Anonymisation):** `0` columns in `ape_service` match PII attributes (`company_name`, `customer_name`, `engineer_name`, `email`, `phone`, `mobile`, `gst`, `pan`, `address`); regex constraints `chk_customer_id_format` (`^CUST_[A-Za-z0-9_-]+$`) and `chk_engineer_id_format` (`^ENG_[A-Za-z0-9_-]+$`) actively block unmasked identifiers at runtime.
- **`CP-03` (Minimum Necessary Data):** Schema scopes strictly to equipment fleet, warranty policy, AMC contract, ticket, visit, and spare-parts pilot fields.
- **`CP-04` (Strict Entity Isolation):** `ape_service` schema segregates APE tables cleanly from `public` and excludes unconfirmed/other entities pending `MC-01`.

---

## 5. Validation Test Results

### 5.1 Authoritative Test Suite — [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql)

Executed verbatim with `psql -v ON_ERROR_STOP=1`: **`SUITE_EXIT=0`** — **11/11 test groups (`PG-T01`–`PG-T11`; `14` `PASS` notices + `PG-T02` valid inserts) `PASS`, `0` `FAIL`, `0` `SKIPPED`**:

| Test Group | Coverage Area | Observed PG 16.14 Notice / Result | Status |
|---|---|---|---|
| `PG-T01` | Schema, 14 tables, 130 cols, 16 FKs, 15 `idx_*` indexes, 4 triggers, 2 views | `PG-T01 PASS: 14 tables, 130 cols, 16 FKs, 15 indexes, 4 triggers, 2 views` | `PASS` |
| `PG-T02` | Valid topological inserts (`customer_reference`, `warranty_reference`, `engineer_reference`, `spare_parts_master`, `equipment_master`) + `ref_*` FKs | `INSERT 0 1` x5 | `PASS` |
| `PG-T03` | `NULL` `equipment_master.install_date` accepted; `NULL service_tickets.unit_id` rejected | `PG-T03 PASS: NULL unit_id rejected (23502)` | `PASS` |
| `PG-T04a/b/c` | PII regex (`Sun_Pharma_Real`, `Rahul_Patil`) & whitespace `region` rejection | All 3 rejected (`23514`) | `PASS` |
| `PG-T05a/b/c` | Chronological (`install < dispatch`, `resolved < reported`) & negative cost (`-50.00`) rejection | All 3 rejected (`23514`) | `PASS` |
| `PG-T06a/b` | Orphan `unit_id` FK (`23503`) & self-referencing `parent_ticket_id` (`23514`) rejection | Both rejected | `PASS` |
| `PG-T07` | Duplicate `(ticket_id, visit_number, engineer_id)` rejected by `uq_ticket_visit_engineer` | `PG-T07 PASS: uq_ticket_visit_engineer rejected duplicate visit` (`23505`) | `PASS` |
| `PG-T08` | `line_cost_inr` generated `STORED NOT NULL` (`2400.00`), `v_ticket_cost_summary` fallback (`6500.00`), child precedence (`6600.00`), variances (`-300.00/+600.00`) | `PG-T08 PASS: HDR=6500.00, CHD=6600.00, line_cost=2400.00, variances=-300.00/+600.00` | `PASS` |
| `PG-T09` & `PG-T10` | `v_equipment_amc_status` 1:1 grain (`7/7`), 6 scenarios covering 4 AMC statuses, overlaps, & exact `CURRENT_DATE` (`+0`, `+365`, `+1`, `-1`) boundaries | `PG-T09 & PG-T10 PASS: All AMC status cases & date boundaries verified at 1:1 grain.` | `PASS` |
| `PG-T11` | `ROLLBACK` fixture cleanup + cross-transaction `UPDATE` trigger check on `customer_reference` (`2026-12-02 07:10:31.896146+00` > `07:10:31.839151+00`) + `DELETE 1` | `PG-T11 PASS: ...` | `PASS` |

### 5.2 Proposed & Executed Supplemental Tests — [PostgreSQL_Supplemental_Validation_Tests.sql](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_Supplemental_Validation_Tests.sql)

Inspecting [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql) against all 12 Section 8 test areas identified two completeness gaps in the existing script: (a) duplicate Primary Key rejection (`23505`) and explicit `14` PK / `1` `UNIQUE` / `ref_*` seed counts were not asserted individually, and (b) `PG-T11` verified only 1 of the 4 `BEFORE UPDATE` triggers (`customer_reference`). An additive non-destructive suite (`PG-S01`–`PG-S06`) was executed with **`SUPP_EXIT=0`** — **6/6 groups (`14` `PASS` notices) `PASS`**:

| Test Group | Coverage Area | Observed PG 16.14 Result | Status |
|---|---|---|---|
| `PG-S01` | `14` PKs, `1` `UNIQUE`, & `5` `ref_*` seed counts (`7/7/9/5/9`) with `'UNCLASSIFIED'`/`'PROPOSED'` | `PG-S01 PASS` | `PASS` |
| `PG-S02a/b/c/d` | Duplicate PK rejection (`23505`) across `customer_reference`, `equipment_master`, `amc_contracts`, `service_tickets` | 4/4 rejected (`23505`) | `PASS` |
| `PG-S03a..f` | Orphan `customer_id`, unseeded `client_segment`, warranty `>120m`, `quantity=0`, `departure < arrival`, `NULL model_type` | 6/6 rejected (`23503`/`23514`/`23502`) | `PASS` |
| `PG-S04` | Cross-transaction `BEFORE UPDATE` trigger verification across **all 4 mutable tables** (`customer_reference`, `equipment_master`, `amc_contracts`, `service_tickets`) + `DELETE` cleanup | 4/4 `updated_at > created_at` verified | `PASS` |
| `PG-S05` | `CP-01`..`CP-04` governance audit (`0` PII columns, `0` `PUBLIC` grants, spaces/lowercase ID rejection) | `PG-S05 PASS` | `PASS` |
| `PG-S06` | View edge cases (`0.00` child cost fallback = `2050.00`, `Active > Upcoming > Expired` across 3 contracts) | `PG-S06 PASS` | `PASS` |

Post-cleanup audit confirmed **`0` rows** remain in all 9 operational/core tables and original `37` reference seed rows remain intact (`7/7/9/5/9`). Detailed row-level results are logged in [PostgreSQL_Test_Results.xlsx](file:///D:/AureoleBI/03_Database_Architecture/PostgreSQL_Test_Results.xlsx).

---

## 6. Failed-Test & Defect Register

- **SQL Schema / DDL Failures:** **None (`0`).**
- **Runtime Test Failures:** **None (`0`)** across `17` test groups (`11` core `PG-T01`–`PG-T11` + `6` supplemental `PG-S01`–`PG-S06`; `28` `PASS` notices + topological inserts) on PostgreSQL 16.14.
- **Minor Test-Script Documentation Observation (Non-Blocking):** Line 4 header comment of [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql) states `(PG-T01 through PG-T16)`, whereas the file implements `PG-T01` through `PG-T11` (and covers 1 of 4 triggers directly). Preserved original script verbatim and closed test-coverage gaps via [PostgreSQL_Supplemental_Validation_Tests.sql](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_Supplemental_Validation_Tests.sql).

---

## 7. SQL Corrections

- **None required.** `03_Database_Architecture/SQL/Database_Schema.sql` (`v2.0`) executed on PostgreSQL 16.14 cleanly on first run and re-run without altering any constraint, column, trigger, or view.

---

## 8. Updated `ISS-3A-03` Status

- **`ISS-3A-03` Status:** **`PASS`** — `CLOSED (Technical — PostgreSQL 16.14 Runtime Validated)` in [Stage_3A_Issue_Register.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Issue_Register.xlsx).
- **`ISS-3A-05` Runtime Follow-Up:** PL/pgSQL trigger execution across all 4 triggers (`trg_*_set_updated_at`) is also now runtime-confirmed on PostgreSQL 16.14.

---

## 9. Validation Summary Report & Remaining Governance Gates

All Stage 3A controllable technical work (`ISS-3A-01`–`ISS-3A-06`) is now **technically verified and complete**, including live PostgreSQL `16.14` execution in isolated dev database `aureole_ape_dev` (`ape_service`, `14` tables, `130` columns, `16` FKs, `15` `idx_*` indexes, `4` triggers, `2` views).

Key governance boundaries remain strictly active:
- **Production Role Hardening Pending:** Validation used container admin role `aureole_ape_admin` inside an isolated development instance; production deployment still requires dedicated least-privilege PostgreSQL `ROLE` grants (`CP-01`).
- **Stage 3B Calibration Pending:** All `PROPOSED` reference seeds and `UNRESOLVED_BUSINESS_DEF` columns remain subject to Stage 3B empirical profiling and management confirmation (`MC-01`–`MC-06`).
- **BI Solution Not Complete:** Only Stage 3A technical schema validation is complete; ETL (Stage 4), Power BI dashboards (Stage 5), and ML/analytics (Stage 6) have not started.

> [!CAUTION]
> **Stage 3B Remains `BLOCKED`:** Passing PostgreSQL 16 technical validation does **not** confirm business rules or grant data access. All six Management Confirmations (**`MC-01` through `MC-06`**) remain **`PENDING MANAGEMENT RESPONSE`**, and **Stage 3B (`Management Validation & Schema Finalisation`) remains `BLOCKED`** pending formal responses and authorised anonymised sample exports (`PM01`, `PM06`, `PM05`, plus documentary policy `PM04`).

---

## 10. Exact Instructions to Reproduce Validation

```powershell
# 1. Ensure Docker Desktop engine is running
docker desktop start --timeout 120
docker info

# 2. Start an isolated PostgreSQL 16 container (substitute a local ephemeral password; avoid port collision)
docker run -d --name aureole_ape_pg16 -p 127.0.0.1:55432:5432 `
  -e POSTGRES_USER=aureole_ape_admin `
  -e POSTGRES_DB=aureole_ape_dev `
  -e POSTGRES_PASSWORD=<POSTGRES_PASSWORD> `
  postgres:16-alpine

# 3. Wait until PostgreSQL is ready
docker exec aureole_ape_pg16 pg_isready -U aureole_ape_admin -d aureole_ape_dev

# 4. Execute authoritative DDL schema
Get-Content -Raw D:\AureoleBI\03_Database_Architecture\SQL\Database_Schema.sql |
  docker exec -i aureole_ape_pg16 psql -U aureole_ape_admin -d aureole_ape_dev -v ON_ERROR_STOP=1

# 5. Execute authoritative validation test suite (PG-T01..PG-T11)
Get-Content -Raw D:\AureoleBI\03_Database_Architecture\SQL\PostgreSQL_Validation_Test_Suite.sql |
  docker exec -i aureole_ape_pg16 psql -U aureole_ape_admin -d aureole_ape_dev -v ON_ERROR_STOP=1

# 6. Execute supplemental Section 8 test suite (PG-S01..PG-S06)
Get-Content -Raw D:\AureoleBI\03_Database_Architecture\Validation\PostgreSQL_Supplemental_Validation_Tests.sql |
  docker exec -i aureole_ape_pg16 psql -U aureole_ape_admin -d aureole_ape_dev -v ON_ERROR_STOP=1
```
