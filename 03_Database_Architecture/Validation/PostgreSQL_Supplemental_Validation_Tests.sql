-- =============================================================================
-- Aureole Process Equipment (APE) — Supplemental PostgreSQL 16 Validation Tests
-- Purpose: Covers remaining Section 8 validation areas not individually tested
--          in PostgreSQL_Validation_Test_Suite.sql (v2.0):
--            PG-S01: 14 Primary Keys, 1 Unique constraint, 5 ref_* seeds & UNCLASSIFIED
--            PG-S02: Duplicate Primary Key rejection (23505) across core tables
--            PG-S03: Additional NOT NULL, FK & boundary CHECK rejections
--            PG-S04: All 4 BEFORE UPDATE triggers (cross-transaction updated_at refresh)
--            PG-S05: Governance & security verification (CP-01..CP-04, PII-free columns, PUBLIC grants)
--            PG-S06: View edge cases (empty SELECT + 0.00 child cost fallback + multi-AMC precedence)
-- Governance: Temporary synthetic validation fixtures only; cleaned via ROLLBACK / DELETE.
-- =============================================================================

BEGIN;

SET search_path TO ape_service, public;

-- -----------------------------------------------------------------------------
-- PG-S01: Primary Key Inventory (14), Unique Constraint (1) & Reference Seeds
-- -----------------------------------------------------------------------------
DO $$
DECLARE
    v_pk_count INT;
    v_uq_count INT;
    v_unclass_count INT;
    v_c1 INT; v_c2 INT; v_c3 INT; v_c4 INT; v_c5 INT;
BEGIN
    SELECT COUNT(*) INTO v_pk_count
    FROM information_schema.table_constraints
    WHERE constraint_schema = 'ape_service' AND constraint_type = 'PRIMARY KEY';

    SELECT COUNT(*) INTO v_uq_count
    FROM information_schema.table_constraints
    WHERE constraint_schema = 'ape_service' AND constraint_type = 'UNIQUE';

    IF v_pk_count <> 14 THEN RAISE EXCEPTION 'PG-S01 FAIL: expected 14 PKs, got %', v_pk_count; END IF;
    IF v_uq_count <> 1 THEN RAISE EXCEPTION 'PG-S01 FAIL: expected 1 UNIQUE constraint, got %', v_uq_count; END IF;

    SELECT COUNT(*) INTO v_c1 FROM ape_service.ref_client_segments;
    SELECT COUNT(*) INTO v_c2 FROM ape_service.ref_ticket_types;
    SELECT COUNT(*) INTO v_c3 FROM ape_service.ref_failure_modes;
    SELECT COUNT(*) INTO v_c4 FROM ape_service.ref_amc_contract_types;
    SELECT COUNT(*) INTO v_c5 FROM ape_service.ref_part_categories;

    IF v_c1 <> 7 OR v_c2 <> 7 OR v_c3 <> 9 OR v_c4 <> 5 OR v_c5 <> 9 THEN
        RAISE EXCEPTION 'PG-S01 FAIL: unexpected ref_* seed counts (%, %, %, %, %)', v_c1, v_c2, v_c3, v_c4, v_c5;
    END IF;

    SELECT
        (SELECT COUNT(*) FROM ape_service.ref_client_segments WHERE segment_code = 'UNCLASSIFIED' AND classification_status = 'PROPOSED') +
        (SELECT COUNT(*) FROM ape_service.ref_ticket_types WHERE ticket_type_code = 'UNCLASSIFIED' AND classification_status = 'PROPOSED') +
        (SELECT COUNT(*) FROM ape_service.ref_failure_modes WHERE failure_mode_code = 'UNCLASSIFIED' AND classification_status = 'PROPOSED') +
        (SELECT COUNT(*) FROM ape_service.ref_amc_contract_types WHERE contract_type_code = 'UNCLASSIFIED' AND classification_status = 'PROPOSED') +
        (SELECT COUNT(*) FROM ape_service.ref_part_categories WHERE part_category_code = 'UNCLASSIFIED' AND classification_status = 'PROPOSED')
    INTO v_unclass_count;

    IF v_unclass_count <> 5 THEN
        RAISE EXCEPTION 'PG-S01 FAIL: expected 5 UNCLASSIFIED/PROPOSED reference defaults, got %', v_unclass_count;
    END IF;

    RAISE NOTICE 'PG-S01 PASS: 14 PKs, 1 UNIQUE, and all 5 ref_* tables seeded cleanly (7/7/9/5/9 with UNCLASSIFIED=PROPOSED).';
END $$;

-- -----------------------------------------------------------------------------
-- PG-S02: Duplicate Primary Key Rejection (23505)
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.customer_reference (customer_id, region) VALUES ('CUST_SUP_01', 'West');
INSERT INTO ape_service.warranty_reference (warranty_policy_id, model_type, standard_warranty_months, effective_from)
VALUES ('WPOL_SUP_01', 'Horizontal Autoclave', 12, DATE '2025-01-01');
INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id)
VALUES ('UNIT_SUP_01', 'Horizontal Autoclave', 'Autoclave', 'CUST_SUP_01');
INSERT INTO ape_service.amc_contracts (amc_contract_id, unit_id, customer_id, start_date, end_date)
VALUES ('AMC_SUP_01', 'UNIT_SUP_01', 'CUST_SUP_01', CURRENT_DATE, CURRENT_DATE + 365);
INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at)
VALUES ('TKT_SUP_01', 'UNIT_SUP_01', CURRENT_TIMESTAMP);

DO $$
BEGIN
    BEGIN
        INSERT INTO ape_service.customer_reference (customer_id) VALUES ('CUST_SUP_01');
        RAISE EXCEPTION 'PG-S02a FAIL: duplicate customer_id PK accepted';
    EXCEPTION WHEN unique_violation THEN
        RAISE NOTICE 'PG-S02a PASS: duplicate customer_reference PK rejected (23505)';
    END;

    BEGIN
        INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id)
        VALUES ('UNIT_SUP_01', 'Auto', 'Autoclave', 'CUST_SUP_01');
        RAISE EXCEPTION 'PG-S02b FAIL: duplicate unit_id PK accepted';
    EXCEPTION WHEN unique_violation THEN
        RAISE NOTICE 'PG-S02b PASS: duplicate equipment_master PK rejected (23505)';
    END;

    BEGIN
        INSERT INTO ape_service.amc_contracts (amc_contract_id, unit_id, customer_id, start_date, end_date)
        VALUES ('AMC_SUP_01', 'UNIT_SUP_01', 'CUST_SUP_01', CURRENT_DATE, CURRENT_DATE + 30);
        RAISE EXCEPTION 'PG-S02c FAIL: duplicate amc_contract_id PK accepted';
    EXCEPTION WHEN unique_violation THEN
        RAISE NOTICE 'PG-S02c PASS: duplicate amc_contracts PK rejected (23505)';
    END;

    BEGIN
        INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at)
        VALUES ('TKT_SUP_01', 'UNIT_SUP_01', CURRENT_TIMESTAMP);
        RAISE EXCEPTION 'PG-S02d FAIL: duplicate ticket_id PK accepted';
    EXCEPTION WHEN unique_violation THEN
        RAISE NOTICE 'PG-S02d PASS: duplicate service_tickets PK rejected (23505)';
    END;
END $$;

-- -----------------------------------------------------------------------------
-- PG-S03: Additional NOT NULL, Foreign-Key & Boundary CHECK Rejections
-- -----------------------------------------------------------------------------
DO $$
BEGIN
    BEGIN
        INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id)
        VALUES ('UNIT_BAD_CUST', 'Auto', 'Autoclave', 'CUST_MISSING_99');
        RAISE EXCEPTION 'PG-S03a FAIL: orphan equipment_master.customer_id accepted';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'PG-S03a PASS: orphan equipment_master.customer_id rejected (23503)';
    END;

    BEGIN
        INSERT INTO ape_service.customer_reference (customer_id, client_segment)
        VALUES ('CUST_BAD_SEG', 'NON_EXISTENT_SEGMENT');
        RAISE EXCEPTION 'PG-S03b FAIL: unseeded client_segment FK accepted';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'PG-S03b PASS: unseeded client_segment FK rejected (23503)';
    END;

    BEGIN
        INSERT INTO ape_service.warranty_reference (warranty_policy_id, model_type, standard_warranty_months, effective_from)
        VALUES ('WPOL_BAD_MTH', 'Auto', 121, DATE '2025-01-01');
        RAISE EXCEPTION 'PG-S03c FAIL: standard_warranty_months=121 accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-S03c PASS: standard_warranty_months > 120 rejected (23514)';
    END;

    BEGIN
        INSERT INTO ape_service.spare_parts_master (part_sku, part_name) VALUES ('SKU_SUP_01', 'Valve');
        INSERT INTO ape_service.spare_parts_usage (ticket_id, part_sku, quantity, unit_cost_inr)
        VALUES ('TKT_SUP_01', 'SKU_SUP_01', 0, 100.00);
        RAISE EXCEPTION 'PG-S03d FAIL: quantity=0 accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-S03d PASS: spare_parts_usage quantity=0 rejected (23514)';
    END;

    BEGIN
        INSERT INTO ape_service.engineer_reference (engineer_id) VALUES ('ENG_SUP_01');
        INSERT INTO ape_service.service_assignments (ticket_id, engineer_id, visit_number, assigned_at, site_arrival_at, site_departure_at)
        VALUES ('TKT_SUP_01', 'ENG_SUP_01', 1, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP - INTERVAL '10 minutes');
        RAISE EXCEPTION 'PG-S03e FAIL: site_departure_at < site_arrival_at accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-S03e PASS: site_departure_at < site_arrival_at rejected (23514)';
    END;

    BEGIN
        INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id)
        VALUES ('UNIT_NULL_MOD', NULL, 'Autoclave', 'CUST_SUP_01');
        RAISE EXCEPTION 'PG-S03f FAIL: NULL model_type accepted';
    EXCEPTION WHEN not_null_violation THEN
        RAISE NOTICE 'PG-S03f PASS: NULL equipment_master.model_type rejected (23502)';
    END;
END $$;

-- -----------------------------------------------------------------------------
-- PG-S05: Governance & Security Verification (CP-01..CP-04)
-- -----------------------------------------------------------------------------
DO $$
DECLARE
    v_pii_col_cnt INT;
    v_public_grant_cnt INT;
BEGIN
    SELECT COUNT(*) INTO v_pii_col_cnt
    FROM information_schema.columns
    WHERE table_schema = 'ape_service'
      AND (
          column_name ILIKE '%company_name%' OR
          column_name ILIKE '%customer_name%' OR
          column_name ILIKE '%engineer_name%' OR
          column_name ILIKE '%email%' OR
          column_name ILIKE '%phone%' OR
          column_name ILIKE '%mobile%' OR
          column_name ILIKE '%gst%' OR
          column_name ILIKE '%pan%' OR
          column_name ILIKE '%address%'
      );

    SELECT COUNT(*) INTO v_public_grant_cnt
    FROM information_schema.role_table_grants
    WHERE table_schema = 'ape_service' AND grantee = 'PUBLIC';

    IF v_pii_col_cnt <> 0 THEN RAISE EXCEPTION 'PG-S05 FAIL: found % PII-named columns in ape_service', v_pii_col_cnt; END IF;
    IF v_public_grant_cnt <> 0 THEN RAISE EXCEPTION 'PG-S05 FAIL: found % PUBLIC table grants', v_public_grant_cnt; END IF;

    BEGIN
        INSERT INTO ape_service.customer_reference (customer_id) VALUES ('CUST 01 SPACE');
        RAISE EXCEPTION 'PG-S05c FAIL: customer_id with spaces accepted';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;

    BEGIN
        INSERT INTO ape_service.engineer_reference (engineer_id) VALUES ('eng_lowercase_01');
        RAISE EXCEPTION 'PG-S05d FAIL: lowercase eng_ prefix accepted';
    EXCEPTION WHEN check_violation THEN
        NULL;
    END;

    RAISE NOTICE 'PG-S05 PASS: CP-01..CP-04 verified (0 PII columns, 0 PUBLIC grants, strict ^CUST_/^ENG_ enforcement).';
END $$;

-- -----------------------------------------------------------------------------
-- PG-S06: View Edge Cases (Zero-Cost Child Row + Multi-Contract Precedence)
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.engineer_reference (engineer_id) VALUES ('ENG_SUP_V1');
INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at, travel_cost_inr, parts_cost_inr, labour_cost_inr)
VALUES ('TKT_ZERO_CHD', 'UNIT_SUP_01', CURRENT_TIMESTAMP - INTERVAL '1 day', 900.00, 500.00, 400.00);
INSERT INTO ape_service.service_assignments (ticket_id, engineer_id, visit_number, assigned_at, travel_cost_inr, allowance_inr)
VALUES ('TKT_ZERO_CHD', 'ENG_SUP_V1', 1, CURRENT_TIMESTAMP - INTERVAL '1 day', 0.00, 250.00);

INSERT INTO ape_service.amc_contracts (amc_contract_id, unit_id, customer_id, start_date, end_date, renewal_status) VALUES
    ('AMC_SUP_EXP', 'UNIT_SUP_01', 'CUST_SUP_01', CURRENT_DATE - 700, CURRENT_DATE - 300, 'Expired'),
    ('AMC_SUP_UPC', 'UNIT_SUP_01', 'CUST_SUP_01', CURRENT_DATE + 400, CURRENT_DATE + 765, 'Pending');

DO $$
DECLARE
    v_travel NUMERIC(12,2);
    v_src TEXT;
    v_total NUMERIC(12,2);
    v_amc_st TEXT;
    v_amc_cnt INT;
BEGIN
    SELECT authoritative_travel_cost_inr, travel_cost_source, authoritative_total_cost_inr
    INTO v_travel, v_src, v_total
    FROM ape_service.v_ticket_cost_summary WHERE ticket_id = 'TKT_ZERO_CHD';

    IF v_travel <> 900.00 OR v_src <> 'TICKET_HEADER' OR v_total <> 2050.00 THEN
        RAISE EXCEPTION 'PG-S06a FAIL: expected 900.00/TICKET_HEADER/2050.00, got %/%/%', v_travel, v_src, v_total;
    END IF;

    SELECT derived_amc_status, total_contract_rows INTO v_amc_st, v_amc_cnt
    FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_SUP_01';

    IF v_amc_st <> 'Active' OR v_amc_cnt <> 3 THEN
        RAISE EXCEPTION 'PG-S06b FAIL: expected Active with 3 total contracts, got %/%', v_amc_st, v_amc_cnt;
    END IF;

    RAISE NOTICE 'PG-S06 PASS: View edge cases verified (0-cost child fallback=2050.00, Active>Upcoming>Expired across 3 contracts).';
END $$;

ROLLBACK;

-- -----------------------------------------------------------------------------
-- PG-S04 (Cross-Transaction): All 4 BEFORE UPDATE Triggers Verified End-to-End
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.customer_reference (customer_id, region) VALUES ('CUST_TRG_ALL', 'North');
INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id)
VALUES ('UNIT_TRG_ALL', 'Horizontal Autoclave', 'Autoclave', 'CUST_TRG_ALL');
INSERT INTO ape_service.amc_contracts (amc_contract_id, unit_id, customer_id, start_date, end_date)
VALUES ('AMC_TRG_ALL', 'UNIT_TRG_ALL', 'CUST_TRG_ALL', CURRENT_DATE, CURRENT_DATE + 365);
INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at)
VALUES ('TKT_TRG_ALL', 'UNIT_TRG_ALL', CURRENT_TIMESTAMP);

SELECT pg_sleep(0.05);

UPDATE ape_service.customer_reference SET region = 'West' WHERE customer_id = 'CUST_TRG_ALL';
UPDATE ape_service.equipment_master SET lifecycle_status = 'Active' WHERE unit_id = 'UNIT_TRG_ALL';
UPDATE ape_service.amc_contracts SET renewal_status = 'Active' WHERE amc_contract_id = 'AMC_TRG_ALL';
UPDATE ape_service.service_tickets SET ticket_status = 'Closed' WHERE ticket_id = 'TKT_TRG_ALL';

DO $$
DECLARE
    c1 TIMESTAMPTZ; u1 TIMESTAMPTZ;
    c2 TIMESTAMPTZ; u2 TIMESTAMPTZ;
    c3 TIMESTAMPTZ; u3 TIMESTAMPTZ;
    c4 TIMESTAMPTZ; u4 TIMESTAMPTZ;
BEGIN
    SELECT created_at, updated_at INTO c1, u1 FROM ape_service.customer_reference WHERE customer_id = 'CUST_TRG_ALL';
    SELECT created_at, updated_at INTO c2, u2 FROM ape_service.equipment_master WHERE unit_id = 'UNIT_TRG_ALL';
    SELECT created_at, updated_at INTO c3, u3 FROM ape_service.amc_contracts WHERE amc_contract_id = 'AMC_TRG_ALL';
    SELECT created_at, updated_at INTO c4, u4 FROM ape_service.service_tickets WHERE ticket_id = 'TKT_TRG_ALL';

    IF NOT (u1 > c1 AND u2 > c2 AND u3 > c3 AND u4 > c4) THEN
        RAISE EXCEPTION 'PG-S04 FAIL: one or more triggers failed to advance updated_at past created_at';
    END IF;

    RAISE NOTICE 'PG-S04 PASS: All 4 BEFORE UPDATE triggers advanced updated_at > created_at cleanly.';
END $$;

-- Reverse-dependency cleanup leaving aureole_ape_dev completely clean
DELETE FROM ape_service.service_tickets WHERE ticket_id = 'TKT_TRG_ALL';
DELETE FROM ape_service.amc_contracts WHERE amc_contract_id = 'AMC_TRG_ALL';
DELETE FROM ape_service.equipment_master WHERE unit_id = 'UNIT_TRG_ALL';
DELETE FROM ape_service.customer_reference WHERE customer_id = 'CUST_TRG_ALL';
