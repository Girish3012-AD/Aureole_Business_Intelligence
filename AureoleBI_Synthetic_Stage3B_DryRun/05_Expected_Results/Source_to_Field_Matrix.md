# Workstream A — Phase 2 Source-to-Field Matrix & Conflict Register (`PM01`, `PM04`, `PM05`, `PM06`)

**Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`  
**Authoritative Schema Baseline:** `03_Database_Architecture/SQL/Database_Schema.sql` (`v2.0` — PostgreSQL `16.14 PASS`) & `02_Staging_and_RBAC_Extensions.sql` (`Slice 2`)  
**Companion Specifications:** `PM01_Equipment_Master_Specification.md`, `PM04_Warranty_Document_Extraction_Checklist.md`, `PM05_AMC_Register_Specification.md`, `PM06_Service_Tickets_Specification.md`, `07_Field_Level_Data_Requirements.xlsx` (`FLD-001`–`FLD-174`), `TEMPLATE_Source_to_Target_Mapping.xlsx`

---

## 1. Specification-vs-Schema / Codebase Conflict Register (Unmodified Baselines Preserved)

These conflicts were identified across the Stage 3B source markdown specifications, PostgreSQL `Database_Schema.sql` (`v2.0`), `02_Staging_and_RBAC_Extensions.sql`, and Slice 3 `scripts/ingestion/` contracts. Per Workstream A governance rules, **no authoritative schema, spec, or ingestion file was altered**; instead, each discrepancy is explicitly logged and tested in this dry run.

| Conflict ID | Source A | Source B | Discrepancy Details | Dry-Run Resolution / Handling Strategy |
|---|---|---|---|---|
| `CF-01` | `PM01` & `PM05` Specs (`VARCHAR(30)`) | `Database_Schema.sql` `v2.0` (`customer_reference.customer_id`, `equipment_master.customer_id`, `amc_contracts.customer_id` = `VARCHAR(20)`) | Spec markdown permits up to 30 chars; DDL limits surrogate ID to 20 chars (`ALN-06` notes DDL overrides spec). | Valid synthetic rows use `CUST_0001`..`CUST_0040` (9 chars); adversarial `DEF-018` tests a 25-char `CUST_SYNTHETIC_LONG_00001` to verify PG `22001` truncation/rejection at `VARCHAR(20)`. |
| `CF-02` | `PM01` Spec (`region VARCHAR(40)`) | `Database_Schema.sql` `v2.0` (`customer_reference.region VARCHAR(50)`) | DDL permits 50 chars vs 40 chars in `PM01` spec prose. | Keep valid regions `<= 40` chars (`West`, `North`, `South`, `East`, `Central`, `Export`); verify DDL `VARCHAR(50)` bound in test. |
| `CF-03` | `PM01` Spec (`warranty_policy_id VARCHAR(30)`) | `Database_Schema.sql` `v2.0` (`warranty_reference` & `equipment_master` `VARCHAR(20)`) | DDL `VARCHAR(20)` overrides `PM01` spec `VARCHAR(30)` (`ALN-07`). | Valid policies use `WPOL_SYN_01`..`WPOL_SYN_18` (`<= 12` chars); adversarial `DEF-018` checks `> 20` chars rejection. |
| `CF-04` | `PM06` Spec (`severity VARCHAR(20)`) | `Database_Schema.sql` `v2.0` (`service_tickets.severity VARCHAR(30)`) | DDL permits 30 chars vs 20 chars in `PM06` spec prose (`ALN-11`). | Valid severities stay `<= 20` chars (`Critical`, `High`, `Medium`, `Low`, `Unclassified`). |
| `CF-05` | `PM06` Spec & `pii_scanner.py` (`engineer_id` inline in `PM06`, `^ENG_...` checked by `ANON-03`) | `Database_Schema.sql` `v2.0` (`service_tickets` has NO `engineer_id` column; `service_assignments.engineer_id` belongs to `PM11`) + `contracts.py` (`PM11` excluded) | `PM06` allows optional inline `engineer_id`, and Slice 3 `pii_scanner.py` enforces `ANON-03` on it, yet `service_tickets` in PostgreSQL has no `engineer_id` column and `PM11` is blocked absent `SCR`. | Stage 3B ETL validates/scans inline `engineer_id` (`ENG_0001`..) via `ANON-03` at pre-ingestion, records the inline column as a Stage 4 / `MC-02` routing candidate, and loads `service_tickets` without inventing DDL columns (`engineer_reference`/`service_assignments` remain deferred unless `PM11`/inline split is approved). |
| `CF-06` | `PM04_Warranty_Document_Extraction_Checklist.md` ("DOCUMENTARY POLICY ARTIFACT ONLY — NOT CSV row request") | `scripts/ingestion/contracts.py` (`SUPPORTED_DATASET_FORMATS["PM04"] = {"pdf", "txt", "xlsx", "csv"}`) | Gate 3 spec expects documentary PDF/Word/boilerplate policies (extracted manually into `warranty_reference`), while Slice 3 gatekeeper also allows `xlsx`/`csv` for `PM04`. | Authoritative source artifacts generated as mock documentary `.txt` and `.pdf` policy files/clauses (`SYNTHETIC TEST DOCUMENT — NOT AN ACTUAL APE RECORD`, 18 docs) AND extracted via deterministic checklist parser into `warranty_reference` structured JSON/CSV in `02_Valid_Datasets/`. |
| `CF-07` | `02_Staging_and_RBAC_Extensions.sql` (`raw_storage_relpath` MUST match `^data/raw/BATCH_...`) | `scripts/ingestion/contracts.py` & `receipt_verifier.py` (`PERMITTED_FIXTURES_DIR = scripts/ingestion/fixtures`; `PROHIBITED_DATA_DIRS = (data/raw, data/staging, data/processed)`) | SQL metadata enforces string `data/raw/...`, whereas Slice 3 CLI rejects any on-disk path inside `data/raw/` OR outside `scripts/ingestion/fixtures/`. | Never create `data/raw/` on disk. Pass metadata string `data/raw/<batch_id>/<filename>` inside manifests for PostgreSQL `chk_stg_batch_rawpath_fmt` testing while proving `gatekeeper_cli.py` fail-closed containment (`EXIT=3`) outside `scripts/ingestion/fixtures`. |
| `CF-08` | `PM01` Spec (`VR-EQP-01`: duplicate check on `TRIM(UPPER(unit_id))`) | `Database_Schema.sql` (`equipment_master.unit_id` PK uses binary PostgreSQL equality) | Raw SQL `PRIMARY KEY` would accept `"eq_syn_0001"` alongside `"EQ_SYN_0001"` unless canonicalized in staging. | Staging validator normalizes `TRIM(UPPER(unit_id))` before DB load so case/whitespace duplicates (`DEF-005`) are quarantined rather than silently inserted as distinct units. |
| `CF-09` | Stage 3B workflow / `contracts.py` (`receipt_verifier.py` enforces `MC06_REF_RE` and `TARGET_ENTITY_CODE="APE"`) | Live repo governance (`MC-01`–`MC-06 = PENDING`; real `mc06_release_ref` does not exist yet) | Real Stage 3B Step 1/Step 3 cannot pass without genuine Data Owner sign-off (`MC-06`). | Step 1 (real receipt) & Step 3 (`MC-01`–`MC-06`) & Step 14 (Sponsor sign-off) are marked **`BLOCKED / NOT EXECUTED`** in the 14-step log; synthetic dry run uses explicit token `SYNTH-DRYRUN-MC06-000` (`data_classification="SYNTHETIC_FIXTURE"`) strictly on disposable synthetic data. |
| `CF-10` | `07_Field_Level_Data_Requirements.xlsx` (`ALN-17`: `staging.*` flagged `PROPOSED_SCHEMA_EXTENSION`) | `03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql` (Slice 2 companion SQL) | `Database_Schema.sql` (`v2.0`) alone contains 14 `ape_service` tables; `staging.ingestion_batch_log`, `staging.dq_quarantine`, and 3 RBAC roles live in `02_Staging_and_RBAC_Extensions.sql`. | Dry run executes BOTH `Database_Schema.sql` (`v2.0`) and `02_Staging_and_RBAC_Extensions.sql` sequentially on disposable PG `16.14` to validate complete end-to-end staging, quarantine triggers, and RBAC least-privilege separation. |

---

## 2. Source-to-Field Matrix (`PM01`, `PM04`, `PM05`, `PM06`)

Complete field-by-field mapping is stored in both Markdown below and machine-readable CSV at [Source_to_Field_Matrix.csv](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/05_Expected_Results/Source_to_Field_Matrix.csv).

### 2.1 `PM01` — Equipment Master / Installed Base Register (`equipment_master` + `customer_reference` + `ref_client_segments`)

| Source Col (`PM01`) | Map ID | Target Schema.Table.Column | DDL Type | Nullable | Default / Transformation | Validation & Gatekeeper Rules |
|---|---|---|---|---|---|---|
| `unit_id` | `MAP-046` | `ape_service.equipment_master.unit_id` | `VARCHAR(30)` | `NO` (PK) | `TRIM(UPPER(unit_id))` canonical key in staging | `VR-EQP-01` dup check (`TRIM(UPPER)`), `chk_equip_text_nonblank`, `23505` PK |
| `model_type` | `MAP-047` | `ape_service.equipment_master.model_type` | `VARCHAR(60)` | `NO` | `TRIM(model_type)` | `chk_equip_text_nonblank`, `23502` |
| `product_family` | `MAP-048` | `ape_service.equipment_master.product_family` | `VARCHAR(40)` | `NO` | `TRIM(product_family)` (`Autoclave`, `PSG`, `ETO_Sterilizer`, `Distillation_Plant`, etc.) | `chk_equip_text_nonblank`, `23502` |
| `chamber_capacity_liters` | `MAP-049` | `ape_service.equipment_master.chamber_capacity_liters` | `INTEGER` | `YES` | Parse positive integer or `NULL` | `VR-EQP-02`: `chk_capacity_positive` (`NULL OR > 0`) |
| `control_type` | `MAP-050` | `ape_service.equipment_master.control_type` | `VARCHAR(30)` | `NO` | `COALESCE(NULLIF(TRIM(v),''), 'Unknown')` | `VR-EQP-07`: `chk_equip_text_nonblank` (`DEFAULT 'Unknown'`) |
| `customer_id` | `MAP-051` / `MAP-026` | `ape_service.customer_reference.customer_id` & `equipment_master.customer_id` | `VARCHAR(20)` (`CF-01`) | `NO` (PK/FK) | Pre-anonymised surrogate (`CUST_0001`) upserted into `customer_reference` before `equipment_master` | `ANON-01` (`^CUST_[A-Za-z0-9_-]+$`), `chk_customer_id_format`, `FK` (`23503`) |
| `client_segment` | `MAP-027` | `ape_service.customer_reference.client_segment` | `VARCHAR(40)` | `NO` (FK) | Lookup `ref_client_segments`; unmapped logged `WARNING` & mapped `'UNCLASSIFIED'` | `VR-CUS-02`: `FK -> ref_client_segments` |
| `region` | `MAP-028` | `ape_service.customer_reference.region` | `VARCHAR(50)` (`CF-02`) | `NO` | Coarse region only (`West`, `North`, etc.); blank -> `'Unknown'` | `ANON-02` (no PIN/phone/email), `chk_cust_geo_nonblank` |
| `state_or_country` | `MAP-029` | `ape_service.customer_reference.state_or_country` | `VARCHAR(60)` | `NO` | State/country only (`Maharashtra`, `Gujarat`, etc.); blank -> `'Unknown'` | `ANON-02`, `chk_cust_geo_nonblank` |
| `is_key_account` *(optional S01/PM01)* | `MAP-030` | `ape_service.customer_reference.is_key_account` | `BOOLEAN` | `NO` | Parse boolean or `DEFAULT FALSE` | Type coercion check |
| `active_flag` *(optional S01/PM01)* | `MAP-031` | `ape_service.customer_reference.active_flag` | `BOOLEAN` | `NO` | Parse boolean or `DEFAULT TRUE` | Type coercion check |
| `warranty_policy_id` | `MAP-052` | `ape_service.equipment_master.warranty_policy_id` | `VARCHAR(20)` (`CF-03`) | `YES` (FK) | `TRIM`; `NULL` if none | `FK -> warranty_reference` (`23503`) |
| `manufacturing_year` | `MAP-053` | `ape_service.equipment_master.manufacturing_year` | `SMALLINT` | `YES` | Parse 4-digit year or `NULL` | `VR-EQP-08`: `chk_mfg_year` (`NULL OR 1995..2035`) |
| `dispatch_date` | `MAP-054` | `ape_service.equipment_master.dispatch_date` | `DATE` | `YES` | Parse `YYYY-MM-DD` (stage warns if null) | ISO date parse |
| `install_date` | `MAP-055` | `ape_service.equipment_master.install_date` | `DATE` | `YES` (`DEC-009`) | Nullable per `ISS-3A-02` (`VR-EQP-04`) | `chk_install_after_dispatch` (`>= dispatch_date`) |
| `sat_date` | `MAP-056` | `ape_service.equipment_master.sat_date` | `DATE` | `YES` | Parse `YYYY-MM-DD` or `NULL` | `VR-EQP-05`: `chk_sat_after_install` (`>= install_date`) |
| `warranty_start_date` | `MAP-057` | `ape_service.equipment_master.warranty_start_date` | `DATE` | `YES` | Parse `YYYY-MM-DD` or `NULL` | `VR-EQP-06`: paired with `warranty_end_date` |
| `warranty_end_date` | `MAP-058` | `ape_service.equipment_master.warranty_end_date` | `DATE` | `YES` | Parse `YYYY-MM-DD` or `NULL` | `VR-EQP-06`: `chk_warranty_dates` (`>= warranty_start_date`) |
| `lifecycle_status` | `MAP-059` | `ape_service.equipment_master.lifecycle_status` | `VARCHAR(30)` | `NO` | `COALESCE(NULLIF(TRIM(v),''), 'Unknown')` | `VR-EQP-07`: `chk_equip_text_nonblank` (`DEFAULT 'Unknown'`) |

### 2.2 `PM04` — Documentary Warranty Terms & Policy (`warranty_reference`)

| Source Attribute (`PM04` 9-Point Checklist) | Map ID | Target Schema.Table.Column | DDL Type | Nullable | Extraction & Normalization Rule | Validation & Gatekeeper Rules |
|---|---|---|---|---|---|---|
| `warranty_policy_id` | `MAP-034` | `ape_service.warranty_reference.warranty_policy_id` | `VARCHAR(20)` (`CF-03`) | `NO` (PK) | Extracted policy ID (`WPOL_SYN_01`..`18`) | `LENGTH(TRIM) > 0`, PK (`23505`) |
| `model_type` | `MAP-035` | `ape_service.warranty_reference.model_type` | `VARCHAR(60)` | `NO` | Extracted equipment model covered | `chk_war_model_nonblank` |
| `standard_warranty_months` | `MAP-036` | `ape_service.warranty_reference.standard_warranty_months` | `SMALLINT` | `NO` | Parse integer months from policy clause | `chk_warranty_months` (`0..120`, `BA-08`) |
| `parts_covered` | `MAP-037` | `ape_service.warranty_reference.parts_covered` | `BOOLEAN` | `NO` | Boolean parsed (`DEFAULT TRUE`) | Type check |
| `labour_covered` | `MAP-038` | `ape_service.warranty_reference.labour_covered` | `BOOLEAN` | `NO` | Boolean parsed (`DEFAULT TRUE`) | Type check |
| `travel_covered` | `MAP-039` | `ape_service.warranty_reference.travel_covered` | `BOOLEAN` | `NO` | Boolean parsed (`DEFAULT FALSE`) | Type check |
| `consumables_excluded` | `MAP-040` | `ape_service.warranty_reference.consumables_excluded` | `BOOLEAN` | `NO` | Boolean parsed (`DEFAULT TRUE`) | Type check |
| `exclusions_summary` | `MAP-041` | `ape_service.warranty_reference.exclusions_summary` | `TEXT` | `YES` | Redacted policy clause summary (no client names/PII) | `ANON-04`, `ANON-02`, `ANON-05` (`pdf_text` / `line`) |
| `effective_from` | `MAP-042` | `ape_service.warranty_reference.effective_from` | `DATE` | `NO` | Parse `YYYY-MM-DD` | `23502`, paired with `effective_to` |
| `effective_to` | `MAP-043` | `ape_service.warranty_reference.effective_to` | `DATE` | `YES` | Parse `YYYY-MM-DD` or `NULL` | `chk_warranty_eff_dates` (`effective_to IS NULL OR >= effective_from`) |
| `active_flag` | `MAP-044` | `ape_service.warranty_reference.active_flag` | `BOOLEAN` | `NO` | Boolean parsed (`DEFAULT TRUE`) | Type check |

*(Documentary attributes #2 Trigger Rule `MC-02/BA-03` & #9 Goodwill/Warranty Override Rule are captured in the documentary extraction metadata register for Stage 4/MC-02 sign-off without altering DDL `v2.0`.)*

### 2.3 `PM05` — AMC Contract Register (`amc_contracts` + `ref_amc_contract_types`)

| Source Col (`PM05`) | Map ID | Target Schema.Table.Column | DDL Type | Nullable | Transformation / Cleaning Rule | Validation & Gatekeeper Rules |
|---|---|---|---|---|---|---|
| `amc_contract_id` | `MAP-062` | `ape_service.amc_contracts.amc_contract_id` | `VARCHAR(30)` | `NO` (PK) | `TRIM(amc_contract_id)` | `VR-AMC-05` dup/null check, `chk_amc_text_nonblank`, `23505` |
| `unit_id` | `MAP-063` | `ape_service.amc_contracts.unit_id` | `VARCHAR(30)` | `NO` (FK) | `TRIM(UPPER(unit_id))` match `equipment_master` | `VR-AMC-01`: `FK -> equipment_master` (`23503`) |
| `customer_id` | `MAP-064` | `ape_service.amc_contracts.customer_id` | `VARCHAR(20)` (`CF-01`) | `NO` (FK) | Surrogate `^CUST_...` | `ANON-01` required column, `FK -> customer_reference` (`23503`) |
| `contract_type` | `MAP-065` | `ape_service.amc_contracts.contract_type` | `VARCHAR(40)` | `NO` (FK) | Lookup `ref_amc_contract_types`; unmapped logged `WARNING` & mapped `'UNCLASSIFIED'` | `VR-AMC-01`: `FK -> ref_amc_contract_types` |
| `start_date` | `MAP-066` | `ape_service.amc_contracts.start_date` | `DATE` | `NO` | Parse `YYYY-MM-DD` | `23502` NOT NULL |
| `end_date` | `MAP-067` | `ape_service.amc_contracts.end_date` | `DATE` | `NO` | Parse `YYYY-MM-DD` | `VR-AMC-02`: `chk_amc_dates` (`end_date >= start_date`) |
| `annual_fee_inr` | `MAP-068` | `ape_service.amc_contracts.annual_fee_inr` | `NUMERIC(12,2)` | `NO` | Parse numeric INR (`>= 0`, `DEFAULT 0.00`) | `VR-AMC-03`: `chk_amc_fee_nonneg` |
| `entitled_pm_visits` | `MAP-069` | `ape_service.amc_contracts.entitled_pm_visits` | `SMALLINT` | `NO` | Parse integer (`>= 0`, `DEFAULT 0`) | `VR-AMC-03`: `chk_amc_pm_visits` |
| `renewal_status` | `MAP-070` | `ape_service.amc_contracts.renewal_status` | `VARCHAR(30)` | `NO` | `COALESCE(NULLIF(TRIM(v),''), 'Pending')` | `chk_amc_text_nonblank` + `v_equipment_amc_status` `'Cancelled'` check |

### 2.4 `PM06` — Service Tickets & Breakdown Log (`service_tickets` + `ref_ticket_types` + `ref_failure_modes`)

| Source Col (`PM06`) | Map ID | Target Schema.Table.Column | DDL Type | Nullable | Transformation / Cleaning Rule | Validation & Gatekeeper Rules |
|---|---|---|---|---|---|---|
| `ticket_id` | `MAP-079` | `ape_service.service_tickets.ticket_id` | `VARCHAR(30)` | `NO` (PK) | `TRIM(ticket_id)` | PK uniqueness (`23505`), `chk_tkt_text_nonblank` |
| `unit_id` | `MAP-080` | `ape_service.service_tickets.unit_id` | `VARCHAR(30)` | `NO` (FK) | `TRIM(UPPER(unit_id))` match `equipment_master` | `VR-TKT-02`: orphan quarantined (`23503`) |
| `amc_contract_id` | `MAP-081` | `ape_service.service_tickets.amc_contract_id` | `VARCHAR(30)` | `YES` (FK) | `NULL` if blank | `VR-TKT-02`: `FK -> amc_contracts` (`23503`) |
| `parent_ticket_id` | `MAP-082` | `ape_service.service_tickets.parent_ticket_id` | `VARCHAR(30)` | `YES` (FK) | Root tickets ordered before child tickets | `chk_no_self_parent` (`<> ticket_id`), self-FK (`23503`) |
| `reported_at` | `MAP-083` | `ape_service.service_tickets.reported_at` | `TIMESTAMPTZ` | `NO` | Parse ISO/IST (`+05:30`) timestamp | `23502` NOT NULL |
| `first_response_at` | `MAP-084` | `ape_service.service_tickets.first_response_at` | `TIMESTAMPTZ` | `YES` | Parse timestamp or `NULL` | `chk_first_resp_dates` (`>= reported_at`) |
| `resolved_at` | `MAP-085` | `ape_service.service_tickets.resolved_at` | `TIMESTAMPTZ` | `YES` | Parse timestamp or `NULL` | `chk_ticket_dates` (`>= reported_at`) |
| `ticket_type` | `MAP-086` | `ape_service.service_tickets.ticket_type` | `VARCHAR(40)` | `NO` (FK) | Lookup `ref_ticket_types`; unmapped -> `'UNCLASSIFIED'` + `WARNING` | `FK -> ref_ticket_types` |
| `failure_mode` | `MAP-087` | `ape_service.service_tickets.failure_mode` | `VARCHAR(60)` | `NO` (FK) | Lookup `ref_failure_modes`; unmapped -> `'UNCLASSIFIED'` + `WARNING` | `FK -> ref_failure_modes` |
| `severity` | `MAP-088` | `ape_service.service_tickets.severity` | `VARCHAR(30)` (`CF-04`) | `NO` | `COALESCE(NULLIF(TRIM(v),''), 'Unclassified')` | `chk_tkt_text_nonblank` (`DEFAULT 'Unclassified'`) |
| `ticket_status` | `MAP-089` | `ape_service.service_tickets.ticket_status` | `VARCHAR(30)` | `NO` | `COALESCE(NULLIF(TRIM(v),''), 'Open')` | `chk_tkt_text_nonblank` (`DEFAULT 'Open'`) |
| `is_warranty_claim` | `MAP-090` | `ape_service.service_tickets.is_warranty_claim` | `BOOLEAN` | `NO` | Parse boolean (`DEFAULT FALSE`) | Type check |
| `downtime_hours` | `MAP-091` | `ape_service.service_tickets.downtime_hours` | `NUMERIC(8,2)` | `YES` | Parse non-neg numeric; warn in `staging.dq_quarantine` if `> 720` | `chk_downtime_nonneg` (`>= 0`) + warning threshold `720` |
| `first_time_fix_flag` | `MAP-092` | `ape_service.service_tickets.first_time_fix_flag` | `BOOLEAN` | `YES` | Parse boolean or `NULL` | Type check |
| `repeat_visit_flag` | `MAP-093` | `ape_service.service_tickets.repeat_visit_flag` | `BOOLEAN` | `NO` | Parse boolean (`DEFAULT FALSE`) | Type check |
| `travel_cost_inr` | `MAP-094` | `ape_service.service_tickets.travel_cost_inr` | `NUMERIC(12,2)` | `NO` | Parse `>= 0` (`DEFAULT 0.00`) | `chk_ticket_costs_nonneg` |
| `labour_cost_inr` | `MAP-095` | `ape_service.service_tickets.labour_cost_inr` | `NUMERIC(12,2)` | `NO` | Parse `>= 0` (`DEFAULT 0.00`) | `chk_ticket_costs_nonneg` |
| `parts_cost_inr` | `MAP-096` | `ape_service.service_tickets.parts_cost_inr` | `NUMERIC(12,2)` | `NO` | Parse `>= 0` (`DEFAULT 0.00`) | `chk_ticket_costs_nonneg` |
| `resolution_summary` | `MAP-097` | `ape_service.service_tickets.resolution_summary` | `TEXT` | `YES` | Free text scrubbed (`ANON-04` / `ANON-02` / `ANON-05`) | Slice 3 regex scan (`ANON-04`, `ANON-02`, `ANON-05`) |
| `engineer_id` *(optional inline per `PM06` spec; `CF-05`)* | `MAP-102` (deferred `PM11`) | *Inline staging validation only; NOT in `service_tickets` DDL `v2.0`* | `VARCHAR(20)` | `YES` | Checked by Slice 3 `ANON-03` (`^ENG_[A-Za-z0-9_-]+$`); NOT inserted into `service_tickets` (`CF-05`) | `ANON-03` (`INVALID_ENGINEER_SURROGATE`) |
