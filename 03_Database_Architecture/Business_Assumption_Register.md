# Aureole Process Equipment (APE) — Business Assumption Register (`ISS-3A-02`)

**Issue Addressed:** `ISS-3A-02` (Unverified Business Assumptions in Constraints — `HIGH`)  
**Date:** 2026-12-02  
**Schema Version:** `Database_Schema.sql` (`v2.0`)  
**Governance Rule:** Do not invent business rules; do not assume website sector lists apply to every installed equipment record.

---

## 1. Constraint Remediation Audit (`v1.0` -> `v2.0`)

During the `v1.0` audit, hardcoded `CHECK (... IN (...))` enum constraints and `equipment_master.install_date NOT NULL` were flagged because they enforced unverified operational assumptions prior to inspecting real APE exports.

### 1.1 Category Constraints Replaced by Extensible Reference Tables
Rather than hardcoding closed enum lists in DDL (which crash `INSERT` if real company categories differ), 5 dedicated reference tables were introduced, each seeded with `'UNCLASSIFIED'` and candidate values explicitly tagged `classification_status = 'PROPOSED'`:

| Column (Target Table) | `v1.0` Constraint (Removed) | `v2.0` Reference Table (FK) | Why Reference Table Is Superior |
|---|---|---|---|
| `customer_reference.client_segment` | `CHECK (client_segment IN ('Pharma', ...))` | `ref_client_segments(segment_code)` | Company-register sectors (e.g., Oil & Gas, Marine, Textile) are preliminary website claims (`EV-009`), not verified per-unit customer categories. Reference table allows `INSERT` of verified segments without DDL changes. |
| `service_tickets.ticket_type` | `CHECK (ticket_type IN (...))` | `ref_ticket_types(ticket_type_code)` | APE's actual ticket classification (`MC-02`) is unknown. |
| `service_tickets.failure_mode` | No FK; comment assumed Gemini failure modes | `ref_failure_modes(failure_mode_code)` | Gemini failure modes (`EV-027`: Gasket, Valve, Vacuum Pump, Sensor, PLC) are domain hypotheses (`LOW` confidence). |
| `amc_contracts.contract_type` | `CHECK (contract_type IN (...))` | `ref_amc_contract_types(contract_type_code)` | AMC programme existence & contract tiers remain unconfirmed (`MC-02`). |
| `spare_parts_master.part_category` | `CHECK (part_category IN (...))` | `ref_part_categories(part_category_code)` | Spare-part taxonomy (`PM12`) has not been inspected. |

### 1.2 Operational Status / Tier Constraints Relaxed to Non-Blank Integrity Checks
For workflow statuses and technical tiers where closed lists were unverified, hardcoded `IN (...)` constraints were replaced with `LENGTH(TRIM(col)) > 0` (`NOT NULL` + non-blank):
- `equipment_master.control_type` (Website `AV-02` verifies PLC and Microprocessor; older units or SCADA variants may exist in `PM01`)
- `equipment_master.lifecycle_status`
- `amc_contracts.renewal_status`
- `engineer_reference.skill_tier`, `engineer_reference.employment_type`
- `service_tickets.severity`, `service_tickets.ticket_status`
- `service_assignments.visit_outcome`
- `spare_parts_master.criticality_tier`

### 1.3 `equipment_master.install_date` Nullability (`NOT NULL` -> Nullable `DATE`)
- **Change:** `install_date` changed from `DATE NOT NULL` to `DATE` (nullable), while preserving chronological integrity when dates exist (`dispatch_date IS NULL OR install_date IS NULL OR install_date >= dispatch_date` and `install_date IS NULL OR sat_date IS NULL OR sat_date >= install_date`).
- **Business Implications of Allowing Missing Historical Installation Dates:**
  1. **Fleet Denominator Preservation:** Historical dispatch registers (`PM01`), OEM/dealer sales, or recently dispatched/uncommissioned units lacking a recorded `install_date` can still be ingested without distorting total installed-base counts.
  2. **Age KPI Exclusion:** Units with `install_date IS NULL` **must be excluded** from `Equipment Age Distribution` and install-date-based MTBF denominators (or optionally analysed separately using `dispatch_date` / `manufacturing_year` if approved in Stage 3B).
  3. **Data-Quality Visibility:** Stage 4 DQ reporting (`VR-EQP-04`) must report `% of fleet missing install_date` rather than failing ingestion silently.

### 1.4 Technical & Governance Integrity Controls Preserved
The following non-business structural/governance constraints were intentionally **retained**:
- Surrogate anonymisation regex guards: `^CUST_[A-Za-z0-9_-]+$` and `^ENG_[A-Za-z0-9_-]+$` (`CP-02`).
- All 16 foreign keys and `uq_ticket_visit_engineer`.
- Non-negative financial/duration checks (`>= 0`, `> 0` for `quantity` and `chamber_capacity_liters`).
- Chronological date checks (`resolved_at >= reported_at`, `end_date >= start_date`, `site_departure_at >= site_arrival_at`, `effective_to >= effective_from`).
- Self-reference guard (`parent_ticket_id <> ticket_id`).

---

## 2. Register of Unresolved Business Assumptions (Pending Management Confirmation)

| Assumption ID | Schema Object | Unresolved Business Assumption | Confirmation Required | Impact if Invalidated |
|---|---|---|---|---|
| **BA-01** | `customer_reference.client_segment` | Candidate segments (`Pharma`, `Biotech`, `Hospital`, `Research`, `Chemical`, `Other`) cover APE clients | `MC-02` / Stage 3B (`PM01`/`S01`) | Insert actual segments into `ref_client_segments` |
| **BA-02** | `equipment_master.unit_id` | Every service ticket in `PM06` can join deterministically to `equipment_master.unit_id` (`GAP-004`, `GAP-010`) | `MC-02` / Stage 3B sample inspection | Orphan tickets quarantined; fuzzy matching needed |
| **BA-03** | `equipment_master.install_date`, `warranty_start_date` | Whether warranty starts on `dispatch_date`, `install_date`, or `sat_date` | `MC-02` / `PM04` | Adjust warranty eligibility check in Stage 4/5 |
| **BA-04** | `service_tickets.failure_mode` | Candidate failure modes (`EV-027`) match APE service fault taxonomy | Stage 3B (`PM06`) | Replace/extend `ref_failure_modes` from real logs |
| **BA-05** | `service_tickets.parent_ticket_id`, `repeat_visit_flag`, `first_time_fix_flag` | How APE defines a repeat visit (explicit link vs. time-window rule, e.g., 30 days) and First-Time Fix | `MC-02` | Derive flags in Stage 4 ETL if absent in source |
| **BA-06** | `amc_contracts`, `v_equipment_amc_status` | APE operates an AMC programme with start/end dates and `'Cancelled'` status semantics | `MC-02` / `PM05` | Adapt `v_equipment_amc_status` rules in Stage 3B |
| **BA-07** | `service_tickets` vs. child tables | Whether costs are logged at ticket header level, assignment/parts line-item level, or both | `MC-02` / `MC-03` | Adjust `v_ticket_cost_summary` precedence if needed |
| **BA-08** | `warranty_reference.standard_warranty_months` | Bounds `0..120` months cover all APE warranty/extended-warranty policies | `PM04` | Widen upper bound if >10-year warranties exist |
