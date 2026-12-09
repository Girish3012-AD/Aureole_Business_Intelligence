# AureoleBI Phase C — Automated Test Evidence

- **Database Engine Verified:** `PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit` (`server_version_num = 160014`, isolated container `aureole_ape_demo_pg16`)
- **Governance Posture:** `INDEPENDENT_DEMO` (`Real APE data: False`, `MC-01–MC-06: PENDING`, `SCR_AUTHORIZATION_ENABLED = False`, `Management Approved KPIs: 0/9`)

## Test Suites & Verification Commands Executed

| Suite / Tool | Command | Result | Scope Verified |
|---|---|---|---|
| End-to-End Phase C PostgreSQL ETL Runner | `python 04_Independent_Demo_Platform/scripts/run_phase_c_etl_and_kpis.py` | `EXIT 0` (`50/50` KPI checks, `failed=0`, `rbac_denials=True`) | Clean schema + Slice 2 RBAC deploy & identical re-run check, Core 4 (`PM04`, `PM01`, `PM05`, `PM06`), Optional `PM11`/`PM12`, 3-path idempotency, `ROLLED_BACK` drill, `ABORTED` `PII_BLOCK`, `DRY_RUN_PASS` quarantine, SQL vs Python reconciliation |
| Full Pytest Suite (`demo` + `ingestion` + `ops`) | `python -m pytest 04_Independent_Demo_Platform/tests/ scripts/ingestion/tests/ scripts/ops/tests/ -v` | `83 passed, 4 warnings` (`EXIT 0`) | 4 collection verification tests, 6 live PostgreSQL 16.14 Phase C tests, 64 Gatekeeper CLI/security/isolation tests, 6 Stage 3B pipeline/archive/schema tests, 3 ops tooling tests |
| Demo Collection Verifier | `python 04_Independent_Demo_Platform/scripts/verify_demo_collection.py` | `EXIT 0` (`70/70` SHA-256, `18/18` clean, `5/5` isolation, `10/10` integrity, `22/22` adversarial) | Reproducibility, SHA-256 manifests, PII scanning, adversarial defects |
| PM Consistency & Protected Baseline QA | `python scripts/qa/validate_pm_consistency.py --no-com` | `177 passed, 0 failed` (`EXIT 0`) | `MC-01..MC-06 PENDING`, `10/10` protected baseline SHA-256 hashes unchanged |
| Batch 3 Remediation QA | `python scripts/qa/validate_batch3_remediation.py` | `91 passed, 0 failed` (`EXIT 0`) | Schema v2.0 (`14` tables, `130` cols), data dictionary & FLD/SMAP parity |
| Slice 4 KPI Registry QA + Negative Self-Test | `python scripts/qa/validate_slice4_kpi_spec.py` + `--self-test` | `148 passed, 0 failed` + `11 passed, 0 failed` (`EXIT 0`) | `Batch4_Slice4_KPI_Spec_Registry.json`, `0/9` approved, `REQ-KPI-03` empty SQL hold, `02_Staging_and_RBAC_Extensions.sql` hash intact |
| BI Reconciliation QA | `python scripts/qa/verify_bi_reconciliation.py` | `30 passed, 0 failed` (`EXIT 0`) | Curated view alignment & read-only RBAC contract checks |
| Workbench Typecheck, Unit/API Tests & Build | `npm run lint && npm test && npm run build` (`D:\AureoleBI\workbench`) | `tsc` `0`, `11/11` tests pass, `vite build` `0` | `types.ts`, `server.ts`, `DemoCollectionView.tsx`, `/api/demo-collection` Phase C telemetry + 11 deliverable docs |

## Live PostgreSQL 16.14 Security, Trigger & Mass-Balance Proofs

- **Least-Privilege `ape_bi_reader` Denial Checks (`SQLSTATE 42501`):** `ape_service.service_tickets = True`, `ape_service.amc_contracts = True`, `staging.ingestion_batch_log = True`, `staging.dq_quarantine = True`; allowed on `ape_service.equipment_master` (`120`), `ape_service.v_equipment_amc_status` (`120`), `ape_service.v_ticket_cost_summary` (`180`).
- **Trigger Guard (`fn_enforce_batch_lifecycle`):** Direct illegal `RECEIVED -> COMMITTED` transition rejected with `psycopg2.errors.RaiseException` and rolled back cleanly.
- **Immutable Archive Guard:** Mode `0444` write-bit cleared after archival, exact duplicate batch detection without overwriting existing archive, and fail-closed `ARCHIVE_TAMPER_DETECTED` upon post-archive byte mutation.
- **Note on Pytest Warnings:** All 4 warnings originate from intentional duplicate ZIP entry fixture creation inside `test_new02_duplicate_xlsx_zip_entries_rejected_cli_and_api`.
