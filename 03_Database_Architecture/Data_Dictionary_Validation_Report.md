# Aureole Process Equipment (APE) — Data Dictionary Validation Report (`ISS-3A-01`)

**Issue Addressed:** `ISS-3A-01` (Incomplete Data Dictionary — `HIGH`)  
**Validation Date:** 2026-12-02  
**Source SQL DDL:** [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0`)  
**Target Workbook:** [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) (`v2.0`)  
**Result:** **`PASS` (100% SQL-to-Excel Parity Achieved — `ISS-3A-01` Technical Remediation Closed)**

---

## 1. Original Defect vs. Remediation Summary

- **Original Audit Finding (`v1.0`):** `Database_Schema.sql` contained 105 columns across 9 tables, whereas `Data_Dictionary.xlsx` (`v1.0`) contained only 74 rows (31 columns omitted), had a nullability mismatch on `spare_parts_usage.line_cost_inr` (`SQL=YES` vs `Dictionary=NO`), omitted several multi-line `CHECK` constraints, and lacked a management-confirmation dependency flag.
- **Remediation Actions (`v2.0`):**
  1. Programmatically parsed every `CREATE TABLE` and `CONSTRAINT` block in [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) to rebuild `Data_Dictionary.xlsx` (`v2.0`).
  2. Documented **all 14 SQL tables** (5 `ref_*` tables + 9 core/operational tables) and **all 130 columns** (all 105 core/operational columns + 25 reference columns), plus **2 SQL views** (`v_equipment_amc_status`, `v_ticket_cost_summary`).
  3. Corrected `spare_parts_usage.line_cost_inr` in DDL to `GENERATED ALWAYS AS (quantity * unit_cost_inr) STORED NOT NULL` so both DDL and Dictionary enforce `Nullable = NO`.
  4. Added two governance classification columns to `Column_Dictionary`:
     - `Definition Epistemic Status`: `CONFIRMED_GOVERNANCE` | `TECHNICAL_ASSUMPTION` | `UNRESOLVED_BUSINESS_DEF`
     - `Depends on Management Confirmation?`: explicit mapping to `MC-02`, `MC-03`, `MC-04`, `MC-06`, or `Stage 3B`
  5. Corrected multi-line constraint extraction so all `CHECK`, `UNIQUE`, `PRIMARY KEY`, and `FOREIGN KEY` rules appear in full in `Column_Dictionary`.
  6. Embedded automated parity verification results directly into the `Parity_Validation_Report` sheet.

---

## 2. Automated Parity Validation Results

Verified via external agent-scratch automation scripts (`C:\Users\Lenovo\.gemini\antigravity\brain\0fda65d3-89b2-413f-84a8-f6ae814550a1\scratch\verify_stage3a_v2.py` + `C:\Users\Lenovo\.gemini\antigravity\brain\0fda65d3-89b2-413f-84a8-f6ae814550a1\scratch\build_data_dictionary.py` — unarchived scratch utilities outside `D:\AureoleBI\`, with parity outputs embedded in `Data_Dictionary.xlsx!Parity_Validation_Report`):

| Parity Metric | `v1.0` Baseline | `v2.0` Verified Result | Status |
|---|---|---|---|
| **Tables in SQL DDL** | 9 | **14** (5 `ref_*` + 9 core/ops) | `PASS` |
| **Core/Operational SQL Columns** | 105 | **105** | `PASS` |
| **Reference Table SQL Columns** | 0 | **25** (5 tables × 5 cols) | `PASS` |
| **Total Columns in SQL DDL** | 105 | **130** | `PASS` |
| **Columns in `Column_Dictionary`** | 74 | **130** | `PASS` |
| **Missing SQL Columns** | 31 | **0** | `PASS` |
| **Extra Dictionary Columns** | 0 | **0** | `PASS` |
| **Data Type Mismatches** | 0 | **0** | `PASS` |
| **Nullability Mismatches** | 1 (`line_cost_inr`) | **0** | `PASS` |
| **Default Value Mismatches** | Not checked | **0** | `PASS` |
| **Views Documented (`Views_Summary`)** | 0 | **2** | `PASS` |

---

## 3. Epistemic Distribution Across 130 Columns

- **`UNRESOLVED_BUSINESS_DEF`:** Columns whose exact business meaning, allowed values, thresholds, or source-system format require `MC-01`–`MC-06` and Stage 3B sample inspection (e.g., `client_segment`, `failure_mode`, `install_date`, `contract_type`, `is_warranty_claim`, `annual_fee_inr`, `travel_cost_inr`).
- **`TECHNICAL_ASSUMPTION`:** Structural/BI engineering fields (`assignment_id`, `usage_id`, `created_at`, `updated_at`, `active_flag`, `line_cost_inr`).
- **`CONFIRMED_GOVERNANCE`:** Mandatory anonymisation & provenance fields grounded in Stage 2 governance principles `CP-01`–`CP-04` (`customer_id` `^CUST_*`, `engineer_id` `^ENG_*`, `classification_status`).

---

## 4. Remaining Dependencies

- **Technical:** None for dictionary parity (`ISS-3A-01` closed).
- **Business Validation (Stage 3B `BLOCKED`):** Columns tagged `UNRESOLVED_BUSINESS_DEF` cannot be promoted to `CONFIRMED` until management confirmations (`MC-01`–`MC-06`) and authorised sample exports (`PM01`, `PM04`, `PM05`, `PM06`) are inspected.
