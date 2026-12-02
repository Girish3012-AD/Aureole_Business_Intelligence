-- =============================================================================
-- Aureole Process Equipment (APE) — Service Operations Analytics Pilot
-- File: Database_Schema.sql (Version 2.0 — Stage 3A Controlled Remediation)
-- Status: PROPOSED (Pending PostgreSQL 15+ Validation [ISS-3A-03] & Stage 3B)
-- Target RDBMS: PostgreSQL 15+ (Entity-isolated schema: ape_service)
-- Date: 2026-12-01
-- Governance: Anonymised surrogate keys (CUST_xxx, ENG_xxx); no PII stored.
-- Remediation Changes (v1.0 -> v2.0):
--   - ISS-3A-02: Replaced unverified enum CHECKs with 5 reference tables
--     (ref_client_segments, ref_ticket_types, ref_failure_modes,
--      ref_amc_contract_types, ref_part_categories) & relaxed unverified
--     status/tier enums to non-blank checks; relaxed install_date to nullable.
--   - ISS-3A-04: Added NOT NULL to line_cost_inr; added v_ticket_cost_summary
--     view with explicit parent-vs-child cost precedence to prevent double-counting.
--   - ISS-3A-05: Added fn_set_updated_at() and BEFORE UPDATE triggers on the 4
--     mutable tables containing updated_at.
--   - ISS-3A-06: Added v_equipment_amc_status view for derived unit-level AMC status.
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS ape_service;
SET search_path TO ape_service, public;

-- =============================================================================
-- SECTION 1: REFERENCE TABLES (EVOLVING BUSINESS CATEGORIES — PROPOSED)
-- Note: Seeded with 'UNCLASSIFIED' fallback and PROPOSED candidate values.
--       Must be validated and extended in Stage 3B from actual company data.
-- =============================================================================

CREATE TABLE IF NOT EXISTS ape_service.ref_client_segments (
    segment_code            VARCHAR(40)  PRIMARY KEY,
    display_name            VARCHAR(80)  NOT NULL,
    classification_status   VARCHAR(30)  NOT NULL DEFAULT 'PROPOSED',
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_ref_seg_nonblank CHECK (LENGTH(TRIM(segment_code)) > 0 AND LENGTH(TRIM(display_name)) > 0)
);

CREATE TABLE IF NOT EXISTS ape_service.ref_ticket_types (
    ticket_type_code        VARCHAR(40)  PRIMARY KEY,
    display_name            VARCHAR(80)  NOT NULL,
    classification_status   VARCHAR(30)  NOT NULL DEFAULT 'PROPOSED',
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_ref_ttype_nonblank CHECK (LENGTH(TRIM(ticket_type_code)) > 0 AND LENGTH(TRIM(display_name)) > 0)
);

CREATE TABLE IF NOT EXISTS ape_service.ref_failure_modes (
    failure_mode_code       VARCHAR(60)  PRIMARY KEY,
    display_name            VARCHAR(100) NOT NULL,
    classification_status   VARCHAR(30)  NOT NULL DEFAULT 'PROPOSED',
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_ref_fmode_nonblank CHECK (LENGTH(TRIM(failure_mode_code)) > 0 AND LENGTH(TRIM(display_name)) > 0)
);

CREATE TABLE IF NOT EXISTS ape_service.ref_amc_contract_types (
    contract_type_code      VARCHAR(40)  PRIMARY KEY,
    display_name            VARCHAR(80)  NOT NULL,
    classification_status   VARCHAR(30)  NOT NULL DEFAULT 'PROPOSED',
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_ref_amctype_nonblank CHECK (LENGTH(TRIM(contract_type_code)) > 0 AND LENGTH(TRIM(display_name)) > 0)
);

CREATE TABLE IF NOT EXISTS ape_service.ref_part_categories (
    part_category_code      VARCHAR(40)  PRIMARY KEY,
    display_name            VARCHAR(80)  NOT NULL,
    classification_status   VARCHAR(30)  NOT NULL DEFAULT 'PROPOSED',
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_ref_pcat_nonblank CHECK (LENGTH(TRIM(part_category_code)) > 0 AND LENGTH(TRIM(display_name)) > 0)
);

-- Seed fallback & PROPOSED candidate codes (all require Stage 3B confirmation)
INSERT INTO ape_service.ref_client_segments (segment_code, display_name, classification_status) VALUES
    ('UNCLASSIFIED', 'Unclassified / Pending Mapping', 'PROPOSED'),
    ('Pharma', 'Pharmaceutical Manufacturing', 'PROPOSED'),
    ('Biotech', 'Biotechnology & Lifesciences', 'PROPOSED'),
    ('Hospital', 'Hospital & Healthcare', 'PROPOSED'),
    ('Research', 'Research & Academic Labs', 'PROPOSED'),
    ('Chemical', 'Chemical & Process Industry', 'PROPOSED'),
    ('Other', 'Other Confirmed Sector', 'PROPOSED')
ON CONFLICT (segment_code) DO NOTHING;

INSERT INTO ape_service.ref_ticket_types (ticket_type_code, display_name, classification_status) VALUES
    ('UNCLASSIFIED', 'Unclassified / Pending Mapping', 'PROPOSED'),
    ('Breakdown', 'Breakdown / Corrective Maintenance', 'PROPOSED'),
    ('Preventive_Maintenance', 'Preventive Maintenance (PM)', 'PROPOSED'),
    ('Installation', 'Installation & Commissioning', 'PROPOSED'),
    ('Calibration', 'Calibration & Validation', 'PROPOSED'),
    ('Warranty', 'Warranty Claim Visit', 'PROPOSED'),
    ('Other', 'Other Service Call', 'PROPOSED')
ON CONFLICT (ticket_type_code) DO NOTHING;

INSERT INTO ape_service.ref_failure_modes (failure_mode_code, display_name, classification_status) VALUES
    ('UNCLASSIFIED', 'Unclassified / Pending Mapping', 'PROPOSED'),
    ('Gasket', 'Door / Seal / Gasket Wear', 'PROPOSED'),
    ('Valve', 'Solenoid / Steam / Relief Valve', 'PROPOSED'),
    ('Vacuum_Pump', 'Vacuum Pump / Seal Failure', 'PROPOSED'),
    ('Sensor', 'Temperature / Pressure Sensor Drift', 'PROPOSED'),
    ('PLC', 'PLC / Microprocessor / HMI Fault', 'PROPOSED'),
    ('Heater', 'Heating Element / Contactor', 'PROPOSED'),
    ('Mechanical', 'Mechanical / Door Locking', 'PROPOSED'),
    ('Other', 'Other Failure Mode', 'PROPOSED')
ON CONFLICT (failure_mode_code) DO NOTHING;

INSERT INTO ape_service.ref_amc_contract_types (contract_type_code, display_name, classification_status) VALUES
    ('UNCLASSIFIED', 'Unclassified / Pending Mapping', 'PROPOSED'),
    ('Comprehensive', 'Comprehensive AMC (Parts + Labour)', 'PROPOSED'),
    ('Non-Comprehensive', 'Non-Comprehensive AMC (Labour Only)', 'PROPOSED'),
    ('Calibration_Only', 'Calibration / Validation Only', 'PROPOSED'),
    ('Other', 'Other Contract Type', 'PROPOSED')
ON CONFLICT (contract_type_code) DO NOTHING;

INSERT INTO ape_service.ref_part_categories (part_category_code, display_name, classification_status) VALUES
    ('UNCLASSIFIED', 'Unclassified / Pending Mapping', 'PROPOSED'),
    ('Gasket', 'Gaskets & Seals', 'PROPOSED'),
    ('Valve', 'Valves & Traps', 'PROPOSED'),
    ('Sensor', 'Sensors & Probes', 'PROPOSED'),
    ('Pump', 'Vacuum & Feed Pumps', 'PROPOSED'),
    ('Heater', 'Heating Elements', 'PROPOSED'),
    ('Electronics', 'PLC / HMI / Electrical', 'PROPOSED'),
    ('Consumable', 'Consumables & Filters', 'PROPOSED'),
    ('Other', 'Other Spare Parts', 'PROPOSED')
ON CONFLICT (part_category_code) DO NOTHING;

-- =============================================================================
-- SECTION 2: CORE & OPERATIONAL TABLES (9 TABLES)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. customer_reference (Maps to: S01 / DS-FIN-01 Anonymised)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.customer_reference (
    customer_id         VARCHAR(20)  PRIMARY KEY, -- Surrogate ID e.g. CUST_0001
    client_segment      VARCHAR(40)  NOT NULL DEFAULT 'UNCLASSIFIED'
                                     REFERENCES ape_service.ref_client_segments(segment_code),
    region              VARCHAR(50)  NOT NULL DEFAULT 'Unknown',
    state_or_country    VARCHAR(60)  NOT NULL DEFAULT 'Unknown',
    is_key_account      BOOLEAN      NOT NULL DEFAULT FALSE,
    active_flag         BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_customer_id_format CHECK (customer_id ~ '^CUST_[A-Za-z0-9_-]+$'),
    CONSTRAINT chk_cust_geo_nonblank CHECK (LENGTH(TRIM(region)) > 0 AND LENGTH(TRIM(state_or_country)) > 0)
);

-- -----------------------------------------------------------------------------
-- 2. warranty_reference (Maps to: PM04 / DS-APE-03 Policy Reference)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.warranty_reference (
    warranty_policy_id       VARCHAR(20)  PRIMARY KEY,
    model_type               VARCHAR(60)  NOT NULL,
    standard_warranty_months SMALLINT     NOT NULL,
    parts_covered            BOOLEAN      NOT NULL DEFAULT TRUE,
    labour_covered           BOOLEAN      NOT NULL DEFAULT TRUE,
    travel_covered           BOOLEAN      NOT NULL DEFAULT FALSE,
    consumables_excluded     BOOLEAN      NOT NULL DEFAULT TRUE,
    exclusions_summary       TEXT,
    effective_from           DATE         NOT NULL,
    effective_to             DATE,
    active_flag              BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at               TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_war_model_nonblank CHECK (LENGTH(TRIM(model_type)) > 0),
    CONSTRAINT chk_warranty_months CHECK (standard_warranty_months BETWEEN 0 AND 120),
    CONSTRAINT chk_warranty_eff_dates CHECK (effective_to IS NULL OR effective_to >= effective_from)
);

-- -----------------------------------------------------------------------------
-- 3. equipment_master (Maps to: PM01 / DS-APE-01)
-- Note (ISS-3A-02): install_date is nullable to accommodate historical dispatch
--       records or uncommissioned units without losing fleet denominator rows.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.equipment_master (
    unit_id                 VARCHAR(30)  PRIMARY KEY,
    model_type              VARCHAR(60)  NOT NULL,
    product_family          VARCHAR(40)  NOT NULL,
    chamber_capacity_liters INTEGER,
    control_type            VARCHAR(30)  NOT NULL DEFAULT 'Unknown',
    customer_id             VARCHAR(20)  NOT NULL REFERENCES ape_service.customer_reference(customer_id),
    warranty_policy_id      VARCHAR(20)  REFERENCES ape_service.warranty_reference(warranty_policy_id),
    manufacturing_year      SMALLINT,
    dispatch_date           DATE,
    install_date            DATE,                     -- Nullable per ISS-3A-02 remediation
    sat_date                DATE,
    warranty_start_date     DATE,
    warranty_end_date       DATE,
    lifecycle_status        VARCHAR(30)  NOT NULL DEFAULT 'Unknown',
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_equip_text_nonblank CHECK (
        LENGTH(TRIM(unit_id)) > 0 AND LENGTH(TRIM(model_type)) > 0 AND
        LENGTH(TRIM(product_family)) > 0 AND LENGTH(TRIM(control_type)) > 0 AND
        LENGTH(TRIM(lifecycle_status)) > 0
    ),
    CONSTRAINT chk_capacity_positive CHECK (chamber_capacity_liters IS NULL OR chamber_capacity_liters > 0),
    CONSTRAINT chk_mfg_year CHECK (manufacturing_year IS NULL OR manufacturing_year BETWEEN 1995 AND 2035),
    CONSTRAINT chk_install_after_dispatch CHECK (
        dispatch_date IS NULL OR install_date IS NULL OR install_date >= dispatch_date
    ),
    CONSTRAINT chk_sat_after_install CHECK (
        install_date IS NULL OR sat_date IS NULL OR sat_date >= install_date
    ),
    CONSTRAINT chk_warranty_dates CHECK (
        warranty_start_date IS NULL OR warranty_end_date IS NULL OR warranty_end_date >= warranty_start_date
    )
);

-- -----------------------------------------------------------------------------
-- 4. amc_contracts (Maps to: PM05 / DS-APE-03)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.amc_contracts (
    amc_contract_id         VARCHAR(30)   PRIMARY KEY,
    unit_id                 VARCHAR(30)   NOT NULL REFERENCES ape_service.equipment_master(unit_id),
    customer_id             VARCHAR(20)   NOT NULL REFERENCES ape_service.customer_reference(customer_id),
    contract_type           VARCHAR(40)   NOT NULL DEFAULT 'UNCLASSIFIED'
                                          REFERENCES ape_service.ref_amc_contract_types(contract_type_code),
    start_date              DATE          NOT NULL,
    end_date                DATE          NOT NULL,
    annual_fee_inr          NUMERIC(12,2) NOT NULL DEFAULT 0.00,
    entitled_pm_visits      SMALLINT      NOT NULL DEFAULT 0,
    renewal_status          VARCHAR(30)   NOT NULL DEFAULT 'Pending',
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_amc_text_nonblank CHECK (
        LENGTH(TRIM(amc_contract_id)) > 0 AND LENGTH(TRIM(renewal_status)) > 0
    ),
    CONSTRAINT chk_amc_dates CHECK (end_date >= start_date),
    CONSTRAINT chk_amc_fee_nonneg CHECK (annual_fee_inr >= 0),
    CONSTRAINT chk_amc_pm_visits CHECK (entitled_pm_visits >= 0)
);

-- -----------------------------------------------------------------------------
-- 5. engineer_reference (Maps to: PM11 / DS-APE-04 Anonymised)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.engineer_reference (
    engineer_id             VARCHAR(20)  PRIMARY KEY,
    home_base_region        VARCHAR(50)  NOT NULL DEFAULT 'Unknown',
    skill_tier              VARCHAR(30)  NOT NULL DEFAULT 'Unclassified',
    employment_type         VARCHAR(30)  NOT NULL DEFAULT 'Unclassified',
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_engineer_id_format CHECK (engineer_id ~ '^ENG_[A-Za-z0-9_-]+$'),
    CONSTRAINT chk_eng_text_nonblank CHECK (
        LENGTH(TRIM(home_base_region)) > 0 AND LENGTH(TRIM(skill_tier)) > 0 AND LENGTH(TRIM(employment_type)) > 0
    )
);

-- -----------------------------------------------------------------------------
-- 6. service_tickets (Maps to: PM06 / DS-APE-02)
-- Note (ISS-3A-04): travel_cost_inr and parts_cost_inr hold imported header
--       summary figures. Use v_ticket_cost_summary for authoritative BI totals
--       to avoid double-counting against child tables.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.service_tickets (
    ticket_id               VARCHAR(30)   PRIMARY KEY,
    unit_id                 VARCHAR(30)   NOT NULL REFERENCES ape_service.equipment_master(unit_id),
    amc_contract_id         VARCHAR(30)   REFERENCES ape_service.amc_contracts(amc_contract_id),
    parent_ticket_id        VARCHAR(30)   REFERENCES ape_service.service_tickets(ticket_id),
    reported_at             TIMESTAMPTZ   NOT NULL,
    first_response_at       TIMESTAMPTZ,
    resolved_at             TIMESTAMPTZ,
    ticket_type             VARCHAR(40)   NOT NULL DEFAULT 'UNCLASSIFIED'
                                          REFERENCES ape_service.ref_ticket_types(ticket_type_code),
    failure_mode            VARCHAR(60)   NOT NULL DEFAULT 'UNCLASSIFIED'
                                          REFERENCES ape_service.ref_failure_modes(failure_mode_code),
    severity                VARCHAR(30)   NOT NULL DEFAULT 'Unclassified',
    ticket_status           VARCHAR(30)   NOT NULL DEFAULT 'Open',
    is_warranty_claim       BOOLEAN       NOT NULL DEFAULT FALSE,
    downtime_hours          NUMERIC(8,2),
    first_time_fix_flag     BOOLEAN,
    repeat_visit_flag       BOOLEAN       NOT NULL DEFAULT FALSE,
    travel_cost_inr         NUMERIC(12,2) NOT NULL DEFAULT 0.00,
    labour_cost_inr         NUMERIC(12,2) NOT NULL DEFAULT 0.00,
    parts_cost_inr          NUMERIC(12,2) NOT NULL DEFAULT 0.00,
    resolution_summary      TEXT,
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_tkt_text_nonblank CHECK (
        LENGTH(TRIM(ticket_id)) > 0 AND LENGTH(TRIM(severity)) > 0 AND LENGTH(TRIM(ticket_status)) > 0
    ),
    CONSTRAINT chk_ticket_dates CHECK (resolved_at IS NULL OR resolved_at >= reported_at),
    CONSTRAINT chk_first_resp_dates CHECK (first_response_at IS NULL OR first_response_at >= reported_at),
    CONSTRAINT chk_downtime_nonneg CHECK (downtime_hours IS NULL OR downtime_hours >= 0),
    CONSTRAINT chk_ticket_costs_nonneg CHECK (
        travel_cost_inr >= 0 AND labour_cost_inr >= 0 AND parts_cost_inr >= 0
    ),
    CONSTRAINT chk_no_self_parent CHECK (parent_ticket_id IS NULL OR parent_ticket_id <> ticket_id)
);

-- -----------------------------------------------------------------------------
-- 7. service_assignments (Maps to: PM11 / DS-APE-04)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.service_assignments (
    assignment_id           BIGSERIAL     PRIMARY KEY,
    ticket_id               VARCHAR(30)   NOT NULL REFERENCES ape_service.service_tickets(ticket_id),
    engineer_id             VARCHAR(20)   NOT NULL REFERENCES ape_service.engineer_reference(engineer_id),
    visit_number            SMALLINT      NOT NULL DEFAULT 1,
    assigned_at             TIMESTAMPTZ   NOT NULL,
    site_arrival_at         TIMESTAMPTZ,
    site_departure_at       TIMESTAMPTZ,
    visit_outcome           VARCHAR(40)   NOT NULL DEFAULT 'Pending',
    travel_distance_km      NUMERIC(8,2),
    travel_cost_inr         NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    allowance_inr           NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_ticket_visit_engineer UNIQUE (ticket_id, visit_number, engineer_id),
    CONSTRAINT chk_asg_outcome_nonblank CHECK (LENGTH(TRIM(visit_outcome)) > 0),
    CONSTRAINT chk_visit_num_pos CHECK (visit_number >= 1),
    CONSTRAINT chk_site_times CHECK (
        site_arrival_at IS NULL OR site_departure_at IS NULL OR site_departure_at >= site_arrival_at
    ),
    CONSTRAINT chk_assign_costs_nonneg CHECK (
        (travel_distance_km IS NULL OR travel_distance_km >= 0) AND
        travel_cost_inr >= 0 AND allowance_inr >= 0
    )
);

-- -----------------------------------------------------------------------------
-- 8. spare_parts_master (Maps to: PM12 / DS-APE-05 Master)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.spare_parts_master (
    part_sku                VARCHAR(40)   PRIMARY KEY,
    part_name               VARCHAR(120)  NOT NULL,
    part_category           VARCHAR(40)   NOT NULL DEFAULT 'UNCLASSIFIED'
                                          REFERENCES ape_service.ref_part_categories(part_category_code),
    uom                     VARCHAR(15)   NOT NULL DEFAULT 'Nos',
    standard_unit_cost_inr  NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    standard_lead_time_days SMALLINT,
    criticality_tier        VARCHAR(20)   NOT NULL DEFAULT 'Standard',
    active_flag             BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_part_text_nonblank CHECK (
        LENGTH(TRIM(part_sku)) > 0 AND LENGTH(TRIM(part_name)) > 0 AND
        LENGTH(TRIM(uom)) > 0 AND LENGTH(TRIM(criticality_tier)) > 0
    ),
    CONSTRAINT chk_part_cost_nonneg CHECK (standard_unit_cost_inr >= 0),
    CONSTRAINT chk_part_lead_nonneg CHECK (standard_lead_time_days IS NULL OR standard_lead_time_days >= 0)
);

-- -----------------------------------------------------------------------------
-- 9. spare_parts_usage (Maps to: PM12 / DS-APE-05 Usage Log)
-- Note (ISS-3A-01): Added explicit NOT NULL on generated column line_cost_inr.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.spare_parts_usage (
    usage_id                BIGSERIAL     PRIMARY KEY,
    ticket_id               VARCHAR(30)   NOT NULL REFERENCES ape_service.service_tickets(ticket_id),
    part_sku                VARCHAR(40)   NOT NULL REFERENCES ape_service.spare_parts_master(part_sku),
    quantity                NUMERIC(10,2) NOT NULL,
    unit_cost_inr           NUMERIC(10,2) NOT NULL,
    line_cost_inr           NUMERIC(12,2) GENERATED ALWAYS AS (quantity * unit_cost_inr) STORED NOT NULL,
    is_warranty_covered     BOOLEAN       NOT NULL DEFAULT FALSE,
    actual_lead_time_days   SMALLINT,
    replaced_at             DATE,
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_usage_qty_pos CHECK (quantity > 0),
    CONSTRAINT chk_usage_cost_nonneg CHECK (unit_cost_inr >= 0),
    CONSTRAINT chk_usage_lead_nonneg CHECK (actual_lead_time_days IS NULL OR actual_lead_time_days >= 0)
);

-- =============================================================================
-- SECTION 3: INDEXES FOR REPORTING & JOIN PERFORMANCE
-- =============================================================================
CREATE INDEX IF NOT EXISTS idx_equip_customer       ON ape_service.equipment_master(customer_id);
CREATE INDEX IF NOT EXISTS idx_equip_model          ON ape_service.equipment_master(model_type);
CREATE INDEX IF NOT EXISTS idx_equip_status         ON ape_service.equipment_master(lifecycle_status);
CREATE INDEX IF NOT EXISTS idx_equip_warranty_end   ON ape_service.equipment_master(warranty_end_date);

CREATE INDEX IF NOT EXISTS idx_amc_unit             ON ape_service.amc_contracts(unit_id);
CREATE INDEX IF NOT EXISTS idx_amc_dates_status     ON ape_service.amc_contracts(end_date, renewal_status);

CREATE INDEX IF NOT EXISTS idx_tickets_unit         ON ape_service.service_tickets(unit_id);
CREATE INDEX IF NOT EXISTS idx_tickets_reported     ON ape_service.service_tickets(reported_at);
CREATE INDEX IF NOT EXISTS idx_tickets_status_type  ON ape_service.service_tickets(ticket_status, ticket_type);
CREATE INDEX IF NOT EXISTS idx_tickets_failure_mode ON ape_service.service_tickets(failure_mode);
CREATE INDEX IF NOT EXISTS idx_tickets_warranty     ON ape_service.service_tickets(is_warranty_claim);

CREATE INDEX IF NOT EXISTS idx_assign_ticket        ON ape_service.service_assignments(ticket_id);
CREATE INDEX IF NOT EXISTS idx_assign_engineer      ON ape_service.service_assignments(engineer_id);

CREATE INDEX IF NOT EXISTS idx_parts_usage_ticket   ON ape_service.spare_parts_usage(ticket_id);
CREATE INDEX IF NOT EXISTS idx_parts_usage_sku      ON ape_service.spare_parts_usage(part_sku);

-- =============================================================================
-- SECTION 4: POSTGRESQL updated_at AUTO-REFRESH TRIGGERS (ISS-3A-05)
-- Applied ONLY to the 4 mutable tables containing updated_at.
-- =============================================================================
CREATE OR REPLACE FUNCTION ape_service.fn_set_updated_at()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    NEW.updated_at := CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_customer_reference_set_updated_at ON ape_service.customer_reference;
CREATE TRIGGER trg_customer_reference_set_updated_at
    BEFORE UPDATE ON ape_service.customer_reference
    FOR EACH ROW EXECUTE FUNCTION ape_service.fn_set_updated_at();

DROP TRIGGER IF EXISTS trg_equipment_master_set_updated_at ON ape_service.equipment_master;
CREATE TRIGGER trg_equipment_master_set_updated_at
    BEFORE UPDATE ON ape_service.equipment_master
    FOR EACH ROW EXECUTE FUNCTION ape_service.fn_set_updated_at();

DROP TRIGGER IF EXISTS trg_amc_contracts_set_updated_at ON ape_service.amc_contracts;
CREATE TRIGGER trg_amc_contracts_set_updated_at
    BEFORE UPDATE ON ape_service.amc_contracts
    FOR EACH ROW EXECUTE FUNCTION ape_service.fn_set_updated_at();

DROP TRIGGER IF EXISTS trg_service_tickets_set_updated_at ON ape_service.service_tickets;
CREATE TRIGGER trg_service_tickets_set_updated_at
    BEFORE UPDATE ON ape_service.service_tickets
    FOR EACH ROW EXECUTE FUNCTION ape_service.fn_set_updated_at();

-- =============================================================================
-- SECTION 5: AUTHORITATIVE REPORTING VIEWS (PROPOSED — STAGE 3A)
-- =============================================================================

-- -----------------------------------------------------------------------------
-- View 1: v_equipment_amc_status (ISS-3A-06)
-- Purpose: Derives one unambiguous equipment-level AMC status per unit_id.
-- Status Priority (PROPOSED pending MC-02):
--   1. Active      : Non-cancelled contract where CURRENT_DATE BETWEEN start_date AND end_date
--   2. Upcoming    : No Active contract; non-cancelled contract with start_date > CURRENT_DATE
--   3. Expired     : No Active/Upcoming; non-cancelled contract with end_date < CURRENT_DATE
--   4. Unavailable : No valid non-cancelled contract, cancelled only, or NULL dates
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW ape_service.v_equipment_amc_status AS
WITH valid_contracts AS (
    SELECT
        c.amc_contract_id,
        c.unit_id,
        c.contract_type,
        c.start_date,
        c.end_date,
        c.annual_fee_inr,
        c.entitled_pm_visits,
        c.renewal_status,
        CASE
            WHEN c.start_date IS NULL OR c.end_date IS NULL THEN 'Unavailable'
            WHEN UPPER(TRIM(c.renewal_status)) = 'CANCELLED' THEN 'Unavailable'
            WHEN CURRENT_DATE BETWEEN c.start_date AND c.end_date THEN 'Active'
            WHEN c.start_date > CURRENT_DATE THEN 'Upcoming'
            WHEN c.end_date < CURRENT_DATE THEN 'Expired'
            ELSE 'Unavailable'
        END AS contract_period_state
    FROM ape_service.amc_contracts c
),
ranked_contracts AS (
    SELECT
        vc.*,
        CASE vc.contract_period_state
            WHEN 'Active' THEN 1
            WHEN 'Upcoming' THEN 2
            WHEN 'Expired' THEN 3
            ELSE 4
        END AS state_priority,
        ROW_NUMBER() OVER (
            PARTITION BY vc.unit_id
            ORDER BY
                CASE vc.contract_period_state
                    WHEN 'Active' THEN 1
                    WHEN 'Upcoming' THEN 2
                    WHEN 'Expired' THEN 3
                    ELSE 4
                END ASC,
                CASE WHEN vc.contract_period_state = 'Upcoming' THEN vc.start_date END ASC NULLS LAST,
                vc.end_date DESC NULLS LAST,
                vc.start_date DESC NULLS LAST,
                vc.amc_contract_id DESC
        ) AS rn
    FROM valid_contracts vc
    WHERE vc.contract_period_state <> 'Unavailable'
),
contract_agg AS (
    SELECT
        unit_id,
        COUNT(*) AS total_contract_rows,
        SUM(CASE WHEN contract_period_state = 'Active' THEN 1 ELSE 0 END) AS active_contract_count
    FROM valid_contracts
    GROUP BY unit_id
)
SELECT
    em.unit_id,
    em.model_type,
    em.product_family,
    em.customer_id,
    em.lifecycle_status,
    COALESCE(rc.contract_period_state, 'Unavailable') AS derived_amc_status,
    rc.amc_contract_id AS current_amc_contract_id,
    rc.contract_type,
    rc.start_date AS contract_start_date,
    rc.end_date AS contract_end_date,
    rc.annual_fee_inr,
    rc.entitled_pm_visits,
    rc.renewal_status AS source_renewal_status,
    COALESCE(ca.total_contract_rows, 0) AS total_contract_rows,
    COALESCE(ca.active_contract_count, 0) AS active_contract_count,
    (COALESCE(ca.active_contract_count, 0) > 1) AS has_overlapping_active_contracts,
    CASE
        WHEN rc.end_date IS NOT NULL THEN (rc.end_date - CURRENT_DATE)
        ELSE NULL
    END AS days_until_expiry
FROM ape_service.equipment_master em
LEFT JOIN ranked_contracts rc
    ON rc.unit_id = em.unit_id AND rc.rn = 1
LEFT JOIN contract_agg ca
    ON ca.unit_id = em.unit_id;

-- -----------------------------------------------------------------------------
-- View 2: v_ticket_cost_summary (ISS-3A-04)
-- Purpose: Authoritative ticket-level and equipment-joinable cost view that
--          eliminates double-counting between parent header costs and child rows.
-- Precedence Rule (PROPOSED pending MC-02/MC-03):
--   - Child detailed transaction sums (service_assignments, spare_parts_usage)
--     take precedence when > 0; otherwise fall back to service_tickets header.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW ape_service.v_ticket_cost_summary AS
WITH assign_agg AS (
    SELECT
        ticket_id,
        COUNT(*) AS assignment_count,
        COALESCE(SUM(travel_cost_inr), 0.00) AS child_travel_cost_inr,
        COALESCE(SUM(allowance_inr), 0.00) AS child_allowance_inr
    FROM ape_service.service_assignments
    GROUP BY ticket_id
),
parts_agg AS (
    SELECT
        ticket_id,
        COUNT(*) AS parts_line_count,
        COALESCE(SUM(line_cost_inr), 0.00) AS child_parts_cost_inr
    FROM ape_service.spare_parts_usage
    GROUP BY ticket_id
)
SELECT
    st.ticket_id,
    st.unit_id,
    st.amc_contract_id,
    st.reported_at,
    st.resolved_at,
    st.ticket_type,
    st.failure_mode,
    st.ticket_status,
    st.is_warranty_claim,
    -- Authoritative Travel Cost
    CASE
        WHEN COALESCE(aa.child_travel_cost_inr, 0.00) > 0.00 THEN aa.child_travel_cost_inr
        ELSE st.travel_cost_inr
    END AS authoritative_travel_cost_inr,
    CASE
        WHEN COALESCE(aa.child_travel_cost_inr, 0.00) > 0.00 THEN 'CHILD_ASSIGNMENTS'
        ELSE 'TICKET_HEADER'
    END AS travel_cost_source,
    -- Field Allowance Cost (child-only detail)
    COALESCE(aa.child_allowance_inr, 0.00) AS authoritative_allowance_inr,
    -- Labour Cost (ticket header only in Stage 3A)
    st.labour_cost_inr AS authoritative_labour_cost_inr,
    -- Authoritative Parts Cost
    CASE
        WHEN COALESCE(pa.child_parts_cost_inr, 0.00) > 0.00 THEN pa.child_parts_cost_inr
        ELSE st.parts_cost_inr
    END AS authoritative_parts_cost_inr,
    CASE
        WHEN COALESCE(pa.child_parts_cost_inr, 0.00) > 0.00 THEN 'CHILD_PARTS_USAGE'
        ELSE 'TICKET_HEADER'
    END AS parts_cost_source,
    -- Authoritative Total Ticket Service Cost (no double-counting)
    (
        CASE WHEN COALESCE(aa.child_travel_cost_inr, 0.00) > 0.00 THEN aa.child_travel_cost_inr ELSE st.travel_cost_inr END
        + COALESCE(aa.child_allowance_inr, 0.00)
        + st.labour_cost_inr
        + CASE WHEN COALESCE(pa.child_parts_cost_inr, 0.00) > 0.00 THEN pa.child_parts_cost_inr ELSE st.parts_cost_inr END
    ) AS authoritative_total_cost_inr,
    -- Reconciliation diagnostics (flags header vs child mismatch)
    st.travel_cost_inr AS header_travel_cost_inr,
    COALESCE(aa.child_travel_cost_inr, 0.00) AS child_travel_cost_inr,
    (st.travel_cost_inr - COALESCE(aa.child_travel_cost_inr, 0.00)) AS travel_cost_variance_inr,
    st.parts_cost_inr AS header_parts_cost_inr,
    COALESCE(pa.child_parts_cost_inr, 0.00) AS child_parts_cost_inr,
    (st.parts_cost_inr - COALESCE(pa.child_parts_cost_inr, 0.00)) AS parts_cost_variance_inr
FROM ape_service.service_tickets st
LEFT JOIN assign_agg aa ON aa.ticket_id = st.ticket_id
LEFT JOIN parts_agg pa ON pa.ticket_id = st.ticket_id;
