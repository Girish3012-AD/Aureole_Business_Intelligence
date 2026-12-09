# AUREOLEBI — REAL-DATA READINESS & CONTROLLED INTAKE VALIDATION REPORT (`PM01`, `PM04`, `PM05`, `PM06`)

- **Document ID:** `BA-REP-02-20261207`
- **Phase Reference:** Phase 3 — Real-Data Readiness & Controlled Intake Specifications
- **Real APE Files Received to Date:** **`0` files (`BLOCKED` on `T1-007` / `MC-01`..`MC-06`)**
- **Epistemic Control:** Zero real company data has been invented or substituted. Synthetic fixtures in `scripts/ingestion/fixtures/` and `AureoleBI_Synthetic_Stage3B_DryRun/` are strictly segregated as Workstream A technical test vectors.

---

## 1. Controlled Intake Summary Matrix (`PM01`, `PM04`, `PM05`, `PM06`)

| Dataset ID | Source Name | Allowed Formats & Filename Contract | Target Schema & Tables (`ape_service` v2.0) | Mandatory Surrogate & PII Rules (`CP-02` / `ANON-01`..`05`) | Provisional Data Owner & Release Gate | Current Real-Data Status |
|---|---|---|---|---|---|---|
| **`PM01`** | Equipment Master / Installed Base Register | `CSV` or `.xlsx`<br>`^PM01_BATCH_\d{8}_\d{3}_[a-f0-9]{8}\.(csv\|xlsx)$` | `customer_reference`, `warranty_reference`, `equipment_master` (`14` cols), `ref_client_segments` | `customer_id ~ '^CUST_[A-Za-z0-9_-]+$'` (`<=20` chars `CF-01`); zero legal customer names, street addresses, PINs, phones, emails, GSTIN/PAN; APE units only (`ANON-05`). | APE Service Head / Sales Operations (`Pending MC-06` signed `mc06_release_ref`) | **`0 FILES RECEIVED` (`BLOCKED`)** |
| **`PM04`** | Warranty Terms & Policy (**Documentary Source**) | `PDF` or `.txt` (`CF-04` Opt F1; `.docx` exported to `PDF`/`TXT`)<br>`^PM04_BATCH_\d{8}_\d{3}_[a-f0-9]{8}\.(pdf\|txt)$` | `warranty_reference` (`9` cols: `warranty_policy_id VARCHAR(20)` `CF-03`, `standard_warranty_months 0..120`, coverage booleans) | Redact customer names, commercial quote values, site addresses, contact phones/emails, and signatures before export (`ANON-02`/`ANON-04`). | APE Sales Head / Service Leadership (`Pending MC-06` signed `mc06_release_ref`) | **`0 FILES RECEIVED` (`BLOCKED`)** |
| **`PM05`** | AMC Contract Register | `CSV` or `.xlsx`<br>`^PM05_BATCH_\d{8}_\d{3}_[a-f0-9]{8}\.(csv\|xlsx)$` | `amc_contracts` (`10` cols), `ref_amc_contract_types`, `v_equipment_amc_status` (`1:1` unit grain) | `customer_id ~ '^CUST_[A-Za-z0-9_-]+$'` (`<=20` chars `CF-01`, identical cross-walk as `PM01`); zero customer names, GSTINs, bank details, or contact PII. | APE Service / Accounts Lead (`Pending MC-02` AMC confirmation & `MC-06` release) | **`0 FILES RECEIVED` (`BLOCKED`)** |
| **`PM06`** | Service Tickets & Breakdown Log | `CSV` or `.xlsx`<br>`^PM06_BATCH_\d{8}_\d{3}_[a-f0-9]{8}\.(csv\|xlsx)$` | `service_tickets` (`20` cols), `ref_ticket_types`, `ref_failure_modes`, `v_ticket_cost_summary` (+ `service_assignments` under `CF-05` `OPT_C1`) | `engineer_id ~ '^ENG_[A-Za-z0-9_-]+$'` (`<=20` chars) if present; scrub emails, 10-digit mobile numbers, PAN/GSTIN/Aadhaar, and names from `resolution_summary` (`ANON-03`/`04`). | APE Service Coordinator / Field Service Lead (`Pending MC-06` signed `mc06_release_ref`) | **`0 FILES RECEIVED` (`BLOCKED`)** |

> **Explicit Scope Exclusions (`DEC-023`):** `PM11` (Field Engineer Assignment Log) and `PM12` (Service Spare Parts Log) are disabled by default (`SCR_AUTHORIZATION_ENABLED = False` in `scripts/ingestion/contracts.py`) and rejected with `EXIT=3` unless a formal Scope Change Request (`SCR`) is signed. Manufacturing (`M01`–`M18`) and Inventory (`I01`–`I14`) are out of Pilot #1 scope.

---

## 2. Dataset-by-Dataset Controlled Intake & Verification Specifications

### 2.1 `PM01` — Equipment Master / Installed Base Register
- **Expected File Structure:** Single header row + `20–50` pre-anonymised rows (Stage 3B sample) or full installed base (Stage 4 production). UTF-8 CSV or single-sheet `.xlsx` (no hidden worksheets, comments, or defined-name PII leaks — enforced by `AUD-04`).
- **Allowed Header Whitelist (`contracts.py`):**
  - **Mandatory Columns (`4`):** `unit_id`, `model_type`, `product_family`, `customer_id`
  - **Optional Columns (`13`):** `chamber_capacity_liters`, `control_type`, `client_segment`, `region`, `state_or_country`, `warranty_policy_id`, `manufacturing_year`, `dispatch_date`, `install_date`, `sat_date`, `warranty_start_date`, `warranty_end_date`, `lifecycle_status`
- **Source-to-Target Mapping & Data Types (`SMAP-001`..`SMAP-017`):**
  - `unit_id` -> `ape_service.equipment_master.unit_id` (`VARCHAR(30) PRIMARY KEY`, canonical `UPPER(TRIM(unit_id))` via `normalizer.py`)
  - `customer_id` -> `ape_service.customer_reference.customer_id` & `equipment_master.customer_id` (`VARCHAR(20) NOT NULL`, enforced by `CF-01`)
  - `region` -> `ape_service.customer_reference.region` (`VARCHAR(50) NOT NULL DEFAULT 'Unknown'`, enforced by `CF-02`)
  - `warranty_policy_id` -> `ape_service.equipment_master.warranty_policy_id` (`VARCHAR(20) NULL`, FK to `warranty_reference`, enforced by `CF-03`)
  - `chamber_capacity_liters` -> `INTEGER NULL` (`CHECK > 0`)
  - `manufacturing_year` -> `SMALLINT NULL` (`CHECK BETWEEN 1995 AND 2035`)
  - `dispatch_date`, `install_date` (`NULL` permitted per `ISS-3A-02`), `sat_date`, `warranty_start_date`, `warranty_end_date` -> `DATE NULL`
- **Validation & Quarantine Rules:**
  - `CF-08`: Intra-batch and cross-batch case-folded `unit_id` collisions (`eq-001` vs `EQ-001`) quarantined as `CF08_CASE_FOLDED_PK_COLLISION`.
  - `VR-EQP-04` / `VR-EQP-05` / `VR-EQP-06`: Chronological date order (`install_date >= dispatch_date`, `sat_date >= install_date`, `warranty_end_date >= warranty_start_date`); violations quarantined as `DATE_CHRONOLOGY_VIOLATION`.

---

### 2.2 `PM04` — Documentary Warranty Terms & Policy
- **Expected File Structure:** Unstructured documentary policy file in `.pdf` or `.txt` format (`CF-04` Opt F1; `.docx` files must be saved as `.pdf` or `.txt` prior to receipt registration).
- **9 Mandatory Extraction Attributes (`PM04_Warranty_Document_Extraction_Checklist.md`):**
  1. `warranty_policy_id` (`VARCHAR(20) PRIMARY KEY` per `CF-03`)
  2. `model_type` (`VARCHAR(60) NOT NULL`)
  3. `standard_warranty_months` (`SMALLINT NOT NULL`, DDL `CHECK BETWEEN 0 AND 120`)
  4. `parts_covered` (`BOOLEAN NOT NULL`)
  5. `labour_covered` (`BOOLEAN NOT NULL`)
  6. `travel_covered` (`BOOLEAN NOT NULL`)
  7. `consumables_excluded` (`BOOLEAN NOT NULL`)
  8. `effective_from` (`DATE NOT NULL`), `effective_to` (`DATE NULL`, `CHECK effective_to >= effective_from`), `active_flag` (`BOOLEAN NOT NULL`)
  9. `exclusions_summary` (`TEXT NULL`) + contractual warranty start-date trigger rule (`BA-03`)
- **PII & Security Controls:** Full text extracted from `.pdf`/`.txt` is scanned line-by-line by `pii_scanner.py` (`ANON-04` email/mobile/PAN/GSTIN/Aadhaar/IFSC patterns and `ANON-05` non-APE entity tokens). Unextractable or encrypted PDFs are rejected (`PDF_TEXT_UNEXTRACTABLE`).

---

### 2.3 `PM05` — AMC Contract Register
- **Expected File Structure:** Single header row + `20–50` pre-anonymised contract rows (Stage 3B sample). UTF-8 CSV or single-sheet `.xlsx`.
- **Allowed Header Whitelist (`contracts.py`):**
  - **Mandatory Columns (`5`):** `amc_contract_id`, `unit_id`, `customer_id`, `start_date`, `end_date`
  - **Optional Columns (`4`):** `contract_type`, `annual_fee_inr`, `entitled_pm_visits`, `renewal_status`
- **Source-to-Target Mapping & Data Types:**
  - `amc_contract_id` -> `ape_service.amc_contracts.amc_contract_id` (`VARCHAR(30) PRIMARY KEY`, canonical `UPPER(TRIM(...))`)
  - `unit_id` -> `ape_service.amc_contracts.unit_id` (`VARCHAR(30) NOT NULL`, FK -> `equipment_master.unit_id`)
  - `customer_id` -> `ape_service.amc_contracts.customer_id` (`VARCHAR(20) NOT NULL`, FK -> `customer_reference.customer_id`, `CF-01`)
  - `start_date`, `end_date` -> `DATE NOT NULL` (`CHECK end_date >= start_date`)
  - `annual_fee_inr` -> `NUMERIC(12,2) NOT NULL DEFAULT 0.00` (`CHECK >= 0`)
  - `entitled_pm_visits` -> `SMALLINT NOT NULL DEFAULT 0` (`CHECK >= 0`)
- **Validation & Quarantine Rules:**
  - `VR-AMC-01`: Orphan `unit_id` absent from `equipment_master` is quarantined into `staging.dq_quarantine` (`FK_ORPHAN_UNIT_ID`), never silently dropped.
  - `VR-AMC-02`: Inverted contract periods (`end_date < start_date`) quarantined as `AMC_DATE_ORDER_VIOLATION`.
  - `VR-AMC-04`: Overlapping active contracts on the same `unit_id` are flagged via `v_equipment_amc_status.has_overlapping_active_contracts`.

---

### 2.4 `PM06` — Service Tickets & Breakdown Log
- **Expected File Structure:** Single header row + `20–50` pre-anonymised service tickets (Stage 3B sample). UTF-8 CSV or single-sheet `.xlsx`.
- **Allowed Header Whitelist (`contracts.py`):**
  - **Mandatory Columns (`3`):** `ticket_id`, `unit_id`, `reported_at`
  - **Optional Columns (`17`):** `amc_contract_id`, `parent_ticket_id`, `first_response_at`, `resolved_at`, `ticket_type`, `failure_mode`, `severity`, `ticket_status`, `is_warranty_claim`, `downtime_hours`, `first_time_fix_flag`, `repeat_visit_flag`, `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr`, `engineer_id`, `resolution_summary`
- **Source-to-Target Mapping & Data Types:**
  - `ticket_id` -> `ape_service.service_tickets.ticket_id` (`VARCHAR(30) PRIMARY KEY`, canonical `UPPER(TRIM(...))` with `CF-08` case-insensitive collision check)
  - `unit_id` -> `ape_service.service_tickets.unit_id` (`VARCHAR(30) NOT NULL`, FK -> `equipment_master.unit_id`)
  - `severity` -> `ape_service.service_tickets.severity` (`VARCHAR(30) NOT NULL DEFAULT 'Unclassified'`, `CF-02`)
  - `reported_at`, `first_response_at`, `resolved_at` -> `TIMESTAMPTZ` (IST `+05:30`)
  - `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr` -> `NUMERIC(12,2) NOT NULL DEFAULT 0.00` (`CHECK >= 0`)
  - `engineer_id` (`CF-05` policy in `normalizer.py`):
    - **`OPT_C3_EXCLUDE` (Default):** Excluded from `service_tickets` load while preserved in raw batch archive (`0444`).
    - **`OPT_C1_ASSIGNMENT_SYNTHESIS`:** Synthesizes `visit_number = 1` row in `ape_service.service_assignments` (`assignment_id = ASG_<ticket_id>_V1`) and auto-registers `engineer_reference`.
    - **`OPT_C2_DIRECT_COLUMN`:** Supported if an approved `SCR` adds `engineer_id VARCHAR(20)` to `service_tickets`.
- **Validation & Quarantine Rules:**
  - `CF-08`: Case-folded duplicate `ticket_id` (`tkt-101` vs `TKT-101`) quarantined as `CF08_CASE_FOLDED_PK_COLLISION`.
  - `VR-TKT-02`: Orphan `unit_id` quarantined as `FK_ORPHAN_UNIT_ID`.
  - `VR-TKT-03`: Negative response/resolution duration (`resolved_at < reported_at` or `first_response_at < reported_at`) quarantined as `TICKET_TIMESTAMP_CHRONOLOGY_VIOLATION`.
  - `VR-TKT-07`: Self-referencing `parent_ticket_id == ticket_id` quarantined as `SELF_PARENT_TICKET_ID`.
