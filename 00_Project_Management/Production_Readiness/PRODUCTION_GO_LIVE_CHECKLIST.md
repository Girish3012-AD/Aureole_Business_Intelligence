# AUREOLEBI — PRODUCTION GO-LIVE & HANDOVER CHECKLIST

- **Document ID:** `PR-GLC-20261207-V1.0`
- **Verification Date:** `2026-12-07`

---

## 1. Engineering & Technical Readiness Gates (`100% Complete`)

- [x] **Gate E-01 (Cross-Platform Portability — `CF-07` & `SH-002`):** Zero hardcoded `D:\AureoleBI` paths remain in `scripts/ingestion/` or `scripts/qa/`. All suites pass on Linux and Windows.
- [x] **Gate E-02 (Cryptographic Baseline Lock — `SH-007`):** All 11 protected baseline files match their exact locked SHA-256 digests (`validate_slice4_kpi_spec.py --self-test` `243/243` PASS).
- [x] **Gate E-03 (Pre-Landing PII & Archive Hardening — `AUD-01`..`06`):** `63/63` Gatekeeper security & PII tests pass (`test_gatekeeper_cli.py`), including TOCTOU single-read buffer, OOXML relationship/merge-cell limits, PDF stream decompression caps, and symlink/junction blocking.
- [x] **Gate E-04 (Canonical Normalization & Collision Guard — `CF-08`, `CF-01`..`05`):** `normalizer.py` and `stage3b_etl_loader.py` enforce `UPPER(TRIM(...))`, case-folded PK collision quarantine, `VARCHAR(20)` ceilings, `CF-05` engineer routing (`OPT_C3_EXCLUDE` / `OPT_C1_ASSIGNMENT_SYNTHESIS`), and `mass_balance_delta == 0`.
- [x] **Gate E-05 (Curated BI View & Least-Privilege RBAC — `D-06` & `D-04`):** `04_Curated_BI_Reporting_Views.sql` and `05_Production_Approved_KPI_Contracts.sql` enable `ape_bi_reader` to execute all 7 active KPIs without accessing free-text `service_tickets.resolution_summary` (`verify_bi_reconciliation.py` `30/30` PASS).
- [x] **Gate E-06 (Track 2 Synthetic Sandbox Completion — `T2-001`..`005`):** Cleaned staging CSVs persisted in `03_staging_cleaned/`, PostgreSQL KPI queries in `kpi_queries_postgres.sql`, regularized ML model (`MAE 9.72`), and `18/18` `test_pipeline.py` checks PASS.
- [x] **Gate E-07 (Operational Automation & Rollback — `SH-005` & `SH-006`):** `deploy_track1_postgres.py`, `backup_and_restore.py`, `scheduled_ingestion_runner.py`, and `rollback_batch.py` verified by `test_ops_tooling.py` (`3/3` PASS).
- [x] **Gate E-08 (Web Governance Workbench Verification — `SH-004` & `SH-008`):** Production Readiness tab live in React workbench, verified via Node unit tests, `compile_applet`, `lint_applet`, and headless Chromium (`playwright-cli`).

---

## 2. External Business & Data Release Gates (`Required Prior to Live Cutover`)

- [ ] **Gate B-01 (`MC-01`):** APE Executive Sponsor confirms Track 1 pilot scope and KPI priorities.
- [ ] **Gate B-02 (`MC-02`):** APE Service & Sales Heads confirm business definitions (`BA-01`..`BA-08`) and sign off on KPI formulas (`REQ-KPI-01`..`REQ-KPI-09`).
- [ ] **Gate B-03 (`MC-03`):** APE IT / Data Custodians confirm source system export formats for `PM01`, `PM04`, `PM05`, `PM06` and select active `CF-05` `engineer_id` policy (`OPT_C3_EXCLUDE` vs `OPT_C1_ASSIGNMENT_SYNTHESIS`).
- [ ] **Gate B-04 (`MC-04` & `MC-05`):** Confirm Tier 2 (`PM11`/`PM12`) deferral or SCR activation and offline customer/engineer surrogate key mapping custody.
- [ ] **Gate B-05 (`MC-06`):** Data Owner signs `mc06_registry.json` (`status: "CONFIRMED"`) authorizing `--mode STAGE3B_AUTHORIZED` ingestion of pre-anonymised APE extracts.
