# Batch 4 Slice 2 (Phase 5 Report) — Independent PostgreSQL 16.14 Security & Catalog Audit

- **Verdict:** **`PASS — ZERO SECURITY DEFECTS, ZERO PUBLIC LEAKAGES, ZERO UNAUTHORISED GRANTS OR ESCALATION PATHS`**
- **Audit Execution Timestamp:** `2026-12-04 23:44:15 +05:30`
- **Method:** Independent read-only `psql` queries directly inspecting `pg_catalog` (`pg_namespace`, `pg_roles`, `pg_auth_members`, `pg_class`, `pg_proc`, `pg_default_acl`, `aclexplode`) on freshly hardened `aureole_ape_dev` (`PostgreSQL 16.14`, `ver_num = 160014`) following clean install + identical rerun + `PG-R01`–`PG-R07` + `Stage 3A` (`17/17`).

---

## 1. Zero-Count Security Invariant Summary (`11 / 11` Invariants = `0`)

Direct single-query catalog scan across `ape_service` and `staging`:

| Invariant Audited (`pg_catalog` + `aclexplode`) | Expected Count | Observed Count | Verdict |
|---|---|---|---|
| `pub_ns_cnt` (`PUBLIC` ACLs on `ape_service` / `staging` schemas) | `0` | **`0`** | **PASS** |
| `pub_rel_cnt` (`PUBLIC` ACLs on all tables, views, sequences in `ape_service` & `staging`) | `0` | **`0`** | **PASS** |
| `pub_fn_cnt` (`PUBLIC` `EXECUTE` ACLs on all `ape_service` & `staging` functions) | `0` | **`0`** | **PASS** |
| `pub_defacl_cnt` (`PUBLIC` entries inside `pg_default_acl`) | `0` | **`0`** | **PASS** |
| `grant_option_cnt` (`is_grantable = t` on any namespace, relation, view, seq, or function) | `0` | **`0`** | **PASS** |
| `ape_membership_cnt` (`pg_auth_members` entries referencing `ape_*` roles) | `0` | **`0`** | **PASS** |
| `secdef_cnt` (`SECURITY DEFINER` functions in `ape_service` or `staging`) | `0` | **`0`** | **PASS** |
| `bi_staging_acl_cnt` (`ape_bi_reader` ACL entries on `staging` objects) | `0` | **`0`** | **PASS** |
| `ddl_owner_ape_write_cnt` (`ape_ddl_owner` non-`SELECT` ACLs on `ape_service`) | `0` | **`0`** | **PASS** |
| `etl_destructive_cnt` (`ape_etl_writer` `DELETE`/`TRUNCATE`/`REFERENCES`/`TRIGGER` ACLs) | `0` | **`0`** | **PASS** |
| `stg_rls_cnt` (unexpected RLS overrides in `staging`) | `0` | **`0`** | **PASS** |

---

## 2. Schema Ownership, Role Definitions & Membership Isolation

### 2.1 Namespaces (`pg_namespace`)
- `ape_service` -> Owner `aureole_ape_admin`, `nspacl`: `aureole_ape_admin=UC/aureole_ape_admin, ape_ddl_owner=U/aureole_ape_admin, ape_etl_writer=U/aureole_ape_admin, ape_bi_reader=U/aureole_ape_admin` (`PUBLIC` = `0`).
- `staging` -> Owner `ape_ddl_owner`, `nspacl`: `ape_ddl_owner=UC/ape_ddl_owner, ape_etl_writer=U/ape_ddl_owner` (`PUBLIC` = `0`, `ape_bi_reader` = `0`).
- `public` -> Owner `pg_database_owner`, `nspacl`: `pg_database_owner=UC/pg_database_owner, =U/pg_database_owner` (standard PostgreSQL 16 default without `CREATE` for `PUBLIC`).

### 2.2 Roles (`pg_roles`) & Memberships (`pg_auth_members`)
- `ape_bi_reader`, `ape_ddl_owner`, `ape_etl_writer`: all `NOLOGIN`, `NOSUPERUSER`, `INHERIT`, `NOCREATEDB`, `NOCREATEROLE`, `NOREPLICATION`, `NOBYPASSRLS`.
- `aureole_ape_admin`: ephemeral dev superuser (`t, t, t, t, t, t, t`).
- `pg_auth_members` involving `ape_*` or `aureole_ape_admin`: **`0 rows`** (zero cross-role inheritance or privilege escalation paths; verified by `PG-R02` runtime `42501` checks).

---

## 3. Relation, View & Sequence ACL Matrix (`67` Rows, Zero `PUBLIC`)

| Schema | Objects (`Count`) | Owner | `ape_ddl_owner` | `ape_etl_writer` | `ape_bi_reader` | `PUBLIC` |
|---|---|---|---|---|---|---|
| `staging` | `ingestion_batch_log`, `dq_quarantine` (`2` tables) | `ape_ddl_owner` | Owner (`ALL`) | `INSERT,SELECT,UPDATE` | **NONE** | **NONE** |
| `staging` | `dq_quarantine_quarantine_id_seq` (`1` seq) | `ape_ddl_owner` | `SELECT,UPDATE,USAGE` | `SELECT,USAGE` | **NONE** | **NONE** |
| `ape_service` | `5` `ref_*` tables | `aureole_ape_admin` | `SELECT` | `SELECT` | `SELECT` | **NONE** |
| `ape_service` | `customer_reference`, `equipment_master` (`2` dims) | `aureole_ape_admin` | `SELECT` | `INSERT,SELECT,UPDATE` | `SELECT` | **NONE** |
| `ape_service` | `7` operational/cost/sensitive tables (`amc_contracts`, `engineer_reference`, `service_assignments`, `service_tickets`, `spare_parts_master`, `spare_parts_usage`, `warranty_reference`) | `aureole_ape_admin` | `SELECT` | `INSERT,SELECT,UPDATE` | **NONE** | **NONE** |
| `ape_service` | `v_equipment_amc_status`, `v_ticket_cost_summary` (`2` views) | `aureole_ape_admin` | `SELECT` | `SELECT` | `SELECT` | **NONE** |
| `ape_service` | `service_assignments_assignment_id_seq`, `spare_parts_usage_usage_id_seq` (`2` seqs) | `aureole_ape_admin` | **NONE** | `SELECT,USAGE` | **NONE** | **NONE** |

---

## 4. Function ACL Matrix (`pg_proc` + `aclexplode`, `9` Rows, Zero `PUBLIC`)

| Schema | Function | Owner | `SECURITY DEFINER` | `proacl_is_null` | Authorised Grantee(s) & Privilege | `PUBLIC` |
|---|---|---|---|---|---|---|
| `ape_service` | `fn_set_updated_at` | `aureole_ape_admin` | `f` | `f` | `aureole_ape_admin` (`EXECUTE` only) | **NONE (`0`)** |
| `staging` | `fn_enforce_batch_lifecycle` | `ape_ddl_owner` | `f` | `f` | `ape_ddl_owner`, `ape_etl_writer` (`EXECUTE`) | **NONE (`0`)** |
| `staging` | `fn_enforce_quarantine_guards` | `ape_ddl_owner` | `f` | `f` | `ape_ddl_owner`, `ape_etl_writer` (`EXECUTE`) | **NONE (`0`)** |
| `staging` | `fn_prevent_audit_delete` | `ape_ddl_owner` | `f` | `f` | `ape_ddl_owner`, `ape_etl_writer` (`EXECUTE`) | **NONE (`0`)** |
| `staging` | `fn_set_updated_at` | `ape_ddl_owner` | `f` | `f` | `ape_ddl_owner`, `ape_etl_writer` (`EXECUTE`) | **NONE (`0`)** |

- Confirmed `pg_proc` total = `9` `aclexplode` rows across `5` functions (`1` in `ape_service`, `4` in `staging`).
- Confirmed via `PG-R04_TRIG` and `P4_08_CROSS_TX_ETL_TRIGGERS`: revoking `PUBLIC EXECUTE` on `ape_service.fn_set_updated_at()` preserves `BEFORE UPDATE` trigger functionality for `ape_etl_writer` across all `4` mutable `ape_service` tables while denying direct execution to `PUBLIC` and all non-owner roles (`PG-R03`, `PG-R07e`, `PG-R07f`).

---

## 5. Default Privileges Audit (`pg_default_acl`, `1` Row)

```text
+---------------+-------------+-----------------+---------------+-------------------------------+
|  defaclrole   | schema_name | defaclnamespace | defaclobjtype |           defaclacl           |
+---------------+-------------+-----------------+---------------+-------------------------------+
| ape_ddl_owner | <GLOBAL>    |               0 | f             | ape_ddl_owner=X/ape_ddl_owner |
+---------------+-------------+-----------------+---------------+-------------------------------+
(1 row)
```

- Verified role-global `ALTER DEFAULT PRIVILEGES FOR ROLE ape_ddl_owner REVOKE ALL ON FUNCTIONS FROM PUBLIC;` is registered at `defaclnamespace = 0`.
- Verified `0` `PUBLIC` grants exist on new functions or new tables created by `ape_ddl_owner` in `staging` (`PG-R07 PASS: pg_default_acl protected newly created staging objects from PUBLIC`).

---

## 6. Explicit Phase 5 Security Findings (`7 / 7 PASS`)

1. **No unintended `PUBLIC` privileges:** `PASS` (`pub_ns_cnt=0`, `pub_rel_cnt=0`, `pub_fn_cnt=0`, `pub_defacl_cnt=0`, `PG-R07_EXIST PASS`).
2. **No unexpected role memberships:** `PASS` (`ape_membership_cnt=0`, cross-role `SET LOCAL ROLE` raises `42501`).
3. **No unauthorized schema or table access:** `PASS` (`bi_staging_acl_cnt=0`; `PG-R05 PASS` `42501` across `7` denied `ape_service` tables and all write/DDL paths).
4. **No privilege escalation:** `PASS` (`grant_option_cnt=0`, `secdef_cnt=0`, all `3` roles `NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS`).
5. **No function execution permission leakage:** `PASS` (`ape_service.fn_set_updated_at()` owner-only; `staging.*` functions limited to `ape_ddl_owner` + `ape_etl_writer`; `PG-R07` confirms newly created functions do not leak `PUBLIC`).
6. **No unauthorized access to staging objects:** `PASS` (`ape_bi_reader` has `0` schema/table/seq/fn grants on `staging`; `ape_etl_writer` has `SELECT,INSERT,UPDATE` only — `DELETE` blocked by both ACL `42501` and `trg_90_*` triggers).
7. **Ownership & default privileges match approved design:** `PASS` (`ape_service` owned by `aureole_ape_admin`; `staging` owned by `ape_ddl_owner`; `Database_Schema.sql` `v2.0` unchanged).
