# Technical Validation Report (Track 2 — Remediated)
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA (TRACK 2 SANDBOX)

Generated 2026-12-02 from actual execution outputs in `AureoleBI_Project_Handover/`.

| Area | Result | Evidence |
|---|---|---|
| PostgreSQL | **NOT EXECUTED** — no PostgreSQL 15+ server available (`ISS-3A-03` Open) | `04_DATABASE/schema/` |
| Schema (PG DDL) | Remediated (`v_equipment_coverage` 1:1 grain + `fn_audit()` PK-only), **unverified on PostgreSQL** | `04_DATABASE/schema/` |
| Data loading | 29 tables loaded into SQLite (`14,792` rows); FK violations: `0` | `_runtime/last_run.json` |
| ETL | 0 cell mismatches vs canonical across 6 raw-exported tables; `31` invalid-ref tickets + `38` dependent spare-part rows quarantined; upsert & idempotent rerun insert/update `0` rows | `etl_pipeline.py`, `test_pipeline.py` |
| Data quality | 29 datasets, 14,861 records; PK unique all; FK orphans 0; labels OK; business rules `{'24_service_engineers': True, 'tickets_after_commissioning': True, 'warranty_end_after_start': True, 'amc_after_warranty': True, 'closed_tickets_have_close_date': True, 'one_warranty_per_equipment': True, 'no_future_dates': True, 'defect_log_matches_raw_exports': True}` | `validation_summary.json` |
| Defect log | 1107 defects ({'inconsistent_date_format': 440, 'whitespace': 217, 'inconsistent_naming_case': 207, 'missing_value': 121, 'duplicate_row': 83, 'invalid_reference': 31, 'incorrect_format_currency_prefix': 8}); logged values match raw files 100% | `validate_dataset.py` |
| SQL analytics / KPIs | 12 KPIs run; tie-out tests pass | `kpi_results.csv` |
| Dashboard | Generated with synthetic banners, not browser-tested | `management_dashboard.html` |
| ML | Ticket resolution time: GB MAE 10.62 vs priority baseline 9.72 -> not justified | `ml_resolution_time_results.json` |
| Tests | **15 of 15 OK** (fresh-clone auto-init; 0 ResourceWarnings) | `test_report_run2_remediated.txt` |

### Known synthetic-data findings
- On-time customer collection = 6.9% (payment-delay distribution skews late — generator artefact).
- AMC attach = 23.4% vs ~45% design intent (AMC only created where warranty ended by as-of date).
- Order value falls by year partly because 2025 covers 9 months of orders.

### Test output
```
test_24_service_engineers (test_pipeline.Data.test_24_service_engineers) ... ok
test_29_datasets (test_pipeline.Data.test_29_datasets) ... ok
test_generator_deterministic (test_pipeline.Data.test_generator_deterministic) ... ok
test_labels (test_pipeline.Data.test_labels) ... ok
test_audit_trigger_pk_only_simulation (test_pipeline.DatabaseLogicSimulation.test_audit_trigger_pk_only_simulation) ... ok
test_v_equipment_coverage_all_6_cases_and_1_to_1_grain (test_pipeline.DatabaseLogicSimulation.test_v_equipment_coverage_all_6_cases_and_1_to_1_grain) ... ok
test_etl_multi_contract_amc_no_crash (test_pipeline.ETL.test_etl_multi_contract_amc_no_crash) ... ok
test_fk_enforced_in_db (test_pipeline.ETL.test_fk_enforced_in_db) ... ok
test_idempotent_rerun (test_pipeline.ETL.test_idempotent_rerun) ... ok
test_quarantine_files_exact_counts (test_pipeline.ETL.test_quarantine_files_exact_counts) ... ok
test_reconciliation (test_pipeline.ETL.test_reconciliation) ... ok
test_upsert_updates_changed_row_without_duplicate (test_pipeline.ETL.test_upsert_updates_changed_row_without_duplicate) ... ok
test_kpi_traceable (test_pipeline.KPI.test_kpi_traceable) ... ok
test_no_orphans_no_dup_pk (test_pipeline.Validation.test_no_orphans_no_dup_pk) ... ok
test_summary (test_pipeline.Validation.test_summary) ... ok

----------------------------------------------------------------------
Ran 15 tests in 1.638s

OK

```
