# AureoleBI Phase C — Completion Report

- **Status:** `COMPLETE — VERIFIED ON LIVE POSTGRESQL 16.14` (`50/50` KPI reconciliation checks pass, `failed = 0`)
- **PostgreSQL Target:** `PostgreSQL 16.14` (`aureole_ape_demo_pg16` on `127.0.0.1:55433`, identical Slice 2 DDL/RBAC re-run parity verified `True`)
- **Governance & Isolation Compliance:**
  - `Real APE Company Data Used`: `False` (`0` real files received)
  - `MC-01` through `MC-06` Status: `PENDING` (register untouched)
  - `SCR_AUTHORIZATION_ENABLED`: `False` (real `STAGE3B_AUTHORIZED` unchanged)
  - `Management Approved KPIs`: `0 / 9` (`REQ-KPI-03` remains `BLOCKED — PENDING DEFINITION` with zero authorized SQL; `DEMO-MTBF-PROBE` uses explicit non-policy demonstration assumptions; `REQ-KPI-09` executed strictly inside isolated optional `PM12` demo extension)
  - `Track 2 (AureoleBI_Project_Handover/)` & `10/10` Protected Baselines: Untouched (`git` & SHA-256 verified)
  - BI Dashboard Scope: Not started; workbench updated strictly for ETL & KPI verification telemetry (`DemoCollectionView.tsx`).

## Execution Summary

1. **Core 4 + Companion Reference Ingestion (`INDEPENDENT_DEMO`):**
   - `PM04` (`BATCH_20261209_107`): `6` warranty policy rows committed to `ape_service.warranty_reference`.
   - `PM01` (`BATCH_20261209_001`): `40` companion customers committed to `ape_service.customer_reference` and `120` units committed to `ape_service.equipment_master` (`17` nullable `install_date` preserved).
   - `PM05` (`BATCH_20261209_003`): `64` AMC contracts committed to `ape_service.amc_contracts` (`2` active overlap units flagged in `VR-AMC-04` and surfaced identically in PG).
   - `PM06` (`BATCH_20261209_005`): `180` service tickets loaded parent-first to `ape_service.service_tickets` (`OPT_C3_EXCLUDE` applied to `engineer_id`).
2. **Optional Demo-Isolated Extensions (`PM11` / `PM12`):**
   - `PM11` (`BATCH_20261209_007`): `15` companion engineers + `210` assignments committed to `ape_service.service_assignments`.
   - `PM12` (`BATCH_20261209_009`): `18` companion SKUs + `95` usage lines committed to `ape_service.spare_parts_usage` (`Q-KPI-06-B` authoritative total switches from `1669213.66` header fallback to `1798231.90` child override).
3. **Adversarial, Mass-Balance, Idempotency & Rollback Proofs:**
   - Mass-balance `Delta = 0` across every Core, Optional, Idempotency, and Quarantine batch (`32` rows across `17` adversarial scenarios persisted cleanly in `staging.dq_quarantine` without polluting core tables).
   - 3-path idempotency verified: duplicate skip (`BATCH_20261209_001` -> `IDEMPOTENT_ALREADY_COMMITTED`), 1-row `IS DISTINCT FROM` delta (`BATCH_20261209_201` -> `0` inserted, `1` updated, `119` unchanged with preserved `updated_at` on `EQ_DEMO_0001`), and unchanged re-upsert (`BATCH_20261209_203` -> `0` inserted, `0` updated, `120` unchanged).
   - Lifecycle rollback drill (`BATCH_20261209_201`: `COMMITTED -> ROLLED_BACK` via `rollback_batch.py`) and trigger/RBAC enforcement (`fn_enforce_batch_lifecycle` + `ape_bi_reader` `42501` denials) passed live on PostgreSQL 16.14.

## Phase C Deliverables Index

1. End-to-end Track 1 demo ETL & KPI runner: [run_phase_c_etl_and_kpis.py](file:///D:/AureoleBI/04_Independent_Demo_Platform/scripts/run_phase_c_etl_and_kpis.py)
2. Disposable PostgreSQL 16.14 execution config: [postgres_demo_config.json](file:///D:/AureoleBI/04_Independent_Demo_Platform/config/postgres_demo_config.json)
3. Dataset-to-database & KPI mapping: [01_Dataset_to_Database_Mapping.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/01_Dataset_to_Database_Mapping.md)
4. Batch execution & lifecycle logs: [02_Batch_Execution_and_Lifecycle_Log.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/02_Batch_Execution_and_Lifecycle_Log.md)
5. Quarantine & data-quality report: [03_Quarantine_and_Data_Quality_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/03_Quarantine_and_Data_Quality_Report.md)
6. Reconciliation & idempotency report: [04_Mass_Balance_and_Idempotency_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/04_Mass_Balance_and_Idempotency_Report.md)
7. KPI execution & reconciliation results: [05_KPI_Execution_and_Reconciliation_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/05_KPI_Execution_and_Reconciliation_Report.md)
8. Automated test evidence: [06_Automated_Test_Evidence.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/06_Automated_Test_Evidence.md)
9. Phase C completion report: [07_Phase_C_Completion_Report.md](file:///D:/AureoleBI/04_Independent_Demo_Platform/06_Phase_C_ETL_and_KPI/07_Phase_C_Completion_Report.md)
10. Updated workbench ETL telemetry UI & API: [DemoCollectionView.tsx](file:///D:/AureoleBI/workbench/src/components/DemoCollectionView.tsx), [server.ts](file:///D:/AureoleBI/workbench/server.ts), [types.ts](file:///D:/AureoleBI/workbench/src/lib/types.ts), [server.test.ts](file:///D:/AureoleBI/workbench/src/lib/server.test.ts)
