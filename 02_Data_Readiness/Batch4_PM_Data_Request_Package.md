# Batch 4 Phase 6 — Track 1 Management Data Request Package (`PM01`, `PM05`, `PM06`, `PM04` ONLY)

- **Document Status:** **`DRAFTS ONLY — NOT AUTHORISED TO SEND / STAGE 3B BLOCKED`**
- **Date Updated:** `2026-12-04` *(Refined under Gate 3 — Strict Track 1 Service Pilot #1 Scope)*
- **Track & Governance Compliance:** **Track 1 ONLY (`ape_service` `v2.0`)** | Zero emails sent | Zero internal files accessed | Zero company facts, software names, owners, or date ranges fabricated | Track 2 synthetic sandbox (`aureole_synth`) excluded

> [!IMPORTANT]
> **Approved Gate 3 Scope Boundary (Strict Track 1 Source IDs Only):**
> The only approved datasets in this request package are:
> - **`PM01`** (`DS-APE-01` / `SRC-01`): **Equipment Master / Installed Base Register**
> - **`PM05`** (`DS-APE-03` / `SRC-05`): **AMC Contract Register**
> - **`PM06`** (`DS-APE-02` / `SRC-06`): **Service Tickets & Breakdown Log**
> - **`PM04`** (`DS-APE-03` / `SRC-04`): **Documentary Warranty Terms & Policy**
>
> **Explicitly Excluded (`SCR` Required for Any Expansion):** **`M01–M18` (Production/Manufacturing)**, **`I01–I14` (Inventory/Procurement)**, and **`PM12` (Optional Service Spare Parts)** *(as well as separate `PM11` logs)* are **strictly excluded** from this package. Any future expansion requires a separate formal Scope Change Request (`SCR`).

---

## Pre-Dispatch Mandatory Sequencing Controls

1. Complete management walkthrough using **Template A** ([Data_Request_Communication_Templates.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Request_Communication_Templates.md)) and obtain written rulings on all six **`MC-01`–`MC-06`** confirmations in [Batch4_MC_Confirmation_Register.md](file:///D:/AureoleBI/02_Data_Readiness/Batch4_MC_Confirmation_Register.md).
2. Obtain signed **`MC-06`** Data Owner authorisation and secure transfer channel confirmation (**Template F** + [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md)). *(PostgreSQL `16.14` Slice 2 staging/RBAC hardening is technically `PASS` as of `2026-12-04`, while Stage 3B remains **`BLOCKED`** pending management sign-off.)*
3. Only after written `MC-01`–`MC-06` and `MC-04` + `MC-06` sign-off, adapt **Templates B, C, D, E** for initial **20–50 row pre-anonymised** samples (`PM01`, `PM06`, `PM05`) plus redacted documentary `PM04`. **Zero data extraction, external messaging, or ingestion may occur prior to gate sign-off.**

---

## 1. Specification `PM01` (`DS-APE-01` / `SRC-01`) — Equipment Master / Installed Base Register

- **Governing Spec:** [PM01_Equipment_Master_Specification.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM01_Equipment_Master_Specification.md) | Draft Letter: **Template B**
- **Status:** `DRAFT / BLOCKED PENDING MC-01, MC-03, MC-04, MC-06`

1. **Source Purpose:** Establishes the authoritative installed-equipment fleet denominator for **Aureole Process Equipment (`APE`)** across Autoclaves, Pure Steam Generators (`PSG`), `ETO` Sterilizers, Distillation Plants, and stability/process units — enabling fleet mix, equipment age *(where `install_date` exists)*, service incident rate (`service_tickets` / unit), warranty eligibility, and AMC coverage %. Parent key source (`unit_id`) for `PM06` and `PM05`.
2. **Candidate Source System:** `OPEN — UNKNOWN (MC-03 PENDING)` *(Candidate ERP / Tally / Excel installed-base register per `SRC-01` — no software assumed)*.
3. **Ownership & Authorisation Requirements (`CP-01`, `MC-01`, `MC-04`, `MC-06`):** `OPEN — Provisional Owner Role: APE Service Head / Sales Operations` *(named individual and offline `Customer Name <-> CUST_xxxx` cross-walk custodian must be confirmed in writing under `MC-06`)*. Release requires written `MC-04` Pilot #1 mandate, `MC-01` `APE`-entity isolation confirmation, signed `MC-06` Data Owner approval (`Template F`), and delivery strictly over the company-approved transfer channel.
4. **Requested Reporting Period:** `OPEN` *(Expected active/historical installed fleet snapshot covering currently supported APE units — exact historical cut-off window to be confirmed in `MC-03` / `MC-06`)*.
5. **Required File Format:** `CSV` (UTF-8 preferred) or `.xlsx` *(tabular flat register adhering to filename rule `^PM01_BATCH_[0-9]{8}_[0-9]{3}_[a-f0-9]{8}\.(csv|xlsx)$` upon staging receipt)*.
6. **Requested Fields & Rules (`ape_service.equipment_master`, `customer_reference`, `ref_client_segments`):**
   - `unit_id` (`VARCHAR(30)`, **Mandatory PK**, `VR-EQP-01` unique non-blank serial/unit identifier)
   - `model_type` (`VARCHAR(60)`, **Mandatory**, non-blank manufacturer model label)
   - `product_family` (`VARCHAR(40)`, **Mandatory**, non-blank category e.g., Autoclave, PSG, ETO, Distillation — verified in Stage 3B)
   - `chamber_capacity_liters` (`INTEGER`, Optional, positive `> 0`)
   - `control_type` (`VARCHAR(30)`, Recommended, defaults `'Unknown'`, e.g., `PLC` / Microprocessor)
   - `customer_id` (`VARCHAR(30)`, **Mandatory FK**, deterministic `^CUST_[A-Za-z0-9_-]+$` matching `PM05` — **zero raw legal customer names**)
   - `client_segment` (`VARCHAR(40)`, Optional, fallback `'UNCLASSIFIED'` pending `MC-02` `BA-01`)
   - `region`, `state_or_country` (`VARCHAR(40)`, `VARCHAR(60)`, Recommended, coarse geography only — defaults `'Unknown'`)
   - `warranty_policy_id` (`VARCHAR(30)`, Optional FK linking to `PM04` `warranty_reference` if tracked)
   - `manufacturing_year` (`SMALLINT`, Optional, `1995..2035`), `dispatch_date` (`DATE`, Recommended), `install_date` (`DATE`, **Optional/nullable `ISS-3A-02`**, `>= dispatch_date`), `sat_date` (`DATE`, Optional, `>= install_date`), `warranty_start_date`, `warranty_end_date` (`DATE`, Recommended, `end >= start`), `lifecycle_status` (`VARCHAR(30)`, Recommended, defaults `'Unknown'`).
7. **Sample Data Request:** **20–50 representative pre-anonymised rows** spanning major APE product families (`Horizontal Autoclave`, `Vertical Autoclave`, `PSG`, `ETO`, `Distillation`) for Stage 3B profiling only (full register export deferred until post-Stage 3B sign-off).
8. **Anonymisation Requirements (`CP-02`, `CP-04`, `ANON-01`, `ANON-02`, `ANON-05`):** Replace customer trading/legal names offline with deterministic `CUST_0001..` consistent with `PM05`; drop all street addresses, PIN codes, phone numbers, emails, GSTIN/PAN, and contact person names; keep coarse `region` and `state_or_country` only; retain cross-walk exclusively inside APE custody; extract **APE entities only** (exclude `APT`, `MAH`, `Auraazion`, `Adyukta Foods`, `Mackea Protech`, `Horus International`).
9. **Open Questions Before Sending (`OPEN`):**
   - `OQ-PM01-1` (`MC-03`): What exact system stores the APE serial/installed-base master and what `YYYY-MM-DD` vs `DD/MM/YYYY` format is used?
   - `OQ-PM01-2` (`MC-02` / `BA-03`): What % of units lack `install_date` or `dispatch_date` in the source register?
   - `OQ-PM01-3` (`MC-02` / `BA-01`): Do actual customer industry categories align with `ref_client_segments` (`PROPOSED`) seeds?
   - `OQ-PM01-4` (`MC-06`): Who is the named Data Owner maintaining the offline `Customer Name <-> CUST_xxxx` cross-walk?

---

## 2. Specification `PM06` (`DS-APE-02` / `SRC-06`) — Service Tickets & Breakdown Log

- **Governing Spec:** [PM06_Service_Tickets_Specification.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM06_Service_Tickets_Specification.md) | Draft Letter: **Template C**
- **Status:** `DRAFT / BLOCKED PENDING MC-02, MC-03, MC-04, MC-06`

1. **Source Purpose:** Captures customer complaints, breakdowns, preventive visits, warranty claims, outage downtime, resolution outcomes, and header service costs to power `MTTR`, `MTBF`, First-Time Fix Rate (`FTFR`), repeat-visit rate, and warranty/service cost analytics (`v_ticket_cost_summary`).
2. **Candidate Source System:** `OPEN — UNKNOWN (MC-02 / MC-03 PENDING)` *(Candidate ERP / Excel / Tally / CRM / digitised paper or WhatsApp tracker per `SRC-06` — no software assumed)*.
3. **Ownership & Authorisation Requirements (`CP-01`, `MC-02`, `MC-04`, `MC-06`):** `OPEN — Provisional Owner Role: APE Service Coordinator / Field Service Lead` *(named individual and offline `Engineer Name <-> ENG_xxx` cross-walk custodian must be confirmed under `MC-06`)*. Requires written `MC-04` Pilot #1 approval, `MC-02` ticketing workflow confirmation, signed `MC-06` release (`Template F`), and PII-scrubbed transfer via the approved internal channel.
4. **Requested Reporting Period:** `12–24 months` preferred historical window *(where available, aligned with `PM01` sample units — exact available start/end dates **`OPEN`** pending `MC-02`/`MC-03`)*.
5. **Required File Format:** `CSV` (UTF-8 preferred) or `.xlsx` *(1 row per `ticket_id` preferred; if source flattens multi-visit or spare-part lines across duplicate `ticket_id` rows, document exact grain)*.
6. **Requested Fields & Rules (`ape_service.service_tickets`, `ref_ticket_types`, `ref_failure_modes`, inline `service_assignments`):**
   - `ticket_id` (`VARCHAR(30)`, **Mandatory PK**, `VR-TKT-01` unique non-blank)
   - `unit_id` (`VARCHAR(30)`, **Mandatory FK** -> `PM01.equipment_master.unit_id`; orphans quarantined into `staging.dq_quarantine` `VR-TKT-02`, never silently dropped)
   - `amc_contract_id` (`VARCHAR(30)`, Optional FK -> `PM05.amc_contracts`)
   - `parent_ticket_id` (`VARCHAR(30)`, Optional self-FK -> `ticket_id`, `parent_ticket_id <> ticket_id` `VR-TKT-07`)
   - `reported_at` (`TIMESTAMPTZ`, **Mandatory**, standard IST `+05:30`; document date-only vs datetime precision)
   - `first_response_at`, `resolved_at` (`TIMESTAMPTZ`, Recommended/Open NULL allowed, `>= reported_at` `VR-TKT-03`)
   - `ticket_type` (`VARCHAR(40)`, Recommended, maps to `ref_ticket_types` fallback `'UNCLASSIFIED'`)
   - `failure_mode` (`VARCHAR(60)`, Recommended, maps to `ref_failure_modes` fallback `'UNCLASSIFIED'`; `EV-027` labels remain `PROPOSED`)
   - `severity` (`VARCHAR(20)`), `ticket_status` (`VARCHAR(30)`), `is_warranty_claim` (`BOOLEAN`)
   - `downtime_hours` (`NUMERIC(8,2)`, Optional, `>= 0`), `first_time_fix_flag` (`BOOLEAN`, Optional), `repeat_visit_flag` (`BOOLEAN`, Optional, default `FALSE`)
   - `travel_cost_inr`, `labour_cost_inr`, `parts_cost_inr` (`NUMERIC(12,2)`, Optional/Where available, `>= 0`, `VR-TKT-08`)
   - `engineer_id` (`VARCHAR(30)`, Mandatory *if tracked inline in `PM06`*, `^ENG_[A-Za-z0-9_-]+$` — no separate `PM11` extraction requested)
   - `resolution_summary` (`TEXT`, Optional — **strict PII scrubbing mandatory**).
7. **Sample Data Request:** **20–50 representative pre-anonymised tickets** spanning breakdowns, warranty claims, preventive maintenance, and open/closed statuses — ideally matching `unit_id`s in the `PM01` sample.
8. **Anonymisation Requirements (`CP-02`, `ANON-01`–`ANON-05`):** Replace every technician/engineer name or employee/payroll code offline with deterministic `ENG_001`, `ENG_002`, ...; scrub customer names, site contact names, 10-digit phone numbers, and `@` emails from `resolution_summary` and raw fault descriptions prior to export (`ANON-04`); include APE tickets only (`CP-04`).
9. **Open Questions Before Sending (`OPEN`):**
   - `OQ-PM06-1` (`MC-02` / `BA-04`): How are fault descriptions categorised and do repeat visits share a `parent_ticket_id` or fixed day window (`BA-05`)?
   - `OQ-PM06-2` (`MC-02` / `MC-03` / `BA-07`): Are summary travel, labour, and parts cost totals stored as header columns inside `PM06`? *(Separate `PM12` spare-parts and `PM11` logs are excluded under Gate 3 absent a separate `SCR`.)*
   - `OQ-PM06-3` (`MC-03`): Are timestamps stored with hour/minute precision or date-only, and what date range of digital ticket history exists?

---

## 3. Specification `PM05` (`DS-APE-03` / `SRC-05`) — AMC Contract Register

- **Governing Spec:** [PM05_AMC_Register_Specification.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM05_AMC_Register_Specification.md) | Draft Letter: **Template D**
- **Status:** `DRAFT / BLOCKED PENDING MC-02, MC-03, MC-04, MC-06`

1. **Source Purpose:** Tracks Annual Maintenance Contracts (`AMC`) per installed unit to calculate active AMC coverage % (`v_equipment_amc_status` deterministic `1:1` grain: `Active > Upcoming > Expired > Unavailable`), renewal pipeline, annual fee revenue vs service cost (`PM20`), and PM-visit compliance.
2. **Candidate Source System:** `OPEN — UNKNOWN (MC-02 / MC-03 PENDING)` *(Candidate Tally / ERP / Excel AMC register per `SRC-05`; prerequisite `MC-02` confirmation of whether formal AMC tracking exists)*.
3. **Ownership & Authorisation Requirements (`CP-01`, `MC-02`, `MC-04`, `MC-06`):** `OPEN — Provisional Owner Role: APE Service / Accounts Lead` *(named individual pending `MC-06`)*. Requires prior `MC-02` confirmation that formal AMCs exist, written `MC-04` mandate, `MC-01` `APE`-only entity filtering, and signed `MC-06` Data Owner release (`Template F`) over the approved secure internal channel.
4. **Requested Reporting Period:** Active contracts + `24 months` prior renewal/expiry history where available *(exact available history **`OPEN`** pending `MC-02`/`MC-03`)*.
5. **Required File Format:** `CSV` (UTF-8 preferred) or `.xlsx` *(1 row per covered contract-unit pair, or clearly documented blanket contract layout if 1 contract covers multiple units)*.
6. **Requested Fields & Rules (`ape_service.amc_contracts`, `ref_amc_contract_types`):**
   - `amc_contract_id` (`VARCHAR(30)`, **Mandatory PK**, non-blank)
   - `unit_id` (`VARCHAR(30)`, **Mandatory FK** -> `PM01.equipment_master.unit_id`, `VR-AMC-01`)
   - `customer_id` (`VARCHAR(30)`, **Mandatory FK** -> `customer_reference.customer_id`, **identical deterministic `CUST_0001..` surrogate mapping as `PM01`**)
   - `contract_type` (`VARCHAR(40)`, Recommended, maps to `PROPOSED` `ref_amc_contract_types`, fallback `'UNCLASSIFIED'`)
   - `start_date`, `end_date` (`DATE`, **Mandatory**, `end_date >= start_date`, `VR-AMC-02`)
   - `annual_fee_inr` (`NUMERIC(12,2)`, Recommended/Where available, `>= 0`, `VR-AMC-03`, clarify GST-exclusive vs inclusive)
   - `entitled_pm_visits` (`SMALLINT`, Optional, `>= 0`)
   - `renewal_status` (`VARCHAR(30)`, Recommended, defaults `'Pending'`, e.g., Active, Pending, Expired, Renewed, Cancelled — verifying cancellation wording for `v_equipment_amc_status` `ISS-3A-06`).
7. **Sample Data Request:** **20–50 representative pre-anonymised contracts** spanning Active, Expired, Pending/Upcoming, Renewed, and Cancelled statuses, aligned with `PM01` units where possible. *(If formal AMCs do not exist at APE per `MC-02`, mark `PM05` `N/A — Confirmed Non-Existent` instead of requesting empty files.)*
8. **Anonymisation Requirements (`CP-02`, `ANON-01`, `ANON-02`, `ANON-05`):** Reuse the exact same offline `CUST_0001..` surrogates from `PM01`; omit customer legal names, addresses, contacts, GSTINs, and bank details; exclude non-APE entities (`CP-04`).
9. **Open Questions Before Sending (`OPEN`):**
   - `OQ-PM05-1` (`MC-02` / `BA-06`): Does APE operate formal AMC contracts, what tiers exist, and is there any post-expiry grace period?
   - `OQ-PM05-2` (`MC-02` / `VR-AMC-03`): Are `annual_fee_inr` figures GST-exclusive or GST-inclusive?
   - `OQ-PM05-3` (`ISS-3A-06`): Are blanket multi-unit AMC agreements issued under one contract ID?

---

## 4. Specification `PM04` (`DS-APE-03` / `SRC-04`) — Warranty Terms & Policy (**Documentary Source Only**)

- **Governing Spec:** [PM04_Warranty_Document_Extraction_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Stage_3B_Specifications/PM04_Warranty_Document_Extraction_Checklist.md) | Draft Letter: **Template E**
- **Status:** `DRAFT / BLOCKED PENDING MC-02, MC-03, MC-04, MC-06`

1. **Source Purpose:** Documentary business-rule source defining contractual warranty duration (`standard_warranty_months`), start-date trigger (`dispatch` vs `install` vs `SAT`), expiry logic, covered cost elements (`parts`, `labour`, `travel`), exclusions (consumables/utilities/third-party service), model variants, and out-of-warranty goodwill overrides feeding `ape_service.warranty_reference` (`NOT` a 20–50 row CSV table request).
2. **Candidate Source System:** `OPEN — UNKNOWN (MC-02 / MC-03 PENDING)` *(Policy PDF/Word manual, standard sales quotation T&Cs boilerplate, or Sales/Service Head approved matrix — storage format unknown)*.
3. **Ownership & Authorisation Requirements (`CP-01`, `MC-02`, `MC-04`, `MC-06`):** `OPEN — Provisional Owner Role: APE Sales Head / Service Leadership` *(named individual pending `MC-06`)*. Requires written `MC-04` Pilot #1 confirmation, `MC-02` policy confirmation, and written `MC-06` policy-document release (`Template F`) with client-specific commercial details redacted.
4. **Requested Reporting Period:** Current active standard policy + historical amendment effective dates (`effective_from` / `effective_to`) where product warranty terms changed (`OPEN`).
5. **Required File Format:** Documentary source (`PDF`, `.docx`, scanned/redacted quotation T&C clauses, or signed written summary table across product families — **not** CSV rows).
6. **Requested Fields & Checklist Items (`ape_service.warranty_reference` & 9 Checklist Attributes):**
   - Document/Policy ID (`warranty_policy_id`), Model variation (`model_type`), Duration (`standard_warranty_months`, DDL `0..120` — log `SCR` if `>120` `BA-08`)
   - Coverage flags (`parts_covered`, `labour_covered`, `travel_covered`, `consumables_excluded`, `BOOLEAN`)
   - Effective dates (`effective_from`, `effective_to`, `active_flag`), `exclusions_summary`, plus documented start-date trigger & end-date formula (`BA-03`) and goodwill claim override rule.
7. **Sample Data Request:** Current standard warranty terms document / boilerplate clauses (or an approved written summary matrix); no row sample required.
8. **Anonymisation Requirements (`CP-02`, `ANON-02`, `ANON-04`):** If warranty boilerplate is drawn from an actual past customer offer/contract, **redact** customer name, site address, commercial value, negotiated discounts, contact details, and signatures prior to sharing.
9. **Open Questions Before Sending (`OPEN`):**
   - `OQ-PM04-1` (`MC-02` / `BA-03`): Does APE warranty run from dispatch, installation, SAT, or whichever-is-earlier dual rule?
   - `OQ-PM04-2` (`MC-02` / `BA-08`): Do any products carry `>120` month warranties or distinct sub-assembly warranties (pressure vessel vs PLC/vacuum pump)?
   - `OQ-PM04-3` (`MC-03`): Are warranty clauses documented in a standalone manual or embedded per-quotation in sales T&Cs?

---

## 5. Gate 3 Explicit Scope Exclusions & Anchor References (`SCR` Required)

Per approved **Gate 3 (Track 1 Service Pilot #1 Only)**:
1. **Approved Scope:** Strictly **`PM01` (Equipment Master)**, **`PM05` (AMC Contract Register)**, **`PM06` (Service Tickets)**, and **`PM04` (Documentary Warranty Terms)**.
2. **Excluded Datasets (Zero Extracts Permitted or Requested Here):**
   - **`M01–M18` (Production / Manufacturing):** Excluded (`OUT_OF_PILOT_EXCLUDED`; no shop-floor work orders, BOM, OEE, or FAT requests).
   - **`I01–I14` (Inventory / Procurement):** Excluded (`OUT_OF_PILOT_EXCLUDED`; no stores stock balances, receipts/issues, reorder levels, or supplier lead-time requests).
   - **`PM12` (Optional Service Spare Parts):** Excluded from this Phase 6 onboarding package *(separate `PM11` logs likewise excluded)*.
3. **Expansion Control:** Any future request covering `M01–M18`, `I01–I14`, `PM12`, or non-APE entities requires a separate formal **Scope Change Request (`SCR`)** via [TEMPLATE_Schema_Change_Request.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/TEMPLATE_Schema_Change_Request.md) and explicit project-owner authorisation.
4. **Preserved Baseline Reference Anchors (Untouched):** [Data_Collection_Execution_Guide.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Execution_Guide.md), [Data_Request_Communication_Templates.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Request_Communication_Templates.md), [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md), [06_Enterprise_Data_Source_Inventory.xlsx](file:///D:/AureoleBI/03_Data_Requirements/06_Enterprise_Data_Source_Inventory.xlsx).
