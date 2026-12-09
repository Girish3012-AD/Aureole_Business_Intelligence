# AUREOLEBI — INDEPENDENT VERIFICATION & PRODUCTION TEST EVIDENCE REPORT

- **Document ID:** `PR-TE-20261207-V1.0`
- **Execution Environment:** Linux (`Python 3.11.2`, `pytest 7.2.1`, `openpyxl`, `pandas`, `scikit-learn`, `Node.js / tsx`, `Playwright Chromium`)
- **Execution Date:** `2026-12-07`
- **Overall Automated Test Pass Rate:** **`100%` (`0` Failures across all Python, SQL/QA, Track 2, and Node/TypeScript suites)**

---

## 1. Automated Verification Suite Summary

| Suite ID | Test Suite / Validator Script | Command Executed | Scope Verified | Assertions / Tests Passed | Failures | Result |
|---|---|---|---|---|---|---|
| **`TS-01`** | **Track 1 Gatekeeper & Security Suite** | `python3 -m pytest scripts/ingestion/tests/test_gatekeeper_cli.py -q` | `AUD-01`..`AUD-06`, `NEW-01`/`02`, `F1`..`F3`, `CF-07` dynamic `REPO_ROOT`, `STAGE3B_AUTHORIZED` mode, `CF-09` signed `MC-06` registry enforcement, symlink/junction block, OOXML/PDF hardening. | **`63 / 63` tests** | `0` | **`PASS`** |
| **`TS-02`** | **Track 1 Stage 3B/4 Normalizer, Profiler & ETL Suite** | `python3 -m pytest scripts/ingestion/tests/test_stage3b_pipeline.py -q` | `CF-08` case-insensitive `UPPER(TRIM(...))` & intra/cross-batch collision detection, `CF-01`/`03` `VARCHAR(20)` overflow quarantine, `CF-05` `OPT_C3_EXCLUDE` & `OPT_C1_ASSIGNMENT_SYNTHESIS`, FK orphan quarantine, mass-balance `delta == 0`, immutable `0444` raw archive. | **`4 / 4` tests** | `0` | **`PASS`** |
| **`TS-03`** | **Track 1 Operational Tooling Suite** | `python3 -m pytest scripts/ops/tests/test_ops_tooling.py -q` | Pre-flight SHA-256 baseline lock verification (`deploy_track1_postgres.py`), cryptographic backup snapshot/verify/restore (`backup_and_restore.py`), PID lockfile scheduled ingestion (`scheduled_ingestion_runner.py`), and batch rollback (`rollback_batch.py`). | **`3 / 3` tests** | `0` | **`PASS`** |
| **`TS-04`** | **Project Management & Governance Consistency Validator** | `python3 scripts/qa/validate_pm_consistency.py --no-com` | Cross-checks `Project_Charter.md`, `Project_Status.md`, `Decision_Log.md` (`DEC-001`..`DEC-025`), `Remaining_Work_Register.md`, `Master_Roadmap.xlsx`, and file-link integrity. | **`128 / 128` checks** | `0` | **`PASS`** |
| **`TS-05`** | **Batch 3 Data Requirements & 3-Way Schema Parity Validator** | `python3 scripts/qa/validate_batch3_remediation.py` | Verifies `06_Enterprise_Data_Source_Inventory.xlsx` (`30` sources, `195` SMAP rows) and `07_Field_Level_Data_Requirements.xlsx` (`174` fields, `130` DDL columns 3-way parity with `Data_Dictionary.xlsx` & `Database_Schema.sql`, `48` validation rules). | **`91 / 91` checks** | `0` | **`PASS`** |
| **`TS-06`** | **Slice 4 KPI Contract, RBAC & Cryptographic Baseline Validator** | `python3 scripts/qa/validate_slice4_kpi_spec.py --self-test` | Verifies all 11 protected baseline SHA-256 digests (`PROTECTED_BASELINES`), `08_KPI_Specification_and_Reconciliation_Contract.xlsx`, `03_PreValidation_KPI_Reconciliation_Contracts.sql`, RBAC grants, and 11 adversarial mutation probes. | **`243 / 243` checks + `11 / 11` self-test probes** | `0` | **`PASS`** |
| **`TS-07`** | **Production BI View & Power BI Reconciliation Verifier** | `python3 scripts/qa/verify_bi_reconciliation.py` | Verifies `04_Curated_BI_Reporting_Views.sql` (`D-06` & `D-04` remediation for `ape_bi_reader`), zero `resolution_summary` leakage, `05_Production_Approved_KPI_Contracts.sql`, and `PowerBI_Production_Semantic_Model_and_Dashboard_Spec.md`. | **`30 / 30` checks** | `0` | **`PASS`** |
| **`TS-08`** | **Track 2 Synthetic Sandbox Full Regression & ML Suite** | `python3 -m unittest discover -s AureoleBI_Project_Handover/11_TESTING_AND_VALIDATION -p "test_*.py" -v` | Verifies 29 canonical datasets, ETL reconciliation (`0` cell mismatches), idempotent UPSERT, 6-case `v_equipment_coverage` `1:1` grain, `REQ-19` `03_staging_cleaned/*.csv` persistence, `kpi_queries_postgres.sql`, and regularized `GradientBoostingRegressor` (`MAE 9.72 <= 9.72`) with 5-fold CV CI. | **`18 / 18` tests** | `0` | **`PASS`** |
| **`TS-09`** | **Web Workbench TypeScript Unit Tests** | `npx --yes tsx --test src/lib/gatekeeper.test.ts src/lib/parsers.test.ts` | Verifies client-side Gatekeeper contract simulation, markdown/table parsers, and production readiness register parsing. | **`All Node tests`** | `0` | **`PASS`** |

---

## 2. Cryptographic Baseline Integrity Evidence (`11 / 11` Protected Files Intact)

All 11 protected baseline artifacts match their exact locked SHA-256 digests:
- `03_Database_Architecture/SQL/Database_Schema.sql`: `75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82` (`VERIFIED`)
- `03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql`: `798fceccec5f785a34023cd2a2d462f0b2bde42275e7a9bdf3893866b5fedd09` (`VERIFIED`)
- `03_Database_Architecture/Data_Dictionary.xlsx`: `6e6a15e7c9f01809e8f131280c57fb63a5f5d22d57c3b2083287410fb673977b` (`VERIFIED`)
- `03_Database_Architecture/ERD/Database_ERD.mmd`: `a4971a9cf77500116750298c4fb42694f3e07b9b701d9e0730e48c21983f374f` (`VERIFIED`)
