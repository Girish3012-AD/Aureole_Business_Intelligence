# AUREOLEBI — POWER BI DELIVERABLE INSPECTION & MANAGEMENT UAT REPORT

- **Document ID:** `BA-REP-05-20261207`
- **Phase Reference:** Phase 5 — Power BI Deliverable Inspection, Connectivity & Management UAT
- **Semantic Model & DAX Specification Status:** **`VERIFIED` (`PowerBI_Production_Semantic_Model_and_Dashboard_Spec.md` — `30 / 30` BI reconciliation checks PASS)**
- **Actual `.pbix` Binary & Live Production UAT Status:** **`BLOCKED` (No Track 1 `.pbix` binary compiled against real APE data; Stage 5 remains `NOT STARTED` per `DEC-024` until `MC-01`..`MC-06` and Stage 3B/4 real-data ingestion complete)**

---

## 1. Evidence-Based Inspection of Power BI Deliverables in Repository

Per the strict audit requirement (*"Inspect the actual Power BI deliverables, not only their specification"*), a full repository search for `.pbix`, `.pbit`, and BI dashboard artifacts across Track 1 and Track 2 confirms the exact state of every BI asset:

| Asset / Path | Track | Artifact Type | Inspection Finding | Production Readiness Verdict |
|---|---|---|---|---|
| `03_Database_Architecture/Documentation/PowerBI_Production_Semantic_Model_and_Dashboard_Spec.md` | **Track 1 (`ape_service`)** | Authoritative Semantic Model, Star-Schema Relationship, DAX & 4-Page Layout Specification | Defines exact PostgreSQL `ape_bi_reader` connection targeting the 6 curated views (`v_equipment_amc_status`, `v_ticket_cost_summary`, `v_bi_ticket_turnaround_diagnostics`, `v_bi_ftf_repeat_diagnostics`, `v_bi_failure_mode_downtime_pareto`, `v_bi_amc_contract_margin`) and 5 `ref_*` tables, plus production DAX measures (`[Total Installed Units]`, `[Active AMC Coverage %]`, `[MTTR Hours]`, `[FTFR %]`, `[Total Effective Service Cost INR]`, `[Warranty Cost Ratio %]`). | **`SPECIFICATION VERIFIED`** (Ready for Power BI Desktop import once real Stage 4 data loads). |
| **Track 1 Compiled `.pbix` / `.pbit` File** | **Track 1 (`ape_service`)** | Power BI Desktop Binary (`.pbix`) | **`0` `.pbix` files exist in the repository.** Per `DEC-024` and `Stage 5 = NOT STARTED`, building or publishing a Track 1 Power BI dashboard before `MC-02`/`MC-04` KPI sign-off and real Stage 4 data is prohibited to prevent synthetic data from masquerading as real APE business reporting. | **`BLOCKED ON REAL APE DATA & MC-02/MC-04 SIGN-OFF`** |
| `AureoleBI_Project_Handover/07_BI_AND_DASHBOARDS/management_dashboard.html` | **Track 2 (`aureole_synth`)** | Standalone HTML/JS Chart.js Prototype Dashboard | Isolated Track 2 synthetic prototype displaying `K01`–`K12` synthetic metrics with a mandatory red warning banner (`SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA`). | **`ISOLATED SANDBOX PROTOTYPE ONLY` (`DEC-016` — Never used for Track 1 UAT)** |
| `AureoleBI_Project_Handover/07_BI_AND_DASHBOARDS/powerbi/powerbi_build_guide.md` & `dax_measures.md` | **Track 2 (`aureole_synth`)** | Track 2 Synthetic Power BI Build Guide | Documents DAX measures against the 29-table Track 2 synthetic schema (`aureole_synth`). | **`ISOLATED SANDBOX PROTOTYPE ONLY` (`DEC-016`)** |

---

## 2. Power BI Database Connectivity, Permissions & Calculation Verification Checklist

When Stage 4 real APE data is loaded into `aureole_ape_prod` and the Power BI Desktop `.pbix` file is connected via the PostgreSQL native connector:

| UAT Check ID | Verification Dimension | Technical Requirement | Pre-UAT SQL/RBAC Verification Status | Live Power BI `.pbix` UAT Status |
|---|---|---|---|---|
| **`PBI-UAT-01`** | **Least-Privilege Database Connectivity** | Power BI Gateway / Desktop authenticates strictly as `ape_bi_reader` over TLS (`sslmode=verify-full`). | **`VERIFIED` (`02_Staging_and_RBAC_Extensions.sql` + `04_Curated_BI_Reporting_Views.sql`)** | **`PENDING .PBIX BUILD & REAL DATA`** |
| **`PBI-UAT-02`** | **Zero PII Exposure in Semantic Model** | `ape_bi_reader` cannot read `staging.*` or `ape_service.service_tickets.resolution_summary`; only surrogate `CUST_*`/`ENG_*` and curated views are accessible. | **`VERIFIED` (`verify_bi_reconciliation.py` `30/30` PASS)** | **`PENDING .PBIX BUILD & REAL DATA`** |
| **`PBI-UAT-03`** | **Page 1: Installed Fleet & AMC Coverage (`REQ-KPI-01`, `08`)** | DAX `[Total Installed Units]` and `[Active AMC Coverage %]` match `Q-KPI-01-PROD` (`0.00%` variance). | **`SQL CONTRACT VERIFIED`** | **`PENDING MANAGEMENT UAT (`MC-02`)`** |
| **`PBI-UAT-04`** | **Page 2: Service Turnaround, MTTR & FTFR (`REQ-KPI-02`, `05`)** | DAX `[MTTR Hours]`, `[Median First Response Hours]`, `[FTFR %]`, and `[Repeat Visit Rate %]` match `Q-KPI-02-PROD` and `Q-KPI-05-PROD`. | **`SQL CONTRACT VERIFIED`** | **`PENDING MANAGEMENT UAT (`MC-02`)`** |
| **`PBI-UAT-05`** | **Page 3: Failure Mode Pareto & Downtime (`REQ-KPI-07`)** | DAX `[Total Unplanned Downtime Hours]` and Pareto cumulative % match `Q-KPI-07-PROD` (`v_bi_failure_mode_downtime_pareto`). | **`SQL CONTRACT VERIFIED`** | **`PENDING MANAGEMENT UAT (`MC-02`)`** |
| **`PBI-UAT-06`** | **Page 4: Warranty Claims, Cost & AMC Margin (`REQ-KPI-04`, `06`, `08`)** | DAX `[Total Effective Service Cost INR]` (`v_ticket_cost_summary.effective_total_cost_inr`) and `[Net AMC Margin INR]` (`v_bi_amc_contract_margin`) reconcile to `INR 0.00` delta against PostgreSQL. | **`SQL CONTRACT VERIFIED`** | **`PENDING MANAGEMENT UAT (`MC-02` & Finance)** |
| **`PBI-UAT-07`** | **Hard Exclusions (`REQ-KPI-03` MTBF & `REQ-KPI-09` Spare Parts)** | No `MTBF` visual is published until `MC-04` (`OQ-07`..`OQ-10`) is signed; no `REQ-KPI-09` visual is published absent a signed `PM12` `SCR`. | **`GUARD VERIFIED` (`Probe3` & `Probe4` PASS)** | **`PENDING MC-04 / SCR`** |
