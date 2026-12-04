-- =============================================================================
-- Aureole Process Equipment (APE) — Batch 4, Slice 2 (REMEDIATED — PG 16.14)
-- Target File:   03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql
-- Engine Target: Isolated PostgreSQL 16.14 Dev DB (aureole_ape_dev)
-- State Model:   CLEAN_INSTALL | IDENTICAL_RERUN | DRIFT_ABORT
-- Privilege Req: Session MUST run as SUPERUSER (aureole_ape_admin) so role
--                creation, AUTHORIZATION ape_ddl_owner, SET LOCAL ROLE, and
--                ape_service grants execute with 0 rows in pg_auth_members.
-- =============================================================================

BEGIN;

SET LOCAL standard_conforming_strings = on;
SET LOCAL search_path = pg_catalog;

DO $$
DECLARE
    v_mode                      TEXT;
    v_scs                       TEXT;
    v_ape_owner                 OID;
    v_ape_ns_oid                OID;
    v_ape_tbl_cnt               INT;
    v_ape_view_cnt              INT;
    v_ape_seq_cnt               INT;
    v_ape_fn_cnt                INT;
    v_ape_stray_fn_cnt          INT;
    v_ape_fn_ok                 BOOLEAN;
    v_ape_fn_acl_is_null        BOOLEAN;
    v_ape_def_acl_cnt           INT;
    v_ape_pre_bad_acl_cnt       INT;
    v_role_cnt                  INT;
    v_bad_role_cnt              INT;
    v_auth_member_cnt           INT;
    v_stg_ns_oid                OID;
    v_ddl_owner_oid             OID;
    v_etl_writer_oid            OID;
    v_bi_reader_oid             OID;
    v_stg_owner_ok              BOOLEAN;
    v_stray_rel_cnt             INT;
    v_stray_fn_cnt              INT;
    v_batch_oid                 OID;
    v_quar_oid                  OID;
    v_seq_oid                   OID;
    v_dropped_col_cnt           INT;
    v_actual_cols_batch         TEXT[];
    v_expected_cols_batch       TEXT[] := ARRAY[
        '1:batch_id:character varying(40):t:',
        '2:source_dataset_id:character varying(20):t:',
        '3:target_entity_code:character varying(10):t:''APE''::character varying',
        '4:source_system_tag:character varying(60):t:''UNKNOWN_MC03''::character varying',
        '5:original_filename:character varying(255):t:',
        '6:raw_storage_relpath:character varying(300):t:',
        '7:sha256_checksum:character(64):t:',
        '8:mc06_release_ref:character varying(120):t:',
        '9:pii_scan_status:character varying(30):t:''PENDING''::character varying',
        '10:source_row_count:integer:t:0',
        '11:accepted_inserted_count:integer:t:0',
        '12:accepted_updated_count:integer:t:0',
        '13:quarantined_row_count:integer:t:0',
        '14:batch_status:character varying(30):t:''RECEIVED''::character varying',
        '15:parent_reprocess_batch_id:character varying(40):f:',
        '16:operator_role:character varying(63):t:CURRENT_USER',
        '17:received_at:timestamp with time zone:t:CURRENT_TIMESTAMP',
        '18:committed_at:timestamp with time zone:f:',
        '19:rolled_back_at:timestamp with time zone:f:',
        '20:updated_at:timestamp with time zone:t:CURRENT_TIMESTAMP',
        '21:notes:text:f:'
    ];
    v_actual_cols_quar          TEXT[];
    v_expected_cols_quar        TEXT[] := ARRAY[
        '1:quarantine_id:bigint:t:nextval(''staging.dq_quarantine_quarantine_id_seq''::regclass)',
        '2:batch_id:character varying(40):t:',
        '3:source_dataset_id:character varying(20):t:',
        '4:source_row_num:integer:t:',
        '5:target_table:character varying(64):t:',
        '6:natural_or_surrogate_key:character varying(120):f:',
        '7:rule_id:character varying(40):t:',
        '8:severity:character varying(20):t:''ERROR''::character varying',
        '9:error_reason:text:t:',
        '10:anonymised_payload:jsonb:t:',
        '11:resolution_status:character varying(30):t:''OPEN''::character varying',
        '12:resolved_by_batch_id:character varying(40):f:',
        '13:quarantined_at:timestamp with time zone:t:CURRENT_TIMESTAMP',
        '14:resolved_at:timestamp with time zone:f:'
    ];
    v_actual_cons               TEXT[];
    v_expected_cons             TEXT[] := ARRAY[
        'staging.dq_quarantine|chk_stg_quar_dataset_id|c|t|f|f|source_dataset_id||||||CHECK (((source_dataset_id)::text = ANY ((ARRAY[''PM01''::character varying, ''PM04''::character varying, ''PM05''::character varying, ''PM06''::character varying, ''PM11''::character varying, ''PM12''::character varying])::text[])))',
        'staging.dq_quarantine|chk_stg_quar_payload_shape|c|t|f|f|anonymised_payload||||||CHECK (((jsonb_typeof(anonymised_payload) = ''object''::text) AND (octet_length((anonymised_payload)::text) <= 4096)))',
        'staging.dq_quarantine|chk_stg_quar_res_status|c|t|f|f|resolution_status||||||CHECK (((resolution_status)::text = ANY ((ARRAY[''OPEN''::character varying, ''RESOLVED_BY_BATCH''::character varying, ''WAIVED_BY_SCR''::character varying, ''DISCARDED''::character varying])::text[])))',
        'staging.dq_quarantine|chk_stg_quar_resolved_batch_req|c|t|f|f|resolution_status,resolved_by_batch_id,batch_id||||||CHECK ((((resolution_status)::text <> ''RESOLVED_BY_BATCH''::text) OR ((resolved_by_batch_id IS NOT NULL) AND ((resolved_by_batch_id)::text <> (batch_id)::text))))',
        'staging.dq_quarantine|chk_stg_quar_resolved_ts|c|t|f|f|resolved_at,quarantined_at||||||CHECK (((resolved_at IS NULL) OR (resolved_at >= quarantined_at)))',
        'staging.dq_quarantine|chk_stg_quar_rownum_pos|c|t|f|f|source_row_num||||||CHECK ((source_row_num >= 1))',
        'staging.dq_quarantine|chk_stg_quar_severity|c|t|f|f|severity||||||CHECK (((severity)::text = ANY ((ARRAY[''ERROR''::character varying, ''WARNING''::character varying, ''PII_BLOCK''::character varying])::text[])))',
        'staging.dq_quarantine|chk_stg_quar_text_nonblank|c|t|f|f|target_table,rule_id,error_reason||||||CHECK (((length(TRIM(BOTH FROM target_table)) > 0) AND (length(TRIM(BOTH FROM rule_id)) > 0) AND (length(TRIM(BOTH FROM error_reason)) > 0)))',
        'staging.dq_quarantine|dq_quarantine_pkey|p|t|f|f|quarantine_id||||||PRIMARY KEY (quarantine_id)',
        'staging.dq_quarantine|fk_stg_quar_batch_id|f|t|f|f|batch_id|staging.ingestion_batch_log|batch_id|a|r|s|FOREIGN KEY (batch_id) REFERENCES staging.ingestion_batch_log(batch_id) ON DELETE RESTRICT',
        'staging.dq_quarantine|fk_stg_quar_resolved_by_batch|f|t|f|f|resolved_by_batch_id|staging.ingestion_batch_log|batch_id|a|r|s|FOREIGN KEY (resolved_by_batch_id) REFERENCES staging.ingestion_batch_log(batch_id) ON DELETE RESTRICT',
        'staging.dq_quarantine|uq_dq_quarantine_batch_row_rule|u|t|f|f|batch_id,source_dataset_id,source_row_num,rule_id||||||UNIQUE (batch_id, source_dataset_id, source_row_num, rule_id)',
        'staging.ingestion_batch_log|chk_stg_batch_counts_nonneg|c|t|f|f|source_row_count,accepted_inserted_count,accepted_updated_count,quarantined_row_count||||||CHECK (((source_row_count >= 0) AND (accepted_inserted_count >= 0) AND (accepted_updated_count >= 0) AND (quarantined_row_count >= 0)))',
        'staging.ingestion_batch_log|chk_stg_batch_dataset_id|c|t|f|f|source_dataset_id||||||CHECK (((source_dataset_id)::text = ANY ((ARRAY[''PM01''::character varying, ''PM04''::character varying, ''PM05''::character varying, ''PM06''::character varying, ''PM11''::character varying, ''PM12''::character varying])::text[])))',
        'staging.ingestion_batch_log|chk_stg_batch_entity_ape|c|t|f|f|target_entity_code||||||CHECK (((target_entity_code)::text = ''APE''::text))',
        'staging.ingestion_batch_log|chk_stg_batch_filename_fmt|c|t|f|f|original_filename,source_dataset_id,batch_id,sha256_checksum||||||CHECK ((((original_filename)::text ~ ''^(PM01|PM04|PM05|PM06|PM11|PM12)_BATCH_[0-9]{8}_[0-9]{3,}_[0-9a-f]{8}\.(csv|xlsx|pdf|txt)$''::text) AND ((original_filename)::text !~ ''[[:space:]]''::text) AND (strpos((original_filename)::text, ''..''::text) = 0) AND (strpos((original_filename)::text, ''/''::text) = 0) AND (strpos((original_filename)::text, chr(92)) = 0) AND (split_part((original_filename)::text, ''_''::text, 1) = (source_dataset_id)::text) AND (((((split_part((original_filename)::text, ''_''::text, 2) || ''_''::text) || split_part((original_filename)::text, ''_''::text, 3)) || ''_''::text) || split_part((original_filename)::text, ''_''::text, 4)) = (batch_id)::text) AND ("left"(split_part((original_filename)::text, ''_''::text, 5), 8) = "left"((sha256_checksum)::text, 8))))',
        'staging.ingestion_batch_log|chk_stg_batch_id_format|c|t|f|f|batch_id||||||CHECK ((((batch_id)::text ~ ''^BATCH_[0-9]{8}_[0-9]{3,}$''::text) AND ((batch_id)::text !~ ''[[:space:]]''::text)))',
        'staging.ingestion_batch_log|chk_stg_batch_mass_balance|c|t|f|f|batch_status,pii_scan_status,source_row_count,accepted_inserted_count,accepted_updated_count,quarantined_row_count||||||CHECK ((((batch_status)::text <> ALL ((ARRAY[''DRY_RUN_PASS''::character varying, ''COMMITTED''::character varying])::text[])) OR (((pii_scan_status)::text = ''PASS_ZERO_PII''::text) AND (source_row_count = ((accepted_inserted_count + accepted_updated_count) + quarantined_row_count)))))',
        'staging.ingestion_batch_log|chk_stg_batch_mc06_fmt|c|t|f|f|mc06_release_ref||||||CHECK ((((mc06_release_ref)::text ~ ''^[A-Z0-9][A-Z0-9_-]{3,119}$''::text) AND ((mc06_release_ref)::text !~ ''[[:space:]]''::text)))',
        'staging.ingestion_batch_log|chk_stg_batch_no_self_parent|c|t|f|f|parent_reprocess_batch_id,batch_id||||||CHECK (((parent_reprocess_batch_id IS NULL) OR ((parent_reprocess_batch_id)::text <> (batch_id)::text)))',
        'staging.ingestion_batch_log|chk_stg_batch_pii_status|c|t|f|f|pii_scan_status||||||CHECK (((pii_scan_status)::text = ANY ((ARRAY[''PENDING''::character varying, ''PASS_ZERO_PII''::character varying, ''FAIL_PII_REJECTED''::character varying])::text[])))',
        'staging.ingestion_batch_log|chk_stg_batch_rawpath_fmt|c|t|f|f|raw_storage_relpath,batch_id,original_filename||||||CHECK ((((raw_storage_relpath)::text ~ ''^data/raw/BATCH_[0-9]{8}_[0-9]{3,}/(PM01|PM04|PM05|PM06|PM11|PM12)_BATCH_[0-9]{8}_[0-9]{3,}_[0-9a-f]{8}\.(csv|xlsx|pdf|txt)$''::text) AND ((raw_storage_relpath)::text !~ ''[[:space:]]''::text) AND ((raw_storage_relpath)::text !~ ''^/''::text) AND ((raw_storage_relpath)::text !~ ''^[A-Za-z]:''::text) AND (strpos((raw_storage_relpath)::text, ''..''::text) = 0) AND (strpos((raw_storage_relpath)::text, ''//''::text) = 0) AND (strpos((raw_storage_relpath)::text, chr(92)) = 0) AND ((raw_storage_relpath)::text = (((''data/raw/''::text || (batch_id)::text) || ''/''::text) || (original_filename)::text))))',
        'staging.ingestion_batch_log|chk_stg_batch_sha256_hex|c|t|f|f|sha256_checksum||||||CHECK (((sha256_checksum ~ ''^[0-9a-f]{64}$''::text) AND (sha256_checksum !~ ''[[:space:]]''::text)))',
        'staging.ingestion_batch_log|chk_stg_batch_status|c|t|f|f|batch_status||||||CHECK (((batch_status)::text = ANY ((ARRAY[''RECEIVED''::character varying, ''DRY_RUN_PASS''::character varying, ''DRY_RUN_FAIL''::character varying, ''COMMITTED''::character varying, ''ROLLED_BACK''::character varying, ''ABORTED''::character varying])::text[])))',
        'staging.ingestion_batch_log|chk_stg_batch_syscode_fmt|c|t|f|f|source_system_tag||||||CHECK ((((source_system_tag)::text ~ ''^[A-Z0-9][A-Z0-9_]{2,59}$''::text) AND ((source_system_tag)::text !~ ''[[:space:]]''::text)))',
        'staging.ingestion_batch_log|chk_stg_batch_timestamps|c|t|f|f|committed_at,received_at,rolled_back_at||||||CHECK ((((committed_at IS NULL) OR (committed_at >= received_at)) AND ((rolled_back_at IS NULL) OR (rolled_back_at >= received_at))))',
        'staging.ingestion_batch_log|fk_stg_batch_parent_reprocess|f|t|f|f|parent_reprocess_batch_id|staging.ingestion_batch_log|batch_id|a|r|s|FOREIGN KEY (parent_reprocess_batch_id) REFERENCES staging.ingestion_batch_log(batch_id) ON DELETE RESTRICT',
        'staging.ingestion_batch_log|ingestion_batch_log_pkey|p|t|f|f|batch_id||||||PRIMARY KEY (batch_id)'
    ];
    v_actual_idxs               TEXT[];
    v_expected_idxs             TEXT[] := ARRAY[
        'staging.dq_quarantine|dq_quarantine_pkey|btree|t|t|t|t|t|1|1|quarantine_id:ASC:NULLS_LAST||||CREATE UNIQUE INDEX dq_quarantine_pkey ON staging.dq_quarantine USING btree (quarantine_id)',
        'staging.dq_quarantine|idx_stg_quarantine_batch_status|btree|f|f|t|t|t|2|2|batch_id:ASC:NULLS_LAST,resolution_status:ASC:NULLS_LAST||||CREATE INDEX idx_stg_quarantine_batch_status ON staging.dq_quarantine USING btree (batch_id, resolution_status)',
        'staging.dq_quarantine|idx_stg_quarantine_dataset_row|btree|f|f|t|t|t|2|2|source_dataset_id:ASC:NULLS_LAST,source_row_num:ASC:NULLS_LAST||||CREATE INDEX idx_stg_quarantine_dataset_row ON staging.dq_quarantine USING btree (source_dataset_id, source_row_num)',
        'staging.dq_quarantine|idx_stg_quarantine_rule_id|btree|f|f|t|t|t|1|1|rule_id:ASC:NULLS_LAST||||CREATE INDEX idx_stg_quarantine_rule_id ON staging.dq_quarantine USING btree (rule_id)',
        'staging.dq_quarantine|uq_dq_quarantine_batch_row_rule|btree|t|f|t|t|t|4|4|batch_id:ASC:NULLS_LAST,source_dataset_id:ASC:NULLS_LAST,source_row_num:ASC:NULLS_LAST,rule_id:ASC:NULLS_LAST||||CREATE UNIQUE INDEX uq_dq_quarantine_batch_row_rule ON staging.dq_quarantine USING btree (batch_id, source_dataset_id, source_row_num, rule_id)',
        'staging.ingestion_batch_log|idx_stg_batch_dataset_status|btree|f|f|t|t|t|2|2|source_dataset_id:ASC:NULLS_LAST,batch_status:ASC:NULLS_LAST||||CREATE INDEX idx_stg_batch_dataset_status ON staging.ingestion_batch_log USING btree (source_dataset_id, batch_status)',
        'staging.ingestion_batch_log|idx_stg_batch_received_at|btree|f|f|t|t|t|1|1|received_at:ASC:NULLS_LAST||||CREATE INDEX idx_stg_batch_received_at ON staging.ingestion_batch_log USING btree (received_at)',
        'staging.ingestion_batch_log|ingestion_batch_log_pkey|btree|t|t|t|t|t|1|1|batch_id:ASC:NULLS_LAST||||CREATE UNIQUE INDEX ingestion_batch_log_pkey ON staging.ingestion_batch_log USING btree (batch_id)',
        'staging.ingestion_batch_log|uq_stg_committed_dataset_sha256|btree|t|f|t|t|t|2|2|source_dataset_id:ASC:NULLS_LAST,sha256_checksum:ASC:NULLS_LAST|||((batch_status)::text = ''COMMITTED''::text)|CREATE UNIQUE INDEX uq_stg_committed_dataset_sha256 ON staging.ingestion_batch_log USING btree (source_dataset_id, sha256_checksum) WHERE ((batch_status)::text = ''COMMITTED''::text)'
    ];
    v_seq_ok                    BOOLEAN;
    v_seq_dep_ok                BOOLEAN;
    v_actual_fn_meta            TEXT[];
    v_expected_fn_meta          TEXT[] := ARRAY[
        'fn_enforce_batch_lifecycle:f:0:::trigger:f:plpgsql:ape_ddl_owner:f:v:u:f:',
        'fn_enforce_quarantine_guards:f:0:::trigger:f:plpgsql:ape_ddl_owner:f:v:u:f:',
        'fn_prevent_audit_delete:f:0:::trigger:f:plpgsql:ape_ddl_owner:f:v:u:f:',
        'fn_set_updated_at:f:0:::trigger:f:plpgsql:ape_ddl_owner:f:v:u:f:'
    ];
    c_body_batch_lifecycle      CONSTANT TEXT := $exp_fn$
    DECLARE
        v_notes TEXT;
    BEGIN
        v_notes := COALESCE(NEW.notes, '');

        IF v_notes ~* '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
           OR v_notes ~ '(^|[^0-9])(\+91[[:space:]-]?)?[6-9][0-9]{9}([^0-9]|$)'
           OR v_notes ~ '(^|[^A-Z0-9])[A-Z]{5}[0-9]{4}[A-Z]([^A-Z0-9]|$)'
           OR v_notes ~ '(^|[^A-Z0-9])[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]([^A-Z0-9]|$)' THEN
            RAISE EXCEPTION 'PII token detected in staging.ingestion_batch_log.notes';
        END IF;

        IF TG_OP = 'INSERT' THEN
            IF NEW.batch_status <> 'RECEIVED' OR NEW.pii_scan_status <> 'PENDING' THEN
                RAISE EXCEPTION 'Initial batch insert must have batch_status=RECEIVED and pii_scan_status=PENDING';
            END IF;
            IF NEW.source_row_count <> 0 OR NEW.accepted_inserted_count <> 0
               OR NEW.accepted_updated_count <> 0 OR NEW.quarantined_row_count <> 0 THEN
                RAISE EXCEPTION 'Initial pre-screening batch row counts must all be 0';
            END IF;
            IF NEW.committed_at IS NOT NULL OR NEW.rolled_back_at IS NOT NULL THEN
                RAISE EXCEPTION 'Initial batch committed_at and rolled_back_at must be NULL';
            END IF;
            RETURN NEW;
        END IF;

        IF OLD.batch_status IN ('ABORTED', 'ROLLED_BACK') THEN
            RAISE EXCEPTION 'Terminal batch status % is immutable', OLD.batch_status;
        END IF;

        IF NEW.batch_id IS DISTINCT FROM OLD.batch_id
           OR NEW.source_dataset_id IS DISTINCT FROM OLD.source_dataset_id
           OR NEW.target_entity_code IS DISTINCT FROM OLD.target_entity_code
           OR NEW.source_system_tag IS DISTINCT FROM OLD.source_system_tag
           OR NEW.original_filename IS DISTINCT FROM OLD.original_filename
           OR NEW.raw_storage_relpath IS DISTINCT FROM OLD.raw_storage_relpath
           OR NEW.sha256_checksum IS DISTINCT FROM OLD.sha256_checksum
           OR NEW.mc06_release_ref IS DISTINCT FROM OLD.mc06_release_ref
           OR NEW.parent_reprocess_batch_id IS DISTINCT FROM OLD.parent_reprocess_batch_id
           OR NEW.received_at IS DISTINCT FROM OLD.received_at
           OR NEW.operator_role IS DISTINCT FROM OLD.operator_role THEN
            RAISE EXCEPTION 'Batch provenance columns are immutable after receipt';
        END IF;

        IF OLD.pii_scan_status = 'FAIL_PII_REJECTED' THEN
            RAISE EXCEPTION 'FAIL_PII_REJECTED batch cannot be modified or promoted';
        END IF;

        IF OLD.pii_scan_status = 'PASS_ZERO_PII' AND NEW.pii_scan_status <> 'PASS_ZERO_PII' THEN
            RAISE EXCEPTION 'PASS_ZERO_PII cannot revert to %', NEW.pii_scan_status;
        END IF;

        IF OLD.batch_status = 'RECEIVED' AND OLD.pii_scan_status = 'PENDING' THEN
            IF NEW.batch_status = 'RECEIVED' AND NEW.pii_scan_status = 'PASS_ZERO_PII' THEN
                IF NEW.source_row_count <> 0 OR NEW.accepted_inserted_count <> 0
                   OR NEW.accepted_updated_count <> 0 OR NEW.quarantined_row_count <> 0
                   OR NEW.committed_at IS NOT NULL OR NEW.rolled_back_at IS NOT NULL THEN
                    RAISE EXCEPTION 'PII clearance step must keep row counts at 0 and timestamps NULL';
                END IF;
            ELSIF NEW.batch_status = 'ABORTED' AND NEW.pii_scan_status IN ('PENDING', 'FAIL_PII_REJECTED') THEN
                IF LENGTH(TRIM(COALESCE(NEW.notes, ''))) = 0
                   OR NEW.source_row_count <> 0 OR NEW.accepted_inserted_count <> 0
                   OR NEW.accepted_updated_count <> 0 OR NEW.quarantined_row_count <> 0
                   OR NEW.committed_at IS NOT NULL OR NEW.rolled_back_at IS NOT NULL THEN
                    RAISE EXCEPTION 'Pre-screening ABORTED transition requires non-blank notes, 0 counts, and NULL commit timestamps';
                END IF;
            ELSE
                RAISE EXCEPTION 'Disallowed transition from (RECEIVED, PENDING) to (%, %)',
                    NEW.batch_status, NEW.pii_scan_status;
            END IF;
        ELSIF OLD.batch_status = 'RECEIVED' AND OLD.pii_scan_status = 'PASS_ZERO_PII' THEN
            IF NEW.batch_status IN ('DRY_RUN_PASS', 'DRY_RUN_FAIL') THEN
                IF NEW.committed_at IS NOT NULL OR NEW.rolled_back_at IS NOT NULL THEN
                    RAISE EXCEPTION 'Dry-run states require NULL committed_at and rolled_back_at';
                END IF;
            ELSIF NEW.batch_status = 'ABORTED' THEN
                IF LENGTH(TRIM(COALESCE(NEW.notes, ''))) = 0 OR NEW.committed_at IS NOT NULL OR NEW.rolled_back_at IS NOT NULL THEN
                    RAISE EXCEPTION 'ABORTED transition requires non-blank notes and NULL commit timestamps';
                END IF;
            ELSE
                RAISE EXCEPTION 'Disallowed transition from (RECEIVED, PASS_ZERO_PII) to %', NEW.batch_status;
            END IF;
        ELSIF OLD.batch_status = 'DRY_RUN_PASS' THEN
            IF NEW.batch_status = 'COMMITTED' THEN
                IF NEW.committed_at IS NULL OR NEW.committed_at < OLD.received_at OR NEW.rolled_back_at IS NOT NULL THEN
                    RAISE EXCEPTION 'COMMITTED transition requires committed_at >= received_at and NULL rolled_back_at';
                END IF;
            ELSIF NEW.batch_status = 'ABORTED' THEN
                IF LENGTH(TRIM(COALESCE(NEW.notes, ''))) = 0 OR NEW.committed_at IS NOT NULL OR NEW.rolled_back_at IS NOT NULL THEN
                    RAISE EXCEPTION 'ABORTED from DRY_RUN_PASS requires non-blank notes';
                END IF;
            ELSE
                RAISE EXCEPTION 'Disallowed transition from DRY_RUN_PASS to %', NEW.batch_status;
            END IF;
        ELSIF OLD.batch_status = 'DRY_RUN_FAIL' THEN
            IF NEW.batch_status <> 'ABORTED'
               OR LENGTH(TRIM(COALESCE(NEW.notes, ''))) = 0
               OR NEW.committed_at IS NOT NULL OR NEW.rolled_back_at IS NOT NULL THEN
                RAISE EXCEPTION 'DRY_RUN_FAIL may transition ONLY to ABORTED with non-blank notes';
            END IF;
        ELSIF OLD.batch_status = 'COMMITTED' THEN
            IF NEW.batch_status <> 'ROLLED_BACK' THEN
                RAISE EXCEPTION 'COMMITTED batch may transition ONLY to ROLLED_BACK';
            END IF;
            IF NEW.rolled_back_at IS NULL OR NEW.rolled_back_at < OLD.committed_at THEN
                RAISE EXCEPTION 'ROLLED_BACK requires rolled_back_at >= committed_at';
            END IF;
            IF LENGTH(TRIM(COALESCE(NEW.notes, ''))) = 0 OR NEW.notes IS NOT DISTINCT FROM OLD.notes THEN
                RAISE EXCEPTION 'ROLLED_BACK requires new non-blank incident justification in notes';
            END IF;
            IF NEW.source_row_count IS DISTINCT FROM OLD.source_row_count
               OR NEW.accepted_inserted_count IS DISTINCT FROM OLD.accepted_inserted_count
               OR NEW.accepted_updated_count IS DISTINCT FROM OLD.accepted_updated_count
               OR NEW.quarantined_row_count IS DISTINCT FROM OLD.quarantined_row_count
               OR NEW.committed_at IS DISTINCT FROM OLD.committed_at THEN
                RAISE EXCEPTION 'Committed batch counts and committed_at are immutable during rollback';
            END IF;
        END IF;

        RETURN NEW;
    END;
    $exp_fn$;
    c_body_quar_guards          CONSTANT TEXT := $exp_fn$
    DECLARE
        v_parent_status      VARCHAR(30);
        v_parent_pii         VARCHAR(30);
        v_res_parent_pii     VARCHAR(30);
        v_key_count          INT;
        v_bad_allow_key_cnt  INT;
        v_field_total_cnt    INT;
        v_field_distinct_cnt INT;
        v_bad_field_cnt      INT;
        v_val_txt            TEXT;
        v_k                  TEXT;
        v_v                  JSONB;
        v_stack              JSONB[];
        v_curr               JSONB;
        v_allowed_field_ids  TEXT[] := ARRAY[
            'active_flag', 'actual_lead_time_days', 'allowance_inr', 'amc_contract_id',
            'annual_fee_inr', 'assigned_at', 'assignment_id', 'chamber_capacity_liters',
            'classification_status', 'client_segment', 'consumables_excluded', 'contract_type',
            'contract_type_code', 'control_type', 'created_at', 'criticality_tier',
            'customer_id', 'dispatch_date', 'display_name', 'downtime_hours',
            'effective_from', 'effective_to', 'employment_type', 'end_date',
            'engineer_id', 'entitled_pm_visits', 'exclusions_summary', 'failure_mode',
            'failure_mode_code', 'first_response_at', 'first_time_fix_flag', 'home_base_region',
            'install_date', 'is_key_account', 'is_warranty_claim', 'is_warranty_covered',
            'labour_cost_inr', 'labour_covered', 'lifecycle_status', 'line_cost_inr',
            'manufacturing_year', 'model_type', 'parent_ticket_id', 'part_category',
            'part_category_code', 'part_name', 'part_sku', 'parts_cost_inr',
            'parts_covered', 'product_family', 'quantity', 'region',
            'renewal_status', 'repeat_visit_flag', 'replaced_at', 'reported_at',
            'resolution_summary', 'resolved_at', 'sat_date', 'segment_code',
            'severity', 'site_arrival_at', 'site_departure_at', 'skill_tier',
            'standard_lead_time_days', 'standard_unit_cost_inr', 'standard_warranty_months', 'start_date',
            'state_or_country', 'ticket_id', 'ticket_status', 'ticket_type',
            'ticket_type_code', 'travel_cost_inr', 'travel_covered', 'travel_distance_km',
            'unit_cost_inr', 'unit_id', 'uom', 'updated_at',
            'usage_id', 'visit_number', 'visit_outcome', 'warranty_end_date',
            'warranty_policy_id', 'warranty_start_date'
        ];
        v_forbidden_keys     TEXT[] := ARRAY[
            'customer_name', 'company_name', 'client_name', 'engineer_name',
            'technician_name', 'contact_name', 'contact_person', 'email', 'e_mail',
            'phone', 'mobile', 'telephone', 'address', 'street', 'pincode', 'pin_code',
            'gst', 'gstin', 'pan', 'pan_no', 'aadhaar', 'bank_account', 'ifsc', 'payroll_id'
        ];
    BEGIN
        SELECT b.batch_status, b.pii_scan_status
        INTO v_parent_status, v_parent_pii
        FROM staging.ingestion_batch_log b
        WHERE b.batch_id = NEW.batch_id;

        IF v_parent_status IS NULL THEN
            RAISE EXCEPTION 'Quarantine batch_id % does not exist', NEW.batch_id;
        END IF;

        IF TG_OP = 'INSERT' THEN
            IF NEW.resolution_status <> 'OPEN' OR NEW.resolved_by_batch_id IS NOT NULL OR NEW.resolved_at IS NOT NULL THEN
                RAISE EXCEPTION 'New quarantine row must start OPEN with NULL resolution metadata';
            END IF;
            IF NEW.severity IN ('ERROR', 'WARNING') THEN
                IF v_parent_pii <> 'PASS_ZERO_PII' THEN
                    RAISE EXCEPTION 'Operational quarantine rows require parent batch pii_scan_status=PASS_ZERO_PII';
                END IF;
            ELSIF NEW.severity = 'PII_BLOCK' THEN
                IF v_parent_status <> 'ABORTED' OR v_parent_pii <> 'FAIL_PII_REJECTED' THEN
                    RAISE EXCEPTION 'PII_BLOCK quarantine rows require parent (ABORTED, FAIL_PII_REJECTED)';
                END IF;

                SELECT COUNT(*),
                       COUNT(*) FILTER (WHERE keys.key_name NOT IN (
                           'schema_version', 'redacted', 'raw_sample_stored',
                           'flagged_rule', 'flagged_field_names', 'flagged_row_count'
                       ))
                INTO v_key_count, v_bad_allow_key_cnt
                FROM jsonb_object_keys(NEW.anonymised_payload) AS keys(key_name);

                IF v_key_count <> 6 OR v_bad_allow_key_cnt <> 0 THEN
                    RAISE EXCEPTION 'PII_BLOCK payload must contain exactly the 6 approved keys';
                END IF;

                IF jsonb_typeof(NEW.anonymised_payload->'schema_version') <> 'string'
                   OR (NEW.anonymised_payload->>'schema_version') <> '1'
                   OR jsonb_typeof(NEW.anonymised_payload->'redacted') <> 'boolean'
                   OR (NEW.anonymised_payload->'redacted') <> 'true'::jsonb
                   OR jsonb_typeof(NEW.anonymised_payload->'raw_sample_stored') <> 'boolean'
                   OR (NEW.anonymised_payload->'raw_sample_stored') <> 'false'::jsonb
                   OR jsonb_typeof(NEW.anonymised_payload->'flagged_rule') <> 'string'
                   OR (NEW.anonymised_payload->>'flagged_rule') !~ '^(CP-0[1-4]|ANON-0[1-5])$'
                   OR jsonb_typeof(NEW.anonymised_payload->'flagged_field_names') <> 'array'
                   OR jsonb_array_length(NEW.anonymised_payload->'flagged_field_names') < 1
                   OR jsonb_typeof(NEW.anonymised_payload->'flagged_row_count') <> 'number'
                   OR (NEW.anonymised_payload->>'flagged_row_count') !~ '^[1-9][0-9]{0,8}$' THEN
                    RAISE EXCEPTION 'PII_BLOCK anonymised_payload failed strict schema or JSON type check';
                END IF;

                SELECT COUNT(*),
                       COUNT(DISTINCT (elem.val #>> '{}')) FILTER (WHERE jsonb_typeof(elem.val) = 'string'),
                       COUNT(*) FILTER (
                           WHERE jsonb_typeof(elem.val) <> 'string'
                              OR (elem.val #>> '{}') !~ '^[a-z][a-z0-9_]{1,62}$'
                              OR NOT ((elem.val #>> '{}') = ANY(v_allowed_field_ids))
                       )
                INTO v_field_total_cnt, v_field_distinct_cnt, v_bad_field_cnt
                FROM jsonb_array_elements(NEW.anonymised_payload->'flagged_field_names') AS elem(val);

                IF v_field_total_cnt < 1 OR v_bad_field_cnt <> 0 OR v_field_distinct_cnt <> v_field_total_cnt THEN
                    RAISE EXCEPTION 'PII_BLOCK flagged_field_names must contain unique non-empty allowlisted field identifiers';
                END IF;
            END IF;
        ELSE
            IF OLD.resolution_status <> 'OPEN' THEN
                RAISE EXCEPTION 'Resolved/discarded quarantine row (%) is immutable', OLD.resolution_status;
            END IF;
            IF NEW.quarantine_id IS DISTINCT FROM OLD.quarantine_id
               OR NEW.batch_id IS DISTINCT FROM OLD.batch_id
               OR NEW.source_dataset_id IS DISTINCT FROM OLD.source_dataset_id
               OR NEW.source_row_num IS DISTINCT FROM OLD.source_row_num
               OR NEW.target_table IS DISTINCT FROM OLD.target_table
               OR NEW.natural_or_surrogate_key IS DISTINCT FROM OLD.natural_or_surrogate_key
               OR NEW.rule_id IS DISTINCT FROM OLD.rule_id
               OR NEW.severity IS DISTINCT FROM OLD.severity
               OR NEW.error_reason IS DISTINCT FROM OLD.error_reason
               OR NEW.anonymised_payload IS DISTINCT FROM OLD.anonymised_payload
               OR NEW.quarantined_at IS DISTINCT FROM OLD.quarantined_at THEN
                RAISE EXCEPTION 'Historical quarantine evidence fields are immutable';
            END IF;
            IF NEW.resolution_status = 'RESOLVED_BY_BATCH' THEN
                SELECT b2.pii_scan_status INTO v_res_parent_pii
                FROM staging.ingestion_batch_log b2
                WHERE b2.batch_id = NEW.resolved_by_batch_id;
                IF v_res_parent_pii IS DISTINCT FROM 'PASS_ZERO_PII' THEN
                    RAISE EXCEPTION 'resolved_by_batch_id must reference a PASS_ZERO_PII batch';
                END IF;
            END IF;
            IF NEW.resolution_status IN ('RESOLVED_BY_BATCH', 'WAIVED_BY_SCR', 'DISCARDED') AND NEW.resolved_at IS NULL THEN
                NEW.resolved_at := CURRENT_TIMESTAMP;
            END IF;
        END IF;

        v_stack := ARRAY[NEW.anonymised_payload];
        WHILE COALESCE(array_length(v_stack, 1), 0) > 0 LOOP
            v_curr := v_stack[1];
            v_stack := v_stack[2:array_length(v_stack, 1)];
            IF jsonb_typeof(v_curr) = 'object' THEN
                FOR v_k, v_v IN SELECT key, value FROM jsonb_each(v_curr) LOOP
                    IF lower(v_k) = ANY(v_forbidden_keys) THEN
                        RAISE EXCEPTION 'Prohibited PII JSONB key detected: %', v_k;
                    END IF;
                    IF jsonb_typeof(v_v) = 'string' THEN
                        v_val_txt := v_v #>> '{}';
                        IF lower(v_k) = 'customer_id' AND v_val_txt !~ '^CUST_[A-Za-z0-9_-]+$' THEN
                            RAISE EXCEPTION 'Unmasked customer_id in JSONB payload';
                        END IF;
                        IF lower(v_k) = 'engineer_id' AND v_val_txt !~ '^ENG_[A-Za-z0-9_-]+$' THEN
                            RAISE EXCEPTION 'Unmasked engineer_id in JSONB payload';
                        END IF;
                        IF v_val_txt ~* '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
                           OR v_val_txt ~ '(^|[^0-9])(\+91[[:space:]-]?)?[6-9][0-9]{9}([^0-9]|$)'
                           OR v_val_txt ~ '(^|[^A-Z0-9])[A-Z]{5}[0-9]{4}[A-Z]([^A-Z0-9]|$)'
                           OR v_val_txt ~ '(^|[^A-Z0-9])[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]([^A-Z0-9]|$)' THEN
                            RAISE EXCEPTION 'Embedded PII token pattern detected in JSONB payload';
                        END IF;
                    ELSIF jsonb_typeof(v_v) IN ('object', 'array') THEN
                        v_stack := array_append(v_stack, v_v);
                    END IF;
                END LOOP;
            ELSIF jsonb_typeof(v_curr) = 'array' THEN
                FOR v_v IN SELECT arr.val FROM jsonb_array_elements(v_curr) AS arr(val) LOOP
                    IF jsonb_typeof(v_v) = 'string' THEN
                        v_val_txt := v_v #>> '{}';
                        IF v_val_txt ~* '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
                           OR v_val_txt ~ '(^|[^0-9])(\+91[[:space:]-]?)?[6-9][0-9]{9}([^0-9]|$)'
                           OR v_val_txt ~ '(^|[^A-Z0-9])[A-Z]{5}[0-9]{4}[A-Z]([^A-Z0-9]|$)'
                           OR v_val_txt ~ '(^|[^A-Z0-9])[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]([^A-Z0-9]|$)' THEN
                            RAISE EXCEPTION 'Embedded PII token pattern detected in JSONB array';
                        END IF;
                    ELSIF jsonb_typeof(v_v) IN ('object', 'array') THEN
                        v_stack := array_append(v_stack, v_v);
                    END IF;
                END LOOP;
            END IF;
        END LOOP;

        RETURN NEW;
    END;
    $exp_fn$;
    c_body_prevent_delete       CONSTANT TEXT := $exp_fn$
    BEGIN
        RAISE EXCEPTION 'DELETE prohibited on staging audit table %.%', TG_TABLE_SCHEMA, TG_TABLE_NAME;
    END;
    $exp_fn$;
    c_body_set_updated_at       CONSTANT TEXT := $exp_fn$
    BEGIN
        NEW.updated_at := CURRENT_TIMESTAMP;
        RETURN NEW;
    END;
    $exp_fn$;
    v_fn_body_exact_cnt         INT;
    v_actual_trgs               TEXT[];
    v_expected_trgs             TEXT[] := ARRAY[
        'trg_10_batch_enforce_lifecycle|staging.ingestion_batch_log|23|O|fn_enforce_batch_lifecycle|CREATE TRIGGER trg_10_batch_enforce_lifecycle BEFORE INSERT OR UPDATE ON staging.ingestion_batch_log FOR EACH ROW EXECUTE FUNCTION staging.fn_enforce_batch_lifecycle()',
        'trg_10_quar_enforce_guards|staging.dq_quarantine|23|O|fn_enforce_quarantine_guards|CREATE TRIGGER trg_10_quar_enforce_guards BEFORE INSERT OR UPDATE ON staging.dq_quarantine FOR EACH ROW EXECUTE FUNCTION staging.fn_enforce_quarantine_guards()',
        'trg_20_batch_set_updated_at|staging.ingestion_batch_log|19|O|fn_set_updated_at|CREATE TRIGGER trg_20_batch_set_updated_at BEFORE UPDATE ON staging.ingestion_batch_log FOR EACH ROW EXECUTE FUNCTION staging.fn_set_updated_at()',
        'trg_90_batch_prevent_delete|staging.ingestion_batch_log|11|O|fn_prevent_audit_delete|CREATE TRIGGER trg_90_batch_prevent_delete BEFORE DELETE ON staging.ingestion_batch_log FOR EACH ROW EXECUTE FUNCTION staging.fn_prevent_audit_delete()',
        'trg_90_quar_prevent_delete|staging.dq_quarantine|11|O|fn_prevent_audit_delete|CREATE TRIGGER trg_90_quar_prevent_delete BEFORE DELETE ON staging.dq_quarantine FOR EACH ROW EXECUTE FUNCTION staging.fn_prevent_audit_delete()'
    ];
    v_actual_stg_ns_acl         TEXT[];
    v_expected_stg_ns_acl       TEXT[] := ARRAY[
        'ape_ddl_owner:ape_ddl_owner:CREATE:f',
        'ape_ddl_owner:ape_ddl_owner:USAGE:f',
        'ape_ddl_owner:ape_etl_writer:USAGE:f'
    ];
    v_actual_stg_tbl_acls       TEXT[];
    v_expected_stg_tbl_acls     TEXT[] := ARRAY[
        'dq_quarantine:ape_ddl_owner:ape_ddl_owner:DELETE:f', 'dq_quarantine:ape_ddl_owner:ape_ddl_owner:INSERT:f',
        'dq_quarantine:ape_ddl_owner:ape_ddl_owner:REFERENCES:f', 'dq_quarantine:ape_ddl_owner:ape_ddl_owner:SELECT:f',
        'dq_quarantine:ape_ddl_owner:ape_ddl_owner:TRIGGER:f', 'dq_quarantine:ape_ddl_owner:ape_ddl_owner:TRUNCATE:f',
        'dq_quarantine:ape_ddl_owner:ape_ddl_owner:UPDATE:f', 'dq_quarantine:ape_ddl_owner:ape_etl_writer:INSERT:f',
        'dq_quarantine:ape_ddl_owner:ape_etl_writer:SELECT:f', 'dq_quarantine:ape_ddl_owner:ape_etl_writer:UPDATE:f',
        'ingestion_batch_log:ape_ddl_owner:ape_ddl_owner:DELETE:f', 'ingestion_batch_log:ape_ddl_owner:ape_ddl_owner:INSERT:f',
        'ingestion_batch_log:ape_ddl_owner:ape_ddl_owner:REFERENCES:f', 'ingestion_batch_log:ape_ddl_owner:ape_ddl_owner:SELECT:f',
        'ingestion_batch_log:ape_ddl_owner:ape_ddl_owner:TRIGGER:f', 'ingestion_batch_log:ape_ddl_owner:ape_ddl_owner:TRUNCATE:f',
        'ingestion_batch_log:ape_ddl_owner:ape_ddl_owner:UPDATE:f', 'ingestion_batch_log:ape_ddl_owner:ape_etl_writer:INSERT:f',
        'ingestion_batch_log:ape_ddl_owner:ape_etl_writer:SELECT:f', 'ingestion_batch_log:ape_ddl_owner:ape_etl_writer:UPDATE:f'
    ];
    v_actual_stg_seq_acl        TEXT[];
    v_expected_stg_seq_acl      TEXT[] := ARRAY[
        'ape_ddl_owner:ape_ddl_owner:SELECT:f', 'ape_ddl_owner:ape_ddl_owner:UPDATE:f',
        'ape_ddl_owner:ape_ddl_owner:USAGE:f', 'ape_ddl_owner:ape_etl_writer:SELECT:f',
        'ape_ddl_owner:ape_etl_writer:USAGE:f'
    ];
    v_actual_stg_fn_acls        TEXT[];
    v_expected_stg_fn_acls      TEXT[] := ARRAY[
        'fn_enforce_batch_lifecycle:ape_ddl_owner:ape_ddl_owner:EXECUTE:f', 'fn_enforce_batch_lifecycle:ape_ddl_owner:ape_etl_writer:EXECUTE:f',
        'fn_enforce_quarantine_guards:ape_ddl_owner:ape_ddl_owner:EXECUTE:f', 'fn_enforce_quarantine_guards:ape_ddl_owner:ape_etl_writer:EXECUTE:f',
        'fn_prevent_audit_delete:ape_ddl_owner:ape_ddl_owner:EXECUTE:f', 'fn_prevent_audit_delete:ape_ddl_owner:ape_etl_writer:EXECUTE:f',
        'fn_set_updated_at:ape_ddl_owner:ape_ddl_owner:EXECUTE:f', 'fn_set_updated_at:ape_ddl_owner:ape_etl_writer:EXECUTE:f'
    ];
    v_stray_def_acl_cnt         INT;
    v_def_acl_f_cnt             INT;
    v_actual_def_acls           TEXT[];
    v_expected_def_acls         TEXT[] := ARRAY[
        'S:ape_ddl_owner:ape_ddl_owner:SELECT:f', 'S:ape_ddl_owner:ape_ddl_owner:UPDATE:f',
        'S:ape_ddl_owner:ape_ddl_owner:USAGE:f', 'f:ape_ddl_owner:ape_ddl_owner:EXECUTE:f',
        'r:ape_ddl_owner:ape_ddl_owner:DELETE:f', 'r:ape_ddl_owner:ape_ddl_owner:INSERT:f',
        'r:ape_ddl_owner:ape_ddl_owner:REFERENCES:f', 'r:ape_ddl_owner:ape_ddl_owner:SELECT:f',
        'r:ape_ddl_owner:ape_ddl_owner:TRIGGER:f', 'r:ape_ddl_owner:ape_ddl_owner:TRUNCATE:f',
        'r:ape_ddl_owner:ape_ddl_owner:UPDATE:f'
    ];
    v_actual_ape_ns_nonowner    TEXT[];
    v_expected_ape_ns_nonowner  TEXT[] := ARRAY[
        'OWNER:ape_bi_reader:USAGE:f',
        'OWNER:ape_ddl_owner:USAGE:f',
        'OWNER:ape_etl_writer:USAGE:f'
    ];
    v_actual_ape_rel_nonowner   TEXT[];
    v_expected_ape_rel_nonowner TEXT[] := ARRAY[
        'amc_contracts:OWNER:ape_ddl_owner:SELECT:f', 'amc_contracts:OWNER:ape_etl_writer:INSERT:f',
        'amc_contracts:OWNER:ape_etl_writer:SELECT:f', 'amc_contracts:OWNER:ape_etl_writer:UPDATE:f',
        'customer_reference:OWNER:ape_bi_reader:SELECT:f', 'customer_reference:OWNER:ape_ddl_owner:SELECT:f',
        'customer_reference:OWNER:ape_etl_writer:INSERT:f', 'customer_reference:OWNER:ape_etl_writer:SELECT:f',
        'customer_reference:OWNER:ape_etl_writer:UPDATE:f', 'engineer_reference:OWNER:ape_ddl_owner:SELECT:f',
        'engineer_reference:OWNER:ape_etl_writer:INSERT:f', 'engineer_reference:OWNER:ape_etl_writer:SELECT:f',
        'engineer_reference:OWNER:ape_etl_writer:UPDATE:f', 'equipment_master:OWNER:ape_bi_reader:SELECT:f',
        'equipment_master:OWNER:ape_ddl_owner:SELECT:f', 'equipment_master:OWNER:ape_etl_writer:INSERT:f',
        'equipment_master:OWNER:ape_etl_writer:SELECT:f', 'equipment_master:OWNER:ape_etl_writer:UPDATE:f',
        'ref_amc_contract_types:OWNER:ape_bi_reader:SELECT:f', 'ref_amc_contract_types:OWNER:ape_ddl_owner:SELECT:f',
        'ref_amc_contract_types:OWNER:ape_etl_writer:SELECT:f', 'ref_client_segments:OWNER:ape_bi_reader:SELECT:f',
        'ref_client_segments:OWNER:ape_ddl_owner:SELECT:f', 'ref_client_segments:OWNER:ape_etl_writer:SELECT:f',
        'ref_failure_modes:OWNER:ape_bi_reader:SELECT:f', 'ref_failure_modes:OWNER:ape_ddl_owner:SELECT:f',
        'ref_failure_modes:OWNER:ape_etl_writer:SELECT:f', 'ref_part_categories:OWNER:ape_bi_reader:SELECT:f',
        'ref_part_categories:OWNER:ape_ddl_owner:SELECT:f', 'ref_part_categories:OWNER:ape_etl_writer:SELECT:f',
        'ref_ticket_types:OWNER:ape_bi_reader:SELECT:f', 'ref_ticket_types:OWNER:ape_ddl_owner:SELECT:f',
        'ref_ticket_types:OWNER:ape_etl_writer:SELECT:f', 'service_assignments:OWNER:ape_ddl_owner:SELECT:f',
        'service_assignments:OWNER:ape_etl_writer:INSERT:f', 'service_assignments:OWNER:ape_etl_writer:SELECT:f',
        'service_assignments:OWNER:ape_etl_writer:UPDATE:f', 'service_tickets:OWNER:ape_ddl_owner:SELECT:f',
        'service_tickets:OWNER:ape_etl_writer:INSERT:f', 'service_tickets:OWNER:ape_etl_writer:SELECT:f',
        'service_tickets:OWNER:ape_etl_writer:UPDATE:f', 'spare_parts_master:OWNER:ape_ddl_owner:SELECT:f',
        'spare_parts_master:OWNER:ape_etl_writer:INSERT:f', 'spare_parts_master:OWNER:ape_etl_writer:SELECT:f',
        'spare_parts_master:OWNER:ape_etl_writer:UPDATE:f', 'spare_parts_usage:OWNER:ape_ddl_owner:SELECT:f',
        'spare_parts_usage:OWNER:ape_etl_writer:INSERT:f', 'spare_parts_usage:OWNER:ape_etl_writer:SELECT:f',
        'spare_parts_usage:OWNER:ape_etl_writer:UPDATE:f', 'v_equipment_amc_status:OWNER:ape_bi_reader:SELECT:f',
        'v_equipment_amc_status:OWNER:ape_ddl_owner:SELECT:f', 'v_equipment_amc_status:OWNER:ape_etl_writer:SELECT:f',
        'v_ticket_cost_summary:OWNER:ape_bi_reader:SELECT:f', 'v_ticket_cost_summary:OWNER:ape_ddl_owner:SELECT:f',
        'v_ticket_cost_summary:OWNER:ape_etl_writer:SELECT:f', 'warranty_reference:OWNER:ape_ddl_owner:SELECT:f',
        'warranty_reference:OWNER:ape_etl_writer:INSERT:f', 'warranty_reference:OWNER:ape_etl_writer:SELECT:f',
        'warranty_reference:OWNER:ape_etl_writer:UPDATE:f'
    ];
    v_actual_ape_seq_nonowner   TEXT[];
    v_expected_ape_seq_nonowner TEXT[] := ARRAY[
        'service_assignments_assignment_id_seq:OWNER:ape_etl_writer:SELECT:f', 'service_assignments_assignment_id_seq:OWNER:ape_etl_writer:USAGE:f',
        'spare_parts_usage_usage_id_seq:OWNER:ape_etl_writer:SELECT:f', 'spare_parts_usage_usage_id_seq:OWNER:ape_etl_writer:USAGE:f'
    ];
    v_actual_ape_fn_acl         TEXT[];
    v_expected_ape_fn_acl       TEXT[] := ARRAY['OWNER:OWNER:EXECUTE:f'];
    v_ape_owner_acl_ok          BOOLEAN;
BEGIN
    -- -------------------------------------------------------------------------
    -- SECTION 1: EXACT DEFINITION-LEVEL & ACL PREFLIGHT VALIDATION
    -- -------------------------------------------------------------------------
    v_scs := pg_catalog.current_setting('standard_conforming_strings');
    IF v_scs <> 'on' THEN
        RAISE EXCEPTION 'DRIFT_ABORT: standard_conforming_strings must be on, got %', v_scs;
    END IF;

    SELECT n.oid, n.nspowner
    INTO v_ape_ns_oid, v_ape_owner
    FROM pg_catalog.pg_namespace n
    WHERE n.nspname = 'ape_service';

    IF v_ape_ns_oid IS NULL THEN
        RAISE EXCEPTION 'DRIFT_ABORT: ape_service schema missing (deploy Database_Schema.sql v2.0 first)';
    END IF;

    SELECT COUNT(*) INTO v_ape_tbl_cnt
    FROM pg_catalog.pg_class c
    WHERE c.relnamespace = v_ape_ns_oid AND c.relkind IN ('r', 'p') AND c.relowner = v_ape_owner;

    SELECT COUNT(*) INTO v_ape_view_cnt
    FROM pg_catalog.pg_class c
    WHERE c.relnamespace = v_ape_ns_oid AND c.relkind = 'v' AND c.relowner = v_ape_owner;

    SELECT COUNT(*) INTO v_ape_seq_cnt
    FROM pg_catalog.pg_class c
    WHERE c.relnamespace = v_ape_ns_oid AND c.relkind = 'S' AND c.relowner = v_ape_owner;

    SELECT COUNT(*),
           COALESCE(BOOL_AND(
               p.proowner = v_ape_owner
               AND p.prosecdef = false
               AND p.pronargs = 0
           ), FALSE),
           COALESCE(BOOL_AND(p.proacl IS NULL), FALSE)
    INTO v_ape_fn_cnt, v_ape_fn_ok, v_ape_fn_acl_is_null
    FROM pg_catalog.pg_proc p
    WHERE p.pronamespace = v_ape_ns_oid AND p.proname = 'fn_set_updated_at';

    SELECT COUNT(*) INTO v_ape_stray_fn_cnt
    FROM pg_catalog.pg_proc p
    WHERE p.pronamespace = v_ape_ns_oid AND p.proname <> 'fn_set_updated_at';

    SELECT COUNT(*) INTO v_ape_def_acl_cnt
    FROM pg_catalog.pg_default_acl d
    WHERE d.defaclnamespace = v_ape_ns_oid;

    IF v_ape_tbl_cnt <> 14 OR v_ape_view_cnt <> 2 OR v_ape_seq_cnt <> 2
       OR v_ape_fn_cnt <> 1 OR NOT v_ape_fn_ok OR v_ape_stray_fn_cnt <> 0 OR v_ape_def_acl_cnt <> 0 THEN
        RAISE EXCEPTION 'DRIFT_ABORT: ape_service baseline altered (tbl=%, view=%, seq=%, fn=%, stray_fn=%, fn_ok=%, defacl=%)',
            v_ape_tbl_cnt, v_ape_view_cnt, v_ape_seq_cnt, v_ape_fn_cnt, v_ape_stray_fn_cnt, v_ape_fn_ok, v_ape_def_acl_cnt;
    END IF;

    SELECT (
        NOT EXISTS (
            SELECT 1 FROM pg_catalog.pg_namespace n
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(n.nspacl, pg_catalog.acldefault('n', n.nspowner))) a
            WHERE n.oid = v_ape_ns_oid AND a.grantee = v_ape_owner AND (a.grantor <> v_ape_owner OR a.is_grantable)
        )
        AND (
            SELECT COUNT(*) FROM pg_catalog.pg_namespace n
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(n.nspacl, pg_catalog.acldefault('n', n.nspowner))) a
            WHERE n.oid = v_ape_ns_oid AND a.grantee = v_ape_owner
        ) = 2
        AND (
            SELECT COUNT(*) FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('r', c.relowner))) a
            WHERE c.relnamespace = v_ape_ns_oid AND c.relkind IN ('r', 'p', 'v')
              AND a.grantee = v_ape_owner AND a.grantor = v_ape_owner AND NOT a.is_grantable
        ) = 112
        AND (
            SELECT COUNT(*) FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('s', c.relowner))) a
            WHERE c.relnamespace = v_ape_ns_oid AND c.relkind = 'S'
              AND a.grantee = v_ape_owner AND a.grantor = v_ape_owner AND NOT a.is_grantable
        ) = 6
    ) INTO v_ape_owner_acl_ok;

    IF NOT COALESCE(v_ape_owner_acl_ok, FALSE) THEN
        RAISE EXCEPTION 'DRIFT_ABORT: ape_service owner ACL baseline altered';
    END IF;

    SELECT COUNT(*) INTO v_role_cnt
    FROM pg_catalog.pg_roles
    WHERE rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader');

    SELECT n.oid INTO v_stg_ns_oid
    FROM pg_catalog.pg_namespace n
    WHERE n.nspname = 'staging';

    IF v_role_cnt = 0 AND v_stg_ns_oid IS NULL THEN
        SELECT COUNT(*) INTO v_ape_pre_bad_acl_cnt
        FROM (
            SELECT 1 FROM pg_catalog.pg_namespace n
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(n.nspacl, pg_catalog.acldefault('n', n.nspowner))) a
            WHERE n.oid = v_ape_ns_oid AND (a.grantee = 0 OR a.grantee <> v_ape_owner OR a.is_grantable)
            UNION ALL
            SELECT 1 FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('r', c.relowner))) a
            WHERE c.relnamespace = v_ape_ns_oid AND c.relkind IN ('r', 'p', 'v')
              AND (a.grantee = 0 OR a.grantee <> v_ape_owner OR a.is_grantable)
            UNION ALL
            SELECT 1 FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('s', c.relowner))) a
            WHERE c.relnamespace = v_ape_ns_oid AND c.relkind = 'S'
              AND (a.grantee = 0 OR a.grantee <> v_ape_owner OR a.is_grantable)
        ) pre;

        IF v_ape_pre_bad_acl_cnt <> 0 THEN
            RAISE EXCEPTION 'DRIFT_ABORT: unexpected PUBLIC or non-owner grants on ape_service before CLEAN_INSTALL (%)',
                v_ape_pre_bad_acl_cnt;
        END IF;

        IF NOT v_ape_fn_acl_is_null THEN
            RAISE EXCEPTION 'DRIFT_ABORT: ape_service.fn_set_updated_at pre-install baseline altered (expected NULL proacl before CLEAN_INSTALL)';
        END IF;

        v_mode := 'CLEAN_INSTALL';
    ELSIF v_role_cnt <> 3 OR v_stg_ns_oid IS NULL THEN
        RAISE EXCEPTION 'DRIFT_ABORT: partial Slice 2 installation state (roles=%, staging_schema_exists=%)',
            v_role_cnt, (v_stg_ns_oid IS NOT NULL);
    ELSE
        SELECT COUNT(*) INTO v_bad_role_cnt
        FROM pg_catalog.pg_roles
        WHERE rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader')
          AND (rolcanlogin OR rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls);

        SELECT COUNT(*) INTO v_auth_member_cnt
        FROM pg_catalog.pg_auth_members m
        JOIN pg_catalog.pg_roles r1 ON r1.oid = m.member
        JOIN pg_catalog.pg_roles r2 ON r2.oid = m.roleid
        LEFT JOIN pg_catalog.pg_roles r3 ON r3.oid = m.grantor
        WHERE r1.rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader')
           OR r2.rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader')
           OR r3.rolname IN ('ape_ddl_owner', 'ape_etl_writer', 'ape_bi_reader');

        IF v_bad_role_cnt <> 0 OR v_auth_member_cnt <> 0 THEN
            RAISE EXCEPTION 'DRIFT_ABORT: role attributes (%) or dev pg_auth_members (%) drifted',
                v_bad_role_cnt, v_auth_member_cnt;
        END IF;

        SELECT oid INTO v_ddl_owner_oid  FROM pg_catalog.pg_roles WHERE rolname = 'ape_ddl_owner';
        SELECT oid INTO v_etl_writer_oid FROM pg_catalog.pg_roles WHERE rolname = 'ape_etl_writer';
        SELECT oid INTO v_bi_reader_oid  FROM pg_catalog.pg_roles WHERE rolname = 'ape_bi_reader';

        SELECT (n.nspowner = v_ddl_owner_oid) INTO v_stg_owner_ok
        FROM pg_catalog.pg_namespace n WHERE n.oid = v_stg_ns_oid;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_stg_ns_acl
        FROM (
            SELECT
                pg_catalog.pg_get_userbyid(a.grantor) || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' ||
                CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_namespace n
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(n.nspacl, pg_catalog.acldefault('n', n.nspowner))) a
            WHERE n.oid = v_stg_ns_oid
        ) s;

        IF NOT COALESCE(v_stg_owner_ok, FALSE) OR v_actual_stg_ns_acl IS DISTINCT FROM v_expected_stg_ns_acl THEN
            RAISE EXCEPTION 'DRIFT_ABORT: staging schema owner or exact ACL drifted';
        END IF;

        SELECT COUNT(*) INTO v_stray_rel_cnt
        FROM pg_catalog.pg_class c
        WHERE c.relnamespace = v_stg_ns_oid
          AND c.relkind IN ('r', 'p', 'v', 'm', 'f', 'S', 'i', 'I')
          AND c.relname NOT IN (
              'ingestion_batch_log', 'dq_quarantine', 'dq_quarantine_quarantine_id_seq',
              'ingestion_batch_log_pkey', 'uq_stg_committed_dataset_sha256',
              'idx_stg_batch_dataset_status', 'idx_stg_batch_received_at',
              'dq_quarantine_pkey', 'uq_dq_quarantine_batch_row_rule',
              'idx_stg_quarantine_batch_status', 'idx_stg_quarantine_dataset_row',
              'idx_stg_quarantine_rule_id'
          );

        SELECT COUNT(*) INTO v_stray_fn_cnt
        FROM pg_catalog.pg_proc p
        WHERE p.pronamespace = v_stg_ns_oid
          AND p.proname NOT IN (
              'fn_set_updated_at', 'fn_enforce_batch_lifecycle',
              'fn_enforce_quarantine_guards', 'fn_prevent_audit_delete'
          );

        IF v_stray_rel_cnt <> 0 OR v_stray_fn_cnt <> 0 THEN
            RAISE EXCEPTION 'DRIFT_ABORT: unexpected objects found in staging (rel=%, fn=%)',
                v_stray_rel_cnt, v_stray_fn_cnt;
        END IF;

        v_batch_oid := pg_catalog.to_regclass('staging.ingestion_batch_log');
        v_quar_oid  := pg_catalog.to_regclass('staging.dq_quarantine');
        v_seq_oid   := pg_catalog.to_regclass('staging.dq_quarantine_quarantine_id_seq');

        IF v_batch_oid IS NULL OR v_quar_oid IS NULL OR v_seq_oid IS NULL THEN
            RAISE EXCEPTION 'DRIFT_ABORT: required staging relation missing';
        END IF;

        IF EXISTS (
            SELECT 1 FROM pg_catalog.pg_class c
            WHERE (c.oid IN (v_batch_oid, v_quar_oid) AND (c.relowner <> v_ddl_owner_oid OR c.relkind <> 'r'))
               OR (c.oid = v_seq_oid AND (c.relowner <> v_ddl_owner_oid OR c.relkind <> 'S'))
        ) THEN
            RAISE EXCEPTION 'DRIFT_ABORT: staging table or sequence ownership or relkind mismatch';
        END IF;

        SELECT COUNT(*) INTO v_dropped_col_cnt
        FROM pg_catalog.pg_attribute a
        WHERE a.attrelid IN (v_batch_oid, v_quar_oid)
          AND (a.attisdropped OR a.attidentity <> '' OR a.attgenerated <> '');

        IF v_dropped_col_cnt <> 0 THEN
            RAISE EXCEPTION 'DRIFT_ABORT: dropped/identity/generated columns drifted in staging (%)', v_dropped_col_cnt;
        END IF;

        SELECT pg_catalog.array_agg(
            a.attnum || ':' || a.attname || ':' || pg_catalog.format_type(a.atttypid, a.atttypmod) || ':' ||
            CASE WHEN a.attnotnull THEN 't' ELSE 'f' END || ':' ||
            COALESCE(pg_catalog.pg_get_expr(ad.adbin, ad.adrelid), '')
            ORDER BY a.attnum
        ) INTO v_actual_cols_batch
        FROM pg_catalog.pg_attribute a
        LEFT JOIN pg_catalog.pg_attrdef ad ON ad.adrelid = a.attrelid AND ad.adnum = a.attnum
        WHERE a.attrelid = v_batch_oid AND a.attnum > 0 AND NOT a.attisdropped;

        SELECT pg_catalog.array_agg(
            a.attnum || ':' || a.attname || ':' || pg_catalog.format_type(a.atttypid, a.atttypmod) || ':' ||
            CASE WHEN a.attnotnull THEN 't' ELSE 'f' END || ':' ||
            COALESCE(pg_catalog.pg_get_expr(ad.adbin, ad.adrelid), '')
            ORDER BY a.attnum
        ) INTO v_actual_cols_quar
        FROM pg_catalog.pg_attribute a
        LEFT JOIN pg_catalog.pg_attrdef ad ON ad.adrelid = a.attrelid AND ad.adnum = a.attnum
        WHERE a.attrelid = v_quar_oid AND a.attnum > 0 AND NOT a.attisdropped;

        IF v_actual_cols_batch IS DISTINCT FROM v_expected_cols_batch
           OR v_actual_cols_quar IS DISTINCT FROM v_expected_cols_quar THEN
            RAISE EXCEPTION 'DRIFT_ABORT: staging column definitions drifted';
        END IF;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_cons
        FROM (
            SELECT
                tbl_ns.nspname || '.' || tbl.relname || '|' ||
                con.conname || '|' ||
                con.contype::text || '|' ||
                CASE WHEN con.convalidated THEN 't' ELSE 'f' END || '|' ||
                CASE WHEN con.condeferrable THEN 't' ELSE 'f' END || '|' ||
                CASE WHEN con.condeferred THEN 't' ELSE 'f' END || '|' ||
                COALESCE((
                    SELECT pg_catalog.string_agg(a.attname, ',' ORDER BY k.ord)
                    FROM pg_catalog.unnest(con.conkey) WITH ORDINALITY AS k(attnum, ord)
                    JOIN pg_catalog.pg_attribute a ON a.attrelid = con.conrelid AND a.attnum = k.attnum
                ), '') || '|' ||
                COALESCE(ref_ns.nspname || '.' || ref_tbl.relname, '') || '|' ||
                COALESCE((
                    SELECT pg_catalog.string_agg(a.attname, ',' ORDER BY k.ord)
                    FROM pg_catalog.unnest(con.confkey) WITH ORDINALITY AS k(attnum, ord)
                    JOIN pg_catalog.pg_attribute a ON a.attrelid = con.confrelid AND a.attnum = k.attnum
                ), '') || '|' ||
                CASE WHEN con.contype = 'f' THEN con.confupdtype::text ELSE '' END || '|' ||
                CASE WHEN con.contype = 'f' THEN con.confdeltype::text ELSE '' END || '|' ||
                CASE WHEN con.contype = 'f' THEN con.confmatchtype::text ELSE '' END || '|' ||
                pg_catalog.regexp_replace(pg_catalog.pg_get_constraintdef(con.oid, false), '[[:space:]]+', ' ', 'g') AS entry
            FROM pg_catalog.pg_constraint con
            JOIN pg_catalog.pg_class tbl ON tbl.oid = con.conrelid
            JOIN pg_catalog.pg_namespace tbl_ns ON tbl_ns.oid = tbl.relnamespace
            LEFT JOIN pg_catalog.pg_class ref_tbl ON ref_tbl.oid = con.confrelid
            LEFT JOIN pg_catalog.pg_namespace ref_ns ON ref_ns.oid = ref_tbl.relnamespace
            WHERE con.connamespace = v_stg_ns_oid
        ) s;

        IF v_actual_cons IS DISTINCT FROM v_expected_cons THEN
            RAISE EXCEPTION 'DRIFT_ABORT: exact staging constraint definitions or metadata drifted';
        END IF;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_idxs
        FROM (
            SELECT
                tbl_ns.nspname || '.' || tbl.relname || '|' ||
                cls.relname || '|' ||
                am.amname || '|' ||
                CASE WHEN ix.indisunique THEN 't' ELSE 'f' END || '|' ||
                CASE WHEN ix.indisprimary THEN 't' ELSE 'f' END || '|' ||
                CASE WHEN ix.indisvalid THEN 't' ELSE 'f' END || '|' ||
                CASE WHEN ix.indisready THEN 't' ELSE 'f' END || '|' ||
                CASE WHEN ix.indislive THEN 't' ELSE 'f' END || '|' ||
                ix.indnatts || '|' ||
                ix.indnkeyatts || '|' ||
                COALESCE((
                    SELECT pg_catalog.string_agg(
                        COALESCE(a.attname, pg_catalog.pg_get_indexdef(ix.indexrelid, k.ord::int, true)) || ':' ||
                        CASE WHEN (o.opt & 1) = 1 THEN 'DESC' ELSE 'ASC' END || ':' ||
                        CASE WHEN (o.opt & 2) = 2 THEN 'NULLS_FIRST' ELSE 'NULLS_LAST' END,
                        ',' ORDER BY k.ord
                    )
                    FROM pg_catalog.unnest(ix.indkey) WITH ORDINALITY AS k(attnum, ord)
                    JOIN pg_catalog.unnest(ix.indoption) WITH ORDINALITY AS o(opt, ord) ON o.ord = k.ord
                    LEFT JOIN pg_catalog.pg_attribute a ON a.attrelid = ix.indrelid AND a.attnum = k.attnum AND k.attnum > 0
                    WHERE k.ord <= ix.indnkeyatts
                ), '') || '|' ||
                COALESCE((
                    SELECT pg_catalog.string_agg(a.attname, ',' ORDER BY k.ord)
                    FROM pg_catalog.unnest(ix.indkey) WITH ORDINALITY AS k(attnum, ord)
                    JOIN pg_catalog.pg_attribute a ON a.attrelid = ix.indrelid AND a.attnum = k.attnum
                    WHERE k.ord > ix.indnkeyatts
                ), '') || '|' ||
                COALESCE(pg_catalog.pg_get_expr(ix.indexprs, ix.indrelid), '') || '|' ||
                COALESCE(pg_catalog.pg_get_expr(ix.indpred, ix.indrelid), '') || '|' ||
                pg_catalog.btrim(pg_catalog.regexp_replace(pg_catalog.pg_get_indexdef(ix.indexrelid), '[[:space:]]+', ' ', 'g')) AS entry
            FROM pg_catalog.pg_index ix
            JOIN pg_catalog.pg_class cls ON cls.oid = ix.indexrelid
            JOIN pg_catalog.pg_class tbl ON tbl.oid = ix.indrelid
            JOIN pg_catalog.pg_namespace tbl_ns ON tbl_ns.oid = tbl.relnamespace
            JOIN pg_catalog.pg_am am ON am.oid = cls.relam
            WHERE tbl.relnamespace = v_stg_ns_oid
        ) s;

        IF v_actual_idxs IS DISTINCT FROM v_expected_idxs THEN
            RAISE EXCEPTION 'DRIFT_ABORT: exact staging index definitions, options, or predicates drifted';
        END IF;

        SELECT EXISTS (
            SELECT 1
            FROM pg_catalog.pg_sequences s
            WHERE s.schemaname = 'staging'
              AND s.sequencename = 'dq_quarantine_quarantine_id_seq'
              AND s.sequenceowner = 'ape_ddl_owner'
              AND pg_catalog.format_type(s.data_type, NULL) = 'bigint'
              AND s.start_value = 1
              AND s.min_value = 1
              AND s.increment_by = 1
              AND NOT s.cycle
              AND s.cache_size = 1
        ) INTO v_seq_ok;

        SELECT EXISTS (
            SELECT 1 FROM pg_catalog.pg_depend d
            WHERE d.classid = 'pg_catalog.pg_class'::regclass AND d.objid = v_seq_oid
              AND d.refclassid = 'pg_catalog.pg_class'::regclass AND d.refobjid = v_quar_oid
              AND d.refobjsubid = 1 AND d.deptype IN ('a', 'i')
        ) INTO v_seq_dep_ok;

        IF NOT v_seq_ok OR NOT v_seq_dep_ok THEN
            RAISE EXCEPTION 'DRIFT_ABORT: staging sequence configuration or ownership dependency drifted';
        END IF;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_fn_meta
        FROM (
            SELECT
                p.proname || ':' || p.prokind::text || ':' || p.pronargs || ':' ||
                pg_catalog.oidvectortypes(p.proargtypes) || ':' ||
                CASE WHEN p.proallargtypes IS NULL AND p.proargmodes IS NULL THEN '' ELSE 'ALLARGS' END || ':' ||
                pg_catalog.format_type(p.prorettype, NULL) || ':' ||
                CASE WHEN p.proretset THEN 't' ELSE 'f' END || ':' ||
                l.lanname || ':' ||
                pg_catalog.pg_get_userbyid(p.proowner) || ':' ||
                CASE WHEN p.prosecdef THEN 't' ELSE 'f' END || ':' ||
                p.provolatile::text || ':' || p.proparallel::text || ':' ||
                CASE WHEN p.proisstrict THEN 't' ELSE 'f' END || ':' ||
                COALESCE(pg_catalog.array_to_string(p.proconfig, ','), '') AS entry
            FROM pg_catalog.pg_proc p
            JOIN pg_catalog.pg_language l ON l.oid = p.prolang
            WHERE p.pronamespace = v_stg_ns_oid
        ) s;

        SELECT COUNT(*) INTO v_fn_body_exact_cnt
        FROM pg_catalog.pg_proc p
        JOIN (
            VALUES
                ('fn_enforce_batch_lifecycle',   c_body_batch_lifecycle),
                ('fn_enforce_quarantine_guards', c_body_quar_guards),
                ('fn_prevent_audit_delete',      c_body_prevent_delete),
                ('fn_set_updated_at',            c_body_set_updated_at)
        ) AS exp(proname, exp_body)
          ON exp.proname = p.proname
        WHERE p.pronamespace = v_stg_ns_oid
          AND p.prosrc = exp.exp_body
          AND pg_catalog.btrim(pg_catalog.regexp_replace(pg_catalog.pg_get_functiondef(p.oid), '[[:space:]]+', ' ', 'g')) =
              pg_catalog.btrim(pg_catalog.regexp_replace(
                  'CREATE OR REPLACE FUNCTION staging.' || exp.proname ||
                  '() RETURNS trigger LANGUAGE plpgsql AS $function$' || exp.exp_body || '$function$',
                  '[[:space:]]+', ' ', 'g'
              ));

        IF v_actual_fn_meta IS DISTINCT FROM v_expected_fn_meta OR v_fn_body_exact_cnt <> 4 THEN
            RAISE EXCEPTION 'DRIFT_ABORT: exact staging function attributes or complete bodies drifted (matched=%)',
                v_fn_body_exact_cnt;
        END IF;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_trgs
        FROM (
            SELECT
                t.tgname || '|' || c_ns.nspname || '.' || c.relname || '|' ||
                t.tgtype || '|' || t.tgenabled::text || '|' || p.proname || '|' ||
                pg_catalog.btrim(pg_catalog.regexp_replace(pg_catalog.pg_get_triggerdef(t.oid), '[[:space:]]+', ' ', 'g')) AS entry
            FROM pg_catalog.pg_trigger t
            JOIN pg_catalog.pg_class c ON c.oid = t.tgrelid
            JOIN pg_catalog.pg_namespace c_ns ON c_ns.oid = c.relnamespace
            JOIN pg_catalog.pg_proc p ON p.oid = t.tgfoid
            WHERE c.relnamespace = v_stg_ns_oid AND NOT t.tgisinternal
        ) s;

        IF v_actual_trgs IS DISTINCT FROM v_expected_trgs THEN
            RAISE EXCEPTION 'DRIFT_ABORT: exact staging trigger definitions or enabled states drifted';
        END IF;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_stg_tbl_acls
        FROM (
            SELECT
                c.relname || ':' || pg_catalog.pg_get_userbyid(a.grantor) || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('r', c.relowner))) a
            WHERE c.oid IN (v_batch_oid, v_quar_oid)
        ) s;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_stg_seq_acl
        FROM (
            SELECT
                pg_catalog.pg_get_userbyid(a.grantor) || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('s', c.relowner))) a
            WHERE c.oid = v_seq_oid
        ) s;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_stg_fn_acls
        FROM (
            SELECT
                p.proname || ':' || pg_catalog.pg_get_userbyid(a.grantor) || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_proc p
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(p.proacl, pg_catalog.acldefault('f', p.proowner))) a
            WHERE p.pronamespace = v_stg_ns_oid
        ) s;

        SELECT COUNT(*) INTO v_stray_def_acl_cnt
        FROM pg_catalog.pg_default_acl d
        WHERE d.defaclnamespace = v_stg_ns_oid
           OR (d.defaclnamespace = 0 AND d.defaclrole = v_ddl_owner_oid AND d.defaclobjtype <> 'f');

        SELECT COUNT(*) INTO v_def_acl_f_cnt
        FROM pg_catalog.pg_default_acl d
        WHERE d.defaclnamespace = 0
          AND d.defaclrole = v_ddl_owner_oid
          AND d.defaclobjtype = 'f';

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_def_acls
        FROM (
            SELECT
                t.def_type || ':' || pg_catalog.pg_get_userbyid(a.grantor) || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM (VALUES ('r', 'r'::"char", v_stg_ns_oid), ('S', 's'::"char", v_stg_ns_oid), ('f', 'f'::"char", 0::oid)) AS t(def_type, acl_type, ns_oid)
            CROSS JOIN LATERAL pg_catalog.aclexplode(
                COALESCE(
                    (SELECT d.defaclacl
                     FROM pg_catalog.pg_default_acl d
                     WHERE d.defaclrole = v_ddl_owner_oid
                       AND d.defaclnamespace = t.ns_oid
                       AND d.defaclobjtype = t.def_type::"char"),
                    pg_catalog.acldefault(t.acl_type, v_ddl_owner_oid)
                )
            ) a
        ) s;

        IF v_actual_stg_tbl_acls IS DISTINCT FROM v_expected_stg_tbl_acls
           OR v_actual_stg_seq_acl IS DISTINCT FROM v_expected_stg_seq_acl
           OR v_actual_stg_fn_acls IS DISTINCT FROM v_expected_stg_fn_acls
           OR v_stray_def_acl_cnt <> 0
           OR v_def_acl_f_cnt <> 1
           OR v_actual_def_acls IS DISTINCT FROM v_expected_def_acls THEN
            RAISE EXCEPTION 'DRIFT_ABORT: exact staging object ACLs or default ACLs drifted';
        END IF;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_ape_ns_nonowner
        FROM (
            SELECT
                CASE WHEN a.grantor = v_ape_owner THEN 'OWNER' ELSE pg_catalog.pg_get_userbyid(a.grantor) END || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_namespace n
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(n.nspacl, pg_catalog.acldefault('n', n.nspowner))) a
            WHERE n.oid = v_ape_ns_oid AND a.grantee <> v_ape_owner
        ) s;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_ape_rel_nonowner
        FROM (
            SELECT
                c.relname || ':' ||
                CASE WHEN a.grantor = v_ape_owner THEN 'OWNER' ELSE pg_catalog.pg_get_userbyid(a.grantor) END || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('r', c.relowner))) a
            WHERE c.relnamespace = v_ape_ns_oid AND c.relkind IN ('r', 'p', 'v') AND a.grantee <> v_ape_owner
        ) s;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_ape_seq_nonowner
        FROM (
            SELECT
                c.relname || ':' ||
                CASE WHEN a.grantor = v_ape_owner THEN 'OWNER' ELSE pg_catalog.pg_get_userbyid(a.grantor) END || ':' ||
                CASE WHEN a.grantee = 0 THEN 'PUBLIC' ELSE pg_catalog.pg_get_userbyid(a.grantee) END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_class c
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(c.relacl, pg_catalog.acldefault('s', c.relowner))) a
            WHERE c.relnamespace = v_ape_ns_oid AND c.relkind = 'S' AND a.grantee <> v_ape_owner
        ) s;

        IF v_actual_ape_ns_nonowner IS DISTINCT FROM v_expected_ape_ns_nonowner
           OR v_actual_ape_rel_nonowner IS DISTINCT FROM v_expected_ape_rel_nonowner
           OR v_actual_ape_seq_nonowner IS DISTINCT FROM v_expected_ape_seq_nonowner THEN
            RAISE EXCEPTION 'DRIFT_ABORT: ape_service additive grants exceed or deviate from approved Slice 2 whitelist';
        END IF;

        SELECT pg_catalog.array_agg(s.entry ORDER BY s.entry COLLATE "C")
        INTO v_actual_ape_fn_acl
        FROM (
            SELECT
                CASE WHEN a.grantor = v_ape_owner THEN 'OWNER' ELSE pg_catalog.pg_get_userbyid(a.grantor) END || ':' ||
                CASE
                    WHEN a.grantee = v_ape_owner THEN 'OWNER'
                    WHEN a.grantee = 0 THEN 'PUBLIC'
                    ELSE pg_catalog.pg_get_userbyid(a.grantee)
                END || ':' ||
                a.privilege_type || ':' || CASE WHEN a.is_grantable THEN 't' ELSE 'f' END AS entry
            FROM pg_catalog.pg_proc p
            CROSS JOIN LATERAL pg_catalog.aclexplode(COALESCE(p.proacl, pg_catalog.acldefault('f', p.proowner))) a
            WHERE p.pronamespace = v_ape_ns_oid AND p.proname = 'fn_set_updated_at'
        ) s;

        IF v_ape_fn_acl_is_null OR v_actual_ape_fn_acl IS DISTINCT FROM v_expected_ape_fn_acl THEN
            RAISE EXCEPTION 'DRIFT_ABORT: ape_service.fn_set_updated_at ACL drifted from owner-only least privilege (proacl_null=%, acl=%)',
                v_ape_fn_acl_is_null, v_actual_ape_fn_acl;
        END IF;

        v_mode := 'IDENTICAL_RERUN';
        RAISE NOTICE 'IDENTICAL_RERUN: All Slice 2 roles, objects, definitions, and exact ACLs verified; 0 mutations applied.';
        RETURN;
    END IF;

    -- -------------------------------------------------------------------------
    -- SECTION 2: CLEAN_INSTALL EXECUTION BRANCH (REACHED ONLY IN CLEAN_INSTALL)
    -- -------------------------------------------------------------------------
    CREATE ROLE ape_ddl_owner  NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
    CREATE ROLE ape_etl_writer NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
    CREATE ROLE ape_bi_reader  NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;

    CREATE SCHEMA staging AUTHORIZATION ape_ddl_owner;

    SET LOCAL ROLE ape_ddl_owner;

    REVOKE ALL ON SCHEMA staging FROM PUBLIC;

    EXECUTE $ddl$
    CREATE TABLE staging.ingestion_batch_log (
        batch_id                    VARCHAR(40)  PRIMARY KEY,
        source_dataset_id           VARCHAR(20)  NOT NULL,
        target_entity_code          VARCHAR(10)  NOT NULL DEFAULT 'APE',
        source_system_tag           VARCHAR(60)  NOT NULL DEFAULT 'UNKNOWN_MC03',
        original_filename           VARCHAR(255) NOT NULL,
        raw_storage_relpath         VARCHAR(300) NOT NULL,
        sha256_checksum             CHAR(64)     NOT NULL,
        mc06_release_ref            VARCHAR(120) NOT NULL,
        pii_scan_status             VARCHAR(30)  NOT NULL DEFAULT 'PENDING',
        source_row_count            INTEGER      NOT NULL DEFAULT 0,
        accepted_inserted_count     INTEGER      NOT NULL DEFAULT 0,
        accepted_updated_count      INTEGER      NOT NULL DEFAULT 0,
        quarantined_row_count       INTEGER      NOT NULL DEFAULT 0,
        batch_status                VARCHAR(30)  NOT NULL DEFAULT 'RECEIVED',
        parent_reprocess_batch_id   VARCHAR(40)  CONSTRAINT fk_stg_batch_parent_reprocess
                                                 REFERENCES staging.ingestion_batch_log(batch_id) ON DELETE RESTRICT,
        operator_role               VARCHAR(63)  NOT NULL DEFAULT CURRENT_USER,
        received_at                 TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
        committed_at                TIMESTAMPTZ,
        rolled_back_at              TIMESTAMPTZ,
        updated_at                  TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
        notes                       TEXT,
        CONSTRAINT chk_stg_batch_id_format CHECK (
            batch_id ~ '^BATCH_[0-9]{8}_[0-9]{3,}$'
            AND batch_id !~ '[[:space:]]'
        ),
        CONSTRAINT chk_stg_batch_dataset_id CHECK (
            source_dataset_id IN ('PM01', 'PM04', 'PM05', 'PM06', 'PM11', 'PM12')
        ),
        CONSTRAINT chk_stg_batch_entity_ape CHECK (
            target_entity_code = 'APE'
        ),
        CONSTRAINT chk_stg_batch_syscode_fmt CHECK (
            source_system_tag ~ '^[A-Z0-9][A-Z0-9_]{2,59}$'
            AND source_system_tag !~ '[[:space:]]'
        ),
        CONSTRAINT chk_stg_batch_filename_fmt CHECK (
            original_filename ~ '^(PM01|PM04|PM05|PM06|PM11|PM12)_BATCH_[0-9]{8}_[0-9]{3,}_[0-9a-f]{8}\.(csv|xlsx|pdf|txt)$'
            AND original_filename !~ '[[:space:]]'
            AND strpos(original_filename, '..') = 0
            AND strpos(original_filename, '/') = 0
            AND strpos(original_filename, chr(92)) = 0
            AND split_part(original_filename, '_', 1) = source_dataset_id
            AND (
                split_part(original_filename, '_', 2) || '_' ||
                split_part(original_filename, '_', 3) || '_' ||
                split_part(original_filename, '_', 4)
            ) = batch_id
            AND LEFT(split_part(original_filename, '_', 5), 8) = LEFT(sha256_checksum, 8)
        ),
        CONSTRAINT chk_stg_batch_rawpath_fmt CHECK (
            raw_storage_relpath ~ '^data/raw/BATCH_[0-9]{8}_[0-9]{3,}/(PM01|PM04|PM05|PM06|PM11|PM12)_BATCH_[0-9]{8}_[0-9]{3,}_[0-9a-f]{8}\.(csv|xlsx|pdf|txt)$'
            AND raw_storage_relpath !~ '[[:space:]]'
            AND raw_storage_relpath !~ '^/'
            AND raw_storage_relpath !~ '^[A-Za-z]:'
            AND strpos(raw_storage_relpath, '..') = 0
            AND strpos(raw_storage_relpath, '//') = 0
            AND strpos(raw_storage_relpath, chr(92)) = 0
            AND raw_storage_relpath = ('data/raw/' || batch_id || '/' || original_filename)
        ),
        CONSTRAINT chk_stg_batch_sha256_hex CHECK (
            sha256_checksum ~ '^[0-9a-f]{64}$'
            AND sha256_checksum !~ '[[:space:]]'
        ),
        CONSTRAINT chk_stg_batch_mc06_fmt CHECK (
            mc06_release_ref ~ '^[A-Z0-9][A-Z0-9_-]{3,119}$'
            AND mc06_release_ref !~ '[[:space:]]'
        ),
        CONSTRAINT chk_stg_batch_pii_status CHECK (
            pii_scan_status IN ('PENDING', 'PASS_ZERO_PII', 'FAIL_PII_REJECTED')
        ),
        CONSTRAINT chk_stg_batch_counts_nonneg CHECK (
            source_row_count >= 0 AND
            accepted_inserted_count >= 0 AND
            accepted_updated_count >= 0 AND
            quarantined_row_count >= 0
        ),
        CONSTRAINT chk_stg_batch_status CHECK (
            batch_status IN ('RECEIVED', 'DRY_RUN_PASS', 'DRY_RUN_FAIL', 'COMMITTED', 'ROLLED_BACK', 'ABORTED')
        ),
        CONSTRAINT chk_stg_batch_no_self_parent CHECK (
            parent_reprocess_batch_id IS NULL OR parent_reprocess_batch_id <> batch_id
        ),
        CONSTRAINT chk_stg_batch_mass_balance CHECK (
            batch_status NOT IN ('DRY_RUN_PASS', 'COMMITTED') OR (
                pii_scan_status = 'PASS_ZERO_PII' AND
                source_row_count = accepted_inserted_count + accepted_updated_count + quarantined_row_count
            )
        ),
        CONSTRAINT chk_stg_batch_timestamps CHECK (
            (committed_at IS NULL OR committed_at >= received_at) AND
            (rolled_back_at IS NULL OR rolled_back_at >= received_at)
        )
    )
    $ddl$;

    EXECUTE $ddl$
    CREATE TABLE staging.dq_quarantine (
        quarantine_id               BIGSERIAL    PRIMARY KEY,
        batch_id                    VARCHAR(40)  NOT NULL CONSTRAINT fk_stg_quar_batch_id
                                                 REFERENCES staging.ingestion_batch_log(batch_id) ON DELETE RESTRICT,
        source_dataset_id           VARCHAR(20)  NOT NULL,
        source_row_num              INTEGER      NOT NULL,
        target_table                VARCHAR(64)  NOT NULL,
        natural_or_surrogate_key    VARCHAR(120),
        rule_id                     VARCHAR(40)  NOT NULL,
        severity                    VARCHAR(20)  NOT NULL DEFAULT 'ERROR',
        error_reason                TEXT         NOT NULL,
        anonymised_payload          JSONB        NOT NULL,
        resolution_status           VARCHAR(30)  NOT NULL DEFAULT 'OPEN',
        resolved_by_batch_id        VARCHAR(40)  CONSTRAINT fk_stg_quar_resolved_by_batch
                                                 REFERENCES staging.ingestion_batch_log(batch_id) ON DELETE RESTRICT,
        quarantined_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
        resolved_at                 TIMESTAMPTZ,
        CONSTRAINT uq_dq_quarantine_batch_row_rule UNIQUE (
            batch_id, source_dataset_id, source_row_num, rule_id
        ),
        CONSTRAINT chk_stg_quar_dataset_id CHECK (
            source_dataset_id IN ('PM01', 'PM04', 'PM05', 'PM06', 'PM11', 'PM12')
        ),
        CONSTRAINT chk_stg_quar_rownum_pos CHECK (
            source_row_num >= 1
        ),
        CONSTRAINT chk_stg_quar_text_nonblank CHECK (
            LENGTH(TRIM(target_table)) > 0 AND
            LENGTH(TRIM(rule_id)) > 0 AND
            LENGTH(TRIM(error_reason)) > 0
        ),
        CONSTRAINT chk_stg_quar_severity CHECK (
            severity IN ('ERROR', 'WARNING', 'PII_BLOCK')
        ),
        CONSTRAINT chk_stg_quar_res_status CHECK (
            resolution_status IN ('OPEN', 'RESOLVED_BY_BATCH', 'WAIVED_BY_SCR', 'DISCARDED')
        ),
        CONSTRAINT chk_stg_quar_resolved_batch_req CHECK (
            resolution_status <> 'RESOLVED_BY_BATCH' OR
            (resolved_by_batch_id IS NOT NULL AND resolved_by_batch_id <> batch_id)
        ),
        CONSTRAINT chk_stg_quar_resolved_ts CHECK (
            resolved_at IS NULL OR resolved_at >= quarantined_at
        ),
        CONSTRAINT chk_stg_quar_payload_shape CHECK (
            jsonb_typeof(anonymised_payload) = 'object' AND
            octet_length(anonymised_payload::text) <= 4096
        )
    )
    $ddl$;

    CREATE UNIQUE INDEX uq_stg_committed_dataset_sha256
        ON staging.ingestion_batch_log (source_dataset_id, sha256_checksum)
        WHERE batch_status = 'COMMITTED';
    CREATE INDEX idx_stg_batch_dataset_status ON staging.ingestion_batch_log (source_dataset_id, batch_status);
    CREATE INDEX idx_stg_batch_received_at ON staging.ingestion_batch_log (received_at);
    CREATE INDEX idx_stg_quarantine_batch_status ON staging.dq_quarantine (batch_id, resolution_status);
    CREATE INDEX idx_stg_quarantine_dataset_row ON staging.dq_quarantine (source_dataset_id, source_row_num);
    CREATE INDEX idx_stg_quarantine_rule_id ON staging.dq_quarantine (rule_id);

    EXECUTE ('CREATE FUNCTION staging.fn_set_updated_at() RETURNS TRIGGER LANGUAGE plpgsql AS $fn$' || c_body_set_updated_at || '$fn$');
    EXECUTE ('CREATE FUNCTION staging.fn_enforce_batch_lifecycle() RETURNS TRIGGER LANGUAGE plpgsql AS $fn$' || c_body_batch_lifecycle || '$fn$');
    EXECUTE ('CREATE FUNCTION staging.fn_enforce_quarantine_guards() RETURNS TRIGGER LANGUAGE plpgsql AS $fn$' || c_body_quar_guards || '$fn$');
    EXECUTE ('CREATE FUNCTION staging.fn_prevent_audit_delete() RETURNS TRIGGER LANGUAGE plpgsql AS $fn$' || c_body_prevent_delete || '$fn$');

    CREATE TRIGGER trg_10_batch_enforce_lifecycle
        BEFORE INSERT OR UPDATE ON staging.ingestion_batch_log
        FOR EACH ROW EXECUTE FUNCTION staging.fn_enforce_batch_lifecycle();

    CREATE TRIGGER trg_20_batch_set_updated_at
        BEFORE UPDATE ON staging.ingestion_batch_log
        FOR EACH ROW EXECUTE FUNCTION staging.fn_set_updated_at();

    CREATE TRIGGER trg_90_batch_prevent_delete
        BEFORE DELETE ON staging.ingestion_batch_log
        FOR EACH ROW EXECUTE FUNCTION staging.fn_prevent_audit_delete();

    CREATE TRIGGER trg_10_quar_enforce_guards
        BEFORE INSERT OR UPDATE ON staging.dq_quarantine
        FOR EACH ROW EXECUTE FUNCTION staging.fn_enforce_quarantine_guards();

    CREATE TRIGGER trg_90_quar_prevent_delete
        BEFORE DELETE ON staging.dq_quarantine
        FOR EACH ROW EXECUTE FUNCTION staging.fn_prevent_audit_delete();

    REVOKE ALL ON TABLE staging.ingestion_batch_log, staging.dq_quarantine FROM PUBLIC;
    REVOKE ALL ON SEQUENCE staging.dq_quarantine_quarantine_id_seq FROM PUBLIC;
    REVOKE ALL ON FUNCTION staging.fn_set_updated_at() FROM PUBLIC;
    REVOKE ALL ON FUNCTION staging.fn_enforce_batch_lifecycle() FROM PUBLIC;
    REVOKE ALL ON FUNCTION staging.fn_enforce_quarantine_guards() FROM PUBLIC;
    REVOKE ALL ON FUNCTION staging.fn_prevent_audit_delete() FROM PUBLIC;

    ALTER DEFAULT PRIVILEGES FOR ROLE ape_ddl_owner IN SCHEMA staging REVOKE ALL ON TABLES FROM PUBLIC;
    ALTER DEFAULT PRIVILEGES FOR ROLE ape_ddl_owner IN SCHEMA staging REVOKE ALL ON SEQUENCES FROM PUBLIC;
    ALTER DEFAULT PRIVILEGES FOR ROLE ape_ddl_owner REVOKE ALL ON FUNCTIONS FROM PUBLIC;

    GRANT USAGE ON SCHEMA staging TO ape_etl_writer;
    GRANT SELECT, INSERT, UPDATE ON TABLE staging.ingestion_batch_log, staging.dq_quarantine TO ape_etl_writer;
    GRANT USAGE, SELECT ON SEQUENCE staging.dq_quarantine_quarantine_id_seq TO ape_etl_writer;
    GRANT EXECUTE ON FUNCTION staging.fn_set_updated_at() TO ape_etl_writer;
    GRANT EXECUTE ON FUNCTION staging.fn_enforce_batch_lifecycle() TO ape_etl_writer;
    GRANT EXECUTE ON FUNCTION staging.fn_enforce_quarantine_guards() TO ape_etl_writer;
    GRANT EXECUTE ON FUNCTION staging.fn_prevent_audit_delete() TO ape_etl_writer;

    RESET ROLE;

    GRANT USAGE ON SCHEMA ape_service TO ape_ddl_owner;
    GRANT SELECT ON TABLE
        ape_service.ref_client_segments,
        ape_service.ref_ticket_types,
        ape_service.ref_failure_modes,
        ape_service.ref_amc_contract_types,
        ape_service.ref_part_categories,
        ape_service.customer_reference,
        ape_service.warranty_reference,
        ape_service.equipment_master,
        ape_service.amc_contracts,
        ape_service.engineer_reference,
        ape_service.service_tickets,
        ape_service.service_assignments,
        ape_service.spare_parts_master,
        ape_service.spare_parts_usage,
        ape_service.v_equipment_amc_status,
        ape_service.v_ticket_cost_summary
    TO ape_ddl_owner;

    GRANT USAGE ON SCHEMA ape_service TO ape_etl_writer;
    GRANT SELECT ON TABLE
        ape_service.ref_client_segments,
        ape_service.ref_ticket_types,
        ape_service.ref_failure_modes,
        ape_service.ref_amc_contract_types,
        ape_service.ref_part_categories,
        ape_service.v_equipment_amc_status,
        ape_service.v_ticket_cost_summary
    TO ape_etl_writer;
    GRANT SELECT, INSERT, UPDATE ON TABLE
        ape_service.customer_reference,
        ape_service.warranty_reference,
        ape_service.equipment_master,
        ape_service.amc_contracts,
        ape_service.engineer_reference,
        ape_service.service_tickets,
        ape_service.service_assignments,
        ape_service.spare_parts_master,
        ape_service.spare_parts_usage
    TO ape_etl_writer;
    GRANT USAGE, SELECT ON SEQUENCE
        ape_service.service_assignments_assignment_id_seq,
        ape_service.spare_parts_usage_usage_id_seq
    TO ape_etl_writer;

    GRANT USAGE ON SCHEMA ape_service TO ape_bi_reader;
    GRANT SELECT ON TABLE
        ape_service.v_equipment_amc_status,
        ape_service.v_ticket_cost_summary,
        ape_service.customer_reference,
        ape_service.equipment_master,
        ape_service.ref_client_segments,
        ape_service.ref_ticket_types,
        ape_service.ref_failure_modes,
        ape_service.ref_amc_contract_types,
        ape_service.ref_part_categories
    TO ape_bi_reader;

    REVOKE ALL ON FUNCTION ape_service.fn_set_updated_at() FROM PUBLIC;
END $$;

COMMIT;
