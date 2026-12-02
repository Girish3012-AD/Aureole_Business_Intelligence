# Aureole Process Equipment (APE) — Stage 3A Controlled Technical Remediation Report

**Date:** 2026-12-01  
**Stage 3A Final Recommendation:** **`READY FOR POSTGRESQL VALIDATION`**  
**Stage 3B Status:** **`BLOCKED`** *(Pending `MC-01`–`MC-06` and authorised sample exports)*  
**Pre-Remediation Archive:** `D:\AureoleBI\03_Database_Architecture\archive\v1.0_pre_remediation\`

---

## 1. Issue-by-Issue Closure Report

| Issue ID | Issue Title | Final Status | Actions Completed (`v2.0`) | Remaining Dependencies |
|---|---|---|---|---|
| **ISS-3A-01** | Data Dictionary Incomplete | **`CLOSED` (Technical)** | Rebuilt [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) programmatically from [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql): all **14 tables**, all **130 columns** (105 core + 25 reference), **2 views**, corrected `line_cost_inr` `NOT NULL`, added `Definition Epistemic Status`, `Depends on Management Confirmation?`, and `Parity_Validation_Report`. | Business meanings marked `UNRESOLVED_BUSINESS_DEF` await Stage 3B validation. |
| **ISS-3A-02** | Unverified Business Assumptions in Constraints | **`CLOSED` (Technical — Taxonomy Pending Stage 3B)** | Replaced unverified hardcoded category `CHECK`s with 5 extensible reference tables (`ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`) seeded with `'UNCLASSIFIED'` and `PROPOSED` tags; relaxed unverified status `CHECK`s to non-blank checks; relaxed `equipment_master.install_date` to nullable and documented KPI implications. | Real categories and `install_date` completeness await Stage 3B sample inspection. |
| **ISS-3A-03** | PostgreSQL Compatibility | **`OPEN` (Blocks PG Sign-Off)** | Static SQL syntax check passed across all 14 tables, 4 triggers, and 2 views. Local `psql` is absent and Docker Desktop is not running, so **live PostgreSQL 15+ validation has NOT been executed**. | Execute `Database_Schema.sql` on PostgreSQL 15+ and test `fn_set_updated_at()`, regex `~`, `GENERATED ALWAYS AS ... STORED NOT NULL`, and views. |
| **ISS-3A-04** | Cost Dual-Storage Risk | **`CLOSED` (Technical — Precedence Pending `MC-02`/`MC-03`)** | Preserved parent header cost columns (`service_tickets.travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr`) and created `ape_service.v_ticket_cost_summary` enforcing child-over-header precedence (`> 0`) and exposing variance columns to prevent BI double-counting. | Confirm in `MC-02`/`MC-03` whether APE logs header totals, line items, or both. |
| **ISS-3A-05** | `updated_at` Auto-Refresh | **`CLOSED` (Design — PG Runtime Pending `ISS-3A-03`)** | Created `ape_service.fn_set_updated_at()` and `BEFORE UPDATE` triggers on the exact 4 mutable tables containing `updated_at` (`customer_reference`, `equipment_master`, `amc_contracts`, `service_tickets`); avoided unnecessary triggers on immutable/lookup tables. | Verify PL/pgSQL trigger execution on live PostgreSQL 15+ (`ISS-3A-03`). |
| **ISS-3A-06** | AMC Status Derivation | **`CLOSED` (Technical — Rules Pending `MC-02`)** | Created `ape_service.v_equipment_amc_status` deriving 1 row per `unit_id` with `Active`, `Upcoming`, `Expired`, and `Unavailable` statuses, defensive `NULL`-date handling, `Cancelled` handling, and `has_overlapping_active_contracts` flagging. | Confirm AMC programme rules, grace periods, and renewal overlap rules in `MC-02`. |
| **ISS-3A-07** | Workspace & Source Recovery | **`PARTIALLY RESOLVED`** | Recovered all 6 original Research Pack files verbatim (`SHA-256` verified) to `D:\AureoleBI\source_docs\research_pack\`; created [SOURCE_INDEX.md](file:///D:/AureoleBI/source_docs/SOURCE_INDEX.md), [RECOVERY_STATUS.md](file:///D:/AureoleBI/docs/stage1/RECOVERY_STATUS.md), and [README.md](file:///D:/AureoleBI/README.md). | `aureole_stage1_report.md` and `data_requirement_.docx` are absent from local storage and were **not** fabricated. |

---

## 2. Validation Results Summary

> [!NOTE]
> **PostgreSQL vs. SQLite Boundary:** Static checks and functional logic simulations ran in Python + in-memory SQLite 3.50.4 (`PRAGMA foreign_keys = ON`). Because SQLite does not execute PostgreSQL `CREATE SCHEMA`, `BIGSERIAL`, `TIMESTAMPTZ`, POSIX regex (`~`), `PL/pgSQL` triggers, or `DATE - DATE` arithmetic natively, **SQLite simulation results are explicitly NOT reported as PostgreSQL compatibility verification.**

1. **Static SQL Parse (`Database_Schema.sql` v2.0):** `PASS` — Balanced parentheses; 14 tables (5 `ref_*` + 9 core/ops), 130 columns, 16 foreign keys, 15 indexes, 4 `BEFORE UPDATE` triggers matching the 4 `updated_at` tables, 2 views (`v_equipment_amc_status`, `v_ticket_cost_summary`).
2. **SQL-to-Data-Dictionary Parity (`Data_Dictionary.xlsx` v2.0):** `PASS` — 14/14 tables, 105/105 core columns, 25/25 reference columns, 0 missing, 0 extra, 0 type/nullability/default mismatches.
3. **Mermaid ERD Parity (`Database_ERD.mmd` v2.0):** `PASS` — 14/14 entities and 16/16 FK relationships match SQL DDL.
4. **SQLite Constraint & Nullable `install_date` Simulation:** `PASS` — Verified `CUST_*` / `ENG_*` ID guardrails reject PII patterns, `equipment_master` accepts `NULL install_date`, and `install_date >= dispatch_date` rejects chronological inversions.
5. **SQLite Trigger Simulation:** `PASS` — Verified `UPDATE` refreshes `updated_at` while preserving `created_at`.
6. **SQLite Cost Aggregation Simulation (`v_ticket_cost_summary`):** `PASS` — Header-only ticket resolved to `6500.00` (`TICKET_HEADER`); ticket with both header and child expenses resolved to `6600.00` (`CHILD_ASSIGNMENTS` / `CHILD_PARTS_USAGE`, zero double-counting) with exact variances (`-300.00` travel, `+600.00` parts).
7. **SQLite AMC View Simulation (`v_equipment_amc_status`):** `PASS` — Verified all 6 scenarios (`Active`, `Overlapping Active`, `Upcoming`, `Expired`, `No Contract -> Unavailable`, `Cancelled -> Unavailable`) and strict 1:1 `unit_id` grain (8/8 rows).
8. **Recovered Source Checksum Check:** `PASS` — 6/6 recovered Research Pack files matched original `SHA-256` hashes.

---

## 3. Exact Files Changed or Created

- **Archived (`v1.0` Preserved):** `03_Database_Architecture/archive/v1.0_pre_remediation/` and `00_Project_Management/archive/v1.0_pre_remediation/`
- **Updated (`v2.0`):**
  - [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql)
  - [Database_ERD.mmd](file:///D:/AureoleBI/03_Database_Architecture/ERD/Database_ERD.mmd)
  - [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx)
  - [Database_Architecture.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Database_Architecture.md)
  - [Data_Validation_Rules.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Validation_Rules.md)
  - [Data_Import_Strategy.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Import_Strategy.md)
  - [Stage_3A_Architecture_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Architecture_Report.md)
  - [Stage_3A_Technical_Audit_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Technical_Audit_Report.md)
  - [Stage_3A_Issue_Register.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Issue_Register.xlsx)
  - [Decision_Log.md](file:///D:/AureoleBI/00_Project_Management/Decision_Log.md)
  - [Project_Status.md](file:///D:/AureoleBI/00_Project_Management/Project_Status.md)
- **Created:**
  - [Stage_3A_Remediation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Remediation_Report.md)
  - [README.md](file:///D:/AureoleBI/README.md)
  - [SOURCE_INDEX.md](file:///D:/AureoleBI/source_docs/SOURCE_INDEX.md)
  - [RECOVERY_STATUS.md](file:///D:/AureoleBI/docs/stage1/RECOVERY_STATUS.md)
  - `D:\AureoleBI\source_docs\research_pack\*` (6 recovered files verbatim)

---

## 4. Exact Next Required Actions

1. **To Close `ISS-3A-03` (Technical):** Start Docker Desktop (e.g., `postgres:15` container) or connect to a PostgreSQL 15+ instance and execute [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) plus trigger/view verification tests.
2. **To Unblock Stage 3B (Management):** Obtain written management confirmations for `MC-01`–`MC-06` and authorised anonymised sample exports (`PM01`/`DS-APE-01`, `PM06`/`DS-APE-02`, `PM04`/`DS-APE-03`).
