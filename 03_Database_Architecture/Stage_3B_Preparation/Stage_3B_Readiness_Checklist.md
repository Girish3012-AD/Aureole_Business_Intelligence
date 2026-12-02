# Aureole Process Equipment (APE) — Stage 3B Entry Criteria & Readiness Checklist

- **Stage Target:** Stage 3B — Management Validation, Sample Profiling & Schema Finalisation
- **Current Stage 3B Status:** **`BLOCKED`** *(Preparation complete; zero management sign-offs or real data received)*
- **Last Updated:** `2026-12-02`

> [!CAUTION]
> **Gate Governance Rule (Part 5):** Completing Stage 3A technical validation (`PostgreSQL 16.14 PASS`) and creating Stage 3B preparation documents does **NOT** unblock Stage 3B. Stage 3B may move from **`BLOCKED`** to **`READY`** **only** when all required gates below are satisfied with documented evidence.

---

## 1. Classification Legend

- **`Required Approval`:** Formal executive / Data Owner / Sponsor sign-off required before handling company exports or promoting schema rules.
- **`Required Information`:** Operational / systems facts required from APE or Group leads (`MC-01`–`MC-06`) + documentary policy evidence.
- **`Required Technical Preparation`:** Verified engineering controls (`PostgreSQL 16.14`, anonymisation checklists, source mappings, least-privilege roles, workflow docs).
- **`Optional Future Enhancement`:** Non-blocking enhancements for Stage 4–6 (e.g., automated incremental connectors, `PM14` PLC telemetry ingestion).

---

## 2. Formal 10-Point Stage 3B Entry Readiness Checklist

| Gate # | Condition / Prerequisite | Gate Category | Current Status | Verification Evidence Required to Mark `MET` |
|---|---|---|---|---|
| **1** | **Management Confirmations `MC-01` to `MC-06` Addressed & Approved** | `Required Approval` + `Required Information` | **`NOT MET (BLOCKED)`** | Written answers & approvals logged in [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md) and [Aureole_Data_Inventory.xlsx](file:///D:/AureoleBI/docs/stage2/Aureole_Data_Inventory.xlsx). |
| **2** | **Formal APE Pilot #1 Mandate Confirmed (`MC-04`)** | `Required Approval` | **`NOT MET (BLOCKED)`** | Written MD/Leadership confirmation designating APE Service Operations as Pilot #1 and confirming target KPIs. |
| **3** | **Authorised Data Owner & Extraction Authority Identified (`MC-06`, `CP-01`)** | `Required Approval` | **`NOT MET (BLOCKED)`** | Named APE Data Owner(s) authorised to extract and anonymise `PM01`, `PM06`, `PM05`, `PM04` (`MC-06` sign-off). |
| **4** | **Four Priority Source Requests Addressed (`PM01`, `PM06`, `PM05`, `PM04`)** | `Required Information` | **`PREPARED / AWAITING DELIVERY`** | Specifications & checklist issued ([Initial_Data_Request_Checklist.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Initial_Data_Request_Checklist.xlsx) & `Stage_3B_Specifications/`); awaits actual source responses & ERP identification (`MC-03`). |
| **5** | **Actual Pre-Anonymised Source Samples & Documentary Policy Received** | `Required Information` | **`NOT MET (BLOCKED)`** | Receipt logged in `Dataset_Receipt_Register.xlsx` (`20–50` anonymised rows for `PM01`, `PM06`, `PM05` + actual `PM04` policy doc; SHA-256 recorded; 0 PII verified). |
| **6** | **Source-to-Target Mappings Reviewed** | `Required Technical Preparation` | **`PARTIAL (TEMPLATE READY — SAMPLE REVIEW PENDING)`** | Authoritative 130-column mapping skeleton prepared ([TEMPLATE_Source_to_Target_Mapping.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Source_to_Target_Mapping.xlsx)); source-column mapping requires actual Stage 3B files. |
| **7** | **Data Governance & Anonymisation Rules Approved (`CP-01`–`CP-04`, `ANON-01`–`ANON-05`)** | `Required Approval` | **`PREPARED / AWAITING SIGN-OFF`** | Checklist reviewed and signed off by Data Owner (`MC-06`) in [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md). |
| **8** | **Database Access & Least-Privilege Roles Prepared** | `Required Technical Preparation` | **`PARTIAL (DEV SCHEMA VALIDATED; ROLES PENDING)`** | Isolated dev DB `aureole_ape_dev` (`ape_service`) validated on PG `16.14`; **dedicated least-privilege ETL/BI `ROLE` SQL must be applied before non-admin/production deployment** (`DEC-019`). |
| **9** | **Validation & Reconciliation Procedures Documented** | `Required Technical Preparation` | **`MET (WORKSTREAM A COMPLETE)`** | [Stage_3B_Ingestion_Workflow.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Ingestion_Workflow.md), [Stage_3B_Execution_Procedure.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Execution_Procedure.md), `PostgreSQL_Validation_Test_Suite.sql`, & templates ready. |
| **10** | **Business Owner / Sponsor Approves Stage 3B Ingestion Scope (`MC-05`)** | `Required Approval` | **`NOT MET (BLOCKED)`** | Named Management Sponsor (`MC-05`) & Data Owner (`MC-06`) written approval of pilot ingestion scope & historical period. |

---

## 3. Optional Future Enhancements (Non-Blocking for Stage 3B Entry)

- **`PM11` & `PM12` Granular Extracts (`Tier 2`):** Engineer assignment travel/TA-DA (`service_assignments`) and spare-parts issue logs (`spare_parts_usage`) enhance Stage 5/6 analytics if tracked outside `PM06`, but are not Stage 3B entry blockers when `PM06` summary costs exist.
- **`PM14` (`DS-APE-06`) PLC Cycle Telemetry Logs:** Conditional Stage 6 predictive-maintenance enhancement; deferred unless `MC-02` confirms internal retention.
- **Automated Scheduled ERP Extraction (`Stage 4`):** Manual anonymised exports are valid for Stage 3B sample validation.

---

## 4. Transition Rule (`BLOCKED` -> `READY`)

Stage 3B status changes from **`BLOCKED`** to **`READY`** only after Gates **1, 2, 3, 4, 5, 7, 8 (dev roles applied), 9, and 10** are verified with logged evidence (followed by Gate **6** empirical mapping completion during Stage 3B execution). **Current Verdict: `BLOCKED`.**
