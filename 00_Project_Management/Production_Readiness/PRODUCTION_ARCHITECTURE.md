# AUREOLEBI — PRODUCTION ARCHITECTURE & DATA GOVERNANCE SPECIFICATION

- **Document ID:** `PR-ARCH-20261207-V1.0`
- **Target Entity (Track 1):** Aureole Process Equipment Pvt. Ltd. (`CR-01` / PostgreSQL schema `ape_service`)
- **Isolated Sandbox (Track 2):** Synthetic Development Prototype (`AureoleBI_Project_Handover/` / `aureole_synth`)

---

## 1. End-to-End Production Architecture (Track 1 `ape_service`)

```
+-----------------------------------------------------------------------------------+
| 1. AUTHORIZED SOURCE LANDING ZONE (--mode STAGE3B_AUTHORIZED)                     |
|    - Signed MC-06 Release Registry (verify_mc06_release_registry / CF-09)         |
|    - Path Containment & Anti-Symlink/Junction Guard (validate_stage3b_landing_root)|
|    - Single Bounded Read + SHA-256 Prefix & Digest Authentication (AUD-05/06)     |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| 2. PRE-LANDING PII & SECURITY GATEKEEPER (pii_scanner.py)                         |
|    - ANON-01..05 Regex + Token Enforcement (^CUST_, ^ENG_)                        |
|    - Deep OOXML (.xlsx) & PDF Stream Inspection (LZW/External Rel/Zip-Bomb Block) |
|    - Immutable Raw Payload Preservation (mode 0444 in data/raw/<batch_id>/)       |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| 3. NORMALIZATION, PROFILING & QUARANTINE ROUTER (normalizer.py / profiler.py)     |
|    - CF-08: Canonical UPPER(TRIM(...)) + Case-Folded Collision Detection          |
|    - CF-01/02/03: DDL v2.0 VARCHAR(20/30/50) Ceiling Enforcement                  |
|    - CF-05: Configurable PM06.engineer_id Routing (OPT_C3_EXCLUDE / OPT_C1)       |
|    - Mass-Balance Invariant: total_rows_read == accepted + quarantined            |
+--------------------+-----------------------------------------+--------------------+
                     |                                         |
        [Valid Rows] |                                         | [Rejected Rows / PII Block]
                     v                                         v
+----------------------------------------+   +--------------------------------------+
| 4A. CORE ANALYTICAL SCHEMA             |   | 4B. STAGING & QUARANTINE LEDGER      |
|     (ape_service — 14 Tables)          |   |     (staging.ingestion_batch_log &   |
|  - ref_client_segments, ref_ticket_*   |   |      staging.dq_quarantine)          |
|  - customer_reference, warranty_ref    |   |  - trg_batch_log_mass_balance        |
|  - equipment_master, amc_contracts     |   |  - trg_dq_quarantine_pii_guard       |
|  - engineer_reference, service_tickets |   |    (blocks raw PII in JSONB)         |
|  - service_assignments, spare_parts_*  |   +--------------------------------------+
+--------------------+-------------------+
                     |
                     v
+-----------------------------------------------------------------------------------+
| 5. CURATED BI VIEW & RBAC REPORTING LAYER (04_Curated_BI_Reporting_Views.sql)     |
|    - v_equipment_amc_status (1:1 unit grain; Active > Upcoming > Expired)         |
|    - v_ticket_cost_summary (child-vs-header precedence; zero double-counting)     |
|    - v_bi_ticket_turnaround_diagnostics (REQ-KPI-02 MTTR; excludes free-text)     |
|    - v_bi_ftf_repeat_diagnostics (REQ-KPI-04 FTFR/Repeat; pre-aggregates visits)  |
|    - v_bi_failure_mode_downtime_pareto (REQ-KPI-05 Pareto & cost share)           |
|    - v_bi_amc_contract_margin (REQ-KPI-08 AMC margin; remediates D-04 & D-06)     |
|    - Granted SELECT to least-privilege role: ape_bi_reader                        |
+-----------------------------------------------------------------------------------+
```

---

## 2. Role-Based Access Control (RBAC) Matrix (`D-06` Remediated)

| Database Role | Purpose | Base Tables (`ape_service.*`) | Staging Ledger (`staging.*`) | Curated BI Views (`v_equipment_amc_status`, `v_ticket_cost_summary`, `v_bi_*`) | Free-Text `service_tickets.resolution_summary` |
|---|---|---|---|---|---|
| **`ape_etl_loader`** | Automated Stage 3B/4 ETL pipeline | `SELECT, INSERT, UPDATE` | `SELECT, INSERT, UPDATE` | `SELECT` | Write-only during sanitized load |
| **`ape_bi_reader`** | Power BI Service Account & Dashboards | `SELECT` on non-PII dimensions (`equipment_master`, `customer_reference`, `warranty_reference`, `engineer_reference`, `ref_*`) | **DENIED** | **`SELECT` on all 6 curated views (`D-06` remediated)** | **DENIED (Excluded from all curated views)** |
| **`ape_auditor_readonly`** | Governance & QA Reconciliation Auditor | `SELECT` on all `ape_service` tables | `SELECT` on `staging.*` | **`SELECT` on all 6 curated views** | Read-only audit inspection |

---

## 3. Dual-Track Isolation Architecture (`DEC-016`)

- **Track 1 (`ape_service`):** Real-company pilot architecture for Aureole Process Equipment Pvt. Ltd. (`CR-01`). Enforces fail-closed Gatekeeper containment, `MC-06` release authorization, and SHA-256 baseline locking.
- **Track 2 (`AureoleBI_Project_Handover/` / `aureole_synth`):** Self-contained synthetic sandbox across 29 tables. Every CSV and JSON output carries `_data_label = "SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"`.
