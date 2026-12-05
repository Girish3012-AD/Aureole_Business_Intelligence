# Workstream B — Authoritative Governance Status & Categorized Blocker Register

**Classification:** `WORKSTREAM B — FINDINGS VERIFICATION AND REMEDIATION PLANNING`  
**Governance Integrity Statement:** Zero governance metrics changed as a result of Workstream A or Workstream B.

---

## 1. Preserved Official Track 1 Governance Posture

| Governance Gate / Metric | Official Verified Status (`2026-12-05`) | Source Authority |
|---|---|---|
| Management Confirmations `MC-01` to `MC-06` | **`PENDING`** (`0 / 6` confirmed) | [Batch4_MC_Confirmation_Register.md](file:///D:/AureoleBI/02_Data_Readiness/Batch4_MC_Confirmation_Register.md) |
| Real APE Company Exports Received | **`0` files received** (`PM01`, `PM04`, `PM05`, `PM06` = unreceived) | [Project_Status.md](file:///D:/AureoleBI/00_Project_Management/Project_Status.md) |
| Management-Approved Requirements | **`0 / 52`** | [05_Comprehensive_Business_Requirements_Catalogue.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/05_Comprehensive_Business_Requirements_Catalogue.xlsx) |
| Management-Approved KPIs | **`0 / 9`** (`7` `PROPOSED`, `1` `BLOCKED` `MTBF`, `1` `CONDITIONAL TIER 2`) | [Decision_Log.md (`DEC-024`)](file:///D:/AureoleBI/00_Project_Management/Decision_Log.md) |
| Stage 3B Official Status | **`BLOCKED`** (`1 MET`, `4 PARTIAL`, `5 NOT MET` of 10 Entry Gates) | [Stage_3B_Readiness_Checklist.md](file:///D:/AureoleBI/03_Database_Architecture/Stage_3B_Preparation/Stage_3B_Readiness_Checklist.md) |
| Stage 5 (BI & Dashboards) Official Status | **`NOT STARTED`** | [Project_Status.md](file:///D:/AureoleBI/00_Project_Management/Project_Status.md) |
| `PM11` / `PM12` Scope Posture | **Excluded absent formal `SCR`** (`SCR_AUTHORIZATION_ENABLED = False`) | [Batch4_PM_Data_Request_Package.md](file:///D:/AureoleBI/02_Data_Readiness/Batch4_PM_Data_Request_Package.md) & `contracts.py` |

---

## 2. Categorized Blocker Register

### 2.1 Technical Blockers (`TB-*`)
- **`TB-01` (`CF-07`):** Slice 3 `gatekeeper_cli.py` refuses any non-fixture landing path; zero production/Stage 3B ingestion ETL module exists yet in tracked `scripts/` repo (`run_dryrun_pipeline.py` is synthetic WA-only).
- **`TB-02` (`CF-08`):** Absence of tracked repo `TRIM(UPPER())` identifier normalization & intra-batch collision handler + optional DDL canonical unique index (`MAP-046` defect).
- **`TB-03` (`CF-05`):** No verified target/transformation in tracked DDL/ETL for inline `PM06.engineer_id` (`service_tickets` lacks col; `service_assignments.assigned_at` unmapped; width `20` vs `30`; BI read grant missing).
- **`TB-04` (`CF-06`):** Lack of bounded `.docx` XML parsing & scanned-PDF handling in Slice 3 + SQL `chk_stg_batch_filename_fmt` if Word/scanned `PM04` files arrive.
- **`TB-05` (`REM-TECH-01` / `CF-10`):** Production DB login accounts (`ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader` members) & secret manager `.env` not yet provisioned (`Gate 8`), and two-script staging deployment requires explicit runbook / Stage 3B `v3.0` promotion.

### 2.2 Management Blockers (`MB-*`)
- **`MB-01` (`MC-01`):** Legal entity boundary confirmation (`APE` vs `APT`, `MAH`, `Auraazion`, `Adyukta`, `Mackea`, `Horus`).
- **`MB-02` (`MC-04` & `Gate 2`):** Formal MD/Leadership Pilot #1 Service Analytics mandate and KPI scope approval (`0/9` KPIs, including `4` `MTBF` criteria).
- **`MB-03` (`MC-05` & `Gate 10`):** Named accountable internal Management Sponsor for `SCR` approvals & Stage 3B sign-off.
- **`MB-04` (`MC-02` & `MC-03`):** Formal answers on ERP/Tally/Excel systems (`T01`–`T07`), AMC rules, GST tax basis, SLA calendars, and `PM04` warranty trigger (`BA-01`–`BA-08`).

### 2.3 Data-Owner Blockers (`DB-*`)
- **`DB-01` (`MC-06` & `Gate 3`/`Gate 5`):** No named APE Data Owner appointed; `0` real `PM01`, `PM04`, `PM05`, `PM06` sample deliveries received.
- **`DB-02` (`Gate 7` & `CP-02`):** Signed [Data_Governance_and_Anonymisation_Checklist.md](file:///D:/AureoleBI/02_Data_Readiness/Data_Governance_and_Anonymisation_Checklist.md) & offline `CUST_*`/`ENG_*` mapping custody confirmation pending.
- **`DB-03` (`CF-01`, `CF-03`, `CF-08`, `CF-06`):** Data Owner rulings pending on surrogate/policy code lengths (`<=20` vs `>20`), case/whitespace duplicate collision tie-breaking (`CF-08`), and accepted `PM04` file format (`.pdf`/`.txt`/`.xlsx` vs `.docx`).

### 2.4 Security Blockers (`SB-*`)
- **`SB-01` (`CF-07` & `AUD-04`/`AUD-05`):** Security design & review required before relaxing or adding any authorized out-of-repo landing mode to `gatekeeper_cli.py` (preventing accidental PII landing in Git or bypass of symlink/TOCTOU checks).
- **`SB-02` (`CF-09` & `CP-01`):** Replace syntactic `MC06_REF_RE` sole reliance with an authorized Data Owner `MC-06` release-reference verification registry for live ingestion.
- **`SB-03` (`Gate 8`):** Secret management & host ACL hardening on dedicated production/Stage-3B PostgreSQL & file landing volume (`0` credentials in Git).

### 2.5 Documentation Blockers (`DOCB-*`)
- **`DOCB-01` (`CF-01`–`CF-04`, `REM-TECH-02`):** Deferred spec prose width typos across `PM01`, `PM05`, `PM06`, `Batch4_PM_Data_Request_Package.md` (`customer_id 30->20`, `region 40->50`, `warranty_policy_id 30->20`, `severity 20->30`, `engineer_id 30->20`) + `TEMPLATE!MAP-046` missing `UPPER()` (`CF-08`).
- **`DOCB-02` (`CF-06`, `CF-07`):** Reconcile `Stage_3B_Ingestion_Workflow.md` Steps 1 & 4 on-disk `data/raw/` wording with final approved landing design (`Opt L1`), and align `PM04` `.docx` wording (`Template E` / Checklist).
- **`DOCB-03` (`CF-10`):** Reconcile frozen `07!ALN-17`, `Data_Dictionary.xlsx`, and `Database_ERD.mmd` with Slice 2 `02_Staging_and_RBAC_Extensions.sql` upon Stage 3B `Updated_*` cycle.

### 2.6 Scope Blockers (`SCB-*`)
- **`SCB-01` (`CF-05` / Gate 3):** `PM11` (`service_assignments`, `engineer_reference`) & `PM12` (`spare_parts_*`) remain blocked under `contracts.SCR_AUTHORIZATION_ENABLED = False`; populating `service_assignments` from inline `PM06.engineer_id` requires explicit `SCR` / Gate 3 scope ruling.
- **`SCB-02` (`M01–M18`, `I01–I14`, `PM14`):** Manufacturing, inventory, and PLC cycle logs excluded unless separate formal `SCR`s and Stage 6 scope are authorized.
