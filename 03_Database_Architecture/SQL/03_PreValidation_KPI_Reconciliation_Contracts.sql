-- =============================================================================
-- Aureole Process Equipment (APE) — Batch 4, Slice 4 (DEC-023)
-- File:   03_Database_Architecture/SQL/03_PreValidation_KPI_Reconciliation_Contracts.sql
-- Status: PROPOSED — PRE-VALIDATION READ-ONLY SELECT CONTRACTS ONLY (0/9 KPIs Approved)
-- Scope:  Track 1 ONLY (ape_service + Slice 2 staging; zero schema changes, zero DML)
-- Guards:
--   * Strictly read-only SELECT / WITH ... SELECT statements (no DDL/DML/COPY/GRANT).
--   * Zero real company data (MC-01..MC-06 PENDING; Stage 3B BLOCKED).
--   * REQ-KPI-03 (MTBF) has ZERO executable SQL (hard hold pending all 4 MC-04 criteria).
--   * REQ-KPI-09 (Spare Parts) retains quantity & line_cost_inr for reconciliation &
--     validation, and remains CONDITIONAL TIER 2 (disabled pending PM12 & SCR).
--   * EXT-03..EXT-10 remain non-DDL / blocked; SMAP-123 & SMAP-125 remain excluded.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-01-A (REQ-KPI-01)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Pending MC-04, MC-02, BA-01, PM01)
-- EXECUTION_ROLE: ape_bi_reader (or ape_etl_writer / ape_ddl_owner)
-- GRAIN: 1 row per (product_family, model_type, control_type, lifecycle_status, region, client_segment)
-- JOIN_ASSUMPTIONS: equipment_master.customer_id -> customer_reference.customer_id (NOT NULL FK);
--   customer_reference.client_segment -> ref_client_segments.segment_code (FK).
-- DENOMINATOR: All rows in ape_service.equipment_master (retains NULL install_date per DEC-009).
-- NULL_TREATMENT: NULL install_date rows INCLUDED in fleet counts and flagged separately;
--   non-blank defaults handle region/state/segment ('Unknown'/'UNCLASSIFIED').
-- VALIDATION_EXPECTATION: SUM(total_fleet_units) = (SELECT COUNT(*) FROM ape_service.equipment_master);
--   zero row loss across joins; track UNCLASSIFIED segment count transparently.
-- -----------------------------------------------------------------------------
SELECT
    em.product_family,
    em.model_type,
    em.control_type,
    em.lifecycle_status,
    cr.region,
    cr.client_segment,
    COALESCE(rcs.display_name, cr.client_segment) AS client_segment_display_name,
    COUNT(em.unit_id) AS total_fleet_units,
    COUNT(em.install_date) AS units_with_install_date,
    COUNT(*) FILTER (WHERE em.install_date IS NULL) AS units_missing_install_date
FROM ape_service.equipment_master em
INNER JOIN ape_service.customer_reference cr
    ON cr.customer_id = em.customer_id
LEFT JOIN ape_service.ref_client_segments rcs
    ON rcs.segment_code = cr.client_segment
GROUP BY
    em.product_family,
    em.model_type,
    em.control_type,
    em.lifecycle_status,
    cr.region,
    cr.client_segment,
    COALESCE(rcs.display_name, cr.client_segment)
ORDER BY
    total_fleet_units DESC,
    em.product_family,
    em.model_type;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-01-B (REQ-KPI-01)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Pending PM01 Profiling & BA-03)
-- EXECUTION_ROLE: ape_bi_reader (or ape_etl_writer / ape_ddl_owner)
-- GRAIN: Summary coverage row (Part 1) and 1 row per age bracket/model_type (Part 2)
-- JOIN_ASSUMPTIONS: Single-table scan over ape_service.equipment_master (1:1 per unit_id).
-- DENOMINATOR: Part 1 = COUNT(*) full fleet; Part 2 = COUNT(*) WHERE install_date IS NOT NULL.
-- NULL_TREATMENT: NULL install_date strictly EXCLUDED from age calculation per DEC-009 & VR-EQP-04.
-- VALIDATION_EXPECTATION: total_fleet_units = aged_cohort_units + missing_install_date_units;
--   age_years >= 0 when CURRENT_DATE >= install_date (future dates flagged separately if present).
-- -----------------------------------------------------------------------------
SELECT
    COUNT(em.unit_id) AS total_fleet_units,
    COUNT(em.install_date) AS aged_cohort_units,
    COUNT(*) FILTER (WHERE em.install_date IS NULL) AS missing_install_date_units,
    ROUND(
        100.0 * COUNT(em.install_date) / NULLIF(COUNT(em.unit_id), 0),
        2
    ) AS install_date_coverage_pct,
    COUNT(*) FILTER (WHERE em.install_date > CURRENT_DATE) AS future_install_date_outliers
FROM ape_service.equipment_master em;

SELECT
    em.product_family,
    em.model_type,
    COUNT(em.unit_id) AS aged_cohort_units,
    ROUND(AVG((CURRENT_DATE - em.install_date)::NUMERIC / 365.25), 2) AS avg_calendar_age_years,
    MIN(em.install_date) AS earliest_install_date,
    MAX(em.install_date) AS latest_install_date
FROM ape_service.equipment_master em
WHERE em.install_date IS NOT NULL
  AND em.install_date <= CURRENT_DATE
GROUP BY
    em.product_family,
    em.model_type
ORDER BY
    aged_cohort_units DESC,
    em.product_family,
    em.model_type;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-02-A (REQ-KPI-02)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Raw Elapsed Calendar Diagnostic ONLY; Official
--   Working-Hours SLA Calendar, Closed Status Filter & EXT-04 BLOCKED ON MC-02 / OQ-15)
-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (ape_bi_reader lacks SELECT on service_tickets in Slice 2)
-- GRAIN: 1 row per (ticket_status, severity)
-- JOIN_ASSUMPTIONS: Single-table aggregation over ape_service.service_tickets.
-- DENOMINATOR: Closed turnaround averages use COUNT(*) FILTER (WHERE resolved_at IS NOT NULL);
--   response diagnostics use COUNT(*) FILTER (WHERE first_response_at IS NOT NULL).
--   Open tickets (resolved_at IS NULL) are counted strictly separately as open backlog.
-- NULL_TREATMENT: NULL first_response_at / resolved_at never coerced to CURRENT_TIMESTAMP in MTTR.
-- VALIDATION_EXPECTATION: Zero rows with first_response_at < reported_at or resolved_at < reported_at
--   (enforced by chk_first_resp_dates & chk_ticket_dates / VR-TKT-03); open_backlog_count + closed_count = total.
-- -----------------------------------------------------------------------------
SELECT
    st.ticket_status,
    st.severity,
    COUNT(st.ticket_id) AS total_tickets,
    COUNT(*) FILTER (WHERE st.resolved_at IS NOT NULL) AS resolved_timestamp_tickets,
    COUNT(*) FILTER (WHERE st.resolved_at IS NULL) AS open_or_unresolved_tickets,
    COUNT(*) FILTER (WHERE st.first_response_at IS NOT NULL) AS first_response_recorded_tickets,
    ROUND(
        AVG(EXTRACT(EPOCH FROM (st.first_response_at - st.reported_at)) / 3600.0)
            FILTER (WHERE st.first_response_at IS NOT NULL),
        2
    ) AS raw_calendar_avg_first_response_hours_unvalidated,
    ROUND(
        (
            PERCENTILE_CONT(0.5) WITHIN GROUP (
                ORDER BY EXTRACT(EPOCH FROM (st.resolved_at - st.reported_at)) / 3600.0
            ) FILTER (WHERE st.resolved_at IS NOT NULL)
        )::NUMERIC,
        2
    ) AS raw_calendar_median_resolution_hours_unvalidated,
    ROUND(
        AVG(EXTRACT(EPOCH FROM (st.resolved_at - st.reported_at)) / 3600.0)
            FILTER (WHERE st.resolved_at IS NOT NULL),
        2
    ) AS raw_calendar_avg_resolution_hours_unvalidated,
    COUNT(*) FILTER (
        WHERE (st.first_response_at IS NOT NULL AND st.first_response_at < st.reported_at)
           OR (st.resolved_at IS NOT NULL AND st.resolved_at < st.reported_at)
    ) AS chronological_inversion_count
FROM ape_service.service_tickets st
GROUP BY
    st.ticket_status,
    st.severity
ORDER BY
    total_tickets DESC,
    st.ticket_status,
    st.severity;

-- -----------------------------------------------------------------------------
-- CONTRACT: REQ-KPI-03 (MTBF) — HARD GOVERNANCE HOLD (EXT-09 / FLD-172 / VR-KPI-01)
-- STATUS: BLOCKED — PENDING DEFINITION (0/4 MC-04 Criteria Resolved; OQ-07..OQ-10 OPEN)
-- PERMISSION: ZERO EXECUTABLE SQL AUTHORISED.
--   Do NOT author, estimate, or deploy any MTBF numerator, denominator, failure-reset
--   window, operating-hours vs calendar-days calculation, or plc_cycle_logs (PM14/EXT-05)
--   query until written MC-04 / MC-02 executive definition sign-off is obtained.
-- -----------------------------------------------------------------------------

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-04-A (REQ-KPI-04)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Structural Flag & Parent-Link Diagnostic ONLY;
--   N-Day Repeat Window & Qualifying Ticket Types BLOCKED ON MC-02 BA-05 / OQ-15)
-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (ape_bi_reader lacks SELECT on service_tickets & service_assignments)
-- GRAIN: 1 row per ticket_type (after pre-aggregating service_assignments to 1 row per ticket_id)
-- JOIN_ASSUMPTIONS: Pre-aggregated CTE assign_counts (1:1 on ticket_id) prevents 1:N visit fan-out.
-- DENOMINATOR: total_tickets per ticket_type (unfiltered prior to MC-02 breakdown type ruling).
-- NULL_TREATMENT: first_time_fix_flag is nullable tri-state; track NULL count explicitly rather than
--   assuming TRUE or FALSE before Stage 3B profiling.
-- VALIDATION_EXPECTATION: sum(total_tickets) = (SELECT COUNT(*) FROM ape_service.service_tickets);
--   zero self-parent rows (parent_ticket_id = ticket_id blocked by chk_no_self_parent / VR-TKT-07).
-- -----------------------------------------------------------------------------
WITH assign_counts AS (
    SELECT
        sa.ticket_id,
        COUNT(sa.assignment_id) AS assignment_visit_rows,
        MAX(sa.visit_number) AS max_visit_number
    FROM ape_service.service_assignments sa
    GROUP BY sa.ticket_id
)
SELECT
    st.ticket_type,
    COUNT(st.ticket_id) AS total_tickets,
    COUNT(*) FILTER (WHERE st.first_time_fix_flag IS TRUE) AS source_ftf_true_count,
    COUNT(*) FILTER (WHERE st.first_time_fix_flag IS FALSE) AS source_ftf_false_count,
    COUNT(*) FILTER (WHERE st.first_time_fix_flag IS NULL) AS source_ftf_null_count,
    COUNT(*) FILTER (WHERE st.repeat_visit_flag IS TRUE) AS source_repeat_flag_true_count,
    COUNT(*) FILTER (WHERE st.parent_ticket_id IS NOT NULL) AS explicit_parent_linked_count,
    COUNT(*) FILTER (WHERE COALESCE(ac.assignment_visit_rows, 0) > 1 OR COALESCE(ac.max_visit_number, 0) > 1) AS multi_visit_assignment_ticket_count,
    COUNT(*) FILTER (WHERE st.parent_ticket_id = st.ticket_id) AS self_parent_violations
FROM ape_service.service_tickets st
LEFT JOIN assign_counts ac
    ON ac.ticket_id = st.ticket_id
GROUP BY
    st.ticket_type
ORDER BY
    total_tickets DESC,
    st.ticket_type;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-05-A (REQ-KPI-05)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Taxonomy Pending MC-02 BA-04 / OQ-16;
--   EXT-08 attribution_group Remains UNCONFIRMED / EXCLUDED)
-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (ape_bi_reader lacks SELECT on service_tickets)
-- GRAIN: 1 row per (product_family, model_type, failure_mode)
-- JOIN_ASSUMPTIONS: service_tickets.unit_id -> equipment_master.unit_id;
--   service_tickets.failure_mode -> ref_failure_modes.failure_mode_code.
--   NOTE (Source Discrepancy D-04): Uses service_tickets rather than v_ticket_cost_summary because
--   v_ticket_cost_summary does not project downtime_hours.
-- DENOMINATOR: All rows in ape_service.service_tickets for total share & 'UNCLASSIFIED' share checks.
-- NULL_TREATMENT: NULL downtime_hours counted separately via downtime_recorded_count; COALESCE(downtime_hours, 0)
--   only inside total_downtime_hours sum (averages average non-NULL values only).
-- VALIDATION_EXPECTATION: SUM(ticket_count) = (SELECT COUNT(*) FROM ape_service.service_tickets);
--   zero rows with downtime_hours < 0 (chk_downtime_nonneg); monitor downtime_hours > 720 outliers (VR-TKT-05).
-- -----------------------------------------------------------------------------
SELECT
    em.product_family,
    em.model_type,
    st.failure_mode,
    COALESCE(rfm.display_name, st.failure_mode) AS failure_mode_display_name,
    COUNT(st.ticket_id) AS ticket_count,
    COUNT(*) FILTER (WHERE st.failure_mode = 'UNCLASSIFIED') AS unclassified_failure_mode_count,
    COUNT(st.downtime_hours) AS downtime_recorded_count,
    ROUND(COALESCE(SUM(st.downtime_hours), 0.00), 2) AS total_downtime_hours,
    ROUND(AVG(st.downtime_hours), 2) AS avg_recorded_downtime_hours,
    COUNT(*) FILTER (WHERE st.downtime_hours > 720.00) AS prolonged_downtime_gt720h_outliers,
    COUNT(*) FILTER (WHERE st.downtime_hours < 0.00) AS negative_downtime_violations
FROM ape_service.service_tickets st
INNER JOIN ape_service.equipment_master em
    ON em.unit_id = st.unit_id
LEFT JOIN ape_service.ref_failure_modes rfm
    ON rfm.failure_mode_code = st.failure_mode
GROUP BY
    em.product_family,
    em.model_type,
    st.failure_mode,
    COALESCE(rfm.display_name, st.failure_mode)
ORDER BY
    total_downtime_hours DESC,
    ticket_count DESC,
    em.product_family,
    em.model_type,
    st.failure_mode;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-06-A (REQ-KPI-06)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Pending MC-02/03 BA-07 & GST FLD-173; PM04 Trigger
--   FLD-174; EXT-03 assignment_count; EXT-07 visit labour; PM11/PM12 disabled absent SCR)
-- EXECUTION_ROLE: ape_bi_reader (or ape_etl_writer / ape_ddl_owner)
-- GRAIN: 1 row per (is_warranty_claim, travel_cost_source, parts_cost_source)
-- JOIN_ASSUMPTIONS: Strictly queries ape_service.v_ticket_cost_summary (1:1 per ticket_id) +
--   1:1 lookup to ape_service.equipment_master on unit_id. NEVER joins raw child tables directly.
-- DENOMINATOR: All tickets in ape_service.v_ticket_cost_summary.
-- NULL_TREATMENT: View coerces missing child sums to 0.00 and header/total outputs are non-NULL >= 0;
--   warranty_end_date comparison guards IS NOT NULL explicitly (no implied PM04 start rule).
-- VALIDATION_EXPECTATION: 100.00% reconciliation against SUM(v_ticket_cost_summary.authoritative_total_cost_inr);
--   tracks out-of-warranty override candidates when reported_at::date > warranty_end_date.
-- -----------------------------------------------------------------------------
SELECT
    tcs.is_warranty_claim,
    tcs.travel_cost_source,
    tcs.parts_cost_source,
    COUNT(tcs.ticket_id) AS ticket_count,
    SUM(tcs.authoritative_travel_cost_inr) AS total_authoritative_travel_cost_inr,
    SUM(tcs.authoritative_allowance_inr) AS total_authoritative_allowance_inr,
    SUM(tcs.authoritative_labour_cost_inr) AS total_authoritative_labour_cost_inr,
    SUM(tcs.authoritative_parts_cost_inr) AS total_authoritative_parts_cost_inr,
    SUM(tcs.authoritative_total_cost_inr) AS total_authoritative_service_cost_inr,
    COUNT(*) FILTER (
        WHERE tcs.is_warranty_claim IS TRUE
          AND em.warranty_end_date IS NOT NULL
          AND (tcs.reported_at AT TIME ZONE 'Asia/Kolkata')::DATE > em.warranty_end_date
    ) AS out_of_warranty_claim_override_candidates
FROM ape_service.v_ticket_cost_summary tcs
INNER JOIN ape_service.equipment_master em
    ON em.unit_id = tcs.unit_id
GROUP BY
    tcs.is_warranty_claim,
    tcs.travel_cost_source,
    tcs.parts_cost_source
ORDER BY
    tcs.is_warranty_claim DESC,
    total_authoritative_service_cost_inr DESC;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-06-B (REQ-KPI-06)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Zero-Fan-Out Mathematical Parity Check)
-- EXECUTION_ROLE: ape_bi_reader (or ape_etl_writer / ape_ddl_owner)
-- GRAIN: Single-row global reconciliation summary across v_ticket_cost_summary
-- JOIN_ASSUMPTIONS: Direct view aggregation (1 row per ticket_id inside v_ticket_cost_summary).
-- DENOMINATOR: COUNT(ticket_id) = total rows in ape_service.v_ticket_cost_summary.
-- NULL_TREATMENT: Non-NULL NUMERIC(12,2) sums (COALESCE only on empty table aggregate -> 0.00).
-- VALIDATION_EXPECTATION: component_vs_total_delta_inr MUST equal 0.00;
--   flags VR-TKT-08 header-vs-child variance counts for Stage 4/5 DQ audit.
-- -----------------------------------------------------------------------------
SELECT
    COUNT(tcs.ticket_id) AS total_tickets_in_view,
    COALESCE(SUM(tcs.authoritative_total_cost_inr), 0.00) AS sum_authoritative_total_inr,
    COALESCE(SUM(
        tcs.authoritative_travel_cost_inr
        + tcs.authoritative_allowance_inr
        + tcs.authoritative_labour_cost_inr
        + tcs.authoritative_parts_cost_inr
    ), 0.00) AS sum_authoritative_components_inr,
    COALESCE(SUM(tcs.authoritative_total_cost_inr), 0.00) - COALESCE(SUM(
        tcs.authoritative_travel_cost_inr
        + tcs.authoritative_allowance_inr
        + tcs.authoritative_labour_cost_inr
        + tcs.authoritative_parts_cost_inr
    ), 0.00) AS component_vs_total_delta_inr,
    COUNT(*) FILTER (WHERE tcs.travel_cost_source = 'CHILD_ASSIGNMENTS' AND tcs.travel_cost_variance_inr <> 0.00) AS child_travel_variance_ticket_count,
    COUNT(*) FILTER (WHERE tcs.parts_cost_source = 'CHILD_PARTS_USAGE' AND tcs.parts_cost_variance_inr <> 0.00) AS child_parts_variance_ticket_count
FROM ape_service.v_ticket_cost_summary tcs;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-07-A (REQ-KPI-07)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Pending MC-02 BA-06 AMC Existence & Grace Days)
-- EXECUTION_ROLE: ape_bi_reader (or ape_etl_writer / ape_ddl_owner)
-- GRAIN: 1 row per derived_amc_status across v_equipment_amc_status (4-state partition + renewal buckets)
-- JOIN_ASSUMPTIONS: Single-view scan of ape_service.v_equipment_amc_status (guaranteed 1 row per unit_id).
-- DENOMINATOR: Total installed equipment fleet COUNT(*) from ape_service.equipment_master.
-- NULL_TREATMENT: Cancelled or missing contracts resolve to 'Unavailable' with NULL current_amc_contract_id
--   and NULL days_until_expiry; renewal buckets filter derived_amc_status = 'Active' explicitly.
-- VALIDATION_EXPECTATION: SUM(unit_count) across all states MUST equal COUNT(equipment_master.unit_id);
--   pipeline buckets are mutually exclusive and cover 0..30, 31..60, and 61..90 days until expiry.
-- -----------------------------------------------------------------------------
WITH fleet_total AS (
    SELECT COUNT(*) AS expected_fleet_units
    FROM ape_service.equipment_master
)
SELECT
    vas.derived_amc_status,
    COUNT(vas.unit_id) AS unit_count,
    ROUND(
        100.0 * COUNT(vas.unit_id) / NULLIF(MAX(ft.expected_fleet_units), 0),
        2
    ) AS fleet_share_pct,
    MAX(ft.expected_fleet_units) AS expected_fleet_units,
    COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Active' AND vas.days_until_expiry BETWEEN 0 AND 30) AS expiring_0_30_days_units,
    COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Active' AND vas.days_until_expiry BETWEEN 31 AND 60) AS expiring_31_60_days_units,
    COUNT(*) FILTER (WHERE vas.derived_amc_status = 'Active' AND vas.days_until_expiry BETWEEN 61 AND 90) AS expiring_61_90_days_units,
    COUNT(*) FILTER (WHERE vas.has_overlapping_active_contracts IS TRUE) AS overlapping_active_units
FROM ape_service.v_equipment_amc_status vas
CROSS JOIN fleet_total ft
GROUP BY
    vas.derived_amc_status
ORDER BY
    CASE vas.derived_amc_status
        WHEN 'Active' THEN 1
        WHEN 'Upcoming' THEN 2
        WHEN 'Expired' THEN 3
        ELSE 4
    END;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-07-B (REQ-KPI-07)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Commercial Margin Interpretation BLOCKED ON
--   MC-02/03 OQ-14 GST Parity, EXT-06 OQ-12 Blanket AMCs, & Unlinked Ticket Fallback)
-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (ape_bi_reader lacks SELECT on amc_contracts in Slice 2)
-- GRAIN: 1 row per amc_contracts.amc_contract_id (via pre-aggregated ticket_cost CTE)
-- JOIN_ASSUMPTIONS: Pre-aggregated CTE ticket_cost_by_contract (1:1 on amc_contract_id) prevents
--   1:N ticket fan-out multiplying ac.annual_fee_inr. Second scalar check surfaces tickets on Active
--   units where st.amc_contract_id IS NULL.
-- DENOMINATOR: All rows in ape_service.amc_contracts (1 contract row per unit_id per DDL v2.0).
-- NULL_TREATMENT: Contracts with zero linked tickets return linked_ticket_count = 0 & cost = 0.00.
-- VALIDATION_EXPECTATION: Pre-validated margin arithmetic ONLY after OQ-12 blanket check & OQ-14 GST parity;
--   SUM(linked_authoritative_cost_inr) <= total linked ticket cost in v_ticket_cost_summary.
-- -----------------------------------------------------------------------------
WITH ticket_cost_by_contract AS (
    SELECT
        tcs.amc_contract_id,
        COUNT(tcs.ticket_id) AS linked_ticket_count,
        COALESCE(SUM(tcs.authoritative_total_cost_inr), 0.00) AS linked_authoritative_cost_inr
    FROM ape_service.v_ticket_cost_summary tcs
    WHERE tcs.amc_contract_id IS NOT NULL
    GROUP BY tcs.amc_contract_id
)
SELECT
    ac.amc_contract_id,
    ac.unit_id,
    ac.customer_id,
    ac.contract_type,
    ac.start_date,
    ac.end_date,
    ac.renewal_status,
    ac.annual_fee_inr,
    COALESCE(tcc.linked_ticket_count, 0) AS linked_ticket_count,
    COALESCE(tcc.linked_authoritative_cost_inr, 0.00) AS linked_authoritative_cost_inr,
    (ac.annual_fee_inr - COALESCE(tcc.linked_authoritative_cost_inr, 0.00)) AS gross_contract_margin_unverified_gst_inr
FROM ape_service.amc_contracts ac
LEFT JOIN ticket_cost_by_contract tcc
    ON tcc.amc_contract_id = ac.amc_contract_id
ORDER BY
    ac.end_date DESC,
    ac.amc_contract_id;

SELECT
    COUNT(tcs.ticket_id) AS unlinked_tickets_on_currently_active_amc_units,
    COALESCE(SUM(tcs.authoritative_total_cost_inr), 0.00) AS unlinked_tickets_cost_inr
FROM ape_service.v_ticket_cost_summary tcs
INNER JOIN ape_service.v_equipment_amc_status vas
    ON vas.unit_id = tcs.unit_id
WHERE tcs.amc_contract_id IS NULL
  AND vas.derived_amc_status = 'Active';

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-08-A (REQ-KPI-08)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Slice 2 Staging Tables Validated in Isolated
--   PG 16.14 Dev ONLY; Gate 8 Shared/Prod Deployment PENDING)
-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (staging.* access intentionally denied to ape_bi_reader)
-- GRAIN: 1 row per batch_id (Query 1) and 1 row per (source_dataset_id, rule_id, severity, resolution_status) (Query 2)
-- JOIN_ASSUMPTIONS: Pre-aggregated quarantine summary per batch_id joined 1:1 to staging.ingestion_batch_log.
-- DENOMINATOR: source_row_count per committed/dry-run batch in staging.ingestion_batch_log.
-- NULL_TREATMENT: Batches with zero quarantined rows return quarantined_table_rows = 0.
-- VALIDATION_EXPECTATION: mass_balance_delta = 0 for every DRY_RUN_PASS / COMMITTED batch
--   (enforced by chk_stg_batch_mass_balance / VR-STG-02); VR-TKT-02 tracks orphan unit_id rate %.
-- -----------------------------------------------------------------------------
WITH quar_by_batch AS (
    SELECT
        dq.batch_id,
        COUNT(dq.quarantine_id) AS quarantined_table_rows,
        COUNT(*) FILTER (WHERE dq.rule_id = 'VR-TKT-02') AS orphan_unit_quarantine_rows,
        COUNT(*) FILTER (WHERE dq.resolution_status = 'OPEN') AS open_quarantine_rows
    FROM staging.dq_quarantine dq
    GROUP BY dq.batch_id
)
SELECT
    ibl.batch_id,
    ibl.source_dataset_id,
    ibl.batch_status,
    ibl.pii_scan_status,
    ibl.source_row_count,
    ibl.accepted_inserted_count,
    ibl.accepted_updated_count,
    ibl.quarantined_row_count,
    (
        ibl.source_row_count
        - (ibl.accepted_inserted_count + ibl.accepted_updated_count + ibl.quarantined_row_count)
    ) AS mass_balance_delta,
    COALESCE(qb.quarantined_table_rows, 0) AS quarantined_table_rows,
    COALESCE(qb.orphan_unit_quarantine_rows, 0) AS orphan_unit_quarantine_rows,
    ROUND(
        100.0 * COALESCE(qb.orphan_unit_quarantine_rows, 0) / NULLIF(ibl.source_row_count, 0),
        2
    ) AS vr_tkt_02_orphan_rate_pct,
    COALESCE(qb.open_quarantine_rows, 0) AS open_quarantine_rows
FROM staging.ingestion_batch_log ibl
LEFT JOIN quar_by_batch qb
    ON qb.batch_id = ibl.batch_id
ORDER BY
    ibl.received_at DESC,
    ibl.batch_id;

SELECT
    dq.source_dataset_id,
    dq.target_table,
    dq.rule_id,
    dq.severity,
    dq.resolution_status,
    COUNT(dq.quarantine_id) AS quarantine_row_count
FROM staging.dq_quarantine dq
GROUP BY
    dq.source_dataset_id,
    dq.target_table,
    dq.rule_id,
    dq.severity,
    dq.resolution_status
ORDER BY
    quarantine_row_count DESC,
    dq.source_dataset_id,
    dq.rule_id;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-08-B (REQ-KPI-08)
-- STATUS: PROPOSED — TECHNICAL SPEC ONLY (Curated Schema & Analytical View DQ Scorecard)
-- EXECUTION_ROLE: ape_bi_reader (or ape_etl_writer / ape_ddl_owner)
-- GRAIN: Single-row composite DQ scorecard across independent scalar CTEs
-- JOIN_ASSUMPTIONS: Separate scalar CTEs over equipment_master, v_equipment_amc_status, and
--   v_ticket_cost_summary prevent any multi-table Cartesian fan-out.
-- DENOMINATOR: Respective entity counts (total_fleet_units, total_tickets_in_view).
-- NULL_TREATMENT: NULL install_date explicitly counted in missing_install_date_units (VR-EQP-04).
-- VALIDATION_EXPECTATION: Tracks VR-EQP-04 (% missing install_date), VR-AMC-04 (overlapping active AMCs),
--   and VR-TKT-08 (header-vs-child cost variances across both travel and parts).
-- -----------------------------------------------------------------------------
WITH equip_dq AS (
    SELECT
        COUNT(em.unit_id) AS total_fleet_units,
        COUNT(*) FILTER (WHERE em.install_date IS NULL) AS missing_install_date_units,
        ROUND(
            100.0 * COUNT(*) FILTER (WHERE em.install_date IS NULL) / NULLIF(COUNT(em.unit_id), 0),
            2
        ) AS missing_install_date_pct
    FROM ape_service.equipment_master em
),
amc_dq AS (
    SELECT
        COUNT(*) FILTER (WHERE vas.has_overlapping_active_contracts IS TRUE) AS overlapping_active_amc_units,
        COALESCE(SUM(vas.active_contract_count), 0) AS total_active_contract_rows
    FROM ape_service.v_equipment_amc_status vas
),
cost_dq AS (
    SELECT
        COUNT(tcs.ticket_id) AS total_tickets_in_view,
        COUNT(*) FILTER (WHERE tcs.travel_cost_variance_inr <> 0.00) AS any_travel_variance_tickets,
        COUNT(*) FILTER (WHERE tcs.parts_cost_variance_inr <> 0.00) AS any_parts_variance_tickets,
        COUNT(*) FILTER (
            WHERE (tcs.travel_cost_source = 'CHILD_ASSIGNMENTS' AND tcs.travel_cost_variance_inr <> 0.00)
               OR (tcs.parts_cost_source = 'CHILD_PARTS_USAGE' AND tcs.parts_cost_variance_inr <> 0.00)
        ) AS active_child_override_variance_tickets
    FROM ape_service.v_ticket_cost_summary tcs
)
SELECT
    eq.total_fleet_units,
    eq.missing_install_date_units,
    eq.missing_install_date_pct,
    am.overlapping_active_amc_units,
    am.total_active_contract_rows,
    co.total_tickets_in_view,
    co.any_travel_variance_tickets,
    co.any_parts_variance_tickets,
    co.active_child_override_variance_tickets
FROM equip_dq eq
CROSS JOIN amc_dq am
CROSS JOIN cost_dq co;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-09-A (REQ-KPI-09)
-- STATUS: CONDITIONAL TIER 2 (DISABLED PENDING MC-02/MC-03 PM12 CONFIRMATION & APPROVED SCR)
-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (ape_bi_reader lacks SELECT on spare_parts_*;
--   PM12 ingestion remains blocked in Slice 3 contracts.py until SCR_AUTHORIZATION_ENABLED = True)
-- GRAIN: 1 row per (part_category, is_warranty_covered)
-- JOIN_ASSUMPTIONS: spare_parts_usage.part_sku -> spare_parts_master.part_sku (NOT NULL FK);
--   spare_parts_master.part_category -> ref_part_categories.part_category_code (NOT NULL FK).
-- DENOMINATOR: All rows in ape_service.spare_parts_usage when PM12 is loaded.
-- NULL_TREATMENT: Retain quantity (> 0 CHECK) and line_cost_inr (GENERATED ALWAYS STORED NOT NULL)
--   strictly per DEC-023; NULL actual_lead_time_days / standard_lead_time_days excluded from avg delta.
-- VALIDATION_EXPECTATION: SUM(spu.quantity) > 0 per line (VR-PRT-02);
--   SUM(spu.line_cost_inr) reconciles 100.00% to v_ticket_cost_summary.child_parts_cost_inr (Q-KPI-09-B).
-- -----------------------------------------------------------------------------
SELECT
    spm.part_category,
    COALESCE(rpc.display_name, spm.part_category) AS part_category_display_name,
    spu.is_warranty_covered,
    COUNT(spu.usage_id) AS usage_line_count,
    COALESCE(SUM(spu.quantity), 0.00) AS total_replaced_quantity,
    COALESCE(SUM(spu.line_cost_inr), 0.00) AS total_parts_line_cost_inr,
    COUNT(*) FILTER (
        WHERE spu.actual_lead_time_days IS NOT NULL
          AND spm.standard_lead_time_days IS NOT NULL
    ) AS lead_time_comparable_lines,
    ROUND(
        AVG((spu.actual_lead_time_days - spm.standard_lead_time_days)::NUMERIC)
            FILTER (
                WHERE spu.actual_lead_time_days IS NOT NULL
                  AND spm.standard_lead_time_days IS NOT NULL
            ),
        2
    ) AS avg_lead_time_variance_days
FROM ape_service.spare_parts_usage spu
INNER JOIN ape_service.spare_parts_master spm
    ON spm.part_sku = spu.part_sku
LEFT JOIN ape_service.ref_part_categories rpc
    ON rpc.part_category_code = spm.part_category
GROUP BY
    spm.part_category,
    COALESCE(rpc.display_name, spm.part_category),
    spu.is_warranty_covered
ORDER BY
    total_parts_line_cost_inr DESC,
    spm.part_category,
    spu.is_warranty_covered DESC;

-- -----------------------------------------------------------------------------
-- CONTRACT: Q-KPI-09-B (REQ-KPI-09)
-- STATUS: CONDITIONAL TIER 2 (Three-Way Parts Cost Reconciliation — Retains quantity & line_cost_inr)
-- EXECUTION_ROLE: ape_etl_writer or ape_ddl_owner (disabled absent PM12 & approved SCR)
-- GRAIN: Single-row global reconciliation (Query 1) & ticket-level variance check (Query 2)
-- JOIN_ASSUMPTIONS: Pre-aggregates spare_parts_usage to 1:1 ticket_id before FULL OUTER JOIN
--   against ape_service.v_ticket_cost_summary (child_parts_cost_inr present in Database_Schema.sql L583).
-- DENOMINATOR: All tickets having spare_parts_usage lines or child_parts_cost_inr > 0.
-- NULL_TREATMENT: Retained quantity & line_cost_inr coalesce to 0.00 only at empty aggregate level.
-- VALIDATION_EXPECTATION: sum_computed_qty_x_unit_inr = sum_stored_line_cost_inr = sum_view_child_parts_cost_inr
--   (zero rounding/generated variance; zero un-reconciled ticket deltas).
-- -----------------------------------------------------------------------------
WITH parts_global AS (
    SELECT
        COUNT(spu.usage_id) AS total_usage_lines,
        COALESCE(SUM(spu.quantity), 0.00) AS total_quantity,
        COALESCE(SUM(ROUND((spu.quantity * spu.unit_cost_inr), 2)), 0.00) AS sum_computed_qty_x_unit_inr,
        COALESCE(SUM(spu.line_cost_inr), 0.00) AS sum_stored_line_cost_inr
    FROM ape_service.spare_parts_usage spu
),
view_global AS (
    SELECT
        COALESCE(SUM(tcs.child_parts_cost_inr), 0.00) AS sum_view_child_parts_cost_inr,
        COALESCE(SUM(tcs.authoritative_parts_cost_inr) FILTER (WHERE tcs.parts_cost_source = 'CHILD_PARTS_USAGE'), 0.00) AS sum_view_authoritative_child_parts_inr
    FROM ape_service.v_ticket_cost_summary tcs
)
SELECT
    pg.total_usage_lines,
    pg.total_quantity,
    pg.sum_computed_qty_x_unit_inr,
    pg.sum_stored_line_cost_inr,
    vg.sum_view_child_parts_cost_inr,
    vg.sum_view_authoritative_child_parts_inr,
    (pg.sum_stored_line_cost_inr - pg.sum_computed_qty_x_unit_inr) AS generated_col_delta_inr,
    (pg.sum_stored_line_cost_inr - vg.sum_view_child_parts_cost_inr) AS usage_vs_view_child_parts_delta_inr
FROM parts_global pg
CROSS JOIN view_global vg;

WITH ticket_parts_agg AS (
    SELECT
        spu.ticket_id,
        COALESCE(SUM(spu.quantity), 0.00) AS ticket_parts_quantity,
        COALESCE(SUM(spu.line_cost_inr), 0.00) AS ticket_parts_line_cost_inr
    FROM ape_service.spare_parts_usage spu
    GROUP BY spu.ticket_id
)
SELECT
    COALESCE(tpa.ticket_id, tcs.ticket_id) AS ticket_id,
    COALESCE(tpa.ticket_parts_quantity, 0.00) AS ticket_parts_quantity,
    COALESCE(tpa.ticket_parts_line_cost_inr, 0.00) AS ticket_parts_line_cost_inr,
    COALESCE(tcs.child_parts_cost_inr, 0.00) AS view_child_parts_cost_inr,
    (COALESCE(tpa.ticket_parts_line_cost_inr, 0.00) - COALESCE(tcs.child_parts_cost_inr, 0.00)) AS ticket_parts_reconciliation_delta_inr
FROM ticket_parts_agg tpa
FULL OUTER JOIN ape_service.v_ticket_cost_summary tcs
    ON tcs.ticket_id = tpa.ticket_id
WHERE (COALESCE(tpa.ticket_parts_line_cost_inr, 0.00) - COALESCE(tcs.child_parts_cost_inr, 0.00)) <> 0.00
ORDER BY ticket_id;
