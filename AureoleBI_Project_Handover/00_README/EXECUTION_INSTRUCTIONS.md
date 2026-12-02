# Execution Instructions — Track 2 Synthetic Sandbox (run from `AureoleBI_Project_Handover/`; Python 3.10+)

> **Track Boundary (`DEC-016`):** This sandbox runs exclusively on synthetic data (`aureole_synth`). Never run it against authoritative `ape_service` databases or real Aureole data.

```bash
pip install -r requirements.txt
python tools/generate_synthetic_data.py              # -> 03_SYNTHETIC_DATA/01_canonical_clean/*.csv (seed 42, deterministic)
python tools/build_sql_and_dictionary.py             # -> 04_DATABASE/schema/01_schema_postgres.sql, 01_schema_sqlite_testdb.sql, data_dictionary.csv
python tools/make_raw_exports.py                     # -> 02_raw_messy_exports + 04_defect_logs/injected_defects_log.csv
python 05_DATA_ENGINEERING/pipelines/etl_pipeline.py --reset   # raw->clean->SQLite dev DB (initialises DB; rerun without --reset for upsert/idempotency)
python 05_DATA_ENGINEERING/validation/validate_dataset.py
python 06_ANALYTICS/kpi/run_kpis.py
python 08_MACHINE_LEARNING/ml_resolution_time.py
python 07_BI_AND_DASHBOARDS/build_dashboard.py       # open management_dashboard.html in a browser
python tools/build_workbooks.py                      # rebuilds KPI_Workbook.xlsx, Sizing_and_ROI_Workbook.xlsx, and enriched Data_Dictionary.xlsx
```

## Fresh-Clone Test Command
`test_pipeline.py` automatically runs `etl_pipeline.py --reset` if `05_DATA_ENGINEERING/_runtime/aureole_synth.sqlite` is absent (such as immediately after `git clone`), or you may initialize explicitly:
```bash
python 05_DATA_ENGINEERING/pipelines/etl_pipeline.py --reset
python -m unittest discover -s 11_TESTING_AND_VALIDATION -p "test_*.py" -v
```

## PostgreSQL Note (NOT YET EXECUTED)
`04_DATABASE/schema/01_schema_postgres.sql` and `04_DATABASE/schema/02_views_functions_triggers_postgres.sql` have **not** been executed on a live PostgreSQL 15/16 server (`ISS-3A-03` remains open). Once PostgreSQL 15+ is available, load into an isolated `aureole_synth` schema via `psql -f 04_DATABASE/schema/01_schema_postgres.sql`, `\copy`, and `psql -f 04_DATABASE/schema/02_views_functions_triggers_postgres.sql`.
