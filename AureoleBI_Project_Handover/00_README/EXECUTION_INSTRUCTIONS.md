# Execution Instructions (run from repo root; Python 3.10+)
```bash
pip install -r requirements.txt
python tools/generate_synthetic_data.py              # -> 03_SYNTHETIC_DATA/01_canonical_clean/*.csv (seed 42, deterministic)
python tools/build_sql_and_dictionary.py             # -> 04_DATABASE/schema/*.sql, data_dictionary.csv
python tools/make_raw_exports.py                     # -> 02_raw_messy_exports + 04_defect_logs/injected_defects_log.csv
python 05_DATA_ENGINEERING/pipelines/etl_pipeline.py --reset   # raw->clean->SQLite test DB; rerun without --reset to test idempotency
python 05_DATA_ENGINEERING/validation/validate_dataset.py
python 06_ANALYTICS/kpi/run_kpis.py
python 08_MACHINE_LEARNING/ml_resolution_time.py
python 07_BI_AND_DASHBOARDS/build_dashboard.py       # open management_dashboard.html in a browser
python tools/build_workbooks.py                      # then recalc with LibreOffice if you need cached values
python -m unittest 11_TESTING_AND_VALIDATION/test_pipeline.py -v
```
PostgreSQL (NOT yet executed anywhere): `psql -f 04_DATABASE/schema/01_schema_postgres.sql`, load CSVs with `\copy`, then `02_views_functions_triggers_postgres.sql`. A SQLite dump (`04_DATABASE/database_dumps/aureole_synth_sqlite_dump.sql`) is provided because no `pg_dump` was possible.
Notes: the SQLite DB (`05_DATA_ENGINEERING/_runtime/*.sqlite`) is git-ignored; regenerate with the ETL. KPI SQL uses SQLite `julianday()` in K05.
