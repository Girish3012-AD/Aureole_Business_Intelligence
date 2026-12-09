# AureoleBI Independent Demo — Synthetic Dataset Dictionary

- **Schema Target:** `ape_service` (`Database_Schema.sql` `v2.0`) · Collection Version `ape_service_v2.0_demo_collection_v1.0`
- **Classification:** `SYNTHETIC_INDEPENDENT_DEMO` (`synthetic_label = SYNTHETIC`)
- **Seed / Deterministic Timestamp:** `20261209` / `2026-12-09T00:00:00Z`
- **Privacy Guarantee:** Zero real customer names, engineer names, emails, phone numbers, addresses, PIN codes, PANs, GSTINs, Aadhaars, or IFSCs. All files carry explicit `SYNTHETIC` labeling.

---

## 1. Dataset Inventory Overview

| Dataset | Scope Tier | Target Table(s) (`ape_service`) | Row / Doc Count | Formats | Key Surrogates |
|---|---|---|---|---|---|
| **`PM01` (Customers)** | Core Track 1 Demo | `customer_reference` | `40` rows | CSV, XLSX | `CUST_0001`..`CUST_0040` |
| **`PM01` (Equipment)** | Core Track 1 Demo | `equipment_master` | `120` rows (`4` families × `30`) | CSV, XLSX | `EQ_DEMO_0001`..`EQ_DEMO_0120` |
| **`PM04` (Policies)** | Core Track 1 Demo | `warranty_reference` | `6` docs (`3` TXT, `3` PDF) + `6` extracted rows | TXT, PDF, CSV, XLSX | `WPOL_DEMO_01`..`WPOL_DEMO_06` |
| **`PM05` (AMC)** | Core Track 1 Demo | `amc_contracts` | `64` rows (`2` active overlaps) | CSV, XLSX | `AMC_DEMO_0001`..`AMC_DEMO_0064` |
| **`PM06` (Tickets)** | Core Track 1 Demo | `service_tickets` | `180` rows (`12` Open, `12` Repeat) | CSV, XLSX | `TKT_DEMO_0001`..`TKT_DEMO_0180` |
| **`PM11` (Engineers & Visits)** | Optional Demo-Isolated | `engineer_reference`, `service_assignments` | `15` engineers + `210` visit rows | CSV, XLSX | `ENG_0001`..`ENG_0015`, `assignment_id` `1..210` |
| **`PM12` (Parts Master & Usage)** | Optional Demo-Isolated | `spare_parts_master`, `spare_parts_usage` | `18` SKUs + `95` usage rows | CSV, XLSX | `SKU_DEMO_001`..`SKU_DEMO_018`, `usage_id` `1..95` |

---

## 2. Field-Level Specifications

### 2.1 `PM01` — Customers Reference (`PM01_SYNTHETIC_Customers_Reference`)
| Column | Type | Nullable | Rule / Domain |
|---|---|---|---|
| `customer_id` | `VARCHAR(20)` | No (`PK`) | `^CUST_[0-9]{4}$` (`CUST_0001`..`CUST_0040`) |
| `client_segment` | `VARCHAR(40)` | No (`FK`) | `Pharma`, `Biotech`, `Hospital`, `Research`, `Chemical` |
| `region` | `VARCHAR(50)` | No | `West`, `South`, `North`, `Central`, `East`, `Export` |
| `state_or_country` | `VARCHAR(60)` | No | Coarse state/country only (no PIN/street) |
| `is_key_account` | `BOOLEAN` | No | `True` / `False` |
| `active_flag` | `BOOLEAN` | No | `True` |
| `target_entity_code` | `VARCHAR(10)` | No | Strictly `'APE'` (`ANON-05`) |
| `data_classification` | `VARCHAR(40)` | No | `'SYNTHETIC_INDEPENDENT_DEMO'` |
| `synthetic_label` | `VARCHAR(16)` | No | `'SYNTHETIC'` |

### 2.2 `PM01` — Equipment Master (`PM01_SYNTHETIC_Equipment_Master`)
| Column | Type | Nullable | Rule / Domain |
|---|---|---|---|
| `unit_id` | `VARCHAR(30)` | No (`PK`) | `EQ_DEMO_0001`..`EQ_DEMO_0120` |
| `model_type` | `VARCHAR(60)` | No | `Horizontal Autoclave`, `Vertical Autoclave`, `Lab Autoclave Benchtop`, `Pure Steam Generator`, `ETO Sterilizer`, `Multi-Column Distillation` |
| `product_family` | `VARCHAR(40)` | No | 4 balanced families (`30` each): `Autoclave`, `PSG`, `ETO_Sterilizer`, `Distillation` |
| `chamber_capacity_liters` | `INTEGER` | Yes | Positive integer (`50`..`2000`) |
| `control_type` | `VARCHAR(30)` | No | `PLC_HMI`, `Microprocessor`, `Relay_Logic` |
| `customer_id` | `VARCHAR(20)` | No (`FK`) | Valid `PM01` customer (`CUST_0001`..`CUST_0040`) |
| `client_segment`, `region`, `state_or_country`, `is_key_account`, `active_flag` | — | No | Consistent denormalized customer attributes matching `PM01_Customers_Reference` |
| `warranty_policy_id` | `VARCHAR(20)` | Yes (`FK`) | Matches model in `PM04` (`WPOL_DEMO_01`..`WPOL_DEMO_06`) |
| `manufacturing_year` | `SMALLINT` | Yes | `2022`..`2026` (`1995..2035` check) |
| `dispatch_date`, `install_date`, `sat_date` | `DATE` | Yes | `sat_date >= install_date >= dispatch_date`; 17 rows have null `install_date`/`sat_date` (`ISS-3A-02`) |
| `warranty_start_date`, `warranty_end_date` | `DATE` | Yes | `warranty_end_date >= warranty_start_date` |
| `lifecycle_status` | `VARCHAR(30)` | No | `Active`, `Under_Warranty`, `Decommissioned` |
| `target_entity_code`, `data_classification`, `synthetic_label` | — | No | `'APE'`, `'SYNTHETIC_INDEPENDENT_DEMO'`, `'SYNTHETIC'` |

### 2.3 `PM04` — Fictional Warranty Policies (`PM04_SYNTHETIC_Policy_01..06` + `Extracted`)
| Column | Type | Nullable | Rule / Domain |
|---|---|---|---|
| `warranty_policy_id` | `VARCHAR(20)` | No (`PK`) | `WPOL_DEMO_01`..`WPOL_DEMO_06` |
| `model_type` | `VARCHAR(60)` | No | 1:1 with the 6 equipment models |
| `standard_warranty_months` | `SMALLINT` | No | `12` (`WPOL_DEMO_01..02`), `18` (`WPOL_DEMO_03..04`), `24` (`WPOL_DEMO_05..06`) |
| `parts_covered`, `labour_covered`, `travel_covered`, `consumables_excluded` | `BOOLEAN` | No | Policy coverage matrix flags |
| `exclusions_summary` | `TEXT` | Yes | Zero-PII synthetic exclusion clause |
| `effective_from`, `effective_to` | `DATE` | `effective_from` No | `effective_to IS NULL OR effective_to >= effective_from` |
| `active_flag` | `BOOLEAN` | No | `True` |

### 2.4 `PM05` — AMC Contracts (`PM05_SYNTHETIC_AMC_Contracts`)
| Column | Type | Nullable | Rule / Domain |
|---|---|---|---|
| `amc_contract_id` | `VARCHAR(30)` | No (`PK`) | `AMC_DEMO_0001`..`AMC_DEMO_0064` |
| `unit_id` | `VARCHAR(30)` | No (`FK`) | Valid `PM01` unit |
| `customer_id` | `VARCHAR(20)` | No (`FK`) | Consistent with unit owner in `PM01` |
| `contract_type` | `VARCHAR(40)` | No (`FK`) | `Comprehensive`, `Non-Comprehensive`, `Calibration_Only` |
| `start_date`, `end_date` | `DATE` | No | `end_date >= start_date`; includes 2 intentional active overlaps on `EQ_DEMO_0001`, `EQ_DEMO_0002` |
| `annual_fee_inr` | `NUMERIC(12,2)` | No | `>= 0` (`24000.00`..`98000.00`) |
| `entitled_pm_visits` | `SMALLINT` | No | `2` or `4` (`>= 0`) |
| `renewal_status` | `VARCHAR(30)` | No | `Active`, `Renewed`, `Pending` (Upcoming), `Expired`, `Cancelled` |

### 2.5 `PM06` — Service Tickets (`PM06_SYNTHETIC_Service_Tickets`)
| Column | Type | Nullable | Rule / Domain |
|---|---|---|---|
| `ticket_id` | `VARCHAR(30)` | No (`PK`) | `TKT_DEMO_0001`..`TKT_DEMO_0180` |
| `unit_id` | `VARCHAR(30)` | No (`FK`) | Valid `PM01` unit |
| `amc_contract_id` | `VARCHAR(30)` | Yes (`FK`) | Valid `PM05` active contract if covered |
| `parent_ticket_id` | `VARCHAR(30)` | Yes (`FK`) | Earlier parent ticket for 12 repeat-visit tickets (`<> ticket_id`) |
| `reported_at`, `first_response_at`, `resolved_at` | `TIMESTAMPTZ` | `reported_at` No | ISO-8601 `+05:30`; `resolved_at >= first_response_at >= reported_at`; null `resolved_at` on `12` Open tickets |
| `ticket_type` | `VARCHAR(40)` | No (`FK`) | `Breakdown`, `Preventive_Maintenance`, `Warranty`, `Installation` |
| `failure_mode` | `VARCHAR(60)` | No (`FK`) | `Gasket`, `Valve`, `Vacuum_Pump`, `Sensor`, `PLC`, `Heater`, `Mechanical`, `UNCLASSIFIED` |
| `severity`, `ticket_status` | `VARCHAR(30)` | No | `Critical`/`High`/`Medium`/`Low`; `Open`/`Closed` |
| `is_warranty_claim`, `first_time_fix_flag`, `repeat_visit_flag` | `BOOLEAN` | `first_time_fix_flag` Yes | Operational service indicators |
| `downtime_hours` | `NUMERIC(8,2)` | Yes | `>= 0` (`1.50`..`42.00` for Closed, null for Open) |
| `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr` | `NUMERIC(12,2)` | No | `>= 0` |
| `engineer_id` | `VARCHAR(20)` | No | `ENG_0001`..`ENG_0015` (inline `CF-05` candidate) |
| `resolution_summary` | `TEXT` | Yes | Synthetic zero-PII resolution log |

### 2.6 `PM11` — Engineer Reference & Assignments (Demo-Isolated Optional)
- **Engineer Reference (`15` rows):** `engineer_id` (`ENG_0001`..`ENG_0015`), `home_base_region`, `skill_tier`, `employment_type`, `active_flag`.
- **Service Assignments (`210` rows):** `assignment_id` (`1..210`), `ticket_id` (`FK -> PM06`), `engineer_id` (`FK -> Engineer Reference`), `visit_number` (`1` or `2`; unique `(ticket_id, visit_number, engineer_id)`), `assigned_at`, `site_arrival_at`, `site_departure_at`, `visit_outcome`, `travel_distance_km`, `travel_cost_inr`, `allowance_inr`.

### 2.7 `PM12` — Spare Parts Master & Usage (Demo-Isolated Optional)
- **Spare Parts Master (`18` rows):** `part_sku` (`SKU_DEMO_001`..`SKU_DEMO_018`), `part_name`, `part_category` (`ref_part_categories`), `uom`, `standard_unit_cost_inr`, `standard_lead_time_days`, `criticality_tier`, `active_flag`.
- **Spare Parts Usage (`95` rows):** `usage_id` (`1..95`), `ticket_id` (`FK -> PM06`), `part_sku` (`FK -> Spare Parts Master`), `quantity` (`> 0`), `unit_cost_inr` (`>= 0`), `line_cost_inr` (`quantity * unit_cost_inr`), `is_warranty_covered`, `actual_lead_time_days`, `replaced_at`.
