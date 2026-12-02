# Aureole Group BI & Data Science Initiative — Stage 3A Architecture Completion Report

**Stage:** 3A — Minimum Viable Database Architecture (`Workstream A: Technical Preparation`)  
**Status:** `COMPLETE` (Technical Proposal) — **Stage 3B Remains `BLOCKED` Pending Management Inputs**  
**Date:** 2026-12-01  

---

## 1. Executive Summary

Stage 3A has produced a complete, **PROPOSED** relational database architecture for the **Aureole Process Equipment (APE) Service Operations Analytics Pilot**. All nine candidate tables were evaluated against Stage 1 business processes and Stage 2 data-readiness requirements; all nine are justified and implemented in PostgreSQL DDL, accompanied by a Mermaid ERD, a multi-sheet Excel Data Dictionary (with explicit `PM*` / `DS-APE-*` cross-references), validation rules, and an anonymised import strategy.

No fictional company records were created, and no internal company data was accessed.

---

## 2. Deliverables Produced

| Deliverable | Path | Status |
|---|---|---|
| **Database Architecture** | [Database_Architecture.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Database_Architecture.md) | `PROPOSED` |
| **SQL DDL Schema** | [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) | `PROPOSED` (Validated) |
| **Entity Relationship Diagram** | [Database_ERD.mmd](file:///D:/AureoleBI/03_Database_Architecture/ERD/Database_ERD.mmd) | `PROPOSED` (Validated) |
| **Data Dictionary** | [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) | `PROPOSED` |
| **Data Validation Rules** | [Data_Validation_Rules.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Validation_Rules.md) | `PROPOSED` |
| **Data Import & Anonymisation Strategy** | [Data_Import_Strategy.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Import_Strategy.md) | `PROPOSED` |
| **Project Management Tracker** | [Project_Status.md](file:///D:/AureoleBI/00_Project_Management/Project_Status.md), [Project_Charter.md](file:///D:/AureoleBI/00_Project_Management/Project_Charter.md), [Decision_Log.md](file:///D:/AureoleBI/00_Project_Management/Decision_Log.md), [Master_Roadmap.xlsx](file:///D:/AureoleBI/00_Project_Management/Master_Roadmap.xlsx) | `ACTIVE` |

---

## 3. Key Architectural Decisions

1. **9 MVP Tables Included (`ape_service` schema):** `customer_reference`, `warranty_reference`, `equipment_master`, `amc_contracts`, `engineer_reference`, `service_tickets`, `service_assignments`, `spare_parts_master`, `spare_parts_usage`.
2. **`plc_cycle_logs` (`PM14` / `DS-APE-06`) Deferred:** Excluded from Stage 3A MVP DDL because PLC log retention/export (`MC-02` / `T09`) is unconfirmed and belongs to Stage 6 Predictive Maintenance.
3. **Privacy-by-Design (`CP-02`):** Surrogate ID regex constraints (`^CUST_`, `^ENG_`) are enforced directly in SQL `CHECK` constraints to prevent accidental PII ingestion.
4. **Repeat-Visit Modelling:** `service_tickets.parent_ticket_id` (self-referencing FK) + `service_assignments.visit_number` cleanly support First-Time Fix Rate (FTFR) and Repeat Visit Rate KPIs.

---

## 4. Workspace & Documentation Findings

- **Preserved Existing Files:** All Stage 1/2 files in `D:\AureoleBI\docs\` were preserved untouched.
- **Workspace Gap Noted:** `D:\AureoleBI\docs\stage1\` and `D:\AureoleBI\source_docs\` are currently empty on disk (`aureole_stage1_report.md` listed in the master brief is not present in the workspace).
- **Dataset ID Alignment:** Resolved differences between Stage 2 IDs (`PM01`–`PM14`, `S01`, `F01`, `T01`–`T07`) and Master Plan IDs (`DS-APE-01`..`DS-APE-06`, `DS-FIN-01`) via an explicit cross-reference sheet in `Data_Dictionary.xlsx` and `Database_Architecture.md`.

---

## 5. Unverified Assumptions & Remaining Blockers (Stage 3B Prerequisites)

Stage 3B (**Management Validation & Schema Finalisation**) remains **`BLOCKED`** until management provides:
1. **`MC-01`–`MC-06`** confirmations (especially APE pilot approval, sponsor, data owner, ERP/accounting system, and AMC/service logging process).
2. **Authorised anonymised sample exports** (20–50 rows minimum) of:
   - `PM01` / `DS-APE-01`: Installed Base / Equipment Master
   - `PM06` / `DS-APE-02`: Service Call / Ticket Log
   - `PM04` / `DS-APE-03`: Warranty Terms Reference
3. Confirmation of whether `unit_id` reliably links `PM01` and `PM06` in APE's actual records.
