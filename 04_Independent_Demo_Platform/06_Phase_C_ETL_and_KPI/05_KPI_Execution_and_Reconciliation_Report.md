# AureoleBI Phase C — KPI Execution & Mathematical Reconciliation Report

- **Management Approved KPIs:** `0 / 9` *(Pre-validation PostgreSQL synthetic demonstration only — NO business KPI sign-off implied)*
- **Reconciled Assertions:** `50 / 50` (`failed = 0`)

| KPI ID | Metric / SQL Contract Check | Independent Expected | PostgreSQL Actual | Variance | Status | Notes |
|---|---|---|---|---|---|---|
| `REQ-KPI-01` | `sum(Q-KPI-01-A.total_fleet_units)` | `120` | `120` | `0.00` | `PASS` |  |
| `REQ-KPI-01` | `Q-KPI-01-B.aged_cohort_units` | `103` | `103` | `0.00` | `PASS` |  |
| `REQ-KPI-01` | `Q-KPI-01-B.missing_install_date_units` | `17` | `17` | `0.00` | `PASS` |  |
| `REQ-KPI-01` | `Q-KPI-01-B.install_date_coverage_pct` | `85.83` | `85.83` | `0.00` | `PASS` |  |
| `REQ-KPI-02` | `sum(Q-KPI-02-A.total_tickets)` | `180` | `180` | `0.00` | `PASS` |  |
| `REQ-KPI-02` | `sum(Q-KPI-02-A.resolved_timestamp_tickets)` | `168` | `168` | `0.00` | `PASS` |  |
| `REQ-KPI-02` | `sum(Q-KPI-02-A.open_or_unresolved_tickets)` | `12` | `12` | `0.00` | `PASS` |  |
| `REQ-KPI-02` | `sum(Q-KPI-02-A.first_response_recorded_tickets)` | `180` | `180` | `0.00` | `PASS` |  |
| `REQ-KPI-02` | `Q-KPI-02-A.total_tickets[Closed]` | `168` | `168` | `0.00` | `PASS` |  |
| `REQ-KPI-02` | `Q-KPI-02-A.total_tickets[Open]` | `12` | `12` | `0.00` | `PASS` |  |
| `REQ-KPI-02` | `sum(Q-KPI-02-A.chronological_inversion_count)` | `0` | `0` | `0.00` | `PASS` |  |
| `REQ-KPI-03` | `DEMO-MTBF-PROBE.qualifying_breakdown_tickets` | `45` | `45` | `0.00` | `PASS` | DEMO_ASSUMPTION_ONLY (Authoritative REQ-KPI-03 remains BLOCKED) |
| `REQ-KPI-03` | `DEMO-MTBF-PROBE.demo_mtbf_calendar_hours` | `74795.2` | `74795.20` | `0.00` | `PASS` | DEMO_ASSUMPTION_ONLY (COALESCE(install_date, dispatch_date) calendar proxy) |
| `REQ-KPI-04` | `sum(Q-KPI-04-A.total_tickets)` | `180` | `180` | `0.00` | `PASS` |  |
| `REQ-KPI-04` | `sum(Q-KPI-04-A.source_ftf_true_count)` | `117` | `117` | `0.00` | `PASS` |  |
| `REQ-KPI-04` | `sum(Q-KPI-04-A.source_ftf_false_count)` | `63` | `63` | `0.00` | `PASS` |  |
| `REQ-KPI-04` | `sum(Q-KPI-04-A.source_repeat_flag_true_count)` | `12` | `12` | `0.00` | `PASS` |  |
| `REQ-KPI-04` | `sum(Q-KPI-04-A.explicit_parent_linked_count)` | `12` | `12` | `0.00` | `PASS` |  |
| `REQ-KPI-04` | `sum(Q-KPI-04-A.self_parent_violations)` | `0` | `0` | `0.00` | `PASS` |  |
| `REQ-KPI-05` | `sum(Q-KPI-05-A.ticket_count)` | `180` | `180` | `0.00` | `PASS` |  |
| `REQ-KPI-05` | `sum(Q-KPI-05-A.total_downtime_hours)` | `3567.98` | `3567.98` | `0.00` | `PASS` |  |
| `REQ-KPI-05` | `sum(Q-KPI-05-A.unclassified_failure_mode_count)` | `90` | `90` | `0.00` | `PASS` |  |
| `REQ-KPI-06` | `Q-KPI-06-B.total_tickets_in_view` | `180` | `180` | `0.00` | `PASS` |  |
| `REQ-KPI-06` | `Q-KPI-06-B.sum_authoritative_total_inr` | `1669213.66` | `1669213.66` | `0.00` | `PASS` |  |
| `REQ-KPI-06` | `Q-KPI-06-B.component_vs_total_delta_inr` | `0.00` | `0.00` | `0.00` | `PASS` |  |
| `REQ-KPI-06` | `sum(Q-KPI-06-A.out_of_warranty_claim_override_candidates)` | `41` | `41` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.unit_count[Active]` | `38` | `38` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.unit_count[Upcoming]` | `10` | `10` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.unit_count[Expired]` | `10` | `10` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.unit_count[Unavailable]` | `62` | `62` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.overlapping_active_units` | `2` | `2` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.expiring_0_30_days_units` | `0` | `0` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.expiring_31_60_days_units` | `0` | `0` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-A.expiring_61_90_days_units` | `0` | `0` | `0.00` | `PASS` |  |
| `REQ-KPI-07` | `Q-KPI-07-B.contract_row_count` | `64` | `64` | `0.00` | `PASS` |  |
| `REQ-KPI-08` | `Q-KPI-08-A.staging_batches_count` | `22` | `22` | `0.00` | `PASS` |  |
| `REQ-KPI-08` | `Q-KPI-08-B.total_fleet_units` | `120` | `120` | `0.00` | `PASS` |  |
| `REQ-KPI-08` | `Q-KPI-08-B.missing_install_date_units` | `17` | `17` | `0.00` | `PASS` |  |
| `REQ-KPI-08` | `Q-KPI-08-B.missing_install_date_pct` | `14.17` | `14.17` | `0.00` | `PASS` |  |
| `REQ-KPI-08` | `Q-KPI-08-B.overlapping_active_amc_units` | `2` | `2` | `0.00` | `PASS` |  |
| `REQ-KPI-08` | `Q-KPI-08-A.max_abs_mass_balance_delta` | `0` | `0` | `0.00` | `PASS` |  |
| `REQ-KPI-09` | `sum(Q-KPI-09-A.usage_line_count)` | `95` | `95` | `0.00` | `PASS` |  |
| `REQ-KPI-09` | `sum(Q-KPI-09-A.total_replaced_quantity)` | `144.00` | `144.00` | `0.00` | `PASS` |  |
| `REQ-KPI-09` | `sum(Q-KPI-09-A.lead_time_comparable_lines)` | `95` | `95` | `0.00` | `PASS` |  |
| `REQ-KPI-09` | `Q-KPI-09-B.total_usage_lines` | `95` | `95` | `0.00` | `PASS` | Optional Demo PM12 Extension Only (real SCR=False) |
| `REQ-KPI-09` | `Q-KPI-09-B.sum_stored_line_cost_inr` | `525406.21` | `525406.21` | `0.00` | `PASS` |  |
| `REQ-KPI-09` | `Q-KPI-09-B.generated_col_delta_inr` | `0.00` | `0.00` | `0.00` | `PASS` |  |
| `REQ-KPI-09` | `Q-KPI-09-B.usage_vs_view_child_parts_delta_inr` | `0.00` | `0.00` | `0.00` | `PASS` |  |
| `REQ-KPI-09` | `Q-KPI-09-B.ticket_delta_mismatch_rows` | `0` | `0` | `0.00` | `PASS` |  |
| `REQ-KPI-06` | `Q-KPI-06-B(POST_EXT).sum_authoritative_total_inr` | `1798231.90` | `1798231.90` | `0.00` | `PASS` | Post PM11/PM12 child cost precedence switch verified |

## Unsupported / Conditional KPI Notes
- **`REQ-KPI-03` (MTBF):** Remains **`BLOCKED — PENDING DEFINITION`** (`0/4` `MC-04` criteria signed; zero executable SQL in `03_PreValidation_KPI_Reconciliation_Contracts.sql`). `DEMO-MTBF-PROBE` uses explicit **demonstration-only assumptions** (`Breakdown` tickets as failures, `COALESCE(install_date, dispatch_date)` clock start, calendar-day proxy pending deferred `PM14`/`EXT-05`).
- **`REQ-KPI-09` (Spare Parts):** Remains **`CONDITIONAL TIER 2`** in Track 1 (`SCR_AUTHORIZATION_ENABLED = False`). Executed strictly inside isolated optional `PM12` demo extension after verifying Core 4 datasets cleanly.
