-- =============================================================================
-- Aureole Process Equipment (APE) — Service Operations Analytics Pilot
-- File: Database_Schema.sql
-- Status: PROPOSED (Stage 3A — Pending Management Validation in Stage 3B)
-- Target RDBMS: PostgreSQL 15+ (Entity-isolated schema: ape_service)
-- Date: 2026-12-01
-- Governance: Anonymised surrogate keys (CUST_xxx, ENG_xxx); no PII stored.
-- =============================================================================

CREATE SCHEMA IF NOT EXISTS ape_service;
SET search_path TO ape_service, public;

-- -----------------------------------------------------------------------------
-- 1. customer_reference (Maps to: S01 / DS-FIN-01 Anonymised)
-- Purpose: Anonymised customer metadata for segment & regional service analysis.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.customer_reference (
    customer_id         VARCHAR(20)  PRIMARY KEY, -- Surrogate ID e.g. CUST_0001
    client_segment      VARCHAR(40)  NOT NULL,    -- Pharma / Biotech / Hospital / Research / Chemical / Other
    region              VARCHAR(50)  NOT NULL,    -- West / South / North / East / Export
    state_or_country    VARCHAR(60)  NOT NULL,    -- Coarse geography only (no street address)
    is_key_account      BOOLEAN      NOT NULL DEFAULT FALSE,
    active_flag         BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_customer_id_format CHECK (customer_id ~ '^CUST_[A-Za-z0-9_-]+$'),
    CONSTRAINT chk_client_segment CHECK (
        client_segment IN ('Pharma', 'Biotech', 'Hospital', 'Research', 'Chemical', 'Food_Beverage', 'Export_Distributor', 'Other')
    )
);

-- -----------------------------------------------------------------------------
-- 2. warranty_reference (Maps to: PM04 / DS-APE-03 Policy Reference)
-- Purpose: Standard warranty terms by equipment model/product family.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.warranty_reference (
    warranty_policy_id      VARCHAR(20)  PRIMARY KEY, -- e.g. WPOL_AUTO_12M
    model_type              VARCHAR(60)  NOT NULL,
    standard_warranty_months SMALLINT    NOT NULL,
    parts_covered           BOOLEAN      NOT NULL DEFAULT TRUE,
    labour_covered          BOOLEAN      NOT NULL DEFAULT TRUE,
    travel_covered          BOOLEAN      NOT NULL DEFAULT FALSE,
    consumables_excluded    BOOLEAN      NOT NULL DEFAULT TRUE,
    exclusions_summary      TEXT,
    effective_from          DATE         NOT NULL,
    effective_to            DATE,
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_warranty_months CHECK (standard_warranty_months BETWEEN 0 AND 120),
    CONSTRAINT chk_warranty_eff_dates CHECK (effective_to IS NULL OR effective_to >= effective_from)
);

-- -----------------------------------------------------------------------------
-- 3. equipment_master (Maps to: PM01 / DS-APE-01)
-- Purpose: Installed-base register; denominator for fleet & reliability KPIs.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.equipment_master (
    unit_id                 VARCHAR(30)  PRIMARY KEY, -- Anonymised/internal unit ID
    model_type              VARCHAR(60)  NOT NULL,    -- e.g. Horizontal Autoclave, Pure Steam Generator
    product_family          VARCHAR(40)  NOT NULL,    -- Autoclave / Sterilizer / PSG / Distillation / Fermenter / Other
    chamber_capacity_liters INTEGER,                  -- Nullable for non-chamber units (e.g. PSG)
    control_type            VARCHAR(25)  NOT NULL,    -- PLC / Microprocessor / Manual / Unknown
    customer_id             VARCHAR(20)  NOT NULL REFERENCES ape_service.customer_reference(customer_id),
    warranty_policy_id      VARCHAR(20)  REFERENCES ape_service.warranty_reference(warranty_policy_id),
    manufacturing_year      SMALLINT,
    dispatch_date           DATE,
    install_date            DATE         NOT NULL,
    sat_date                DATE,                     -- Site Acceptance Test date
    warranty_start_date     DATE,
    warranty_end_date       DATE,
    lifecycle_status        VARCHAR(20)  NOT NULL DEFAULT 'Active', -- Active / Inactive / Decommissioned / Unknown
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_capacity_positive CHECK (chamber_capacity_liters IS NULL OR chamber_capacity_liters > 0),
    CONSTRAINT chk_control_type CHECK (control_type IN ('PLC', 'Microprocessor', 'Manual', 'Unknown')),
    CONSTRAINT chk_mfg_year CHECK (manufacturing_year IS NULL OR manufacturing_year BETWEEN 1995 AND 2035),
    CONSTRAINT chk_install_after_dispatch CHECK (dispatch_date IS NULL OR install_date >= dispatch_date),
    CONSTRAINT chk_warranty_dates CHECK (
        warranty_start_date IS NULL OR warranty_end_date IS NULL OR warranty_end_date >= warranty_start_date
    ),
    CONSTRAINT chk_lifecycle_status CHECK (lifecycle_status IN ('Active', 'Inactive', 'Decommissioned', 'Unknown'))
);

-- -----------------------------------------------------------------------------
-- 4. amc_contracts (Maps to: PM05 / DS-APE-03)
-- Purpose: Annual Maintenance Contract register for coverage & renewal economics.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.amc_contracts (
    amc_contract_id         VARCHAR(30)   PRIMARY KEY,
    unit_id                 VARCHAR(30)   NOT NULL REFERENCES ape_service.equipment_master(unit_id),
    customer_id             VARCHAR(20)   NOT NULL REFERENCES ape_service.customer_reference(customer_id),
    contract_type           VARCHAR(30)   NOT NULL,    -- Comprehensive / Non-Comprehensive / Calibration_Only / Other
    start_date              DATE          NOT NULL,
    end_date                DATE          NOT NULL,
    annual_fee_inr          NUMERIC(12,2) NOT NULL DEFAULT 0.00,
    entitled_pm_visits      SMALLINT      NOT NULL DEFAULT 0,
    renewal_status          VARCHAR(25)   NOT NULL DEFAULT 'Active', -- Active / Expired / Renewed / Cancelled / Pending
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_amc_dates CHECK (end_date >= start_date),
    CONSTRAINT chk_amc_fee_nonneg CHECK (annual_fee_inr >= 0),
    CONSTRAINT chk_amc_pm_visits CHECK (entitled_pm_visits >= 0),
    CONSTRAINT chk_amc_contract_type CHECK (
        contract_type IN ('Comprehensive', 'Non-Comprehensive', 'Calibration_Only', 'Other')
    ),
    CONSTRAINT chk_amc_renewal_status CHECK (
        renewal_status IN ('Active', 'Expired', 'Renewed', 'Cancelled', 'Pending')
    )
);

-- -----------------------------------------------------------------------------
-- 5. engineer_reference (Maps to: PM11 / DS-APE-04 Anonymised)
-- Purpose: Anonymised field service engineer master for workload & regional routing.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.engineer_reference (
    engineer_id             VARCHAR(20)  PRIMARY KEY, -- Surrogate ID e.g. ENG_001 (no PII)
    home_base_region        VARCHAR(50)  NOT NULL,
    skill_tier              VARCHAR(25)  NOT NULL DEFAULT 'Standard', -- Junior / Standard / Senior / Specialist
    employment_type         VARCHAR(25)  NOT NULL DEFAULT 'Internal', -- Internal / Authorised_Partner
    active_flag             BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_engineer_id_format CHECK (engineer_id ~ '^ENG_[A-Za-z0-9_-]+$'),
    CONSTRAINT chk_skill_tier CHECK (skill_tier IN ('Junior', 'Standard', 'Senior', 'Specialist')),
    CONSTRAINT chk_employment_type CHECK (employment_type IN ('Internal', 'Authorised_Partner'))
);

-- -----------------------------------------------------------------------------
-- 6. service_tickets (Maps to: PM06 / DS-APE-02)
-- Purpose: Core transactional service call & breakdown log.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.service_tickets (
    ticket_id               VARCHAR(30)   PRIMARY KEY,
    unit_id                 VARCHAR(30)   NOT NULL REFERENCES ape_service.equipment_master(unit_id),
    amc_contract_id         VARCHAR(30)   REFERENCES ape_service.amc_contracts(amc_contract_id),
    parent_ticket_id        VARCHAR(30)   REFERENCES ape_service.service_tickets(ticket_id), -- Links repeat visits
    reported_at             TIMESTAMPTZ   NOT NULL,
    first_response_at       TIMESTAMPTZ,
    resolved_at             TIMESTAMPTZ,
    ticket_type             VARCHAR(30)   NOT NULL, -- Breakdown / Preventive_Maintenance / Installation / Calibration / Warranty
    failure_mode            VARCHAR(60)   NOT NULL DEFAULT 'Unclassified', -- Gasket / Valve / Vacuum_Pump / Sensor / PLC / Heater / Mechanical / Other / Unclassified
    severity                VARCHAR(20)   NOT NULL DEFAULT 'Medium',       -- Critical / High / Medium / Low
    ticket_status           VARCHAR(20)   NOT NULL DEFAULT 'Open',         -- Open / In_Progress / Closed / Cancelled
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
    CONSTRAINT chk_ticket_dates CHECK (resolved_at IS NULL OR resolved_at >= reported_at),
    CONSTRAINT chk_first_resp_dates CHECK (first_response_at IS NULL OR first_response_at >= reported_at),
    CONSTRAINT chk_downtime_nonneg CHECK (downtime_hours IS NULL OR downtime_hours >= 0),
    CONSTRAINT chk_ticket_costs_nonneg CHECK (
        travel_cost_inr >= 0 AND labour_cost_inr >= 0 AND parts_cost_inr >= 0
    ),
    CONSTRAINT chk_ticket_type CHECK (
        ticket_type IN ('Breakdown', 'Preventive_Maintenance', 'Installation', 'Calibration', 'Warranty', 'Other')
    ),
    CONSTRAINT chk_ticket_severity CHECK (severity IN ('Critical', 'High', 'Medium', 'Low')),
    CONSTRAINT chk_ticket_status CHECK (ticket_status IN ('Open', 'In_Progress', 'Closed', 'Cancelled')),
    CONSTRAINT chk_no_self_parent CHECK (parent_ticket_id IS NULL OR parent_ticket_id <> ticket_id)
);

-- -----------------------------------------------------------------------------
-- 7. service_assignments (Maps to: PM11 / DS-APE-04)
-- Purpose: Engineer dispatch, visit sequence, and field travel cost per ticket.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.service_assignments (
    assignment_id           BIGSERIAL     PRIMARY KEY,
    ticket_id               VARCHAR(30)   NOT NULL REFERENCES ape_service.service_tickets(ticket_id),
    engineer_id             VARCHAR(20)   NOT NULL REFERENCES ape_service.engineer_reference(engineer_id),
    visit_number            SMALLINT      NOT NULL DEFAULT 1,
    assigned_at             TIMESTAMPTZ   NOT NULL,
    site_arrival_at         TIMESTAMPTZ,
    site_departure_at       TIMESTAMPTZ,
    visit_outcome           VARCHAR(30)   NOT NULL DEFAULT 'Pending', -- Resolved / Follow_Up_Required / Parts_Awaited / No_Fault_Found / Pending
    travel_distance_km      NUMERIC(8,2),
    travel_cost_inr         NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    allowance_inr           NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_ticket_visit_engineer UNIQUE (ticket_id, visit_number, engineer_id),
    CONSTRAINT chk_visit_num_pos CHECK (visit_number >= 1),
    CONSTRAINT chk_site_times CHECK (
        site_arrival_at IS NULL OR site_departure_at IS NULL OR site_departure_at >= site_arrival_at
    ),
    CONSTRAINT chk_assign_costs_nonneg CHECK (
        (travel_distance_km IS NULL OR travel_distance_km >= 0) AND
        travel_cost_inr >= 0 AND allowance_inr >= 0
    ),
    CONSTRAINT chk_visit_outcome CHECK (
        visit_outcome IN ('Resolved', 'Follow_Up_Required', 'Parts_Awaited', 'No_Fault_Found', 'Pending')
    )
);

-- -----------------------------------------------------------------------------
-- 8. spare_parts_master (Maps to: PM12 / DS-APE-05 Master)
-- Purpose: Standardised spare-parts catalogue, costing, and lead-time reference.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.spare_parts_master (
    part_sku                VARCHAR(40)   PRIMARY KEY,
    part_name               VARCHAR(120)  NOT NULL,
    part_category           VARCHAR(40)   NOT NULL, -- Gasket / Valve / Sensor / Pump / Heater / Electronics / Consumable / Other
    uom                     VARCHAR(15)   NOT NULL DEFAULT 'Nos',
    standard_unit_cost_inr  NUMERIC(10,2) NOT NULL DEFAULT 0.00,
    standard_lead_time_days SMALLINT,
    criticality_tier        VARCHAR(15)   NOT NULL DEFAULT 'Standard', -- Critical / Standard / Consumable
    active_flag             BOOLEAN       NOT NULL DEFAULT TRUE,
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_part_cost_nonneg CHECK (standard_unit_cost_inr >= 0),
    CONSTRAINT chk_part_lead_nonneg CHECK (standard_lead_time_days IS NULL OR standard_lead_time_days >= 0),
    CONSTRAINT chk_part_category CHECK (
        part_category IN ('Gasket', 'Valve', 'Sensor', 'Pump', 'Heater', 'Electronics', 'Consumable', 'Other')
    ),
    CONSTRAINT chk_part_criticality CHECK (criticality_tier IN ('Critical', 'Standard', 'Consumable'))
);

-- -----------------------------------------------------------------------------
-- 9. spare_parts_usage (Maps to: PM12 / DS-APE-05 Usage Log)
-- Purpose: Line-item spare parts consumed per service ticket.
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS ape_service.spare_parts_usage (
    usage_id                BIGSERIAL     PRIMARY KEY,
    ticket_id               VARCHAR(30)   NOT NULL REFERENCES ape_service.service_tickets(ticket_id),
    part_sku                VARCHAR(40)   NOT NULL REFERENCES ape_service.spare_parts_master(part_sku),
    quantity                NUMERIC(10,2) NOT NULL,
    unit_cost_inr           NUMERIC(10,2) NOT NULL,
    line_cost_inr           NUMERIC(12,2) GENERATED ALWAYS AS (quantity * unit_cost_inr) STORED,
    is_warranty_covered     BOOLEAN       NOT NULL DEFAULT FALSE,
    actual_lead_time_days   SMALLINT,
    replaced_at             DATE,
    created_at              TIMESTAMPTZ   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT chk_usage_qty_pos CHECK (quantity > 0),
    CONSTRAINT chk_usage_cost_nonneg CHECK (unit_cost_inr >= 0),
    CONSTRAINT chk_usage_lead_nonneg CHECK (actual_lead_time_days IS NULL OR actual_lead_time_days >= 0)
);

-- =============================================================================
-- INDEXES FOR REPORTING & JOIN PERFORMANCE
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
