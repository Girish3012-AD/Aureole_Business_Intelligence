# Batch 4 Slice 2 (Phases 4 & 5) — PostgreSQL 16.14 SQL Execution Log

- **Execution Date:** `2026-12-04 23:44:15 +05:30`
- **Container Image:** `postgres:16-alpine` (loopback `127.0.0.1:55433 -> 5432`)
- **Containers:**
  - `aureole_ape_pg16_p4main` (`c00056b7b7f9f782320a5747037e1e53c7df3e95ed520486c60d1e64148b12ff`) — Part A Main Install, Rerun, Behavioral Tests, Cross-Tx Triggers, Stage 3A `17/17`, Phase 5 Audit
  - `aureole_ape_pg16_p4probe` (`d7e74d3f8e5c4007ae45598c44302be02e3a2b28827b305b305b2258ce69251a`) — Part B `9/9` Negative Drift Probes (`p9a`–`p9f_fn`) + Rollback + Restored Rerun
- **Executed SQL Hashes Verified Pre-Run:**
  - `Database_Schema.sql`: `31,898` bytes, `75f157612e691ed7628110b46ecc6573f39184f077b0804162c634c6f543bf82`
  - `02_Staging_and_RBAC_Extensions.sql`: `86,234` bytes, `798fceccec5f785a34023cd2a2d462f0b2bde42275e7a9bdf3893866b5fedd09`
  - `Slice2_Staging_and_RBAC_Tests.sql`: `32,084` bytes, `f456992fc041838c9aa15f87e97b85d92d367709dda78221768674eec08216a2`

---

## 1. Command & Exit-Code Ledger (`18 / 18` Expected Exits Matched)

| Phase / Step | Execution Label | Target DB | Exit Code | Verdict |
|---|---|---|---|---|
| Part A.1 | `P4_01_BASE_SCHEMA_V2` | `aureole_ape_dev` | **`0`** | **PASS** |
| Part A.2 | `P4_01_SLICE2_CLEAN_INSTALL` | `aureole_ape_dev` | **`0`** | **PASS** |
| Part A.3 | `P4_02_SLICE2_IDENTICAL_RERUN` | `aureole_ape_dev` | **`0`** | **PASS (`IDENTICAL_RERUN`)** |
| Part A.4 | `P4_04_SLICE2_BEHAVIORAL_TESTS` (`PG-R01`–`R07`) | `aureole_ape_dev` | **`0`** | **PASS (`10` notices)** |
| Part A.5 | `P4_08_CROSS_TX_ETL_TRIGGERS` | `aureole_ape_dev` | **`0`** | **PASS (`4/4` triggers)** |
| Part A.6 | `P4_09_STAGE3A_CORE_TESTS` (`PG-T01`–`T11`) | `aureole_ape_dev` | **`0`** | **PASS (`11/11`)** |
| Part A.7 | `P4_09_STAGE3A_SUPP_TESTS` (`PG-S01`–`S06`) | `aureole_ape_dev` | **`0`** | **PASS (`6/6`)** |
| Part A.8 | `P5_INDEPENDENT_SECURITY_AUDIT` | `aureole_ape_dev` | **`0`** | **PASS (`0` leaks)** |
| Part B.1 | `PROBE_P9A_MISSING_APE_SERVICE` + rollback verify | `db_p9a` | **`3` / `0`** | **PASS (`roles_after=0, stg_after=0`)** |
| Part B.2 | `PROBE_P9B_ABORT_ON_PUBLIC` + rollback verify | `db_p9b` | **`3` / `0`** | **PASS (`roles_after=0, stg_after=0`)** |
| Part B.3 | `PROBE_P9B_FN_ABORT_PROACL` | `db_p9b_fn` | **`3`** | **PASS (`fn_set_updated_at` baseline guard)** |
| Part B.4 | `PROBE_P9C_ABORT_PARTIAL` | `db_p9c` | **`3`** | **PASS (`roles=1, staging_schema_exists=f`)** |
| Part B.5 | `PROBE_P9D_ABORT_MEMBERSHIP` | `aureole_ape_dev` | **`3`** | **PASS (`pg_auth_members (1)`)** |
| Part B.6 | `PROBE_P9E_ABORT_STAGING_ACL` | `aureole_ape_dev` | **`3`** | **PASS (`staging` ACL drift)** |
| Part B.7 | `PROBE_P9E_DEFACL_ABORT` | `aureole_ape_dev` | **`3`** | **PASS (`pg_default_acl` drift)** |
| Part B.8 | `PROBE_P9F_ABORT_APE_TBL_ACL` | `aureole_ape_dev` | **`3`** | **PASS (`ape_service` whitelist drift)** |
| Part B.9 | `PROBE_P9F_FN_ABORT_PUBLIC_EXEC` | `aureole_ape_dev` | **`3`** | **PASS (`fn_set_updated_at` ACL drift)** |
| Part B.10 | `PROBE_FINAL_IDENTICAL_RERUN` | `aureole_ape_dev` | **`0`** | **PASS (`IDENTICAL_RERUN`)** |

---

## 2. Verbatim Key Log Excerpts

### 2.1 Clean Install & Identical Rerun (`rc=0, rc=0`)
```text
=== RUN P4_01_SLICE2_CLEAN_INSTALL [aureole_ape_dev] ===
BEGIN
SET
SET
DO
COMMIT
=== EXIT P4_01_SLICE2_CLEAN_INSTALL => 0 ===
=== RUN P4_02_SLICE2_IDENTICAL_RERUN [aureole_ape_dev] ===
BEGIN
SET
SET
NOTICE:  IDENTICAL_RERUN: All Slice 2 roles, objects, definitions, and exact ACLs verified; 0 mutations applied.
DO
COMMIT
=== EXIT P4_02_SLICE2_IDENTICAL_RERUN => 0 ===
```

### 2.2 Slice 2 Behavioral Suite `PG-R01`–`PG-R07` (`rc=0`)
```text
NOTICE:  PG-R01 PASS: PG 16.14 (ver=160014) & exact staging inventory verified (tbl=2, cols=21+14, seq=1, con=28, idx=9, fn=4, trg=5).
NOTICE:  PG-R02 PASS: 3 NOLOGIN least-privilege roles verified, 0 pg_auth_members, cross-role switch denied (42501).
NOTICE:  PG-R03 PASS (Static ACLs): staging & ape_service PUBLIC=0 (incl. fn_set_updated_at), ownership & grant_option=0, global pg_default_acl f rows=1.
NOTICE:  PG-R04_TRIG PASS: All 4 BEFORE UPDATE triggers on ape_service fired cleanly under ape_etl_writer with PUBLIC EXECUTE revoked.
NOTICE:  PG-R04 PASS: Positive grants verified for ape_ddl_owner, ape_bi_reader (9 objects), and ape_etl_writer.
NOTICE:  PG-R05 PASS: All unauthorised DDL, DELETE, TRUNCATE, staging, ref_*, and non-whitelisted operational table reads denied (42501).
NOTICE:  PG-R06 PASS: Filename/path regexes, lifecycle state machine, nested PII traps, and audit DELETE blocks verified.
NOTICE:  PG-R07_EXIST PASS: Existing objects reject PUBLIC/tmp_public_probe (42501, incl. ape_service.fn_set_updated_at).
NOTICE:  PG-R07f PASS: Direct function EXECUTE privilege = FALSE for tmp_public_probe across ape_service and staging.
NOTICE:  PG-R07 PASS: pg_default_acl protected newly created staging objects from PUBLIC.
=== EXIT P4_04_SLICE2_BEHAVIORAL_TESTS => 0 ===
```

### 2.3 Cross-Transaction `ape_etl_writer` Trigger Check & Stage 3A `17/17` (`rc=0, rc=0, rc=0`)
```text
NOTICE:  CROSS_TX_ETL_TRIGGER PASS: all 4 mutable ape_service tables updated updated_at > created_at as ape_etl_writer across committed txns.
=== EXIT P4_08_CROSS_TX_ETL_TRIGGERS => 0 ===
...
NOTICE:  PG-T11 PASS: updated_at (2026-12-04 18:14:31.446209+00) > created_at (2026-12-04 18:14:31.377537+00) after cross-transaction UPDATE.
=== EXIT P4_09_STAGE3A_CORE_TESTS => 0 ===
...
NOTICE:  PG-S04 PASS: All 4 BEFORE UPDATE triggers advanced updated_at > created_at cleanly.
=== EXIT P4_09_STAGE3A_SUPP_TESTS => 0 ===
```

### 2.4 Negative Drift Probes (`p9a`–`p9f_fn`) & Clean Teardown
```text
ERROR:  DRIFT_ABORT: ape_service schema missing (deploy Database_Schema.sql v2.0 first)
ERROR:  DRIFT_ABORT: unexpected PUBLIC or non-owner grants on ape_service before CLEAN_INSTALL (1)
ERROR:  DRIFT_ABORT: ape_service.fn_set_updated_at pre-install baseline altered (expected NULL proacl before CLEAN_INSTALL)
ERROR:  DRIFT_ABORT: partial Slice 2 installation state (roles=1, staging_schema_exists=f)
ERROR:  DRIFT_ABORT: role attributes (0) or dev pg_auth_members (1) drifted
ERROR:  DRIFT_ABORT: exact staging object ACLs or default ACLs drifted (PROBE_P9E_ABORT_STAGING_ACL => 3)
ERROR:  DRIFT_ABORT: exact staging object ACLs or default ACLs drifted (PROBE_P9E_DEFACL_ABORT => 3)
ERROR:  DRIFT_ABORT: ape_service additive grants exceed or deviate from approved Slice 2 whitelist
ERROR:  DRIFT_ABORT: ape_service.fn_set_updated_at ACL drifted from owner-only least privilege (proacl_null=f, acl={OWNER:OWNER:EXECUTE:f,OWNER:PUBLIC:EXECUTE:f})
NOTICE:  IDENTICAL_RERUN: All Slice 2 roles, objects, definitions, and exact ACLs verified; 0 mutations applied.
AFTER_CLEANUP_AUREOLE=NONE
DOCKER_STOP_EXIT=0
```
