# Stage 3B Data Specification — `PM05` (`DS-APE-03`): AMC Contract Register

- **Document Status:** `PREPARATION ONLY — BLOCKED PENDING MC-02, MC-03 & MC-06`
- **Source Priority:** Tier 1B / High Value
- **Target Table(s):** `ape_service.amc_contracts`, `ape_service.ref_amc_contract_types`
- **Target View:** `ape_service.v_equipment_amc_status`
- **Authoritative Schema Version:** `v2.0` (PostgreSQL `16.14` validated on `aureole_ape_dev`)

---

## 1. Business Purpose & Requested Sample Scope

Tracks Annual Maintenance Contracts (AMC) per installed equipment unit to evaluate active AMC coverage %, renewal pipeline (`Upcoming` / `Expired`), contract fee revenue vs. servicing cost margin, and preventive-maintenance visit compliance.

- **Prerequisite Business Clarification (`MC-02` / `BA-06`):** First confirm whether APE operates a formal AMC programme, how renewals/cancellations are recorded, and whether post-expiry grace periods exist.
- **Sample Request Scope (Stage 3B Profiling Only):** 20–50 representative **pre-anonymised** contract records covering Active, Expired, Pending/Upcoming, Renewed, and Cancelled cases (plus last 24 months renewal history if available).
- **Expected Format & Source System:** `CSV` or `.xlsx` (actual ERP / Tally / Excel AMC register pending **`MC-02` & `MC-03`**).

---

## 2. Field-Level Specification & Validation Rules

| Business Field | Target PostgreSQL Column (`ape_service`) | Data Type | Mandatory in Source? | Nullability in DDL | Key / FK Role | Validation & Quality Rule |
|---|---|---|---|---|---|---|
| **Contract Identifier** | `amc_contracts.amc_contract_id` | `VARCHAR(30)` | **Mandatory** | `NOT NULL` | **`PK`** | `chk_amc_text_nonblank` (`LENGTH(TRIM(amc_contract_id)) > 0`); uniquely identifies each contract term/renewal. |
| **Covered Equipment Identifier** | `amc_contracts.unit_id` | `VARCHAR(30)` | **Mandatory** | `NOT NULL` | **`FK`** (`equipment_master`) + `idx_amc_unit` | `VR-AMC-01`: must match valid `PM01` unit; handle multi-unit blanket contracts by expanding `1` row per covered `(amc_contract_id_unit_seq, unit_id)` if `PM05` is customer-level rather than unit-level. |
| **Anonymised Customer Identifier** | `amc_contracts.customer_id` | `VARCHAR(20)` | **Mandatory** | `NOT NULL` | **`FK`** (`customer_reference`) | Must match deterministic `CUST_0001..` surrogate used in `PM01` (`^CUST_[A-Za-z0-9_-]+$`, max `20` chars per `CF-01`). |
| **Contract Type / Coverage Tier** | `amc_contracts.contract_type` | `VARCHAR(40)` | Recommended | `NOT NULL DEFAULT 'UNCLASSIFIED'` | **`FK`** (`ref_amc_contract_types`) | Candidate tiers (`Comprehensive`, `Non_Comprehensive`, `PM_Only`, `Calibration_Only`, `Warranty_Extended`) remain `PROPOSED`; extend via `INSERT` after `MC-02`. |
| **Contract Start & End Dates** | `amc_contracts.start_date`, `end_date` | `DATE` | **Mandatory** | `NOT NULL` | Index `idx_amc_dates_status` | `chk_amc_dates` (`end_date >= start_date`); `VR-AMC-02`: parse Indian/ISO date formats and reject inverted periods. |
| **Annual Contract Fee (INR)** | `amc_contracts.annual_fee_inr` | `NUMERIC(12,2)` | Recommended / Where available | `NOT NULL DEFAULT 0.00` | — | `chk_amc_fee_nonneg` (`>= 0`); `VR-AMC-03`: clarify GST-exclusive vs GST-inclusive basis in `MC-02`/`MC-03`. |
| **Entitled PM Visits per Year** | `amc_contracts.entitled_pm_visits` | `SMALLINT` | Optional | `NOT NULL DEFAULT 0` | — | `chk_amc_pm_visits` (`>= 0`). |
| **Contract Renewal / Lifecycle Status** | `amc_contracts.renewal_status` | `VARCHAR(30)` | Recommended | `NOT NULL DEFAULT 'Pending'` | Index `idx_amc_dates_status` | `chk_amc_text_nonblank`; check exact cancellation wording (`Cancelled`, `Terminated`, `Hold`) in Stage 3B for `v_equipment_amc_status` alignment. |

---

## 3. Multiple Contracts, Date-Overlap Checks & Relationship Validation

1. **Multiple Contracts per Equipment (`0..N` -> `1:1` View Grain):**
   - `ape_service.amc_contracts` deliberately supports multiple historical, active, and upcoming renewal rows per `unit_id`.
   - `ape_service.v_equipment_amc_status` deterministically collapses `0..N` contracts to **1 row per `unit_id`** using priority **`Active > Upcoming > Expired > Unavailable`**, inclusive date boundaries (`CURRENT_DATE BETWEEN start_date AND end_date`), and excludes `'Cancelled'` rows (`ISS-3A-06`).
2. **Date-Overlap Checks (`VR-AMC-04`):**
   - `v_equipment_amc_status` computes `active_contract_count` and sets `has_overlapping_active_contracts = TRUE` whenever a single `unit_id` has `> 1` concurrent non-cancelled contracts active on `CURRENT_DATE`.
   - Any overlap detected in `PM05` sample profiling must be surfaced in Stage 3B Data Quality reporting (e.g., duplicate data entry vs. early renewal overlap vs. superseded contract missing `'Cancelled'` flag).
3. **Relationship & Grain Check:**
   - Validate whether APE issues one contract ID across multiple machines (`1` contract -> `N` units). If yes, Stage 3B `SCR` / ETL mapping will split or assign composite key `<contract_no>-<unit_seq>` and document parent agreement reference.
4. **Anonymisation (`CP-02` / `ANON-01`–`ANON-05`):**
   - Use identical customer surrogate mapping (`CUST_0001`, ...) as `PM01` so unit-customer consistency can be verified without exposing customer names or contract contact PII.
