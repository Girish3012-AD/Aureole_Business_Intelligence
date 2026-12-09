# AUREOLEBI — `T1-007` MANAGEMENT APPROVAL PACKAGE & MANAGEMENT APPROVAL REPORT (`MC-01` – `MC-06`)

- **Document ID:** `BA-REP-01-20261207`
- **Task Reference:** `T1-007` (Track 1 Phase 2 — External Business Gate)
- **Current Gate Status:** **`BLOCKED` (`0 / 6` Management Confirmations Approved; `PENDING MANAGEMENT RESPONSE`)**
- **Epistemic Control:** Zero management answers, individual names, software names, decision dates, or approval references have been fabricated. Technical readiness (`24 / 24` engineering tasks) is **`VERIFIED`**, while business approval (`T1-007`) remains **`BLOCKED`** pending written sign-off from Aureole Process Equipment Pvt. Ltd. (`APE` / `CR-01`) leadership.

---

## 1. Executive Summary of `T1-007` Management Dependency Gate

Before any real internal data file (`PM01`, `PM04`, `PM05`, `PM06`) can be extracted from Aureole Process Equipment Pvt. Ltd. (`APE`) or ingested via `--mode STAGE3B_AUTHORIZED`, all six mandatory management confirmations (`MC-01` through `MC-06`) must be formally answered and signed off in writing.

| Confirmation ID | Topic Summary | Responsible APE Representative (Provisional Role) | Required Written Evidence | Current Status | Decision Date | Approval Reference (`mc06_release_ref` / Sign-Off ID) |
|---|---|---|---|---|---|---|
| **`MC-01`** | Group Legal-Entity Ownership & Isolation Boundaries (`APE` vs `APT`, `MAH`, `Auraazion`, `Adyukta Foods`, `Mackea Protech`, `Horus International`) | **Group Managing Director / Company Secretary** *(Named individual: `PENDING`)* | Signed corporate entity schedule classifying included vs. excluded entities and confirming `APE`-only Pilot #1 filtering (`CP-04` / `ANON-05`). | **`PENDING MANAGEMENT RESPONSE`** (`BLOCKED`) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` |
| **`MC-02`** | APE AMC Programme, Service-Call Logging Workflow, Cost Precedence & Warranty Triggers | **APE Operations Head / Service Head** *(Named individual: `PENDING`)* | Written operational questionnaire response confirming AMC tiers/cancellations (`ISS-3A-06`), repeat-visit window (`BA-05`), header vs. child cost rules (`BA-07`), warranty start trigger (`BA-03`), and `ref_*` seed taxonomies. | **`PENDING MANAGEMENT RESPONSE`** (`BLOCKED`) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` |
| **`MC-03`** | Accounting, ERP & Operational Software Systems (`T01`–`T07`) and Export Formats | **Group Finance / Accounts Lead / IT Lead** *(Named individual: `PENDING`)* | Written source-system inventory naming actual software/storage tools for `PM01`, `PM04`, `PM05`, and `PM06`, date/currency conventions, and `CSV`/`.xlsx`/`PDF` export feasibility. | **`PENDING MANAGEMENT RESPONSE`** (`BLOCKED`) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` |
| **`MC-04`** | Formal Confirmation of APE Service Operations as Pilot #1 & 4 Mandatory `MTBF` Criteria (`OQ-07`..`OQ-10`) | **Group Managing Director / APE Leadership** *(Named individual: `PENDING`)* | Signed executive charter designating `APE Service Operations` (`PM01`, `PM04`, `PM05`, `PM06`) as Pilot #1 and written sign-off on all four `MTBF` (`REQ-KPI-03`) definition criteria. | **`PENDING MANAGEMENT RESPONSE`** (`BLOCKED`) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` |
| **`MC-05`** | Appointment of Named Internal Management Sponsor | **Group Managing Director** *(Named individual: `PENDING`)* | Written executive appointment naming the accountable internal Management Sponsor (full name, title, email/escalation path) authorised to approve `SCR`s and Stage 5/7 KPIs. | **`PENDING MANAGEMENT RESPONSE`** (`BLOCKED`) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` |
| **`MC-06`** | Authorised Data Owner Designation & Anonymised Data-Extract Release Authority | **Group Managing Director / Legal / APE Operations Head** *(Named individual: `PENDING`)* | Signed `Data_Governance_and_Anonymisation_Checklist.md` (`Template F`) naming Data Owners for `PM01`/`PM04`/`PM05`/`PM06`, offline `CUST_*`/`ENG_*` key custodian, transfer channel, and `mc06_release_ref` token. | **`PENDING MANAGEMENT RESPONSE`** (`BLOCKED`) | `PENDING` | `NONE — AWAITING WRITTEN SIGN-OFF` |

---

## 2. Detailed Itemised Management Approval Package (`MC-01` – `MC-06`)

### 2.1 `MC-01` — Legal-Entity Ownership & Group Isolation Boundaries
- **Exact Question to Management:**
  > *"Please confirm formally in writing: (1) whether **Adyukta Foods** is legally or operationally affiliated with the Aureole Group or is an unrelated third party; (2) the exact corporate status of **Mackea Protech** and **Horus International**; and (3) that Pilot #1 (`ape_service`) must strictly include **Aureole Process Equipment Pvt. Ltd. (`APE` / `CR-01`)** equipment, contracts, and service tickets while excluding sibling/secondary entities (`Aureole Pharma Tech / APT`, `Mack Auraa Healthcare / MAH`, `Auraazion`) until Stage 9."*
- **Responsible APE Representative:** Group Managing Director / Company Secretary (`Individual Name: PENDING`).
- **Required Evidence:** Written corporate entity schedule or signed walkthrough minutes (`Template A`) explicitly classifying each entity and authorizing `ANON-05` entity-isolation rejections in the Gatekeeper.
- **Current Status:** `PENDING MANAGEMENT RESPONSE` (`BLOCKED`).
- **Decision Date:** `PENDING`.
- **Approval Reference:** `NONE`.
- **Downstream Engineering Binding:** Gatekeeper rule `ANON-05` (`NON_APE_ENTITY_TOKEN`) automatically rejects any file containing `APT`, `MAH`, `Auraazion`, `Adyukta Foods`, `Mackea Protech`, or `Horus International` with `EXIT=2` (`FAIL_PII_REJECTED`).

---

### 2.2 `MC-02` — APE AMC Programme, Ticketing Workflow, Cost Precedence & Taxonomies
- **Exact Question to Management:**
  > *"Please confirm APE's operational service rules across six areas: (1) Does APE operate a formal Annual Maintenance Contract (`AMC`) programme, what contract tiers exist, and what status tokens denote cancelled/terminated agreements (`ISS-3A-06`)? (2) What is the contractual warranty start-date trigger (`dispatch_date` vs. `install_date` vs. `sat_date` vs. dual 12/18-month rule — `BA-03`)? (3) How are repeat visits identified (`parent_ticket_id` link vs. fixed N-day window on same `unit_id` + `failure_mode` — `BA-05`) and what SLA business-hour calendar applies (`OQ-15`)? (4) Are summary `travel_cost_inr`, `labour_cost_inr`, and `parts_cost_inr` recorded directly on the `PM06` ticket header (`BA-07`)? (5) is `engineer_id` recorded inline in `PM06` (`CF-05`: `OPT_C3_EXCLUDE` vs. `OPT_C1_ASSIGNMENT_SYNTHESIS` vs. `OPT_C2_DIRECT_COLUMN`)? (6) Are the proposed reference seeds (`ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`) approved for production?"*
- **Responsible APE Representative:** APE Operations Head / Service Head (`Individual Name: PENDING`).
- **Required Evidence:** Completed and signed operational walkthrough checklist (`Template A` / `Management_Walkthrough_Guide.md`) with explicit rulings on `BA-01` through `BA-08` and `CF-05`.
- **Current Status:** `PENDING MANAGEMENT RESPONSE` (`BLOCKED`).
- **Decision Date:** `PENDING`.
- **Approval Reference:** `NONE`.
- **Downstream Engineering Binding:** Controls `scripts/ingestion/normalizer.py` (`cf05_policy`), `ape_service.v_equipment_amc_status`, `ape_service.v_ticket_cost_summary`, and business sign-off of `REQ-KPI-01`, `02`, `04`, `05`, `06`, `07`, `08`.

---

### 2.3 `MC-03` — Accounting, ERP & Operational Software Systems (`T01`–`T07`)
- **Exact Question to Management:**
  > *"Please identify the exact software application, database, or spreadsheet register currently used by APE to store and export: (1) `PM01` Equipment Master / Serial Register; (2) `PM04` Standard Warranty Terms & Policy Documents; (3) `PM05` AMC Contract Register; and (4) `PM06` Service Tickets & Breakdown Log, including native date format (`DD/MM/YYYY` vs. `YYYY-MM-DD`), timestamp precision (date-only vs. datetime), and whether `annual_fee_inr` and ticket costs are GST-exclusive or GST-inclusive."*
- **Responsible APE Representative:** Group Finance / Accounts Lead / IT Lead (`Individual Name: PENDING`).
- **Required Evidence:** Written source-system inventory replacing `UNKNOWN – MC-03 PENDING` in `06_Enterprise_Data_Source_Inventory.xlsx` and `TEMPLATE_Source_to_Target_Mapping.xlsx`.
- **Current Status:** `PENDING MANAGEMENT RESPONSE` (`BLOCKED`).
- **Decision Date:** `PENDING`.
- **Approval Reference:** `NONE`.

---

### 2.4 `MC-04` — APE Pilot #1 Charter & 4 Mandatory `MTBF` Criteria (`OQ-07`..`OQ-10`)
- **Exact Question to Management:**
  > *"Please formally authorize **Aureole Process Equipment Pvt. Ltd. (`APE`) — Service Operations, Warranty & AMC Analytics** (`PM01`, `PM04`, `PM05`, `PM06` only) as **Pilot #1**, and provide written rulings on all four mandatory `REQ-KPI-03` (`MTBF`) criteria: (1) **`OQ-07` Clock Basis:** Calendar elapsed time vs. active operating/PLC cycle hours (`PM14`); (2) **`OQ-08` Qualifying Failure Event:** All `Breakdown` tickets vs. critical-severity breakdowns only vs. excluding operator/utility faults; (3) **`OQ-09` Exposure Start Anchor:** `install_date` vs. `sat_date` vs. `dispatch_date` when `install_date IS NULL`; and (4) **`OQ-10` Right-Censoring Rule:** Handling of units with `0` or `1` qualifying breakdown in the observation window."*
- **Responsible APE Representative:** Group Managing Director / APE Leadership (`Individual Name: PENDING`).
- **Required Evidence:** Signed Pilot #1 Charter + written sign-off on `OQ-07`, `OQ-08`, `OQ-09`, and `OQ-10`.
- **Current Status:** `PENDING MANAGEMENT RESPONSE` (`BLOCKED`).
- **Decision Date:** `PENDING`.
- **Approval Reference:** `NONE`.
- **Downstream Engineering Binding:** Per `DEC-023` and `DEC-024`, `REQ-KPI-03` (`MTBF`) has **zero executable SQL** (`formula_coded_in_sql = False`) until all four criteria are confirmed in writing under `MC-04`.

---

### 2.5 `MC-05` — Named Internal Management Sponsor
- **Exact Question to Management:**
  > *"Please designate the named internal **Management Sponsor** (full name, executive title, and contact channel) who holds decision authority for Schema Change Requests (`SCR`), cross-departmental data-collection escalation, and Stage 5/7 business acceptance sign-off."*
- **Responsible APE Representative:** Group Managing Director (`Individual Name: PENDING`).
- **Required Evidence:** Written sponsor appointment logged in `Project_Charter.md` and `Stakeholder_Responsibility_Matrix.md`.
- **Current Status:** `PENDING MANAGEMENT RESPONSE` (`BLOCKED`).
- **Decision Date:** `PENDING`.
- **Approval Reference:** `NONE`.

---

### 2.6 `MC-06` — Authorised Data Owner & Anonymised Extract Release Authority
- **Exact Question to Management:**
  > *"Please sign `Template F` (`Data_Governance_and_Anonymisation_Checklist.md`) confirming: (1) the named Data Owner(s) for `PM01`, `PM04`, `PM05`, and `PM06`; (2) the designated internal custodian of the offline `Customer Name <-> CUST_0001..` and `Engineer Name <-> ENG_001..` lookup tables (which must never leave APE); (3) the approved encrypted transfer channel; and (4) the official `mc06_release_ref` authorization token for the initial 20–50 row Stage 3B pre-anonymised extracts."*
- **Responsible APE Representative:** Group Managing Director / Legal / APE Operations Head (`Individual Name: PENDING`).
- **Required Evidence:** Counter-signed `Template F` and JSON entry in the signed `mc06_release_registry.json` (`approved_releases.<mc06_release_ref>.status == "APPROVED"`).
- **Current Status:** `PENDING MANAGEMENT RESPONSE` (`BLOCKED`).
- **Decision Date:** `PENDING`.
- **Approval Reference:** `NONE`.
- **Downstream Engineering Binding:** `scripts/ingestion/gatekeeper_cli.py --mode STAGE3B_AUTHORIZED` cryptographically verifies `--mc06-registry` and rejects any batch with `EXIT=3` (`REJECTED_CONTRACT_OR_RECEIPT`) if `mc06_release_ref` is missing, placeholder, or unapproved.
