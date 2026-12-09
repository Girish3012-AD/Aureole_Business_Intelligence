# AUREOLEBI — PRODUCTION DEPLOYMENT, BACKUP & INCIDENT RUNBOOK

- **Document ID:** `PR-RUN-20261207-V1.0`
- **Target RDBMS:** PostgreSQL 15+ (`16.14` verified baseline)
- **Target Schema:** `ape_service` & `staging` (Track 1) / `aureole_synth` (Track 2 isolated sandbox)

---

## 1. Environment Prerequisites

1. **Python 3.11+ Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Environment Variables (`.env.example` — Never Commit Secrets):**
   - `APE_PG_DSN`: PostgreSQL connection string for administrative schema deployment (used only during `deploy_track1_postgres.py`).
   - `APE_ETL_PG_DSN`: PostgreSQL connection string for least-privilege `ape_etl_loader` service account.
   - `APE_BI_READER_PG_DSN`: PostgreSQL connection string for Power BI Gateway (`ape_bi_reader`).

---

## 2. Step-by-Step Database & Curated BI View Deployment

### Step 2.1: Pre-Flight Cryptographic Verification (Dry-Run)
Verify that all SQL deployment scripts exist and that `Database_Schema.sql` and `02_Staging_and_RBAC_Extensions.sql` match their locked SHA-256 digests:
```bash
python3 scripts/ops/deploy_track1_postgres.py --dry-run
```

### Step 2.2: Live PostgreSQL 15+ Schema, RBAC & Curated View Deployment
```bash
python3 scripts/ops/deploy_track1_postgres.py --pg-dsn "$APE_PG_DSN"
```
This applies in strict order:
1. `03_Database_Architecture/SQL/Database_Schema.sql` (`v2.0` — 14 tables, 2 core views, 4 triggers)
2. `03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql` (`staging.ingestion_batch_log`, `staging.dq_quarantine`, mass-balance trigger, PII guard trigger, 3 RBAC roles)
3. `03_Database_Architecture/SQL/04_Curated_BI_Reporting_Views.sql` (4 non-PII curated BI views + `SELECT` grants to `ape_bi_reader`)

---

## 3. Authorized Stage 3B / Stage 4 Batch Ingestion Execution

Once `MC-06` release authorization is signed and recorded in `mc06_registry.json`:
```bash
# 1. Verify Receipt & Run Pre-Landing ANON-01..05 PII Scan in STAGE3B_AUTHORIZED Mode
python3 -m scripts.ingestion.gatekeeper_cli gatekeep \
  --mode STAGE3B_AUTHORIZED \
  --landing-root /var/aureolebi/stage3b_landing \
  --mc06-registry /var/aureolebi/config/mc06_registry.json \
  --manifest /var/aureolebi/stage3b_landing/BATCH_20261207_001/PM01_manifest.json \
  --base-dir /var/aureolebi/stage3b_landing
```

---

## 4. Backup, Restore & Batch Rollback Procedures

1. **Create Cryptographic Snapshot:**
   ```python
   from scripts.ops.backup_and_restore import create_backup_snapshot
   create_backup_snapshot("/var/aureolebi/backups")
   ```
2. **Verify & Restore Snapshot:**
   ```python
   from scripts.ops.backup_and_restore import verify_backup_snapshot, restore_backup_snapshot
   verify_backup_snapshot("/var/aureolebi/backups/SNAP_...")
   restore_backup_snapshot("/var/aureolebi/backups/SNAP_...", "/var/aureolebi/restored")
   ```
3. **Deterministic Batch Rollback:**
   Use `scripts/ops/rollback_batch.py` (`rollback_batch_in_loader(loader, "BATCH_YYYYMMDD_NNN", reason="...")`) to mark an erroneous batch as `FAILED_ROLLBACK` in `staging.ingestion_batch_log`.
