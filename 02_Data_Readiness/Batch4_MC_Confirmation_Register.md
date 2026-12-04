# Batch 4 Phase 6 — Track 1 Management Confirmation Register (`MC-01`–`MC-06`)

- **Document Status:** **`DRAFT FOR MANAGEMENT WALKTHROUGH — ALL 6 CONFIRMATIONS PENDING`**
- **Date Updated:** `2026-12-04` *(Aligned with Gate 3 Strict Track 1 Scope: `PM01`, `PM05`, `PM06`, `PM04` Only)*
- **Track & Governance Scope:** **Track 1 Authoritative APE Pilot (`ape_service` `v2.0`) ONLY** | Excluded without separate `SCR`: `M01–M18` (Production), `I01–I14` (Inventory), `PM12` (Optional Service Spare Parts) | `0` internal datasets accessed | `0` external messages sent | `Stage 3B` remains **`BLOCKED`**
- **Companion Baseline Artifacts (Preserved Untouched):**
  - [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md)
  - [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx)
  - [Data_Request_Communication_Templates.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Request_Communication_Templates.md) (`Template A` & `Template F`)

> [!IMPORTANT]
> **Epistemic & Governance Safeguard:** Zero answers, dates, individual names, or software names have been fabricated. All six confirmations (`MC-01` through `MC-06`) remain strictly **`PENDING`** until written management evidence is received and logged.

---

## 1. Executive Confirmation Register Summary

| ID | Confirmation Topic | Responsible Person / Provisional Role *(Pending Name Confirmation)* | Status | Date Confirmed |
|---|---|---|---|---|
| **MC-01** | Confirm whether Adyukta Foods *(plus Mackea Protech & Horus International)* are part of Aureole Group | `UNKNOWN — Provisional Role: Group Managing Director / Company Secretary` | **`PENDING`** | `PENDING` |
| **MC-02** | Confirm APE AMC/service programme & service-call logging process | `UNKNOWN — Provisional Role: APE Operations Head / Service Head` | **`PENDING`** | `PENDING` |
| **MC-03** | Identify the accounting/ERP & operational systems used by each entity | `UNKNOWN — Provisional Role: Group Finance / Accounts Lead / IT Lead` | **`PENDING`** | `PENDING` |
| **MC-04** | Confirm APE as the pilot company *(Pilot #1 Service Analytics mandate)* | `UNKNOWN — Provisional Role: Group Managing Director / APE Leadership` | **`PENDING`** | `PENDING` |
| **MC-05** | Identify the internal management sponsor | `UNKNOWN — Provisional Role: Group Managing Director` | **`PENDING`** | `PENDING` |
| **MC-06** | Identify the person authorised to approve the first anonymised data extract | `UNKNOWN — Provisional Role: Group Managing Director / Legal / APE Operations Head` | **`PENDING`** | `PENDING` |

---

## 2. Detailed Itemised Register (`MC-01` through `MC-06`)

### `MC-01` — Entity Ownership & Group Boundaries (Adyukta Foods & Registry Entities)
- **Question:** Confirm formally whether **Adyukta Foods** is part of the Aureole Group, clarify the corporate relationship of **Mackea Protech** and **Horus International**, and confirm the complete active legal-entity list and inter-company segregation rules across `APE` (Aureole Process Equipment Pvt. Ltd.), `APT` (Aureole Pharma Tech), and `MAH` (Mack Auraa Healthcare / veterinary).
- **Business Reason:** Public MCA/web research found Adyukta Foods tied to an external proprietor/address (Vishal Surve, Ulhasnagar), while Mackea Protech and Horus International do not appear on `aureolegroup.com`. Mixing non-group or secondary-entity records into `ape_service` violates `CP-04` (Strict Entity Isolation) and distorts unit, warranty, and revenue baselines.
- **Required Response / Evidence:** Signed or written corporate entity schedule from Group Management explicitly classifying every candidate entity (`Included in Aureole Group` vs `Excluded / Separate`) and confirming `APE`-only Pilot #1 filtering (`ANON-05`).
- **Responsible Person, If Known:** `UNKNOWN` *(Provisional expected role: Group Managing Director / Company Secretary — name not invented)*.
- **Status:** **`PENDING`** *(baseline tag: `PENDING MANAGEMENT RESPONSE`)*.
- **Date Confirmed:** `PENDING` *(Not confirmed)*.
- **Evidence Reference:** `NONE — PENDING WRITTEN CONFIRMATION` *(Will log document/email reference upon receipt in `Data_Collection_Tracker.xlsx`)*.
- **Follow-Up Notes:** Include in 40-minute walkthrough (`Template A`); also clarify **whether any non-APE manufacturing or inventory entities (`APT`, `MAH`) are in future Stage 9 scope only**. Blocks Stage 3B `ANON-05` verification & Stage 9 expansion.

---

### `MC-02` — APE AMC / Service Programme & Service-Call Logging Process
- **Question:** Confirm whether APE operates a formal Annual Maintenance Contract (`AMC`) programme (contract tiers, cancellation/termination rules, post-expiry grace periods), confirm how service calls, breakdowns, engineer visits, warranty claims, repeat visits, spare parts, and costs are logged end-to-end, clarify `install_date` coverage rules, confirm client-segment / failure-mode categories (`PROPOSED`), and confirm whether equipment PLC cycle logs (`PM14`) are retained internally.
- **Business Reason:** Public website evidence confirms cGMP/pharma equipment manufacturing and after-sales support (`EV-016`+), **but** zero internal operational evidence exists for APE's actual ticketing workflow, repeat-visit definition window (`BA-05`), header vs line cost precedence (`BA-07`, `ISS-3A-04`), or warranty start triggers (`BA-03`). Unverified assumptions cannot be treated as production facts in Stage 3B/5.
- **Required Response / Evidence:** Written operational workflow responses confirming or amending `PROPOSED` reference lookup seeds (`ref_client_segments`, `ref_ticket_types`, `ref_failure_modes`, `ref_amc_contract_types`, `ref_part_categories`), warranty trigger logic (`dispatch` vs `install` vs `SAT`), AMC cancellation statuses, and whether header travel/labour/parts costs are recorded inside `PM06` *(noting `PM12` service spare parts, `M01–M18` production, and `I01–I14` inventory are excluded under Gate 3 absent a separate `SCR`)*.
- **Responsible Person, If Known:** `UNKNOWN` *(Provisional expected role: APE Operations Head / Service Head — name not invented)*.
- **Status:** **`PENDING`**.
- **Date Confirmed:** `PENDING`.
- **Evidence Reference:** `NONE — PENDING WRITTEN CONFIRMATION`.
- **Follow-Up Notes:** Drives closure of `ISS-3A-02`, `ISS-3A-04`, `ISS-3A-06`, business assumptions `BA-01`–`BA-08`, and `ref_*` taxonomy sign-off before Stage 3B profiling.

---

### `MC-03` — Accounting, ERP & Operational Software Systems per Entity
- **Question:** Identify the exact accounting, ERP, inventory, billing, AMC, and service-logging software systems (`T01`–`T07` — e.g., TallyPrime, SAP B1, Busy, Zoho, Excel trackers, CRM, WhatsApp/paper logs) currently used by **APE** and each sibling group entity (`APT`, `MAH`, `Auraazion`), plus supported export formats (`CSV`/`.xlsx`/DB) and date/currency conventions.
- **Business Reason:** Extraction workflow, staging parser design (e.g., `DD/MM/YYYY` vs ISO timestamps, consolidated multi-unit contracts, `ticket_id` grain), `TEMPLATE_Source_to_Target_Mapping.xlsx`, and Stage 4 ETL connectors depend directly on real source software. All software names are currently recorded as `UNKNOWN – MC-03 PENDING`.
- **Required Response / Evidence:** Written source-system inventory naming software tools and storage locations strictly for the four approved Gate 3 Track 1 datasets (`PM01` Equipment Master, `PM05` AMC Contract Register, `PM06` Service Tickets, and documentary `PM04` Warranty Policy — excluding `M01–M18`, `I01–I14`, and `PM12` absent a separate `SCR`) and confirming `CSV`/`.xlsx`/document export feasibility.
- **Responsible Person, If Known:** `UNKNOWN` *(Provisional expected role: Group Finance / Accounts Lead / IT Lead — name not invented)*.
- **Status:** **`PENDING`**.
- **Date Confirmed:** `PENDING`.
- **Evidence Reference:** `NONE — PENDING WRITTEN CONFIRMATION`.
- **Follow-Up Notes:** Explicitly required to replace `UNKNOWN – MC-03 PENDING` placeholders in [06_Enterprise_Data_Source_Inventory.xlsx](file:///D:/AureoleBI/03_Data_Requirements/06_Enterprise_Data_Source_Inventory.xlsx) and complete Stage 3B source-to-target mappings.

---

### `MC-04` — Formal Confirmation of APE as Pilot #1 Company & Scope Boundary
- **Question:** Formally approve **Aureole Process Equipment Pvt. Ltd. (`APE`) — Service Operations, Warranty & AMC Analytics** as **Pilot #1** (`PM01`, `PM05`, `PM06`, `PM04` Track 1 scope only), confirm priority pilot KPIs (`MTTR`, `MTBF`, `FTFR`, repeat-visit rate, warranty cost, active AMC coverage), and note that any expansion into Manufacturing (`M01–M18`), Inventory (`I01–I14`), or Optional Spare Parts (`PM12`) is excluded unless approved via a separate formal Scope Change Request (`SCR`).
- **Business Reason:** `opportunity-matrix.md` (`Stage 2`) recommends APE Service Operations as Pilot #1, and `ape_service` (`v2.0`) models Service, Installed Base, Warranty, and AMC (`PM01`, `PM05`, `PM06`, `PM04`). Formal management mandate is required before requesting operational extracts.
- **Required Response / Evidence:** Written executive charter approval, email confirmation, or signed meeting minutes designating `APE Service Operations` as Pilot #1 (`PM01`, `PM05`, `PM06`, `PM04`).
- **Responsible Person, If Known:** `UNKNOWN` *(Provisional expected role: Group Managing Director / APE Leadership — name not invented)*.
- **Status:** **`PENDING`**.
- **Date Confirmed:** `PENDING`.
- **Evidence Reference:** `NONE — PENDING WRITTEN CONFIRMATION`.
- **Follow-Up Notes:** Strictly maintains Track 1 Gate 3 scope (`PM01`, `PM05`, `PM06`, `PM04`) as defined in [Batch4_PM_Data_Request_Package.md](file:///D:/AureoleBI/02_Data_Readiness/Batch4_PM_Data_Request_Package.md); any expansion requires a separate `SCR`.

---

### `MC-05` — Internal Management Sponsor Identification
- **Question:** Identify and appoint the accountable **internal Management Sponsor** authorised to oversee the APE BI initiative, resolve cross-functional data blockers, sign off Schema Change Requests (`SCR`), and validate Stage 5/7 KPI definitions and impact results.
- **Business Reason:** Stage 3B governance (`Stage_3B_Readiness_Checklist.md` and `TEMPLATE_Schema_Change_Request.md`) requires a named internal executive sponsor to authorise schema changes (e.g., if warranty > `120` months or taxonomy changes arise) and break inter-departmental collection deadlocks.
- **Required Response / Evidence:** Written executive confirmation naming the internal Management Sponsor (individual name, role/title, and escalation channel).
- **Responsible Person, If Known:** `UNKNOWN` *(Provisional expected role: Group Managing Director — name not invented)*.
- **Status:** **`PENDING`**.
- **Date Confirmed:** `PENDING`.
- **Evidence Reference:** `NONE — PENDING WRITTEN CONFIRMATION`.
- **Follow-Up Notes:** Mandatory prerequisite alongside `MC-06` (`Template A` walkthrough agenda item) before transitioning from Stage 3A to Stage 3B.

---

### `MC-06` — Authorised Data Owner & Anonymised Data-Extract Release Authority
- **Question:** Identify the named Data Owner(s) strictly for **`PM01`**, **`PM05`**, **`PM06`**, and documentary **`PM04`** (excluding `M01–M18`, `I01–I14`, and `PM12` absent a separate `SCR`), designate the approved internal transfer channel (`SharePoint` / `SFTP` / encrypted company drive), confirm offline customer/engineer anonymisation rules (`CUST_0001..`, `ENG_001..`) with key custody retained exclusively inside APE, and authorise release of the **first 20–50 row pre-anonymised pilot samples** plus redacted `PM04` warranty terms.
- **Business Reason:** Strict governance controls `CP-01` and `CP-02` prohibit extracting, transmitting, inspecting, or ingesting any internal company file without written Data Owner release and offline PII scrubbing (`ANON-01`–`ANON-05`), corroborated by PostgreSQL `staging.ingestion_batch_log.mc06_release_ref` (`NOT NULL`).
- **Required Response / Evidence:** Signed [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md) / `Template F` reply naming approved Data Owner(s), approved transfer channel, APE-only scope (`CP-04`), and written release reference ID for the first anonymised extract.
- **Responsible Person, If Known:** `UNKNOWN` *(Provisional expected role: Group Managing Director / Legal / APE Operations Head — name not invented)*.
- **Status:** **`PENDING`**.
- **Date Confirmed:** `PENDING`.
- **Evidence Reference:** `NONE — PENDING WRITTEN CONFIRMATION`.
- **Follow-Up Notes:** **Hard Gate:** Zero exports may be extracted or shared and zero Stage 3B ingestion runs may begin until `MC-01`–`MC-06` written approvals and `MC-06` release are recorded (PostgreSQL `16.14` Slice 2 staging/RBAC hardening passed Phases 4–5 technical verification on `2026-12-04`, while real-data Stage 3B remains `BLOCKED`).
