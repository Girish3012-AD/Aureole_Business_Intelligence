# Aureole Process Equipment (APE) — Batch 4, Slice 4: Pre-Validation KPI & Analytical Metric Specification

- **Document Status:** **`PRE-VALIDATION SPECIFICATION ONLY (0 / 9 KPIs Management-Approved)`**
- **Governance Authorization:** [`DEC-023`](file:///D:/AureoleBI/00_Project_Management/Decision_Log.md#L27-L27) *(Authorized `2026-12-05`; anchored at commit `42cf4942b908edb7f8244053cd0d057330ed8da0` on `main`)*
- **Authoritative Scope:** **Track 1 ONLY** — Pilot #1 APE Service Operations (`ape_service` `14` base tables + `2` analytical views in [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) `v2.0`, and Slice 2 `staging` tables/RBAC in [02_Staging_and_RBAC_Extensions.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql))
- **Companion Machine-Readable Registry:** [Batch4_Slice4_KPI_Spec_Registry.json](file:///D:/AureoleBI/03_Database_Architecture/Documentation/Batch4_Slice4_KPI_Spec_Registry.json)
- **Read-Only SQL Reconciliation Contracts:** [03_PreValidation_KPI_Reconciliation_Contracts.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/03_PreValidation_KPI_Reconciliation_Contracts.sql)

> [!IMPORTANT]
> **Active Governance Boundaries (`DEC-016` / `DEC-020` / `DEC-023`):**
> - **Workstream B & Stage 3B remain `BLOCKED`:** `MC-01`–`MC-06` remain `0/6` `PENDING MANAGEMENT RESPONSE`, `0` real company files received, `0/52` business requirements approved, and `0/9` KPIs approved.
> - **Zero Execution Beyond Spec & QA:** No dashboard (`.pbix`/React/FastAPI), no real-data ingestion, no shared/production DB deployment (`Gate 8` pending), and no changes to the `10` protected baselines, `Database_Schema.sql` `v2.0`, Slice 2 SQL, or Slice 3 [scripts/ingestion/](file:///D:/AureoleBI/scripts/ingestion/contracts.py).
> - **Dual-Track Isolation (`DEC-016`):** Track 2 (`AureoleBI_Project_Handover/` / `aureole_synth` `12` KPI queries and illustrative ROI) is strictly excluded and never referenced as APE metric proof.
> - **Retired Mappings:** `SMAP-123` and `SMAP-125` remain permanently retired and excluded from all KPI traceability.

---

## 1. Epistemic & Approval Classification Model

Slice 4 preserves an explicit four-tier distinction across every KPI and SQL contract:

| Classification Label | Meaning & Permitted Action | Count (`REQ-KPI-01`–`09`) |
|---|---|---|
| **`PROPOSED — TECHNICAL SPEC ONLY`** | Structurally grounded in `Database_Schema.sql` `v2.0` / Slice 2 `staging` DDL and documented with read-only SQL reconciliation contracts; business rules remain subject to `MC-*` / Stage 3B confirmation. | `7` (`REQ-KPI-01`, `02`, `04`, `05`, `06`, `07`, `08`) |
| **`BLOCKED — PENDING DEFINITION`** | Hard governance stop (`VR-KPI-01`); zero executable SQL, numerator, denominator, or interval formula authorised (`REQ-KPI-03` `MTBF` across `4` `MC-04` criteria). | `1` (`REQ-KPI-03`) |
| **`CONDITIONAL TIER 2`** | Disabled under active Slice 3 gatekeeper (`SCR_AUTHORIZATION_ENABLED = False`, `PM12` rejected); source-field specification & reconciliation contracts (`quantity`, `line_cost_inr`) are prepared non-blocking (`REQ-KPI-09`). | `1` (`REQ-KPI-09`) |
| **`MANAGEMENT APPROVED`** | Unlocked ONLY after written `MC-01`–`MC-06` confirmation, clean real-extract ingestion (`MC-06`), Stage 3B profiling/SCR closure (`Gate 1`–`Gate 10` + `MC-05`), and Stage 5 `KPI_Dictionary.xlsx` sign-off. | **`0 / 9`** |

---

## 2. Source-to-KPI Discrepancy Audit Register (`Pre-Implementation Verification`)

Per Slice 4 governance rules, all upstream sources ([05_Comprehensive_Business_Requirements_Catalogue.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/05_Comprehensive_Business_Requirements_Catalogue.xlsx), [06_Enterprise_Data_Source_Inventory.xlsx](file:///D:/AureoleBI/03_Data_Requirements/06_Enterprise_Data_Source_Inventory.xlsx), [07_Field_Level_Data_Requirements.xlsx](file:///D:/AureoleBI/03_Data_Requirements/07_Field_Level_Data_Requirements.xlsx), [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx), [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql), [02_Staging_and_RBAC_Extensions.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql), and [contracts.py](file:///D:/AureoleBI/scripts/ingestion/contracts.py)) were cross-audited prior to authoring specifications. Protected baseline files (`10/10`) remain untouched; discrepancies are documented and safely handled below:

| Discrepancy ID | Affected KPIs | Observed Source Mismatch Across Protected Baselines | Slice 4 Control & Resolution |
|---|---|---|---|
| **`D-01`** *(High)* | `REQ-KPI-09` | `05!KPI_Requirements` explicitly mandates `spare_parts_usage.quantity`, `spare_parts_usage.line_cost_inr`, and `v_ticket_cost_summary.child_parts_cost_inr`, whereas `07!Field_Requirements` omits `REQ-KPI-09` from `Related REQ ID` on `FLD-124` (`quantity`), `FLD-125` (`unit_cost_inr`), `FLD-126` (`line_cost_inr`), and `FLD-141` (`authoritative_parts_cost_inr`), listing only `18` `RT` rows. | **Per `DEC-023` Clarification:** Preserve `07` untouched; explicitly retain `quantity` (`FLD-124`), `unit_cost_inr` (`FLD-125`), and `line_cost_inr` (`FLD-126`) plus `v_ticket_cost_summary.child_parts_cost_inr` in `REQ-KPI-09` dependencies, validation (`VR-PRT-02`), and reconciliation (`Q-KPI-09-A/B`). |
| **`D-02`** *(Medium)* | `REQ-KPI-06`, `07`, `09` | `Database_Schema.sql` (`v2.0`) exposes **`22`** columns on `v_ticket_cost_summary` (incl. `header_travel_cost_inr`, `child_travel_cost_inr`, `header_parts_cost_inr`, `child_parts_cost_inr`), while `Data_Dictionary.xlsx!Views_Summary` lists **`18`** columns (deferred upstream erratum per `DEC-020`), and `07!Field_Requirements` maps only `9` of `22` `v_ticket_cost_summary` columns (`FLD-137`–`145`) and `6` of `17` `v_equipment_amc_status` columns (`FLD-131`–`136`). | Anchor all Slice 4 SQL contracts in `Database_Schema.sql` (`v2.0`) live view columns (`22` + `17`), keep `Data_Dictionary.xlsx` & `07` untouched, and cross-link unnumbered view columns cleanly to underlying base `FLD-*` IDs. |
| **`D-03`** *(Medium)* | `REQ-KPI-08` | `05!KPI_Requirements`, `07!Proposed_Schema_Extensions` (`EXT-01`/`EXT-02`), and `07!Data_Validation_Rules` (`VR-STG-01`/`02`) classify `staging.dq_quarantine` and `staging.ingestion_batch_log` as `MISSING FROM DDL V2` (`5` fields each), whereas Slice 2 ([02_Staging_and_RBAC_Extensions.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql), `DEC-022`) subsequently implemented `staging.ingestion_batch_log` (`21` cols) and `staging.dq_quarantine` (`14` cols) in isolated PG `16.14` dev (`Gate 8` prod PENDING). Additionally `07` omits `REQ-KPI-08` on `FLD-055` (`install_date`) and `FLD-147/148/150/151/152/153/155`. | Ground `Q-KPI-08-A` in Slice 2's actual `21`-col/`14`-col `staging` tables (labeled isolated PG `16.14` dev only; `Gate 8` pending), retain `FLD-055` & full staging audit lineage FLDs in `REQ-KPI-08`, and keep protected `05`/`07` untouched. |
| **`D-04`** *(Medium)* | `REQ-KPI-01`, `03`, `04`, `05`, `06`, `07` | Minor `07!Field_Requirements.Related REQ ID` tagging vs `05!KPI_Requirements` Statement deltas: `FLD-050` (`control_type`) lacks `REQ-KPI-01` while `07!Requirement_Traceability` R42 cites `amc_contracts.customer_id` under `REQ-KPI-01`; `FLD-080`/`083`/`103` lack `REQ-KPI-04`; `FLD-047`/`048` (`model_type`/`product_family`) lack `REQ-KPI-05` and **`v_ticket_cost_summary` lacks `downtime_hours`** needed for `REQ-KPI-05`; `FLD-054`/`056`/`082`/`086`/`087` lack `REQ-KPI-03`; `FLD-170` lacks `REQ-KPI-06`; `FLD-064`/`134`/`135`/`169` lack `REQ-KPI-07`. | Anchor dependencies in `05` Statements + `Database_Schema.sql` (`v2.0`), query `service_tickets` + `equipment_master` directly in `Q-KPI-05-A` (`downtime_hours`), and document upstream `07` tagging deltas without modifying protected `05`/`07`. |
| **`D-05`** *(High)* | `REQ-KPI-06`, `09` | `Database_Schema.sql` (`v2.0`) defines `service_assignments` (`PM11`) and `spare_parts_*` (`PM12`) child cost precedence inside `v_ticket_cost_summary`, whereas Slice 3 (`contracts.py`) restricts ingestion to `{PM01, PM04, PM05, PM06}` and enforces `SCR_AUTHORIZATION_ENABLED = False` (`DEC-022`/`DEC-023`). | Under pre-SCR authorization, `PM11`/`PM12` cannot ingest; `v_ticket_cost_summary` (`REQ-KPI-06`) evaluates strictly via `'TICKET_HEADER'` fallback and `REQ-KPI-09` stays disabled `CONDITIONAL TIER 2`. |
| **`D-06`** *(High)* | `REQ-KPI-02`, `04`, `05`, `06`, `07`, `08`, `09` | Slice 2 RBAC (`02_Staging_and_RBAC_Extensions.sql` `L1325–1392`) grants `ape_bi_reader` `SELECT` ONLY on `9` `ape_service` objects (`2` views, `customer_reference`, `equipment_master`, `5` `ref_*` tables). Raw `service_tickets`, `service_assignments`, `amc_contracts`, `warranty_reference`, `spare_parts_*`, and `staging.*` are accessible ONLY to `ape_etl_writer` and `ape_ddl_owner`. | Every contract in [03_PreValidation_KPI_Reconciliation_Contracts.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/03_PreValidation_KPI_Reconciliation_Contracts.sql) declares its exact `EXECUTION_ROLE` (`ape_bi_reader` vs `ape_etl_writer / ape_ddl_owner`), flagging that safe BI summary views (`SCR`) are required before `ape_bi_reader` can execute ticket/contract/spares queries in Stage 5. |
| **`D-07`** *(Low)* | All (`01`–`09`) | `Master_Roadmap.xlsx!F7` lists future Stage 5 `KPI_Dictionary.xlsx`, which does not exist (`Stage 5` = `NOT STARTED`). | Deliver Slice 4 strictly as pre-validation specification/SQL/QA artifacts without creating premature Stage 5 dashboard deliverables. |

---

## 3. Master Nine-KPI Coverage & Source-to-KPI Traceability Matrix

| KPI ID | Priority | Evid. | Epistemic Status | Core Existing `ape_service` / `staging` Objects | `FLD-*` Traceability Count | Key `VR-*` Guards | Read-Only SQL Contract(s) & Execution Role | Primary Blockers (`MC-*` / `BA-*` / `OQ-*` / `EXT-*`) |
|---|---|---|---|---|---|---|---|---|
| **REQ-KPI-01** | `P1` | `E4` | `PROPOSED — TECHNICAL SPEC ONLY` | `equipment_master`, `customer_reference`, `ref_client_segments` | `21` (`FLD-001..004, 026..031, 046..051, 053..056, 059`) | `VR-PK-01/02`, `VR-REF-01/02`, `VR-CUST-01..03`, `VR-EQP-01/02/04/05/07/08` | `Q-KPI-01-A`, `Q-KPI-01-B` (`ape_bi_reader`) | `MC-01`, `MC-02`, `MC-04`, `PM01` sample, `BA-01`, `BA-03`, `OQ-18` |
| **REQ-KPI-02** | `P1` | `E4` | `PROPOSED — TECHNICAL SPEC ONLY` | `service_tickets` *(Stage 4 derived `EXT-04` not in DDL)* | `12` (`FLD-079, 081, 083..086, 088..091, 158..159`) | `VR-TKT-01/03/05/09`, `VR-KPI-01` | `Q-KPI-02-A` (`ape_etl_writer` — raw elapsed diagnostic ONLY) | `MC-02`/`MC-04`, `OQ-15` (working hours calendar & closed states), `EXT-04`, `D-06` RBAC |
| **REQ-KPI-03** | `P1` | `E3` | **`BLOCKED — PENDING DEFINITION`** | *Hard Hold (`service_tickets` / `equipment_master` candidate refs; `EXT-05` deferred)* | `12` (`FLD-054..056, 082..087, 160, 162, 172`) | **`VR-KPI-01`** *(Hard Block)*, `VR-TKT-03/04`, `VR-EQP-04/05` | **ZERO SQL AUTHORISED** *(Hard Hold Comment Block Only)* | `MC-04` all `4` criteria (`OQ-07..10`), `MC-02`, `BA-03..05`, `EXT-05` (`PM14`), `EXT-09` (`OQ-20`) |
| **REQ-KPI-04** | `P1` | `E4` | `PROPOSED — TECHNICAL SPEC ONLY` | `service_tickets`, `service_assignments` | `12` (`FLD-079..083, 086, 090, 092..093, 100..101, 103`) | `VR-TKT-01/04/07/09`, `VR-ASG-01..03` | `Q-KPI-04-A` (`ape_etl_writer` — flag/parent diagnostic ONLY) | `MC-02`/`MC-04`, `BA-05`, `OQ-15` (`N`-day window & ticket types), `D-06` RBAC |
| **REQ-KPI-05** | `P1` | `E4` | `PROPOSED — TECHNICAL SPEC ONLY` | `service_tickets`, `ref_failure_modes`, `equipment_master` | `16` (`FLD-011..014, 047..048, 079..081, 086..091, 171`) | `VR-PK-01`, `VR-REF-01/02`, `VR-TKT-04/05` | `Q-KPI-05-A` (`ape_etl_writer`) | `MC-02`, `BA-04`, `OQ-16` taxonomy, `EXT-08` (`FLD-171`), `D-04` (no `downtime_hours` in view), `D-06` RBAC |
| **REQ-KPI-06** | `P1` | `E4` | `PROPOSED — TECHNICAL SPEC ONLY` | `v_ticket_cost_summary`, `equipment_master`, `warranty_reference` *(child inputs gated)* | `51` (`FLD-034..044, 052, 057..058, 079, 081, 086, 090, 094..096, 100..110, 121..129, 137..143, 156..157, 170, 173..174`) | `VR-TKT-06/08`, `VR-WAR-01..04`, `VR-EQP-06`, `VR-ASG-01/02`, `VR-PRT-02` | `Q-KPI-06-A`, `Q-KPI-06-B` (`ape_bi_reader`) | `MC-02`/`03` (`BA-07`, `OQ-13` `EXT-03`/`07`, `OQ-14` `EXT-10` GST), `PM04` (`OQ-17`, `BA-03/08`), `D-05` `PM11/12` SCR block |
| **REQ-KPI-07** | `P1` | `E4` | `PROPOSED — TECHNICAL SPEC ONLY` | `v_equipment_amc_status`, `v_ticket_cost_summary`, `amc_contracts`, `ref_amc_contract_types` | `22` (`FLD-016..019, 062..070, 131..136, 143, 169, 173`) | `VR-PK-01`, `VR-REF-01/02`, `VR-AMC-01..06`, `VR-TKT-08` | `Q-KPI-07-A` (`ape_bi_reader`), `Q-KPI-07-B` (`ape_etl_writer`) | `MC-02` (`BA-06`, `OQ-11` AMC & grace), `EXT-06` (`OQ-12` blanket), `EXT-10` (`OQ-14` GST), `PM05`, `D-06` RBAC |
| **REQ-KPI-08** | `P2` | `E3` | `PROPOSED — TECHNICAL SPEC ONLY` | `staging.ingestion_batch_log`, `staging.dq_quarantine`, `equipment_master`, `v_equipment_amc_status`, `v_ticket_cost_summary` | `16` (`FLD-055, 080, 134..135, 144..155`) | `VR-STG-01/02`, `VR-EQP-04`, `VR-AMC-04`, `VR-TKT-02/08` | `Q-KPI-08-A` (`ape_etl_writer`), `Q-KPI-08-B` (`ape_bi_reader`) | `REM-TECH-01` / `Gate 8` prod deploy PENDING, `MC-06` / Stage 3B real batches, `BA-02` (`OQ-19`), `D-03`, `D-06` RBAC |
| **REQ-KPI-09** | `P3` | `E3` | **`CONDITIONAL TIER 2`** *(Disabled)* | `spare_parts_usage` *(retaining `quantity`, `unit_cost_inr`, `line_cost_inr`)*, `spare_parts_master`, `ref_part_categories`, `v_ticket_cost_summary.child_parts_cost_inr` | `22` (`FLD-021..024, 112..119, 121..129, 141`) | `VR-PK-01/03`, `VR-REF-01/02`, `VR-PRT-01..03`, `VR-TKT-08`, `VR-NN-01` | `Q-KPI-09-A`, `Q-KPI-09-B` (`ape_etl_writer` — **disabled absent `PM12` & `SCR`**) | `MC-02`/`03` (`PM12` format `OQ-05`), formal `SCR` to enable `PM12` in Slice 3 (`D-05`), `D-01` (`07` tag gap), `D-02`, `D-06` RBAC |

---

## 4. Detailed Pre-Validation Specifications (`REQ-KPI-01` through `REQ-KPI-09`)

### 4.1 `REQ-KPI-01`: Installed Fleet Denominator & Segment Mix KPIs
- **Identity & Priority:** `REQ-KPI-01` | `P1 - Must Have (Pilot Core)` | Evidence `E4` | Status: **`PROPOSED — TECHNICAL SPEC ONLY`** (`0` approved).
- **Business Purpose:** Provide complete installed equipment counts (`equipment_master`) across product family, model type, control type, lifecycle status, geography, and client segment without losing historical units missing `install_date` (`DEC-009`).
- **Entity Scope & Aggregation Grain:** Strictly APE Pilot #1 (`CP-04`; non-APE entities & Roles 4–10 excluded). `Q-KPI-01-A`: 1 row per `(product_family, model_type, control_type, lifecycle_status, region, client_segment)`. `Q-KPI-01-B`: global fleet coverage summary + aged cohort by `(product_family, model_type)`.
- **Exact Dependencies:**
  - `ape_service.equipment_master`: `unit_id`, `model_type`, `product_family`, `control_type`, `customer_id`, `lifecycle_status`, `manufacturing_year`, `dispatch_date`, `install_date` (nullable), `sat_date`.
  - `ape_service.customer_reference`: `customer_id` (`^CUST_[A-Za-z0-9_-]+$`), `client_segment`, `region`, `state_or_country`, `is_key_account`, `active_flag`.
  - `ape_service.ref_client_segments`: `segment_code`, `display_name`, `classification_status`, `active_flag`.
- **Traceability:** Upstream `REQ-SIM-02, 04, 06, 17, 22`, `REQ-DAT-04`, `REQ-BUS-01`; `FLD-001..004, 026..031, 046..051, 053..056, 059`; Active SMAPs `SMAP-006, SMAP-008, SMAP-010, SMAP-099` (`SRC-01, 02, 03, 21`; `SMAP-123`/`125` excluded); Rules `VR-PK-01/02`, `VR-REF-01/02`, `VR-CUST-01..03`, `VR-EQP-01/02/04/05/07/08`, `VR-NN-01`. `PG-T03` verified nullable `install_date` in isolated PG `16.14`. *(Discrepancy `D-04`: `FLD-050` lacks `REQ-KPI-01` tag in protected `07`, while `07!RT` R42 erroneously mentions `amc_contracts.customer_id`.)*
- **Calculation Methodology:** `Total Fleet = COUNT(equipment_master.unit_id)` (retaining `NULL install_date`). `Equipment Age Distribution` strictly filters `WHERE install_date IS NOT NULL AND install_date <= CURRENT_DATE` and exposes `install_date_coverage_pct` + `missing_install_date_units`.
- **Blockers & Unknowns:** `MC-01` APE scope, `MC-02`/`MC-04`, `MC-06` (`PM01` sample absent), `BA-01` (client segments `UNCLASSIFIED` vs verified), `BA-03` / `OQ-18` (`% missing install_date`).
- **Validation & Reconciliation:** `SUM(total_fleet_units) = COUNT(equipment_master.unit_id)`; `aged_cohort_units + missing_install_date_units = total_fleet_units`; zero unmasked customer IDs. Contract `Q-KPI-01-A/B` runs cleanly under `ape_bi_reader`.
- **Management Approval Requirements:** Written `MC-01`/`MC-04`, Stage 3B `PM01` profiling (`BA-01`/`BA-03`), Sponsor sign-off (`MC-05`).

### 4.2 `REQ-KPI-02`: Service Turnaround KPIs (`MTTR` & First-Response SLA)
- **Identity & Priority:** `REQ-KPI-02` | `P1 - Must Have (Pilot Core)` | Evidence `E4` | Status: **`PROPOSED — TECHNICAL SPEC ONLY`** *(Official SLA Calendar `BLOCKED`)*.
- **Business Purpose:** Measure responsiveness (`first_response_at - reported_at`) and resolution turnaround (`MTTR`: `resolved_at - reported_at`) on closed service tickets without distorting averages with open backlog.
- **Entity Scope & Aggregation Grain:** APE `service_tickets` only (`Q-KPI-02-A` grain: `(ticket_status, severity)`). Requires `ape_etl_writer` / `ape_ddl_owner` (or future Stage 4/5 view SCR) due to `D-06` RBAC restriction.
- **Exact Dependencies:**
  - `ape_service.service_tickets`: `ticket_id`, `amc_contract_id`, `reported_at`, `first_response_at`, `resolved_at`, `ticket_type`, `severity`, `ticket_status`, `is_warranty_claim`, `downtime_hours`.
  - Flagged Stage 4/5 Derived Gap (NOT in DDL `v2.0`): `EXT-04` (`FLD-158` `first_response_hours`, `FLD-159` `resolution_hours_mttr`).
- **Traceability:** `REQ-SIM-05`, `REQ-FUN-02`, `REQ-NFR-02`; `FLD-079, 081, 083..086, 088..091, 158..159`; `SMAP-039, SMAP-049, SMAP-088` (`SRC-06, 08, 18`); `VR-TKT-01, 03, 05, 09`, `VR-KPI-01`. `PG-T05`/`PG-S03` verified chronological `CHECK` constraints (`>= reported_at`).
- **Calculation Methodology:** `Q-KPI-02-A` computes strictly **raw calendar-elapsed diagnostic durations** where `first_response_at IS NOT NULL` / `resolved_at IS NOT NULL`, explicitly keeping `resolved_at IS NULL` in separate `open_or_unresolved_tickets`. Official SLA business-hour clocks and SLA targets (`EXT-04`) are **NOT coded**.
- **Blockers & Unknowns:** `MC-02` / `OQ-15` (business-hours vs 24x7 SLA calendar, holiday exclusions, closed `ticket_status` set, severity SLA thresholds), `MC-04`, `PM06` timestamp precision check, `D-06` RBAC (`service_tickets` blocked to `ape_bi_reader`).
- **Validation & Reconciliation:** `resolved_timestamp_tickets + open_or_unresolved_tickets = total_tickets`; `chronological_inversion_count = 0` (`VR-TKT-03`).
- **Management Approval Requirements:** Written Service Head SLA calendar/status sign-off (`MC-02` / `OQ-15`), `PM06` profiling, Sponsor/BI view SCR.

### 4.3 `REQ-KPI-03`: Proposed Reliability KPI — Mean Time Between Failures (`MTBF`)
- **Identity & Priority:** `REQ-KPI-03` | `P1 - Must Have (Pilot Core)` | Evidence `E3` | Status: **`BLOCKED — PENDING DEFINITION`** *(Hard Hold)*
- **Business Purpose:** Reliability interval metric reserved strictly until APE management defines all `4` mandatory `MTBF` rules ([01_Company_Research / 16_Executive_Requirements_Summary Sec 3](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/16_Executive_Requirements_Summary.md) & `MC-04`).
- **Entity Scope & Aggregation Grain:** Undefined / Held. No SQL grain or table query authorized.
- **Exact Candidate Dependencies (Reference Only — Not Executed):**
  - `ape_service.service_tickets`: `ticket_id`, `parent_ticket_id`, `reported_at`, `first_response_at`, `resolved_at`, `ticket_type`, `failure_mode`.
  - `ape_service.equipment_master`: `unit_id`, `dispatch_date`, `install_date`, `sat_date`.
  - Deferred / Unconfirmed Gaps (ABSENT FROM DDL `v2.0`): `EXT-05` (`plc_cycle_logs` / `PM14`, `FLD-160..168`), `EXT-09` (`FLD-172` `MTBF` rule).
- **Traceability:** `REQ-SIM-02, 05, 07, 08`, `REQ-BUS-04`, `REQ-FUN-04`; `FLD-054..056, 082..087, 160, 162, 172`; `SMAP-011, 055, 072, 076, 079, 085, 089, 155, 195` (`SRC-03, 06, 10, 13, 14, 15, 17, 18, 23`); `VR-KPI-01`. *(Discrepancy `D-04`: `07` omits `REQ-KPI-03` tag on `FLD-054/056/082/086/087` despite `05` Objects naming them.)*
- **Calculation Methodology:** **PROHIBITED — ZERO FORMULA CODED.** Neither numerator (qualifying failures), denominator (operating fleet/time), interval reset logic, nor calendar-vs-PLC-hours rule may be authored or implied in SQL or Registry.
- **Blockers & Unknowns (`4/4` `MC-04` Criteria Open):** `OQ-07` (qualifying failure vs PM/utility fault), `OQ-08` (operating clock start: `dispatch` vs `install` vs `SAT`), `OQ-09` (repaired/replaced/repeat reset), `OQ-10` & `OQ-20` (operating hours/`PM14` vs calendar time; `BA-03`, `BA-04`, `BA-05`, `EXT-05`, `EXT-09`).
- **Validation & Reconciliation:** Automated Slice 4 validator enforces zero executable SQL queries for `REQ-KPI-03` and zero active `plc_cycle_logs` queries.
- **Management Approval Requirements:** Written executive `MC-04`/`MC-02` resolution of `OQ-07`–`OQ-10` & `OQ-20` prior to designing any `MTBF` formula.

### 4.4 `REQ-KPI-04`: First-Time Fix Rate (`FTFR`) & Repeat-Visit Rate KPIs
- **Identity & Priority:** `REQ-KPI-04` | `P1 - Must Have (Pilot Core)` | Evidence `E4` | Status: **`PROPOSED — TECHNICAL SPEC ONLY`** *(Repeat Window `BLOCKED`)*.
- **Business Purpose:** Quantify diagnostic effectiveness on corrective service calls via `first_time_fix_flag`, `repeat_visit_flag`, explicit `parent_ticket_id` links, and multi-visit dispatch counts.
- **Entity Scope & Aggregation Grain:** `Q-KPI-04-A` (`ape_etl_writer` / `ape_ddl_owner`): 1 row per `ticket_type` joining `service_tickets` with pre-aggregated `1:1` `service_assignments` (`COUNT(assignment_id)` & `MAX(visit_number)`).
- **Exact Dependencies:**
  - `ape_service.service_tickets`: `ticket_id`, `unit_id`, `amc_contract_id`, `parent_ticket_id`, `reported_at`, `ticket_type`, `is_warranty_claim`, `first_time_fix_flag` (nullable `BOOLEAN`), `repeat_visit_flag` (`NOT NULL DEFAULT FALSE`).
  - `ape_service.service_assignments`: `assignment_id`, `ticket_id`, `visit_number` (nullable/zero if `PM11` disabled).
- **Traceability:** `REQ-SIM-07`, `REQ-DAT-01/03`; `FLD-079..083, 086, 090, 092..093, 100..101, 103`; `SMAP-040, SMAP-054` (`SRC-06, 10`); `VR-TKT-01/04/07/09`, `VR-ASG-01..03`. `PG-T05` verified self-FK `chk_no_self_parent`. *(Discrepancy `D-04`: `FLD-080/083/103` lack `REQ-KPI-04` tag in `07`.)*
- **Calculation Methodology:** `Q-KPI-04-A` emits strictly structural counts (`source_ftf_true/false/null`, `source_repeat_flag_true`, `explicit_parent_linked_count`, and `multi_visit_assignment_ticket_count`) without guessing an unconfirmed `N`-day rolling window (`BA-05`).
- **Blockers & Unknowns:** `MC-02` / `BA-05` / `OQ-15` (exact `N`-day repeat threshold on same `unit_id`, qualifying breakdown `ticket_type` codes, handling of NULL `first_time_fix_flag`), `PM06` sample profiling, `D-06` RBAC, `PM11` SCR status for `service_assignments` unless extracted inline from `PM06` (`TRF-11`).
- **Validation & Reconciliation:** `SUM(total_tickets) = COUNT(service_tickets.ticket_id)`; `self_parent_violations = 0`; CTE pre-aggregation eliminates `1:N` visit fan-out.
- **Management Approval Requirements:** Signed `MC-02` repeatability rule (`BA-05`), `MC-04`, and Stage 3B `PM06` flag audit.

### 4.5 `REQ-KPI-05`: Pareto Failure-Mode & Downtime Intensity KPIs
- **Identity & Priority:** `REQ-KPI-05` | `P1 - Must Have (Pilot Core)` | Evidence `E4` | Status: **`PROPOSED — TECHNICAL SPEC ONLY`**.
- **Business Purpose:** Identify top equipment failure modes driving ticket volume and `downtime_hours` across `product_family` and `model_type` while exposing `'UNCLASSIFIED'` share and `>720`h outliers (`VR-TKT-05`).
- **Entity Scope & Aggregation Grain:** `Q-KPI-05-A` (`ape_etl_writer` / `ape_ddl_owner`): `(product_family, model_type, failure_mode)`. *(Uses `service_tickets` + `equipment_master` directly rather than `v_ticket_cost_summary` because `v_ticket_cost_summary` omits `downtime_hours` — Discrepancy `D-04`.)*
- **Exact Dependencies:**
  - `ape_service.service_tickets`: `ticket_id`, `unit_id`, `amc_contract_id`, `ticket_type`, `failure_mode`, `severity`, `ticket_status`, `is_warranty_claim`, `downtime_hours`.
  - `ape_service.ref_failure_modes`: `failure_mode_code`, `display_name`, `classification_status`, `active_flag`.
  - `ape_service.equipment_master`: `unit_id`, `model_type`, `product_family`.
  - Unconfirmed Gap (NOT in DDL `v2.0`): `EXT-08` (`FLD-171` `ref_failure_modes.attribution_group`).
- **Traceability:** `REQ-SIM-06`, `REQ-FUN-04`, `REQ-DAT-04`; `FLD-011..014, 047..048, 079..081, 086..091, 171`; `SMAP-041, 048, 050, 180` (`SRC-06, 07, 08, 19`); `VR-PK-01`, `VR-REF-01/02`, `VR-TKT-04/05`. `PG-T02`/`PG-S01` verified `ref_failure_modes` `'UNCLASSIFIED'` fallback. *(Discrepancy `D-04`: `FLD-047/048` lack `REQ-KPI-05` in `07`.)*
- **Calculation Methodology:** Sums `COALESCE(downtime_hours, 0.00)` and averages non-NULL `downtime_hours` per `(product_family, model_type, failure_mode)`, alongside explicit `'UNCLASSIFIED'` ticket counts and `>720.00`h outlier counts. Zero reference to unconfirmed `EXT-08` (`attribution_group`).
- **Blockers & Unknowns:** `MC-02` / `BA-04` / `OQ-16` (validated APE fault categories vs `EV-027` hypotheses), `EXT-08` client-utility attribution decision (`SCR`), `PM06` downtime profiling, `D-06` RBAC.
- **Validation & Reconciliation:** `SUM(ticket_count) = COUNT(service_tickets.ticket_id)`; `negative_downtime_violations = 0`; every `failure_mode` maps cleanly via `ref_failure_modes`.
- **Management Approval Requirements:** `MC-02` taxonomy confirmation, optional `EXT-08` `SCR`, Stage 3B `PM06` validation.

### 4.6 `REQ-KPI-06`: Warranty vs. Chargeable Service Cost & Override Rate KPIs
- **Identity & Priority:** `REQ-KPI-06` | `P1 - Must Have (Pilot Core)` | Evidence `E4` | Status: **`PROPOSED — TECHNICAL SPEC ONLY`**.
- **Business Purpose:** Report Priority 1 service cost (`authoritative_total_cost_inr` across travel, allowance, labour, parts) split by warranty claim vs chargeable without header/child double-counting ([Cost_Consistency_and_Aggregation_Rules.md](file:///D:/AureoleBI/03_Database_Architecture/Cost_Consistency_and_Aggregation_Rules.md)), plus monitor out-of-warranty claim overrides.
- **Entity Scope & Aggregation Grain:** Strictly `1:1` per `ticket_id` via `v_ticket_cost_summary` (`Q-KPI-06-A` grouped by `(is_warranty_claim, travel_cost_source, parts_cost_source)`; `Q-KPI-06-B` single-row global arithmetic proof). Both `Q-KPI-06-A` and `Q-KPI-06-B` execute cleanly under `ape_bi_reader`.
- **Exact Dependencies:**
  - `ape_service.v_ticket_cost_summary`: `ticket_id`, `unit_id`, `reported_at`, `is_warranty_claim`, `authoritative_travel_cost_inr`, `travel_cost_source`, `authoritative_allowance_inr`, `authoritative_labour_cost_inr`, `authoritative_parts_cost_inr`, `parts_cost_source`, `authoritative_total_cost_inr`, `travel_cost_variance_inr`, `parts_cost_variance_inr`.
  - `ape_service.equipment_master`: `unit_id`, `warranty_policy_id`, `warranty_start_date`, `warranty_end_date`.
  - Underlying policy / header / child tables: `warranty_reference` (`VR-WAR-01..04`; `ape_etl_writer` only), `service_tickets`, `service_assignments`, `spare_parts_usage` *(child tables gated on `PM11`/`PM12` `SCR` per `D-05`)*.
  - Flagged Extensions (NOT in DDL `v2.0`): `EXT-03` (`FLD-156..157` CTE counts), `EXT-07` (`FLD-170` visit labour), `EXT-10` (`FLD-173` GST, `FLD-174` warranty trigger).
- **Traceability:** `REQ-SIM-09, 10, 12, 18, 19, 20`, `REQ-FUN-01/03`, `REQ-DAT-03`, `REQ-NFR-02`; `51` `FLD-*` IDs (`FLD-034..044, 052, 057..058, 079, 081, 086, 090, 094..096, 100..110, 121..129, 137..143, 156..157, 170, 173..174`); `SMAP-016, 042, 063, 069, 094, 132, 145`; `VR-TKT-06/08`, `VR-WAR-01..04`, `VR-EQP-06`, `VR-ASG-01/02`, `VR-PRT-02`. `PG-T08`/`PG-S06a` verified view precedence on synthetic PG `16.14` (`HDR=6500`, `CHD=6600`, `0-cost=2050`). *(Discrepancy `D-02`, `D-04`, `D-05`, `D-06` apply.)*
- **Calculation Methodology:** Sums `authoritative_*_cost_inr` strictly from `v_ticket_cost_summary` joined `1:1` to `equipment_master` on `unit_id` (NEVER raw `service_assignments × spare_parts_usage`), flags potential out-of-warranty claim overrides (`is_warranty_claim IS TRUE AND warranty_end_date IS NOT NULL AND (reported_at AT TIME ZONE 'Asia/Kolkata')::DATE > warranty_end_date`), and expects `TICKET_HEADER` fallback under active Slice 3 `SCR_AUTHORIZATION_ENABLED = False`.
- **Blockers & Unknowns:** `MC-02`/`MC-03` (`BA-07` genuine `INR 0.00` child assignment override -> `EXT-03`, per-visit labour -> `EXT-07`, GST basis `OQ-14` -> `EXT-10`), `PM04` 9-point warranty checklist (`BA-03` / `OQ-17` `FLD-174` start trigger & `BA-08` `<=120` month check), `PM11`/`PM12` disabled absent `SCR`.
- **Validation & Reconciliation:** `component_vs_total_delta_inr = 0.00` (`Q-KPI-06-B`), exact `100.00%` sum parity across `v_ticket_cost_summary`, and `VR-TKT-08` variance monitoring.
- **Management Approval Requirements:** Written GST (`OQ-14`), cost precedence (`OQ-13`), completed `PM04` checklist (`OQ-17`), and `SCR`s if `EXT-03`/`07`/`PM11`/`12` are promoted.

### 4.7 `REQ-KPI-07`: AMC Fleet Coverage %, Renewal Pipeline (`30/60/90` Days) & Contract Margin KPIs
- **Identity & Priority:** `REQ-KPI-07` | `P1 - Must Have (Pilot Core)` | Evidence `E4` | Status: **`PROPOSED — TECHNICAL SPEC ONLY`** *(GST & Blanket Margin Rules `BLOCKED`)*.
- **Business Purpose:** Report `1:1` fleet AMC status distribution ([AMC_Status_View_Documentation.md](file:///D:/AureoleBI/03_Database_Architecture/AMC_Status_View_Documentation.md)), `30/60/90`-day expiring contracts, and AMC annual fee vs direct ticket cost margin (`PM20`).
- **Entity Scope & Aggregation Grain:** `Q-KPI-07-A` (`ape_bi_reader`): `1` row per `derived_amc_status` over `1:1` `v_equipment_amc_status`. `Q-KPI-07-B` (`ape_etl_writer` / `ape_ddl_owner`): `1` row per `amc_contracts.amc_contract_id` joined to pre-aggregated `v_ticket_cost_summary` (`WHERE amc_contract_id IS NOT NULL`), plus an unlinked-ticket audit check.
- **Exact Dependencies:**
  - `ape_service.v_equipment_amc_status`: `unit_id`, `derived_amc_status`, `current_amc_contract_id`, `contract_type`, `contract_start_date`, `contract_end_date`, `annual_fee_inr`, `entitled_pm_visits`, `source_renewal_status`, `total_contract_rows`, `active_contract_count`, `has_overlapping_active_contracts`, `days_until_expiry`.
  - `ape_service.amc_contracts`, `ape_service.ref_amc_contract_types`, `ape_service.v_ticket_cost_summary` (`ticket_id`, `unit_id`, `amc_contract_id`, `authoritative_total_cost_inr`).
  - Blocked Extensions: `EXT-06` (`FLD-169` blanket AMCs), `EXT-10` (`FLD-173` GST parity).
- **Traceability:** `REQ-SIM-11, 12`, `REQ-BUS-02, 03`, `REQ-FUN-03`; `FLD-016..019, 062..070, 131..136, 143, 169, 173`; `SMAP-023, 082, 095, 156` (`SRC-05, 06, 16, 20`); `VR-PK-01`, `VR-REF-01/02`, `VR-AMC-01..06`, `VR-TKT-08`. `PG-T09`, `PG-T10a/b`, and `PG-S06b` verified `1:1` grain & `CURRENT_DATE` inclusive logic. *(Discrepancy `D-04`: `FLD-064/134/135/169` lack `REQ-KPI-07` in `07`.)*
- **Calculation Methodology:** `Q-KPI-07-A` computes mutually exclusive `derived_amc_status` counts summing to `COUNT(equipment_master.unit_id)` (`Active > Upcoming > Expired > Unavailable`, `'CANCELLED'` excluded) and `0..30`, `31..60`, `61..90` expiry buckets (`days_until_expiry`). `Q-KPI-07-B` pre-aggregates ticket costs per `amc_contract_id` to prevent multiplying `annual_fee_inr` while holding commercial margin sign-off blocked on GST & blanket checks and surfacing tickets on Active AMC units where `amc_contract_id IS NULL`.
- **Blockers & Unknowns:** `MC-02` / `BA-06` / `OQ-11` (AMC existence, cancellation codes, post-expiry grace periods), `EXT-06` / `OQ-12` (multi-unit blanket AMCs), `EXT-10` / `OQ-14` (GST parity), `PM05` sample receipt, `D-06` RBAC (`amc_contracts` restricted from `ape_bi_reader`).
- **Validation & Reconciliation:** 4-state `unit_count` sum = `100%` of `equipment_master`; `VR-AMC-04` overlapping contracts flagged; unlinked Active-unit ticket check prevents silent margin overstatement.
- **Management Approval Requirements:** Written `MC-02` AMC/grace/blanket answers (`OQ-11`/`12`), Finance GST confirmation (`OQ-14`), `PM05` extract profiling.

### 4.8 `REQ-KPI-08`: Data Quality & Governance Scorecard KPIs
- **Identity & Priority:** `REQ-KPI-08` | `P2 - Should Have (Pilot Complete)` | Evidence `E3` | Status: **`PROPOSED — TECHNICAL SPEC ONLY`**.
- **Business Purpose:** Operationalize Stage 3B/4 data quality visibility across batch mass-balance, `VR-TKT-02` orphan ticket quarantine %, `VR-EQP-04` missing `install_date` %, `VR-AMC-04` overlapping active AMCs, and `VR-TKT-08` header-vs-child cost variances.
- **Entity Scope & Aggregation Grain:** Cleanly split per Slice 2 RBAC (`D-06`): `Q-KPI-08-A` (`ape_etl_writer` / `ape_ddl_owner` ONLY) queries Slice 2 `staging` tables (`1` row per `batch_id` + quarantine rule breakdown); `Q-KPI-08-B` (`ape_bi_reader`) returns `1` composite scalar DQ row over `ape_service` objects.
- **Exact Dependencies:**
  - `staging.ingestion_batch_log` *(Slice 2 `21` cols — isolated PG `16.14` dev validated; `Gate 8` prod PENDING)*: `batch_id`, `source_dataset_id`, `batch_status`, `pii_scan_status`, `source_row_count`, `accepted_inserted_count`, `accepted_updated_count`, `quarantined_row_count`, `received_at`, `committed_at`.
  - `staging.dq_quarantine` *(Slice 2 `14` cols)*: `quarantine_id`, `batch_id`, `source_dataset_id`, `source_row_num`, `target_table`, `rule_id`, `severity`, `error_reason`, `resolution_status`.
  - `ape_service.equipment_master` (`unit_id`, `install_date`), `ape_service.v_equipment_amc_status` (`active_contract_count`, `has_overlapping_active_contracts`), `ape_service.v_ticket_cost_summary` (`ticket_id`, `travel_cost_source`, `parts_cost_source`, `travel_cost_variance_inr`, `parts_cost_variance_inr`).
- **Traceability:** `REQ-SIM-13, 17, 21, 23`, `REQ-FUN-03`, `REQ-DAT-01, 02`, `REQ-NFR-02, 03, 04`, `REQ-SEC-02`; `FLD-055, 080, 134..135, 144..155`; `SMAP-043, 146, 185, 190` (`SRC-05, 06, 20, 22`); `VR-EQP-04`, `VR-AMC-04`, `VR-TKT-02`, `VR-TKT-08`, `VR-STG-01/02`. Slice 2 `14/14` PG `16.14` test matrix verified mass-balance, `PII_BLOCK`, and triggers. *(Discrepancy `D-03`: Batch 2–3 docs still describe staging DDL as unbuilt and `07` omits `FLD-055` & `FLD-147/148/150/151/152/153/155` under `REQ-KPI-08`.)*
- **Calculation Methodology:** `mass_balance_delta = source_row_count - (accepted_inserted_count + accepted_updated_count + quarantined_row_count)`; `vr_tkt_02_orphan_rate_pct = 100.0 * orphan_rows / NULLIF(source_row_count, 0)`; scalar curated CTEs prevent fan-out while computing `missing_install_date_pct`, `overlapping_active_amc_units`, and cost variance counts.
- **Blockers & Unknowns:** `REM-TECH-01` / `Gate 8` (`staging.*` shared/prod provisioning & BI summary view `SCR` if BI readers need quarantine summaries), `MC-06` / Stage 3B real exports (`0` loaded), `BA-02` / `OQ-19` (`PM06 -> PM01` orphan rate).
- **Validation & Reconciliation:** `chk_stg_batch_mass_balance` enforces `mass_balance_delta = 0` on `DRY_RUN_PASS` / `COMMITTED` batches (`PII_SCAN_STATUS = 'PASS_ZERO_PII'`).
- **Management Approval Requirements:** IT/DBA `Gate 8` role/DDL deployment (`OQ-21`), Stage 3B `Gate 5` DQ thresholds, `MC-05` Sponsor approval.

### 4.9 `REQ-KPI-09`: Spare Parts Consumption, Warranty Part Share & Lead-Time KPIs `[Conditional Tier 2]`
- **Identity & Priority:** `REQ-KPI-09` | `P3 - Could Have (Tier 2 / Enhancement)` | Evidence `E3` | Status: **`CONDITIONAL TIER 2`** *(Disabled Pending `PM12` Confirmation & Approved `SCR`)*.
- **Business Purpose:** Quantify consumed spare part `quantity` and generated `line_cost_inr` spend by `part_category`, warranty-covered parts %, and procurement lead-time variance (`actual_lead_time_days - standard_lead_time_days`) ONLY when Tier 2 `PM12` data is approved and loaded.
- **Entity Scope & Aggregation Grain:** `Q-KPI-09-A`: `(part_category, is_warranty_covered)`. `Q-KPI-09-B`: global summary + per-ticket reconciliation delta across `spare_parts_usage` and `v_ticket_cost_summary`. Executed by `ape_etl_writer` / `ape_ddl_owner` (or future SCR BI view); **disabled under active Slice 3 `SCR_AUTHORIZATION_ENABLED = False`**.
- **Exact Dependencies (`DEC-023` Clarification Enforced):**
  - `ape_service.spare_parts_usage`: `usage_id`, `ticket_id`, `part_sku`, **`quantity`** (`FLD-124`, `NUMERIC(10,2) NOT NULL CHECK (quantity > 0)`), `unit_cost_inr` (`FLD-125`), **`line_cost_inr`** (`FLD-126`, `NUMERIC(12,2) GENERATED ALWAYS AS (quantity * unit_cost_inr) STORED NOT NULL`), `is_warranty_covered`, `actual_lead_time_days`, `replaced_at`.
  - `ape_service.spare_parts_master`: `part_sku`, `part_name`, `part_category`, `uom`, `standard_unit_cost_inr`, `standard_lead_time_days`, `criticality_tier`, `active_flag`.
  - `ape_service.ref_part_categories`: `part_category_code`, `display_name`, `classification_status`, `active_flag`.
  - `ape_service.v_ticket_cost_summary`: `ticket_id`, **`child_parts_cost_inr`** (`Database_Schema.sql` `L583`), `authoritative_parts_cost_inr`, `parts_cost_source`.
- **Traceability:** `REQ-SIM-10, 16`, `REQ-DAT-03`, `REQ-NFR-02`; `22` `FLD-*` IDs (`FLD-021..024, 112..119, 121..129 [explicitly retaining FLD-124 quantity, FLD-125 unit_cost_inr, FLD-126 line_cost_inr], 141`); `SMAP-070, SMAP-073` (`SRC-12, 13`); `VR-PK-01/03`, `VR-REF-01/02`, `VR-PRT-01..03`, `VR-TKT-08`, `VR-NN-01`. `PG-T08` verified `GENERATED ALWAYS` `line_cost_inr = 2400.00` and `PG-S03` verified `chk_usage_qty_pos`. *(Explicitly addresses Discrepancies `D-01`, `D-02`, `D-05`, `D-06`.)*
- **Calculation Methodology:** Sums retained `spu.quantity` and `spu.line_cost_inr` (`SUM(spu.line_cost_inr)`), computes warranty-part share and average `actual_lead_time_days - standard_lead_time_days` (where both are non-NULL), and enforces three-way reconciliation (`Q-KPI-09-B`): `SUM(ROUND(spu.quantity * spu.unit_cost_inr, 2)) == SUM(spu.line_cost_inr) == SUM(tcs.child_parts_cost_inr)`.
- **Blockers & Unknowns:** `MC-02` / `MC-03` (`PM12` existence & format `OQ-05`), formal `SCR` to activate `PM12` in Slice 3 (`SCR_AUTHORIZATION_ENABLED = False`) and expose Tier 2 BI read view (`D-06`), Discrepancies `D-01` & `D-02`. Non-blocking for Stage 3B Gate 4 unlock (`REQ-SIM-16`).
- **Validation & Reconciliation:** `quantity > 0` (`VR-PRT-02`); `generated_col_delta_inr = 0.00`; `usage_vs_view_child_parts_delta_inr = 0.00`; per-ticket mismatch count = `0`.
- **Management Approval Requirements:** Written `MC-02`/`MC-03` `PM12` confirmation, Sponsor `SCR` approving `PM12` ingestion & Stage 5 activation.

---

## 5. Disposition of Schema Extensions (`EXT-01`–`EXT-10` — Zero Promotion to Base DDL)

Per Slice 4 governance safeguards, **none of `EXT-03`–`EXT-10` are promoted into SQL DDL** (`Database_Schema.sql` `v2.0` and `02_Staging_and_RBAC_Extensions.sql` remain byte-identical):

| Ext ID | Target Concept (`FLD-*`) | Baseline `07` Status | Current Slice 4 Disposition | Blocking Dependencies |
|---|---|---|---|---|
| `EXT-01` | `staging.dq_quarantine` (`FLD-146..150`) | `PROPOSED_SCHEMA_EXTENSION` | **Slice 2 Dev Implemented** (`14` cols in `02_Staging_and_RBAC_Extensions.sql`, PG `16.14` dev only; base DDL `v2.0` untouched; **`Gate 8` prod PENDING**) | `REM-TECH-01` / `Gate 8`, `D-03` |
| `EXT-02` | `staging.ingestion_batch_log` (`FLD-151..155`) | `PROPOSED_SCHEMA_EXTENSION` | **Slice 2 Dev Implemented** (`21` cols in `02_Staging_and_RBAC_Extensions.sql`, PG `16.14` dev only; base DDL `v2.0` untouched; **`Gate 8` prod PENDING**) | `REM-TECH-01` / `Gate 8`, `MC-06`, `D-03` |
| `EXT-03` | `v_ticket_cost_summary` (`assignment_count`, `parts_line_count`) (`FLD-156..157`) | `PROPOSED_SCHEMA_EXTENSION` | **Proposed Only — Not Exposed** (internal view CTEs only) | `MC-02`/`MC-03` `BA-07`, `OQ-13` + `SCR` |
| `EXT-04` | Derived SLAs `first_response_hours`, `resolution_hours_mttr` (`FLD-158..159`) | `PROPOSED_SCHEMA_EXTENSION` | **Proposed Stage 4/5 Concept Only — Blocked** | `MC-02` SLA calendar (`OQ-15`) |
| `EXT-05` | `plc_cycle_logs` (`PM14` / `DS-APE-06`, `FLD-160..168`) | `DEFERRED` | **Deferred Stage 6 — Strictly Absent** (`DEC-006`, `GAP-009`) | `MC-02`, `T09`, NDA, Stage 5 + Stage 6 `SCR` |
| `EXT-06` | `amc_master_agreements` blanket multi-unit header (`FLD-169`) | `UNKNOWN_REQUIRES_CONFIRMATION` | **Blocked / Unconfirmed** | `MC-02`, `PM05` sample (`OQ-12`) + `SCR` |
| `EXT-07` | `service_assignments.labour_cost_inr` (`FLD-170`) | `UNKNOWN_REQUIRES_CONFIRMATION` | **Blocked / Unconfirmed** | `MC-02`/`03`, `PM11` profiling (`OQ-13`) + `SCR` |
| `EXT-08` | `ref_failure_modes.attribution_group` (`FLD-171`) | `UNKNOWN_REQUIRES_CONFIRMATION` | **Blocked / Unconfirmed** | `MC-02`, `PM06` fault inspection (`OQ-16`) + `SCR` |
| `EXT-09` | `MTBF` KPI rule & interval unit (`FLD-172`) | `UNKNOWN_REQUIRES_CONFIRMATION` | **Hard Hold — Zero Formula Coded** | `MC-04` / `MC-02` (`OQ-07..10`) |
| `EXT-10` | GST basis (`FLD-173`) & `PM04` warranty start trigger (`FLD-174`) | `UNKNOWN_REQUIRES_CONFIRMATION` | **Blocked / Unconfirmed** | Finance GST (`OQ-14`) & `PM04` #2 (`OQ-17`) |

---

## 6. Automated QA Enforcement

Structural integrity, schema parity, `MTBF` hold enforcement, `REQ-KPI-09` source-field retention (`quantity`, `line_cost_inr`), retired `SMAP-123`/`125` exclusion, Track 2 isolation, `EXT-03`–`10` non-promotion, and `10/10` protected baseline SHA-256 verification are continuously checked by [validate_slice4_kpi_spec.py](file:///D:/AureoleBI/scripts/qa/validate_slice4_kpi_spec.py).
