# Aureole Process Equipment (APE) — AMC Status View Documentation (`ISS-3A-06`)

**Issue Addressed:** `ISS-3A-06` (AMC Status Reporting View Missing — `MEDIUM`)  
**View Name:** `ape_service.v_equipment_amc_status`  
**Definition Location:** [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0`, Section 5)  
**Status:** `PROPOSED` *(Unconfirmed business rules require `MC-02` validation in Stage 3B)* — *Technical behaviour verified on PG 16.14 (`PG-T09`, `PG-T10`, `PG-S06`); business rules pending `MC-02`.*

---

## 1. Purpose & Equipment-to-Contract Relationship

Stage 2 dataset `PM01` (`DS-APE-01`) includes an equipment-level `amc_status` attribute, whereas Stage 3A normalised AMC contracts into `ape_service.amc_contracts` (`PM05` / `DS-APE-03`).

- **Cardinality:** `equipment_master` (`1`) -> `amc_contracts` (`0..N`) joined on `unit_id`.
- **View Grain:** `v_equipment_amc_status` guarantees **exactly 1 row per `equipment_master.unit_id`** (`LEFT JOIN` to ranked contract CTE + aggregate count CTE), preventing row fan-out in Power BI equipment-health reports.

---

## 2. Derived AMC Status Definitions (`PROPOSED`)

For each non-cancelled row in `amc_contracts` (`UPPER(TRIM(renewal_status)) <> 'CANCELLED'`) with valid dates:

| Derived Status | Priority Rank | Date / Condition Logic (`CURRENT_DATE` Boundary) |
|---|---|---|
| **`Active`** | `1` (Highest) | `start_date IS NOT NULL AND end_date IS NOT NULL AND CURRENT_DATE BETWEEN start_date AND end_date` *(both `start_date` and `end_date` are inclusive boundaries)* |
| **`Upcoming`** | `2` | No `Active` contract exists for the unit, and at least one non-cancelled contract has `start_date > CURRENT_DATE` |
| **`Expired`** | `3` | No `Active` or `Upcoming` contract exists for the unit, and at least one non-cancelled contract has `end_date < CURRENT_DATE` |
| **`Unavailable`** | `4` (Fallback) | Zero contracts exist in `amc_contracts` for `unit_id`, OR only `'Cancelled'` contracts exist, OR contract dates are missing (`NULL`) |

---

## 3. Edge-Case & Boundary Handling

1. **Date Boundary Conditions:**
   - On the exact `start_date` (`start_date = CURRENT_DATE`) or exact `end_date` (`end_date = CURRENT_DATE`), `CURRENT_DATE BETWEEN start_date AND end_date` evaluates `TRUE`, classifying the contract as **`Active`**.
   - On `end_date + 1 day`, the contract transitions automatically to **`Expired`** (unless an `Upcoming` or renewed `Active` contract starts on that date).
   - `days_until_expiry` computes `(rc.end_date - CURRENT_DATE)` in PostgreSQL (`INTEGER` days; negative values indicate days since expiry for `Expired` contracts).
2. **Missing Contract Information / `NULL` Dates:**
   - Although `amc_contracts` currently enforces `start_date DATE NOT NULL` and `end_date DATE NOT NULL`, the view explicitly tests `WHEN c.start_date IS NULL OR c.end_date IS NULL THEN 'Unavailable'` so future schema relaxation cannot produce false `Active` or `Expired` classifications.
   - Units with zero rows in `amc_contracts` return `derived_amc_status = 'Unavailable'`, `total_contract_rows = 0`, `active_contract_count = 0`, and `has_overlapping_active_contracts = FALSE`.
3. **Multiple Contracts & Renewals:**
   - **Expired + Current Active:** Prioritises `Active` (Rank 1).
   - **Expired + Upcoming Renewal:** Prioritises `Upcoming` (Rank 2; selects earliest upcoming `start_date ASC`).
   - **Multiple Expired Historical Contracts:** Selects most recently expired (`end_date DESC`).
   - **Overlapping Active Contracts:** Selects the contract with latest `end_date DESC` (tie-broken by `start_date DESC`, `amc_contract_id DESC`) and sets `has_overlapping_active_contracts = TRUE` (`active_contract_count > 1`) so Stage 4/5 DQ dashboards flag the overlap (`VR-AMC-04`).

---

## 4. Proposed Assumptions Requiring Management Confirmation (`MC-02`)

> [!IMPORTANT]
> None of the AMC business rules below are confirmed yet by APE management:
> 1. Whether APE operates a formal AMC programme and tracks renewal start/end dates (`MC-02`).
> 2. Whether expired contracts have an operational **grace period** (e.g., 15 or 30 days) before service becomes billable.
> 3. Exact wording/status codes used for cancelled or suspended contracts (`Cancelled`, `Terminated`, `Hold`).
> 4. Whether an equipment unit still inside manufacturer warranty (`equipment_master.warranty_end_date >= CURRENT_DATE`) can simultaneously carry an `Upcoming` or `Active` AMC contract.
