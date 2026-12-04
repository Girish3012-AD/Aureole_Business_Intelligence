# Batch 4 Slice 2 (Phases 4 & 5) — SHA-256 Artifact & Baseline Integrity Manifest

- **Manifest Date:** `2026-12-04 23:46 +05:30`
- **Status:** **`PASS — SLICE 2 REMEDIATED, 14/14 MATRIX & 9/9 DRIFT PROBES VERIFIED, 0 SECURITY REGRESSIONS`**
- **Scope:** Track 1 ONLY (`ape_service` + `staging` in isolated PostgreSQL `16.14`); zero protected Batch 1–3 files modified; zero `00_Project_Management/*` or `02_Data_Readiness/*` files modified during Phases 4–5; zero Git commits/pushes.

---

## 1. Remediated Slice 2 Deliverable Checksums

| Artifact Path | Role | Lines | Size (Bytes) | SHA-256 Checksum | Pre-Phase-3 SHA-256 (Baseline) |
|---|---|---|---|---|---|
| [02_Staging_and_RBAC_Extensions.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql) | Remediated Slice 2 staging & RBAC SQL (`4` Gate 2 fixes) | `1,397` | `86,234` | `798fceccec5f785a34023cd2a2d462f0b2bde42275e7a9bdf3893866b5fedd09` | `97bb4b682b44b4ee341e11475aafe263d5a4ba968a7d11b89e2bcfce7dd3d8cd` |
| [Slice2_Staging_and_RBAC_Tests.sql](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_Staging_and_RBAC_Tests.sql) | Runtime PG `16.14` RBAC, grant, denial, `PG-R04_TRIG`, `PG-R07` & trigger tests | `606` | `32,084` | `f456992fc041838c9aa15f87e97b85d92d367709dda78221768674eec08216a2` | `94985f8405ab132d7018ca5bf3fd93b69979a3c638fc63a2b49be74074d30e7d` |
| [Slice2_Implementation_and_Test_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_Implementation_and_Test_Report.md) | Phase 4 implementation, 14-item matrix & `9/9` negative drift report | `69` | `10,611` | `04e970ce6f5e6adfb4bea77ad9bfc8300451b06888fd107e022aceeac5f8189f` | `bb41415a02e05e1e43e526cdeea1eef52979feda492f01347cfcb8743a2f2a5e` |
| [Slice2_SQL_Execution_Log.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_SQL_Execution_Log.md) | Verbatim PG `16.14` execution ledger & clean container teardown proof | `102` | `6,808` | `ae87b00f837a2345ff71dcfb7e138610dfa5ae6dc89d94936c81cb074c4e3f71` | `fda3e3cef0f9f408b31333dd707d9d75f1b9af4a3ae7e2134a7ae086cbd08e5a` |
| [Slice2_Independent_DB_Verification_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_Independent_DB_Verification_Report.md) | Phase 5 independent `pg_catalog` & `aclexplode` security audit | `96` | `8,169` | `1dbaa3586440a52f72edc56bc8917f309ab0b43966becab91f36beb1629be632` | `91ff4d3e8951dc81e9f85d419a0bb6a0ba711bf31c8a0b891f0f0ddb6a3d93b8` |

---

## 2. Preserved Authoritative Base Schema & Protected Baselines

| Artifact Path | Role | Lines | Size (Bytes) | SHA-256 Checksum | Verification Status |
|---|---|---|---|---|---|
| [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) | Authoritative Track 1 `ape_service` DDL (`v2.0`) | `587` | `31,898` | `75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82` | **UNCHANGED** (`Stage 3A` `17/17 PASS` post-hardening) |
| Protected Baselines (`8/8` Batch 3 + `10/10` PM) | Batch 1–3 & Stage 3A protected assets | — | — | Verified via `validate_batch3_remediation.py` & `validate_pm_consistency.py` | **UNCHANGED (`91/91 PASS`, `139/139 PASS`)** |
