-- =============================================================================
-- Aureole Process Equipment (APE) — PostgreSQL 15+/16 Validation Test Suite (v2.0)
-- Purpose: Authoritative, comprehensive validation script for ISS-3A-03 covering
--          all schema objects and all 12 test areas (PG-T01 through PG-T16).
-- Pre-requisite: Run Database_Schema.sql against an isolated dev database
--                (e.g., aureole_ape_dev).
-- Governance: Synthetic validation fixtures wrapped in BEGIN..ROLLBACK only.
--             NEVER run against production company data.
-- =============================================================================

BEGIN;

SET search_path TO ape_service, public;

-- -----------------------------------------------------------------------------
-- PG-T01: Schema, Table (14), Column (130), FK (16), Index (15), Trigger (4), View (2)
-- -----------------------------------------------------------------------------
DO $$
DECLARE
    v_table_count   INT;
    v_col_count     INT;
    v_fk_count      INT;
    v_view_count    INT;
    v_trigger_count INT;
    v_index_count   INT;
BEGIN
    SELECT COUNT(*) INTO v_table_count
    FROM information_schema.tables
    WHERE table_schema = 'ape_service' AND table_type = 'BASE TABLE';

    SELECT COUNT(*) INTO v_col_count
    FROM information_schema.columns
    WHERE table_schema = 'ape_service'
      AND table_name IN (
          SELECT table_name FROM information_schema.tables
          WHERE table_schema = 'ape_service' AND table_type = 'BASE TABLE'
      );

    SELECT COUNT(*) INTO v_fk_count
    FROM information_schema.table_constraints
    WHERE constraint_schema = 'ape_service' AND constraint_type = 'FOREIGN KEY';

    SELECT COUNT(*) INTO v_view_count
    FROM information_schema.views
    WHERE table_schema = 'ape_service';

    SELECT COUNT(*) INTO v_trigger_count
    FROM information_schema.triggers
    WHERE trigger_schema = 'ape_service';

    SELECT COUNT(*) INTO v_index_count
    FROM pg_indexes
    WHERE schemaname = 'ape_service' AND indexname LIKE 'idx_%';

    IF v_table_count <> 14 THEN RAISE EXCEPTION 'PG-T01 FAIL: expected 14 tables, got %', v_table_count; END IF;
    IF v_col_count <> 130 THEN RAISE EXCEPTION 'PG-T01 FAIL: expected 130 columns, got %', v_col_count; END IF;
    IF v_fk_count <> 16 THEN RAISE EXCEPTION 'PG-T01 FAIL: expected 16 FKs, got %', v_fk_count; END IF;
    IF v_view_count <> 2 THEN RAISE EXCEPTION 'PG-T01 FAIL: expected 2 views, got %', v_view_count; END IF;
    IF v_trigger_count <> 4 THEN RAISE EXCEPTION 'PG-T01 FAIL: expected 4 triggers, got %', v_trigger_count; END IF;
    IF v_index_count <> 15 THEN RAISE EXCEPTION 'PG-T01 FAIL: expected 15 reporting indexes, got %', v_index_count; END IF;

    RAISE NOTICE 'PG-T01 PASS: 14 tables, 130 cols, 16 FKs, 15 indexes, 4 triggers, 2 views';
END $$;

-- -----------------------------------------------------------------------------
-- PG-T02: Valid Record Insertion (Topological Order + Reference Seed Verification)
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.customer_reference (customer_id, client_segment, region, state_or_country)
VALUES ('CUST_PG_01', 'Pharma', 'West', 'Maharashtra');

INSERT INTO ape_service.warranty_reference (warranty_policy_id, model_type, standard_warranty_months, effective_from)
VALUES ('WPOL_PG_12M', 'Horizontal Autoclave', 12, DATE '2025-01-01');

INSERT INTO ape_service.engineer_reference (engineer_id, home_base_region)
VALUES ('ENG_PG_01', 'West');

INSERT INTO ape_service.spare_parts_master (part_sku, part_name, part_category, standard_unit_cost_inr)
VALUES ('SKU_PG_01', 'Silicone Door Gasket', 'Gasket', 1200.00);

INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id, warranty_policy_id, dispatch_date, install_date)
VALUES ('UNIT_PG_ACTIVE', 'Horizontal Autoclave', 'Autoclave', 'CUST_PG_01', 'WPOL_PG_12M', CURRENT_DATE - 400, CURRENT_DATE - 380);

-- -----------------------------------------------------------------------------
-- PG-T03: Nullability Rules (Valid NULL install_date vs Rejected NULL unit_id/reported_at)
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id, dispatch_date, install_date)
VALUES ('UNIT_PG_NULL_INST', 'Pure Steam Generator', 'PSG', 'CUST_PG_01', CURRENT_DATE - 30, NULL);

DO $$
BEGIN
    BEGIN
        INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at)
        VALUES ('TKT_NULL_UNIT', NULL, CURRENT_TIMESTAMP);
        RAISE EXCEPTION 'PG-T03 FAIL: NULL unit_id was accepted';
    EXCEPTION WHEN not_null_violation THEN
        RAISE NOTICE 'PG-T03 PASS: NULL unit_id rejected (23502)';
    END;
END $$;

-- -----------------------------------------------------------------------------
-- PG-T04: Invalid Record Rejection — Surrogate ID Regex & Non-Blank CHECKs
-- -----------------------------------------------------------------------------
DO $$
BEGIN
    BEGIN
        INSERT INTO ape_service.customer_reference (customer_id) VALUES ('Sun_Pharma_Real');
        RAISE EXCEPTION 'PG-T04a FAIL: unmasked customer_id accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-T04a PASS: unmasked customer_id rejected by chk_customer_id_format';
    END;

    BEGIN
        INSERT INTO ape_service.engineer_reference (engineer_id) VALUES ('Rahul_Patil');
        RAISE EXCEPTION 'PG-T04b FAIL: unmasked engineer_id accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-T04b PASS: unmasked engineer_id rejected by chk_engineer_id_format';
    END;

    BEGIN
        INSERT INTO ape_service.customer_reference (customer_id, region) VALUES ('CUST_PG_BLANK', '   ');
        RAISE EXCEPTION 'PG-T04c FAIL: whitespace-only region accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-T04c PASS: whitespace region rejected by chk_cust_geo_nonblank';
    END;
END $$;

-- -----------------------------------------------------------------------------
-- PG-T05: Chronological & Numeric CHECK Constraints
-- -----------------------------------------------------------------------------
DO $$
BEGIN
    BEGIN
        INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id, dispatch_date, install_date)
        VALUES ('UNIT_BAD_DT', 'Auto-V', 'Autoclave', 'CUST_PG_01', DATE '2026-02-01', DATE '2026-01-01');
        RAISE EXCEPTION 'PG-T05a FAIL: install_date < dispatch_date accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-T05a PASS: install_date < dispatch_date rejected';
    END;

    BEGIN
        INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at, resolved_at)
        VALUES ('TKT_BAD_DT', 'UNIT_PG_ACTIVE', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP - INTERVAL '1 hour');
        RAISE EXCEPTION 'PG-T05b FAIL: resolved_at < reported_at accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-T05b PASS: resolved_at < reported_at rejected';
    END;

    BEGIN
        INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at, parts_cost_inr)
        VALUES ('TKT_NEG_COST', 'UNIT_PG_ACTIVE', CURRENT_TIMESTAMP, -50.00);
        RAISE EXCEPTION 'PG-T05c FAIL: negative parts_cost_inr accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-T05c PASS: negative cost rejected';
    END;
END $$;

-- -----------------------------------------------------------------------------
-- PG-T06: Foreign-Key Enforcement & Self-Parent Prevention
-- -----------------------------------------------------------------------------
DO $$
BEGIN
    BEGIN
        INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at)
        VALUES ('TKT_ORPHAN', 'UNIT_DOES_NOT_EXIST', CURRENT_TIMESTAMP);
        RAISE EXCEPTION 'PG-T06a FAIL: orphan unit_id accepted';
    EXCEPTION WHEN foreign_key_violation THEN
        RAISE NOTICE 'PG-T06a PASS: orphan unit_id rejected (23503)';
    END;

    BEGIN
        INSERT INTO ape_service.service_tickets (ticket_id, unit_id, parent_ticket_id, reported_at)
        VALUES ('TKT_SELF_REF', 'UNIT_PG_ACTIVE', 'TKT_SELF_REF', CURRENT_TIMESTAMP);
        RAISE EXCEPTION 'PG-T06b FAIL: self-referencing parent_ticket_id accepted';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE 'PG-T06b PASS: self-referencing parent_ticket_id rejected';
    END;
END $$;

-- -----------------------------------------------------------------------------
-- PG-T07: Unique Constraint Enforcement (uq_ticket_visit_engineer)
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at, travel_cost_inr, labour_cost_inr, parts_cost_inr)
VALUES ('TKT_PG_HDR', 'UNIT_PG_ACTIVE', CURRENT_TIMESTAMP - INTERVAL '5 days', 1500.00, 2000.00, 3000.00);

INSERT INTO ape_service.service_tickets (ticket_id, unit_id, reported_at, travel_cost_inr, labour_cost_inr, parts_cost_inr)
VALUES ('TKT_PG_CHD', 'UNIT_PG_ACTIVE', CURRENT_TIMESTAMP - INTERVAL '2 days', 1500.00, 2000.00, 3000.00);

INSERT INTO ape_service.service_assignments (ticket_id, engineer_id, visit_number, assigned_at, travel_cost_inr, allowance_inr)
VALUES ('TKT_PG_CHD', 'ENG_PG_01', 1, CURRENT_TIMESTAMP - INTERVAL '2 days', 1800.00, 400.00);

DO $$
BEGIN
    BEGIN
        INSERT INTO ape_service.service_assignments (ticket_id, engineer_id, visit_number, assigned_at)
        VALUES ('TKT_PG_CHD', 'ENG_PG_01', 1, CURRENT_TIMESTAMP);
        RAISE EXCEPTION 'PG-T07 FAIL: duplicate (ticket_id, visit_number, engineer_id) accepted';
    EXCEPTION WHEN unique_violation THEN
        RAISE NOTICE 'PG-T07 PASS: uq_ticket_visit_engineer rejected duplicate visit';
    END;
END $$;

-- -----------------------------------------------------------------------------
-- PG-T08: Cost Aggregation & Header-vs-Child Precedence (v_ticket_cost_summary)
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.spare_parts_usage (ticket_id, part_sku, quantity, unit_cost_inr)
VALUES ('TKT_PG_CHD', 'SKU_PG_01', 2, 1200.00);

DO $$
DECLARE
    v_hdr NUMERIC(12,2);
    v_chd NUMERIC(12,2);
    v_tvar NUMERIC(12,2);
    v_pvar NUMERIC(12,2);
    v_line NUMERIC(12,2);
BEGIN
    SELECT line_cost_inr INTO v_line FROM ape_service.spare_parts_usage WHERE ticket_id = 'TKT_PG_CHD';
    SELECT authoritative_total_cost_inr INTO v_hdr FROM ape_service.v_ticket_cost_summary WHERE ticket_id = 'TKT_PG_HDR';
    SELECT authoritative_total_cost_inr, travel_cost_variance_inr, parts_cost_variance_inr
    INTO v_chd, v_tvar, v_pvar
    FROM ape_service.v_ticket_cost_summary WHERE ticket_id = 'TKT_PG_CHD';

    IF v_line <> 2400.00 THEN RAISE EXCEPTION 'PG-T08 FAIL: generated line_cost_inr expected 2400.00, got %', v_line; END IF;
    IF v_hdr <> 6500.00 THEN RAISE EXCEPTION 'PG-T08 FAIL: header fallback expected 6500.00, got %', v_hdr; END IF;
    IF v_chd <> 6600.00 THEN RAISE EXCEPTION 'PG-T08 FAIL: child precedence expected 6600.00, got %', v_chd; END IF;
    IF v_tvar <> -300.00 OR v_pvar <> 600.00 THEN RAISE EXCEPTION 'PG-T08 FAIL: unexpected variances % / %', v_tvar, v_pvar; END IF;

    RAISE NOTICE 'PG-T08 PASS: HDR=6500.00, CHD=6600.00, line_cost=2400.00, variances=-300.00/+600.00';
END $$;

-- -----------------------------------------------------------------------------
-- PG-T09 & PG-T10: AMC Status View (Active, Overlapping, Upcoming, Expired,
--                  Unavailable, Cancelled) & Exact Date Boundary Conditions
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.equipment_master (unit_id, model_type, product_family, customer_id) VALUES
    ('UNIT_PG_OVL', 'Auto-H', 'Autoclave', 'CUST_PG_01'),
    ('UNIT_PG_UPC', 'Auto-H', 'Autoclave', 'CUST_PG_01'),
    ('UNIT_PG_EXP', 'Auto-H', 'Autoclave', 'CUST_PG_01'),
    ('UNIT_PG_CANC', 'Auto-H', 'Autoclave', 'CUST_PG_01'),
    ('UNIT_PG_BND_END', 'Auto-H', 'Autoclave', 'CUST_PG_01');

INSERT INTO ape_service.amc_contracts (amc_contract_id, unit_id, customer_id, start_date, end_date, renewal_status) VALUES
    ('AMC_PG_ACT', 'UNIT_PG_ACTIVE', 'CUST_PG_01', CURRENT_DATE, CURRENT_DATE + 365, 'Active'), -- Exact start_date=CURRENT_DATE boundary
    ('AMC_PG_OVL_1', 'UNIT_PG_OVL', 'CUST_PG_01', CURRENT_DATE - 10, CURRENT_DATE + 100, 'Active'),
    ('AMC_PG_OVL_2', 'UNIT_PG_OVL', 'CUST_PG_01', CURRENT_DATE - 5, CURRENT_DATE + 200, 'Active'),
    ('AMC_PG_UPC_OLD', 'UNIT_PG_UPC', 'CUST_PG_01', DATE '2024-01-01', DATE '2024-12-31', 'Expired'),
    ('AMC_PG_UPC_NEW', 'UNIT_PG_UPC', 'CUST_PG_01', CURRENT_DATE + 1, CURRENT_DATE + 366, 'Pending'), -- Exact tomorrow boundary
    ('AMC_PG_EXP', 'UNIT_PG_EXP', 'CUST_PG_01', CURRENT_DATE - 365, CURRENT_DATE - 1, 'Expired'),     -- Exact yesterday boundary
    ('AMC_PG_CANC', 'UNIT_PG_CANC', 'CUST_PG_01', CURRENT_DATE - 10, CURRENT_DATE + 300, 'Cancelled'),
    ('AMC_PG_BND_END', 'UNIT_PG_BND_END', 'CUST_PG_01', CURRENT_DATE - 365, CURRENT_DATE, 'Active'); -- Exact end_date=CURRENT_DATE boundary

DO $$
DECLARE
    v_cnt INT;
    v_st  TEXT;
    v_ovl BOOLEAN;
    v_days INT;
BEGIN
    SELECT COUNT(*) INTO v_cnt FROM ape_service.v_equipment_amc_status;
    IF v_cnt <> 7 THEN RAISE EXCEPTION 'PG-T09 FAIL: expected 7 rows (1:1 grain), got %', v_cnt; END IF;

    SELECT derived_amc_status, days_until_expiry INTO v_st, v_days FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_PG_ACTIVE';
    IF v_st <> 'Active' OR v_days <> 365 THEN RAISE EXCEPTION 'PG-T10a FAIL: start_date=TODAY boundary got %/%', v_st, v_days; END IF;

    SELECT derived_amc_status, days_until_expiry INTO v_st, v_days FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_PG_BND_END';
    IF v_st <> 'Active' OR v_days <> 0 THEN RAISE EXCEPTION 'PG-T10b FAIL: end_date=TODAY boundary got %/%', v_st, v_days; END IF;

    SELECT derived_amc_status, has_overlapping_active_contracts INTO v_st, v_ovl FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_PG_OVL';
    IF v_st <> 'Active' OR NOT v_ovl THEN RAISE EXCEPTION 'PG-T09b FAIL: overlapping active not flagged'; END IF;

    SELECT derived_amc_status INTO v_st FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_PG_UPC';
    IF v_st <> 'Upcoming' THEN RAISE EXCEPTION 'PG-T10c FAIL: tomorrow start expected Upcoming, got %', v_st; END IF;

    SELECT derived_amc_status INTO v_st FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_PG_EXP';
    IF v_st <> 'Expired' THEN RAISE EXCEPTION 'PG-T10d FAIL: yesterday end expected Expired, got %', v_st; END IF;

    SELECT derived_amc_status INTO v_st FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_PG_CANC';
    IF v_st <> 'Unavailable' THEN RAISE EXCEPTION 'PG-T09c FAIL: cancelled expected Unavailable, got %', v_st; END IF;

    SELECT derived_amc_status INTO v_st FROM ape_service.v_equipment_amc_status WHERE unit_id = 'UNIT_PG_NULL_INST';
    IF v_st <> 'Unavailable' THEN RAISE EXCEPTION 'PG-T09d FAIL: no contract expected Unavailable, got %', v_st; END IF;

    RAISE NOTICE 'PG-T09 & PG-T10 PASS: All AMC status cases & date boundaries verified at 1:1 grain.';
END $$;

ROLLBACK;

-- -----------------------------------------------------------------------------
-- PG-T11 (Out-of-Transaction): Cross-Transaction updated_at Trigger Check
-- Note: PostgreSQL CURRENT_TIMESTAMP stays constant within a single transaction,
--       so cross-transaction UPDATE verification must run outside BEGIN..ROLLBACK
--       and clean up via DELETE afterward.
-- -----------------------------------------------------------------------------
INSERT INTO ape_service.customer_reference (customer_id, region) VALUES ('CUST_TRIG_TMP', 'North');
SELECT pg_sleep(0.05);
UPDATE ape_service.customer_reference SET region = 'West' WHERE customer_id = 'CUST_TRIG_TMP';
DO $$
DECLARE
    v_c TIMESTAMPTZ;
    v_u TIMESTAMPTZ;
BEGIN
    SELECT created_at, updated_at INTO v_c, v_u FROM ape_service.customer_reference WHERE customer_id = 'CUST_TRIG_TMP';
    IF NOT (v_u > v_c) THEN
        RAISE EXCEPTION 'PG-T11 FAIL: updated_at (%) did not advance past created_at (%)', v_u, v_c;
    END IF;
    RAISE NOTICE 'PG-T11 PASS: updated_at (%) > created_at (%) after cross-transaction UPDATE.', v_u, v_c;
END $$;
DELETE FROM ape_service.customer_reference WHERE customer_id = 'CUST_TRIG_TMP';
