# AUREOLEBI — `BA-001` TO `BA-006` MANAGEMENT APPROVAL EXECUTION PACKAGE

- **Package ID:** `BA-EXEC-PKG-20261207-V1.0`
- **Target Organization:** Aureole Process Equipment Pvt. Ltd. (`CR-01` / `APE`) & Aureole Group Executive Leadership
- **Engineering Readiness Status:** **`24 / 24` Engineering Tasks `VERIFIED` (`599 / 599` Automated Test Assertions `PASS`; `11 / 11` Protected Baseline SHA-256 Locks `INTACT`)**
- **Business Approval Status (`BA-001` – `BA-006` / `MC-01` – `MC-06`):** **`BLOCKED` (`0 / 6` Confirmations Approved — `PENDING MANAGEMENT RESPONSE`)**
- **Governance & Epistemic Rule:** Zero management responses, employee names, software names, approval dates, or release references have been invented. No blocked task is marked complete.

---

## DELIVERABLE 1: EXECUTIVE MANAGEMENT PRESENTATION (`AUREOLEBI IMPLEMENTATION & DECISION BRIEFING`)

### Slide 1 — Executive Summary: Where AureoleBI Stands Today
- **Objective:** Establish a reliable, audit-grade Service Operations, Installed Fleet, Warranty & AMC Business Intelligence foundation for **Aureole Process Equipment Pvt. Ltd. (`APE`)**.
- **What Is 100% Complete & Verified (`Workstream A — Engineering`):**
  1. **PostgreSQL 16.14 Database Architecture (`ape_service` v2.0):** `14` base tables, `130` columns, `16` foreign keys, `2` core analytical views (`v_equipment_amc_status`, `v_ticket_cost_summary`), `4` curated non-PII BI views (`04_Curated_BI_Reporting_Views.sql`), `4` triggers, and `4` least-privilege RBAC roles (`ape_schema_owner`, `ape_etl_loader`, `ape_bi_reader`, `ape_auditor_readonly`).
  2. **Cryptographic Pre-Ingestion Gatekeeper (`gatekeeper_cli.py`):** Automated SHA-256 receipt verification, signed `MC-06` release-registry check (`--mode STAGE3B_AUTHORIZED`), and 5-layer PII & entity-isolation scanner (`ANON-01`–`ANON-05`).
  3. **Production Stage 3B/4 ETL & Ops Tooling:** Canonical ID normalizer (`CF-08` case-insensitive collision detection, `CF-01`..`03` width ceilings, `CF-05` configurable engineer routing), mode-`0444` immutable raw archiver, data quality profiler, topological loader with strict `Delta == 0` mass-balance reconciliation, cryptographic backup/restore, and batch rollback scripts.
  4. **Pre-Validation KPI SQL Contracts & Power BI Specification:** `9` KPI specifications (`REQ-KPI-01`–`09`), production `ape_bi_reader` SQL contracts (`05_Production_Approved_KPI_Contracts.sql`), and a 4-page Power BI semantic model specification.
- **What Remains Blocked (`Workstream B — Business Validation`):**
  - **`0 / 6` Management Confirmations (`MC-01`–`MC-06` / `BA-001`–`BA-006`) signed.**
  - **`0` real APE source files extracted or received.**
  - **`0 / 9` KPIs approved by business owners.**

### Slide 2 — Dual-Track & Confidentiality Guarantees (`CP-01`–`CP-04`, `DEC-016`)
- **Zero Unauthorised Data Access (`CP-01`):** Not a single internal APE file has been accessed. The Gatekeeper physically rejects (`EXIT=3`) any file lacking an active `APPROVED` token in `mc06_release_registry.json`.
- **Offline Anonymisation Before Export (`CP-02`):** Customer legal names and engineer names never leave APE; they are replaced offline with deterministic surrogates (`CUST_0001..`, `ENG_001..`) while the real-identity cross-walk remains inside APE custody.
- **Minimum Pilot Scope (`CP-03`):** Only four datasets are requested for Stage 3B profiling (`20–50` sample rows for `PM01`, `PM05`, `PM06` + redacted documentary warranty policy `PM04`). Manufacturing (`M01`–`M18`), Inventory (`I01`–`I14`), and Spare Parts (`PM12`) are excluded absent a separate Scope Change Request (`SCR`).
- **Strict Entity & Sandbox Isolation (`CP-04`, `DEC-016`):** Only `APE` records are permitted. Track 2 (`aureole_synth`) is an isolated synthetic engineering sandbox and is never mixed with Track 1 (`ape_service`).

### Slide 3 — The Six Decisions Required from Leadership Today (`BA-001` – `BA-006`)
1. **`BA-001` (`MC-01`):** Confirm Group legal-entity boundaries (`APE` included; `APT`, `MAH`, `Auraazion`, `Adyukta Foods`, `Mackea Protech`, `Horus International` excluded from Pilot #1).
2. **`BA-002` (`MC-02`):** Confirm APE service & AMC business rules (AMC tiers/cancellations, warranty start trigger, repeat-visit window, cost precedence, inline `engineer_id` handling, and lookup taxonomies).
3. **`BA-003` (`MC-03`):** Identify the actual source software/registers (`T01`–`T07`) holding `PM01`, `PM04`, `PM05`, and `PM06`.
4. **`BA-004` (`MC-04`):** Approve APE Service Operations as Pilot #1 and define the 4 mandatory `MTBF` (`REQ-KPI-03`) calculation criteria (`OQ-07`..`OQ-10`).
5. **`BA-005` (`MC-05`):** Appoint the named internal Management Sponsor.
6. **`BA-006` (`MC-06`):** Appoint the named Data Owner(s), confirm the offline `CUST_*`/`ENG_*` key custodian and encrypted transfer channel, and issue the initial `mc06_release_ref` token.

---

## DELIVERABLE 2: SIX INDIVIDUAL MANAGEMENT DECISION SHEETS (`MC-01` THROUGH `MC-06`)

### Decision Sheet 1: `MC-01` (`Task BA-001`) — Group Legal-Entity Ownership & Pilot Isolation Boundaries
- **Decision Status:** **`BLOCKED` (`PENDING MANAGEMENT RESPONSE`)**
- **Exact Question:**
  > *"Confirm formally in writing: (a) whether **Adyukta Foods** is part of the Aureole Group or an unrelated third-party proprietorship; (b) the corporate relationship of **Mackea Protech** and **Horus International**; and (c) that Pilot #1 (`ape_service`) must strictly include **Aureole Process Equipment Pvt. Ltd. (`APE` / `CR-01`)** records while excluding `Aureole Pharma Tech (APT)`, `Mack Auraa Healthcare (MAH)`, and `Auraazion` until Stage 9."*
- **Why This Decision Is Required:** Public MCA/web evidence links Adyukta Foods to an external proprietor/address (Vishal Surve, Ulhasnagar), while Mackea Protech and Horus International are absent from `aureolegroup.com`. Mixing non-APE entities into `ape_service` violates `CP-04` and corrupts installed-fleet, warranty, and AMC baselines.
- **Responsible APE Role:** Group Managing Director / Company Secretary *(Individual Name: `PENDING`)*.
- **Proposed Decision Options:**
  - **`Option MC01-A (Recommended Baseline):`** Confirm `APE` (`CR-01`) as the sole included entity for Pilot #1; classify `APT` and `MAH` as sibling group entities deferred to Stage 9; classify `Adyukta Foods`, `Mackea Protech`, and `Horus International` as excluded/non-pilot entities blocked by Gatekeeper rule `ANON-05`.
  - **`Option MC01-B (Custom Group Schedule):`** Provide an amended legal-entity schedule specifying exact inclusion/exclusion rules per entity (requires `SCR` if non-APE entities are requested in Pilot #1).
- **Required Written Evidence:** Signed corporate entity schedule or counter-signed Decision Sheet 1.
- **Downstream Dependencies:** Unblocks `BA-004` (`MC-04`), `BA-006` (`MC-06`), Gatekeeper `ANON-05` entity-isolation validation, and `REQ-KPI-01` fleet denominator scope.
- **Acceptance Criteria for Closing `BA-001`:** Written entity schedule received, signed by MD/Company Secretary, dated, and logged with a unique document reference ID in `Batch4_MC_Confirmation_Register.md`.

---

### Decision Sheet 2: `MC-02` (`Task BA-002`) — APE AMC Programme, Service-Call Logging Rules & Cost Precedence
- **Decision Status:** **`BLOCKED` (`PENDING MANAGEMENT RESPONSE`)**
- **Exact Question:**
  > *"Confirm APE's operational service rules across six sub-items: (2a) Does APE operate a formal Annual Maintenance Contract (`AMC`) programme, what contract tiers exist, and what status tokens denote cancelled/terminated agreements (`ISS-3A-06`)? (2b) What event triggers contractual warranty start (`dispatch_date` vs. `install_date` vs. `sat_date` vs. 12-mo install / 18-mo dispatch earlier rule — `BA-03`)? (2c) How are repeat visits defined (`parent_ticket_id` link vs. fixed N-day window on same `unit_id` + `failure_mode` — `BA-05`) and what SLA clock applies (`24x7` elapsed hours vs. business hours — `OQ-15`)? (2d) Are summary `travel_cost_inr`, `labour_cost_inr`, and `parts_cost_inr` recorded on the `PM06` ticket header (`BA-07`)? (2e) How should inline `PM06.engineer_id` be routed (`CF-05`)? (2f) Are the proposed reference seeds (`ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`) approved?"*
- **Why This Decision Is Required:** Stage 3B normalization (`normalizer.py`), view calculations (`v_equipment_amc_status`, `v_ticket_cost_summary`), and 8 of the 9 KPI definitions (`REQ-KPI-01`, `02`, `04`, `05`, `06`, `07`, `08`) depend directly on these operational rules.
- **Responsible APE Role:** APE Operations Head / Service Head *(Individual Name: `PENDING`)*.
- **Proposed Decision Options (Per Sub-Decision):**
  - **`2a (AMC Cancellation Tokens - ISS-3A-06):`**
    - *Option 2a-1:* Formal AMCs exist; exclude `'Cancelled'`, `'Terminated'`, and `'Void'` from active coverage in `v_equipment_amc_status`.
    - *Option 2a-2:* No formal AMC register exists at APE (mark `PM05` and `REQ-KPI-08` as `N/A — Confirmed Non-Existent`).
  - **`2b (Warranty Start Trigger - BA-03):`**
    - *Option 2b-1:* `install_date` (with fallback to `dispatch_date + 18 months` when `install_date IS NULL`).
    - *Option 2b-2:* Strictly `dispatch_date` or strictly `sat_date`.
  - **`2c (Repeat Visit & SLA Clock - BA-05 / OQ-15):`**
    - *Option 2c-1:* Explicit `parent_ticket_id` link or same `(unit_id, failure_mode)` within `30` calendar days; `MTTR` measured in `24x7` elapsed hours (`Q-KPI-02-PROD` baseline).
    - *Option 2c-2:* Custom N-day window (`7` or `14` days) and business-hour SLA calendar (requires working-hours calendar table via `SCR`).
  - **`2d (Ticket Cost Precedence - BA-07 / ISS-3A-04):`**
    - *Option 2d-1:* Header costs (`travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr`) are recorded in `PM06` and reconciled via `v_ticket_cost_summary` (`COALESCE(NULLIF(child_cost, 0), header_cost)`).
    - *Option 2d-2:* Costs are tracked only in separate accounting/spare-part logs (requires `PM11`/`PM12` `SCR`).
  - **`2e (Inline PM06.engineer_id Routing - CF-05):`**
    - *Option `OPT_C3_EXCLUDE` (Default):* Exclude inline `engineer_id` from `service_tickets` load while preserving raw archive provenance.
    - *Option `OPT_C1_ASSIGNMENT_SYNTHESIS`:* Automatically synthesize a `visit_number = 1` record in `ape_service.service_assignments` and populate `engineer_reference`.
    - *Option `OPT_C2_DIRECT_COLUMN`:* Approve an `SCR` adding `engineer_id VARCHAR(20)` directly to `ape_service.service_tickets`.
  - **`2f (Reference Lookup Taxonomies):`**
    - *Option 2f-1:* Approve `PROPOSED` lookup seeds (`ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`) with `'UNCLASSIFIED'` fallback for unmapped values.
    - *Option 2f-2:* Supply custom APE lookup code lists prior to Stage 3B load.
- **Required Written Evidence:** Counter-signed Decision Sheet 2 with selected options (`2a`–`2f`) checked and signed by APE Operations / Service Head.
- **Downstream Dependencies:** Unblocks `BA-006`, `BA-007`, `BA-008`, `BA-010` (KPI business approval), and `normalizer.py` `--cf05-policy` configuration.
- **Acceptance Criteria for Closing `BA-002`:** Every sub-question (`2a`–`2f`) has an explicit written selection signed and dated by the APE Operations / Service Head.

---

### Decision Sheet 3: `MC-03` (`Task BA-003`) — Accounting, ERP & Operational Software Systems Inventory (`T01`–`T07`)
- **Decision Status:** **`BLOCKED` (`PENDING MANAGEMENT RESPONSE`)**
- **Exact Question:**
  > *"Identify the exact software application, database, or spreadsheet register currently used by APE for each of the four approved Pilot #1 datasets (`PM01` Equipment Master, `PM04` Warranty Policy, `PM05` AMC Register, `PM06` Service Tickets), including supported export format (`CSV` / `.xlsx` / `PDF` / `TXT`), native date/timestamp format (`DD/MM/YYYY` vs. `YYYY-MM-DD`, date-only vs. datetime), and whether INR amounts (`annual_fee_inr`, `travel/labour/parts_cost_inr`) are GST-exclusive or GST-inclusive."*
- **Why This Decision Is Required:** Replaces `UNKNOWN – MC-03 PENDING` across `06_Enterprise_Data_Source_Inventory.xlsx` and `TEMPLATE_Source_to_Target_Mapping.xlsx`, and configures date parsing and currency tax treatment for `REQ-KPI-04` and `REQ-KPI-08`.
- **Responsible APE Role:** Group Finance / Accounts Lead / IT Lead *(Individual Name: `PENDING`)*.
- **Proposed Decision Options (Source System Classification per Dataset):**
  - **`Option MC03-Tally:`** TallyPrime / ERP ledger export (`CSV` / `.xlsx`).
  - **`Option MC03-Excel:`** Structured departmental Excel register (`.xlsx` / `CSV`).
  - **`Option MC03-CRM:`** Dedicated Service CRM / Ticketing application export (`CSV` / `.xlsx`).
  - **`Option MC03-Doc:`** Word/PDF commercial policy manual or quotation T&C boilerplate exported to `.pdf` or `.txt` (`PM04` `CF-04` Opt F1).
- **Required Written Evidence:** Completed 4-row Source System Inventory table signed by Group Finance / IT Lead.
- **Downstream Dependencies:** Unblocks `BA-006`, `BA-007` (sample extraction), `BA-008` (source-to-target mapping finalisation), and `BA-010` (GST basis for financial KPIs).
- **Acceptance Criteria for Closing `BA-003`:** Source system name, export format, date/time convention, and GST basis recorded and signed for all four datasets (`PM01`, `PM04`, `PM05`, `PM06`).

---

### Decision Sheet 4: `MC-04` (`Task BA-004`) — APE Pilot #1 Charter & 4 Mandatory `MTBF` Criteria (`OQ-07`..`OQ-10`)
- **Decision Status:** **`BLOCKED` (`PENDING MANAGEMENT RESPONSE`)**
- **Exact Question:**
  > *"Formally approve **Aureole Process Equipment Pvt. Ltd. (`APE`) — Service Operations, Warranty & AMC Analytics** (`PM01`, `PM04`, `PM05`, `PM06` only) as **Pilot #1**, confirm that Manufacturing (`M01`–`M18`), Inventory (`I01`–`I14`), and Spare Parts (`PM12`) remain excluded absent a separate `SCR`, and select the approved business definition for all four mandatory `REQ-KPI-03` (`MTBF`) criteria (`OQ-07` through `OQ-10`)."*
- **Why This Decision Is Required:** Provides executive mandate to collect APE operational samples and resolves the hard block on `REQ-KPI-03` (`MTBF`), which per `DEC-023`/`DEC-024` has **zero executable SQL** until all 4 criteria are defined in writing.
- **Responsible APE Role:** Group Managing Director / APE Leadership *(Individual Name: `PENDING`)*.
- **Proposed Decision Options:**
  - **`4a (Pilot #1 Scope Mandate):`**
    - *Option 4a-1 (Recommended):* Approve APE Service Operations (`PM01`, `PM04`, `PM05`, `PM06`) as Pilot #1; keep `PM11`, `PM12`, `M01`–`M18`, and `I01`–`I14` excluded unless a formal `SCR` is raised.
  - **`4b (OQ-07 — MTBF Exposure Clock Basis):`**
    - *Option OQ07-A (Calendar Elapsed Days/Hours):* Compute operating exposure from calendar days between start anchor and observation cutoff (minus logged breakdown `downtime_hours`), because `PM14` PLC telemetry is deferred (`DEC-006`).
    - *Option OQ07-B (Defer MTBF Until PM14 PLC Run-Hours Exist):* Keep `REQ-KPI-03` formally deferred until PLC cycle logs (`PM14`) are available.
  - **`4c (OQ-08 — Qualifying Failure Event Filter):`**
    - *Option OQ08-A:* All tickets with `ticket_type = 'Breakdown'` (excluding `Preventive Maintenance`, `Installation / Commissioning`, and `Calibration`).
    - *Option OQ08-B:* Only `Breakdown` tickets where `severity IN ('Critical', 'High')` and `failure_mode` is not external utility/operator error.
  - **`4d (OQ-09 — Exposure Start Anchor Date):`**
    - *Option OQ09-A:* `COALESCE(install_date, sat_date, dispatch_date)` (or exclude units where `install_date IS NULL` per `BA-03`).
    - *Option OQ09-B:* Strictly `install_date` (`NULL install_date` units excluded from MTBF denominator).
  - **`4e (OQ-10 — Right-Censoring Rule for 0 or 1 Breakdown):`**
    - *Option OQ10-A (Fleet-Pooled Total Exposure / Total Failures):* Compute `SUM(unit_exposure_hours) / NULLIF(COUNT(qualifying_failures), 0)` across product family cohorts so 0-failure units contribute exposure time without division-by-zero.
    - *Option OQ10-B (Closed Inter-Failure Intervals Only):* Compute mean hours strictly between consecutive failures (`>= 2` breakdowns per unit required).
- **Required Written Evidence:** Signed Pilot #1 Charter (`Project_Charter.md`) and counter-signed Decision Sheet 4 with rulings on `4a` and `OQ-07`..`OQ-10`.
- **Downstream Dependencies:** Unblocks `BA-006`, `BA-007`, `BA-010`, and authorizes coding of `Q-KPI-03-PROD` (or formal deferral of `REQ-KPI-03`).
- **Acceptance Criteria for Closing `BA-004`:** Written Pilot #1 charter approval + explicit written selection on all four `MTBF` criteria signed by Group MD / APE Leadership.

---

### Decision Sheet 5: `MC-05` (`Task BA-005`) — Appointment of Named Internal Management Sponsor
- **Decision Status:** **`BLOCKED` (`PENDING MANAGEMENT RESPONSE`)**
- **Exact Question:**
  > *"Identify and appoint the accountable internal **Management Sponsor** (full name, executive title, and escalation channel) authorised to oversee the AureoleBI pilot, resolve cross-departmental blockers, approve Schema Change Requests (`SCR`), and sign off Stage 5/7 business acceptance."*
- **Why This Decision Is Required:** Stage 3B readiness (`Stage_3B_Readiness_Checklist.md`) and schema governance (`TEMPLATE_Schema_Change_Request.md`) require a single named executive authority.
- **Responsible APE Role:** Group Managing Director *(Individual Name: `PENDING`)*.
- **Proposed Decision Options:**
  - **`Option MC05-A:`** Group Managing Director serves directly as Internal Management Sponsor.
  - **`Option MC05-B:`** Group Managing Director delegates Management Sponsor authority to a named Executive Director / APE Operations Head.
- **Required Written Evidence:** Written sponsor appointment recording Full Name, Title/Role, Email/Internal Contact, and Effective Date.
- **Downstream Dependencies:** Unblocks `BA-006`, `BA-008` (`Stage 3B` sign-off), `BA-011` (Power BI UAT sign-off), and `BA-013` (Go-Live authorization).
- **Acceptance Criteria for Closing `BA-005`:** Named individual and title formally logged in `Batch4_MC_Confirmation_Register.md` and `Project_Charter.md`.

---

### Decision Sheet 6: `MC-06` (`Task BA-006`) — Authorised Data Owner Designation & Anonymised Extract Release Authority
- **Decision Status:** **`BLOCKED` (`PENDING MANAGEMENT RESPONSE`)**
- **Exact Question:**
  > *"Confirm and sign `Template F` (`Data_Governance_and_Anonymisation_Checklist.md`): (1) name the authorised Data Owner(s) for `PM01`, `PM04`, `PM05`, and `PM06`; (2) name the internal custodian who will maintain the offline `Customer Name <-> CUST_0001..` and `Engineer Name <-> ENG_001..` lookup files exclusively inside APE; (3) designate the approved internal encrypted transfer channel; and (4) issue the official `mc06_release_ref` token authorizing the initial 20–50 row pre-anonymised Stage 3B extracts."*
- **Why This Decision Is Required:** Controls `CP-01` and `CP-02` prohibit extracting or ingesting any file without written Data Owner authorization. Technically, `gatekeeper_cli.py --mode STAGE3B_AUTHORIZED` and PostgreSQL `staging.ingestion_batch_log.mc06_release_ref` (`NOT NULL`) enforce this gate cryptographically.
- **Responsible APE Role:** Group Managing Director / Legal / APE Operations Head *(Individual Name: `PENDING`)*.
- **Proposed Decision Options:**
  - **`Option MC06-A (Single Consolidated Data Owner):`** Appoint one senior APE Operations/Service Head as Data Owner and key custodian across all four Pilot #1 datasets (`PM01`, `PM04`, `PM05`, `PM06`).
  - **`Option MC06-B (Dataset-Specific Custodial Owners):`** Appoint separate named Data Owners per dataset (`PM01` Installed Base Owner, `PM04` Commercial Policy Owner, `PM05` AMC/Accounts Owner, `PM06` Field Service Owner) sharing a single master `CUST_0001..` cross-walk custodian.
- **Required Written Evidence:** Counter-signed `Template F` (`Data_Governance_and_Anonymisation_Checklist.md`) + signed `mc06_release_registry.json` containing the approved `mc06_release_ref` ID (e.g., `MC06-APE-STAGE3B-YYYYMMDD-001`).
- **Downstream Dependencies:** Unblocks `BA-007` (real sample intake) and enables `gatekeeper_cli.py --mode STAGE3B_AUTHORIZED` to return `EXIT=0` on clean files.
- **Acceptance Criteria for Closing `BA-006`:** Counter-signed `Template F` archived + `mc06_release_registry.json` populated with `status: "APPROVED"`, `approver_name`, `approved_at`, and `datasets_authorized: ["PM01", "PM04", "PM05", "PM06"]`.

---

## DELIVERABLE 3: APE DATA-OWNER RESPONSIBILITY MATRIX

| Role ID | Functional Role (Proposed — Name Pending `MC-05`/`MC-06`) | Assigned Datasets / Scope | Mandatory Pre-Export & Governance Responsibilities | Key Custody & Security Boundary | Sign-Off Artifact Required | Current Status |
|---|---|---|---|---|---|---|
| **`OWN-01`** | **Internal Management Sponsor** *(Executive Sponsor)* | Track 1 Pilot #1 Governance (`CR-01` / `APE`) | Approve Pilot #1 charter (`MC-04`), enforce entity isolation (`MC-01`), approve `SCR`s, and sign off KPI definitions & UAT (`Stage 5/7`). | Approves governance exceptions; no raw PII access required in BI layer. | Signed Decision Sheets `MC-01`, `MC-04`, `MC-05` | **`PENDING CONFIRMATION`** |
| **`OWN-02`** | **Data Governance & Release Authority** | `MC-06` Release Registry & `CP-01`–`CP-04` Compliance | Issue written `mc06_release_ref` authorization token (`Template F`), approve encrypted transfer channel, and audit offline anonymisation compliance. | Custodial authority over `mc06_release_registry.json`. | Counter-signed `Template F` + `Data_Governance_and_Anonymisation_Checklist.md` | **`PENDING CONFIRMATION`** |
| **`OWN-03`** | **`PM01` Equipment Master Data Owner** *(Sales Ops / Installed Base Lead)* | `PM01` (`DS-APE-01` / `SRC-01`) — `ape_service.equipment_master`, `customer_reference` | Extract `20–50` representative APE units; generate deterministic `CUST_0001..` (`<=20` chars `CF-01`); strip customer names, addresses, PINs, phones, emails, GSTIN/PAN; compute SHA-256 receipt. | **Master Custodian** of offline `Customer Legal Name <-> CUST_0001..` cross-walk (shared internally with `OWN-05` for `PM05`; **never exported to BI team**). | Signed `PM01` `.manifest.json` export receipt citing `mc06_release_ref` | **`PENDING CONFIRMATION`** |
| **`OWN-04`** | **`PM04` Warranty Policy Data Owner** *(Sales Head / Commercial Lead)* | `PM04` (`DS-APE-03` / `SRC-04`) — `ape_service.warranty_reference` | Provide standard APE equipment warranty policy in `.pdf` or `.txt` (`CF-04` Opt F1); verify all 9 checklist attributes (`duration 0..120 mos`, start trigger `BA-03`, coverage flags, exclusions); redact any client quote PII. | Ensures zero customer-specific commercial pricing or unredacted contract names appear in `.pdf`/`.txt`. | Signed `PM04` `.manifest.json` + completed 9-item `PM04` Extraction Checklist | **`PENDING CONFIRMATION`** |
| **`OWN-05`** | **`PM05` AMC Contract Data Owner** *(Service Contracts / Accounts Lead)* | `PM05` (`DS-APE-03` / `SRC-05`) — `ape_service.amc_contracts` | Extract `20–50` representative AMC rows (Active, Upcoming, Expired, Cancelled); apply the **exact same `CUST_0001..` mapping** established by `OWN-03`; confirm GST-exclusive/inclusive fee basis (`VR-AMC-03`). | Uses `OWN-03`'s internal `CUST_0001..` cross-walk; strips bank/GSTIN/contact details before export. | Signed `PM05` `.manifest.json` export receipt citing `mc06_release_ref` | **`PENDING CONFIRMATION`** |
| **`OWN-06`** | **`PM06` Service Tickets Data Owner** *(Field Service Lead / Coordinator)* | `PM06` (`DS-APE-02` / `SRC-06`) — `ape_service.service_tickets` | Extract `20–50` representative service tickets linked to `PM01` units; replace engineer names/codes with `ENG_001..` (`<=20` chars); scrub phones, emails, PAN/GSTIN, and person/client names from `resolution_summary` (`ANON-04`). | **Master Custodian** of offline `Engineer Name/Payroll ID <-> ENG_001..` cross-walk (**never exported to BI team**). | Signed `PM06` `.manifest.json` export receipt citing `mc06_release_ref` | **`PENDING CONFIRMATION`** |
| **`OWN-07`** | **APE IT / Database & Transfer Administrator** | Source Exports (`MC-03`), Secure Transfer Channel & PostgreSQL `16.14` Host | Provision approved internal encrypted transfer folder (`SharePoint` / `SFTP`); configure production PostgreSQL `16.14` roles (`ape_schema_owner`, `ape_etl_loader`, `ape_bi_reader`, `ape_auditor_readonly`). | Manages DB credentials in secret manager / `.env` (git-ignored) and restricts network/TLS access. | Signed `MC-03` inventory + `BA-REP-06` Operations Acceptance sign-off | **`PENDING CONFIRMATION`** |

---

## DELIVERABLE 4: SOURCE-DATA AUTHORISATION REQUEST (`FORMAL TEMPLATE F & MC-06 RELEASE FORM`)

> **INSTRUCTION:** Print or circulate on official company letterhead / internal approval email once `MC-01`–`MC-05` are decided. No data file may be extracted until this form is counter-signed and its `mc06_release_ref` is entered into `mc06_release_registry.json`.

```text
================================================================================
AUREOLE PROCESS EQUIPMENT PVT. LTD. (APE) — STAGE 3B SOURCE-DATA AUTHORISATION
Governance Reference: MC-06 | Controls: CP-01, CP-02, CP-03, CP-04 | ANON-01..05
================================================================================

1. AUTHORISATION REFERENCE ID (mc06_release_ref):
   [ To be assigned by APE upon sign-off, e.g., MC06-APE-STAGE3B-202612XX-001 ]

2. PERMITTED ENTITY & DATASET SCOPE (CP-03 & CP-04):
   - Legal Entity Authorised: Aureole Process Equipment Pvt. Ltd. (APE / CR-01) ONLY.
   - Explicitly Excluded Entities: Aureole Pharma Tech (APT), Mack Auraa Healthcare
     (MAH), Auraazion, Adyukta Foods, Mackea Protech, Horus International.
   - Authorised Stage 3B Datasets:
     [ ] PM01 — Equipment Master / Installed Base (20–50 pre-anonymised rows, CSV/XLSX)
     [ ] PM04 — Standard Warranty Terms & Policy (Redacted documentary PDF/TXT)
     [ ] PM05 — AMC Contract Register (20–50 pre-anonymised rows, CSV/XLSX)
     [ ] PM06 — Service Tickets & Breakdown Log (20–50 pre-anonymised rows, CSV/XLSX)
   - Explicitly Excluded Datasets (Absent Separate Signed SCR):
     M01–M18 (Manufacturing), I01–I14 (Inventory), PM11 (Visit Log), PM12 (Spare Parts).

3. APPOINTED DATA OWNERS & OFFLINE CROSS-WALK CUSTODIANS:
   - Management Sponsor (MC-05):        ________________________________________
   - PM01 Data Owner & CUST_* Custodian:________________________________________
   - PM04 Documentary Policy Owner:     ________________________________________
   - PM05 AMC Register Data Owner:      ________________________________________
   - PM06 Service Log Owner & ENG_* Custodian: _________________________________

4. MANDATORY PRE-EXPORT ANONYMISATION ATTESTATION (CP-02 / ANON-01..05):
   By signing below, the Data Owners confirm that prior to placing any file in
   the transfer channel:
   [ ] Every customer name has been replaced offline with CUST_0001.. (<=20 chars)
       consistently across PM01 and PM05.
   [ ] Every engineer name/employee ID has been replaced offline with ENG_001..
       (<=20 chars).
   [ ] All street addresses, PIN codes, phone numbers, email addresses, PAN,
       GSTIN, Aadhaar, IFSC, bank details, and contact names have been removed
       from both structured columns and free-text remarks (resolution_summary).
   [ ] The real-identity cross-walk tables (Customer <-> CUST_*, Engineer <-> ENG_*)
       remain stored exclusively inside APE internal custody and will NOT be
       transmitted to the BI workspace or Git repository.

5. APPROVED ENCRYPTED TRANSFER CHANNEL:
   - Designated Internal Channel / Path: _______________________________________

6. SIGNATURES & DATE:
   - Authorised By (Name & Title):       _______________________________________
   - Signature:                          _______________________________________
   - Date Signed (YYYY-MM-DD):           _______________________________________
================================================================================
```

---

## DELIVERABLE 5: ANONYMISED SAMPLE-DATA COLLECTION INSTRUCTIONS (`PM01`, `PM04`, `PM05`, `PM06`)

### 5.1 Pre-Flight Rules Applicable to All Four Datasets
1. **Prerequisite Gate:** Confirm `Template F` (Deliverable 4) is signed and obtain the official `mc06_release_ref` code.
2. **Strict Filename Convention:** Name every exported file using its exact dataset prefix, batch date (`YYYYMMDD`), 3-digit sequence (`001`), and the first 8 lowercase hex characters of the file's SHA-256 digest:
   - `PM01_BATCH_YYYYMMDD_001_<sha256_first8>.csv` (or `.xlsx`)
   - `PM04_BATCH_YYYYMMDD_001_<sha256_first8>.pdf` (or `.txt`)
   - `PM05_BATCH_YYYYMMDD_001_<sha256_first8>.csv` (or `.xlsx`)
   - `PM06_BATCH_YYYYMMDD_001_<sha256_first8>.csv` (or `.xlsx`)
3. **Excel (`.xlsx`) Hygiene (`AUD-04`):** If exporting `.xlsx`, include **only one visible worksheet**, delete all hidden sheets, clear cell comments/notes, and clear workbook custom defined names.
4. **Companion `.manifest.json` Receipt:** For each file, generate a companion `<STEM>.manifest.json` recording:
   - `batch_id`, `dataset_id` (`PM01`/`PM04`/`PM05`/`PM06`), `file_name`, `sha256_hex` (`64` lowercase hex chars), `row_count` (data rows excluding header for CSV/XLSX; `null` for `PM04` PDF/TXT), `exported_at_utc`, `mc06_release_ref`, `source_system` (confirmed under `MC-03`), `anonymisation_attested: true`, and `ape_entity_only_attested: true`.

---

### 5.2 Step-by-Step Collection Instructions for `PM01` (Equipment Master — `20–50` Rows)
1. **Select Sample Rows:** Select `20–50` APE equipment units spanning major product families (`Autoclave`, `Pure Steam Generator / PSG`, `ETO Sterilizer`, `Distillation Plant`). Exclude any `APT`, `MAH`, or non-APE records (`ANON-05`).
2. **Apply Offline Customer Surrogates (`ANON-01`, `CF-01`):**
   - Create an internal-only Excel lookup table mapping each unique customer legal name to `CUST_0001`, `CUST_0002`, ... (`^CUST_[A-Za-z0-9_-]+$`, **maximum 20 characters**).
   - Replace the customer column with `customer_id` (`CUST_0001`, etc.) and **delete** the legal customer name, site street address, PIN code, contact person, phone, email, and GSTIN columns (`ANON-02`).
3. **Verify Exact Column Headers (`4` Mandatory + up to `13` Optional):**
   - **Mandatory:** `unit_id`, `model_type`, `product_family`, `customer_id`
   - **Optional:** `chamber_capacity_liters`, `control_type`, `client_segment`, `region` (`<=50` chars `CF-02`), `state_or_country` (`<=60` chars), `warranty_policy_id` (`<=20` chars `CF-03`), `manufacturing_year` (`1995..2035`), `dispatch_date`, `install_date` (leave blank/empty if unknown per `ISS-3A-02`), `sat_date`, `warranty_start_date`, `warranty_end_date`, `lifecycle_status`.
4. **Check Case-Insensitive Uniqueness (`CF-08`):** Ensure no two rows have the same `unit_id` when trimmed and uppercased (e.g., `eq-01` and `EQ-01`).

---

### 5.3 Step-by-Step Collection Instructions for `PM04` (Documentary Warranty Policy — `PDF` or `TXT`)
1. **Select Source Document:** Retrieve APE's current standard equipment warranty policy manual or standard sales quotation warranty T&C clauses.
2. **Convert `.docx` to `.pdf` or `.txt` (`CF-04` Opt F1):** Because the Gatekeeper accepts only `.pdf` or `.txt` for `PM04`, export any Word `.docx` document to text-selectable `.pdf` or UTF-8 `.txt`.
3. **Redact Customer/Commercial PII (`ANON-02`, `ANON-04`):** If using an actual past quotation/order as reference, remove all client names, addresses, quotation numbers, commercial prices, phone numbers, email addresses, GSTIN/PAN, and signatures.
4. **Verify Coverage of All 9 Checklist Items:** Confirm the document states (1) standard warranty months (`0..120`), (2) start-date trigger (`dispatch` vs `install` vs `SAT`), (3) end-date rule, (4) parts/labour/travel coverage flags, (5) consumable/utility exclusions, (6) model variations, (7) effective date history, (8) policy ID (`<=20` chars `CF-03`), and (9) goodwill override authority.

---

### 5.4 Step-by-Step Collection Instructions for `PM05` (AMC Contract Register — `20–50` Rows)
1. **Select Sample Rows:** Select `20–50` AMC contract records covering `Active`, `Upcoming`/`Pending`, `Expired`, `Renewed`, and `Cancelled` statuses, preferentially linked to the `unit_id` values included in the `PM01` sample.
2. **Reuse the Exact `PM01` Customer Surrogates (`ANON-01`, `CF-01`):** Lookup each customer in the internal `PM01` cross-walk so `CUST_0001` in `PM05` refers to the exact same customer as `CUST_0001` in `PM01`. Delete all customer names, GSTINs, bank details, and contact columns.
3. **Verify Exact Column Headers (`5` Mandatory + up to `4` Optional):**
   - **Mandatory:** `amc_contract_id`, `unit_id`, `customer_id`, `start_date`, `end_date` (`end_date >= start_date`)
   - **Optional:** `contract_type`, `annual_fee_inr` (`>= 0`, numeric without `₹` or commas), `entitled_pm_visits` (`>= 0`), `renewal_status`.
4. **Multi-Unit Blanket Contracts:** If one AMC contract covers multiple machines, output one row per covered machine using a composite contract key (`<contract_no>-U01`, `<contract_no>-U02`) so every row has a single `unit_id`.

---

### 5.5 Step-by-Step Collection Instructions for `PM06` (Service Tickets & Breakdown Log — `20–50` Rows)
1. **Select Sample Rows:** Select `20–50` service tickets from the last `12–24` months linked to `unit_id` values in the `PM01` sample, spanning breakdowns, warranty claims, preventive visits, and open/closed statuses.
2. **Apply Offline Engineer Surrogates (`ANON-03`, `CF-05`):**
   - If engineer assignment is tracked in `PM06`, map each technician/engineer name or payroll code offline to `ENG_001`, `ENG_002`, ... (`^ENG_[A-Za-z0-9_-]+$`, **maximum 20 characters**).
3. **Scrub Free-Text Remarks (`ANON-04`):**
   - Inspect `resolution_summary` (and any fault text) and remove all 10-digit mobile numbers, landline numbers, `@` email addresses, PAN/GSTIN numbers, customer names, and technician names.
4. **Verify Exact Column Headers (`3` Mandatory + up to `17` Optional):**
   - **Mandatory:** `ticket_id`, `unit_id`, `reported_at`
   - **Optional:** `amc_contract_id`, `parent_ticket_id` (`<> ticket_id`), `first_response_at`, `resolved_at` (`>= reported_at`), `ticket_type`, `failure_mode`, `severity` (`<=30` chars `CF-02`), `ticket_status`, `is_warranty_claim`, `downtime_hours` (`>= 0`), `first_time_fix_flag`, `repeat_visit_flag`, `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr`, `engineer_id` (`<=20` chars), `resolution_summary`.

---

## DELIVERABLE 6: MANAGEMENT WALKTHROUGH MEETING AGENDA (`45-MINUTE DECISION RUN-SHEET`)

- **Meeting Title:** AureoleBI Stage 3B Gate Review & `MC-01`–`MC-06` Management Decision Session
- **Scheduled Date / Time:** `PENDING SCHEDULING`
- **Required Attendees:** Group Managing Director (`MC-01`, `MC-04`, `MC-05`, `MC-06`), APE Operations / Service Head (`MC-02`, `MC-06`), Group Finance / IT Lead (`MC-03`), APE Sales / Commercial Lead (`PM04`).

| Time Slot | Duration | Agenda Item | Decision Sheet / Artifact | Target Output at End of Slot |
|---|---|---|---|---|
| `00–05 min` | 5 min | **1. Executive Briefing: Verified Engineering Baseline vs. Business Gate** | Deliverable 1 (Slides 1–3) | Confirm understanding that `24/24` engineering tasks are verified with `0` internal files accessed. |
| `05–11 min` | 6 min | **2. Decision `MC-01` (`BA-001`): Legal-Entity Scope & `ANON-05` Boundary** | Decision Sheet 1 (`MC-01`) | Select `Option MC01-A` or `MC01-B` and sign off `APE`-only entity schedule. |
| `11–18 min` | 7 min | **3. Decision `MC-04` & `MC-05` (`BA-004`, `BA-005`): Pilot #1 Mandate, `MTBF` Criteria & Sponsor** | Decision Sheets 4 & 5 (`MC-04`, `MC-05`) | Approve APE Service Pilot #1, rule on `OQ-07`..`OQ-10` (`MTBF`), and name the Management Sponsor. |
| `18–28 min` | 10 min | **4. Decision `MC-02` (`BA-002`): AMC Rules, Warranty Trigger, Cost Precedence & `CF-05`** | Decision Sheet 2 (`MC-02`) | Check and sign options `2a` through `2f` (`AMC`, `BA-03`, `BA-05`, `BA-07`, `CF-05`, `ref_*` seeds). |
| `28–34 min` | 6 min | **5. Decision `MC-03` (`BA-003`): Source Software Inventory (`PM01`, `04`, `05`, `06`)** | Decision Sheet 3 (`MC-03`) | Record source software tools, date/time formats, and GST fee basis for all 4 datasets. |
| `34–41 min` | 7 min | **6. Decision `MC-06` (`BA-006`): Data Owners, Anonymisation & `Template F` Sign-Off** | Decision Sheet 6 & Deliverable 4 (`Template F`) | Name `OWN-03`..`OWN-06`, confirm offline `CUST_*`/`ENG_*` custody, and issue `mc06_release_ref`. |
| `41–45 min` | 4 min | **7. Action Plan & Sample Extraction Timeline (`BA-007`)** | Deliverables 5, 7 & 8 | Agree target delivery date for the `20–50` row pre-anonymised Stage 3B samples. |

---

## DELIVERABLE 7: DECISION AND APPROVAL EVIDENCE REGISTER (`AUDIT LEDGER`)

> **GOVERNANCE RULE:** All fields below must remain `PENDING` / `NONE` until physical or digitally signed evidence is received from APE leadership. Never populate placeholder names or dates.

| Task ID | Confirmation ID | Decision Title | Selected Option Code (`To Fill Upon Sign-Off`) | Approving Executive Name & Title (`Pending`) | Decision Date (`YYYY-MM-DD`) | Signed Evidence Document / Email Reference ID | Repository Registry Updated? | Current Gate Status |
|---|---|---|---|---|---|---|---|---|
| **`BA-001`** | **`MC-01`** | Legal-Entity Ownership & Pilot Isolation Boundaries | `PENDING` (`MC01-A` / `MC01-B`) | `UNKNOWN — PENDING` (Role: Group MD / Company Secretary) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` | `No` | **`BLOCKED`** |
| **`BA-002`** | **`MC-02`** | APE AMC Programme, Ticketing Rules, Cost Precedence & `CF-05` | `PENDING` (`2a`..`2f`) | `UNKNOWN — PENDING` (Role: APE Operations / Service Head) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` | `No` | **`BLOCKED`** |
| **`BA-003`** | **`MC-03`** | Source Software Systems Inventory (`PM01`, `04`, `05`, `06`) | `PENDING` (`T01`–`T07` per dataset) | `UNKNOWN — PENDING` (Role: Group Finance / IT Lead) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` | `No` | **`BLOCKED`** |
| **`BA-004`** | **`MC-04`** | APE Pilot #1 Charter & 4 `MTBF` Criteria (`OQ-07`..`OQ-10`) | `PENDING` (`4a` + `OQ07`..`OQ10`) | `UNKNOWN — PENDING` (Role: Group MD / APE Leadership) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` | `No` | **`BLOCKED`** |
| **`BA-005`** | **`MC-05`** | Named Internal Management Sponsor Appointment | `PENDING` (`MC05-A` / `MC05-B`) | `UNKNOWN — PENDING` (Role: Group Managing Director) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` | `No` | **`BLOCKED`** |
| **`BA-006`** | **`MC-06`** | Authorised Data Owners, Key Custody & `mc06_release_ref` Issuance | `PENDING` (`MC06-A` / `MC06-B`) | `UNKNOWN — PENDING` (Role: Group MD / Legal / APE Ops Head) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` | `No` | **`BLOCKED`** |

---

## DELIVERABLE 8: `BA-001` THROUGH `BA-006` CLOSURE CHECKLIST

Before any task in `BA-001` through `BA-006` (or master task `T1-007`) may transition from **`BLOCKED`** to **`APPROVED`** / **`CLOSED`**, every verification gate below must be checked off with verifiable documentary evidence:

- [ ] **1. `BA-001` (`MC-01`) Closure Gate:**
  - [ ] Signed corporate entity schedule received from Group MD / Company Secretary.
  - [ ] Status of `Adyukta Foods`, `Mackea Protech`, `Horus International`, `APT`, `MAH`, and `Auraazion` explicitly documented.
  - [ ] `Batch4_MC_Confirmation_Register.md` updated with approver name, date, and document reference ID.
- [ ] **2. `BA-002` (`MC-02`) Closure Gate:**
  - [ ] Decision Sheet 2 counter-signed by APE Operations / Service Head covering all 6 sub-decisions (`2a` AMC rules, `2b` warranty trigger `BA-03`, `2c` repeat-visit window `BA-05` & SLA clock `OQ-15`, `2d` cost precedence `BA-07`, `2e` `CF-05` engineer routing policy, `2f` `ref_*` seed taxonomies).
  - [ ] Selected `--cf05-policy` (`OPT_C3_EXCLUDE`, `OPT_C1_ASSIGNMENT_SYNTHESIS`, or `OPT_C2_DIRECT_COLUMN`) documented for Stage 3B runner configuration.
- [ ] **3. `BA-003` (`MC-03`) Closure Gate:**
  - [ ] Decision Sheet 3 counter-signed by Group Finance / IT Lead identifying the exact software tool, export format, date/timestamp precision, and GST treatment for `PM01`, `PM04`, `PM05`, and `PM06`.
  - [ ] `UNKNOWN – MC-03 PENDING` placeholders ready for replacement in Stage 3B mapping documentation.
- [ ] **4. `BA-004` (`MC-04`) Closure Gate:**
  - [ ] Pilot #1 Charter signed by Group MD / APE Leadership confirming `APE Service Operations` (`PM01`, `PM04`, `PM05`, `PM06` only) as Pilot #1.
  - [ ] Written rulings recorded for all four mandatory `REQ-KPI-03` (`MTBF`) criteria (`OQ-07`, `OQ-08`, `OQ-09`, `OQ-10`).
- [ ] **5. `BA-005` (`MC-05`) Closure Gate:**
  - [ ] Written appointment naming the Internal Management Sponsor (full name, title, and escalation contact) signed by Group Managing Director.
- [ ] **6. `BA-006` (`MC-06`) Closure Gate:**
  - [ ] Deliverable 4 (`Template F` / `Data_Governance_and_Anonymisation_Checklist.md`) counter-signed by Group MD / Legal / APE Operations Head.
  - [ ] Named Data Owners assigned for `PM01`, `PM04`, `PM05`, and `PM06`, and offline `CUST_*`/`ENG_*` cross-walk custody attested.
  - [ ] Approved encrypted internal transfer channel specified.
  - [ ] Official `mc06_release_ref` token registered in `mc06_release_registry.json` with `"status": "APPROVED"` and verified via `pytest scripts/ingestion/tests/test_gatekeeper_cli.py`.
