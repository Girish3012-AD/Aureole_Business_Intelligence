# Aureole Process Equipment (APE) — Minimum Viable Database Architecture

**Stage:** 3A — Minimum Viable Database Architecture  
**Status:** `PROPOSED` (Pending Management Validation in Stage 3B)  
**Target Entity:** Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE)  
**Target RDBMS:** PostgreSQL 15+ (schema `ape_service`)  
**Date:** 2026-12-01  

---

## 1. Architectural Purpose & Scope

This document defines the **PROPOSED** relational database architecture for the **APE Service Operations Analytics Pilot**. It translates the Stage 1 business process map ([opportunity-matrix.md](file:///D:/AureoleBI/docs/analysis/opportunity-matrix.md)) and Stage 2 data readiness findings ([Updated_Data_Readiness_Report.md](file:///D:/AureoleBI/docs/stage2/Updated_Data_Readiness_Report.md)) into a normalised, entity-isolated SQL schema.

> [!IMPORTANT]
> **Classification:** `PROPOSED`. Zero internal company datasets have been inspected yet (`MC-01`–`MC-06` remain pending). Column names, data types, and table boundaries **must** be validated against actual authorised company exports in **Stage 3B** before any production ETL or dashboarding begins.

---

## 2. Design Principles Applied

1. **Entity Isolation (`CP-04`):** All tables reside in a dedicated `ape_service` schema. Other Aureole entities (APT, MAH) and unconfirmed entities (Adyukta Foods, Mackea Protech, Horus International) are strictly excluded.
2. **Privacy-by-Design (`CP-02`):** No customer names, phone numbers, email addresses, street addresses, or engineer names are stored. Surrogate keys (`CUST_xxxx`, `ENG_xxx`) are enforced via `CHECK` constraints.
3. **Minimum Viable Scope:** Only tables directly justified by the 4 APE Service Pilot dashboards (Executive Service Performance, Installed Fleet Health, Service Operations, Warranty/AMC & Spare Parts) are included.
4. **No Silent Dataset Renaming:** Both Stage 2 IDs (`PM01`, `PM04`–`PM06`, `PM11`, `PM12`, `PM14`, `S01`) and Master Plan IDs (`DS-APE-01`..`DS-APE-06`, `DS-FIN-01`) are preserved in the cross-reference below.

---

## 3. Dataset ID Cross-Reference

| Stage 2 ID | Master Plan ID | Source Dataset | Target Table(s) | Stage 3A Status |
|---|---|---|---|---|
| `PM01` | `DS-APE-01` | Installed Base / Equipment Master | `equipment_master` | `PROPOSED` (Tier 1 Core) |
| `PM06` | `DS-APE-02` | Service Tickets & Breakdown Log | `service_tickets` | `PROPOSED` (Tier 1 Core) |
| `PM04`, `PM05` | `DS-APE-03` | Warranty Terms & AMC Contract Register | `warranty_reference`, `amc_contracts` | `PROPOSED` (Core / Operational) |
| `PM11` | `DS-APE-04` | Engineer Travel & Service Cost Records | `engineer_reference`, `service_assignments` | `PROPOSED` (Operational) |
| `PM12` | `DS-APE-05` | Spare Parts Master & Usage Log | `spare_parts_master`, `spare_parts_usage` | `PROPOSED` (Operational) |
| `S01`, `F01` | `DS-FIN-01` | Anonymised Customer Master & Sales Ref | `customer_reference` | `PROPOSED` (Tier 1 Core) |
| `PM14` | `DS-APE-06` | PLC Cycle & Alarm Logs | `plc_cycle_logs` | `DEFERRED` (Stage 6 Conditional ML) |

---

## 4. Table Evaluation & Business Justification

All 9 candidate tables from the Stage 3A specification were evaluated:

| # | Table | Decision | Tier | Justification |
|---|---|---|---|---|
| 1 | `customer_reference` | **INCLUDE** | Core | Isolates anonymised customer metadata (`CUST_xxxx`, segment, region) from equipment records; supports regional/segment KPIs without exposing pharma client names. |
| 2 | `warranty_reference` | **INCLUDE** | Core | Stores standard warranty rules (`PM04`: months, parts/labour/travel coverage, exclusions) by model to detect warranty cost leakage. |
| 3 | `equipment_master` | **INCLUDE** | Core | Installed-base denominator (`PM01`) for fleet age, active count, warranty/AMC coverage %, and failure rate per 100 units. |
| 4 | `amc_contracts` | **INCLUDE** | Operational | Tracks AMC start/end dates, annual fees, PM visit entitlements, and renewal status (`PM05`) to measure AMC revenue vs. servicing cost. |
| 5 | `engineer_reference` | **INCLUDE** | Operational | Anonymised field engineer roster (`ENG_xxx`, home region, skill tier) enabling workload and regional dispatch analytics without employee PII. |
| 6 | `service_tickets` | **INCLUDE** | Core | Central fact table (`PM06`) for MTTR, MTBF, First-Time Fix Rate, repeat visits (via self-referencing `parent_ticket_id`), and service/warranty costs. |
| 7 | `service_assignments` | **INCLUDE** | Operational | Resolves 1-to-many relationship between tickets and engineer visits (`PM11`), capturing multi-visit sequences, travel distance, and TA/DA costs. |
| 8 | `spare_parts_master` | **INCLUDE** | Operational | Standardises part SKUs, categories, standard unit costs, and procurement lead times (`PM12`). |
| 9 | `spare_parts_usage` | **INCLUDE** | Operational | Line-item parts consumption per ticket (`PM12`), enabling parts cost by equipment model and warranty-covered parts tracking. |
| — | `plc_cycle_logs` | **DEFER** | Stage 6 ML | Excluded from MVP schema. PLC logs (`PM14`) likely reside at client pharma sites under 21 CFR Part 11; export feasibility (`MC-02`/`T09`) is unconfirmed. |

---

## 5. Technology Selection & Rationale

- **Primary RDBMS:** **PostgreSQL 15+** — Chosen for strict `CHECK` constraints, `NUMERIC(12,2)` exact decimal arithmetic for INR currency, `TIMESTAMPTZ` timezone awareness, `GENERATED ALWAYS AS` computed columns, and native compatibility with Python (`SQLAlchemy`/`psycopg`) and Power BI.
- **Reversibility:** Standard ANSI SQL types and explicit `CONSTRAINT` naming allow straightforward porting to MySQL 8+ or SQL Server if `MC-03` reveals an existing Microsoft/MySQL stack.

---

## 6. Key Assumptions Requiring Management Validation (Stage 3B)

1. **`unit_id` Linkage (`GAP-004`, `GAP-010`):** Assumes every service ticket in `PM06` can be deterministically linked to a unique `unit_id` in `PM01`. If historical tickets are logged only by customer name or invoice number, a fuzzy/manual reconciliation step will be needed in Stage 3B/4.
2. **Warranty vs. AMC Precedence (`MC-02`):** Assumes a service ticket's `is_warranty_claim` flag can be cross-checked against `equipment_master.warranty_end_date` and `warranty_reference` coverage rules.
3. **Cost Granularity:** Assumes `travel_cost_inr`, `labour_cost_inr`, and `parts_cost_inr` are available either at the ticket header level (`service_tickets`) or derivable from `service_assignments` and `spare_parts_usage`.
4. **Repeat Visit Linkage:** Assumes repeat visits can be identified either via an explicit `parent_ticket_id` or via a Stage 4 rule (e.g., same `unit_id` + `failure_mode` within 30 days).

---

## 7. Related Stage 3A Deliverables

- SQL DDL: [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql)
- Entity Relationship Diagram: [Database_ERD.mmd](file:///D:/AureoleBI/03_Database_Architecture/ERD/Database_ERD.mmd)
- Data Dictionary: [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx)
- Validation Rules: [Data_Validation_Rules.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Validation_Rules.md)
- Import & Anonymisation Strategy: [Data_Import_Strategy.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Import_Strategy.md)
- Stage 3A Completion Report: [Stage_3A_Architecture_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Architecture_Report.md)
