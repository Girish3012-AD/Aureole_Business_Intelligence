# AUREOLEBI — STAGE 3B / STAGE 4 PRODUCTION ETL EXECUTION & RECONCILIATION REPORT

- **Document ID:** `BA-REP-03-20261207`
- **Phase Reference:** Phase 4 — Production Pipeline Validation & Mass-Balance Reconciliation
- **Technical Pipeline Verification Status:** **`VERIFIED` (`67 / 67` ingestion pytest checks PASS; `41 / 41` adversarial defect vectors PASS in isolated dry run)**
- **Real APE Production Data Execution Status:** **`BLOCKED` (`0` real APE files received; awaiting `T1-007` / `MC-01`..`MC-06` sign-off)**

---

## 1. Controlled 8-Step Stage 3B / Stage 4 Pipeline Execution Protocol

When authorized real APE source files (`PM01`, `PM04`, `PM05`, `PM06`) and a counter-signed `mc06_release_registry.json` are delivered by the APE Data Owner, execute the following exact command sequence in the approved staging environment (`aureole_ape_stage` / `aureole_ape_dev`) before promoting to production (`aureole_ape_prod`):

```bash
# Step 1: Pre-Flight DDL SHA-256 Verification & Schema Provisioning
python3 scripts/ops/deploy_track1_postgres.py --dry-run

# Step 2: Gatekeeper Authorization, PII Scan, Receipt Verification & Mode 0444 Immutable Raw Archiving
python3 -m scripts.ingestion.gatekeeper_cli \
  --mode STAGE3B_AUTHORIZED \
  --landing-root /var/aureolebi/landing/stage3b \
  --mc06-registry /var/aureolebi/governance/mc06_release_registry.json \
  --manifest /var/aureolebi/landing/stage3b/PM01_BATCH_YYYYMMDD_001.manifest.json \
  --file /var/aureolebi/landing/stage3b/PM01_BATCH_YYYYMMDD_001_<sha8>.csv \
  --audit-jsonl /var/aureolebi/logs/gatekeeper_audit.jsonl

# Step 3: Stage 3B Batch Registration, Mode 0444 Raw File Preservation, Profiling & Topological Load
python3 -m scripts.ops.scheduled_ingestion_runner \
  --landing-root /var/aureolebi/landing/stage3b \
  --archive-root /var/aureolebi/archive/raw_0444 \
  --mc06-registry /var/aureolebi/governance/mc06_release_registry.json \
  --mode STAGE3B_AUTHORIZED \
  --cf05-policy OPT_C3_EXCLUDE \
  --telemetry-out /var/aureolebi/logs/stage3b_execution_telemetry.json
```

---

## 2. Verification Matrix: Technical Readiness vs. Real-Data Execution

| Pipeline Control Step | Responsible Module | Workstream A Synthetic / Adversarial Verification Result (`2026-12-07`) | Workstream B Real APE Data Execution Status |
|---|---|---|---|
| **1. Stage 3B Registrar & Receipt Verifier (`CF-07` / `CF-09`)** | `scripts/ingestion/receipt_verifier.py`, `batch_registrar.py` | **`VERIFIED`:** Rejects missing/placeholder `mc06_release_ref`, SHA-256 mismatches, row-count drift, and path traversal (`EXIT=3`). | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-06`)** |
| **2. Immutable Raw Archiving (`chmod 0444`)** | `scripts/ingestion/batch_registrar.py` | **`VERIFIED`:** Copies verified payload + manifest to `<archive_root>/<batch_id>/` and sets POSIX mode `0444` (`r--r--r--`). | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-06`)** |
| **3. PII & Entity-Isolation Controls (`ANON-01`..`05`)** | `scripts/ingestion/pii_scanner.py` | **`VERIFIED`:** `63 / 63` pytest checks PASS; blocks forbidden headers, non-surrogate IDs, email/mobile/PAN/GSTIN/Aadhaar/IFSC, and non-APE entities (`EXIT=2`). | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-01` & `MC-06`)** |
| **4. Data Profiling & Completeness Inspection** | `scripts/ingestion/profiler.py` | **`VERIFIED`:** Profiles column null rates, distinct counts, `CF-08` case-folded collisions, orphan `unit_id` rates, and candidate reference values. | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-03` & `MC-06`)** |
| **5. Canonical Normalization & Width Ceilings (`CF-01`..`03`, `CF-05`, `CF-08`)** | `scripts/ingestion/normalizer.py` | **`VERIFIED`:** Enforces `UPPER(TRIM(...))`, case-folded PK deduplication (`seen_ids_ci`), `VARCHAR(20)`/`30`/`50` ceilings, and configurable `CF-05` `engineer_id` routing. | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-02` & `MC-06`)** |
| **6. Topological ETL Load (`6` Target Tables)** | `scripts/ingestion/stage3b_etl_loader.py` | **`VERIFIED`:** Loads in strict FK order: `customer_reference` -> `warranty_reference` -> `equipment_master` -> `amc_contracts` -> `service_tickets` -> `service_assignments`. | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-06`)** |
| **7. Quarantine Routing (`staging.dq_quarantine`)** | `scripts/ingestion/stage3b_etl_loader.py` | **`VERIFIED`:** Every rejected row is logged with `rule_id`, `defect_code`, `severity`, `field_name`, and `row_number`; zero silent drops. | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-06`)** |
| **8. Strict Mass-Balance Reconciliation (`Delta == 0`)** | `scripts/ingestion/stage3b_etl_loader.py` | **`VERIFIED`:** Enforces `source_row_count == valid_loaded_count + quarantined_row_count` (`reconciled = True`) on every dataset batch. | **`PENDING REAL APE DATA` (`BLOCKED` on `MC-06`)** |

---

## 3. Source-to-Target Mass-Balance Reconciliation Ledger

### 3.1 Workstream A — Isolated Synthetic Stage 3B Dry-Run Baseline (`VERIFIED`)
*Note: The figures below are strictly from the isolated Workstream A synthetic test harness (`AureoleBI_Synthetic_Stage3B_DryRun`) and must never be reported as actual APE business metrics.*

| Dataset / View | Source Rows Submitted | Valid Rows Loaded (`ape_service`) | Quarantined Rows (`staging.dq_quarantine`) | Mass-Balance Delta (`Source - Loaded - Quarantined`) | Reconciliation Outcome |
|---|---:|---:|---:|---:|---|
| `PM01` (`equipment_master`) | 51 | 40 | 11 | `0` | **`PASS` (`100% Reconciled`)** |
| `PM05` (`amc_contracts`) | 49 | 43 | 6 | `0` | **`PASS` (`100% Reconciled`)** |
| `PM06` (`service_tickets`) | 85 | 70 | 15 | `0` | **`PASS` (`100% Reconciled`)** |
| `v_ticket_cost_summary` (INR Reconciliation) | `INR 828,550.00` (CSV Header) | `INR 828,550.00` (View Header) | `INR 850,050.00` (Effective w/ Child Override) | `INR 0.00` | **`PASS` (`Zero Header Drift`)** |

### 3.2 Workstream B — Authoritative Real APE Source-to-Target Reconciliation Ledger (`PENDING REAL DATA`)

| Dataset | Batch ID | `mc06_release_ref` | Raw Source SHA-256 | Source Rows | Loaded Rows | Quarantined Rows | Mass-Balance Delta | Data Owner Sign-Off |
|---|---|---|---|---:|---:|---:|---:|---|
| **`PM01`** | `PENDING` | `PENDING MC-06` | `PENDING` | `0` | `0` | `0` | `N/A — BLOCKED` | `PENDING` |
| **`PM04`** | `PENDING` | `PENDING MC-06` | `PENDING` | `0` | `0` | `0` | `N/A — BLOCKED` | `PENDING` |
| **`PM05`** | `PENDING` | `PENDING MC-06` | `PENDING` | `0` | `0` | `0` | `N/A — BLOCKED` | `PENDING` |
| **`PM06`** | `PENDING` | `PENDING MC-06` | `PENDING` | `0` | `0` | `0` | `N/A — BLOCKED` | `PENDING` |
