# Aureole Group BI & Data Science Initiative — Project Status

**Last Updated:** 2026-12-02  
**Current Phase:** Stage 3A — Minimum Viable Database Architecture (`READY FOR POSTGRESQL VALIDATION`) / Stage 3B Prepared (`BLOCKED`)  
**Pilot Target (Proposed):** Aureole Process Equipment Pvt. Ltd. (APE) — Service Operations Analytics  

---

## 1. Dual-Track Repository Governance (`DEC-016`)

| Track | Location | Role | Current Status |
|---|---|---|---|
| **Track 1 (Authoritative APE Project)** | `00_Project_Management/`, `02_Data_Readiness/`, `03_Database_Architecture/`, `docs/`, `source_docs/` | Authoritative APE business research, `MC-01`–`MC-06` governance, and proposed `ape_service` architecture (`14` tables, `130` cols, `2` views, `4` triggers). | Stage 3A `READY FOR POSTGRESQL VALIDATION` (`ISS-3A-03` Open); **Stage 3B `BLOCKED`**. |
| **Track 2 (Synthetic Sandbox)** | `AureoleBI_Project_Handover/` | Isolated synthetic prototype (`aureole_synth`, 29 tables, 14,861 synthetic rows, fictional packaging machinery, illustrative ROI). | Remediated & SQLite-verified; **NOT authoritative APE architecture; PG DDL unexecuted**. |

---

## 2. Stage-by-Stage Status Tracker (Track 1 — Authoritative)

| Stage | Name | Status | Prerequisites Met? | Notes / Blockers |
|---|---|---|---|---|
| **Stage 1** | Research & Business Understanding | `COMPLETE` | Yes | Public research, `company-register.md`, `evidence-register.md`, `opportunity-matrix.md` completed. Original 6-file Research Pack recovered verbatim to `source_docs/research_pack/` (`RECOVERY_STATUS.md`); `aureole_stage1_report.md` remains unavailable and was not fabricated. |
| **Stage 2** | Data Inventory & Readiness Assessment | `COMPLETE` | Yes | `Aureole_Data_Inventory.xlsx`, `Data_Access_and_Authorisation_Register.xlsx`, and 4 Stage 2 reports completed. Pilot readiness verdict: **NO** (0 internal datasets confirmed). |
| **Stage 3A** | Minimum Viable Database Architecture (`PROPOSED`) | `READY FOR POSTGRESQL VALIDATION` | Yes (Workstream A) | Controlled technical remediation (`v2.0`) closed `ISS-3A-01`, `02`, `04`, `05`, `06` (14 tables, 130 cols 100% SQL-to-DD parity with multi-line CHECKs, 4 `updated_at` triggers, 2 views). Formal PostgreSQL 16 validation run (`2026-12-02`) returned **`POSTGRESQL ENVIRONMENT UNAVAILABLE`** (`ISS-3A-03` remains **OPEN**; all 11 test groups `PG-T01`–`PG-T11` logged `NOT EXECUTED` in `PostgreSQL_Test_Results.xlsx`). |
| **Stage 3B** | Management Validation & Schema Finalisation | `BLOCKED` | **No** | Preparation templates & execution procedure ready (`03_Database_Architecture/Stage_3B_Preparation/`) + Management Request package ready (`02_Data_Readiness/`). **BLOCKED** pending `MC-01`..`MC-06` and authorised sample exports (`PM01`, `PM06`, `PM04`, `PM05`). |
| **Stage 4** | Data Engineering & ETL Pipeline | `NOT STARTED` | **No** | Blocked on Stage 3B schema finalisation and ERP/export format confirmation (`MC-03`, `T01`–`T07`). |
| **Stage 5** | Business Intelligence & Dashboards | `NOT STARTED` | **No** | Blocked on Stage 4 curated data layer and validated KPI definitions. |
| **Stage 6** | Advanced Analytics & Data Science | `NOT STARTED` | **No** | Blocked on linked historical service data (and `PM14`/`DS-APE-06` PLC logs for predictive maintenance). |
| **Stage 7** | Business Impact & Pilot Validation | `NOT STARTED` | **No** | Blocked on Stage 5/6 deployment and baseline measurement. |
| **Stage 8** | Management Proposal & Executive Presentation | `NOT STARTED` | **No** | Pending pilot outcomes / formal proposal assembly. |
| **Stage 9** | Group-Wide Expansion | `NOT STARTED` | **No** | Blocked on APE pilot evaluation, management approval, and `MC-01` entity scope confirmation. |

---

## 3. Management Confirmations Tracker (Workstream B)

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

## 4. Existing Workspace Inventory (Preserved)

- `D:\AureoleBI\docs\registers\company-register.md`
- `D:\AureoleBI\docs\registers\evidence-register.md`
- `D:\AureoleBI\docs\analysis\opportunity-matrix.md`
- `D:\AureoleBI\docs\stage2\Aureole_Data_Inventory.xlsx`
- `D:\AureoleBI\docs\stage2\Data_Access_and_Authorisation_Register.xlsx`
- `D:\AureoleBI\docs\stage2\Available_Data_Report.md`
- `D:\AureoleBI\docs\stage2\Missing_Data_Report.md`
- `D:\AureoleBI\docs\stage2\Updated_Data_Readiness_Report.md`
- `D:\AureoleBI\docs\stage2\data-inventory.md`
- `D:\AureoleBI\source_docs\SOURCE_INDEX.md` (plus 6 verbatim recovered Research Pack files under `source_docs\research_pack\`)
- `D:\AureoleBI\docs\stage1\RECOVERY_STATUS.md`
- `D:\AureoleBI\README.md`
- `D:\AureoleBI\00_Project_Management\Workspace_Inspection_Report.md`
- `D:\AureoleBI\00_Project_Management\Immediate_Execution_Summary.md`
- `D:\AureoleBI\02_Data_Readiness\Management_Confirmation_Request.md`
- `D:\AureoleBI\02_Data_Readiness\Initial_Data_Request_Checklist.xlsx`
- `D:\AureoleBI\03_Database_Architecture\Stage_3B_Preparation\` (Execution procedure + 6 preparation templates)
- `D:\AureoleBI\03_Database_Architecture\PostgreSQL_Validation_Report.md`
- `D:\AureoleBI\03_Database_Architecture\PostgreSQL_Test_Results.xlsx`
- `D:\AureoleBI\03_Database_Architecture\PostgreSQL_Execution_Log.md`
- `D:\AureoleBI\AureoleBI_Project_Handover\00_README\TRACK_BOUNDARY_AND_GOVERNANCE.md` (Isolated Track 2 synthetic sandbox)
