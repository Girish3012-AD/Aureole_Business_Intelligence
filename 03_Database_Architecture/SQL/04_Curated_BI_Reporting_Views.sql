-- =============================================================================
-- Aureole Process Equipment (APE) — Service Operations Analytics Pilot
-- File: 04_Curated_BI_Reporting_Views.sql (Stage 4/5 Production BI View Layer)
-- Purpose: Remediates D-06 & D-04 by exposing read-only, non-PII curated
--          analytical views for ape_bi_reader (Power BI Service Account)
--          covering REQ-KPI-02 (MTTR), REQ-KPI-04 (FTFR / Repeat Visit),
--          REQ-KPI-05 (Failure Mode Pareto), and REQ-KPI-08 (AMC Contract Margin)
--          WITHOUT granting base-table access to ape_service.service_tickets
--          (which holds free-text resolution_summary) or ape_service.amc_contracts.
-- Preconditions:
--   1. 03_Database_Architecture/SQL/Database_Schema.sql (v2.0) applied
--   2. 03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql applied
-- Governance: Preserves strict least-privilege RBAC and DEC-016 Track 1 isolation.
-- =============================================================================

SET search_path TO ape_service, public;

-- -----------------------------------------------------------------------------
-- 1. v_bi_ticket_turnaround_diagnostics (Remediates D-06 for REQ-KPI-02 MTTR)
--    Exposes ticket turnaround timestamps and duration hours while excluding
--    free-text resolution_summary and raw cost columns.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW ape_service.v_bi_ticket_turnaround_diagnostics AS
SELECT
    st.ticket_id,
    st.unit_id,
    em.model_type,
    em.product_family,
    em.customer_id,
    cr.client_segment,
    cr.region,
    cr.state_or_country,
    st.ticket_type,
    rtt.display_name AS ticket_type_label,
    st.failure_mode,
    rfm.display_name AS failure_mode_label,
    st.severity,
    st.ticket_status,
    st.is_warranty_claim,
    st.reported_at,
    st.first_response_at,
    st.resolved_at,
    CASE
        WHEN st.first_response_at IS NOT NULL AND st.first_response_at >= st.reported_at
        THEN ROUND((EXTRACT(EPOCH FROM (st.first_response_at - st.reported_at)) / 3600.0)::NUMERIC, 2)
        ELSE NULL
    END AS first_response_hours,
    CASE
        WHEN st.resolved_at IS NOT NULL AND st.resolved_at >= st.reported_at
        THEN ROUND((EXTRACT(EPOCH FROM (st.resolved_at - st.reported_at)) / 3600.0)::NUMERIC, 2)
        ELSE NULL
    END AS turnaround_hours,
    st.downtime_hours
FROM ape_service.service_tickets st
INNER JOIN ape_service.equipment_master em
    ON em.unit_id = st.unit_id
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = em.customer_id
LEFT JOIN ape_service.ref_ticket_types rtt
    ON rtt.ticket_type_code = st.ticket_type
LEFT JOIN ape_service.ref_failure_modes rfm
    ON rfm.failure_mode_code = st.failure_mode;

COMMENT ON VIEW ape_service.v_bi_ticket_turnaround_diagnostics IS
'Curated non-PII BI view for REQ-KPI-02 (MTTR & First-Response Turnaround). Excludes service_tickets.resolution_summary.';

-- -----------------------------------------------------------------------------
-- 2. v_bi_ftf_repeat_diagnostics (Remediates D-06 for REQ-KPI-04 FTFR & Repeat)
--    Pre-aggregates child service_assignments visit counts at 1 row per ticket_id
--    to prevent Cartesian fan-out while enabling ape_bi_reader access.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW ape_service.v_bi_ftf_repeat_diagnostics AS
WITH assignment_visit_rollup AS (
    SELECT
        sa.ticket_id,
        COUNT(*) AS logged_assignment_rows,
        MAX(sa.visit_number) AS max_visit_number
    FROM ape_service.service_assignments sa
    GROUP BY sa.ticket_id
)
SELECT
    st.ticket_id,
    st.unit_id,
    em.model_type,
    em.product_family,
    cr.client_segment,
    cr.region,
    st.ticket_type,
    st.failure_mode,
    st.severity,
    st.ticket_status,
    st.reported_at,
    st.resolved_at,
    st.parent_ticket_id,
    st.first_time_fix_flag,
    st.repeat_visit_flag,
    COALESCE(avr.logged_assignment_rows, 0) AS logged_assignment_rows,
    COALESCE(avr.max_visit_number, 0) AS max_visit_number,
    CASE
        WHEN st.repeat_visit_flag = TRUE
          OR st.parent_ticket_id IS NOT NULL
          OR COALESCE(avr.max_visit_number, 0) > 1
        THEN TRUE
        ELSE FALSE
    END AS derived_repeat_visit_indicator
FROM ape_service.service_tickets st
INNER JOIN ape_service.equipment_master em
    ON em.unit_id = st.unit_id
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = em.customer_id
LEFT JOIN assignment_visit_rollup avr
    ON avr.ticket_id = st.ticket_id;

COMMENT ON VIEW ape_service.v_bi_ftf_repeat_diagnostics IS
'Curated 1-row-per-ticket BI view for REQ-KPI-04 (First-Time Fix Rate & Repeat-Visit Rate). Pre-aggregates service_assignments to prevent fan-out.';

-- -----------------------------------------------------------------------------
-- 3. v_bi_failure_mode_downtime_pareto (Remediates D-06 for REQ-KPI-05 Pareto)
--    Combines failure mode classification, downtime hours, and authoritative
--    v_ticket_cost_summary totals at 1 row per ticket_id.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW ape_service.v_bi_failure_mode_downtime_pareto AS
SELECT
    st.ticket_id,
    st.unit_id,
    em.model_type,
    em.product_family,
    cr.client_segment,
    cr.region,
    st.ticket_type,
    st.failure_mode,
    COALESCE(rfm.display_name, st.failure_mode) AS failure_mode_display_name,
    COALESCE(rfm.classification_status, 'PROPOSED') AS failure_mode_governance_status,
    st.severity,
    st.ticket_status,
    st.is_warranty_claim,
    st.reported_at,
    st.resolved_at,
    st.downtime_hours,
    vcs.effective_travel_cost_inr,
    vcs.labour_cost_inr,
    vcs.effective_parts_cost_inr,
    vcs.total_ticket_cost_inr,
    vcs.cost_source_Precedence
FROM ape_service.service_tickets st
INNER JOIN ape_service.equipment_master em
    ON em.unit_id = st.unit_id
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = em.customer_id
INNER JOIN ape_service.v_ticket_cost_summary vcs
    ON vcs.ticket_id = st.ticket_id
LEFT JOIN ape_service.ref_failure_modes rfm
    ON rfm.failure_mode_code = st.failure_mode;

COMMENT ON VIEW ape_service.v_bi_failure_mode_downtime_pareto IS
'Curated BI view for REQ-KPI-05 (Failure-Mode Pareto, Downtime Share & Cost by Fault Category). Uses v_ticket_cost_summary to prevent double-counting.';

-- -----------------------------------------------------------------------------
-- 4. v_bi_amc_contract_margin (Remediates D-06 & D-04 for REQ-KPI-08 AMC Margin)
--    Pre-aggregates authoritative ticket servicing costs per AMC contract
--    (strictly within contract start_date..end_date) at 1 row per amc_contract_id.
-- -----------------------------------------------------------------------------
CREATE OR REPLACE VIEW ape_service.v_bi_amc_contract_margin AS
WITH contract_ticket_rollup AS (
    SELECT
        ac.amc_contract_id,
        COUNT(vcs.ticket_id) AS serviced_ticket_count,
        COALESCE(SUM(vcs.effective_travel_cost_inr), 0.00)::NUMERIC(12,2) AS contract_travel_cost_inr,
        COALESCE(SUM(vcs.labour_cost_inr), 0.00)::NUMERIC(12,2) AS contract_labour_cost_inr,
        COALESCE(SUM(vcs.effective_parts_cost_inr), 0.00)::NUMERIC(12,2) AS contract_parts_cost_inr,
        COALESCE(SUM(vcs.total_ticket_cost_inr), 0.00)::NUMERIC(12,2) AS total_servicing_cost_inr
    FROM ape_service.amc_contracts ac
    LEFT JOIN ape_service.v_ticket_cost_summary vcs
        ON (
            vcs.amc_contract_id = ac.amc_contract_id
            OR (
                vcs.amc_contract_id IS NULL
                AND vcs.unit_id = ac.unit_id
                AND (vcs.reported_at AT TIME ZONE 'Asia/Kolkata')::DATE BETWEEN ac.start_date AND ac.end_date
            )
        )
    GROUP BY ac.amc_contract_id
)
SELECT
    ac.amc_contract_id,
    ac.unit_id,
    em.model_type,
    em.product_family,
    ac.customer_id,
    cr.client_segment,
    cr.region,
    ac.contract_type,
    ract.display_name AS contract_type_label,
    ac.start_date,
    ac.end_date,
    ac.renewal_status,
    ac.entitled_pm_visits,
    ac.annual_fee_inr,
    ctr.serviced_ticket_count,
    ctr.contract_travel_cost_inr,
    ctr.contract_labour_cost_inr,
    ctr.contract_parts_cost_inr,
    ctr.total_servicing_cost_inr,
    (ac.annual_fee_inr - ctr.total_servicing_cost_inr)::NUMERIC(12,2) AS net_contract_margin_inr,
    CASE
        WHEN ac.annual_fee_inr > 0
        THEN ROUND(((ac.annual_fee_inr - ctr.total_servicing_cost_inr) * 100.0 / ac.annual_fee_inr), 2)
        ELSE NULL
    END AS net_contract_margin_pct
FROM ape_service.amc_contracts ac
INNER JOIN ape_service.equipment_master em
    ON em.unit_id = ac.unit_id
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = ac.customer_id
INNER JOIN contract_ticket_rollup ctr
    ON ctr.amc_contract_id = ac.amc_contract_id
LEFT JOIN ape_service.ref_amc_contract_types ract
    ON ract.contract_type_code = ac.contract_type;

COMMENT ON VIEW ape_service.v_bi_amc_contract_margin IS
'Curated 1-row-per-contract BI view for REQ-KPI-08 (AMC Contract Fee vs. Servicing Cost Margin). Remediates D-04 & D-06.';

-- =============================================================================
-- LEAST-PRIVILEGE GRANTS TO ape_bi_reader AND ape_auditor_readonly (D-06)
-- =============================================================================
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ape_bi_reader') THEN
        GRANT SELECT ON
            ape_service.v_bi_ticket_turnaround_diagnostics,
            ape_service.v_bi_ftf_repeat_diagnostics,
            ape_service.v_bi_failure_mode_downtime_pareto,
            ape_service.v_bi_amc_contract_margin
        TO ape_bi_reader;
    END IF;

    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'ape_auditor_readonly') THEN
        GRANT SELECT ON
            ape_service.v_bi_ticket_turnaround_diagnostics,
            ape_service.v_bi_ftf_repeat_diagnostics,
            ape_service.v_bi_failure_mode_downtime_pareto,
            ape_service.v_bi_amc_contract_margin
        TO ape_auditor_readonly;
    END IF;
END
$$;
