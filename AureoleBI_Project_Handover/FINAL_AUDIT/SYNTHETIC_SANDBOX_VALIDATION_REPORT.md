# Synthetic Sandbox Validation Report (`Track 2 — Remediated v2`)

**SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA**  
**Validation Date:** 2026-12-02  
**Track Reference:** `DEC-016` & `DEC-017` (Isolated Track 2 Sandbox: `AureoleBI_Project_Handover/`)  
**Authoritative Track 1 Status:** Stage 3A `READY FOR POSTGRESQL VALIDATION` (`ISS-3A-03` Open); **Stage 3B `BLOCKED`**

---

## 1. Clean-Environment End-to-End Validation Summary

| Step | Script / Artifact | Verified Result |
|---|---|---|
| 1. Clean SQLite Initialization & ETL | `05_DATA_ENGINEERING/pipelines/etl_pipeline.py --reset` | **PASS** — Loaded **14,792** rows across 29 tables (`0` FK violations via `PRAGMA foreign_key_check`); quarantined **31** invalid-ref tickets + **38** dependent `spare_part_consumption` rows (`14,792 + 31 + 38 = 14,861` canonical records). `0` cell mismatches vs canonical across all 6 raw exports. |
| 2. Dataset & Defect-Log Validation | `05_DATA_ENGINEERING/validation/validate_dataset.py` | **PASS** — 29 datasets, **14,861** canonical records, 100% PK uniqueness, `0` canonical FK orphans, 100% `_data_label` watermark compliance, all 7 business rules `True`, **1,107** injected defects verified 100% against raw exports. |
| 3. SQL KPI Verification | `06_ANALYTICS/kpi/run_kpis.py` | **PASS** — All 12 KPIs (`K01`–`K12`) executed cleanly on SQLite (`K04` 867 inspections, 94.5% FPY; `K08` 203 AMCs, 23.4% attach; `K11` 24 engineers, 2,080 curated tickets). |
| 4. Dashboard Source & Labelling | `07_BI_AND_DASHBOARDS/build_dashboard.py` | **PASS (Static HTML)** — Generated `management_dashboard.html` (4,978 bytes) with top & bottom `SYNTHETIC DEVELOPMENT DATA` banners and explicit K02/K08 synthetic artefact disclaimer. *(Not visually tested in a live browser.)* |
| 5. ML Assessment | `08_MACHINE_LEARNING/ml_resolution_time.py` | **PASS (Negative Result Documented)** — 1,648 train / 413 test rows: GradientBoosting `MAE = 10.62` (`R² = 0.265`) vs priority-mean baseline `MAE = 9.72` (`R² = 0.339`). Correctly concluded ML is **not justified** on synthetic data. |
| 6. Enriched Dictionary & Workbooks | `tools/build_workbooks.py` | **PASS** — Enriched `Data_Dictionary.xlsx` (`208` cols, 14 metadata cols + `Governance_Notice` sheet); reinforced hypothetical placeholder banners on all sheets of `Sizing_and_ROI_Workbook.xlsx`; verified `KPI_Workbook.xlsx`. |
| 7. Automated Unit & Regression Suite | `11_TESTING_AND_VALIDATION/test_pipeline.py` | **PASS (15/15 tests, 1.502s, 0 ResourceWarnings)** — Fresh-clone auto-init verified, 6-case `v_equipment_coverage` 1:1 grain simulation passed, `fn_audit()` PK-only INSERT/UPDATE/DELETE simulation passed, multi-contract AMC ETL passed, upsert update-vs-idempotent passed, exact `31`/`38` quarantine counts verified. |
| 8. PostgreSQL 15/16 Live Execution | `04_DATABASE/schema/01_schema_postgres.sql`, `02_views_functions_triggers_postgres.sql` | **NOT EXECUTED (`ISS-3A-03` Open)** — Local PostgreSQL 15+ server and Docker daemon unavailable. SQLite simulation is **not** proof of PostgreSQL compatibility. |

---

## 2. Reconciled Record Accounting (`14,861` Canonical Records)

- **Canonical CSV Total (`29` datasets):** `14,861` rows
- **Quarantined during ETL:** `31` `service_tickets` (invalid `equipment_id` reference) + `38` dependent `spare_part_consumption` rows = `69` rows
- **Loaded into Curated SQLite Dev DB (`29` tables):** `14,792` rows (`14,861 - 69 = 14,792`)
- **Idempotent Rerun Verification:** `0` rows inserted, `0` rows updated on repeat execution.

---

## 3. PostgreSQL & Stage 3B Separation Statement

- PostgreSQL DDL (`aureole_synth` in Track 2 and `ape_service` in Track 1) remains **unexecuted** on PostgreSQL 15+ (`ISS-3A-03` stays **OPEN**).
- Stage 3B remains **BLOCKED** pending `MC-01`–`MC-06` and authorised company exports. Zero real Aureole company data was used or simulated as fact.
