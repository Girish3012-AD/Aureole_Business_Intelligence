# AUREOLEBI — KPI BUSINESS VALIDATION REPORT & APPROVAL REGISTER (`REQ-KPI-01` – `REQ-KPI-09`)

- **Document ID:** `BA-REP-04-20261207`
- **Phase Reference:** Phase 5 — KPI and Business Intelligence Validation
- **Technical Contract Verification Status:** **`VERIFIED` (`243 / 243` Slice 4 checks PASS; `11 / 11` adversarial probes PASS; `30 / 30` BI reconciliation checks PASS)**
- **Business Management Approval Status:** **`0 / 9` KPIs Management-Approved (`BLOCKED` on `MC-02`, `MC-04`, and Stage 3B real-data profiling)**

---

## 1. Master KPI Business Approval & Validation Register (`REQ-KPI-01` – `REQ-KPI-09`)

| KPI ID | KPI Name | Priority | Pre-Validation SQL Contract (`03_Batch4_Slice4...sql`) | Production `ape_bi_reader` SQL Contract (`05_Production...sql`) | Curated View / Source Object (`D-06` / `D-04` Remediated) | Technical Verification | Business Approval Status | Blocking Dependency & Required Business Sign-Off |
|---|---|---|---|---|---|---|---|---|
| **`REQ-KPI-01`** | Installed Equipment Fleet & Active AMC Coverage % | P1 | `Q-KPI-01-A`, `Q-KPI-01-B` (`ape_bi_reader`) | `Q-KPI-01-PROD` (`ape_bi_reader`) | `ape_service.v_equipment_amc_status` (`1:1` unit grain) | **`VERIFIED`** | **`PENDING MANAGEMENT APPROVAL`** | `MC-01` (APE entity scope), `MC-02` (AMC cancellation tokens `ISS-3A-06` & `install_date` age cutoff `BA-03`). |
| **`REQ-KPI-02`** | Mean Time To Repair (`MTTR`) & First-Response Turnaround | P1 | `Q-KPI-02-A`, `Q-KPI-02-B` (`ape_etl_loader` pre-val) | `Q-KPI-02-PROD` (`ape_bi_reader`) | `ape_service.v_bi_ticket_turnaround_diagnostics` | **`VERIFIED`** | **`PENDING MANAGEMENT APPROVAL`** | `MC-02` (`OQ-15` 24x7 elapsed hours vs. business-hour SLA calendar & timestamp precision in `PM06`). |
| **`REQ-KPI-03`** | Mean Time Between Failures (`MTBF`) | P1 | **`NONE` (`0` SQL contracts per `DEC-023`)** | **`NONE` (`0` SQL contracts — Hard Blocked)** | N/A (`formula_coded_in_sql = False`) | **`VERIFIED` (Guard Enforced)** | **`HARD BLOCKED (`MC-04`)`** | **`MC-04`:** Written sign-off on all 4 criteria (`OQ-07` clock basis, `OQ-08` failure filter, `OQ-09` start anchor, `OQ-10` right-censoring). |
| **`REQ-KPI-04`** | Warranty Claim Rate & Total Warranty Servicing Cost (INR) | P1 | `Q-KPI-04-A`, `Q-KPI-04-B` (`ape_bi_reader`) | `Q-KPI-04-PROD` (`ape_bi_reader`) | `ape_service.v_ticket_cost_summary` | **`VERIFIED`** | **`PENDING MANAGEMENT APPROVAL`** | `MC-02` & `PM04` (`BA-03` warranty start trigger, goodwill claim rule, and `BA-07` header vs. child cost precedence). |
| **`REQ-KPI-05`** | First-Time Fix Rate (`FTFR`) & Repeat-Visit Rate | P1 | `Q-KPI-05-A` (`ape_etl_loader` pre-val) | `Q-KPI-05-PROD` (`ape_bi_reader`) | `ape_service.v_bi_ftf_repeat_diagnostics` | **`VERIFIED`** | **`PENDING MANAGEMENT APPROVAL`** | `MC-02` (`BA-05` repeat-visit day window — e.g., 7/14/30 days — vs. explicit `parent_ticket_id` link). |
| **`REQ-KPI-06`** | Field Engineer Workload & On-Site Utilization | P2 | `Q-KPI-06-A` (`ape_etl_loader` pre-val) | `Q-KPI-06-PROD` (`ape_bi_reader`) | `ape_service.v_ticket_cost_summary` (`visit_count`, `distinct_engineers_assigned`) | **`VERIFIED`** | **`PENDING MANAGEMENT APPROVAL`** | `MC-02` / `MC-03` (`CF-05` decision on inline `PM06.engineer_id` vs. separate `PM11` SCR). |
| **`REQ-KPI-07`** | Failure-Mode Pareto & Unplanned Equipment Downtime | P1 | `Q-KPI-07-A` (`ape_etl_loader` pre-val) | `Q-KPI-07-PROD` (`ape_bi_reader`) | `ape_service.v_bi_failure_mode_downtime_pareto` | **`VERIFIED`** | **`PENDING MANAGEMENT APPROVAL`** | `MC-02` (`BA-04` approval of `ref_failure_modes` taxonomy after inspecting real `PM06` fault descriptions). |
| **`REQ-KPI-08`** | AMC Contract Renewal Pipeline & Contract Margin (INR) | P2 | `Q-KPI-08-A`, `Q-KPI-08-B` (`ape_bi_reader`) | `Q-KPI-08-PROD` (`ape_bi_reader`) | `ape_service.v_bi_amc_contract_margin`, `v_equipment_amc_status` | **`VERIFIED`** | **`PENDING MANAGEMENT APPROVAL`** | `MC-02` / `MC-03` (`VR-AMC-03` GST-exclusive vs. inclusive `annual_fee_inr` and multi-year fee proration rule). |
| **`REQ-KPI-09`** | Service Spare Parts Consumption & Warranty Parts Cost | P3 (Tier 2) | `Q-KPI-09-A` (`DISABLED_PENDING_PM12_AND_SCR`) | **`GATED` (Commented template only)** | Requires `ape_service.spare_parts_usage` (`PM12` + `SCR`) | **`VERIFIED` (Gate Enforced)** | **`DISABLED PENDING SCR`** | Requires separate formal Scope Change Request (`SCR`) to enable `PM12` and confirm `FLD-124..126` (`quantity`, `unit_cost_inr`, `line_cost_inr`). |

---

## 2. Verification of RBAC & Anti-Fan-Out Guardrails (`D-06` & `D-04` Resolution)

1. **Zero Direct Base-Table Access Required by `ape_bi_reader`:**
   - Under `02_Staging_and_RBAC_Extensions.sql` (`DEC-022`), `ape_bi_reader` was restricted from selecting directly from `ape_service.service_tickets` (which contains free-text `resolution_summary`) and `ape_service.amc_contracts`.
   - `04_Curated_BI_Reporting_Views.sql` resolves `D-06` and `D-04` by providing four curated, non-PII views (`v_bi_ticket_turnaround_diagnostics`, `v_bi_ftf_repeat_diagnostics`, `v_bi_failure_mode_downtime_pareto`, `v_bi_amc_contract_margin`) that exclude `resolution_summary` and grant `SELECT` to `ape_bi_reader`.
   - All seven active production KPI queries (`Q-KPI-01-PROD`, `02`, `04`, `05`, `06`, `07`, `08`) in `05_Production_Approved_KPI_Contracts.sql` execute strictly under `SET ROLE ape_bi_reader;`.
2. **Anti-Fan-Out Reconciliation:**
   - `v_equipment_amc_status` enforces a `1:1` grain (`1` row per `unit_id`) via `ROW_NUMBER() OVER (PARTITION BY unit_id ORDER BY priority)`.
   - `v_ticket_cost_summary` pre-aggregates `service_assignments` and `spare_parts_usage` inside separate CTEs (`1:1` per `ticket_id`) before joining to `service_tickets`, eliminating `M x N` Cartesian inflation (`Probe5_K06_Cartesian_Child_Join` verified).
   - `v_bi_amc_contract_margin` attributes ticket costs to `amc_contract_id` via `tcs.amc_contract_id = ac.amc_contract_id` (or `tcs.unit_id = ac.unit_id AND tcs.reported_at::date BETWEEN ac.start_date AND ac.end_date`) without joining raw child tables directly.
