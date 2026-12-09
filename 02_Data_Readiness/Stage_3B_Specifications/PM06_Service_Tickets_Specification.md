# Stage 3B Data Specification — `PM06` (`DS-APE-02`): Service Tickets & Breakdown Log

- **Document Status:** `PREPARATION ONLY — BLOCKED PENDING MC-02, MC-03 & MC-06`
- **Source Priority:** Tier 1 (Core Transactional Fact)
- **Target Table(s):** `ape_service.service_tickets`, `ape_service.ref_ticket_types`, `ape_service.ref_failure_modes` *(plus optional `service_assignments`, `spare_parts_usage` if tracked inline or in `PM11`/`PM12`)*
- **Target View:** `ape_service.v_ticket_cost_summary`
- **Authoritative Schema Version:** `v2.0` (PostgreSQL `16.14` validated on `aureole_ape_dev`)

---

## 1. Business Purpose & Requested Sample Scope

Captures customer service calls, breakdowns, commissioning/preventive visits, warranty claims, downtime, resolution status, and header-level service costs to power MTTR, MTBF, First-Time Fix Rate (FTFR), repeat-visit rate, and warranty-cost KPIs.

- **Sample Request Scope (Stage 3B Profiling Only):** 20–50 representative **pre-anonymised** tickets spanning breakdowns, warranty claims, and AMC/billable calls (12–24 month historical window preferred).
- **Expected Format & Source System:** `CSV` or `.xlsx` (actual log format — ERP, Tally, Excel, CRM, or digitised paper/WhatsApp tracker — pending **`MC-02` & `MC-03`**).

---

## 2. Field-Level Specification & Validation Rules

| Business Field | Target PostgreSQL Column (`ape_service`) | Data Type | Mandatory in Source? | Nullability in DDL | Key / FK Role | Validation & Quality Rule |
|---|---|---|---|---|---|---|
| **Ticket / Service Call Identifier** | `service_tickets.ticket_id` | `VARCHAR(30)` | **Mandatory** | `NOT NULL` | **`PK`** | `chk_tkt_text_nonblank` (`LENGTH(TRIM(ticket_id)) > 0`); `VR-TKT-01`: must be unique per ticket. |
| **Linked Equipment Identifier** | `service_tickets.unit_id` | `VARCHAR(30)` | **Mandatory** | `NOT NULL` | **`FK`** (`equipment_master`) + `idx_tickets_unit` | `VR-TKT-02`: orphan `unit_id` records are **quarantined** into `staging.dq_quarantine` (never silently dropped or coerced to dummy units). |
| **Linked AMC Contract ID** | `service_tickets.amc_contract_id` | `VARCHAR(30)` | Optional | `NULL` | **`FK`** (`amc_contracts`) | Must exist in `amc_contracts` if present; otherwise derive AMC coverage context via `v_equipment_amc_status`. |
| **Parent Ticket (Repeat Visit Link)** | `service_tickets.parent_ticket_id` | `VARCHAR(30)` | Optional | `NULL` | **`FK`** (`service_tickets.ticket_id`) | `chk_no_self_parent` (`parent_ticket_id <> ticket_id`); `VR-TKT-07`. Insert root tickets before child tickets; Stage 4 window logic (`BA-05`) applies if unlinked in source. |
| **Complaint / Reported Timestamp** | `service_tickets.reported_at` | `TIMESTAMPTZ` | **Mandatory** | `NOT NULL` | Index `idx_tickets_reported` | Validate date-only vs datetime precision during Stage 3B profiling; timezone standard IST (`+05:30`). |
| **First Response & Resolution Timestamps** | `service_tickets.first_response_at`, `resolved_at` | `TIMESTAMPTZ` | Recommended (`resolved_at` for closed tickets) | `NULL` | — | `chk_first_resp_dates` (`first_response_at >= reported_at`), `chk_ticket_dates` (`resolved_at >= reported_at`); `VR-TKT-03`. Open tickets keep `resolved_at = NULL`. |
| **Ticket Type / Call Category** | `service_tickets.ticket_type` | `VARCHAR(40)` | Recommended | `NOT NULL DEFAULT 'UNCLASSIFIED'` | **`FK`** (`ref_ticket_types`) + `idx_tickets_status_type` | `VR-TKT-04`: map observed values (`Breakdown`, `Preventive Maintenance`, `Warranty Claim`, etc.) into `ref_ticket_types` (`UNCLASSIFIED` fallback if unmapped). |
| **Failure Mode / Problem Category** | `service_tickets.failure_mode` | `VARCHAR(60)` | Recommended | `NOT NULL DEFAULT 'UNCLASSIFIED'` | **`FK`** (`ref_failure_modes`) + `idx_tickets_failure_mode` | `VR-TKT-04`: `EV-027` labels (`Gasket`, `Valve`, `Vacuum Pump`, etc.) remain `PROPOSED`; inspect raw fault text in Stage 3B (`BA-04`). |
| **Severity & Ticket Status** | `service_tickets.severity`, `ticket_status` | `VARCHAR(30)`, `VARCHAR(30)` | Recommended | `NOT NULL` (`'Unclassified'` / `'Open'`) | Index `idx_tickets_status_type` | `chk_tkt_text_nonblank` (`CF-02`: `severity VARCHAR(30)`); preserve source workflow statuses and document mapping rules in Stage 3B. |
| **Warranty Claim Indicator** | `service_tickets.is_warranty_claim` | `BOOLEAN` | Recommended | `NOT NULL DEFAULT FALSE` | Index `idx_tickets_warranty` | Normalise (`Y/N`, `1/0`, `Warranty/Chargeable`) in staging; reconcile against `PM04` rules (`BA-03`). |
| **Downtime, FTFR & Repeat Visit Flags** | `service_tickets.downtime_hours`, `first_time_fix_flag`, `repeat_visit_flag` | `NUMERIC(8,2)`, `BOOLEAN`, `BOOLEAN` | Optional | `NULL`, `NULL`, `NOT NULL DEFAULT FALSE` | — | `chk_downtime_nonneg` (`NULL OR >= 0`); `VR-TKT-05`: warn on extreme outliers (`> 720` hrs). Repeat/FTFR rules pending `MC-02` (`BA-05`). |
| **Header Service Costs (INR)** | `service_tickets.travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr` | `NUMERIC(12,2)` | Optional / Where available | `NOT NULL DEFAULT 0.00` | — | `chk_ticket_costs_nonneg` (`>= 0`); strip currency symbols (`₹`/commas). Reconciled against child tables (`PM11`/`PM12`) via `v_ticket_cost_summary` (`VR-TKT-08`, `BA-07`). |
| **Assigned Engineer Reference (`CF-05`)** | `service_assignments.engineer_id` *(controlled by `CF-05` policy)* | `VARCHAR(20)` | Optional in `PM06` *(pending `MC-02`/`MC-03`)* | `NOT NULL` (in `service_assignments`) | **`FK`** (`engineer_reference`) | `chk_engineer_id_format` (`~ '^ENG_[A-Za-z0-9_-]+$'`, max `20` chars). Controlled by `CF-05` policy: **`OPT_C3_EXCLUDE`** (default: exclude from `service_tickets` while retaining in audit provenance), **`OPT_C1_ASSIGNMENT_SYNTHESIS`** (synthesize `visit_number = 1` in `service_assignments`), or **`OPT_C2_DIRECT_COLUMN`** (via approved SCR). |
| **Sanitised Resolution Notes** | `service_tickets.resolution_summary` | `TEXT` | Optional | `NULL` | — | `ANON-04`: scrub phone numbers, email addresses, engineer names, and client names before landing. |

---

## 3. Relationships, Duplicate & Missing-Field Checks

1. **Relationship & Grain Checks:**
   - Primary join: `service_tickets.unit_id` -> `equipment_master.unit_id` (`PM01`). Quantify exact orphan-ticket rate (`VR-TKT-02` / `GAP-004` / `GAP-010`) during Stage 3B profiling.
   - Multi-visit / cost reconciliation: If `PM06` carries summary costs alongside granular `PM11` (travel/TA-DA) or `PM12` (parts), query **only** `ape_service.v_ticket_cost_summary` to prevent double-counting (`ISS-3A-04`).
2. **Duplicate & Missing-Field Checks (`CF-08`):**
   - Canonicalise `ticket_id`, `unit_id`, `amc_contract_id`, and `engineer_id` with `UPPER(TRIM(...))` and enforce case-insensitive duplicate detection (`seen_ids_ci`) across both intra-batch and cross-batch records (`CF-08`), quarantining colliding keys as `DUPLICATE_KEY` (`CF08_CASE_FOLDED_PK_COLLISION`). If source repeats `ticket_id` per engineer visit or spare part line, split grain cleanly into `service_tickets` (`1` row/`ticket_id`) + `service_assignments` / `spare_parts_usage` (`1..N` rows).
   - Identify missing `reported_at`, `unit_id`, `resolved_at` (on `'Closed'` tickets), or negative durations (`resolved_at < reported_at`).
3. **Anonymisation (`CP-02` / `ANON-01`–`ANON-05`):**
   - Replace engineer names/employee codes with deterministic `ENG_001`, `ENG_002`, ...; scrub customer/site contact names and phone numbers from any free-text columns.
