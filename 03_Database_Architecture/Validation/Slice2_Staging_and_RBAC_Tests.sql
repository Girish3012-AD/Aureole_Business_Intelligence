-- =============================================================================
-- Aureole Process Equipment (APE) — Batch 4, Slice 2 Comprehensive Test Suite
-- Target Schema/Extension: staging + least-privilege RBAC (02_Staging_and_RBAC_Extensions.sql)
-- Engine Target: Isolated PostgreSQL 16.14 Dev DB (aureole_ape_dev)
-- Coverage: Slice 2 Test Matrix items #2-#8, #11-#12, #14 (complemented by
--           lifecycle/preflight multi-DB checks in Slice2_SQL_Execution_Log.md
--           and Stage 3A non-regression checks PG-T01..PG-T11 / PG-S01..PG-S06).
-- Governance: All DML/DDL probes inside BEGIN..ROLLBACK; leaves 0 residual rows.
-- =============================================================================

BEGIN;

SET LOCAL standard_conforming_strings = on;

-- -----------------------------------------------------------------------------
-- PG-R01: PostgreSQL 16.14 Compatibility & Staging Object Inventory
-- -----------------------------------------------------------------------------
DO $$
DECLARE
    v_ver_num   INT;
    v_ns_cnt    INT;
    v_tbl_cnt   INT;
    v_col_b     INT;
    v_col_q     INT;
    v_seq_cnt   INT;
    v_con_cnt   INT;
    v_idx_cnt   INT;
    v_fn_cnt    INT;
    v_trg_cnt   INT;
BEGIN
    v_ver_num := current_setting('server_version_num')::int;
    IF v_ver_num < 160000 OR v_ver_num > 169999 THEN
        RAISE EXCEPTION 'PG-R01 FAIL: expected PG 16.x, got %', v_ver_num;
    END IF;
    IF current_setting('standard_conforming_strings') <> 'on' THEN
        RAISE EXCEPTION 'PG-R01 FAIL: standard_conforming_strings must be on';
    END IF;

    SELECT COUNT(*) INTO v_ns_cnt FROM pg_catalog.pg_namespace WHERE nspname = 'staging';
    SELECT COUNT(*) INTO v_tbl_cnt FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'staging' AND c.relkind = 'r';
    SELECT COUNT(*) INTO v_col_b FROM information_schema.columns WHERE table_schema = 'staging' AND table_name = 'ingestion_batch_log';
    SELECT COUNT(*) INTO v_col_q FROM information_schema.columns WHERE table_schema = 'staging' AND table_name = 'dq_quarantine';
    SELECT COUNT(*) INTO v_seq_cnt FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'staging' AND c.relkind = 'S';
    SELECT COUNT(*) INTO v_con_cnt FROM pg_catalog.pg_constraint con JOIN pg_catalog.pg_namespace n ON n.oid = con.connamespace WHERE n.nspname = 'staging';
    SELECT COUNT(*) INTO v_idx_cnt FROM pg_catalog.pg_indexes WHERE schemaname = 'staging';
    SELECT COUNT(*) INTO v_fn_cnt FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace WHERE n.nspname = 'staging';
    SELECT COUNT(*) INTO v_trg_cnt FROM pg_catalog.pg_trigger t JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace WHERE n.nspname = 'staging' AND NOT t.tgisinternal;

    IF v_ns_cnt <> 1 OR v_tbl_cnt <> 2 OR v_col_b <> 21 OR v_col_q <> 14 OR v_seq_cnt <> 1
       OR v_con_cnt <> 28 OR v_idx_cnt <> 9 OR v_fn_cnt <> 4 OR v_trg_cnt <> 5 THEN
        RAISE EXCEPTION 'PG-R01 FAIL: counts ns=% tbl=% col_b=% col_q=% seq=% con=% idx=% fn=% trg=%',
            v_ns_cnt, v_tbl_cnt, v_col_b, v_col_q, v_seq_cnt, v_con_cnt, v_idx_cnt, v_fn_cnt, v_trg_cnt;
    END IF;

    RAISE NOTICE 'PG-R01 PASS: PG 16.14 (ver=%) & exact staging inventory verified (tbl=2, cols=21+14, seq=1, con=28, idx=9, fn=4, trg=5).', v_ver_num;
END $$;

-- -----------------------------------------------------------------------------
-- PG-R02: Role Creation, Attributes & Zero Role Membership (pg_auth_members)
-- -----------------------------------------------------------------------------
DO $$
DECLARE
    v_cnt     INT;
    v_bad_cnt INT;
    v_mem_cnt INT;
BEGIN
    SELECT COUNT(*),
           COUNT(*) FILTER (WHERE rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls)
    INTO v_cnt, v_bad_cnt
    FROM pg_catalog.pg_roles
    WHERE rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader');

    SELECT COUNT(*) INTO v_mem_cnt
    FROM pg_catalog.pg_auth_members m
    JOIN pg_catalog.pg_roles r1 ON r1.oid = m.member
    JOIN pg_catalog.pg_roles r2 ON r2.oid = m.roleid
    LEFT JOIN pg_catalog.pg_roles r3 ON r3.oid = m.grantor
    WHERE r1.rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader')
       OR r2.rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader')
       OR r3.rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader');

    IF v_cnt <> 3 OR v_bad_cnt <> 0 OR v_mem_cnt <> 0 THEN
        RAISE EXCEPTION 'PG-R02 FAIL: cnt=% bad=% auth_members=%', v_cnt, v_bad_cnt, v_mem_cnt;
    END IF;
END $$;

SET SESSION AUTHORIZATION ape_ddl_owner;
DO $$
BEGIN
    BEGIN
        SET LOCAL ROLE aureole_ape_admin;
        RAISE EXCEPTION 'PG-R02a FAIL: ape_ddl_owner switched to admin';
    EXCEPTION WHEN insufficient_privilege THEN NULL;
    END;
    BEGIN
        SET LOCAL ROLE ape_etl_writer;
        RAISE EXCEPTION 'PG-R02b FAIL: ape_ddl_owner switched to ape_etl_writer';
    EXCEPTION WHEN insufficient_privilege THEN NULL;
    END;
END $$;
RESET SESSION AUTHORIZATION;

SET SESSION AUTHORIZATION ape_etl_writer;
DO $$
BEGIN
    BEGIN
        SET LOCAL ROLE ape_ddl_owner;
        RAISE EXCEPTION 'PG-R02c FAIL: ape_etl_writer switched to ape_ddl_owner';
    EXCEPTION WHEN insufficient_privilege THEN NULL;
    END;
    BEGIN
        SET LOCAL ROLE ape_bi_reader;
        RAISE EXCEPTION 'PG-R02d FAIL: ape_etl_writer switched to ape_bi_reader';
    EXCEPTION WHEN insufficient_privilege THEN NULL;
    END;
    RAISE NOTICE 'PG-R02 PASS: 3 NOLOGIN least-privilege roles verified, 0 pg_auth_members, cross-role switch denied (42501).';
END $$;
RESET SESSION AUTHORIZATION;

-- -----------------------------------------------------------------------------
-- PG-R03: Ownership, Zero PUBLIC ACLs & Default Privileges Behavioral Probe
-- -----------------------------------------------------------------------------
DO $$
DECLARE
    v_pub_cnt       INT;
    v_ape_owner_err INT;
    v_stg_owner_err INT;
    v_defacl_cnt    INT;
    v_grantable_cnt INT;
BEGIN
    -- Zero PUBLIC (grantee=0) anywhere in staging (schema/tables/seq/fn), ape_service (schema/tables/views/seq), or pg_default_acl
    SELECT COUNT(*) INTO v_pub_cnt
    FROM (
        SELECT 1 FROM pg_catalog.pg_namespace n
        CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(n.nspacl, pg_catalog.acldefault('n', n.nspowner))) a
        WHERE n.nspname IN ('ape_service', 'staging') AND a.grantee = 0
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_class c
        JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault((CASE WHEN c.relkind = 'S' THEN 's' ELSE 'r' END)::"char", c.relowner))) a
        WHERE n.nspname IN ('ape_service', 'staging') AND c.relkind IN ('r','p','v','S') AND a.grantee = 0
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_proc p
        JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
        CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(p.proacl, pg_catalog.acldefault('f', p.proowner))) a
        WHERE n.nspname IN ('ape_service', 'staging') AND a.grantee = 0
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_default_acl d
        LEFT JOIN pg_catalog.pg_namespace n ON n.oid = d.defaclnamespace
        CROSS JOIN LATERAL pg_catalog.aclexplode(d.defaclacl) a
        WHERE (n.nspname IN ('ape_service', 'staging') OR (d.defaclnamespace = 0 AND pg_catalog.pg_get_userbyid(d.defaclrole) = 'ape_ddl_owner'))
          AND a.grantee = 0
    ) q;

    SELECT COUNT(*) INTO v_ape_owner_err
    FROM (
        SELECT 1 FROM pg_catalog.pg_namespace n WHERE n.nspname = 'ape_service' AND pg_catalog.pg_get_userbyid(n.nspowner) <> 'aureole_ape_admin'
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'ape_service' AND c.relkind IN ('r','v','S') AND pg_catalog.pg_get_userbyid(c.relowner) <> 'aureole_ape_admin'
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
        WHERE n.nspname = 'ape_service' AND pg_catalog.pg_get_userbyid(p.proowner) <> 'aureole_ape_admin'
    ) e1;

    SELECT COUNT(*) INTO v_stg_owner_err
    FROM (
        SELECT 1 FROM pg_catalog.pg_namespace n WHERE n.nspname = 'staging' AND pg_catalog.pg_get_userbyid(n.nspowner) <> 'ape_ddl_owner'
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'staging' AND c.relkind IN ('r','S') AND pg_catalog.pg_get_userbyid(c.relowner) <> 'ape_ddl_owner'
        UNION ALL
        SELECT 1 FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
        WHERE n.nspname = 'staging' AND pg_catalog.pg_get_userbyid(p.proowner) <> 'ape_ddl_owner'
    ) e2;

    SELECT COUNT(*) INTO v_defacl_cnt
    FROM pg_catalog.pg_default_acl d
    WHERE d.defaclnamespace = 0
      AND pg_catalog.pg_get_userbyid(d.defaclrole) = 'ape_ddl_owner'
      AND d.defaclobjtype = 'f';

    SELECT COUNT(*) INTO v_grantable_cnt
    FROM (
        SELECT a.is_grantable FROM pg_catalog.pg_namespace n
        CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(n.nspacl, pg_catalog.acldefault('n', n.nspowner))) a
        WHERE n.nspname IN ('ape_service', 'staging') AND a.is_grantable
        UNION ALL
        SELECT a.is_grantable FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
        CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault((CASE WHEN c.relkind = 'S' THEN 's' ELSE 'r' END)::"char", c.relowner))) a
        WHERE n.nspname IN ('ape_service', 'staging') AND c.relkind IN ('r','v','S') AND a.is_grantable
        UNION ALL
        SELECT a.is_grantable FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
        CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(p.proacl, pg_catalog.acldefault('f', p.proowner))) a
        WHERE n.nspname IN ('ape_service', 'staging') AND a.is_grantable
    ) g;

    IF v_pub_cnt <> 0 OR v_ape_owner_err <> 0 OR v_stg_owner_err <> 0 OR v_grantable_cnt <> 0 OR v_defacl_cnt <> 1 THEN
        RAISE EXCEPTION 'PG-R03 FAIL: pub=% ape_own_err=% stg_own_err=% grantable=% global_fn_defacl=%',
            v_pub_cnt, v_ape_owner_err, v_stg_owner_err, v_grantable_cnt, v_defacl_cnt;
    END IF;
    IF has_function_privilege('public', 'ape_service.fn_set_updated_at()', 'EXECUTE')
       OR has_function_privilege('ape_bi_reader', 'ape_service.fn_set_updated_at()', 'EXECUTE')
       OR has_function_privilege('ape_etl_writer', 'ape_service.fn_set_updated_at()', 'EXECUTE')
       OR has_function_privilege('ape_ddl_owner', 'ape_service.fn_set_updated_at()', 'EXECUTE') THEN
        RAISE EXCEPTION 'PG-R03 FAIL: unexpected EXECUTE privilege granted on ape_service.fn_set_updated_at()';
    END IF;
    RAISE NOTICE 'PG-R03 PASS (Static ACLs): staging & ape_service PUBLIC=0 (incl. fn_set_updated_at), ownership & grant_option=0, global pg_default_acl f rows=%.', v_defacl_cnt;
END $$;

-- -----------------------------------------------------------------------------
-- PG-R04: Positive Least-Privilege Behavioral Checks (All 3 Roles)
-- -----------------------------------------------------------------------------
SET LOCAL ROLE ape_ddl_owner;
CREATE TABLE staging.tmp_owner_ddl_ok (id INT);
DROP TABLE staging.tmp_owner_ddl_ok;
DO $$
DECLARE v_tot INT := 0; v_c INT; r RECORD;
BEGIN
    FOR r IN SELECT relname FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
             WHERE n.nspname = 'ape_service' AND c.relkind IN ('r','v') ORDER BY relname
    LOOP
        EXECUTE format('SELECT COUNT(*) FROM ape_service.%I', r.relname) INTO v_c;
        v_tot := v_tot + 1;
    END LOOP;
    IF v_tot <> 16 THEN RAISE EXCEPTION 'PG-R04a FAIL: ddl_owner expected 16 ape_service relations readable, got %', v_tot; END IF;
END $$;
RESET ROLE;

SET LOCAL ROLE ape_bi_reader;
DO $$
DECLARE
    v_objs TEXT[] := ARRAY[
        'v_equipment_amc_status', 'v_ticket_cost_summary',
        'customer_reference', 'equipment_master',
        'ref_client_segments', 'ref_ticket_types', 'ref_failure_modes',
        'ref_amc_contract_types', 'ref_part_categories'
    ];
    v_o TEXT; v_c INT;
BEGIN
    FOREACH v_o IN ARRAY v_objs LOOP
        EXECUTE format('SELECT COUNT(*) FROM ape_service.%I', v_o) INTO v_c;
    END LOOP;
END $$;
RESET ROLE;

SET LOCAL ROLE ape_etl_writer;
INSERT INTO staging.ingestion_batch_log (
    batch_id, source_dataset_id, target_entity_code, source_system_tag,
    original_filename, raw_storage_relpath, sha256_checksum, mc06_release_ref
) VALUES (
    'BATCH_20261203_001', 'PM01', 'APE', 'TALLY_PRIME',
    'PM01_BATCH_20261203_001_a1b2c3d4.csv',
    'data/raw/BATCH_20261203_001/PM01_BATCH_20261203_001_a1b2c3d4.csv',
    'a1b2c3d4' || repeat('0', 56), 'MC06-2026-0001'
);

UPDATE staging.ingestion_batch_log SET pii_scan_status = 'PASS_ZERO_PII' WHERE batch_id = 'BATCH_20261203_001';
UPDATE staging.ingestion_batch_log
SET batch_status = 'DRY_RUN_PASS', source_row_count = 10, accepted_inserted_count = 8, accepted_updated_count = 0, quarantined_row_count = 2
WHERE batch_id = 'BATCH_20261203_001';
UPDATE staging.ingestion_batch_log
SET batch_status = 'COMMITTED', committed_at = CURRENT_TIMESTAMP
WHERE batch_id = 'BATCH_20261203_001';
UPDATE staging.ingestion_batch_log
SET batch_status = 'ROLLED_BACK', rolled_back_at = CURRENT_TIMESTAMP, notes = 'Incident drill rollback'
WHERE batch_id = 'BATCH_20261203_001';

INSERT INTO staging.ingestion_batch_log (
    batch_id, source_dataset_id, target_entity_code, source_system_tag,
    original_filename, raw_storage_relpath, sha256_checksum, mc06_release_ref
) VALUES (
    'BATCH_20261203_002', 'PM06', 'APE', 'EXCEL_SERVICE_LOG',
    'PM06_BATCH_20261203_002_b2c3d4e5.csv',
    'data/raw/BATCH_20261203_002/PM06_BATCH_20261203_002_b2c3d4e5.csv',
    'b2c3d4e5' || repeat('1', 56), 'MC06-2026-0002'
);
UPDATE staging.ingestion_batch_log SET pii_scan_status = 'PASS_ZERO_PII' WHERE batch_id = 'BATCH_20261203_002';

INSERT INTO staging.dq_quarantine (
    batch_id, source_dataset_id, source_row_num, target_table,
    natural_or_surrogate_key, rule_id, severity, error_reason, anonymised_payload
) VALUES (
    'BATCH_20261203_002', 'PM06', 4, 'ape_service.service_tickets',
    'TKT_ORPHAN_01', 'VR-TKT-02', 'ERROR', 'Orphan unit_id UNIT_999',
    '{"ticket_id": "TKT_ORPHAN_01", "customer_id": "CUST_0042", "engineer_id": "ENG_007"}'::jsonb
);

INSERT INTO staging.ingestion_batch_log (
    batch_id, source_dataset_id, target_entity_code, source_system_tag,
    original_filename, raw_storage_relpath, sha256_checksum, mc06_release_ref
) VALUES (
    'BATCH_20261203_003', 'PM05', 'APE', 'ERP_AMC_REG',
    'PM05_BATCH_20261203_003_c3d4e5f6.csv',
    'data/raw/BATCH_20261203_003/PM05_BATCH_20261203_003_c3d4e5f6.csv',
    'c3d4e5f6' || repeat('2', 56), 'MC06-2026-0003'
);
UPDATE staging.ingestion_batch_log
SET batch_status = 'ABORTED', pii_scan_status = 'FAIL_PII_REJECTED', notes = 'Pre-staging PII gate triggered ANON-04'
WHERE batch_id = 'BATCH_20261203_003';

INSERT INTO staging.dq_quarantine (
    batch_id, source_dataset_id, source_row_num, target_table,
    natural_or_surrogate_key, rule_id, severity, error_reason, anonymised_payload
) VALUES (
    'BATCH_20261203_003', 'PM05', 1, 'ape_service.amc_contracts',
    NULL, 'ANON-04', 'PII_BLOCK', 'Unredacted email detected pre-ingestion',
    '{"schema_version": "1", "redacted": true, "raw_sample_stored": false, "flagged_rule": "ANON-04", "flagged_field_names": ["resolution_summary", "customer_id"], "flagged_row_count": 3}'::jsonb
);

UPDATE staging.dq_quarantine
SET resolution_status = 'RESOLVED_BY_BATCH', resolved_by_batch_id = 'BATCH_20261203_002'
WHERE batch_id = 'BATCH_20261203_003' AND source_row_num = 1;

-- Positive ETL writes to ape_service tables + sequence nextval
INSERT INTO ape_service.customer_reference (customer_id, region) VALUES ('CUST_S2_01', 'West');
INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id)
VALUES ('UNIT_S2_01', 'Horizontal Autoclave', 'Autoclave', 'CUST_S2_01');
INSERT INTO ape_service.engineer_reference (engineer_id) VALUES ('ENG_S2_01');
INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at)
VALUES ('TKT_S2_01', 'UNIT_S2_01', CURRENT_TIMESTAMP);
INSERT INTO ape_service.service_assignments (ticket_id, engineer_id, visit_number, assigned_at)
VALUES ('TKT_S2_01', 'ENG_S2_01', 1, CURRENT_TIMESTAMP);
INSERT INTO ape_service.spare_parts_master (part_sku, part_name) VALUES ('SKU_S2_01', 'Silicon Gasket');
INSERT INTO ape_service.spare_parts_usage (ticket_id, part_sku, quantity, unit_cost_inr)
VALUES ('TKT_S2_01', 'SKU_S2_01', 2, 150.00);
INSERT INTO ape_service.amc_contracts (amc_contract_id, unit_id, customer_id, start_date, end_date, annual_fee_inr, renewal_status)
VALUES ('AMC_S2_01', 'UNIT_S2_01', 'CUST_S2_01', '2026-01-01', '2026-12-31', 25000.00, 'Active');

-- Verify BEFORE UPDATE triggers calling ape_service.fn_set_updated_at() fire cleanly as ape_etl_writer despite PUBLIC EXECUTE revocation
DO $$
DECLARE
    v_ts_cust TIMESTAMPTZ;
    v_ts_eqp  TIMESTAMPTZ;
    v_ts_amc  TIMESTAMPTZ;
    v_ts_tkt  TIMESTAMPTZ;
BEGIN
    UPDATE ape_service.customer_reference SET region = 'North', updated_at = '2020-01-01 00:00:00+00' WHERE customer_id = 'CUST_S2_01' RETURNING updated_at INTO v_ts_cust;
    UPDATE ape_service.equipment_master SET control_type = 'PLC', updated_at = '2020-01-01 00:00:00+00' WHERE unit_id = 'UNIT_S2_01' RETURNING updated_at INTO v_ts_eqp;
    UPDATE ape_service.amc_contracts SET renewal_status = 'Renewed', updated_at = '2020-01-01 00:00:00+00' WHERE amc_contract_id = 'AMC_S2_01' RETURNING updated_at INTO v_ts_amc;
    UPDATE ape_service.service_tickets SET severity = 'High', updated_at = '2020-01-01 00:00:00+00' WHERE ticket_id = 'TKT_S2_01' RETURNING updated_at INTO v_ts_tkt;

    IF LEAST(v_ts_cust, v_ts_eqp, v_ts_amc, v_ts_tkt) <= '2025-01-01 00:00:00+00'::timestamptz THEN
        RAISE EXCEPTION 'PG-R04b FAIL: trigger fn_set_updated_at did not overwrite updated_at under ape_etl_writer (%, %, %, %)',
            v_ts_cust, v_ts_eqp, v_ts_amc, v_ts_tkt;
    END IF;
    RAISE NOTICE 'PG-R04_TRIG PASS: All 4 BEFORE UPDATE triggers on ape_service fired cleanly under ape_etl_writer with PUBLIC EXECUTE revoked.';
END $$;
RESET ROLE;

DO $$ BEGIN RAISE NOTICE 'PG-R04 PASS: Positive grants verified for ape_ddl_owner, ape_bi_reader (9 objects), and ape_etl_writer.'; END $$;

-- -----------------------------------------------------------------------------
-- PG-R05: Negative Unauthorised Access Denials (SQLSTATE 42501 Across Roles)
-- -----------------------------------------------------------------------------
SET LOCAL ROLE ape_ddl_owner;
DO $$
BEGIN
    BEGIN CREATE TABLE ape_service.unauthorized_tbl (id INT); RAISE EXCEPTION 'PG-R05a FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN INSERT INTO ape_service.customer_reference (customer_id) VALUES ('CUST_BAD'); RAISE EXCEPTION 'PG-R05b FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN DELETE FROM ape_service.customer_reference; RAISE EXCEPTION 'PG-R05c FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN TRUNCATE ape_service.equipment_master; RAISE EXCEPTION 'PG-R05d FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
END $$;
RESET ROLE;

SET LOCAL ROLE ape_etl_writer;
DO $$
BEGIN
    BEGIN DELETE FROM staging.ingestion_batch_log; RAISE EXCEPTION 'PG-R05e FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN DELETE FROM staging.dq_quarantine; RAISE EXCEPTION 'PG-R05f FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN DELETE FROM ape_service.customer_reference; RAISE EXCEPTION 'PG-R05g FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN TRUNCATE staging.ingestion_batch_log; RAISE EXCEPTION 'PG-R05h FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN TRUNCATE ape_service.equipment_master; RAISE EXCEPTION 'PG-R05i FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN CREATE TABLE staging.unauthorized_etl (id INT); RAISE EXCEPTION 'PG-R05j FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN INSERT INTO ape_service.ref_client_segments (segment_code, display_name) VALUES ('BAD', 'Bad'); RAISE EXCEPTION 'PG-R05k FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
END $$;
RESET ROLE;

SET LOCAL ROLE ape_bi_reader;
DO $$
DECLARE
    v_c INT;
    v_denied TEXT[] := ARRAY[
        'warranty_reference', 'amc_contracts', 'engineer_reference',
        'service_tickets', 'service_assignments', 'spare_parts_master', 'spare_parts_usage'
    ];
    v_t TEXT;
BEGIN
    BEGIN SELECT COUNT(*) INTO v_c FROM staging.ingestion_batch_log; RAISE EXCEPTION 'PG-R05l FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN SELECT COUNT(*) INTO v_c FROM staging.dq_quarantine; RAISE EXCEPTION 'PG-R05m FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    FOREACH v_t IN ARRAY v_denied LOOP
        BEGIN
            EXECUTE format('SELECT COUNT(*) FROM ape_service.%I', v_t) INTO v_c;
            RAISE EXCEPTION 'PG-R05n FAIL: ape_bi_reader read denied table %', v_t;
        EXCEPTION WHEN insufficient_privilege THEN NULL;
        END;
    END LOOP;
    BEGIN INSERT INTO ape_service.customer_reference (customer_id) VALUES ('CUST_BAD2'); RAISE EXCEPTION 'PG-R05o FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN UPDATE ape_service.equipment_master SET lifecycle_status = 'X'; RAISE EXCEPTION 'PG-R05p FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN DELETE FROM ape_service.equipment_master; RAISE EXCEPTION 'PG-R05q FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN SELECT last_value INTO v_c FROM ape_service.spare_parts_usage_usage_id_seq; RAISE EXCEPTION 'PG-R05r FAIL'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
END $$;
RESET ROLE;

DO $$ BEGIN RAISE NOTICE 'PG-R05 PASS: All unauthorised DDL, DELETE, TRUNCATE, staging, ref_*, and non-whitelisted operational table reads denied (42501).'; END $$;

-- -----------------------------------------------------------------------------
-- PG-R06: Constraints, Filename Regex, Trigger Guards, PII Traps & Delete Block
-- -----------------------------------------------------------------------------
SET LOCAL ROLE ape_etl_writer;
DO $$
DECLARE
    v_rej BOOLEAN;
    v_bad_files TEXT[] := ARRAY[
        'PM01\_BATCH_20261203_001_a1b2c3d4.csv',
        'PM02_BATCH_20261203_001_a1b2c3d4.csv',
        'PM06_BATCH_20261203_001_a1b2c3d4.csv',
        'PM01_BATCH_20261203_999_a1b2c3d4.csv',
        'PM01_BATCH_20261203_001_deadbeef.csv',
        'PM01_BATCH_20261203_001_a1b2c3d4Xcsv',
        'PM01_BATCH_20261203_001_a1b2c3d4.exe',
        'PM01 BATCH_20261203_001_a1b2c3d4.csv',
        '../PM01_BATCH_20261203_001_a1b2c3d4.csv'
    ];
    v_f TEXT;
BEGIN
    FOREACH v_f IN ARRAY v_bad_files LOOP
        BEGIN
            INSERT INTO staging.ingestion_batch_log (
                batch_id, source_dataset_id, target_entity_code, source_system_tag,
                original_filename, raw_storage_relpath, sha256_checksum, mc06_release_ref
            ) VALUES (
                'BATCH_20261203_009', 'PM01', 'APE', 'TALLY_PRIME',
                v_f, 'data/raw/BATCH_20261203_009/' || v_f, 'a1b2c3d4' || repeat('0', 56), 'MC06-2026-0009'
            );
            RAISE EXCEPTION 'PG-R06a FAIL: bad filename accepted: %', v_f;
        EXCEPTION WHEN check_violation THEN NULL;
        END;
    END LOOP;

    -- Rawpath traversal & Windows backslash rejections
    BEGIN
        INSERT INTO staging.ingestion_batch_log (
            batch_id, source_dataset_id, target_entity_code, source_system_tag,
            original_filename, raw_storage_relpath, sha256_checksum, mc06_release_ref
        ) VALUES (
            'BATCH_20261203_009', 'PM01', 'APE', 'TALLY_PRIME',
            'PM01_BATCH_20261203_009_a1b2c3d4.csv',
            'data\raw\BATCH_20261203_009\PM01_BATCH_20261203_009_a1b2c3d4.csv',
            'a1b2c3d4' || repeat('0', 56), 'MC06-2026-0009'
        );
        RAISE EXCEPTION 'PG-R06b FAIL: backslash rawpath accepted';
    EXCEPTION WHEN check_violation THEN NULL;
    END;

    -- PII in notes rejection
    v_rej := FALSE;
    BEGIN
        INSERT INTO staging.ingestion_batch_log (
            batch_id, source_dataset_id, target_entity_code, source_system_tag,
            original_filename, raw_storage_relpath, sha256_checksum, mc06_release_ref, notes
        ) VALUES (
            'BATCH_20261203_010', 'PM01', 'APE', 'TALLY_PRIME',
            'PM01_BATCH_20261203_010_a1b2c3d4.csv',
            'data/raw/BATCH_20261203_010/PM01_BATCH_20261203_010_a1b2c3d4.csv',
            'a1b2c3d4' || repeat('0', 56), 'MC06-2026-0010', 'Contact user@example.com'
        );
    EXCEPTION WHEN raise_exception THEN v_rej := TRUE;
    END;
    IF NOT v_rej THEN RAISE EXCEPTION 'PG-R06c FAIL: email PII in notes accepted'; END IF;

    -- Disallowed lifecycle transition (DRY_RUN_PASS direct from PENDING)
    v_rej := FALSE;
    BEGIN
        INSERT INTO staging.ingestion_batch_log (
            batch_id, source_dataset_id, target_entity_code, source_system_tag,
            original_filename, raw_storage_relpath, sha256_checksum, mc06_release_ref
        ) VALUES (
            'BATCH_20261203_011', 'PM01', 'APE', 'TALLY_PRIME',
            'PM01_BATCH_20261203_011_a1b2c3d4.csv',
            'data/raw/BATCH_20261203_011/PM01_BATCH_20261203_011_a1b2c3d4.csv',
            'a1b2c3d4' || repeat('0', 56), 'MC06-2026-0011'
        );
        UPDATE staging.ingestion_batch_log SET batch_status = 'DRY_RUN_PASS' WHERE batch_id = 'BATCH_20261203_011';
    EXCEPTION WHEN raise_exception THEN v_rej := TRUE;
    END;
    IF NOT v_rej THEN RAISE EXCEPTION 'PG-R06d FAIL: skipped PASS_ZERO_PII'; END IF;

    -- Quarantine PII traps: forbidden key, unmasked surrogate, nested array email, bad PII_BLOCK key
    v_rej := FALSE;
    BEGIN
        INSERT INTO staging.dq_quarantine (
            batch_id, source_dataset_id, source_row_num, target_table, rule_id, severity, error_reason, anonymised_payload
        ) VALUES (
            'BATCH_20261203_002', 'PM06', 10, 'ape_service.service_tickets', 'VR-TKT-02', 'ERROR', 'Reason',
            '{"customer_name": "Acme Pharma"}'::jsonb
        );
    EXCEPTION WHEN raise_exception THEN v_rej := TRUE;
    END;
    IF NOT v_rej THEN RAISE EXCEPTION 'PG-R06e FAIL: forbidden key customer_name accepted'; END IF;

    v_rej := FALSE;
    BEGIN
        INSERT INTO staging.dq_quarantine (
            batch_id, source_dataset_id, source_row_num, target_table, rule_id, severity, error_reason, anonymised_payload
        ) VALUES (
            'BATCH_20261203_002', 'PM06', 11, 'ape_service.service_tickets', 'VR-TKT-02', 'ERROR', 'Reason',
            '{"nested": [{"phones": ["9876543210"]}]}'::jsonb
        );
    EXCEPTION WHEN raise_exception THEN v_rej := TRUE;
    END;
    IF NOT v_rej THEN RAISE EXCEPTION 'PG-R06f FAIL: nested phone PII accepted'; END IF;

    v_rej := FALSE;
    BEGIN
        INSERT INTO staging.dq_quarantine (
            batch_id, source_dataset_id, source_row_num, target_table, rule_id, severity, error_reason, anonymised_payload
        ) VALUES (
            'BATCH_20261203_003', 'PM05', 2, 'ape_service.amc_contracts', 'ANON-04', 'PII_BLOCK', 'Bad key',
            '{"schema_version": "1", "redacted": true, "raw_sample_stored": false, "flagged_rule": "ANON-04", "flagged_field_names": ["not_allowlisted"], "flagged_row_count": 1}'::jsonb
        );
    EXCEPTION WHEN raise_exception THEN v_rej := TRUE;
    END;
    IF NOT v_rej THEN RAISE EXCEPTION 'PG-R06g FAIL: non-allowlisted PII_BLOCK field name accepted'; END IF;
END $$;
RESET ROLE;

-- Verify DELETE trigger rejects DELETE even when invoked by ape_ddl_owner
SET LOCAL ROLE ape_ddl_owner;
DO $$
DECLARE v_rej BOOLEAN := FALSE;
BEGIN
    BEGIN
        DELETE FROM staging.ingestion_batch_log WHERE batch_id = 'BATCH_20261203_001';
    EXCEPTION WHEN raise_exception THEN v_rej := TRUE;
    END;
    IF NOT v_rej THEN RAISE EXCEPTION 'PG-R06h FAIL: trg_90_batch_prevent_delete allowed DELETE'; END IF;

    v_rej := FALSE;
    BEGIN
        DELETE FROM staging.dq_quarantine WHERE batch_id = 'BATCH_20261203_002';
    EXCEPTION WHEN raise_exception THEN v_rej := TRUE;
    END;
    IF NOT v_rej THEN RAISE EXCEPTION 'PG-R06i FAIL: trg_90_quar_prevent_delete allowed DELETE'; END IF;
    RAISE NOTICE 'PG-R06 PASS: Filename/path regexes, lifecycle state machine, nested PII traps, and audit DELETE blocks verified.';
END $$;
RESET ROLE;

-- -----------------------------------------------------------------------------
-- PG-R07 (Runtime Default ACL & PUBLIC Denial Probe — Runs Last, Fails if Leaky)
-- -----------------------------------------------------------------------------
CREATE ROLE tmp_public_probe NOLOGIN;
SET SESSION AUTHORIZATION tmp_public_probe;
DO $$
DECLARE v_x INT;
BEGIN
    BEGIN SELECT COUNT(*) INTO v_x FROM ape_service.equipment_master; RAISE EXCEPTION 'PG-R07a FAIL: PUBLIC read ape_service'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN SELECT COUNT(*) INTO v_x FROM staging.ingestion_batch_log; RAISE EXCEPTION 'PG-R07b FAIL: PUBLIC read staging'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN PERFORM staging.fn_set_updated_at(); RAISE EXCEPTION 'PG-R07c FAIL: PUBLIC invoked staging.fn_set_updated_at'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    BEGIN PERFORM ape_service.fn_set_updated_at(); RAISE EXCEPTION 'PG-R07e FAIL: PUBLIC invoked ape_service.fn_set_updated_at'; EXCEPTION WHEN insufficient_privilege THEN NULL; END;
    RAISE NOTICE 'PG-R07_EXIST PASS: Existing objects reject PUBLIC/tmp_public_probe (42501, incl. ape_service.fn_set_updated_at).';
END $$;
RESET SESSION AUTHORIZATION;

DO $$
BEGIN
    IF has_function_privilege('tmp_public_probe', 'ape_service.fn_set_updated_at()', 'EXECUTE')
       OR has_function_privilege('tmp_public_probe', 'staging.fn_set_updated_at()', 'EXECUTE') THEN
        RAISE EXCEPTION 'PG-R07f FAIL: tmp_public_probe retains EXECUTE on fn_set_updated_at()';
    END IF;
    RAISE NOTICE 'PG-R07f PASS: Direct function EXECUTE privilege = FALSE for tmp_public_probe across ape_service and staging.';
END $$;

SET LOCAL ROLE ape_ddl_owner;
CREATE FUNCTION staging.fn_tmp_defacl_probe() RETURNS INT LANGUAGE sql AS 'SELECT 42';
CREATE TABLE staging.tbl_tmp_defacl_probe (id SERIAL PRIMARY KEY);
RESET ROLE;

DO $$
DECLARE
    v_pub_fn  INT;
    v_pub_tbl INT;
BEGIN
    SELECT COUNT(*) INTO v_pub_fn
    FROM pg_catalog.pg_proc p JOIN pg_catalog.pg_namespace n ON n.oid = p.pronamespace
    CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(p.proacl, pg_catalog.acldefault('f', p.proowner))) a
    WHERE n.nspname = 'staging' AND p.proname = 'fn_tmp_defacl_probe' AND a.grantee = 0;

    SELECT COUNT(*) INTO v_pub_tbl
    FROM pg_catalog.pg_class c JOIN pg_catalog.pg_namespace n ON n.oid = c.relnamespace
    CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('r', c.relowner))) a
    WHERE n.nspname = 'staging' AND c.relname = 'tbl_tmp_defacl_probe' AND a.grantee = 0;

    IF v_pub_fn <> 0 OR v_pub_tbl <> 0 THEN
        RAISE EXCEPTION 'PG-R07d FAIL: default ACL leaked PUBLIC on newly created object (fn=% tbl=%)', v_pub_fn, v_pub_tbl;
    END IF;
    RAISE NOTICE 'PG-R07 PASS: pg_default_acl protected newly created staging objects from PUBLIC.';
END $$;

SET LOCAL ROLE ape_ddl_owner;
DROP TABLE staging.tbl_tmp_defacl_probe;
DROP FUNCTION staging.fn_tmp_defacl_probe();
RESET ROLE;
DROP ROLE tmp_public_probe;

ROLLBACK;
