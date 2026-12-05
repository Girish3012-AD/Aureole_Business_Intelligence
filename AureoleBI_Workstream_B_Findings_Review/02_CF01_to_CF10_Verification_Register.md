# Workstream B — CF-01 through CF-10 Verification & Classification Register

**Classification:** `WORKSTREAM B — FINDINGS VERIFICATION AND REMEDIATION PLANNING`  
**Verification Method:** Direct line-by-line inspection against authoritative Track 1 artifacts, Workstream A raw inputs/scripts, and read-only Python/CLI checks.

---

## 1. Classification & Severity Summary (`10` Findings)

| Metric Category | Breakdown | Count | Finding IDs |
|---|---|---|---|
| **Verification Status** | Verified Against Source Artifacts (`10`) | `10 / 10` | `CF-01`–`CF-10` *(with specific unexecuted WA runtime sub-claims explicitly flagged inside `CF-02`, `CF-03`, `CF-04`, and intra-batch `CF-08`)* |
| **By Primary Classification** | `CONFIRMED DEFECT` | `1` | `CF-08` |
| | `SPECIFICATION CONFLICT` | `2` | `CF-01`, `CF-03` |
| | `MAPPING GAP` | `1` | `CF-05` |
| | `SECURITY RESTRICTION` *(with live `DESIGN LIMITATION`)* | `1` | `CF-07` |
| | `DESIGN LIMITATION` *(with `.docx`/PDF conflict)* | `1` | `CF-06` |
| | `DOCUMENTATION ISSUE` | `3` | `CF-02`, `CF-04`, `CF-10` |
| | `ACCEPTED BEHAVIOR` *(with governance `SECURITY RESTRICTION`)* | `1` | `CF-09` |
| | `UNVERIFIED` *(whole finding)* | `0` | — |
| **By Severity** | `CRITICAL` | `1` | `CF-07` |
| | `HIGH` | `2` | `CF-05`, `CF-08` |
| | `MEDIUM` | `4` | `CF-01`, `CF-03`, `CF-06`, `CF-10` |
| | `LOW` | `2` | `CF-02`, `CF-04` |
| | `INFORMATIONAL` | `1` | `CF-09` |

---

## 2. Detailed Verification Records (`CF-01`–`CF-10`)

### `CF-01` — `PM01` & `PM05` `customer_id` Width Mismatch (`VARCHAR(30)` vs `VARCHAR(20)`)
- **Original Claim (WA `Source_to_Field_Matrix.md` §1):** `PM01` & `PM05` specs permit `VARCHAR(30)`; `Database_Schema.sql` limits `customer_id` to `VARCHAR(20)`. `DEF-018` tests a 25-char value.
- **Verified Source Evidence:**
  - `PM01_Equipment_Master_Specification.md:L29` & `Batch4_PM_Data_Request_Package.md:L43`: `customer_id` listed as `VARCHAR(30)`.
  - `PM05_AMC_Register_Specification.md:L27` & `Batch4_PM_Data_Request_Package.md:L104`: `customer_id` listed as `VARCHAR(30)`.
  - `Database_Schema.sql:L135,L180,L215`, `Data_Dictionary.xlsx!R27,52,65`, `TEMPLATE!MAP-026,051,064`: all define `VARCHAR(20)`.
  - `07_Field_Level_Data_Requirements.xlsx!ALN-06` (`Audit O-03`) & `DEC-020` `(4)` already recognize and defer this `PM01` typo *(note: `07` omitted mentioning `PM05` & `Batch4_PM_Data_Request_Package`)*.
- **Dry-Run Verification:** `PM01_SYNTHETIC_DEF018_excess_length.csv` tested `CUST_SYNTHETIC_LONG_00001` (`25` chars) and failed in PG with `22001: value too long for type character varying(20)`. Valid rows used `9` chars (`CUST_0001`). (`PM05` `>20` overflow not separately executed in WA.)
- **Classification & Severity:** `SPECIFICATION CONFLICT` | **`MEDIUM`**

---

### `CF-02` — `customer_reference.region` Width Mismatch (`VARCHAR(40)` vs `VARCHAR(50)`)
- **Original Claim (Retrieved directly from WA `Source_to_Field_Matrix.md` §1):** `PM01 Spec (region VARCHAR(40)) | Database_Schema.sql v2.0 (customer_reference.region VARCHAR(50)) | DDL permits 50 chars vs 40 chars in PM01 spec prose. Keep valid regions <= 40 chars ... verify DDL VARCHAR(50) bound in test.`
- **Verified Source Evidence:**
  - `PM01_Equipment_Master_Specification.md:L31` & `Batch4_PM_Data_Request_Package.md:L45` specify `region` as `VARCHAR(40)`.
  - `Database_Schema.sql:L138`, `Data_Dictionary.xlsx!R29`, and `TEMPLATE!MAP-028` define `VARCHAR(50)`. `07!ALN-06` already logged `Audit O-03`.
- **Dry-Run Audit Observation:** **WA inaccurately implied runtime boundary testing (`"verify DDL VARCHAR(50) bound in test"`)**; inspecting `generate_synthetic_dryrun.py` and `Defect_Register.csv` confirms WA never tested a `41..50` or `>50` char `region` string (valid values max `7` chars). Source conflict is **VERIFIED**; `region` runtime overflow remains **UNVERIFIED (PLANNED)**.
- **Classification & Severity:** `DOCUMENTATION ISSUE` *(benign direction `50 > 40`)* | **`LOW`**

---

### `CF-03` — `warranty_policy_id` Width Mismatch (`VARCHAR(30)` vs `VARCHAR(20)`) — Prompt Attribution & WA Test Correction
- **Original Claim:** Workstream B prompt cites *"PM05 specification reportedly uses VARCHAR(30), while database DDL uses VARCHAR(20)"*; WA `Source_to_Field_Matrix.md` §1 cites `PM01 Spec (warranty_policy_id VARCHAR(30)) | Database_Schema.sql v2.0 (warranty_reference & equipment_master VARCHAR(20)) | ... adversarial DEF-018 checks > 20 chars rejection.`
- **Verified Source Evidence:**
  1. **`PM05` Refutation:** Actual `PM05_AMC_Register_Specification.md` (`L1–47`) and `Batch4_PM_Data_Request_Package.md` (`§3`) contain **ZERO** `warranty_policy_id` field (`PM05` carries `customer_id VARCHAR(30)`, which is `CF-01`).
  2. **`PM01` Confirmed:** `PM01_Equipment_Master_Specification.md:L32` (`& Batch4_PM_Data_Request_Package.md:L46`) specifies `equipment_master.warranty_policy_id` as `VARCHAR(30)`.
  3. **`PM04` Confirmed Unspecified Width:** `PM04_Warranty_Document_Extraction_Checklist.md:L33` names `warranty_reference.warranty_policy_id` without a data-type width.
  4. **DDL Authoritative:** `Database_Schema.sql:L152,L181`, `Data_Dictionary.xlsx!R35,53`, and `TEMPLATE!MAP-034,052` define `VARCHAR(20)` (`07!ALN-07` notes `Audit O-03`).
- **Dry-Run Audit Observation (Refuted WA Claim):** Inspected `PM01_SYNTHETIC_DEF018_excess_length.csv` in full: BOTH rows contain `WPOL_SYN_01` (`11` chars)! WA did **NOT** execute a `>20` char `warranty_policy_id` rejection test despite claiming it in `Source_to_Field_Matrix.md`. Source conflict (`PM01` vs DDL) is **VERIFIED**; runtime `warranty_policy_id >20` rejection is **UNVERIFIED (PLANNED)**.
- **Classification & Severity:** `SPECIFICATION CONFLICT` | **`MEDIUM`**

---

### `CF-04` — `service_tickets.severity` Width Mismatch (`VARCHAR(20)` vs `VARCHAR(30)`)
- **Original Claim (Retrieved directly from WA `Source_to_Field_Matrix.md` §1):** `PM06 Spec (severity VARCHAR(20)) | Database_Schema.sql v2.0 (service_tickets.severity VARCHAR(30)) | DDL permits 30 chars vs 20 chars in PM06 spec prose (ALN-11).`
- **Verified Source Evidence:**
  - `PM06_Service_Tickets_Specification.md:L32` & `Batch4_PM_Data_Request_Package.md:L77` specify `severity VARCHAR(20)`.
  - `Database_Schema.sql:L267`, `Data_Dictionary.xlsx!R89`, and `TEMPLATE!MAP-088` define `VARCHAR(30)` (`07!ALN-11` notes `Audit O-03`).
- **Dry-Run Audit Observation:** Valid `PM06` synthetic values max `8` chars (`Critical`). No `21..30` or `>30` char boundary test was executed in WA (`PLANNED`). Benign direction (`30 > 20`).
- **Classification & Severity:** `DOCUMENTATION ISSUE` | **`LOW`**

---

### `CF-05` — `PM06` Inline `engineer_id` Mapping Gap, Width Discrepancy & `PM11` Boundary Conflict
- **Original Claim (WA `Source_to_Field_Matrix.md` §1):** `PM06` permits optional inline `engineer_id` scanned by Slice 3 (`ANON-03`), whereas `ape_service.service_tickets` has no `engineer_id` column and `service_assignments.engineer_id` belongs to blocked `PM11`.
- **Verified Source Evidence:**
  - `PM06_Service_Tickets_Specification.md:L36`: Defines `Assigned Engineer Reference` -> `service_assignments.engineer_id (via PM11 or inline column in PM06)` as **`VARCHAR(30)`**, `NOT NULL` in `service_assignments`, noting `"map inline engineer column into service_assignments (with default visit_number = 1) during Stage 4 ETL if separate PM11 log does not exist"`. `Batch4_PM_Data_Request_Package.md:L80` echoes `engineer_id VARCHAR(30)` (`"Mandatory if tracked inline in PM06 ... no separate PM11 extraction requested"`).
  - `Database_Schema.sql:L255–290`: `service_tickets` (`21` cols) has **no** `engineer_id` column; `engineer_reference.engineer_id` (`L237`) and `service_assignments.engineer_id` (`L297`) are **`VARCHAR(20)`** (`Audit O-03` / `ALN-10`), and `service_assignments.assigned_at` (`L299`) is **`NOT NULL`** with no column on `PM06` explicitly supplying `assigned_at`!
  - `contracts.py:L130,L45–47` & `pii_scanner.py:L321–324`: Slice 3 actively scans `engineer_id` against `^ENG_[A-Za-z0-9_-]+$` (`ANON-03`), verified via `DEF-028` and read-only Python check (`EMP_101` -> `FAIL_PII_REJECTED`), while `validate_dataset_scope` (`receipt_verifier.py:L305–330`) rejects `PM11` (`CLI EXIT=3`) even when `--approved-scr` is passed.
  - `TEMPLATE_Source_to_Target_Mapping.xlsx` (`MAP-073`, `MAP-102`) maps `engineer_id` solely to `PM11`, and `02_Staging_and_RBAC_Extensions.sql:L1381–1392` omits `service_assignments` & `engineer_reference` from `ape_bi_reader` `SELECT` grants!
  - `run_dryrun_pipeline.py:L445–468`: WA accepted 180 `PM06` CSV rows containing inline `engineer_id` and silently dropped the column at SQL `INSERT` without persisting or quarantining it.
- **Classification & Severity:** `MAPPING GAP` *(with nested `SPECIFICATION CONFLICT`: `VARCHAR(30)` vs `20`, missing `assigned_at` rule, Gate 3 `PM11` scope ambiguity, missing BI read grant)* | **`HIGH`**

---

### `CF-06` — `PM04` Documentary Formats vs Gatekeeper Format Contract (`.docx`/PDF Scan Limitation)
- **Original Claim (Retrieved directly from WA `Source_to_Field_Matrix.md` §1):** `PM04_Warranty_Document_Extraction_Checklist.md ("DOCUMENTARY POLICY ARTIFACT ONLY — NOT CSV row request") | scripts/ingestion/contracts.py (SUPPORTED_DATASET_FORMATS["PM04"] = {"pdf", "txt", "xlsx", "csv"})`
- **Verified Source Evidence:**
  - `PM04_Warranty_Document_Extraction_Checklist.md:L4,L12,L14,L40` & `Batch4_PM_Data_Request_Package.md:L128` designate `PM04` as documentary policy (`PDF`, **`.docx` / Word**, quotation T&Cs boilerplate, or signed summary matrix) — NOT transactional sample rows.
  - `contracts.py:L51,L70`, `pii_scanner.py:L1159–1274`, and `02_Staging_and_RBAC_Extensions.sql:L1169` (`chk_stg_batch_filename_fmt`) support ONLY `csv|xlsx|pdf|txt`.
  - **Independent Verification Result (`CF-06` Dual Finding):**
    1. Allowing `.csv`/`.xlsx` on `PM04` is an **intentional, safe compatibility superset** (`ACCEPTED BEHAVIOR`) to scan structured warranty summary matrices.
    2. **Newly Verified Gap:** Submitting a **`.docx`** file (explicitly requested in `PM04` spec & Package!) triggers `CP-02: UNSUPPORTED_FILE_FORMAT` (`FAIL_PII_REJECTED`) AND fails `FILENAME_RE` / `chk_stg_batch_filename_fmt`. Likewise, scanned/image-only PDFs or non-`FlateDecode` PDFs fail closed (`NO_EXTRACTABLE_PDF_TEXT_FAIL_CLOSED`).
- **Classification & Severity:** `DESIGN LIMITATION` *(secondary `SPECIFICATION CONFLICT` with `PM04` `.docx` requirement)* | **`MEDIUM`**

---

### `CF-07` — Gatekeeper Fixture Directory Containment vs Stage 3B `data/raw/` Landing Architecture
- **Original Claim (WA `Source_to_Field_Matrix.md` §1):** `02_Staging_and_RBAC_Extensions.sql` requires `raw_storage_relpath` matching `^data/raw/BATCH_...`, whereas `contracts.py` & `receipt_verifier.py` restrict files to `scripts/ingestion/fixtures` and block `data/raw`.
- **Verified Source Evidence & Live Safe CLI Reproduction:**
  - `contracts.py:L27–32` locks `PERMITTED_FIXTURES_DIR = D:\AureoleBI\scripts\ingestion\fixtures` and lists `PROHIBITED_DATA_DIRS = (data/raw, data/staging, data/processed)`.
  - `receipt_verifier.py:L104–238,L388,L420` rejects external `--base-dir`/`--manifest`, rejects symlinks/NTFS junctions (`_is_reparse_or_link`), blocks `data/raw` string hints, and requires `data_classification == "SYNTHETIC_FIXTURE"` & `synthetic_only=True`.
  - Meanwhile `_validate_raw_storage_relpath` (`L291–302`) and `chk_stg_batch_rawpath_fmt` (`02_Staging_and_RBAC_Extensions.sql:L1182–1191`) enforce exact logical string `'data/raw/<batch_id>/<filename>'`.
  - Simultaneously, `Stage_3B_Ingestion_Workflow.md:L17,L20` (`Step 1 & Step 4`) explicitly requires storing delivered real files physically inside `data/raw/<batch_id>/`.
  - **Safe Read-Only CLI Reproduction Executed:** Running `gatekeeper_cli.py verify-receipt` against `AureoleBI_Synthetic_Stage3B_DryRun` returned **`CLI EXIT=3`** (`PATH_SECURITY_REJECTED: manifest_path escapes permitted synthetic fixtures directory`); `validate_permitted_base_dir('D:\\AureoleBI\\data\\raw')` raised `Access inside prohibited data directory 'raw' is forbidden`.
- **Classification & Severity:** `SECURITY RESTRICTION` *(intentional fail-closed Slice 3 control while Stage 3B is `BLOCKED`, with a **`CRITICAL` live-ingestion `DESIGN LIMITATION`** requiring controlled architecture remediation before real Stage 3B execution)* | **`CRITICAL`** *(for live Stage 3B readiness; security posture itself is intact)*

---

### `CF-08` — Case & Whitespace Identifier Normalization (`VR-EQP-01` vs DDL Binary PK & Template Mapping)
- **Original Claim (WA `Source_to_Field_Matrix.md` §1):** `PM01 Spec (VR-EQP-01: duplicate check on TRIM(UPPER(unit_id))) | Database_Schema.sql (equipment_master.unit_id PK uses binary PostgreSQL equality)`.
- **Verified Source Evidence:**
  - `PM01_Equipment_Master_Specification.md:L24,L45`: Mandates `VR-EQP-01`: `"Check uniqueness on normalised TRIM(UPPER(unit_id)) in staging before loading ape_service.equipment_master"`.
  - `Database_Schema.sql:L175,L192`: `unit_id VARCHAR(30) PRIMARY KEY` uses binary equality and `chk_equip_text_nonblank` (`LENGTH(TRIM(unit_id)) > 0`), which permits `'EQ_SYN_0002'`, `'eq_syn_0002'`, and `' eq_syn_0002 '` simultaneously! Same binary PK exposure exists on `amc_contract_id`, `ticket_id`, and `warranty_policy_id` (and joins across `PM01`/`PM05`/`PM06`).
  - **Root Specification/Mapping Defect Verified:** `TEMPLATE_Source_to_Target_Mapping.xlsx!MAP-046` Transformation Rule writes `"TRIM whitespace"` ONLY — omitting `UPPER()` normalization! Track 1 has no deployed staging ETL script implementing `TRIM(UPPER())`. In WA `run_dryrun_pipeline.py:L389,L536`, dedup only checked `existing_units_upper` inside an `if d["defect_id"] == "DEF-005"` branch — leaving **intra-batch** collisions (`"eq_syn_x"` + `" EQ_SYN_X "` in the same new file) unprotected unless built generically!
- **Classification & Severity:** `CONFIRMED DEFECT` | **`HIGH`**

---

### `CF-09` — Governance & `MC-06` Syntactic Contract vs Pending Management Approvals
- **Original Claim (Retrieved directly from WA `Source_to_Field_Matrix.md` §1):** `Stage 3B workflow / contracts.py (receipt_verifier.py enforces MC06_REF_RE and TARGET_ENTITY_CODE="APE") | Live repo governance (MC-01–MC-06 = PENDING; real mc06_release_ref does not exist yet)`.
- **Verified Source Evidence:**
  - `contracts.py:L73` & `02_Staging_and_RBAC_Extensions.sql:L1196–1199`: `MC06_REF_RE = ^[A-Z0-9][A-Z0-9_-]{3,119}$` validates syntax only (confirmed in Python: `'SYNTH-DRYRUN-MC06-000'` and `'FAKE_REF_9999'` both match `True`).
  - `receipt_verifier.py:L420` (`data_classification == "SYNTHETIC_FIXTURE"`) intentionally keeps Slice 3 isolated to synthetic runs while `Batch4_MC_Confirmation_Register.md` and `Stage_3B_Readiness_Checklist.md` hold `MC-01`–`MC-06 = PENDING` and `Stage 3B = BLOCKED`.
  - Real `mc06_release_ref` verification cannot rely solely on regex once real ingestion unlocks; it requires cross-referencing an authoritative approved `MC-06` registry/sign-off.
- **Classification & Severity:** `ACCEPTED BEHAVIOR` *(intentional Slice 3 guardrail while Stage 3B is `BLOCKED`)* | **`INFORMATIONAL`** *(governance blockage tracked separately in `08_Governance_and_Blocker_Register.md`)*

---

### `CF-10` — `07` Workbook `ALN-17` Staging Status vs Standalone Slice 2 SQL (`02_Staging_and_RBAC_Extensions.sql`)
- **Original Claim (Retrieved directly from WA `Source_to_Field_Matrix.md` §1):** `07_Field_Level_Data_Requirements.xlsx (ALN-17: staging.* flagged PROPOSED_SCHEMA_EXTENSION) | 03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql (Slice 2 companion SQL) | Database_Schema.sql (v2.0) alone contains 14 ape_service tables; staging.* and 3 RBAC roles live in 02_Staging_and_RBAC_Extensions.sql.`
- **Verified Source Evidence:**
  - `07_Field_Level_Data_Requirements.xlsx!Data_Dictionary_Alignment!ALN-17` (`R22`) & `Proposed_Schema_Extensions` (`EXT-01`, `EXT-02`): report `DDL Cols = 0`, `PROPOSED_SCHEMA_EXTENSION (Not in DDL v2)`.
  - `Data_Dictionary.xlsx!Table_Summary` (`14` + `1` deferred) & `Database_ERD.mmd` (`0` `staging` matches) contain no `staging.*` tables.
  - Meanwhile, `02_Staging_and_RBAC_Extensions.sql` (`b161c69`) implements `staging.ingestion_batch_log` (`21` cols), `staging.dq_quarantine` (`14` cols), triggers, and `3` `NOLOGIN` RBAC roles, parsed alongside `Database_Schema.sql` by `validate_slice4_kpi_spec.py:L175–176` (`14 + 2` tables) while intentionally keeping `promoted_to_base_ddl_v2: false` (`DEC-022`/`024`) and preserving Batch 3 protected hash `07` (`10/10`).
- **Classification & Severity:** `DOCUMENTATION ISSUE` *(intentionally split two-file architecture during Batch 4 freeze, requiring documented promotion/sync gate for Stage 3B)* | **`MEDIUM`**
