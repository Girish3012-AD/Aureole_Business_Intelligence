# Aureole Group BI & Data Science Initiative — Project Status

**Last Updated:** 2026-12-01  
**Current Phase:** Stage 3A — Minimum Viable Database Architecture (Workstream A: Technical Preparation)  
**Pilot Target (Proposed):** Aureole Process Equipment Pvt. Ltd. (APE) — Service Operations Analytics  

---

## 1. Stage-by-Stage Status Tracker

| Stage | Name | Status | Prerequisites Met? | Notes / Blockers |
|---|---|---|---|---|
| **Stage 1** | Research & Business Understanding | `COMPLETE` | Yes | Public research, `company-register.md`, `evidence-register.md`, `opportunity-matrix.md` completed. Note: `docs/stage1/` and `source_docs/` are currently empty on disk (`aureole_stage1_report.md` not present in workspace). |
| **Stage 2** | Data Inventory & Readiness Assessment | `COMPLETE` | Yes | `Aureole_Data_Inventory.xlsx`, `Data_Access_and_Authorisation_Register.xlsx`, and 4 Stage 2 reports completed. Pilot readiness verdict: **NO** (0 internal datasets confirmed). |
| **Stage 3A** | Minimum Viable Database Architecture (`PROPOSED`) | `REQUIRES TECHNICAL CHANGES` | Yes (Workstream A) | Technical audit completed (`Stage_3A_Technical_Audit_Report.md`). 3 High + 3 Medium issues logged in `Stage_3A_Issue_Register.xlsx` (31 missing Data Dictionary columns, unverified `CHECK`/`NOT NULL` constraints, live PostgreSQL 15+ validation pending). |
| **Stage 3B** | Management Validation & Schema Finalisation | `BLOCKED` | **No** | Blocked on `MC-01`..`MC-06` and authorised anonymised sample exports (`PM01`/`DS-APE-01`, `PM06`/`DS-APE-02`, `PM04`/`DS-APE-03`). |
| **Stage 4** | Data Engineering & ETL Pipeline | `NOT STARTED` | **No** | Blocked on Stage 3B schema finalisation and ERP/export format confirmation (`MC-03`, `T01`–`T07`). |
| **Stage 5** | Business Intelligence & Dashboards | `NOT STARTED` | **No** | Blocked on Stage 4 curated data layer and validated KPI definitions. |
| **Stage 6** | Advanced Analytics & Data Science | `NOT STARTED` | **No** | Blocked on linked historical service data (and `PM14`/`DS-APE-06` PLC logs for predictive maintenance). |
| **Stage 7** | Business Impact & Pilot Validation | `NOT STARTED` | **No** | Blocked on Stage 5/6 deployment and baseline measurement. |
| **Stage 8** | Management Proposal & Executive Presentation | `NOT STARTED` | **No** | Pending pilot outcomes / formal proposal assembly. |
| **Stage 9** | Group-Wide Expansion | `NOT STARTED` | **No** | Blocked on APE pilot evaluation, management approval, and `MC-01` entity scope confirmation. |

---

## 2. Management Confirmations Tracker (Workstream B)

All six Stage 2 management confirmations remain **PENDING MANAGEMENT RESPONSE**:

| ID | Confirmation Item | Target | Status | Impact on Initiative |
|---|---|---|---|---|
| **MC-01** | Ownership & management relationships (Adyukta Foods, Mackea Protech, Horus International) | Group / All | `PENDING MANAGEMENT RESPONSE` | Blocks Group scope & Stage 9 |
| **MC-02** | APE AMC programme existence, contract structure & service-call logging process | APE | `PENDING MANAGEMENT RESPONSE` | Blocks Stage 3B schema finalisation |
| **MC-03** | Exact ERP, accounting & operational systems used per entity | APE, APT, MAH, Auraazion | `PENDING MANAGEMENT RESPONSE` | Blocks Stage 4 ETL connectors |
| **MC-04** | Formal confirmation of APE Service Operations as Pilot #1 | APE | `PENDING MANAGEMENT RESPONSE` | Blocks Pilot execution mandate |
| **MC-05** | Internal Management Sponsor identification | Group / APE | `PENDING MANAGEMENT RESPONSE` | Blocks governance sign-off |
| **MC-06** | Designated Data Owner & Anonymised Extraction Authoriser | APE / Group | `PENDING MANAGEMENT RESPONSE` | Blocks `PM01`/`PM06`/`PM04` export |

---

## 3. Existing Workspace Inventory (Preserved)

- `D:\AureoleBI\docs\registers\company-register.md`
- `D:\AureoleBI\docs\registers\evidence-register.md`
- `D:\AureoleBI\docs\analysis\opportunity-matrix.md`
- `D:\AureoleBI\docs\stage2\Aureole_Data_Inventory.xlsx`
- `D:\AureoleBI\docs\stage2\Data_Access_and_Authorisation_Register.xlsx`
- `D:\AureoleBI\docs\stage2\Available_Data_Report.md`
- `D:\AureoleBI\docs\stage2\Missing_Data_Report.md`
- `D:\AureoleBI\docs\stage2\Updated_Data_Readiness_Report.md`
- `D:\AureoleBI\docs\stage2\data-inventory.md`
