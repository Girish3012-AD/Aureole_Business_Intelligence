# 03 — Aureole Process Equipment (APE): Simulated Stakeholder Consultation Records

- **Document ID:** `03` (Batch 1 Requirements Baseline)
- **Status:** **`SIMULATED CONSULTATION RECORDS (E4) — NO ACTUAL INTERVIEWS OR MANAGEMENT APPROVALS OCCURRED`**
- **Scope:** Track 1 Authoritative APE Pilot Initiative (`ape_service` v2.0 baseline; linked to [02_Simulated_Stakeholder_Personas.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/02_Simulated_Stakeholder_Personas.md) and [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql))
- **Date:** `2026-12-02`

> [!CAUTION]
> **Mandatory Epistemic Notice (`E4` vs `E5`):** Every dialogue summary, requirement, and scenario below is a **hypothetical simulation (`E4`)** designed solely to pressure-test Track 1 business requirements against the validated `ape_service` schema prior to actual management walkthroughs. **Zero actual company consultations have taken place, zero ERP software systems are confirmed (`E5`), and `MC-01`–`MC-06` remain `PENDING MANAGEMENT RESPONSE`.**

---

## Consultation Session Index (`E4` Simulated Sessions Only)

| Session ID | Hypothetical Participant Persona(s) | Focus Area & Triggered Confirmations | Requirements Elicited (`E4`) | Validation Status |
|---|---|---|---|---|
| **`SIM-INT-01`** | `SIM-P01` (Exec Sponsor Persona) | Group Boundaries, Pilot #1 Mandate & Confidentiality (`MC-01`, `MC-04`, `MC-05`) | `REQ-SIM-01`–`REQ-SIM-04` | `PENDING MANAGEMENT CONFIRMATION` |
| **`SIM-INT-02`** | `SIM-P02` (Ops/Service Head Persona) | Fleet Reliability KPIs, Repeat Visits & Fault Taxonomy (`MC-02`, `PM06`) | `REQ-SIM-05`–`REQ-SIM-08` | `PENDING MANAGEMENT & STAGE 3B CONFIRMATION` |
| **`SIM-INT-03`** | `SIM-P03` (Finance/AMC Lead Persona) | Cost Precedence, Variance Audits & AMC Renewals (`MC-02`, `MC-03`, `PM05`) | `REQ-SIM-09`–`REQ-SIM-12` | `PENDING MANAGEMENT & STAGE 3B CONFIRMATION` |
| **`SIM-INT-04`** | `SIM-P04` (Service Coordinator Persona) | Data Messiness, Orphan Serials & Visit Grain (`PM06`, `PM11`, `PM12`) | `REQ-SIM-13`–`REQ-SIM-16` | `PENDING STAGE 3B SAMPLE PROFILING` |
| **`SIM-INT-05`** | `SIM-P05` (Sales Ops / Policy Persona) | Missing Install Dates & Warranty Document Rules (`PM01`, `PM04`) | `REQ-SIM-17`–`REQ-SIM-20` | `PENDING PM04 DOCUMENTARY INSPECTION` |
| **`SIM-INT-06`** | `SIM-P06` (IT / Governance Persona) | Pseudonymisation Custody, Audit Trace & DB Roles (`MC-06`, `CP-01`–`04`) | `REQ-SIM-21`–`REQ-SIM-24` | `PENDING MC-06 SIGN-OFF & REM-TECH-01` |

---

## `SIM-INT-01` — Simulated Executive Scope & Governance Consultation (`E4`)
- **Simulated Participant:** `SIM-P01` (Hypothetical Group Executive Approver / Sponsor Persona) — **NOT an actual interview**
- **`E4` Simulated Consultation Notes:**
  - `SIM-P01` emphasises starting strictly with **APE Service Operations (`CR-01`)** as a low-disruption pilot before considering sister units (`APT`, `MAH`, `Auraazion`).
  - `SIM-P01` requests strict exclusion of `Adyukta Foods` (`CR-05` proprietor discrepancy) and unlisted entities (`CR-07`: `Mackea Protech`, `Horus International`) unless legal/company secretarial confirmation clears ownership boundaries (`MC-01`).
  - `SIM-P01` highlights zero tolerance for exposing pharmaceutical client names (`EV-008` confidentiality) in shared BI repositories.
- **Simulated Requirements Elicited (`E4`):**
  - `REQ-SIM-01` [`E4` | `PENDING MC-01/04`]: Segregate pilot data cleanly inside `ape_service` (`CP-04`), blocking sibling/unconfirmed entities.
  - `REQ-SIM-02` [`E4` | `PENDING MC-04`]: Focus initial Pilot #1 dashboards on Service Operations & Warranty/AMC cost control rather than full plant ERP consolidation.
  - `REQ-SIM-03` [`E4` | `PENDING MC-05`]: Require named executive Sponsor sign-off on KPI definitions and any Schema Change Request (`SCR`) during Stage 3B.
  - `REQ-SIM-04` [`E4` | `PENDING MC-06`]: Mandate offline pseudonymisation of all client identifiers prior to analytical workspace landing (`CP-02`).
- **Open `E5` Questions Requiring Real Confirmation:** Formal confirmation of `MC-01`, `MC-04`, and `MC-05`.

---

## `SIM-INT-02` — Simulated Service Operations & Reliability KPI Consultation (`E4`)
- **Simulated Participant:** `SIM-P02` (Hypothetical APE Operations & Service Head Persona) — **NOT an actual interview**
- **`E4` Simulated Consultation Notes:**
  - `SIM-P02` hypothetically wants to track **Mean Time to Resolution (`MTTR`)**, **First-Time Fix Rate (`FTFR`)**, **Repeat Visit Rate**, and **failure patterns by equipment family** (`Autoclave`, `PSG`, `ETO`, `Distillation`).
  - `SIM-P02` cautions against locking fault categories rigidly in database constraints because real field notes vary widely across older vs. newer equipment (`PLC` vs. `Microprocessor`).
  - `SIM-P02` notes that pharma clients' internal PLC cycle logs (`21 CFR Part 11`) are unlikely to be exported easily right away, confirming Stage 6 ML should wait (`OPP-01`).
- **Simulated Requirements Elicited (`E4`):**
  - `REQ-SIM-05` [`E4` | `PENDING MC-02`]: Capture `reported_at`, optional `first_response_at`, and `resolved_at` with chronological checks (`resolved_at >= reported_at`) to compute response & resolution SLA durations.
  - `REQ-SIM-06` [`E4` | `PENDING MC-02` (`BA-04`)]: Map raw fault descriptions dynamically through extensible `ref_failure_modes` and `ref_ticket_types` (`'UNCLASSIFIED'` fallback) without DDL failures.
  - `REQ-SIM-07` [`E4` | `PENDING MC-02` (`BA-05`)]: Support both explicit `parent_ticket_id` links and derived repeat-visit/FTFR flags once APE's real repeat-visit window (e.g., `N` days on same `unit_id`) is confirmed.
  - `REQ-SIM-08` [`E4` | `PENDING MC-02`/`GAP-009`]: Defer `plc_cycle_logs` (`PM14`) to Stage 6 while establishing clean service-ticket KPIs first.
- **Open `E5` Questions Requiring Real Confirmation:** `MC-02` (how service calls, repeat visits, FTFR, and downtime are actually tracked internally).

---

## `SIM-INT-03` — Simulated Finance, Costing & AMC Lifecycle Consultation (`E4`)
- **Simulated Participant:** `SIM-P03` (Hypothetical Finance, Accounts & AMC Contracts Lead Persona) — **NOT an actual interview**
- **`E4` Simulated Consultation Notes:**
  - `SIM-P03` highlights a common SME operational risk: historical service logs may record summary travel/parts totals on ticket headers, while later detailed expense sheets (`PM11` TA/DA, `PM12` parts issues) also record line items — dashboards must **never double-count** the same expense (`BA-07`).
  - `SIM-P03` also explains that if APE runs formal AMC agreements, a single machine could have sequential expired, current active, upcoming renewal, or cancelled rows — Power BI equipment reports must show **exactly 1 authoritative status per unit** without duplicating equipment fleet counts, while flagging overlapping active contracts (`VR-AMC-04`).
- **Simulated Requirements Elicited (`E4`):**
  - `REQ-SIM-09` [`E4` | `PENDING MC-02/03` (`BA-07`)]: Route all BI financial queries exclusively through `ape_service.v_ticket_cost_summary` (child precedence when `> 0`, header fallback otherwise, exposing `travel_cost_variance_inr` & `parts_cost_variance_inr`).
  - `REQ-SIM-10` [`E4` | `PENDING Stage 3B`]: Enforce automatic `quantity * unit_cost_inr` computation (`line_cost_inr` `GENERATED STORED NOT NULL`) and non-negative cost validation (`>= 0`).
  - `REQ-SIM-11` [`E4` | `PENDING MC-02` (`BA-06`)]: Expose strict 1:1 per-unit AMC status (`Active > Upcoming > Expired > Unavailable`) via `v_equipment_amc_status` including `days_until_expiry` and `has_overlapping_active_contracts`.
  - `REQ-SIM-12` [`E4` | `PENDING MC-02/03`]: Clarify GST-exclusive vs. inclusive fee rules and zero-cost child visit semantics before Stage 4 production ETL.
- **Open `E5` Questions Requiring Real Confirmation:** `MC-02` (whether formal AMC contracts and cancellation grace periods exist) and `MC-03` (exact accounting/ERP source software & cost entry workflow).

---

## `SIM-INT-04` — Simulated Service Coordinator & Data Quality Consultation (`E4`)
- **Simulated Participant:** `SIM-P04` (Hypothetical Field Service Coordinator Persona) — **NOT an actual interview**
- **`E4` Simulated Consultation Notes:**
  - `SIM-P04` anticipates real extract imperfections (`PM06` -> `PM01`): older tickets may carry handwritten or unstandardised unit serials (`orphan unit_id`), multiple engineer visits might appear as duplicate ticket rows in flat spreadsheets, and regional date strings (`DD/MM/YYYY`) or `₹` symbols are common.
  - `SIM-P04` notes engineers' personal names or mobile numbers occasionally appear in ticket remark columns, requiring scrubbing before analytics ingestion.
- **Simulated Requirements Elicited (`E4`):**
  - `REQ-SIM-13` [`E4` | `PENDING Stage 3B` (`GAP-004`/`010`)]: Never drop orphan `service_tickets`; route unlinked `unit_id` rows into `staging.dq_quarantine` with batch/row traceability for Service Coordinator remediation.
  - `REQ-SIM-14` [`E4` | `PENDING Stage 3B`]: Normalise multi-engineer visits per ticket cleanly under `(ticket_id, visit_number, engineer_id)` (`uq_ticket_visit_engineer`).
  - `REQ-SIM-15` [`E4` | `PENDING MC-03/06`]: Strip currency symbols/regional date inconsistencies in staging and enforce `^ENG_[A-Za-z0-9_-]+$` + free-text regex PII scrubbing (`ANON-04`).
  - `REQ-SIM-16` [`E4` | `PENDING Stage 3B`]: Keep Tier 2 `PM11`/`PM12` optional for Priority Gate 4 while preserving schema support (`service_assignments`, `spare_parts_*`) if separate exports exist.
- **Open `E5` Questions Requiring Real Confirmation:** Real export file format, `unit_id` match rate, and whether `PM11`/`PM12` exist separately (`MC-03`).

---

## `SIM-INT-05` — Simulated Sales Ops & Warranty Policy Consultation (`E4`)
- **Simulated Participant:** `SIM-P05` (Hypothetical Sales Operations & Quality/Policy Lead Persona) — **NOT an actual interview**
- **`E4` Simulated Consultation Notes:**
  - `SIM-P05` explains why historical dispatch logs (`PM01`) sometimes lack client `install_date` (e.g., OEM/dealer dispatches or uncommissioned deliveries) — rejecting such rows would understate APE's installed base denominator (`DEC-009`).
  - `SIM-P05` notes warranty rules (`PM04`) reside in standard offer/policy text rather than a tabular database (duration, dispatch-vs-install-vs-SAT trigger, consumable exclusions like gaskets/heaters, historical revisions).
- **Simulated Requirements Elicited (`E4`):**
  - `REQ-SIM-17` [`E4` | `PENDING Stage 3B` (`BA-03`)]: Allow nullable `equipment_master.install_date` in fleet counts while excluding `NULL` rows from install-age KPIs and flagging completeness in DQ reports (`VR-EQP-04`).
  - `REQ-SIM-18` [`E4` | `PENDING PM04`]: Extract `PM04` rules via documentary checklist covering duration, start/end triggers, `parts_covered`/`labour_covered`/`travel_covered`, `consumables_excluded`, model variants, and `effective_from`/`effective_to` versions (`warranty_reference`).
  - `REQ-SIM-19` [`E4` | `PENDING PM04` (`BA-08`)]: Verify whether any extended multi-year warranty exceeds `120` months (`chk_warranty_months` boundary).
  - `REQ-SIM-20` [`E4` | `PENDING Stage 3B`]: Reconcile `service_tickets.is_warranty_claim` flags against calculated warranty expiry to detect goodwill overrides vs. leakage.
- **Open `E5` Questions Requiring Real Confirmation:** Format and location of `PM04` warranty policy documents, exact start trigger rule (`dispatch` vs `install` vs `SAT`), and historical policy versions (`MC-02`, `PM04`).

---

## `SIM-INT-06` — Simulated IT Infrastructure, Security & Custody Consultation (`E4`)
- **Simulated Participant:** `SIM-P06` (Hypothetical IT / Systems & Governance Custody Lead Persona) — **NOT an actual interview**
- **`E4` Simulated Consultation Notes:**
  - `SIM-P06` requires explicit written Data Owner release (`MC-06`), offline generation of `CUST_xxxx` / `ENG_xxx` keys kept solely on internal company storage, `SHA-256` checksum verification on immutable raw drops, and elimination of shared admin DB logins before Stage 3B/4 execution.
- **Simulated Requirements Elicited (`E4`):**
  - `REQ-SIM-21` [`E4` | `PENDING MC-06` (`CP-01`)]: Enforce signed `MC-06` export release and approved company transfer channel before touching any internal export.
  - `REQ-SIM-22` [`E4` | `PENDING MC-06` (`CP-02`)]: Enforce database regex constraints (`^CUST_`, `^ENG_`) and retain real-identity cross-walks strictly outside Git and analytical databases.
  - `REQ-SIM-23` [`E4` | `PENDING Stage 3B`]: Maintain full `batch_id` provenance, `SHA-256` verification, transaction `ROLLBACK` dry-runs, and idempotent upserts (`fn_set_updated_at()`).
  - `REQ-SIM-24` [`E4` | `PENDING MC-06 & REM-TECH-01`]: Provision dedicated PostgreSQL least-privilege roles (`ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader`) with zero `PUBLIC` grants prior to shared/production use.
- **Open `E5` Questions Requiring Real Confirmation:** Designated Data Owner(s) (`MC-06`), actual IT systems/export methods (`MC-03`), and approved internal transfer channel.
