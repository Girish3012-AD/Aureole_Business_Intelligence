# Technical Validation Report
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA

Generated 2026-12-02 from actual outputs in this repo.

| Area | Result | Evidence |
|---|---|---|
| PostgreSQL | **NOT EXECUTED** — no server, no network | — |
| Schema (PG DDL) | Generated, unverified. Equivalent SQLite schema created with FKs enforced | `04_DATABASE/schema/` |
| Data loading | 29 tables loaded into SQLite; FK violations: 0 | `_runtime/last_run.json` |
| ETL | 0 cell mismatches vs canonical (customers, suppliers, equipment, warranty, AMC, tickets); 31 invalid-ref tickets quarantined; idempotent rerun inserts 0 | `etl_pipeline.py`, test_idempotent_rerun |
| Data quality | 29 datasets, 14,861 records; PK unique all; FK orphans 0; labels OK; business rules {'24_service_engineers': True, 'tickets_after_commissioning': True, 'warranty_end_after_start': True, 'amc_after_warranty': True, 'closed_tickets_have_close_date': True, 'one_warranty_per_equipment': True, 'no_future_dates': True, 'defect_log_matches_raw_exports': True} | `validation_summary.json` |
| Defect log | 1107 defects ({'inconsistent_date_format': 440, 'whitespace': 217, 'inconsistent_naming_case': 207, 'missing_value': 121, 'duplicate_row': 83, 'invalid_reference': 31, 'incorrect_format_currency_prefix': 8}) ; logged values match raw files | `validate_dataset.py` |
| SQL analytics / KPIs | 12 KPIs run; tie-out tests pass | `kpi_results.csv` |
| Dashboard | Generated, not browser-tested | `management_dashboard.html` |
| Applications | None built | — |
| ML | Ticket resolution time: GB MAE 10.63 vs priority baseline 9.72 → not justified | `ml_resolution_time_results.json` |
| Tests | 11 of 11 OK | below |

### Known synthetic-data findings
- On-time customer collection = 6.9% (payment-delay distribution skews late — generator artefact).
- AMC attach = 23.4% vs ~45% design intent (AMC only created where warranty has ended by the as-of date).
- Order value falls by year partly because 2025 covers 9 months of orders.

### Test output
```
test_labels (11_TESTING_AND_VALIDATION.test_pipeline.Data.test_labels) ... ok
test_fk_enforced_in_db (11_TESTING_AND_VALIDATION.test_pipeline.ETL.test_fk_enforced_in_db) ... ok
test_idempotent_rerun (11_TESTING_AND_VALIDATION.test_pipeline.ETL.test_idempotent_rerun) ... ok
test_quarantine_files (11_TESTING_AND_VALIDATION.test_pipeline.ETL.test_quarantine_files) ... ok
test_reconciliation (11_TESTING_AND_VALIDATION.test_pipeline.ETL.test_reconciliation) ... /home/claude/repo/11_TESTING_AND_VALIDATION/test_pipeline.py:22: ResourceWarning: unclosed file <_io.TextIOWrapper name='/home/claude/repo/05_DATA_ENGINEERING/_runtime/last_run.json' mode='r' encoding='utf-8'>
  r=json.load(open(ROOT/"05_DATA_ENGINEERING/_runtime/last_run.json"))["reconciliation"]
ResourceWarning: Enable tracemalloc to get the object allocation traceback
ok
test_kpi_traceable (11_TESTING_AND_VALIDATION.test_pipeline.KPI.test_kpi_traceable) ... /home/claude/repo/11_TESTING_AND_VALIDATION/test_pipeline.py:34: ResourceWarning: unclosed file <_io.TextIOWrapper name='/home/claude/repo/06_ANALYTICS/kpi/kpi_results.json' mode='r' encoding='utf-8'>
  k=json.load(open(ROOT/"06_ANALYTICS/kpi/kpi_results.json")); self.assertEqual(len(k),12)
ResourceWarning: Enable tracemalloc to get the object allocation traceback
ok
test_no_orphans_no_dup_pk (11_TESTING_AND_VALIDATION.test_pipeline.Validation.test_no_orphans_no_dup_pk) ... ok
test_summary (11_TESTING_AND_VALIDATION.test_pipeline.Validation.test_summary) ... /home/claude/repo/11_TESTING_AND_VALIDATION/test_pipeline.py:17: ResourceWarning: unclosed file <_io.TextIOWrapper name='/home/claude/repo/05_DATA_ENGINEERING/validation/validation_summary.json' mode='r' encoding='utf-8'>
  s=json.load(open(ROOT/"05_DATA_ENGINEERING/validation/validation_summary.json")); self.assertTrue(all(s["business_rules"].values()),s["business_rules"])
ResourceWarning: Enable tracemalloc to get the object allocation traceback
ok

----------------------------------------------------------------------
Ran 11 tests in 0.811s

OK

```
