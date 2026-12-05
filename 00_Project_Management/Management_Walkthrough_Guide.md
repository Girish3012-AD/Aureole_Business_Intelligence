> Snapshot as of 2026-12-02. Current state: see Project_Status.md.

# Aureole Group BI & Data Science Initiative — Management Walkthrough Guide

- **Document Purpose:** Executive walkthrough briefing explaining the Aureole BI initiative, Stage 3A technical achievement, active blockers, the six management decisions required (`MC-01`–`MC-06`), and the phased path to authorised Stage 3B onboarding.
- **Target Entity (Proposed Pilot #1):** Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE)
- **Date:** `2026-12-02`
- **Current Stage 3A Status:** **`COMPLETE`** — Technical database architecture validated cleanly on PostgreSQL `16.14` (`aureole_ape_dev` / `ape_service`; `ISS-3A-03` = `PASS / CLOSED`).
- **Current Stage 3B Status:** **`BLOCKED`** *(Pending `MC-01`–`MC-06` responses, written Data Owner authorisation, and pre-anonymised source inputs)*

> [!IMPORTANT]
> **Governance & Fact Integrity Note:** Public research confirms APE's product portfolio and corporate profile (`company-register.md`), and Stage 3A proves that the database architecture runs reliably on PostgreSQL `16.14`. However, **operational workflows remain unconfirmed by management**, **zero company data has been extracted**, and **technical database validation does NOT constitute proof of operational business results**.

---

## A. Business Purpose

### What Aureole BI Is Intended to Achieve
Aureole Group leadership and technical stakeholders can establish a reliable, governed Business Intelligence and analytics foundation starting with a single focused pilot (**Aureole Process Equipment Pvt. Ltd. — Service Operations, Warranty & AMC Analytics**) before any broader group rollout.

### Why Structured Business Data Matters
In industrial manufacturing (`Autoclaves`, `Pure Steam Generators`, `ETO Sterilizers`, `Distillation Plants`), service records, warranty terms, AMC agreements, and spare-parts records often live across separate spreadsheets, accounting software (`Tally`/ERP), paper service slips, or policy documents. When records are unlinked or formatted inconsistently, leadership cannot easily see fleet service load, repeat breakdown patterns, warranty vs. billable costs, or AMC renewal exposure without manual compilation.

### How Operational Records Can Support Management Decisions
Subject to management confirmation of actual company processes (`MC-02`), structured operational records can help answer management questions such as:
- **Installed Fleet Visibility:** How many units are installed by product family, control system (`PLC`/`Microprocessor`), region, and lifecycle status?
- **Service Responsiveness:** What are typical response times, resolution durations (`MTTR`), and first-time fix performance across equipment models?
- **Warranty & Cost Transparency:** What portion of servicing cost arises within warranty periods (`parts`, `labour`, `travel`) vs. outside warranty?
- **AMC Coverage & Renewal Pipeline:** What share of installed equipment holds active coverage (`Active` vs. `Upcoming` vs. `Expired`), and how do contract fees compare against servicing costs?

*(All KPIs above are proposed analytical candidates to be validated against genuine company processes in Stage 3B — not claimed as confirmed company problems today.)*

### Path from Data Collection to Validated Dashboards
1. **Management Confirmation & Authorisation (`MC-01`–`MC-06`):** Confirm legal entity boundaries, operational rules, systems, pilot mandate, Sponsor, and Data Owner.
2. **Stage 3B Controlled Sample Onboarding:** Collect small, pre-anonymised extracts (`20–50` rows for `PM01`, `PM06`, `PM05`, plus documentary policy `PM04`) to test mappings, data quality, and business rules in an isolated dev environment.
3. **Stage 4–5 Pipeline & Dashboards:** Only after Stage 3B business sign-off, build repeatable ETL pipelines and validated management dashboards.

### What Is Technically Ready vs. What Needs Business Decisions
- **Technically Ready (Workstream A):** Validated PostgreSQL `16.14` schema (`ape_service`), 130-column Data Dictionary & Source-to-Target mapping framework, validation test suite, governance/anonymisation protocol, and Stage 3B onboarding workflow.
- **Pending Management Decisions & Authorisation (Workstream B):** Entity boundaries (`MC-01`), AMC/service definitions (`MC-02`), source software inventory (`MC-03`), Pilot #1 mandate (`MC-04`), Sponsor appointment (`MC-05`), and written Data Owner permission to share pre-anonymised samples (`MC-06`).

---

## B. Current Project Achievement (Stage 3A Technical Closure)

Stage 3A has delivered and runtime-tested the technical database blueprint in an isolated development database (`aureole_ape_dev`, schema `ape_service`) on **PostgreSQL `16.14`**:

- **14 Tables & 130 Columns Verified:** `5` extensible reference lookup tables (safe for custom APE categories without schema redesign) + `9` operational/master tables covering customers (`anonymised`), installed units, warranty policies, AMC contracts, engineers (`anonymised`), service tickets, visit assignments, and spare parts.
- **16 Foreign Keys & Privacy Constraints:** Enforce valid links between equipment, tickets, AMC contracts, and spare parts, while rejecting raw customer/engineer PII at database entry (`^CUST_*`, `^ENG_*`).
- **15 Reporting Indexes, 2 Views & 4 Triggers:** Pre-built `v_equipment_amc_status` (clean 1-row-per-unit AMC summary) and `v_ticket_cost_summary` (prevents travel/parts double-counting), plus automatic timestamp tracking (`updated_at`).
- **17/17 Validation Test Groups Passed (`0` Errors):** Tested schema creation, idempotent re-runs, invalid-data rejection, date boundaries, trigger updates, views, and security privileges cleanly on PostgreSQL `16.14`, then stopped the temporary dev container safely.

> [!NOTE]
> **Management Interpretation:** This result proves the database structure works reliably as software. It is **technical validation only** — it uses small test fixtures inside `BEGIN..ROLLBACK` transactions and does **not** prove operational business value until tested on authorised APE data in Stage 3B.

---

## C. Current Blockers (Why Stage 3B Cannot Start Today)

Stage 3B remains strictly **`BLOCKED`** for five concrete governance and operational reasons:

1. **Six Management Confirmations Are Open (`MC-01`–`MC-06`):** Key facts (such as whether APE runs a formal AMC programme or how ERP/Tally exports are structured) are still unconfirmed.
2. **Authorised Data Access Is Outstanding:** Zero real company exports or warranty policy documents have been authorised or delivered (`0` files received).
3. **Data Ownership & Permissions Must Be Formalised (`CP-01` / `MC-06`):** Extracting company files without written Data Owner approval violates project governance.
4. **Privacy & Anonymisation Must Be Agreed (`CP-02`):** Offline masking (`CUST_0001`, `ENG_001`) and mapping-key custody rules must be agreed so no confidential client or employee PII leaves APE systems.
5. **Production / Shared Role Hardening Is Pending (`REM-TECH-01`):** Technical testing used a local dev admin role; least-privilege read/write/BI PostgreSQL roles must be configured before shared or production deployment.

**Risks of Starting Ingestion Prematurely:** Bypassing these gates risks exposing confidential client identities, distorting equipment/cost KPIs with wrong definitions, loading duplicate/unlinked records without an approved quarantine rule, or pulling records from non-APE entities (`MC-01`).

---

## D. Management Decisions Required (`MC-01` to `MC-06`)

All definitions below follow [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md) and remain **`PENDING MANAGEMENT RESPONSE`**:

### `MC-01` — Entity Ownership & Group Boundaries
- **Decision Required:** Confirm which legal entities belong to Aureole Group analytics scope (clarifying Adyukta Foods, Mackea Protech, Horus International) and whether each entity's data must stay strictly segregated (`CP-04`).
- **Why It Matters:** Prevents mixing non-group or legally separate entity financials/operations with APE data.
- **Suggested Role to Answer:** Group Managing Director / Company Secretary *(name to be confirmed)*.
- **Evidence Required:** Written/signed entity boundary list confirming included vs. excluded legal entities.
- **Management Response:** `[PENDING MANAGEMENT RESPONSE — Record exact decision here]`
- **Status:** **`PENDING MANAGEMENT RESPONSE`**

### `MC-02` — APE AMC Programme & Service Workflow
- **Decision Required:** Confirm whether APE runs a formal AMC programme (contract tiers, cancellation/grace-period rules), how service calls/repeats/warranty claims/spare parts/costs are tracked, and whether PLC cycle logs exist internally.
- **Why It Matters:** Locks down `amc_contracts`, `v_equipment_amc_status`, `v_ticket_cost_summary`, `ref_*` categories, and `install_date` / `repeat_visit` KPI rules (`BA-01`–`BA-08`).
- **Suggested Role to Answer:** APE Operations Head / Service Head *(name to be confirmed)*.
- **Evidence Required:** Written workflow answers + review of `PROPOSED` category lists + authorised `PM04`/`PM05`/`PM06` sample release.
- **Management Response:** `[PENDING MANAGEMENT RESPONSE — Record exact decision here]`
- **Status:** **`PENDING MANAGEMENT RESPONSE`**

### `MC-03` — Accounting, ERP & Operational Systems
- **Decision Required:** Identify exact software/systems (`TallyPrime`, SAP B1, Busy, Zoho, Excel, CRM, paper slips) used at APE (and secondary entities `APT`, `MAH`, `Auraazion`) for installed base, service logs, spares, and AMC invoicing.
- **Why It Matters:** Determines exact export formats (`CSV`/`XLSX`/PDF), source-to-target column mappings, and Stage 4 ETL connectors.
- **Suggested Role to Answer:** Group Finance / Accounts Lead / IT Lead *(name to be confirmed)*.
- **Evidence Required:** Written inventory mapping each dataset (`PM01`–`PM12`) to its source software and export capability.
- **Management Response:** `[PENDING MANAGEMENT RESPONSE — Record exact decision here]`
- **Status:** **`PENDING MANAGEMENT RESPONSE`**

### `MC-04` — Formal Confirmation of APE as Pilot #1
- **Decision Required:** Formally approve **APE Service Operations Analytics** as Pilot #1 and confirm priority KPIs (fleet visibility, MTTR, MTBF, FTFR, repeat-visit rate, warranty cost, AMC coverage).
- **Why It Matters:** Grants official mandate for operational staff and data owners to allocate time to sample extraction and Stage 3B review.
- **Suggested Role to Answer:** Group Managing Director / APE Leadership *(Dr. Kiran Chhagan Badgujar is listed as MD in public registry `CR-01`; formal pilot charter sign-off still pending)*.
- **Evidence Required:** Signed pilot approval email / meeting minutes / charter sign-off.
- **Management Response:** `[PENDING MANAGEMENT RESPONSE — Record exact decision here]`
- **Status:** **`PENDING MANAGEMENT RESPONSE`**

### `MC-05` — Internal Management Sponsor Identification
- **Decision Required:** Name the accountable internal Management Sponsor overseeing scope decisions, Schema Change Requests (`SCR`), and Stage 7 pilot evaluation.
- **Why It Matters:** Establishes an escalation authority to resolve cross-departmental blockers and approve business-definition changes.
- **Suggested Role to Answer:** Group Managing Director *(name to be confirmed)*.
- **Evidence Required:** Written appointment naming the Management Sponsor and escalation route.
- **Management Response:** `[PENDING MANAGEMENT RESPONSE — Record exact decision here]`
- **Status:** **`PENDING MANAGEMENT RESPONSE`**

### `MC-06` — Authorised Data Owner & Anonymised Extraction Authority
- **Decision Required:** Name the authorised Data Owner(s) for `PM01`, `PM06`, `PM05`, `PM04` (plus optional `PM11`/`PM12`) and approve pre-anonymised extraction (`CUST_0001`, `ENG_001`) via an approved transfer channel (`CP-01`, `CP-02`).
- **Why It Matters:** Mandatory legal/privacy gate (`CP-01`–`CP-04`); **zero Stage 3B collection or profiling can start without it**.
- **Suggested Role to Answer:** Group Managing Director / Legal / APE Operations Head *(name to be confirmed)*.
- **Evidence Required:** Signed Data Owner release + confirmation of offline anonymisation & custody of the client/engineer cross-walk key.
- **Management Response:** `[PENDING MANAGEMENT RESPONSE — Record exact decision here]`
- **Status:** **`PENDING MANAGEMENT RESPONSE`**

---

## E. Meeting Agenda & Execution Sequence Overview

- **Walkthrough Meeting Structure:** Follow the timed 40-minute agenda in [Management_Meeting_Agenda.md](file:///D:/AureoleBI/00_Project_Management/Management_Meeting_Agenda.md).
- **Stakeholder Roles:** Review proposed role assignments in [Stakeholder_Responsibility_Matrix.md](file:///D:/AureoleBI/00_Project_Management/Stakeholder_Responsibility_Matrix.md).
- **Operational Tracking & Next Phases (`Phases 1–6`):** Log every decision, source delivery, 10-point entry gate, and follow-up action in [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx) and follow [Data_Collection_Execution_Guide.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Execution_Guide.md).
