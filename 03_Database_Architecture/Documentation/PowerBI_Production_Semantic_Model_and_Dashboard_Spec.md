# Power BI Production Semantic Model & Dashboard Specification — Track 1 (`ape_service`)

- **Document ID:** `PBI-SPEC-TRACK1-V1.0`
- **Target Schema:** `ape_service` (PostgreSQL 15+ / `aureole_ape_dev` & `aureole_ape_prod`)
- **Service Account Role:** `ape_bi_reader` (Least-privilege read-only BI consumer role)
- **Governance & Isolation:** Strictly isolated to Track 1 (`CR-01` Aureole Process Equipment Pvt. Ltd.). Zero connection to Track 2 (`aureole_synth`).

---

## 1. Semantic Model Architecture & RBAC Alignment (`D-06` & `D-04` Remediated)

All Power BI dataset queries connect strictly as PostgreSQL role **`ape_bi_reader`** over non-PII tables and curated read-only views defined in:
- `03_Database_Architecture/SQL/Database_Schema.sql` (`v2.0`)
- `03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql`
- `03_Database_Architecture/SQL/04_Curated_BI_Reporting_Views.sql`
- `03_Database_Architecture/SQL/05_Production_Approved_KPI_Contracts.sql`

### 1.1 Imported Semantic Model Objects (`ape_bi_reader` Granted)

| Semantic Model Table Name | PostgreSQL Object (`ape_service`) | Role in Star Schema | Grain (`1` Row Per) | Primary / Join Key |
|---|---|---|---|---|
| **`Dim_Equipment`** | `ape_service.equipment_master` | Conformed Dimension | `unit_id` | `unit_id` (PK), `customer_id` (FK), `warranty_policy_id` (FK) |
| **`Dim_Customer`** | `ape_service.customer_reference` | Conformed Dimension | `customer_id` (`CUST_xxxx`) | `customer_id` (PK), `client_segment` (FK) |
| **`Dim_Warranty_Policy`** | `ape_service.warranty_reference` | Reference Dimension | `warranty_policy_id` | `warranty_policy_id` (PK) |
| **`Dim_Engineer`** | `ape_service.engineer_reference` | Reference Dimension | `engineer_id` (`ENG_xxx`) | `engineer_id` (PK) |
| **`Ref_Client_Segments`** | `ape_service.ref_client_segments` | Lookup Dimension | `segment_code` | `segment_code` (PK) |
| **`Ref_Ticket_Types`** | `ape_service.ref_ticket_types` | Lookup Dimension | `ticket_type_code` | `ticket_type_code` (PK) |
| **`Ref_Failure_Modes`** | `ape_service.ref_failure_modes` | Lookup Dimension | `failure_mode_code` | `failure_mode_code` (PK) |
| **`Ref_AMC_Types`** | `ape_service.ref_amc_contract_types` | Lookup Dimension | `contract_type_code` | `contract_type_code` (PK) |
| **`Fact_Equipment_AMC_Status`** | `ape_service.v_equipment_amc_status` | Curated Snapshot Fact | `unit_id` (`1:1` with `Dim_Equipment`) | `unit_id` |
| **`Fact_Ticket_Cost_Summary`** | `ape_service.v_ticket_cost_summary` | Curated Cost Fact | `ticket_id` | `ticket_id`, `unit_id` |
| **`Fact_Ticket_Turnaround`** | `ape_service.v_bi_ticket_turnaround_diagnostics` | Curated Turnaround Fact (`REQ-KPI-02`) | `ticket_id` | `ticket_id`, `unit_id` |
| **`Fact_FTF_Repeat_Diagnostics`** | `ape_service.v_bi_ftf_repeat_diagnostics` | Curated Quality Fact (`REQ-KPI-04`) | `ticket_id` | `ticket_id`, `unit_id` |
| **`Fact_Failure_Mode_Pareto`** | `ape_service.v_bi_failure_mode_downtime_pareto` | Curated Reliability Fact (`REQ-KPI-05`) | `ticket_id` | `ticket_id`, `unit_id` |
| **`Fact_AMC_Contract_Margin`** | `ape_service.v_bi_amc_contract_margin` | Curated Commercial Fact (`REQ-KPI-08`) | `amc_contract_id` | `amc_contract_id`, `unit_id`, `customer_id` |

---

## 2. Star-Schema Relationships & Anti-Fan-Out Guardrails

1. **`Dim_Customer[customer_id]` (1) -> (*) `Dim_Equipment[customer_id]`** (Single-direction filter from Customer to Equipment).
2. **`Dim_Equipment[unit_id]` (1) -> (1) `Fact_Equipment_AMC_Status[unit_id]`** (Guaranteed `1:1` by `v_equipment_amc_status` priority collapse `Active > Upcoming > Expired > Unavailable`).
3. **`Dim_Equipment[unit_id]` (1) -> (*) `Fact_Ticket_Cost_Summary[unit_id]`** (Authoritative cost fact with child-vs-header precedence preventing double-counting).
4. **`Dim_Equipment[unit_id]` (1) -> (*) `Fact_Ticket_Turnaround[unit_id]`** (`v_bi_ticket_turnaround_diagnostics`, excluding free-text `resolution_summary`).
5. **`Dim_Equipment[unit_id]` (1) -> (*) `Fact_FTF_Repeat_Diagnostics[unit_id]`** (`v_bi_ftf_repeat_diagnostics`, pre-aggregating `service_assignments` per `ticket_id` to prevent Cartesian fan-out).
6. **`Dim_Equipment[unit_id]` (1) -> (*) `Fact_AMC_Contract_Margin[unit_id]`** (`v_bi_amc_contract_margin`, pre-aggregating contract-period ticket servicing costs per `amc_contract_id`).

---

## 3. Authoritative DAX Measure Definitions (`REQ-KPI-01` .. `REQ-KPI-09`)

```dax
// REQ-KPI-01: Installed Base & Active AMC Coverage %
Total Installed Units = COUNTROWS('Dim_Equipment')

Active AMC Units =
CALCULATE(
    COUNTROWS('Fact_Equipment_AMC_Status'),
    'Fact_Equipment_AMC_Status'[derived_amc_status] = "Active"
)

Active AMC Coverage % =
DIVIDE([Active AMC Units], [Total Installed Units], 0) * 100.0

// REQ-KPI-02: Mean Time To Repair (MTTR) & First-Response Turnaround
MTTR All Resolved (Hours) =
AVERAGE('Fact_Ticket_Turnaround'[turnaround_hours])

MTTR Breakdown Only (Hours) =
CALCULATE(
    AVERAGE('Fact_Ticket_Turnaround'[turnaround_hours]),
    'Fact_Ticket_Turnaround'[ticket_type] = "Breakdown"
)

Avg First Response (Hours) =
AVERAGE('Fact_Ticket_Turnaround'[first_response_hours])

// REQ-KPI-03: Mean Time Between Failures (MTBF)
// STATUS: BLOCKED_NO_OPERATING_HOURS_SOURCE (BA-02 / MC-01 / MC-02)
// No DAX measure is enabled until MC-01/MC-02 confirms runtime hours vs calendar proxy.

// REQ-KPI-04: First-Time Fix Rate (FTFR) & Repeat-Visit Rate
Explicit First-Time Fix Rate % =
VAR ExplicitFtfTrue =
    CALCULATE(
        COUNTROWS('Fact_FTF_Repeat_Diagnostics'),
        'Fact_FTF_Repeat_Diagnostics'[first_time_fix_flag] = TRUE()
    )
VAR ExplicitFtfPopulated =
    CALCULATE(
        COUNTROWS('Fact_FTF_Repeat_Diagnostics'),
        NOT(ISBLANK('Fact_FTF_Repeat_Diagnostics'[first_time_fix_flag]))
    )
RETURN DIVIDE(ExplicitFtfTrue, ExplicitFtfPopulated, 0) * 100.0

Repeat Visit Rate % =
VAR RepeatTickets =
    CALCULATE(
        COUNTROWS('Fact_FTF_Repeat_Diagnostics'),
        'Fact_FTF_Repeat_Diagnostics'[derived_repeat_visit_indicator] = TRUE()
    )
RETURN DIVIDE(RepeatTickets, COUNTROWS('Fact_FTF_Repeat_Diagnostics'), 0) * 100.0

// REQ-KPI-05: Failure-Mode Downtime Hours & Cost Share
Total Downtime Hours = SUM('Fact_Failure_Mode_Pareto'[downtime_hours])

// REQ-KPI-06: Warranty Claim Rate & Warranty Servicing Cost
Warranty Servicing Cost (INR) =
CALCULATE(
    SUM('Fact_Ticket_Cost_Summary'[total_ticket_cost_inr]),
    'Fact_Ticket_Cost_Summary'[is_warranty_claim] = TRUE()
)

Warranty Claim Rate % =
VAR WarrantyTickets =
    CALCULATE(
        COUNTROWS('Fact_Ticket_Cost_Summary'),
        'Fact_Ticket_Cost_Summary'[is_warranty_claim] = TRUE()
    )
RETURN DIVIDE(WarrantyTickets, COUNTROWS('Fact_Ticket_Cost_Summary'), 0) * 100.0

// REQ-KPI-07: Total Service Cost Breakdown (Travel, Labour, Parts)
Total Service Cost (INR) = SUM('Fact_Ticket_Cost_Summary'[total_ticket_cost_inr])
Effective Travel Cost (INR) = SUM('Fact_Ticket_Cost_Summary'[effective_travel_cost_inr])
Effective Labour Cost (INR) = SUM('Fact_Ticket_Cost_Summary'[labour_cost_inr])
Effective Parts Cost (INR) = SUM('Fact_Ticket_Cost_Summary'[effective_parts_cost_inr])

// REQ-KPI-08: AMC Contract Revenue vs. Servicing Cost Margin
Total AMC Annual Fee (INR) = SUM('Fact_AMC_Contract_Margin'[annual_fee_inr])
Total AMC Servicing Cost (INR) = SUM('Fact_AMC_Contract_Margin'[total_servicing_cost_inr])
Net AMC Margin (INR) = SUM('Fact_AMC_Contract_Margin'[net_contract_margin_inr])
Net AMC Margin % =
DIVIDE([Net AMC Margin (INR)], [Total AMC Annual Fee (INR)], BLANK()) * 100.0
```

---

## 4. Four-Page Executive & Operational Dashboard Layout

1. **Page 1 — Installed Fleet & AMC Coverage Executive Overview (`REQ-KPI-01`, `REQ-KPI-08`):**
   - Fleet distribution by Product Family (`Autoclave`, `PSG`, `ETO`, `Distillation`), Region, and Client Segment.
   - Active vs. Upcoming vs. Expired vs. Unavailable AMC coverage matrix and renewal pipeline alerts.
   - Overlapping active contract anomaly banner (`has_overlapping_active_contracts = TRUE`).
2. **Page 2 — Service Turnaround, MTTR & First-Time Fix Performance (`REQ-KPI-02`, `REQ-KPI-04`):**
   - Breakdown vs. overall MTTR trend, median turnaround hours, and first-response SLA distribution.
   - Explicit FTFR % and derived repeat-visit rate breakdown by product family and region.
3. **Page 3 — Reliability & Failure-Mode Pareto Analysis (`REQ-KPI-05`, `REQ-KPI-03` Gate Status):**
   - Cumulative Pareto chart of failure modes by ticket volume, downtime hours, and total failure cost (`INR`).
   - Governance status badge showing `PROPOSED` vs. `CONFIRMED` failure mode codes and `REQ-KPI-03` (`MTBF`) operating-hours gate status.
4. **Page 4 — Warranty & AMC Commercial Margin Analytics (`REQ-KPI-06`, `REQ-KPI-07`, `REQ-KPI-08`):**
   - Travel vs. Labour vs. Spare Parts cost breakdown using `v_ticket_cost_summary` (`HEADER_ONLY` vs. `CHILD_DETAIL_PRECEDENCE`).
   - Warranty servicing cost per model type and AMC contract net margin (`annual_fee_inr - total_servicing_cost_inr`).
