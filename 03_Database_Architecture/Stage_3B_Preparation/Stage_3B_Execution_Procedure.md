# Aureole Process Equipment (APE) — Stage 3B Execution Procedure (PREPARATION ONLY)

**Stage:** 3B — Management Validation & Schema Finalisation  
**Current Status:** **`BLOCKED`** *(Preparation templates only — DO NOT EXECUTE Stage 3B)*  
**Date:** 2026-12-02  

---

## 1. Mandatory Entry Prerequisites (All 4 Gates Must Pass)

Stage 3B **cannot start** until all four prerequisites below are formally recorded:
1. **`MC-01`–`MC-06` Resolved:** Written management responses received and logged in `Project_Status.md` and `Aureole_Data_Inventory.xlsx`.
2. **APE Pilot Approved (`MC-04`):** Written confirmation of APE Service Operations as Pilot #1 and named sponsor (`MC-05`).
3. **Data Ownership & Extraction Permissions (`MC-06`):** Written Data Owner sign-off (`CP-01`) and anonymisation protocol (`CP-02`) confirmed.
4. **Authorised Sample Exports Delivered:** Representative anonymised sample exports (20–50 rows for `PM01`, `PM06`, `PM05`, plus policy docs for `PM04`) received in an authorised local raw landing directory.

---

## 2. Step-by-Step Stage 3B Execution Procedure (Once Unblocked)

| Step | Action | Template / Output Used |
|---|---|---|
| **Step 1: Log Receipt & Verify Anonymisation** | Verify zero customer/engineer PII in delivered files; assign `batch_id` and SHA-256 hash; record receipt. | [TEMPLATE_Dataset_Receipt_Register.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Dataset_Receipt_Register.xlsx) |
| **Step 2: Profile Raw Sample Files** | Inspect row counts, column names, date formats, null rates, duplicates, and distinct category labels without assuming Stage 3A defaults. | [TEMPLATE_Data_Profiling_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Data_Profiling_Report.md) |
| **Step 3: Assess Joinability & Data Quality** | Test `unit_id` join coverage between `PM01` (Installed Base) and `PM06` (Service Tickets), check `install_date` completeness, and reconcile cost fields. | [TEMPLATE_Data_Quality_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Data_Quality_Report.md) |
| **Step 4: Map Source Columns to Target Schema** | Map every actual column from ERP/Excel/Tally exports (`T01`–`T07`) to `ape_service` columns and `ref_*` lookups; flag missing fields. | [TEMPLATE_Source_to_Target_Mapping.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Source_to_Target_Mapping.xlsx) |
| **Step 5: Raise Schema Change Requests** | Document every DDL addition, removal, datatype resize, or view-rule revision (`v_equipment_amc_status`, `v_ticket_cost_summary`) required by real data. | [TEMPLATE_Schema_Change_Request.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Schema_Change_Request.md) |
| **Step 6: Validate Updated DDL on PostgreSQL 15+** | Apply approved changes to `Updated_Database_Schema.sql` and `Updated_Data_Dictionary.xlsx`; load sample rows in isolated `ape_service_dev` DB and record test results. | [TEMPLATE_Data_Validation_Results.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Data_Validation_Results.md) |
| **Step 7: Stage 3B Sign-Off** | Produce `Stage_3B_Validation_Report.md` and promote schema to `Stage 4` ETL readiness only after sponsor sign-off. | `Stage_3B_Validation_Report.md` *(created only during Stage 3B)* |

> [!CAUTION]
> **Synthetic Data Boundary:** If a separate UI/pipeline demonstration is requested before real data arrives, synthetic data must stay strictly isolated in a clearly labelled development schema (`ape_service_dev` — `"SYNTHETIC — NOT COMPANY DATA"`) and must **never** be entered into Stage 3B profiling or quality reports.
