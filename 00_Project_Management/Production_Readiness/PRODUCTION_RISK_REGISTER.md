# AUREOLEBI — PRODUCTION RISK & BLOCKER REGISTER

- **Document ID:** `PR-RR-20261207-V1.0`
- **Review Date:** `2026-12-07`

---

## 1. Active External Governance Blockers (`Track 1`)

| Risk / Blocker ID | Category | Severity | Description | Engineering Mitigation Implemented | Current Status | Owner |
|---|---|---|---|---|---|---|
| **`BLK-MC-01..06`** | External Governance | **BLOCKER** | Management Confirmations `MC-01` through `MC-06` and pre-anonymised Stage 3B source extracts (`PM01`, `PM04`, `PM05`, `PM06`) await written sign-off from Prashant / APE Leadership. | Built `--mode STAGE3B_AUTHORIZED` with signed `--mc06-registry` enforcement (`CF-09`) so pipeline unlocks immediately upon receipt of signed `MC-06` registry token without code changes. | **`OPEN — EXTERNAL SIGN-OFF PENDING`** | Prashant / APE Leadership |
| **`BLK-KPI-03`** | Business / Data Availability | **HIGH** | `REQ-KPI-03` (`MTBF`) requires equipment runtime/operating hours not present in standard service ticket logs (`BA-02`). | Kept `REQ-KPI-03` at zero SQL queries in `03_PreValidation_KPI_Reconciliation_Contracts.sql` and `05_Production_Approved_KPI_Contracts.sql` (`BLOCKED_NO_OPERATING_HOURS_SOURCE`) to prevent unapproved calendar-time proxies. | **`GATED PENDING MC-01/MC-02`** | APE Service Head |
| **`BLK-KPI-09`** | Tier 2 Scope Gate | **MEDIUM** | `REQ-KPI-09` (`Spare-Parts Consumption`) depends on Tier 2 dataset `PM12` (`spare_parts_usage`), which is deferred under Gate 3 (`DEC-015`). | Gatekeeper blocks `PM11`/`PM12` by default (`AUD-01`); `REQ-KPI-09` SQL contract remains documented as `GATED_OPTIONAL_TIER2` until `MC-04` & SCR approval. | **`GATED PENDING MC-04`** | APE Stores / Service Head |

---

## 2. Remediated Technical & Security Risks (`Closed in Phase 1–5`)

| Risk ID | Audit Finding Ref | Initial Risk Description | Remediation & Control Verification | Post-Remediation Status |
|---|---|---|---|---|
| **`RSK-CF07`** | `CF-07` & `CF-09` | Hardcoded `D:\AureoleBI` prevented Linux execution and `SYNTHETIC_FIXTURE_ONLY` lacked a governed production landing path. | Dynamic `Path(__file__).resolve().parents[2]` across all ingestion & QA modules + `--mode STAGE3B_AUTHORIZED` requiring explicit `--landing-root` and signed `--mc06-registry`. | **`CLOSED / VERIFIED`** |
| **`RSK-CF08`** | `CF-08` | Mixed-case primary keys (`tkt-001` vs `TKT-001`) could bypass case-sensitive duplicate checks. | `scripts/ingestion/normalizer.py` enforces canonical `UPPER(TRIM(...))` and case-folded collision quarantine (`CF08_CASE_FOLDED_PK_COLLISION`). | **`CLOSED / VERIFIED`** |
| **`RSK-CF01-03`** | `CF-01`, `CF-02`, `CF-03` | Source IDs exceeding `VARCHAR(20)` (`customer_id`, `warranty_policy_id`, `engineer_id`) could cause silent truncation or unhandled SQL exceptions. | `normalizer.py` pre-screens all DDL `VARCHAR` ceilings and routes overflows to `staging.dq_quarantine` (`CF01_CF03_VARCHAR_WIDTH_OVERFLOW`). | **`CLOSED / VERIFIED`** |
| **`RSK-CF05`** | `CF-05` | `PM06` extract includes `engineer_id`, whereas `ape_service.service_tickets` v2.0 has no `engineer_id` column. | `normalizer.py` & `stage3b_etl_loader.py` support configurable `CF-05` policies: `OPT_C3_EXCLUDE` (default) and `OPT_C1_ASSIGNMENT_SYNTHESIS` (routes to `service_assignments`). | **`CLOSED / VERIFIED`** |
| **`RSK-D06`** | `D-06` & `D-04` | `ape_bi_reader` had `SELECT` denied on `service_tickets` and `amc_contracts`, blocking Power BI execution of `REQ-KPI-02`, `04`, `05`, `08`. | `04_Curated_BI_Reporting_Views.sql` exposes 4 read-only non-PII curated views (excluding `resolution_summary`) granted `SELECT` to `ape_bi_reader`. | **`CLOSED / VERIFIED`** |
| **`RSK-T2-ML`** | `T2-CAV-03` | Track 2 unregularized depth-3 `GradientBoostingRegressor` overfit one-hot noise (`MAE 10.62` vs baseline `9.72`). | Regularized depth-1 feature-pruned `GradientBoostingRegressor` achieves `MAE 9.72` (`R2 0.340`) with 5-fold `TimeSeriesSplit` CV 95% confidence intervals. | **`CLOSED / VERIFIED`** |
