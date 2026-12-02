# Aureole Process Equipment (APE) — Stage 3A Technical Audit Report

**Audit Date:** 2026-12-01  
**Scope:** All Stage 3A deliverables in `03_Database_Architecture/` and Stage 1/2 workspace integrity  
**Overall Recommendation:** **`REQUIRES TECHNICAL CHANGES`** (Stage 3B remains **`BLOCKED`** pending `MC-01`–`MC-06` and authorised sample exports)  
**Issue Register:** [Stage_3A_Issue_Register.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Issue_Register.xlsx)

---

## 1. Executive Audit Verdict

> [!WARNING]
> **Recommendation: `REQUIRES TECHNICAL CHANGES`**
>
> The Stage 3A relational design (9 tables in `ape_service`, 11 foreign keys, 15 indexes, `plc_cycle_logs` deferred to Stage 6) is structurally sound and aligned with the APE Service Operations pilot. However, **3 High-severity** and **3 Medium-severity** technical issues were identified during this audit—most notably **31 SQL columns missing from `Data_Dictionary.xlsx`**, **unverified enum/NOT NULL constraints in `Database_Schema.sql`**, and **unexecuted PostgreSQL 15+ validation**—which should be remediated before presenting Stage 3A for Stage 3B management validation.

---

## 2. SQL Architecture Review

| Check | Result | Findings |
|---|---|---|
| 1. Clear business purpose per table | **PASS** | All 9 tables directly support the 4 APE pilot dashboards; `plc_cycle_logs` (`PM14`/`DS-APE-06`) is appropriately deferred to Stage 6. |
| 2. Primary & foreign keys | **PASS** | All 9 PKs and 11 FKs are well-defined (`unit_id`, `customer_id`, `ticket_id`, `part_sku`, `engineer_id`, `amc_contract_id`, `warranty_policy_id`, self-FK `parent_ticket_id`). |
| 3. Relationships vs. documented requirements | **PASS** | Supports 1-to-many tickets per unit, multi-visit/multi-engineer assignments (`service_assignments`), and line-item parts consumption (`spare_parts_usage`). |
| 4. Data types | **PASS** | `NUMERIC(12,2)` / `NUMERIC(10,2)` for INR, `TIMESTAMPTZ` for timestamps, `DATE` for dates, `SMALLINT`/`INTEGER` for counts/capacities. |
| 5. Constraints vs. unverified assumptions | **FAIL (`ISS-3A-02`)** | Hardcoded `CHECK` enum lists (`chk_client_segment`, `chk_control_type`, `chk_ticket_type`, `chk_ticket_severity`, `chk_ticket_status`, `chk_amc_contract_type`, `chk_amc_renewal_status`, `chk_part_category`, `chk_visit_outcome`) and `equipment_master.install_date NOT NULL` enforce unverified business rules prior to Stage 3B. `chk_client_segment` also omits `Oil & Gas`, `Marine`, `Textile`, and `Construction` listed in [company-register.md](file:///D:/AureoleBI/docs/registers/company-register.md). |
| 6. Indexes | **PASS** | 15 indexes cover FK joins and key reporting filters (`reported_at`, `ticket_status`, `failure_mode`, `warranty_end_date`, `end_date`). |
| 7. Stable identifier linkage | **PASS (Conditional)** | `unit_id` links `equipment_master`, `amc_contracts`, and `service_tickets`; remains conditional on Stage 3B verification (`GAP-004`, `GAP-010`). |
| 8. Warranty & AMC support | **PARTIAL (`ISS-3A-06`)** | `warranty_reference` + `amc_contracts` support policy and contract economics, but a derived view for current unit-level `amc_status` (from `PM01`) is not yet defined. |
| 9. Stage 2 dataset ID preservation | **PASS** | `PM01`, `PM04`–`PM06`, `PM11`, `PM12`, `PM14`, `S01`, `F01`, `T01`–`T07` are preserved and cross-referenced to `DS-APE-01`–`06` and `DS-FIN-01`. |
| 10. No invented company data/rules | **PASS (with `ISS-3A-02` caveat)** | Zero fictional company records created; enum `CHECK` lists should be relaxed so they are not mistaken for verified company rules. |

---

## 3. PostgreSQL 15+ Compatibility Audit (`ISS-3A-03`, `ISS-3A-05`)

- **Local Environment Status:** `psql` is not installed and the Docker Desktop daemon is not running (`docker info` exited with code 1). **Live PostgreSQL 15+ execution has NOT been performed.**
- **SQLite Limitation:** Earlier validation used in-memory `sqlite3` after stripping `CREATE SCHEMA`, `SET search_path`, `BIGSERIAL`, `TIMESTAMPTZ`, POSIX regex (`~`), and `GENERATED ALWAYS AS ... STORED`. SQLite execution does **not** prove PostgreSQL compatibility.
- **Syntax Review Notes:**
  - `CREATE SCHEMA IF NOT EXISTS`, `TIMESTAMPTZ`, `BIGSERIAL`, `~` regex, and `GENERATED ALWAYS AS (quantity * unit_cost_inr) STORED` are valid PostgreSQL 15+ syntax.
  - `line_cost_inr` omits `NOT NULL` in DDL while `Data_Dictionary.xlsx` marks it `Nullable = NO`.
  - `updated_at` defaults to `CURRENT_TIMESTAMP` on `INSERT` only; PostgreSQL requires a `BEFORE UPDATE` trigger to auto-refresh `updated_at` on `UPDATE` (`ISS-3A-05`).
- **Remaining Validation Requirement:** Execute [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) against a live PostgreSQL 15+ instance (and test `INSERT`/`UPDATE`/`UPSERT` edge cases) before Stage 3B sign-off.

---

## 4. Data Dictionary Audit (`ISS-3A-01`)

Automated comparison of [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) against [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) (`Column_Dictionary` sheet):

- **Total SQL Columns:** `105`
- **Total Data Dictionary Columns:** `74`
- **Missing from Data Dictionary:** **`31` columns** (`customer_reference.created_at/updated_at`, `warranty_reference.exclusions_summary/active_flag/created_at`, `equipment_master.manufacturing_year/dispatch_date/sat_date/created_at/updated_at`, `amc_contracts.created_at/updated_at`, `engineer_reference.active_flag/created_at`, `service_tickets.first_response_at/resolution_summary/created_at/updated_at`, `service_assignments.assigned_at/site_arrival_at/site_departure_at/travel_distance_km/created_at`, `spare_parts_master.uom/criticality_tier/active_flag/created_at`, `spare_parts_usage.is_warranty_covered/actual_lead_time_days/replaced_at/created_at`).
- **Type Mismatches:** `0`
- **Nullability Mismatches:** `1` (`spare_parts_usage.line_cost_inr`: SQL `YES` vs. Dictionary `NO`).
- **Management Confirmation Markers:** `Data_Dictionary.xlsx` lacks a dedicated column flagging which fields/assumptions require management confirmation in Stage 3B.

---

## 5. Business Logic Audit (`ISS-3A-04`, `ISS-3A-06`)

All 9 analytical areas (installed equipment, service tickets, service history, warranty coverage, AMC tracking, service cost, repeat visits, spare-parts consumption, and engineer assignments) are structurally supported, subject to two refinements:
1. **Cost Dual-Storage Precedence (`ISS-3A-04`):** `service_tickets` stores `travel_cost_inr` and `parts_cost_inr` while `service_assignments` and `spare_parts_usage` store line-item costs. A formal precedence rule (e.g., sum child line items when present; fall back to ticket header summary when absent) must be documented to prevent double-counting.
2. **Derived `amc_status` View (`ISS-3A-06`):** Define a proposed view (`v_equipment_amc_status`) to expose current unit-level AMC status cleanly for Power BI.

---

## 6. Workspace Audit (`ISS-3A-07`)

- `D:\AureoleBI\docs\stage1\` — **Present, Empty**
- `D:\AureoleBI\source_docs\` — **Present, Empty**
- `aureole_stage1_report.md` — **Not found** in `D:\AureoleBI\` or in `D:\downloads\Aureole_Antigravity_Research_Pack\`.
- **Recoverable Original Research Pack:** Confirmed present at `D:\downloads\Aureole_Antigravity_Research_Pack\Aureole_Antigravity_Research_Pack\` containing:
  - `README.md`
  - `# AUREOLE GROUP MASTER BUSINESS INT.txt`
  - `01_Original_Gemini_Research/Original_Gemini_Aureole_Process_Equipment_Research.txt`
  - `02_Company_and_Group_Research/Company_and_Group_Research.md`
  - `03_Product_Catalogues_and_Website_Sources/Product_Catalogue_and_Website_Index.md`
  - `04_Project_Notes_and_Requirements/Antigravity_Instructions.md`
  - `04_Project_Notes_and_Requirements/Project_Notes_and_Analytics_Opportunities.md`
- Stage 1 outputs remain preserved in `D:\AureoleBI\docs\registers\` and `D:\AureoleBI\docs\analysis\`. No missing original documents were fabricated.
