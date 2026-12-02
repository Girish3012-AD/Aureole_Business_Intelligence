# Aureole Process Equipment (APE) — Minimum Viable Database Architecture (`v2.0`)

- **Stage:** 3A — Minimum Viable Database Architecture (Controlled Technical Remediation)
- **Version:** `2.0` (Previous `v1.0` preserved in `03_Database_Architecture/archive/v1.0_pre_remediation/`)
- **Status:** `PROPOSED` (**PostgreSQL `16.14` Runtime Validated `PASS` [`ISS-3A-03`]**; Pending Stage 3B Management Validation)
- **Target Entity:** Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE)
- **Target RDBMS:** PostgreSQL 15+ / 16 (validated on PostgreSQL `16.14`, schema `ape_service`)
- **Date:** 2026-12-01 (PostgreSQL 16.14 Validated `2026-12-02`)

---

## 1. Architectural Purpose & Scope

This document defines the **PROPOSED (`v2.0`)** relational database architecture for the **APE Service Operations Analytics Pilot**, validated cleanly on **PostgreSQL `16.14`** (`aureole_ape_dev` / `ape_service` schema, `ISS-3A-03` = `PASS`). All controllable technical Stage 3A findings (`ISS-3A-01`–`ISS-3A-06`) are closed, while **Stage 3B remains `BLOCKED`** pending management confirmations (`MC-01`–`MC-06`) and authorised sample exports. Production deployment will still require dedicated least-privilege PostgreSQL `ROLE` grants (`CP-01`), and `PROPOSED` / unresolved business definitions remain subject to Stage 3B empirical calibration. The complete BI solution is **not** finished (Stages 4–9 have not started).

---

## 2. Design Principles & Remediation Summary (`v1.0` -> `v2.0`)

1. **Entity Isolation (`CP-04`):** Dedicated `ape_service` schema; other Aureole entities and unconfirmed entities remain strictly excluded.
2. **Privacy-by-Design (`CP-02`):** Surrogate keys (`^CUST_`, `^ENG_`) enforced via `CHECK` constraints; zero customer or engineer PII stored.
3. **Reference Tables over Hardcoded Business Enums (`ISS-3A-02`):** Replaced unverified hardcoded `CHECK (... IN (...))` category lists with 5 extensible reference tables (`ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`) seeded with `'UNCLASSIFIED'` and `PROPOSED` tags. Sectors in `company-register.md` are **not** assumed valid for every record until confirmed in Stage 3B.
4. **Nullable Historical Installation Date (`ISS-3A-02`):** `equipment_master.install_date` is now nullable (`DATE`).
   - *Business Implication:* Allows historical dispatch registers or uncommissioned/OEM-sold equipment to load into `equipment_master` without losing fleet denominator records. Units with `NULL install_date` are excluded from age-based KPIs (`Equipment Age Distribution`) and flagged for review in DQ reporting (`VR-EQP-04`).
5. **Authoritative Cost Precedence (`ISS-3A-04`):** Added `ape_service.v_ticket_cost_summary` to resolve parent header vs. child transaction cost precedence without double-counting.
6. **Automatic `updated_at` Refresh (`ISS-3A-05`):** Added `ape_service.fn_set_updated_at()` and `BEFORE UPDATE` triggers on the 4 mutable tables containing `updated_at`.
7. **Equipment-Level AMC Status View (`ISS-3A-06`):** Added `ape_service.v_equipment_amc_status` deriving `Active`, `Upcoming`, `Expired`, and `Unavailable` states from `amc_contracts`.

---

## 3. Dataset ID Cross-Reference

| Stage 2 ID | Master Plan ID | Source Dataset | Target Table(s) / View(s) | Stage 3A Status |
|---|---|---|---|---|
| `PM01` | `DS-APE-01` | Installed Base / Equipment Master | `equipment_master`, `v_equipment_amc_status` | `PROPOSED` (Tier 1 Core) |
| `PM06` | `DS-APE-02` | Service Tickets & Breakdown Log | `service_tickets`, `ref_ticket_types`, `ref_failure_modes`, `v_ticket_cost_summary` | `PROPOSED` (Tier 1 Core) |
| `PM04`, `PM05` | `DS-APE-03` | Warranty Terms & AMC Contract Register | `warranty_reference`, `amc_contracts`, `ref_amc_contract_types`, `v_equipment_amc_status` | `PROPOSED` (Core / Operational) |
| `PM11` | `DS-APE-04` | Engineer Travel & Service Cost Records | `engineer_reference`, `service_assignments`, `v_ticket_cost_summary` | `PROPOSED` (Operational) |
| `PM12` | `DS-APE-05` | Spare Parts Master & Usage Log | `spare_parts_master`, `spare_parts_usage`, `ref_part_categories`, `v_ticket_cost_summary` | `PROPOSED` (Operational) |
| `S01`, `F01` | `DS-FIN-01` | Anonymised Customer Master & Sales Ref | `customer_reference`, `ref_client_segments` | `PROPOSED` (Tier 1 Core) |
| `PM14` | `DS-APE-06` | PLC Cycle & Alarm Logs | `plc_cycle_logs` | `DEFERRED` (Stage 6 ML) |

---

## 4. Schema Objects Inventory (14 Tables, 4 Triggers, 2 Views)

### 4.1 Reference Tables (`PROPOSED` Taxonomies)
- `ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`

### 4.2 Core & Operational Tables (9 Tables)
1. `customer_reference` (Core) — Anonymised customer master (`CUST_xxxx`)
2. `warranty_reference` (Core) — Model-level warranty policy rules (`PM04`)
3. `equipment_master` (Core) — Installed-base register (`PM01`)
4. `amc_contracts` (Operational) — AMC contract register (`PM05`)
5. `engineer_reference` (Operational) — Anonymised field engineer roster (`ENG_xxx`)
6. `service_tickets` (Core) — Service call & breakdown log (`PM06`)
7. `service_assignments` (Operational) — Multi-visit engineer dispatches & field expenses (`PM11`)
8. `spare_parts_master` (Operational) — Standardised spare parts catalogue (`PM12`)
9. `spare_parts_usage` (Operational) — Line-item parts consumed per ticket (`PM12`, `line_cost_inr` `GENERATED ALWAYS AS ... STORED NOT NULL`)
- *(Deferred)* `plc_cycle_logs` (`PM14` / `DS-APE-06`) — Deferred to Stage 6 Predictive Maintenance.

### 4.3 `updated_at` Triggers (`ISS-3A-05`)
Reusable trigger function `ape_service.fn_set_updated_at()` executes `BEFORE UPDATE` on the 4 mutable tables that carry an `updated_at` column:
- `trg_customer_reference_set_updated_at` -> `customer_reference`
- `trg_equipment_master_set_updated_at` -> `equipment_master`
- `trg_amc_contracts_set_updated_at` -> `amc_contracts`
- `trg_service_tickets_set_updated_at` -> `service_tickets`

*(Immutable/append-oriented detail tables `service_assignments`, `spare_parts_usage`, versioned `warranty_reference`, and lookup tables intentionally omit `updated_at` triggers to avoid unnecessary overhead.)*

---

## 5. Cost Consistency Architecture (`ISS-3A-04`)

Both `service_tickets` (parent header) and `service_assignments` / `spare_parts_usage` (child detail) retain cost columns for migration compatibility with SME summary-only logs (`PM06`) and detailed ERP exports (`PM11`/`PM12`). To eliminate double-counting:

| Cost Measure | Parent Field | Child Field | Authoritative Rule in `v_ticket_cost_summary` (`PROPOSED`) |
|---|---|---|---|
| **Travel Cost** | `service_tickets.travel_cost_inr` (imported header summary) | `SUM(service_assignments.travel_cost_inr)` | Use child transaction sum if `> 0`; otherwise fall back to `service_tickets.travel_cost_inr`. |
| **Field Allowance (TA/DA)** | None | `SUM(service_assignments.allowance_inr)` | Always sourced from `service_assignments` (child-only). |
| **Labour Cost** | `service_tickets.labour_cost_inr` (imported/calculated header) | None in Stage 3A | Always sourced from `service_tickets.labour_cost_inr`. |
| **Spare Parts Cost** | `service_tickets.parts_cost_inr` (imported header summary) | `SUM(spare_parts_usage.line_cost_inr)` | Use child transaction sum if `> 0`; otherwise fall back to `service_tickets.parts_cost_inr`. |

- **BI Rule:** All ticket-level and equipment-level cost aggregations **must** read from `ape_service.v_ticket_cost_summary` (never sum `service_tickets` and child tables together).
- **Reconciliation Diagnostics:** `v_ticket_cost_summary` exposes `travel_cost_variance_inr` and `parts_cost_variance_inr` so Stage 4/5 DQ reports immediately surface mismatches between header summaries and child line items.

---

## 6. AMC Status View Specification (`v_equipment_amc_status` — `ISS-3A-06`)

- **Relationship:** `equipment_master` (`1`) -> `amc_contracts` (`0..N`) on `unit_id`, returning exactly **1 row per `unit_id`**.
- **Status Definitions (`PROPOSED` pending `MC-02`):**
  1. **`Active`:** At least one non-cancelled contract satisfies `start_date IS NOT NULL AND end_date IS NOT NULL AND CURRENT_DATE BETWEEN start_date AND end_date`.
  2. **`Upcoming`:** No `Active` contract exists, and at least one non-cancelled contract satisfies `start_date > CURRENT_DATE`.
  3. **`Expired`:** No `Active` or `Upcoming` contract exists, and at least one non-cancelled contract satisfies `end_date < CURRENT_DATE`.
  4. **`Unavailable`:** Zero contracts in `amc_contracts` for the unit, OR only `Cancelled` contracts exist, OR `start_date`/`end_date` is `NULL`.
- **Multiple Contracts & Renewals Handling:** A deterministic window function (`ROW_NUMBER()`) ranks `Active` > `Upcoming` (earliest `start_date`) > `Expired` (most recent `end_date`). If `active_contract_count > 1`, `has_overlapping_active_contracts` flags `TRUE` for Stage 4/5 DQ review without fanning out equipment rows.
- **Unconfirmed Assumptions (Pending `MC-02`):** Grace periods after `end_date`, exact cancellation semantics (`renewal_status = 'Cancelled'`), and whether warranty period precludes simultaneous AMC are marked `PROPOSED`.

---

## 7. Related Deliverables

- SQL DDL: [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql)
- Entity Relationship Diagram: [Database_ERD.mmd](file:///D:/AureoleBI/03_Database_Architecture/ERD/Database_ERD.mmd)
- Data Dictionary: [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx)
- Data Validation Rules: [Data_Validation_Rules.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Validation_Rules.md)
- Import & Anonymisation Strategy: [Data_Import_Strategy.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Import_Strategy.md)
- Remediation Report: [Stage_3A_Remediation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Remediation_Report.md)
