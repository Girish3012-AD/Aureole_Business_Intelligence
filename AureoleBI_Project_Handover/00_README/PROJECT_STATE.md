# Project State (SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA)

> **Track Classification (`DEC-016`):** **Track 2 Isolated Synthetic Sandbox** (`aureole_synth`). See [TRACK_BOUNDARY_AND_GOVERNANCE.md](file:///D:/AureoleBI/AureoleBI_Project_Handover/00_README/TRACK_BOUNDARY_AND_GOVERNANCE.md). Authoritative APE architecture resides in root `03_Database_Architecture/` (`ape_service`).

- **Before rebuild (evidence: screenshots only; files unavailable):** earlier generator/SQL/workbook session noted in `01_ORIGINAL_REQUIREMENTS/` (13-vs-24 engineer bug).
- **Initial handover (`v1`, archived in `archive/v1_pre_remediation/`):** 29 synthetic CSVs (`14,861` records), 6 messy raw exports, `1,107` defects, SQLite ETL, 12 KPIs, static dashboard, 1 ML experiment, workbooks, 11 tests.
- **Controlled remediation (`v2`, 2026-12-02):**
  - Fixed `v_equipment_coverage` (`LEFT JOIN warranty_terms`, `w.start_date` check, 1:1 `ROW_NUMBER()` grain over `amc_register`).
  - Fixed `fn_audit()` to log primary key only (not full row tuple) across INSERT/UPDATE/DELETE.
  - Fixed `etl_pipeline.py` multi-contract AMC interval resolution, column-scoped boolean mapping, safe SQLite `UPSERT`, and context-managed connections.
  - Fixed `test_pipeline.py` fresh-clone auto-initialisation (`setUpModule`), closed handles (zero `ResourceWarning`s), and expanded to **15 tests**.
  - Corrected orphan spare-part quarantine count in documentation from `33` to verified **`38`** rows (plus `31` invalid-ref tickets).
  - Enriched `Data_Dictionary.xlsx` (`208` cols, 14 metadata columns + `Governance_Notice` tab) and reinforced hypothetical warnings in `Sizing_and_ROI_Workbook.xlsx`.
- **Untested / Blocked:** Live PostgreSQL 15/16 execution (`01_schema_postgres.sql` and `02_views_functions_triggers_postgres.sql` remain **NOT EXECUTED**; `ISS-3A-03` remains **OPEN**); browser rendering of HTML dashboard; Excel/LibreOffice formula recalc (`LibreOffice` not installed); real company data and `MC-01`–`MC-06` (**Stage 3B `BLOCKED`**).
- **Known synthetic-data artefacts:** on-time collection `6.9%` (payment delay skew); AMC attach `23.4%` vs `45%` target; resolution hours depend only on priority.
