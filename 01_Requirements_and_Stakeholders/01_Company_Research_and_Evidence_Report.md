# 01 — Aureole Group BI Initiative: Company Research and Evidence Report

- **Document ID:** `01` (Batch 1 Requirements Baseline)
- **Target Scope:** Track 1 — Authoritative Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE) Pilot Initiative
- **Baseline Commit / Date:** `1b9e292490c1203f68a3bd60d6650d8e2ebd2d7e` | `2026-12-02`
- **Track Separation:** Track 1 Only (`AureoleBI_Project_Handover/` Track 2 synthetic packaging data & illustrative ROI figures are strictly excluded as company evidence per `DEC-016`).

---

## 1. E1–E5 Evidence Classification Key

Every claim, technical fact, requirement, and open gap in this document is explicitly tagged using the authoritative E1–E5 scale:

| Code | Classification Definition | Usage Rule |
|---|---|---|
| **`E1`** | **Independently verified public evidence** | Verified from official corporate websites (`OW`), MCA/Zauba Corp/trademark public registries (`PUB-REG`), or third-party industrial directories (`PUB-3P`). Website marketing self-claims (client lists, installation counts, sector claims) are further qualified as `E1 (Preliminary Website Claim)` per [evidence-register.md](file:///D:/AureoleBI/docs/registers/evidence-register.md). |
| **`E2`** | **Evidence from existing project files, repository documentation, database schema, Data Dictionary, governance records, and technical validation** | Directly observed in `Database_Schema.sql` (`v2.0`), `Data_Dictionary.xlsx`, `Database_ERD.mmd`, `Management_Confirmation_Request.md`, `Project_Status.md`, `Decision_Log.md`, `PostgreSQL_16_Validation_Report.md`, and Stage 1–3B repository files. |
| **`E3`** | **Reasonable business inference based on `E1`/`E2` evidence** | Analytical deductions derived logically from verified product complexity and domain standards (e.g., inferred value-chain steps in `opportunity-matrix.md` and candidate failure modes `EV-027`). Requires empirical verification in Stage 3B. |
| **`E4`** | **Simulated stakeholder requirements, expectations, decisions, and hypothetical consultation outcomes** | Used strictly in Deliverables `02`, `03`, and `16` — never presented as verified Aureole company facts or actual interviews (`0` simulated items treated as `E1`/`E2`). |
| **`E5`** | **Unknown information requiring actual company or management confirmation** | Missing company data, unconfirmed internal software/workflows, unconfirmed ownership boundaries (`MC-01`–`MC-06`), missing Stage 1 original artifacts, and unreceived internal extracts across the full documented catalogue (`PM01`–`PM20` in `data-inventory.md`, plus `F01`–`F15`, `S01`–`S12`, `I01`–`I14`, `M01`–`M18`, `G01`–`G09`, `T01`–`T15`). Candidate Stage 3B pilot scoping focuses on priority requests `PM01`, `PM04`–`PM06`, and optional `PM11`–`PM12` — none of which (`0` datasets) are approved or received. |

---

## 2. Executive Corporate & Entity Profile (`E1` & `E5`)

### 2.1 Primary Pilot Focus Entity — Aureole Process Equipment Pvt. Ltd. (`CR-01` / APE)
| Attribute | Documented Finding | Source / Ref | Evidence Class | Validation / Notes |
|---|---|---|---|---|
| **Legal Entity Name** | Aureole Process Equipment Pvt. Ltd. | `OW`: `aureoleproequip.com` (`CR-01`) | **`E1`** | Verified |
| **Year Established** | `2005` | `OW` (`EV-001`) | **`E1`** | Verified |
| **Head Office** | Infinity Square Building, Waliv Road, Golani Naka, Vasai East, Palghar, MH – 401208 | `PUB-3P: justdial` (`EV-004`); fuller street address consolidated in `CR-01` | **`E1`** (`PUB-3P` / `CR-01` Note) | `EV-004` independent public source is third-party directory (`PUB-3P: justdial`, not conclusive legal-entity proof); `company-register.md` (`CR-01`) consolidates full street text while `Company_and_Group_Research.md` flags direct address verification with APE |
| **Manufacturing Plant** | `W-10/B-33`, Malegaon MIDC, Sinnar, Nashik, MH – 422113 | `OW` + `PUB-3P` (`EV-003`) | **`E1`** | Verified |
| **Managing Director** | Dr. Kiran Chhagan Badgujar | `OW` + `PUB-REG` (`EV-013`, `CR-01`) | **`E1`** | Verified |
| **Quality & Compliance Standards** | `ISO 9001:2015`, `ASME`, `BPE`, `cGMP`, `21 CFR Part 11` | `OW` + `PUB-3P` (`CR-01`, `EV-006`, `EV-007`) | **`E1`** | Verified website/directory technical specs |
| **Verified Product Portfolio (11 Variants / Families)** | Vertical Autoclaves (Swing, Wing Nut, Single Lever), Horizontal Autoclaves (Cylindrical, Rectangular, Sliding), Table-Top Autoclaves, High-Speed/High-Pressure Autoclaves, Steam Sterilizer cum Bung Processor, Superheated Water Spray Sterilizers, ETO Sterilizers, Pure Steam Generators (FINN-AQUA design, SS316/316L, Tri-Clamp, PLC), Multi-Column Distillation Plants, Fermenters / Bioreactors, PLC / Microprocessor Control Panels (`21 CFR Part 11`) | `OW`: `all-products.html`, `pure-steam-generator.html` (`EV-005`, `EV-006`, `EV-007`, `CR-01`) | **`E1`** | Verified public catalogue |
| **Installed Base Claims** | `"2,000+ units sold; 1,422+ installations; 558+ clients"`; exports claimed `"15+ countries"` | `OW` (`EV-002`, `EV-010`) | **`E1` (Preliminary Website Claim)** | Website self-claims only; actual unit counts require `PM01` (`GAP-004`, `E5`) |
| **Listed Client & Sector Claims** | Named clients listed: Sun Pharma, Cipla, Dr. Reddy's, Divi's, Aurobindo, Torrent, Zydus, Piramal, Apollo, NCCS, NIAB, Microbax, Indovax. Listed sectors: Pharma, Biotech, Hospital, Research, Chemical, Oil & Gas, Marine, Textile, Construction | `OW` (`EV-008`, `EV-009`, `CR-01`) | **`E1` (Preliminary Website Claim)** | Do **not** assume website sector tags apply uniformly to every installed unit (`ISS-3A-02`, `DEC-008`) |
| **AMC Programme, Service Workflow, ERP/CRM Software** | Existence of formal AMC tiers, internal service-call tools (ERP/Excel/Tally/paper), warranty policy documents, spare-parts logs, annual revenue, and headcount | `GAP-005`, `GAP-006`, `GAP-010`, `GAP-011`, `MC-02`, `MC-03` | **`E5`** | Unknown — requires internal management confirmation |

### 2.2 Aureole Group Entities & Boundary Discrepancies (`CR-02` to `CR-07`)
| Entity ID | Entity Name | Public Evidence & Governance Status | Evidence Class | Pilot #1 Scope Status (`E2` / `DEC-002` / `CP-04`) |
|---|---|---|---|---|
| **`CR-02`** | **Aureole Pharma Tech Pvt. Ltd. (`APT`)** | `aureolepharmatech.com`; Sinnar MIDC; Director: Dr. Kiran Chhagan Badgujar; `ISO 9001:2015`, `ZED Gold`; stability/humidity/photostability chambers, cold rooms, ULT freezers, BOD incubators, ovens, cleanroom furniture (`EV-015`–`EV-017`) | **`E1`** | **Excluded from Pilot #1** (Secondary Phase 2 / Stage 9 candidate; internal ERP unknown `E5`) |
| **`CR-03`** | **Mack Auraa Healthcare Pvt. Ltd. (`MAH`)** | Incorporated Nov 2014 (ROC Mumbai); `B-159` MIDC Malegaon, Sinnar; Director: Kiran Chhagan Badgujar; veterinary/animal healthcare products (`EV-018`–`EV-021`) | **`E1`** | **Excluded from Pilot #1** (Secondary Phase 2 / Stage 9 candidate; export scale preliminary `E1` / internal ERP `E5`) |
| **`CR-04`** | **Auraazion Lifesciences LLP** | Incorporated Apr 26, 2024; Nashik; Partners: K. Badgujar & S. Badgujar (`EV-022`); active product/service scope unclear (`GAP-008`) | **`E1` (Reg) / `E5` (Ops)** | **Deferred** until operational role clarified |
| **`CR-05`** | **Adyukta Foods** | Listed on `aureolegroup.com`, **but** sole proprietor trademark record shows **Vishal Satish Surve**, Ulhasnagar, Thane (FMCG wellness/dry fruits/MakPuff, `EV-023`, `EV-024`) | **`E1` (Discrepancy)** | **STRICTLY EXCLUDED / ON HOLD** pending `MC-01` (`CP-04`, `GAP-001`) |
| **`CR-06`** | Non-Commercial Group Listings (6) | Adityam Foundation, Adityam TV Marathi, Swapnkiran Resort, Tourific Travel Services, Adityam Creations, Adityam Gold (`EV-012`) | **`E1`** | **Out of Commercial BI Scope** |
| **`CR-07`** | **Mackea Protech Pvt. Ltd. (`MKP`)**, **Horus International Pvt. Ltd. (`HRS`)**, Adyukta Alliance Pvt. Ltd. | `MKP` (Jun 2022, Sinnar, cleanroom NIC 291, `EV-025`) and `HRS` (2025, `CIN U10801MH2025PTC449065`, B-85 Sinnar, `EV-026`) verified in public registries **but absent from `aureolegroup.com`**; Adyukta Alliance unconfirmed (`CR-07`) | **`E1` (Registry Gap)** | **STRICTLY EXCLUDED / ON HOLD** pending `MC-01` (`GAP-002`, `GAP-003`) |

---

## 3. Domain Process Inferences & Opportunity Basis (`E3`)

Based strictly on `E1` technical product specs and `E2` repository Stage 1–2 analysis ([opportunity-matrix.md](file:///D:/AureoleBI/docs/analysis/opportunity-matrix.md), [evidence-register.md](file:///D:/AureoleBI/docs/registers/evidence-register.md)):
1. **Inferred APE Value Chain (`E3`):** `Enquiry/Sales Order -> Engineering Design (custom sterilizer/PSG specs) -> Procurement (SS316L, valves, gaskets, PLC) -> Fabrication & Assembly (Sinnar MIDC) -> QC & cGMP/BPE Validation -> FAT -> Dispatch & Installation -> SAT & Commissioning -> Post-Sale Service / Warranty / AMC`. Actual post-sale internal recording workflows remain unconfirmed (`E5` / `MC-02`).
2. **Candidate Analytical Drivers (`E3`):** Sterilizers, autoclaves, and Pure Steam Generators are mission-critical pharmaceutical/hospital utilities (`E1` `EV-006`–`EV-008`), so unplanned asset downtime creates high operational/regulatory sensitivity for clients (`E3`). `OPP-02` (*Service Operations Dashboard*) and `OPP-05` (*Quality & Warranty Cost Analytics*) both hold `3.3/5` scores and share the explicit **`PRIORITY 1`** designation in `opportunity-matrix.md` (`E2` / `E3`) — note that `OPP-14` (*Accounts Receivable Aging & Collections*) ties numerically at `3.3/5` in the matrix table (`Priority 5`), whereas `OPP-01` (*Installed-Fleet Predictive Maintenance & AMC Optimisation*, `3.0/5`) is ranked Priority 3 and deferred to Stage 6 (`plc_cycle_logs` / `PM14`) because PLC telemetry exportability is unconfirmed (`E5` / `GAP-009`).
3. **Candidate Technical Failure Categories (`E3` Only — `EV-027`):** Prior Gemini domain notes inferred gasket wear, valve faults, vacuum pump issues, sensor drift, and PLC faults (`LOW` confidence preliminary hypotheses). Stage 3A placed these cleanly inside extensible `ref_failure_modes` tagged `'PROPOSED'` rather than hardcoding DDL enums (`DEC-008`).

---

## 4. Authoritative Technical & Governance Baseline (`E2`)

Verified directly from [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql), [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx), [Database_ERD.mmd](file:///D:/AureoleBI/03_Database_Architecture/ERD/Database_ERD.mmd), [PostgreSQL_16_Validation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_16_Validation_Report.md), and [Project_Status.md](file:///D:/AureoleBI/00_Project_Management/Project_Status.md):

- **PostgreSQL 16.14 Runtime Validation (`E2`):** Executed cleanly on `aureole_ape_dev` (`ape_service` schema) with **`0` schema errors**, **`17/17` test groups passing (`PG-T01`–`PG-T11` + `PG-S01`–`PG-S06`)**, idempotent DDL re-run `PASS`, `ISS-3A-03 = CLOSED`, and `ISS-3A-05 = CLOSED` (temporary container safely stopped afterward).
- **Schema Inventory (`E2`):** `14` base tables (`5` extensible `ref_*` tables with `37` `'PROPOSED'`/`'UNCLASSIFIED'` rows + `9` core/operational tables), `130` columns (`10` `CONFIRMED_GOVERNANCE`, `45` `TECHNICAL_ASSUMPTION`, `75` `UNRESOLVED_BUSINESS_DEF`), `14` PKs, `16` FKs, `1` `UNIQUE` (`uq_ticket_visit_engineer`), `38` `CHECK` constraints, `15` `idx_*` reporting indexes, `4` `BEFORE UPDATE` triggers (`fn_set_updated_at()`), and `2` reporting views (`v_equipment_amc_status`, `v_ticket_cost_summary`).
- **Observed Baseline Documentation Minor Discrepancies (`E2` — Preserved Honestly Without Editing Schema/Files):**
  1. `Data_Dictionary.xlsx` `Views_Summary` lists `18` columns for `v_ticket_cost_summary`, omitting 4 diagnostic SQL view columns (`header_travel_cost_inr`, `child_travel_cost_inr`, `header_parts_cost_inr`, `child_parts_cost_inr`), though `Column_Dictionary` has `130/130` base-table parity.
  2. `Database_ERD.mmd` displays `125` attributes (`created_at` omitted from all 5 `ref_*` entities).
  3. `Data_Dictionary.xlsx` `Table_Summary` includes a 15th deferred row (`plc_cycle_logs`, `DEFERRED (Stage 6)`), intentionally absent from `Database_Schema.sql` (`DEC-006`).
  4. `PostgreSQL_Validation_Test_Suite.sql` line 4 comment says `(PG-T01 through PG-T16)` while executing `PG-T01`–`PG-T11` (complemented by `PG-S01`–`PG-S06`).
- **Governance Mandate (`E2`):** `CP-01` (Written Data Owner authorisation), `CP-02` (Mandatory `CUST_*`/`ENG_*` offline anonymisation), `CP-03` (Minimum necessary data), `CP-04` (Strict `ape_service` isolation), plus `REM-TECH-01` (least-privilege PostgreSQL roles `ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader` pending before production/shared access).
- **Stage Status (`E2`):** Stage 3A technical validation = `COMPLETE`; **Stage 3B = `BLOCKED`** ([Stage_3B_Readiness_Checklist.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Readiness_Checklist.md): `1` gate met = Gate 9, `4` partial/prepared = Gates 4, 6, 7, 8, `5` blocked = Gates 1, 2, 3, 5, 10; `0` company files received; Stages 4–9 `NOT STARTED`).

---

## 5. Evidence Gaps & Pending Company Confirmations (`E5`)

| Gap / Gate ID | Missing Information / Artifact | Evidence Class | Dependency / Blocking Impact |
|---|---|---|---|
| **`MC-01`–`MC-06`** | All 6 Management Confirmations ([Management_Confirmation_Request.md](file:///D:/AureoleBI/02_Data_Readiness/Management_Confirmation_Request.md): entity boundaries, AMC/service processes, ERP/accounting tools, APE Pilot #1 mandate, Sponsor, Data Owner) | **`E5`** | Blocks all Stage 3B profiling, calibration, and `75` `UNRESOLVED_BUSINESS_DEF` columns |
| **`PM01`, `PM06`, `PM05`, `PM04`** | Authorised exports (`20–50` pre-anonymised rows for `PM01`/`PM06`/`PM05` + documentary policy `PM04`, plus optional Tier 2 `PM11`/`PM12`) | **`E5`** | Zero internal data received ([Updated_Data_Readiness_Report.md](file:///D:/AureoleBI/docs/stage2/Updated_Data_Readiness_Report.md), [Data_Collection_Tracker.xlsx](file:///D:/AureoleBI/02_Data_Readiness/Data_Collection_Tracker.xlsx)) |
| **`GAP-004`–`GAP-013`** | Real unit population (`PM01`), ticket-to-unit `unit_id` join quality (`PM06`), ERP tool IDs (`T01`–`T07`), PLC telemetry feasibility (`PM14`), financial figures | **`E5`** | Blocks empirical KPI thresholds, cost precedence tuning (`BA-07`), and repeat-visit definitions (`BA-05`) |
| **Historical Docs (`ISS-3A-07`, `GAP-007`)** | `aureole_stage1_report.md` and `data_requirement_.docx` unavailable on disk ([RECOVERY_STATUS.md](file:///D:/AureoleBI/docs/stage1/RECOVERY_STATUS.md), [SOURCE_INDEX.md](file:///D:/AureoleBI/source_docs/SOURCE_INDEX.md)); local `Aureole_Process_Equipment.pdf` (`AV-03`) not yet downloaded | **`E2` / `E5`** | Preserved honestly as `UNAVAILABLE` / `NOT YET DOWNLOADED` without fabrication |
