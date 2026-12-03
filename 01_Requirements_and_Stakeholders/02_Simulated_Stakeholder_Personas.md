# 02 — Aureole Process Equipment (APE): Simulated Stakeholder Personas

- **Document ID:** `02` (Batch 1 Requirements Baseline)
- **Status:** **`HYPOTHETICAL / SIMULATED PERSONAS (E4) — FOR REQUIREMENTS MODELLING ONLY`**
- **Scope:** Track 1 Authoritative APE Service Operations Pilot (`ape_service`)
- **Date:** `2026-12-02`

> [!CAUTION]
> **Mandatory Epistemic Notice (`E4` vs `E1`/`E2`/`E5`):** None of the personas below represent actual interviews or confirmed employee assignments. Real operational names, department structures, and individual priorities remain **`E5` (`UNKNOWN — PENDING MANAGEMENT CONFIRMATION`)** (`DEC-019`). Personas use **functional role identifiers only** — zero employee names are invented. *(Public registry `E1` confirms Dr. Kiran Chhagan Badgujar is Group/APE MD; all operational stakeholder identities remain unconfirmed `E5`.)*

---

## Persona Directory Overview (`E4` Hypothetical Roles Mapped to Proposed Matrix)

Traceability basis: [Stakeholder_Responsibility_Matrix.md](file:///D:/AureoleBI/00_Project_Management/Stakeholder_Responsibility_Matrix.md), [Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md), and [03_Simulated_Stakeholder_Consultation_Records.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/03_Simulated_Stakeholder_Consultation_Records.md).

| Persona ID | Hypothetical Role Title | Mapped Proposed Responsibility Role | Linked Simulated Session (`03`) | Primary Domains & Confirmations | Validation Status |
|---|---|---|---|---|---|
| **`SIM-P01`** | **Hypothetical Group Executive Approver / Sponsor Persona** | Management Sponsor (`MC-04`, `MC-05`, `MC-01`) | `SIM-INT-01` | Entity scope (`CP-04`), pilot ROI governance, NDA protection | `E4 (Hypothetical — Pending MC-01/04/05)` |
| **`SIM-P02`** | **Hypothetical APE Operations & Service Head Persona** | Business / Process Owner & Service Oversight (`MC-02`) | `SIM-INT-02` | Fleet reliability (`MTBF`, `MTTR`, `FTFR`), repeat visits, engineer utilisation | `E4 (Hypothetical — Pending MC-02/06)` |
| **`SIM-P03`** | **Hypothetical Finance, Accounts & AMC Contracts Lead Persona** | AMC & Finance Representative (`MC-03`, `PM05`) | `SIM-INT-03` | AMC contract fee vs. servicing margin, cost reconciliation, ERP extracts | `E4 (Hypothetical — Pending MC-02/03)` |
| **`SIM-P04`** | **Hypothetical Field Service Coordinator Persona** | Operational Representative / Service Data Owner Candidate (`PM06`, `PM11`, `PM12`) | `SIM-INT-04` | Ticket triage, dispatch visits, orphan serials, spare-part consumption | `E4 (Hypothetical — Pending MC-02/06)` |
| **`SIM-P05`** | **Hypothetical Sales Operations & Quality / Policy Lead Persona** | Equipment Data Owner / Warranty Policy Candidate (`PM01`, `PM04`) | `SIM-INT-05` | Dispatch/install/SAT dates, model specs, warranty triggers & exclusions | `E4 (Hypothetical — Pending MC-02/06)` |
| **`SIM-P06`** | **Hypothetical IT / Systems & Governance Custody Lead Persona** | IT/DBA & Governance Support (`MC-03`, `MC-06`, `CP-01`–`04`) | `SIM-INT-06` | Source export feasibility, `CUST_*`/`ENG_*` key custody, PostgreSQL least-privilege roles | `E4 (Hypothetical — Pending MC-03/06 & REM-TECH-01)` |

---

## 1. `SIM-P01` — Hypothetical Group Executive Approver / Management Sponsor Persona
- **Epistemic Label:** **`E4` (`HYPOTHETICAL PERSONA — NO REAL INTERVIEW CONDUCTED`)**
- **`E1`/`E2` Anchor:** Public records verify Aureole Group spans commercial entities (`APE`, `APT`, `MAH`, `Auraazion`) alongside non-commercial/unconfirmed listings (`CR-05`–`CR-07`), with APE recommended as Pilot #1 (`DEC-001`, `CP-04`).
- **`E4` Simulated Profile & Objectives:** Likely prioritises executive visibility into post-sale customer satisfaction, warranty cost leakage, and AMC recurring revenue potential without exposing named pharmaceutical clients (`EV-008` NDA sensitivity) or distracting Sinnar plant staff with large IT projects.
- **`E4` Simulated BI Expectations:** Concise executive exception view (warranty vs. billable trend, top fault drivers, AMC coverage rate) strictly scoped to confirmed legal entities (`APE` first before considering Phase 2 `APT`/`MAH`).
- **`E4` Simulated Concerns:** Fear of scope creep across Adyukta/unconfirmed entities, staff effort diverted to manual data cleanup, and inadvertent leakage of client lists or commercial margins.
- **`E5` Unknowns Pending Real Confirmation:** Exact pilot mandate (`MC-04`), named internal Sponsor (`MC-05`), and legal entity boundary ruling (`MC-01`).

---

## 2. `SIM-P02` — Hypothetical APE Operations & Service Head Persona
- **Epistemic Label:** **`E4` (`HYPOTHETICAL PERSONA — NO REAL INTERVIEW CONDUCTED`)**
- **`E1`/`E2` Anchor:** APE manufactures custom sterile process equipment (`Autoclaves`, `Pure Steam Generators`, `ETO Sterilizers`, `Distillation Plants`, `EV-005`–`EV-007`) requiring cGMP/BPE/21 CFR Part 11 reliability (`opportunity-matrix.md` `OPP-02`, `OPP-05`).
- **`E4` Simulated Profile & Objectives:** Likely wants actionable visibility into which product families and models drive repeated breakdowns, slow response/resolution times (`MTTR`), and recurring travel cost — separating genuine equipment defects from client utility issues (steam/raw water/power) or operator error.
- **`E4` Simulated BI Expectations:** Model/product-family Pareto failure breakdown, repeat-visit hotspot detection within defined day windows, First-Time Fix Rate (`FTFR`), and installed fleet denominator accuracy (including units whose historic installation dates were never recorded).
- **`E4` Simulated Concerns:** Fair measurement of engineers (avoiding misleading metrics if multi-visit tickets flatten into one row or uncommissioned dispatch units skew equipment age).
- **`E5` Unknowns Pending Real Confirmation:** Formal service ticket workflow (`MC-02`); proposed pilot KPI definitions (`MC-04`, noting `MTBF` is unconfirmed and requires business agreement on qualifying failure events, equipment operating period, treatment of repaired/replaced/repeated failures, and operating hours vs. calendar time); internal repeat-visit/FTFR rules (`BA-05`); failure taxonomy validity (`BA-04`); and whether PLC logs (`PM14`) exist internally (`GAP-009`).

---

## 3. `SIM-P03` — Hypothetical Finance, Accounts & AMC Contracts Lead Persona
- **Epistemic Label:** **`E4` (`HYPOTHETICAL PERSONA — NO REAL INTERVIEW CONDUCTED`)**
- **`E1`/`E2` Anchor:** Stage 2 catalogues distinct unconfirmed feeds — Sales Register (`F01`), AMC Records (`PM05`), Spare Parts Usage (`PM12`), and underlying ERP/accounting software & export capabilities (`T01`–`T07`, `MC-03`) — while Stage 3A resolved dual cost storage risks via `v_ticket_cost_summary` (`ISS-3A-04`) and AMC ranking via `v_equipment_amc_status` (`ISS-3A-06`).
- **`E4` Simulated Profile & Objectives:** Likely focuses on reconciling service costs (`travel`, `TA/DA allowance`, `labour`, `spare parts`) cleanly without double-counting accounting vouchers against field slips, validating whether AMC fees cover servicing cost, and tracking expiring contracts cleanly.
- **`E4` Simulated BI Expectations:** Audit-ready cost traceability distinguishing summary ticket costs vs. itemized travel/parts receipts (`travel_cost_variance_inr`, `parts_cost_variance_inr`), clear GST-exclusive commercial comparability, and upcoming AMC renewal pipeline (`30/60/90` day expiry window).
- **`E4` Simulated Concerns:** Confidentiality of annual fees and part purchase rates (`CP-01`, `CP-02`), mismatched contract renewals causing false "Active" statuses, and double-counting expenses entered in two places.
- **`E5` Unknowns Pending Real Confirmation:** Exact accounting/ERP package used (`MC-03`), existence & structure of formal AMC contracts (`MC-02` / `BA-06`), and header-vs-line costing practice (`BA-07`).

---

## 4. `SIM-P04` — Hypothetical Field Service Coordinator Persona
- **Epistemic Label:** **`E4` (`HYPOTHETICAL PERSONA — NO REAL INTERVIEW CONDUCTED`)**
- **`E1`/`E2` Anchor:** `PM06` (`DS-APE-02`), `PM11` (`DS-APE-04`), and `PM12` (`DS-APE-05`) are documented pilot datasets with known linkage risks (`GAP-004`, `GAP-010`: orphan `unit_id` records and missing engineer/date consistency).
- **`E4` Simulated Profile & Objectives:** Likely manages daily breakdown calls, engineer dispatches, spare-part requisitions, and closure notes across regional sites (`West`, client zones). Needs simple export formats (`CSV`/`Excel`) and minimal manual rework during sample extraction.
- **`E4` Simulated BI Expectations:** Automatic handling of messy date strings, free-text fault logs mapped safely without crashing ingestion (`'UNCLASSIFIED'` fallback), and clear quarantine exception lists showing which tickets failed to match a valid equipment serial number so coordinators can fix them.
- **`E4` Simulated Concerns:** Legacy calls logged without standard unit serial numbers or missing close timestamps crashing pipelines; exposing technician personal phone numbers or names (`ENG_001` masking needed).
- **`E5` Unknowns Pending Real Confirmation:** Whether tickets live in ERP, Excel, paper registers, or messaging logs (`MC-02` / `MC-03`), and whether engineer TA/DA (`PM11`) and spares (`PM12`) sit inside `PM06` or separate sheets.

---

## 5. `SIM-P05` — Hypothetical Sales Operations & Policy / Quality Lead Persona
- **Epistemic Label:** **`E4` (`HYPOTHETICAL PERSONA — NO REAL INTERVIEW CONDUCTED`)**
- **`E1`/`E2` Anchor:** Stage 1 confirms dispatched units go through FAT at Sinnar MIDC followed by installation & SAT at client pharma plants (`opportunity-matrix.md`), and `PM04` captures documentary warranty terms (`warranty_reference`).
- **`E4` Simulated Profile & Objectives:** Likely tracks equipment dispatch milestones (`PM01`), customer sectors (`Pharma`, `Biotech`, `Hospital`, etc.), and commercial warranty terms (`PM04`) — wanting clear distinction between free-of-cost warranty obligations vs. excluded consumables (`gaskets`, wear items) and post-warranty chargeable service.
- **`E4` Simulated BI Expectations:** Support for units dispatched through OEM/dealers where exact site `install_date` was never confirmed (`NULL install_date` retained cleanly per `DEC-009`), versioned warranty policies (`effective_from`/`effective_to`), and accurate flagging of out-of-warranty claims approved as goodwill exceptions.
- **`E4` Simulated Concerns:** Misrepresenting historical warranty clauses under newer terms, dropping uncommissioned machines from total fleet counts, or leaking customer-specific commercial terms if sample quotation clauses are shared.
- **`E5` Unknowns Pending Real Confirmation:** Actual storage format of `PM04` warranty terms (`PDF`/Word/contract clauses), contractual warranty start trigger (`dispatch` vs `install` vs `SAT`, `BA-03`), and duration upper bounds (`BA-08`).

---

## 6. `SIM-P06` — Hypothetical IT / Systems & Data Governance Custody Lead Persona
- **Epistemic Label:** **`E4` (`HYPOTHETICAL PERSONA — NO REAL INTERVIEW CONDUCTED`)**
- **`E1`/`E2` Anchor:** [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md) (`CP-01`–`CP-04`, `ANON-01`–`ANON-05`) and [Remaining_Work_Register.md](file:///D:/AureoleBI/00_Project_Management/Remaining_Work_Register.md) (`REM-TECH-01`: least-privilege `ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader` roles) remain open technical/governance prerequisites.
- **`E4` Simulated Profile & Objectives:** Likely protects network/ERP access, guarantees internal cross-walk keys (`customer_name <-> CUST_xxxx`, `engineer_name <-> ENG_xxx`) never leave internal company folders, enforces approved transfer channels (no personal email or public Git), and enforces strict PostgreSQL role boundaries before shared BI deployment.
- **`E4` Simulated BI Expectations:** Zero-PII database validation (`^CUST_[A-Za-z0-9_-]+$`, `^ENG_[A-Za-z0-9_-]+$`), immutable `SHA-256` receipt logging, deterministic batch rollback/reprocessing without loosening constraints, and clean role isolation.
- **`E4` Simulated Concerns:** Sharing raw exports containing embedded emails/phones in free text (`ANON-04`), accidental mixing with Track 2 synthetic data (`DEC-016`), or running shared ETL under superuser credentials (`REM-TECH-01`).
- **`E5` Unknowns Pending Real Confirmation:** Designated Data Owner(s) (`MC-06`), actual IT infrastructure/export tooling (`MC-03`), and approved company transfer channel.
