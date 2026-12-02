# Aureole Process Equipment (APE) — Data Collection Execution Guide

- **Document Status:** `EXECUTION GUIDE — COLLECTION BLOCKED UNTIL MC-06 AUTHORISATION & WALKTHROUGH`
- **Scope:** Track 1 Priority Data Sources (`PM01`, `PM06`, `PM05`, documentary `PM04`) + Optional Tier 2 (`PM11`, `PM12`)
- **Governance Anchor:** [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md) | [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx)
- **Date:** `2026-12-02`

> [!CAUTION]
> **Mandatory Authorisation Boundary:** Do **NOT** extract, share, email, or ingest any source file until `MC-06` written authorisation, approved anonymisation (`CUST_*`, `ENG_*`), and the approved company transfer channel are documented.

---

## 1. Overview of Priority & Supplementary Sources

| Priority Tier | ID | Source Name | Format & Sample Scope | Detailed Specification Link |
|---|---|---|---|---|
| **Tier 1 (Priority)** | **`PM01`** | Equipment Master / Installed Base Register | `CSV`/`.xlsx` (`20–50` pre-anonymised rows where permitted) | [PM01_Equipment_Master_Specification.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM01_Equipment_Master_Specification.md) |
| **Tier 1 (Priority)** | **`PM06`** | Service Tickets & Breakdown Log | `CSV`/`.xlsx` (`20–50` pre-anonymised rows matching `PM01`, where permitted) | [PM06_Service_Tickets_Specification.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM06_Service_Tickets_Specification.md) |
| **Tier 1B (Priority)** | **`PM05`** | AMC Contract Register | `CSV`/`.xlsx` (`20–50` pre-anonymised rows matching `PM01` `CUST_*`, where permitted) | [PM05_AMC_Register_Specification.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM05_AMC_Register_Specification.md) |
| **Tier 1 (Documentary)** | **`PM04`** | Warranty Terms & Policy | **Documentary source** (PDF / Word / offer clauses / approved policy summary — **NOT a 20–50 row CSV**) | [PM04_Warranty_Document_Extraction_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM04_Warranty_Document_Extraction_Checklist.md) |
| **Tier 2 (Optional Later)** | **`PM11`, `PM12`** | Engineer Travel/Assignments & Spare Parts Master/Usage | `CSV`/`.xlsx` (`20–50` matching rows if tracked separately from `PM06`) | Mapped in [TEMPLATE_Source_to_Target_Mapping.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Source_to_Target_Mapping.xlsx) |

---

## 2. Detailed Collection Specifications by Source

### 2.1 `PM01` — Equipment Master (`DS-APE-01`)
- **Required Information Categories:** Unique unit/serial ID (`unit_id`), model/variant (`model_type`), product family (`product_family`), chamber capacity liters *(optional)*, control type (`PLC`/Microprocessor), anonymised customer link (`customer_id`), industry segment, coarse region/state/country, warranty policy link *(optional)*, manufacturing year *(optional)*, dispatch/install/SAT dates (`install_date` **nullable** per `ISS-3A-02`), warranty start/end dates, lifecycle status.
- **Expected Source Owner Role:** Equipment Data Owner (`APE Service Head / Sales Operations`, pending confirmation).
- **Suggested Export Format & Sample Size:** `CSV` or `.xlsx`; **20–50 authorised pre-anonymised rows** spanning major product families (`Autoclaves`, `PSGs`, `ETO`, `Distillation`).
- **Required Identifiers & Relationships:** Unique `unit_id` (parent PK for `PM06` and `PM05`); deterministic `customer_id` matching `PM05`.
- **Pre-Anonymisation (`CP-02`):** Replace client legal names with `CUST_0001..`; drop street addresses, PIN codes, phone numbers, email addresses, GSTINs, and client contacts. Include APE entity records only (`CP-04`).
- **Validation Checks:** Duplicate/blank `unit_id` (`VR-EQP-01`), valid `CUST_*` regex (`VR-CUST-01`), `install_date >= dispatch_date` and `sat_date >= install_date` (`VR-EQP-04`/`05`), non-inverted warranty dates (`VR-EQP-06`).

### 2.2 `PM06` — Service Tickets & Breakdown Log (`DS-APE-02`)
- **Ticket & Equipment References:** Unique `ticket_id`, linked `unit_id` (joining cleanly to `PM01`), optional `amc_contract_id`, optional repeat-visit link (`parent_ticket_id`).
- **Service Dates:** `reported_at` *(mandatory)*, `first_response_at` *(if tracked)*, `resolved_at` *(when closed)* — noting date vs datetime format.
- **Issue, Status, Ownership & Financial Information:** `ticket_type`, raw fault description / `failure_mode`, `severity`, `ticket_status`, `is_warranty_claim`, `downtime_hours` *(optional)*, `first_time_fix_flag` / `repeat_visit_flag` *(optional)*, sanitised `resolution_summary` *(optional)*, inline assigned engineer (`ENG_xxx` if tracked on ticket log), and header `travel_cost_inr` / `labour_cost_inr` / `parts_cost_inr` *(where available)*. *(Do not assume unverified fields exist if source omits them — flag gaps in Stage 3B.)*
- **Expected Source Owner Role:** Service Data Owner (`APE Service Coordinator / Field Service Lead`, pending confirmation).
- **Suggested Export Format & Sample Size:** `CSV` or `.xlsx`; **20–50 authorised pre-anonymised tickets** (ideally aligned to the `PM01` sample units over a 12–24 month window).
- **Validation Checks:** Blank/duplicate `ticket_id` (`VR-TKT-01`), `PM06 -> PM01` `unit_id` join coverage / orphan quarantine rate (`VR-TKT-02`), timestamp order `resolved_at >= reported_at` (`VR-TKT-03`), non-negative costs (`VR-TKT-06`), PII scrubbing on free-text notes & `ENG_*` IDs (`ANON-03`, `ANON-04`).

### 2.3 `PM05` — AMC Contract Register (`DS-APE-03`)
- **AMC Identifiers & Relationships:** Unique `amc_contract_id`, covered `unit_id` (matching `PM01`), anonymised `customer_id` (using identical `CUST_*` mapping as `PM01`).
- **Contract Dates, Coverage & Status:** `start_date`, `end_date`, `contract_type` *(optional/proposed)*, `entitled_pm_visits` *(optional)*, `annual_fee_inr` *(where available)*, `renewal_status` (Active, Pending, Expired, Renewed, Cancelled — clarifying cancellation wording in `MC-02`).
- **Expected Source Owner Role:** AMC Data Owner (`APE Service / Accounts Lead`, pending confirmation).
- **Suggested Export Format & Sample Size:** `CSV` or `.xlsx`; **20–50 authorised pre-anonymised contracts** covering Active, Expired, Pending/Upcoming, Renewed, and Cancelled statuses.
- **Validation Checks:** Inverted period check `end_date >= start_date` (`VR-AMC-02`), non-negative fee/PM visits (`VR-AMC-03`), multiple-contract & overlapping-active-contract check on same `unit_id` (`VR-AMC-04` / `v_equipment_amc_status`), and multi-unit blanket contract grain check.

### 2.4 `PM04` — Warranty Terms & Policy (**Documentary Source Only**)
- **Nature of Request:** Policy/contractual rules source — **NOT** a 20–50 row CSV/Excel table request.
- **Documents to Request:** Standard warranty policy manual (PDF/Word), standard offer/quotation Terms & Conditions boilerplate, or an approved summary policy matrix signed by Sales/Service Head (redacting any client-specific pricing/names if drawn from a sample offer). *Note: Actual storage format is currently unknown and requires clarification (`MC-02` / `MC-03`).*
- **Checklist Items Extracted (`PM04_Warranty_Document_Extraction_Checklist.md`):** Standard warranty duration (`months`), start-date trigger rules (dispatch vs install vs SAT), end-date calculation rules, coverage conditions (`parts`, `labour`, `travel`), exclusions (consumables/water/power/third-party service), product/model variations, historical amendment dates (`effective_from`/`effective_to`), document version/effective date, and approver/source clause evidence.
- **Review Process:** BI team inspects redacted documentary clauses alongside APE Service/Sales Owner, maps verified policy rules into `warranty_reference` rows, and logs any `>120` month duration exception via `SCR`.

### 2.5 Optional Tier 2 Supplementary Requests (`PM11`, `PM12`)
- **`PM11` (`DS-APE-04`):** Engineer Travel & Site Assignment Records (site arrival/departure, visit number, travel cost, allowance) — requested later or alongside `PM06` **only if** tracked separately from `PM06`; **not a prerequisite** for initial priority sample collection.
- **`PM12` (`DS-APE-05`):** Spare Parts Master & Usage Log (`part_sku`, `part_name`, `quantity`, `unit_cost_inr`, `is_warranty_covered`) — requested in Tier 2 if separate from `PM06`; **not a prerequisite** for Gate 4 priority collection.

---

## 3. Six-Phase Practical Execution Sequence (No Ingestion Yet)

| Phase | Phase Name | Key Activities | Exit Evidence |
|---|---|---|---|
| **Phase 1** | **Internal Preparation** | Verify Stage 3A baseline (`f19a0e8`), prepare Walkthrough Guide, Meeting Agenda, Responsibility Matrix, 4-sheet Tracker (`Data_Collection_Tracker.xlsx`), and Templates A–F. | Preparation package reviewed (`COMPLETE` once QA passes). |
| **Phase 2** | **Management Walkthrough** | Deliver 40-min briefing; walk through `MC-01`–`MC-06`; record actual responses and unresolved items verbatim; confirm role owners. | Updated `Management_Confirmations` & `Action_Register` sheets. |
| **Phase 3** | **Authorisation** | Secure written `MC-06` Data Owner approval, define permitted scope (`APE` only), approve offline anonymisation (`CUST_*`, `ENG_*`), and confirm secure transfer channel. | Signed `Data_Governance_and_Anonymisation_Checklist.md` + `MC-06` release. |
| **Phase 4** | **Data Collection** | Issue Templates B–E; log deliveries in `Data_Collection_Tracker.xlsx` & `Dataset_Receipt_Register.xlsx`; compute SHA-256 hashes; store originals read-only in restricted `data/raw/`; **do not ingest yet**. | Verified zero-PII raw deliveries logged (`0` rows loaded yet). |
| **Phase 5** | **Entry-Gate Assessment** | Evaluate all **10 Stage 3B entry gates** in [Stage_3B_Management_Readiness_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Management_Readiness_Report.md) with attached evidence; produce formal `READY` vs. `BLOCKED` recommendation. | Signed Stage 3B entry assessment (`10/10` mandatory criteria verified). |
| **Phase 6** | **Handover to Ingestion** | *(Execute ONLY if mandatory gates pass)* Identify approved source files, confirm mapping version (`Source_to_Target_Mapping.xlsx`), apply DB roles, and trigger [Stage_3B_Ingestion_Workflow.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Ingestion_Workflow.md). | Approved Stage 3B ingestion start order. |
