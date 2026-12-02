# Aureole Process Equipment (APE) — Data Validation Rules (`v2.0`)

**Status:** `PROPOSED` (Remediated per `ISS-3A-02`; pending calibration on actual exports in Stage 3B)  
**Scope:** Stage 3A `ape_service` schema (5 reference tables, 9 core/operational tables, 2 views)  
**Date:** 2026-12-01  

---

## 1. Validation Architecture (`v2.0` Constraint Distinction)

Validation separates **universal structural/governance integrity** (enforced in SQL DDL) from **unverified business-category assumptions** (moved to extensible reference tables or Stage 4 staging validation):

1. **DDL Structural & Governance Controls (Always Enforced):**
   - Primary keys, foreign keys, and composite unique keys (`uq_ticket_visit_engineer`).
   - Anonymisation regex guardrails (`^CUST_[A-Za-z0-9_-]+$`, `^ENG_[A-Za-z0-9_-]+$`).
   - Non-blank string checks (`LENGTH(TRIM(col)) > 0`) replacing unverified hardcoded enum `IN (...)` lists.
   - Chronological date ordering and non-negative numeric checks (`>= 0`, `> 0` for quantity/capacity).
2. **Extensible Reference Table Foreign Keys (`PROPOSED` Seed Values):**
   - `ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`.
   - New verified categories from Stage 3B are added via `INSERT` without altering DDL; unmapped values map to `'UNCLASSIFIED'` in staging with a DQ warning.
3. **Stage 4 Staging & Business-Logic Checks:**
   -Quarantine orphan `unit_id` records, flag `NULL install_date` units, detect cost variances, and flag overlapping active AMC contracts.

---

## 2. Table-by-Table Validation Rules

### 2.1 Reference Tables (`ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`)
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-REF-01` | `*_code`, `display_name` | `LENGTH(TRIM(col)) > 0` and unique PK | **Hard Reject** | Reject empty reference codes |
| `VR-REF-02` | `classification_status` | Track `'PROPOSED'` vs `'CONFIRMED'` | **Governance** | Only promote to `'CONFIRMED'` after Stage 3B |

### 2.2 `customer_reference`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-CUST-01` | `customer_id` | Must match `^CUST_[A-Za-z0-9_-]+$` | **Hard Reject** | Block PII leakage (`CP-02`) |
| `VR-CUST-02` | `client_segment` | Must exist in `ref_client_segments` (defaults to `'UNCLASSIFIED'`) | **Map + Warning** | Map unrecognised sectors to `'UNCLASSIFIED'` or extend `ref_client_segments` in Stage 3B |
| `VR-CUST-03` | `region`, `state_or_country` | Non-blank (`DEFAULT 'Unknown'`); no street address/phone | **Scrub / Default** | Strip street tokens during pre-ingestion anonymisation |

### 2.3 `warranty_reference`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-WAR-01` | `standard_warranty_months` | `BETWEEN 0 AND 120` | **Hard Reject** | Flag invalid policy duration |
| `VR-WAR-02` | `effective_from`, `effective_to` | `effective_to IS NULL OR effective_to >= effective_from` | **Hard Reject** | Fix inverted policy dates |

### 2.4 `equipment_master`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-EQP-01` | `unit_id` | Non-blank, unique, trimmed | **Hard Reject** | Deduplicate or quarantine |
| `VR-EQP-02` | `customer_id` | Must exist in `customer_reference` | **Hard Reject** | Load `customer_reference` first |
| `VR-EQP-03` | `chamber_capacity_liters` | `NULL` or `> 0` | **Hard Reject** | Convert `<= 0` to `NULL` with warning |
| `VR-EQP-04` | `install_date` | Nullable (`ISS-3A-02`); if present and `dispatch_date` present, `install_date >= dispatch_date` | **Warning (`NULL`) / Hard Reject (inversion)** | Retain `NULL install_date` rows in fleet count; exclude from Equipment Age KPIs and log DQ warning |
| `VR-EQP-05` | `sat_date` | `NULL` or (`install_date IS NULL OR sat_date >= install_date`) | **Hard Reject** | Flag SAT preceding install |
| `VR-EQP-06` | `warranty_start_date`, `warranty_end_date` | `warranty_end_date >= warranty_start_date` | **Hard Reject** | Flag inverted warranty dates |
| `VR-EQP-07` | `control_type`, `lifecycle_status` | Non-blank (`DEFAULT 'Unknown'`) | **Map / Default** | Standardise aliases (`PLC`, `Microprocessor`, etc.) in staging without DDL failures |

### 2.5 `amc_contracts`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-AMC-01` | `unit_id`, `customer_id`, `contract_type` | FKs must exist in parent tables (`contract_type` defaults to `'UNCLASSIFIED'`) | **Hard Reject / Map** | Quarantine orphan unit/customer; map unverified contract types |
| `VR-AMC-02` | `start_date`, `end_date` | `end_date >= start_date` | **Hard Reject** | Flag inverted contract period |
| `VR-AMC-03` | `annual_fee_inr`, `entitled_pm_visits` | `>= 0` | **Hard Reject** | Flag negative values |
| `VR-AMC-04` | Overlapping active contracts | `v_equipment_amc_status.has_overlapping_active_contracts = TRUE` | **Business Alert** | Flag overlapping `Active` contracts on same `unit_id` for review |

### 2.6 `engineer_reference`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-ENG-01` | `engineer_id` | Must match `^ENG_[A-Za-z0-9_-]+$` | **Hard Reject** | Block employee PII (`CP-02`) |
| `VR-ENG-02` | `home_base_region`, `skill_tier`, `employment_type` | Non-blank (`DEFAULT 'Unknown'/'Unclassified'`) | **Map / Default** | Standardise in staging; pending `PM11` confirmation |

### 2.7 `service_tickets`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-TKT-01` | `ticket_id` | Non-blank, unique | **Hard Reject** | Deduplicate on `ticket_id` |
| `VR-TKT-02` | `unit_id` | Must exist in `equipment_master` | **Quarantine (Critical)** | Quarantine orphan tickets in staging; report unlinked % |
| `VR-TKT-03` | `reported_at`, `first_response_at`, `resolved_at` | `first_response_at >= reported_at`; `resolved_at >= reported_at` | **Hard Reject** | Flag negative response/resolution durations |
| `VR-TKT-04` | `ticket_type`, `failure_mode` | FKs -> `ref_ticket_types`, `ref_failure_modes` (default `'UNCLASSIFIED'`) | **Map + Warning** | Map raw fault descriptions in staging; extend reference tables in Stage 3B |
| `VR-TKT-05` | `downtime_hours` | `NULL` or `>= 0`; warn if `> 720` hrs | **Hard Reject (<0) / Warning (>720)** | Review prolonged downtime outliers |
| `VR-TKT-06` | `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr` | All `>= 0` | **Hard Reject** | Reject negative financial figures |
| `VR-TKT-07` | `parent_ticket_id` | `<> ticket_id` and exists in `service_tickets` | **Hard Reject** | Prevent circular repeat-visit chain |
| `VR-TKT-08` | Cost variance check | `v_ticket_cost_summary.travel_cost_variance_inr <> 0` or `parts_cost_variance_inr <> 0` (when child rows exist) | **DQ Reconciliation Alert** | Surface header-vs-child discrepancy without double-counting |

### 2.8 `service_assignments`, `spare_parts_master`, `spare_parts_usage`
| Rule ID | Table / Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-ASG-01` | `service_assignments` | Unique `(ticket_id, visit_number, engineer_id)`; `visit_number >= 1`; `site_departure_at >= site_arrival_at` | **Hard Reject** | Prevent duplicate visit rows / inverted site times |
| `VR-PRT-01` | `spare_parts_master.part_category` | FK -> `ref_part_categories` (default `'UNCLASSIFIED'`) | **Map + Warning** | Map new part categories in Stage 3B |
| `VR-PRT-02` | `spare_parts_usage` | `quantity > 0`, `unit_cost_inr >= 0`, `line_cost_inr` auto-computed `NOT NULL` | **Hard Reject** | Reject zero/negative quantity or negative unit cost |
