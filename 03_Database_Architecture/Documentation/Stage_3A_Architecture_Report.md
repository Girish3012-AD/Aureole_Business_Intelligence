# Aureole Group BI & Data Science Initiative — Stage 3A Architecture Completion Report (`v2.0`)

**Stage:** 3A — Minimum Viable Database Architecture (`Workstream A: Technical Preparation`)  
**Version:** `2.0` (Remediated; `v1.0` preserved in `03_Database_Architecture/archive/v1.0_pre_remediation/`)  
**Status:** **`READY FOR POSTGRESQL VALIDATION`** (`ISS-3A-03` Open) — **Stage 3B Remains `BLOCKED` Pending Management Inputs**  
**Date:** 2026-12-01  

---

## 1. Executive Summary

Stage 3A (`v2.0`) delivers a remediated, **PROPOSED** relational database architecture for the **Aureole Process Equipment (APE) Service Operations Analytics Pilot**. Following the Stage 3A technical audit, all 5 authorised remediation issues (`ISS-3A-01`, `ISS-3A-02`, `ISS-3A-04`, `ISS-3A-05`, `ISS-3A-06`) have been resolved in SQL, ERD, Data Dictionary, and documentation, and all 6 original Research Pack files (`ISS-3A-07`) have been recovered verbatim into `source_docs/research_pack/`.

Live PostgreSQL 15+ execution (`ISS-3A-03`) remains **OPEN** because `psql` is unavailable locally and the Docker Desktop daemon is stopped. No fictional company records were created, and zero internal company datasets were accessed.

---

## 2. Stage 3A Deliverables (`v2.0`)

| Deliverable | Path | Status |
|---|---|---|
| **Database Architecture (`v2.0`)** | [Database_Architecture.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Database_Architecture.md) | `PROPOSED` (`v2.0`) |
| **SQL DDL Schema (`v2.0`)** | [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) | `PROPOSED` (Static + SQLite-simulated; PG 15+ pending) |
| **Entity Relationship Diagram (`v2.0`)** | [Database_ERD.mmd](file:///D:/AureoleBI/03_Database_Architecture/ERD/Database_ERD.mmd) | `PROPOSED` (14 tables, 16 FKs verified) |
| **Data Dictionary (`v2.0`)** | [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) | `PROPOSED` (100% SQL parity: 14 tables, 130 cols, 2 views) |
| **Data Validation Rules (`v2.0`)** | [Data_Validation_Rules.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Validation_Rules.md) | `PROPOSED` (`v2.0`) |
| **Data Import & Anonymisation Strategy (`v2.0`)** | [Data_Import_Strategy.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Data_Import_Strategy.md) | `PROPOSED` (`v2.0`) |
| **Technical Audit & Remediation Reports** | [Stage_3A_Technical_Audit_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Technical_Audit_Report.md), [Stage_3A_Issue_Register.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Issue_Register.xlsx), [Stage_3A_Remediation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Stage_3A_Remediation_Report.md) | `COMPLETE` (Stage 3A Review Track) |
| **Recovered Source Docs** | [SOURCE_INDEX.md](file:///D:/AureoleBI/source_docs/SOURCE_INDEX.md), [RECOVERY_STATUS.md](file:///D:/AureoleBI/docs/stage1/RECOVERY_STATUS.md) | `RECOVERED` (6/6 Pack Files; `aureole_stage1_report.md` unavailable) |

---

## 3. Material Schema Changes (`v1.0` -> `v2.0`)

1. **5 Extensible Reference Tables (`ISS-3A-02`):** Added `ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, and `ref_part_categories` (all seeded with `'UNCLASSIFIED'` + `'PROPOSED'` tags) replacing unverified hardcoded enum `CHECK` constraints.
2. **Relaxed Unverified `CHECK` / `NOT NULL` Constraints (`ISS-3A-02`):** Converted unverified status/tier `CHECK` enums to non-blank checks (`LENGTH(TRIM(...)) > 0`) and made `equipment_master.install_date` nullable (with documented exclusion from age KPIs).
3. **`line_cost_inr` Nullability Fixed (`ISS-3A-01`):** Added `NOT NULL` to `spare_parts_usage.line_cost_inr`.
4. **Authoritative Cost View (`ISS-3A-04`):** Added `ape_service.v_ticket_cost_summary` enforcing child-over-header precedence to eliminate double-counting.
5. **`updated_at` Triggers (`ISS-3A-05`):** Added `ape_service.fn_set_updated_at()` and `BEFORE UPDATE` triggers on the 4 mutable tables containing `updated_at`.
6. **AMC Status View (`ISS-3A-06`):** Added `ape_service.v_equipment_amc_status` deriving `Active`, `Upcoming`, `Expired`, and `Unavailable` states per `unit_id`.

---

## 4. Remaining Blockers (PostgreSQL Validation & Stage 3B)

1. **`ISS-3A-03` (Technical Gate):** Execute [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) against a live PostgreSQL 15+ instance.
2. **Stage 3B (`BLOCKED` Management Gate):** Confirm `MC-01`–`MC-06` and supply authorised anonymised sample exports (`PM01`/`DS-APE-01`, `PM06`/`DS-APE-02`, `PM04`/`DS-APE-03`).
