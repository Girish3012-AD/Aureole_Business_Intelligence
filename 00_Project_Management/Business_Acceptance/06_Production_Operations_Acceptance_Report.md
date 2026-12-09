# AUREOLEBI — PRODUCTION OPERATIONS ACCEPTANCE REPORT

- **Document ID:** `BA-REP-06-20261207`
- **Phase Reference:** Phase 6 — Production Operational Acceptance (Backup/Restore, Scheduling, Monitoring, Rollback, Security & Performance)
- **Engineering & Automated Operational Test Status:** **`VERIFIED` (`3 / 3` ops pytest lifecycle checks PASS; `11 / 11` cryptographic baseline SHA-256 locks PASS)**
- **Target Production Host Cutover Status:** **`PENDING GO-LIVE CUTOVER` (Blocked on `T1-007` business sign-off and target production PostgreSQL `16.14` host provisioning)**

---

## 1. Operational Capability & Verification Matrix

| Operational Domain | Implemented Tooling / Script | Automated Verification Test & Result (`2026-12-07`) | Target Production Host Acceptance Status |
|---|---|---|---|
| **1. Pre-Flight DDL Integrity & PostgreSQL Provisioning** | `scripts/ops/deploy_track1_postgres.py` | **`VERIFIED` (`test_deploy_track1_postgres_preflight_and_dry_run` PASS):** Verifies exact SHA-256 digests of `Database_Schema.sql` (`b2a69285...`), `02_Staging_and_RBAC_Extensions.sql` (`f27da79a...`), and `04_Curated_BI_Reporting_Views.sql` before executing `psql -v ON_ERROR_STOP=1`. | **`READY FOR TARGET PG 16.14 CUTOVER`** |
| **2. Cryptographic Backup Snapshot & Restore Verification** | `scripts/ops/backup_and_restore.py` (`create`, `verify`, `restore`) | **`VERIFIED` (`test_backup_verify_and_restore_snapshot_lifecycle` PASS):** Generates timestamped backup snapshot with `backup_manifest.json` storing per-file SHA-256 digests, detects any byte tampering on `verify`, and restores clean state on `restore`. | **`VERIFIED IN CONTAINER / PENDING PROD CRON BINDING`** |
| **3. Scheduled Ingestion Execution & Concurrency Locking** | `scripts/ops/scheduled_ingestion_runner.py` | **`VERIFIED` (`test_scheduled_ingestion_runner_and_rollback` PASS):** Acquires atomic PID lockfile (`.scheduled_ingestion.lock`) to prevent overlapping runs, processes manifests in deterministic order (`PM01` -> `PM04` -> `PM05` -> `PM06`), and writes structured JSON run telemetry. | **`VERIFIED IN CONTAINER / PENDING PROD SYSTEMD TIMER`** |
| **4. Monitoring, Audit Logging & Alerting** | `scripts/ingestion/gatekeeper_cli.py --audit-jsonl`, `scheduled_ingestion_runner.py --telemetry-out` | **`VERIFIED`:** Appends immutable JSONL audit records for every scan (`PASS_ZERO_PII`, `FAIL_PII_REJECTED`, `REJECTED_CONTRACT_OR_RECEIPT`) with `AUD-07` PII value redaction (`[REDACTED:PAN]`, `[REDACTED:MOBILE_IN]`, etc.). | **`VERIFIED / PENDING SIEM OR SMTP ALERT HOOK ON EXIT!=0`** |
| **5. Batch Rollback & Recovery (`rollback_batch.py`)** | `scripts/ops/rollback_batch.py` | **`VERIFIED` (`test_scheduled_ingestion_runner_and_rollback` PASS):** Evicts records associated with a target `--batch-id` in reverse topological order (`service_assignments` -> `service_tickets` -> `amc_contracts` -> `equipment_master`), marks `ingestion_batch_log.status = 'ROLLED_BACK'`, and preserves `0444` raw archives for forensic audit. | **`VERIFIED`** |
| **6. RBAC, Security & Cryptographic Baseline Locks** | `02_Staging_and_RBAC_Extensions.sql`, `04_Curated_BI_Reporting_Views.sql`, `validate_slice4_kpi_spec.py` | **`VERIFIED`:** `4` least-privilege roles (`ape_schema_owner`, `ape_etl_loader`, `ape_bi_reader`, `ape_auditor_readonly`) with `NOLOGIN` + `REVOKE ALL FROM PUBLIC`; `11 / 11` protected baseline files verified byte-for-byte intact. | **`VERIFIED`** |
| **7. Query & ETL Performance Baseline** | `01_Schema_Validation_Tests.sql`, `test_stage3b_pipeline.py`, `test_pipeline.py` | **`VERIFIED`:** All 16 B-tree indexes (`idx_equip_customer`, `idx_equip_model`, `idx_tickets_unit`, `idx_tickets_reported`, `idx_amc_unit`, `idx_amc_dates_status`, etc.) defined in DDL v2.0; full 599-assertion automated verification suite completes in `< 15 seconds`. | **`VERIFIED`** |

---

## 2. Production Disaster Recovery (`RPO` / `RTO`) Targets & Operational Sign-Off

- **Recovery Point Objective (`RPO`):** `0` lost batches (every accepted source file + signed manifest is archived in POSIX mode `0444` prior to database load, and daily `backup_and_restore.py create --pg-url` snapshots capture full PostgreSQL custom-format dumps).
- **Recovery Time Objective (`RTO`):** `< 30 minutes` to restore schema + latest verified snapshot via `backup_and_restore.py restore` and replay any subsequent mode-`0444` archived batches.
- **Operational Acceptance Gate:** Technical operations scripts are **`VERIFIED`**; final production operations sign-off (`BA-012`) executes upon provisioning the target APE PostgreSQL 16.14 instance and running a live backup/restore drill with APE IT.
