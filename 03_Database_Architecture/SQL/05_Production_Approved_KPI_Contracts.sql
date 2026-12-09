-- =============================================================================
-- Aureole Process Equipment (APE) — Service Operations Analytics Pilot
-- File: 05_Production_Approved_KPI_Contracts.sql
-- Purpose: Production Power BI / ape_bi_reader SQL Query Contracts for all 7
--          implementable Track 1 KPIs (REQ-KPI-01, 02, 04, 05, 06, 07, 08)
--          operating strictly over ape_bi_reader-granted views after applying
--          04_Curated_BI_Reporting_Views.sql (D-06 & D-04 remediation).
-- Governance Controls:
--   - REQ-KPI-03 (MTBF): ZERO SQL contracts coded (BLOCKED_NO_OPERATING_HOURS_SOURCE;
--     requires MC-01 & MC-02 decision on BA-02 proxy vs true runtime counters).
--   - REQ-KPI-09 (Spare-Parts Consumption): DISABLED pending MC-04 & PM12 SCR.
--   - Zero references to Track 2 synthetic objects.
-- =============================================================================

SET search_path TO ape_service, public;

-- -----------------------------------------------------------------------------
-- [Q-KPI-01-PROD] REQ-KPI-01: Installed Base & Active AMC / Warranty Coverage %
-- EXECUTION_ROLE: ape_bi_reader
-- SOURCE_VIEWS: ape_service.equipment_master, ape_service.customer_reference,
--               ape_service.v_equipment_amc_status
-- -----------------------------------------------------------------------------
SELECT
    em.product_family,
    cr.client_segment,
    cr.region,
    COUNT(em.unit_id) AS total_installed_units,
    COUNT(em.install_date) AS commissioned_units_with_install_date,
    COUNT(*) FILTER (WHERE em.install_date IS NULL) AS uncommissioned_or_missing_install_date_units,
    COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Active') AS active_amc_units,
    COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Upcoming') AS upcoming_amc_units,
    COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Expired') AS expired_amc_units,
    COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Unavailable') AS no_amc_units,
    COUNT(*) FILTER (WHERE vas.has_overlapping_active_contracts = TRUE) AS overlapping_amc_anomaly_units,
    ROUND(
        (COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Active') * 100.0)
        / NULLIF(COUNT(em.unit_id), 0),
        2
    ) AS active_amc_coverage_pct
FROM ape_service.equipment_master em
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = em.customer_id
INNER JOIN ape_service.v_equipment_amc_status vas
    ON vas.unit_id = em.unit_id
GROUP BY em.product_family, cr.client_segment, cr.region
ORDER BY total_installed_units DESC, em.product_family, cr.region;

-- -----------------------------------------------------------------------------
-- [Q-KPI-02-PROD] REQ-KPI-02: Mean Time To Repair (MTTR) & First-Response Hours
-- EXECUTION_ROLE: ape_bi_reader
-- SOURCE_VIEWS: ape_service.v_bi_ticket_turnaround_diagnostics (04_Curated_BI_Reporting_Views.sql)
-- -----------------------------------------------------------------------------
SELECT
    vtd.product_family,
    vtd.region,
    vtd.ticket_type,
    vtd.severity,
    COUNT(vtd.ticket_id) AS total_logged_tickets,
    COUNT(vtd.turnaround_hours) AS resolved_tickets_with_valid_timestamps,
    COUNT(*) FILTER (WHERE vtd.resolved_at IS NULL) AS open_or_unresolved_tickets,
    ROUND(AVG(vtd.turnaround_hours), 2) AS mttr_all_resolved_hours,
    ROUND(
        AVG(vtd.turnaround_hours) FILTER (WHERE vtd.ticket_type = 'Breakdown'),
        2
    ) AS mttr_breakdown_only_hours,
    ROUND(
        PERCENTILE_CONT(0.50) WITHIN GROUP (ORDER BY vtd.turnaround_hours)::NUMERIC,
        2
    ) AS median_turnaround_hours,
    ROUND(AVG(vtd.first_response_hours), 2) AS avg_first_response_hours
FROM ape_service.v_bi_ticket_turnaround_diagnostics vtd
GROUP BY vtd.product_family, vtd.region, vtd.ticket_type, vtd.severity
ORDER BY total_logged_tickets DESC, vtd.product_family;

-- -----------------------------------------------------------------------------
-- [Q-KPI-03-PROD] REQ-KPI-03: Mean Time Between Failures (MTBF)
-- STATUS: BLOCKED_NO_OPERATING_HOURS_SOURCE (BA-02 / MC-01 / MC-02)
-- NOTE: No SQL query is coded for REQ-KPI-03 to prevent unapproved calendar-time
--       proxy assumptions from masquerading as true machine runtime MTBF.
-- -----------------------------------------------------------------------------

-- -----------------------------------------------------------------------------
-- [Q-KPI-04-PROD] REQ-KPI-04: First-Time Fix Rate (FTFR) & Repeat-Visit Rate
-- EXECUTION_ROLE: ape_bi_reader
-- SOURCE_VIEWS: ape_service.v_bi_ftf_repeat_diagnostics (04_Curated_BI_Reporting_Views.sql)
-- -----------------------------------------------------------------------------
SELECT
    vfr.product_family,
    vfr.region,
    vfr.ticket_type,
    COUNT(vfr.ticket_id) AS total_tickets,
    COUNT(*) FILTER (WHERE vfr.resolved_at IS NOT NULL) AS resolved_tickets,
    COUNT(*) FILTER (WHERE vfr.first_time_fix_flag IS NOT NULL) AS tickets_with_explicit_ftf_flag,
    COUNT(*) FILTER (WHERE vfr.first_time_fix_flag = TRUE) AS explicit_first_time_fix_tickets,
    ROUND(
        (COUNT(*) FILTER (WHERE vfr.first_time_fix_flag = TRUE) * 100.0)
        / NULLIF(COUNT(*) FILTER (WHERE vfr.first_time_fix_flag IS NOT NULL), 0),
        2
    ) AS explicit_ftfr_pct,
    COUNT(*) FILTER (WHERE vfr.derived_repeat_visit_indicator = TRUE) AS repeat_visit_tickets,
    ROUND(
        (COUNT(*) FILTER (WHERE vfr.derived_repeat_visit_indicator = TRUE) * 100.0)
        / NULLIF(COUNT(vfr.ticket_id), 0),
        2
    ) AS repeat_visit_rate_pct
FROM ape_service.v_bi_ftf_repeat_diagnostics vfr
GROUP BY vfr.product_family, vfr.region, vfr.ticket_type
ORDER BY total_tickets DESC, vfr.product_family;

-- -----------------------------------------------------------------------------
-- [Q-KPI-05-PROD] REQ-KPI-05: Failure-Mode Pareto, Downtime Share & Cost Impact
-- EXECUTION_ROLE: ape_bi_reader
-- SOURCE_VIEWS: ape_service.v_bi_failure_mode_downtime_pareto (04_Curated_BI_Reporting_Views.sql)
-- -----------------------------------------------------------------------------
WITH failure_mode_totals AS (
    SELECT
        vfp.product_family,
        vfp.failure_mode,
        vfp.failure_mode_display_name,
        vfp.failure_mode_governance_status,
        COUNT(vfp.ticket_id) AS ticket_count,
        COALESCE(SUM(vfp.downtime_hours), 0.00)::NUMERIC(12,2) AS total_downtime_hours,
        COALESCE(SUM(vfp.total_ticket_cost_inr), 0.00)::NUMERIC(12,2) AS total_failure_cost_inr
    FROM ape_service.v_bi_failure_mode_downtime_pareto vfp
    GROUP BY
        vfp.product_family,
        vfp.failure_mode,
        vfp.failure_mode_display_name,
        vfp.failure_mode_governance_status
)
SELECT
    fmt.product_family,
    fmt.failure_mode,
    fmt.failure_mode_display_name,
    fmt.failure_mode_governance_status,
    fmt.ticket_count,
    ROUND(
        (fmt.ticket_count * 100.0) / NULLIF(SUM(fmt.ticket_count) OVER (PARTITION BY fmt.product_family), 0),
        2
    ) AS family_ticket_share_pct,
    fmt.total_downtime_hours,
    ROUND(
        (fmt.total_downtime_hours * 100.0) / NULLIF(SUM(fmt.total_downtime_hours) OVER (PARTITION BY fmt.product_family), 0),
        2
    ) AS family_downtime_share_pct,
    fmt.total_failure_cost_inr
FROM failure_mode_totals fmt
ORDER BY fmt.product_family, fmt.ticket_count DESC, fmt.total_downtime_hours DESC;

-- -----------------------------------------------------------------------------
-- [Q-KPI-06-PROD] REQ-KPI-06: Warranty Claim Rate & Warranty Servicing Cost
-- EXECUTION_ROLE: ape_bi_reader
-- SOURCE_VIEWS: ape_service.v_ticket_cost_summary, ape_service.equipment_master,
--               ape_service.customer_reference
-- -----------------------------------------------------------------------------
SELECT
    em.product_family,
    em.model_type,
    cr.region,
    COUNT(DISTINCT em.unit_id) AS installed_units,
    COUNT(vcs.ticket_id) AS total_tickets,
    COUNT(vcs.ticket_id) FILTER (WHERE vcs.is_warranty_claim = TRUE) AS warranty_claim_tickets,
    ROUND(
        (COUNT(vcs.ticket_id) FILTER (WHERE vcs.is_warranty_claim = TRUE) * 100.0)
        / NULLIF(COUNT(vcs.ticket_id), 0),
        2
    ) AS warranty_ticket_share_pct,
    COALESCE(
        SUM(vcs.total_ticket_cost_inr) FILTER (WHERE vcs.is_warranty_claim = TRUE),
        0.00
    )::NUMERIC(12,2) AS total_warranty_servicing_cost_inr,
    COALESCE(
        SUM(vcs.total_ticket_cost_inr) FILTER (WHERE vcs.is_warranty_claim = FALSE),
        0.00
    )::NUMERIC(12,2) AS total_non_warranty_servicing_cost_inr
FROM ape_service.equipment_master em
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = em.customer_id
LEFT JOIN ape_service.v_ticket_cost_summary vcs
    ON vcs.unit_id = em.unit_id
GROUP BY em.product_family, em.model_type, cr.region
ORDER BY total_warranty_servicing_cost_inr DESC, em.product_family;

-- -----------------------------------------------------------------------------
-- [Q-KPI-07-PROD] REQ-KPI-07: Total Service Cost Breakdown (Travel vs Labour vs Parts)
-- EXECUTION_ROLE: ape_bi_reader
-- SOURCE_VIEWS: ape_service.v_ticket_cost_summary, ape_service.equipment_master,
--               ape_service.customer_reference
-- -----------------------------------------------------------------------------
SELECT
    em.product_family,
    cr.region,
    vcs.ticket_type,
    vcs.cost_source_Precedence,
    COUNT(vcs.ticket_id) AS ticket_count,
    COALESCE(SUM(vcs.effective_travel_cost_inr), 0.00)::NUMERIC(12,2) AS total_travel_cost_inr,
    COALESCE(SUM(vcs.labour_cost_inr), 0.00)::NUMERIC(12,2) AS total_labour_cost_inr,
    COALESCE(SUM(vcs.effective_parts_cost_inr), 0.00)::NUMERIC(12,2) AS total_parts_cost_inr,
    COALESCE(SUM(vcs.total_ticket_cost_inr), 0.00)::NUMERIC(12,2) AS grand_total_service_cost_inr,
    ROUND(AVG(vcs.total_ticket_cost_inr), 2) AS avg_cost_per_ticket_inr
FROM ape_service.v_ticket_cost_summary vcs
INNER JOIN ape_service.equipment_master em
    ON em.unit_id = vcs.unit_id
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = em.customer_id
GROUP BY em.product_family, cr.region, vcs.ticket_type, vcs.cost_source_Precedence
ORDER BY grand_total_service_cost_inr DESC, em.product_family;

-- -----------------------------------------------------------------------------
-- [Q-KPI-08-PROD] REQ-KPI-08: AMC Contract Cost vs. Annual Fee Margin
-- EXECUTION_ROLE: ape_bi_reader
-- SOURCE_VIEWS: ape_service.v_bi_amc_contract_margin (04_Curated_BI_Reporting_Views.sql)
-- -----------------------------------------------------------------------------
SELECT
    vam.product_family,
    vam.region,
    vam.contract_type,
    vam.renewal_status,
    COUNT(vam.amc_contract_id) AS contract_count,
    SUM(vam.serviced_ticket_count) AS total_serviced_tickets,
    COALESCE(SUM(vam.annual_fee_inr), 0.00)::NUMERIC(12,2) AS total_annual_fee_inr,
    COALESCE(SUM(vam.total_servicing_cost_inr), 0.00)::NUMERIC(12,2) AS total_servicing_cost_inr,
    COALESCE(SUM(vam.net_contract_margin_inr), 0.00)::NUMERIC(12,2) AS total_net_margin_inr,
    CASE
        WHEN SUM(vam.annual_fee_inr) > 0
        THEN ROUND(((SUM(vam.annual_fee_inr) - SUM(vam.total_servicing_cost_inr)) * 100.0 / SUM(vam.annual_fee_inr)), 2)
        ELSE NULL
    END AS portfolio_net_margin_pct
FROM ape_service.v_bi_amc_contract_margin vam
GROUP BY vam.product_family, vam.region, vam.contract_type, vam.renewal_status
ORDER BY total_annual_fee_inr DESC, vam.product_family;
