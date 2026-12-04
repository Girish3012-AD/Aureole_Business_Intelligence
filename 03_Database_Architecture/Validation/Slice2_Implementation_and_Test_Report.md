# Batch 4 Slice 2 (Phase 4 Report) — PostgreSQL 16.14 Remediation, Complete 14-Item Test Matrix & Verdict

- **Verdict:** **`PASS — ALL 14 TEST MATRIX ITEMS & ALL 9 NEGATIVE DRIFT PROBES PASSED (0 FAILURES)`**
- **Execution Timestamp:** `2026-12-04 23:44:15 +05:30`
- **Track Scope:** **Track 1 ONLY** (Authoritative APE PostgreSQL `ape_service` + `staging` architecture; zero real company data accessed; Track 2 `aureole_synth` strictly excluded)
- **Remediated SQL Artifact:** [02_Staging_and_RBAC_Extensions.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql)
  - **Lines:** `1,397` | **Bytes:** `86,234` | **SHA-256:** `798fceccec5f785a34023cd2a2d462f0b2bde42275e7a9bdf3893866b5fedd09` *(remediated from pre-Phase-3 plan hash `97bb4b68...` under Gate 2 approval)*
- **Behavioral Test Suite:** [Slice2_Staging_and_RBAC_Tests.sql](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_Staging_and_RBAC_Tests.sql) (`606` lines, `32,084` bytes, SHA-256 `f456992fc041838c9aa15f87e97b85d92d367709dda78221768674eec08216a2`)
- **Authoritative Base Schema:** [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) (`v2.0`, `587` lines, `31,898` bytes, SHA-256 `75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82` — **100% preserved untouched**)
- **Companion Reports:**
  - [Slice2_SQL_Execution_Log.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_SQL_Execution_Log.md)
  - [Slice2_Independent_DB_Verification_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_Independent_DB_Verification_Report.md) *(Phase 5 Security Audit)*
  - [Slice2_SHA256_Manifest.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_SHA256_Manifest.md)

---

## 1. Environment Isolation & Teardown Verification

- **Engine:** `PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit` (`server_version_num = 160014`)
- **Disposable Containers:** `aureole_ape_pg16_p4main` (`c00056b7b7f9...`) & `aureole_ape_pg16_p4probe` (`d7e74d3f8e5c...`), bound exclusively to loopback `127.0.0.1:55433 -> 5432`.
- **Database / Role:** Ephemeral `aureole_ape_dev` (plus isolated probe DBs `db_p9a`, `db_p9b`, `db_p9b_fn`, `db_p9c`) under ephemeral superuser `aureole_ape_admin`; zero company datasets touched.
- **Teardown Proof:** Both test containers removed cleanly (`AFTER_CLEANUP_AUREOLE=NONE`) and Docker Desktop stopped (`DOCKER_STOP_EXIT=0`).

---

## 2. Remediations Applied & Verified Live (`Gate 2` Fixes)

1. **`v_expected_cons` `pg_constraint` Metadata (`L87–L114`):** Updated all `22` `CHECK` entries (`28` total constraints) with exact PostgreSQL `16.14` `conkey` columns, deparsed `TRIM(BOTH FROM ...)`, and `sha256_checksum ~ ...`.
2. **`pg_sequences.data_type` Comparison (`L889`):** Changed `s.data_type = 'bigint'` to `pg_catalog.format_type(s.data_type, NULL) = 'bigint'`.
3. **Role-Global Function Default Privileges (`L1321` & `L1007–L1035`):** Replaced schema-scoped function revoke with `ALTER DEFAULT PRIVILEGES FOR ROLE ape_ddl_owner REVOKE ALL ON FUNCTIONS FROM PUBLIC;` and checked `defaclnamespace = 0` (`f`) + zero schema-level `staging` overrides.
4. **Revocation of `PUBLIC EXECUTE` on `ape_service.fn_set_updated_at()` (`L1393`) + Mode-Aware Preflight (`L587–605`, `L670–674`, `L1089–1110`):** Revoked `PUBLIC EXECUTE` inside Slice 2 (`Database_Schema.sql` untouched) while enforcing `p.proacl IS NULL` prior to `CLEAN_INSTALL` and owner-only `{OWNER:OWNER:EXECUTE:f}` on `IDENTICAL_RERUN`.
5. **Expanded Trigger & ACL Coverage in [Slice2_Staging_and_RBAC_Tests.sql](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_Staging_and_RBAC_Tests.sql):** Verified `ape_etl_writer` `BEFORE UPDATE` trigger execution across all `4` mutable `ape_service` tables (`PG-R04_TRIG` + cross-transaction `P4_08_CROSS_TX_ETL_TRIGGERS`), `ape_service` `PUBLIC = 0` on functions (`PG-R03`, `PG-R07e`, `PG-R07f`), and `pg_default_acl` leak prevention (`PG-R07`).

---

## 3. Complete 14-Item Phase 4 Test Matrix

| # | Requirement | Status | Execution Evidence Summary |
|---|---|---|---|
| **1** | **Clean installation** | **PASS** | `P4_01_BASE_SCHEMA_V2 => 0` followed by `P4_01_SLICE2_CLEAN_INSTALL => 0` (`BEGIN ... DO ... COMMIT`). |
| **2** | **Identical rerun** | **PASS** | `P4_02_SLICE2_IDENTICAL_RERUN => 0` emitting `NOTICE: IDENTICAL_RERUN: All Slice 2 roles, objects, definitions, and exact ACLs verified; 0 mutations applied.` |
| **3** | **Negative drift probes `p9a–p9f`** | **PASS** | All `9/9` probes aborted cleanly with `exit 3`: `p9a` missing `ape_service`, `p9b` pre-install `PUBLIC` table grant, `p9b_fn` pre-install altered `fn_set_updated_at` `proacl`, `p9c` partial roles, `p9d` membership drift, `p9e` `staging` table ACL drift, `p9e_defacl` global function default-ACL drift, `p9f` `ape_service` table ACL drift, `p9f_fn` `fn_set_updated_at` `PUBLIC EXECUTE` drift; then `PROBE_FINAL_IDENTICAL_RERUN => 0`. |
| **4** | **`PG-R01` through `PG-R07`** | **PASS** | `P4_04_SLICE2_BEHAVIORAL_TESTS => 0`: `PG-R01 PASS`, `PG-R02 PASS`, `PG-R03 PASS`, `PG-R04_TRIG PASS`, `PG-R04 PASS`, `PG-R05 PASS`, `PG-R06 PASS`, `PG-R07_EXIST PASS`, `PG-R07f PASS`, `PG-R07 PASS`. |
| **5** | **Default privilege verification** | **PASS** | `pg_default_acl` holds `1` row (`ape_ddl_owner \| <GLOBAL> \| 0 \| f \| ape_ddl_owner=X/ape_ddl_owner`), `0` `staging` schema overrides, `0` `PUBLIC` grants; `PG-R07` verified creating `staging.fn_tmp_defacl_probe()` & `staging.tbl_tmp_defacl_probe` yields `fn=0, tbl=0` `PUBLIC` leakage. |
| **6** | **Function & table ACL drift detection** | **PASS** | Live `p9e`, `p9e_defacl`, `p9f`, and `p9f_fn` probes all caught exact injected table, default-privilege, and function ACL drift (`exit 3`, `DRIFT_ABORT`). |
| **7** | **`PUBLIC EXECUTE` revocation verification** | **PASS** | `ape_service.fn_set_updated_at()` `proacl = {aureole_ape_admin=X/aureole_ape_admin}` (`proacl_is_null = f`, `PUBLIC = 0`); `PG-R03` & `PG-R07f` confirmed `has_function_privilege = FALSE` for `'public'`, `tmp_public_probe`, `ape_bi_reader`, `ape_etl_writer`, and `ape_ddl_owner`. |
| **8** | **All `4` trigger checks under `ape_etl_writer`** | **PASS** | Both intra-transaction (`PG-R04_TRIG => 0`) and committed cross-transaction (`P4_08_CROSS_TX_ETL_TRIGGERS => 0`) confirmed `ape_etl_writer` `UPDATE` fires `trg_*_set_updated_at` (`updated_at > created_at`) on `customer_reference`, `equipment_master`, `amc_contracts`, and `service_tickets` with `PUBLIC EXECUTE` revoked. |
| **9** | **Stage 3A non-regression (`17/17`)** | **PASS** | `P4_09_STAGE3A_CORE_TESTS` (`PG-T01`–`T11`) exited **`0`** and `P4_09_STAGE3A_SUPP_TESTS` (`PG-S01`–`S06`) exited **`0`** (`17/17 PASS`) after Slice 2 hardening. |
| **10** | **Rollback & idempotency checks** | **PASS** | `p9a` & `p9b` preflight aborts verified atomic `BEGIN ... COMMIT` rollback (`roles_after = 0, stg_after = 0`); rerun verified `0` mutations (`exit 0`). |
| **11** | **PostgreSQL `16.14` compatibility** | **PASS** | Verified directly on `PostgreSQL 16.14` (`160014`) across DDL, triggers, constraint deparse, `regtype`, global default ACLs, and `aclexplode`. |
| **12** | **Base schema preservation** | **PASS** | [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) remains `31,898` bytes (`75f15761...`, unchanged); Stage 3A `17/17` unaffected; `validate_batch3_remediation.py` `91/91` & `validate_pm_consistency.py` `139/139` pass. |
| **13** | **Independent database verification** | **PASS** | Full Phase 5 `psql` catalog & `aclexplode` audit (`P5_INDEPENDENT_SECURITY_AUDIT => 0`) documented in [Slice2_Independent_DB_Verification_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/Slice2_Independent_DB_Verification_Report.md). |
| **14** | **Docker/container cleanup** | **PASS** | All disposable containers (`aureole_ape_pg16_p4main`, `aureole_ape_pg16_p4probe`) removed (`AFTER_CLEANUP_AUREOLE=NONE`) and Docker Desktop stopped (`DOCKER_STOP_EXIT=0`). |

---

## 4. Detailed Negative Drift Probe Results (`9 / 9 PASS`)

| Probe ID | Injected Drift Scenario | Expected Exit / Error | Observed Exit | Observed Message |
|---|---|---|---|---|
| `p9a` | Missing `ape_service` schema (`db_p9a`) | `3` / `ape_service schema missing` | **`3`** | `DRIFT_ABORT: ape_service schema missing (deploy Database_Schema.sql v2.0 first)` (`roles_after=0, stg_after=0`) |
| `p9b` | Pre-install `GRANT SELECT ON ape_service.equipment_master TO PUBLIC` (`db_p9b`) | `3` / `unexpected PUBLIC or non-owner grants` | **`3`** | `DRIFT_ABORT: unexpected PUBLIC or non-owner grants on ape_service before CLEAN_INSTALL (1)` (`roles_after=0, stg_after=0`) |
| `p9b_fn` | Pre-install altered `ape_service.fn_set_updated_at` `proacl` (`db_p9b_fn`) | `3` / `fn_set_updated_at pre-install baseline altered` | **`3`** | `DRIFT_ABORT: ape_service.fn_set_updated_at pre-install baseline altered (expected NULL proacl before CLEAN_INSTALL)` |
| `p9c` | Partial install (`ape_ddl_owner` role only, `staging` absent) (`db_p9c`) | `3` / `partial Slice 2 installation state` | **`3`** | `DRIFT_ABORT: partial Slice 2 installation state (roles=1, staging_schema_exists=f)` |
| `p9d` | Membership drift (`GRANT ape_bi_reader TO ape_etl_writer`) | `3` / `role attributes ... or dev pg_auth_members` | **`3`** | `DRIFT_ABORT: role attributes (0) or dev pg_auth_members (1) drifted` |
| `p9e` | Staging table ACL drift (`GRANT SELECT ON staging.dq_quarantine TO ape_bi_reader`) | `3` / `exact staging object ACLs or default ACLs drifted` | **`3`** | `DRIFT_ABORT: exact staging object ACLs or default ACLs drifted` (`line 1029`) |
| `p9e_defacl` | Function default ACL drift (`ALTER DEFAULT PRIVILEGES ... GRANT EXECUTE ... TO PUBLIC`) | `3` / `exact staging object ACLs or default ACLs drifted` | **`3`** | `DRIFT_ABORT: exact staging object ACLs or default ACLs drifted` (`line 1029`) |
| `p9f` | `ape_service` table ACL drift (`GRANT DELETE ON ape_service.equipment_master TO ape_etl_writer`) | `3` / `ape_service additive grants exceed or deviate` | **`3`** | `DRIFT_ABORT: ape_service additive grants exceed or deviate from approved Slice 2 whitelist` (`line 1073`) |
| `p9f_fn` | Function ACL drift (`GRANT EXECUTE ON FUNCTION ape_service.fn_set_updated_at() TO PUBLIC`) | `3` / `fn_set_updated_at ACL drifted` | **`3`** | `DRIFT_ABORT: ape_service.fn_set_updated_at ACL drifted from owner-only least privilege (proacl_null=f, acl={OWNER:OWNER:EXECUTE:f,OWNER:PUBLIC:EXECUTE:f})` (`line 1093`) |
