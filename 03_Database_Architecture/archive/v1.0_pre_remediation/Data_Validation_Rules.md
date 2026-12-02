# Aureole Process Equipment (APE) — Data Validation Rules (Stage 3A)

**Status:** `PROPOSED` (To be calibrated against actual sample exports in Stage 3B)  
**Scope:** Stage 3A `ape_service` schema (9 tables)  
**Date:** 2026-12-01  

---

## 1. Validation Tiers

Validation is enforced at two layers:
1. **Database-Layer Constraints (`Database_Schema.sql`):** Hard `NOT NULL`, `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, and `CHECK` constraints that reject structurally invalid records.
2. **Pipeline-Layer Quality Rules (Stage 4 Python/SQL):** Business-logic checks that quarantine or flag anomalies (warnings vs. hard rejections) before loading into the curated `ape_service` schema.

---

## 2. Table-by-Table Validation Rules

### 2.1 `customer_reference`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-CUST-01` | `customer_id` | Must match `^CUST_[A-Za-z0-9_-]+$` and be non-null/unique | **Hard Reject** | Quarantine row; block PII leakage |
| `VR-CUST-02` | `client_segment` | Must be in controlled vocabulary (`Pharma`, `Biotech`, `Hospital`, `Research`, `Chemical`, `Food_Beverage`, `Export_Distributor`, `Other`) | **Quarantine / Map** | Map via lookup table in Stage 4 |
| `VR-CUST-03` | `region`, `state_or_country` | Non-empty; must not contain street-level address or contact info | **Warning / Scrub** | Strip address tokens during anonymisation |

### 2.2 `warranty_reference`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-WAR-01` | `standard_warranty_months` | `BETWEEN 0 AND 120` | **Hard Reject** | Flag invalid policy duration |
| `VR-WAR-02` | `effective_from`, `effective_to` | `effective_to IS NULL OR effective_to >= effective_from` | **Hard Reject** | Fix policy date range |

### 2.3 `equipment_master`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-EQP-01` | `unit_id` | Non-null, unique, trimmed uppercase | **Hard Reject** | Deduplicate or quarantine |
| `VR-EQP-02` | `customer_id` | Must exist in `customer_reference` | **Hard Reject** | Load `customer_reference` first |
| `VR-EQP-03` | `chamber_capacity_liters` | `NULL` or `> 0` | **Hard Reject** | Nullify `0` or negative values with warning |
| `VR-EQP-04` | `install_date`, `dispatch_date` | `dispatch_date IS NULL OR install_date >= dispatch_date` | **Warning / Quarantine** | Flag date inversion for Stage 3B review |
| `VR-EQP-05` | `warranty_start_date`, `warranty_end_date` | `warranty_end_date >= warranty_start_date` | **Hard Reject** | Flag inverted warranty dates |
| `VR-EQP-06` | `control_type` | In (`PLC`, `Microprocessor`, `Manual`, `Unknown`) | **Map / Default** | Default unrecognised to `Unknown` |

### 2.4 `amc_contracts`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-AMC-01` | `unit_id`, `customer_id` | Both FKs must exist in parent tables | **Hard Reject** | Quarantine orphan contract |
| `VR-AMC-02` | `start_date`, `end_date` | `end_date >= start_date` | **Hard Reject** | Flag inverted contract dates |
| `VR-AMC-03` | `annual_fee_inr` | `>= 0` | **Hard Reject** | Flag negative fee |
| `VR-AMC-04` | Overlapping active contracts | No two `Active` contracts for the same `unit_id` with overlapping `[start_date, end_date]` | **Warning** | Flag duplicate/overlapping AMC for review |

### 2.5 `engineer_reference`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-ENG-01` | `engineer_id` | Must match `^ENG_[A-Za-z0-9_-]+$` (no employee names/emails) | **Hard Reject** | Block PII ingestion |

### 2.6 `service_tickets`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-TKT-01` | `ticket_id` | Non-null, unique | **Hard Reject** | Deduplicate on `(ticket_id)` |
| `VR-TKT-02` | `unit_id` | Must exist in `equipment_master` | **Quarantine (Critical)** | Log orphan ticket; do not drop silently |
| `VR-TKT-03` | `reported_at`, `resolved_at` | `resolved_at IS NULL OR resolved_at >= reported_at` | **Hard Reject** | Flag negative resolution time |
| `VR-TKT-04` | `ticket_status`, `resolved_at` | If `ticket_status = 'Closed'`, `resolved_at` should be `NOT NULL` | **Warning** | Flag incomplete closure |
| `VR-TKT-05` | `downtime_hours` | `NULL` or `>= 0`; flag outliers `> 720` hrs (30 days) for review | **Hard Reject (<0) / Warning (>720)** | Review long-duration outliers |
| `VR-TKT-06` | `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr` | All `>= 0` | **Hard Reject** | Flag negative costs |
| `VR-TKT-07` | `parent_ticket_id` | Must not equal `ticket_id`; must exist in `service_tickets` | **Hard Reject** | Prevent circular repeat-visit reference |
| `VR-TKT-08` | `is_warranty_claim` vs `warranty_end_date` | If `is_warranty_claim = TRUE` and `reported_at::date > unit.warranty_end_date`, flag potential warranty leakage | **Business Alert** | Surface in Warranty Leakage KPI |

### 2.7 `service_assignments`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-ASG-01` | `(ticket_id, visit_number, engineer_id)` | Unique composite key; `visit_number >= 1` | **Hard Reject** | Prevent duplicate visit rows |
| `VR-ASG-02` | `site_arrival_at`, `site_departure_at` | `site_departure_at >= site_arrival_at` | **Hard Reject** | Flag inverted site timestamps |

### 2.8 `spare_parts_master` & `spare_parts_usage`
| Rule ID | Column(s) | Rule / Expression | Severity | Action on Failure |
|---|---|---|---|---|
| `VR-PRT-01` | `quantity` | `> 0` | **Hard Reject** | Reject zero/negative usage |
| `VR-PRT-02` | `unit_cost_inr` | `>= 0` | **Hard Reject** | Reject negative unit cost |
| `VR-PRT-03` | Cost reconciliation | `ABS(service_tickets.parts_cost_inr - SUM(spare_parts_usage.line_cost_inr)) <= 1.00` (when `spare_parts_usage` rows exist) | **Warning** | Flag cost mismatch between ticket header and line items |
