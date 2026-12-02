# Final Next-Action Plan (dependency-ordered)
1. **You:** supply the original requirements document and any earlier-session ZIP/repo → compare against this rebuild (REQ-33/34).
2. **You:** `git pull` the bundle, add your remote, push (see PROJECT_STATE). Commits are already per-task.
3. **You/Infra:** provide PostgreSQL 15/16; run `01_schema_postgres.sql`, `\copy` the CSVs, run `02_views_functions_triggers_postgres.sql`, then re-run DQ queries and tests against PG (REQ-12,13,14,17).
4. Fix synthetic artefacts (payment delay distribution; AMC attach) and regenerate **only if** you accept new data versions; re-run ETL, validation, KPIs, tests.
5. Persist raw/staging/curated layers and implement upsert/incremental watermarks (REQ-19).
6. Reconcile KPI list with original requirements; add business definitions to dictionary (REQ-15, 21).
7. Review dashboard in a browser; decide on BI tool / applications (REQ-23, 26).
8. Implement security design on PG; add dashboard/perf tests (REQ-27, 29).
9. Management validation, real data under approval, replace ROI inputs (REQ-36, 37).
