# 16 — Aureole Group BI Initiative: Executive Requirements Summary (Batch 1 Baseline)

- **Document ID:** `16` (Batch 1 Executive Synthesis — Consolidates [01_Company_Research_and_Evidence_Report.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/01_Company_Research_and_Evidence_Report.md), [02_Simulated_Stakeholder_Personas.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/02_Simulated_Stakeholder_Personas.md), and [03_Simulated_Stakeholder_Consultation_Records.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/03_Simulated_Stakeholder_Consultation_Records.md))
- **Target Entity:** Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE — **Proposed Pilot #1**)
- **Authoritative Technical Baseline (`E2`):** `ape_service` ([Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) `v2.0`, PostgreSQL `16.14 PASS` — `14` tables, `130` cols, `16` FKs, `15` `idx_*` indexes, `2` views, `4` triggers; [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx))
- **Date:** `2026-12-02`
- **Current Gate Status:** **Stage 3A Complete (Technical)** | **Stage 3B `BLOCKED`** ([Stage_3B_Readiness_Checklist.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Readiness_Checklist.md)) | **`MC-01`–`MC-06` `PENDING MANAGEMENT RESPONSE`** ([Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md))

> [!IMPORTANT]
> **Critical Epistemic Safeguard (`E1`–`E5`):** This document separates verified public/technical facts (`E1`, `E2`) and logical inferences (`E3`) from **hypothetical simulated stakeholder requirements (`E4`)** and **unknown company realities (`E5`)**. No actual stakeholder interviews have occurred, no management approvals exist, no existing SQL/project files were altered, and Track 2 (`AureoleBI_Project_Handover/`) remains strictly excluded.

---

## 1. Actual vs. Simulated Information Separation Matrix

| Evidence Tier | Verified / Documented Baseline Inside Batch 1 | Validation / Governance Rule |
|---|---|---|
| **`E1` (Public Verified & Preliminary)** | APE corporate details (`2005`, Vasai East HQ, Sinnar MIDC plant, MD Dr. Kiran Chhagan Badgujar), `11` product variants (`Autoclaves`, `PSG`, `ETO`, `Distillation`), quality certifications (`ISO 9001:2015`, `ASME`, `BPE`, `cGMP`, `21 CFR Part 11`); Group registry discrepancies (`Adyukta Foods` Vishal Surve, unlisted `Mackea Protech` & `Horus`). Website unit counts (`2,000+` sold / `1,422+` installs / `558+` clients) & sectors are **`E1 (Preliminary Website Claim)`** only. | Retained as verified public context; website self-claims must NOT be treated as audited fleet denominators. |
| **`E2` (Repository Technical Baseline)** | `ape_service` DDL (`v2.0`) validated on PG `16.14` (`17/17` groups `PASS`, `ISS-3A-03` & `ISS-3A-05` `CLOSED`); `130`-col `Data_Dictionary.xlsx` (`10` governance / `45` tech assumption / `75` unresolved business def); `130`-col `Source_to_Target_Mapping`; 14-step ingestion workflow; 10-gate Stage 3B checklist (`1` met, `4` partial/prepared, `5` blocked); `Data_Collection_Tracker.xlsx`. | Immutable technical baseline preserved untouched (`0` edits made to SQL/DD/ERD/Track 2). |
| **`E3` (Reasonable Business Inference)** | APE operational value chain (`FAT -> Dispatch -> Install -> SAT -> Post-Sale`), high pharma downtime sensitivity, Pilot #1 prioritisation (`OPP-02` + `OPP-05` = `3.3/5`), candidate failure families (`EV-027`). | Must be verified empirically during Stage 3B walkthrough & sample profiling. |
| **`E4` (Simulated Stakeholders & Requirements)** | `6` hypothetical role personas (`SIM-P01`–`SIM-P06`), `6` simulated consultations (`SIM-INT-01`–`06`), and `24` hypothetical business requirements (`REQ-SIM-01`–`24`). | **Strictly hypothetical baseline**; zero items marked confirmed until real stakeholder input arrives. |
| **`E5` (Unknown Company Truth)** | All `6` Management Confirmations (`MC-01`–`MC-06`), ERP/accounting software (`T01`–`T07`), AMC existence/tiers/grace rules, ticket workflow & `unit_id` linkage, `PM04` policy format/terms, actual revenues/headcount, staff names, and missing `aureole_stage1_report.md` / `data_requirement_.docx`. | Marked **`PENDING MANAGEMENT CONFIRMATION`** across every tracker and report. |

---

## 2. Consolidated Business Requirements Baseline (`E2` + `E4` Traceability)

| Domain | Simulated Business Requirement IDs (`E4`) | Authoritative Technical Support (`E2` Schema / Docs) | Validation Status & Blocking `MC` |
|---|---|---|---|
| **1. Governance, Privacy, Entity Isolation & Pilot Scope** | `REQ-SIM-01`, `REQ-SIM-02` *(cross-cutting Pilot #1 scope)*, `REQ-SIM-03`, `REQ-SIM-04`, `REQ-SIM-21`, `REQ-SIM-22`, `REQ-SIM-23`, `REQ-SIM-24` | `ape_service` isolation (`CP-04`), Pilot #1 Service Ops & Warranty/AMC boundary (`MC-04`, spanning Domains 2–5), `^CUST_` / `^ENG_` regex checks (`CP-02`), `0` PII cols, `0` `PUBLIC` grants, `SHA-256` & `batch_id` workflow. **Gap:** Least-privilege `ROLE` grants (`REM-TECH-01`). | **`PENDING`** (`MC-01`, `MC-04`, `MC-05`, `MC-06`, `REM-TECH-01`) |
| **2. Installed Base & Equipment Master (`PM01`)** | `REQ-SIM-17` *(within Pilot #1 scope `REQ-SIM-02`)* | `customer_reference` + `equipment_master` (nullable `install_date` `DEC-009`, `dispatch<=install<=sat` checks, `ref_client_segments` `'UNCLASSIFIED'` fallback). | **`PENDING`** (`MC-02`, `MC-03`, `MC-04`, `BA-01`, `BA-03`) |
| **3. Service Operations & Reliability (`PM06`, `PM11`, `PM12`)** | `REQ-SIM-05`, `REQ-SIM-06`, `REQ-SIM-07`, `REQ-SIM-08`, `REQ-SIM-13`, `REQ-SIM-14`, `REQ-SIM-15`, `REQ-SIM-16` | `service_tickets`, `service_assignments` (`uq_ticket_visit_engineer`), `spare_parts_*`, extensible `ref_ticket_types` & `ref_failure_modes`, `staging.dq_quarantine` design, deferred `plc_cycle_logs` (`DEC-006`). | **`PENDING`** (`MC-02`, `MC-03`, `BA-02`, `BA-04`, `BA-05`, `GAP-009`) |
| **4. Warranty Coverage, Ticket-Cost Consistency & Cost Control (`PM04`, `v_ticket_cost_summary`)** | `REQ-SIM-09`, `REQ-SIM-10`, `REQ-SIM-12` *(zero-cost child visit semantics & GST rules)*, `REQ-SIM-18`, `REQ-SIM-19`, `REQ-SIM-20` | `warranty_reference` (`effective_from`/`to`, `0..120` months, `parts`/`labour`/`travel`/`consumables`), `line_cost_inr` `GENERATED STORED NOT NULL`, `v_ticket_cost_summary` child-over-header precedence (`> 0` vs `assignment_count`/`parts_line_count > 0`) + variance flags ([Cost_Consistency_and_Aggregation_Rules.md](file:///D:/AureoleBI/03_Database_Architecture/Cost_Consistency_and_Aggregation_Rules.md)). | **`PENDING`** (`MC-02`, `MC-03`, `PM04`, `BA-07`, `BA-08`) |
| **5. AMC Lifecycle & Commercial Coverage (`PM05`, `v_equipment_amc_status`)** | `REQ-SIM-11`, `REQ-SIM-12` *(GST fee comparability — shared with Domain 4)* | `amc_contracts` (`0..N` per unit), `ref_amc_contract_types`, `v_equipment_amc_status` 1:1 `unit_id` grain (`Active > Upcoming > Expired > Unavailable`) & overlap flag (`VR-AMC-04`). | **`PENDING`** (`MC-02`, `MC-03`, `PM05`, `BA-06`) |

### 2.1 Persona-to-Session Traceability Index (`E4` Hypothetical Set)

| Persona (`02`) | Session (`03`) | Elicited Simulated Requirements (`E4`) | Validation Status |
|---|---|---|---|
| `SIM-P01` | `SIM-INT-01` | `REQ-SIM-01`–`REQ-SIM-04` | `PENDING MANAGEMENT CONFIRMATION` |
| `SIM-P02` | `SIM-INT-02` | `REQ-SIM-05`–`REQ-SIM-08` | `PENDING MANAGEMENT & STAGE 3B CONFIRMATION` |
| `SIM-P03` | `SIM-INT-03` | `REQ-SIM-09`–`REQ-SIM-12` | `PENDING MANAGEMENT & STAGE 3B CONFIRMATION` |
| `SIM-P04` | `SIM-INT-04` | `REQ-SIM-13`–`REQ-SIM-16` | `PENDING STAGE 3B SAMPLE PROFILING` |
| `SIM-P05` | `SIM-INT-05` | `REQ-SIM-17`–`REQ-SIM-20` | `PENDING PM04 DOCUMENTARY INSPECTION` |
| `SIM-P06` | `SIM-INT-06` | `REQ-SIM-21`–`REQ-SIM-24` | `PENDING MC-06 SIGN-OFF & REM-TECH-01` |

---

## 3. Assumptions, Limitations & Baseline Observations

1. **Simulated Requirements Limitation (`E4`):** Requirements `REQ-SIM-01`–`24` were derived without live user interviews; any assumption contradicted during the real Management Walkthrough must be revised via Stage 3B `SCR`s rather than forced onto APE staff.
2. **Unconfirmed Operational Assumptions (`BA-01`–`BA-08`, `E5`):** Client sector lists (`company-register.md`), failure modes (`EV-027`), warranty start triggers (dispatch vs install vs SAT), `0..120` month warranty ceiling, repeat-visit day definitions, formal AMC existence/cancellation wording (`'Cancelled'`), and header-vs-child cost entry patterns (`v_ticket_cost_summary` `> 0` predicate) remain unverified until `MC-02`/`MC-03` & sample data arrive.
3. **Proposed Pilot KPI Definition Gap — MTBF (`E5` — Pending `MC-04` & `MC-02`):** `MTBF` (Mean Time Between Failures) is listed only as a **proposed** pilot KPI in `MC-04`; no calculation formula or failure-interval rule is assumed or confirmed. Before Stage 5 BI calculation, management must explicitly confirm:
   - What constitutes a qualifying failure event (vs. preventive maintenance or client utility/operator issues);
   - Which equipment operating period is used (start anchor: dispatch vs. install vs. SAT, and active fleet boundaries);
   - How repaired, replaced, or repeated/multi-visit failures reset or segment failure intervals; and
   - Whether operating hours (dependent on unconfirmed `PM14` PLC logs) or calendar time are used (`MC-04` remains `PENDING MANAGEMENT RESPONSE`).
4. **Minor Baseline Documentation Notes Observed (`E2` — Preserved Untouched in Batch 1):**
   - `Data_Dictionary.xlsx` `Views_Summary` omits 4 diagnostic columns of `v_ticket_cost_summary` (`header_travel_cost_inr`, `child_travel_cost_inr`, `header_parts_cost_inr`, `child_parts_cost_inr`).
   - `Database_ERD.mmd` omits `created_at` on the 5 `ref_*` entities (`125` attrs shown vs `130` SQL columns).
   - `PostgreSQL_Validation_Test_Suite.sql` line 4 comment references `PG-T01 through PG-T16` while implementing `PG-T01`–`PG-T11` (complemented by `PG-S01`–`PG-S06`).
   - Historical Stage 1 files `aureole_stage1_report.md` and `data_requirement_.docx` are `UNAVAILABLE`, and local `Aureole_Process_Equipment.pdf` (`AV-03`) is not yet downloaded.

---

## 4. Implications for the Existing APE Database & BI Implementation

1. **Architecture Fit (`E2` Validation Verdict):** Despite zero real data to date, the Stage 3A `v2.0` PostgreSQL `16.14` schema (`ape_service`) already mitigates the highest anticipated SME onboarding risks reflected in simulation (already remediated during Stage 3A):
   - Unknown taxonomies will **not crash loads** thanks to 5 `ref_*` tables with `'UNCLASSIFIED'` defaults + non-blank checks (`DEC-008`).
   - Missing historical `install_date` values will **not drop fleet units** (`DEC-009`).
   - Dual header/line costs will **not double-count BI spend** (`v_ticket_cost_summary`, `DEC-010`).
   - Sequential/overlapping contracts will **not fan out equipment counts** (`v_equipment_amc_status`, `DEC-012`).
2. **Expected Stage 3B Change-Request (`SCR`) Triggers (`E3`/`E4` -> Stage 3B Watchlist):**
   - If `PM05` reveals customer-level blanket AMCs covering multiple machines under one contract ID, Stage 3B `SCR` / ETL must allocate contract lines per `unit_id`.
   - If `MC-02`/`MC-03` reveals genuine zero-cost child assignments alongside stale non-zero ticket headers, `v_ticket_cost_summary` precedence should switch from `SUM(...) > 0` to `assignment_count > 0` / `parts_line_count > 0` (already flagged in `Cost_Consistency_and_Aggregation_Rules.md`).
   - If `PM04` includes extended warranties exceeding `120` months, widen `chk_warranty_months`.
   - `REM-TECH-01` SQL script creating `ape_ddl_owner`, `ape_etl_writer`, and `ape_bi_reader` must be applied prior to multi-user Stage 3B/4 deployment.

---

## 5. Open Questions Requiring Management Confirmation (`MC-01`–`MC-06` Preserved Pending)

All six confirmations remain **`PENDING MANAGEMENT RESPONSE`**:
1. **`MC-01`:** Legal entity inclusion/exclusion boundaries (Adyukta Foods, Mackea Protech, Horus International, APT/MAH segregation).
2. **`MC-02`:** APE AMC programme existence/tiers/cancellations/grace periods + service/repeat/parts logging + PLC log availability.
3. **`MC-03`:** Exact ERP, accounting, and service systems across APE and sibling entities.
4. **`MC-04`:** Formal Pilot #1 approval for APE Service Operations & KPI priorities.
5. **`MC-05`:** Named internal Management Sponsor.
6. **`MC-06`:** Named Data Owner(s), approved offline `CUST_*`/`ENG_*` anonymisation, internal key custody, and approved secure transfer channel (`PM01`, `PM06`, `PM05`, documentary `PM04`).

---

## 6. Cross-Check Consistency & Batch 1 Gate Status

- **Internal Consistency Verified (`01` / `02` / `03` / `16`):** Every entity (`CR-01`–`CR-07`), table/column/view/trigger count (`14/130/2/4`), governance rule (`CP-01`–`CP-04`, `ANON-01`–`05`), `MC-01`–`MC-06` status (`PENDING`), Stage 3B status (`BLOCKED`), and simulated persona/requirement tag (`SIM-P01`–`06`, `SIM-INT-01`–`06`, `REQ-SIM-01`–`24`) matches across all four Batch 1 deliverables and against the `E2` baseline without modifying any existing file.
- **Next Gate:** **STOP after Batch 1** — await user review and approval of Deliverables `01`, `02`, `03`, and `16` before starting Batch 2.
