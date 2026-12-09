# Stage 3B Data Specification — `PM01` (`DS-APE-01`): Equipment Master / Installed Base Register

- **Document Status:** `PREPARATION ONLY — BLOCKED PENDING MC-03, MC-04 & MC-06`
- **Source Priority:** Tier 1 (Must-Have Foundation)
- **Target Table(s):** `ape_service.equipment_master`, `ape_service.customer_reference`, `ape_service.ref_client_segments`
- **Target View:** `ape_service.v_equipment_amc_status`
- **Authoritative Schema Version:** `v2.0` (PostgreSQL `16.14` validated on `aureole_ape_dev`)

---

## 1. Business Purpose & Requested Sample Scope

Defines the installed-equipment population (autoclaves, Pure Steam Generators, ETO sterilizers, distillation plants, stability/process units) used as the fleet denominator for fleet mix, age distribution, service rate (`service_tickets` / unit), warranty eligibility, and AMC coverage %.

- **Sample Request Scope (Stage 3B Profiling Only):** 20–50 representative **pre-anonymised** records across major APE product families (`Horizontal Autoclave`, `Vertical Autoclave`, `PSG`, `ETO`, `Distillation`). Full register extraction occurs only after Stage 3B sign-off.
- **Expected Format & Source System:** `CSV` or `.xlsx` (actual ERP/Tally/Excel system pending **`MC-03`**).

---

## 2. Field-Level Specification & Validation Rules

| Business Field | Target PostgreSQL Column (`ape_service`) | Data Type | Mandatory in Source? | Nullability in DDL | Key / FK Role | Validation & Quality Rule |
|---|---|---|---|---|---|---|
| **Unique Equipment Identifier / Serial No.** | `equipment_master.unit_id` | `VARCHAR(30)` | **Mandatory** | `NOT NULL` | **`PK`** | `chk_equip_text_nonblank` (`LENGTH(TRIM(unit_id)) > 0`); `VR-EQP-01`: must be unique, trimmed, non-blank. |
| **Equipment Model / Variant** | `equipment_master.model_type` | `VARCHAR(60)` | **Mandatory** | `NOT NULL` | Index `idx_equip_model` | `chk_equip_text_nonblank` (`LENGTH(TRIM(model_type)) > 0`). Preserve exact manufacturer model label. |
| **Product Family** | `equipment_master.product_family` | `VARCHAR(40)` | **Mandatory** | `NOT NULL` | — | `chk_equip_text_nonblank` (`LENGTH(TRIM(product_family)) > 0`); e.g., Autoclave, PSG, ETO, Distillation (verified in Stage 3B). |
| **Chamber Volume (Liters)** | `equipment_master.chamber_capacity_liters` | `INTEGER` | Optional | `NULL` | — | `chk_capacity_positive` (`NULL OR > 0`); `VR-EQP-03`: coerce `<= 0` to `NULL` with DQ warning. |
| **Control System Type** | `equipment_master.control_type` | `VARCHAR(30)` | Recommended | `NOT NULL DEFAULT 'Unknown'` | — | `chk_equip_text_nonblank`; `VR-EQP-07`: standardise aliases (`PLC`, `Microprocessor`, etc.) in staging without rejecting unknowns. |
| **Anonymised Customer Identifier** | `equipment_master.customer_id` -> `customer_reference.customer_id` | `VARCHAR(20)` | **Mandatory** | `NOT NULL` | **`FK`** (`customer_reference`) + `idx_equip_customer` | `chk_customer_id_format` (`~ '^CUST_[A-Za-z0-9_-]+$'`, max `20` chars per `CF-01`); `VR-EQP-02`/`VR-CUST-01`: reject raw client names (`CP-02`) and quarantine keys `>20` chars. |
| **Customer Industry Segment** | `customer_reference.client_segment` | `VARCHAR(40)` | Optional (Defaults `'UNCLASSIFIED'`) | `NOT NULL DEFAULT 'UNCLASSIFIED'` | **`FK`** (`ref_client_segments`) | `VR-CUST-02`: map unknown sectors to `'UNCLASSIFIED'` with DQ log unless confirmed in Stage 3B (`BA-01`). |
| **Coarse Geography (Region / State / Country)** | `customer_reference.region`, `state_or_country` | `VARCHAR(50)`, `VARCHAR(60)` | Recommended | `NOT NULL DEFAULT 'Unknown'` | — | `chk_cust_geo_nonblank` (`CF-02`: `region VARCHAR(50)`); `VR-CUST-03`/`ANON-02`: drop street addresses, PIN codes, contacts; keep region/state/country only. |
| **Applicable Warranty Policy ID** | `equipment_master.warranty_policy_id` | `VARCHAR(20)` | Optional (Link if tracked) | `NULL` | **`FK`** (`warranty_reference`) | Must match `warranty_reference.warranty_policy_id` (`VARCHAR(20)` per `CF-03`, extracted from `PM04`) if populated. |
| **Year of Manufacture** | `equipment_master.manufacturing_year` | `SMALLINT` | Optional | `NULL` | — | `chk_mfg_year` (`NULL OR BETWEEN 1995 AND 2035`). Flag out-of-range years in Stage 3B profiling. |
| **Factory Dispatch Date** | `equipment_master.dispatch_date` | `DATE` | Recommended | `NULL` | — | Parse regional `DD/MM/YYYY` or ISO dates cleanly in staging (`Stage 3B` inspection). |
| **Commissioning / Installation Date** | `equipment_master.install_date` | `DATE` | **Optional (`ISS-3A-02`)** | **`NULL`** | — | `chk_install_after_dispatch` (`install_date >= dispatch_date` when both exist); `VR-EQP-04`: retain `NULL install_date` rows in fleet count; exclude from Equipment Age KPIs (`BA-03`). |
| **Site Acceptance Test (SAT) Date** | `equipment_master.sat_date` | `DATE` | Optional | `NULL` | — | `chk_sat_after_install` (`sat_date >= install_date` when both exist); `VR-EQP-05`. |
| **Unit Warranty Window** | `equipment_master.warranty_start_date`, `warranty_end_date` | `DATE` | Recommended | `NULL` | Index `idx_equip_warranty_end` | `chk_warranty_dates` (`warranty_end_date >= warranty_start_date` when both exist); `VR-EQP-06`. Start trigger rule depends on `MC-02` / `PM04`. |
| **Equipment Operational Status** | `equipment_master.lifecycle_status` | `VARCHAR(30)` | Recommended | `NOT NULL DEFAULT 'Unknown'` | Index `idx_equip_status` | `chk_equip_text_nonblank`; `VR-EQP-07`: normalise observed status codes in Stage 3B without hardcoded DDL enum assumptions. |

---

## 3. Duplicate, Referential Integrity & Anonymisation Controls

1. **Duplicate Checks (`VR-EQP-01`):**
   - Check uniqueness on normalised `TRIM(UPPER(unit_id))` in staging before loading `ape_service.equipment_master`.
   - Flag duplicate serial numbers (e.g., refurbished/relocated units vs. entry duplicates) for Data Owner reconciliation (`MC-06`).
2. **Referential Integrity:**
   - Parent `customer_reference` and `warranty_reference` rows **must** load before `equipment_master` (`Data_Import_Strategy.md` Section 2 topological order).
   - `PM01` serves as the master parent for `PM06` (`service_tickets.unit_id`) and `PM05` (`amc_contracts.unit_id`); measure join coverage (`GAP-004`, `GAP-010`) during Stage 3B profiling.
3. **Pre-Export Anonymisation (`CP-02` / `ANON-01`–`ANON-02`, `ANON-05`):**
   - Replace customer legal/trading names offline with deterministic surrogate IDs (`CUST_0001`, `CUST_0002`, ...) matching across `PM01` and `PM05`.
   - Strip contact person names, phone numbers, email addresses, GST numbers, and street addresses prior to export.
   - Include **APE entities only** (`CP-04`; exclude APT, MAH, Auraazion, Adyukta Foods, Mackea Protech, Horus International).
