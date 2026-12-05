# Workstream B — Root Cause & Impact Analysis (`CF-01` through `CF-10`)

**Classification:** `WORKSTREAM B — FINDINGS VERIFICATION AND REMEDIATION PLANNING`  
**Schema Note:** Every finding below preserves `03_Database_Architecture/SQL/Database_Schema.sql` (`v2.0`), `02_Staging_and_RBAC_Extensions.sql`, `scripts/ingestion/*`, and `00_Project_Management/*` untouched.

---

## `CF-01` — `PM01` & `PM05` `customer_id` Width Mismatch (`VARCHAR(30)` vs `VARCHAR(20)`)

1. **Finding ID:** `CF-01`
2. **Original description:** "`PM01` & `PM05` Specs (`VARCHAR(30)`) | `Database_Schema.sql` `v2.0` (`customer_reference.customer_id`, `equipment_master.customer_id`, `amc_contracts.customer_id` = `VARCHAR(20)`) | Spec markdown permits up to 30 chars; DDL limits surrogate ID to 20 chars (`ALN-06` notes DDL overrides spec)."
3. **Verified description:** `PM01_Equipment_Master_Specification.md`, `PM05_AMC_Register_Specification.md`, and `Batch4_PM_Data_Request_Package.md` specify `customer_id` as `VARCHAR(30)`, whereas `Database_Schema.sql` `v2.0`, `Data_Dictionary.xlsx`, and `TEMPLATE_Source_to_Target_Mapping.xlsx` enforce `VARCHAR(20)`.
4. **Evidence file and exact location:** `PM01_Equipment_Master_Specification.md:L29`, `PM05_AMC_Register_Specification.md:L27`, `Batch4_PM_Data_Request_Package.md:L43,L104`, `Database_Schema.sql:L135,L180,L215`, `Data_Dictionary.xlsx!R27,52,65`, `07_Field_Level_Data_Requirements.xlsx!ALN-06` (`Audit O-03`).
5. **Reproduction method:** Inspected `PM01_SYNTHETIC_DEF018_excess_length.csv` (`CUST_SYNTHETIC_LONG_00001`, `25` chars) and PG execution log (`Defect_Register.csv!DEF-018`) showing `SQLSTATE 22001: value too long for type character varying(20)`.
6. **Expected behavior:** Source specifications and target database column widths match cleanly (`VARCHAR(20)` if standard `CUST_0001..` is mandated, or `VARCHAR(30)` if Data Owner requires longer surrogates).
7. **Actual behavior:** Surrogate IDs `21–30` chars are documented as permitted in Stage 3B request specs but fail hard with PostgreSQL `22001` at database load.
8. **Root cause:** Early Stage 3A `v1.0 -> v2.0` DDL tightened surrogate ID widths to `VARCHAR(20)` while Stage 3B Markdown specification templates retained `VARCHAR(30)` prose; `DEC-020` `(4)` explicitly deferred upstream errata (`REM-TECH-02`).
9. **Affected components:** `PM01` Spec, `PM05` Spec, `Batch4_PM_Data_Request_Package.md`, `customer_reference`, `equipment_master`, `amc_contracts`, future Stage 4 ETL.
10. **Data integrity impact:** Rejected rows quarantined cleanly in staging if caught; silent truncation risk only if unsafe cast is used downstream (PG `VARCHAR(20)` throws `22001` rather than silently truncating).
11. **Security impact:** Minimal (surrogate IDs remain pseudonymous regardless of `20` vs `30`).
12. **Operational impact:** If APE Data Owner (`MC-06`) issues surrogates `>20` chars (e.g., `CUST_PLANT01_WEST_0001`), every matching row in `PM01` & `PM05` fails at DB load.
13. **Business impact:** Delays Stage 3B onboarding if re-anonymisation / re-export is required.
14. **Severity:** `MEDIUM`
15. **Classification:** `SPECIFICATION CONFLICT`
16. **Recommended resolution:** Align docs to DDL `VARCHAR(20)` (and explicitly require `<=20` chars in `MC-06` Data Owner template) **OR** widen DDL via Stage 3B `SCR` (`Updated_Database_Schema.sql`) only if `MC-06` exports exceed `20` chars.
17. **Dependencies:** `MC-06` offline pseudonymisation standard confirmation; `DEC-020` `REM-TECH-02` revision window.
18. **Required approvals:** Docs-only alignment (`Data Owner` if prefix >20 requested -> requires `SCR` + `Schema Owner` approval).
19. **Regression tests:** `REG-001`, `REG-002`, `REG-003`.
20. **Final verification status:** `VERIFIED (25-char PM01 overflow confirmed in WA; PM05/customer_reference runtime overflow PLANNED)`.

---

## `CF-02` — `customer_reference.region` Width Mismatch (`VARCHAR(40)` vs `VARCHAR(50)`)

1. **Finding ID:** `CF-02`
2. **Original description:** "`PM01` Spec (`region VARCHAR(40)`) | `Database_Schema.sql` `v2.0` (`customer_reference.region VARCHAR(50)`) | DDL permits 50 chars vs 40 chars in `PM01` spec prose."
3. **Verified description:** `PM01` spec and `Batch4_PM_Data_Request_Package.md` specify `region VARCHAR(40)` while `Database_Schema.sql`, `Data_Dictionary.xlsx`, and `TEMPLATE_Source_to_Target_Mapping.xlsx` define `VARCHAR(50)`. (Workstream A also claimed it verified DDL `VARCHAR(50)` bound in test, which was not actually executed.)
4. **Evidence file and exact location:** `PM01_Equipment_Master_Specification.md:L31`, `Batch4_PM_Data_Request_Package.md:L45`, `Database_Schema.sql:L138`, `Data_Dictionary.xlsx!R29`, `TEMPLATE!MAP-028`, `07!ALN-06`.
5. **Reproduction method:** Static inspection of spec, SQL, DD, and WA CSVs (`max region len = 7`).
6. **Expected behavior:** Identical declared column width across specs and DDL.
7. **Actual behavior:** Spec understates supported width (`40` vs `50`); DDL safely accepts strings `1..50` chars and rejects `>=51` chars.
8. **Root cause:** Documentation typography discrepancy retained under `DEC-020` `(4)` deferral.
9. **Affected components:** `PM01` Spec, `Batch4_PM_Data_Request_Package.md`, `customer_reference.region`.
10. **Data integrity impact:** None for `<=40` char inputs (DDL is wider than spec).
11. **Security impact:** None (coarse region only; `ANON-02` checks PIN codes).
12. **Operational impact:** Negligible; future staging parser checking strict spec width (`40`) might spuriously warn on a valid `45`-char value that PG accepts.
13. **Business impact:** Minor confusion during Stage 3B profiling reviews.
14. **Severity:** `LOW`
15. **Classification:** `DOCUMENTATION ISSUE`
16. **Recommended resolution:** Update `PM01` spec and request template prose from `VARCHAR(40)` to `VARCHAR(50)` during the deferred `REM-TECH-02` documentation errata cycle.
17. **Dependencies:** Unfreezing Stage 3B documentation errata window (`DEC-020`).
18. **Required approvals:** Documentation-only review (no DDL/SCR change needed).
19. **Regression tests:** `REG-004`, `REG-005`.
20. **Final verification status:** `VERIFIED IN SOURCES (WA runtime boundary test UNVERIFIED -> PLANNED)`.

---

## `CF-03` — `warranty_policy_id` Width Mismatch (`VARCHAR(30)` vs `VARCHAR(20)`) — Prompt Attribution & WA Refutation

1. **Finding ID:** `CF-03`
2. **Original description:** Workstream B prompt: "PM05 specification reportedly uses `VARCHAR(30)`, while database DDL uses `VARCHAR(20)`."; Workstream A: "`PM01` Spec (`warranty_policy_id VARCHAR(30)`) | `Database_Schema.sql` `v2.0` (`warranty_reference` & `equipment_master` `VARCHAR(20)`) | ... adversarial `DEF-018` checks `> 20` chars rejection."
3. **Verified description:** `PM05` specification does **NOT** contain `warranty_policy_id` at all (`CF-01` `customer_id` is the `VARCHAR(30)` field on `PM05`). Instead, **`PM01`** (`PM01_Equipment_Master_Specification.md:L32` & `Batch4_PM_Data_Request_Package.md:L46`) specifies `warranty_policy_id VARCHAR(30)` while `Database_Schema.sql` defines `VARCHAR(20)` on BOTH `warranty_reference` and `equipment_master`, and `PM04` omits a width completely. Furthermore, WA's `DEF-018` CSV actually kept `warranty_policy_id = 'WPOL_SYN_01'` (`11` chars), refuting WA's claim that `>20` char rejection on `warranty_policy_id` was executed.
4. **Evidence file and exact location:** `PM05_AMC_Register_Specification.md:L23-32` (absent), `PM01_Equipment_Master_Specification.md:L32`, `PM04_Warranty_Document_Extraction_Checklist.md:L33`, `Batch4_PM_Data_Request_Package.md:L46`, `Database_Schema.sql:L152,L181`, `07!ALN-07`, `PM01_SYNTHETIC_DEF018_excess_length.csv`.
5. **Reproduction method:** Static inspection across specs, DDL, DD, and `DEF-018` raw CSV payload.
6. **Expected behavior:** Matching declared width across `PM01`, `PM04`, `warranty_reference`, and `equipment_master`.
7. **Actual behavior:** Any documentary `PM04` policy code `21–30` chars (acceptable under `PM01` spec) rejects at PG insert with `SQLSTATE 22001` on `warranty_reference` & `equipment_master`.
8. **Root cause:** `v2.0` DDL capped `warranty_policy_id` at `VARCHAR(20)` while `PM01` retained `VARCHAR(30)` prose (`Audit O-03` / `DEC-020` deferred); prompt attribute attribution confused `PM05` (`customer_id`) with `PM01`/`PM04`, and WA over-reported `DEF-018` column coverage.
9. **Affected components:** `PM01` Spec, `PM04` Checklist, `warranty_reference`, `equipment_master`, Stage 3B extraction rules.
10. **Data integrity impact:** Failed inserts prevent `equipment_master.warranty_policy_id` FK linkage if policy codes exceed `20` chars.
11. **Security impact:** None.
12. **Operational impact:** Documentary `PM04` revision codes (e.g., `APE-WAR-PSG-2026-R01`) are commonly `>20` chars and would require manual shortening or a `SCR`.
13. **Business impact:** Delays warranty policy ingestion and equipment-warranty joins if unaligned before `PM04` extraction.
14. **Severity:** `MEDIUM`
15. **Classification:** `SPECIFICATION CONFLICT`
16. **Recommended resolution:** Either standardize extracted surrogate `warranty_policy_id` codes to `<=20` chars (`WPOL_xxxx`) during Step 7 `PM04` extraction and fix `PM01` spec typo (`Docs-Only`), **OR** raise a Stage 3B `SCR` widening `warranty_policy_id` to `VARCHAR(30)`/`50` if management mandates full document numbers.
17. **Dependencies:** Receipt & profiling of real `PM04` document identifiers (`Gate 5`).
18. **Required approvals:** Architecture/Schema Owner + Sponsor `SCR` (if widening DDL) OR Docs-only errata update + Data Owner extraction convention.
19. **Regression tests:** `REG-006`, `REG-007`.
20. **Final verification status:** `VERIFIED IN SOURCES (PM05 claim REFUTED; WA DEF-018 runtime >20 claim REFUTED -> PLANNED)`.

---

## `CF-04` — `service_tickets.severity` Width Mismatch (`VARCHAR(20)` vs `VARCHAR(30)`)

1. **Finding ID:** `CF-04`
2. **Original description:** "`PM06` Spec (`severity VARCHAR(20)`) | `Database_Schema.sql` `v2.0` (`service_tickets.severity VARCHAR(30)`) | DDL permits 30 chars vs 20 chars in `PM06` spec prose (`ALN-11`)."
3. **Verified description:** Confirmed verbatim across `PM06` spec (`VARCHAR(20)`) vs `Database_Schema.sql`, `Data_Dictionary.xlsx`, and `TEMPLATE_Source_to_Target_Mapping.xlsx` (`VARCHAR(30)`). Benign direction (`30 > 20`); runtime bounds untested in WA.
4. **Evidence file and exact location:** `PM06_Service_Tickets_Specification.md:L32`, `Batch4_PM_Data_Request_Package.md:L77`, `Database_Schema.sql:L267`, `Data_Dictionary.xlsx!R89`, `TEMPLATE!MAP-088`, `07!ALN-11`.
5. **Reproduction method:** Static inspection across spec, DDL, DD, mapping workbook, and WA `PM06` CSV (`max len = 8`).
6. **Expected behavior:** Spec and DDL match (`VARCHAR(30)`).
7. **Actual behavior:** DDL accepts up to `30` chars while `PM06` spec documents `20` chars.
8. **Root cause:** `PM06` prose lag noted in `07!ALN-11` (`Audit O-03`) and deferred under `DEC-020` `(4)`.
9. **Affected components:** `PM06` Spec, `Batch4_PM_Data_Request_Package.md`, `service_tickets.severity`.
10. **Data integrity impact:** None for compliant `<=20` values.
11. **Security impact:** None.
12. **Operational impact:** Negligible; could cause false rejection only if staging validator enforces spec `20` strictly before DDL `30`.
13. **Business impact:** None expected.
14. **Severity:** `LOW`
15. **Classification:** `DOCUMENTATION ISSUE`
16. **Recommended resolution:** Align `PM06` Spec and `Batch4_PM_Data_Request_Package.md` text from `VARCHAR(20)` to `VARCHAR(30)` during `REM-TECH-02` errata sync.
17. **Dependencies:** Stage 3B doc errata cycle.
18. **Required approvals:** Documentation-only update (no DDL change).
19. **Regression tests:** `REG-008`.
20. **Final verification status:** `VERIFIED IN SOURCES (boundary 21..31 runtime test PLANNED)`.

---

## `CF-05` — `PM06` Inline `engineer_id` Mapping Gap, Width Conflict & `PM11` Scope Boundary

1. **Finding ID:** `CF-05`
2. **Original description:** "`PM06` Spec & `pii_scanner.py` (`engineer_id` inline in `PM06`, `^ENG_...` checked by `ANON-03`) | `Database_Schema.sql` `v2.0` (`service_tickets` has NO `engineer_id` column; `service_assignments.engineer_id` belongs to `PM11`) + `contracts.py` (`PM11` excluded)..."
3. **Verified description:** `PM06` spec & Request Package explicitly allow inline `engineer_id` (`VARCHAR(30)`, `^ENG_...`) mapped `"into service_assignments (visit_number=1) during Stage 4 ETL if separate PM11 log does not exist"`. Slice 3 `pii_scanner.py` actively scans `engineer_id` (`ANON-03`). However: (a) `service_tickets` (`21` cols) has NO `engineer_id` column; (b) `engineer_reference` & `service_assignments` are tagged strictly `PM11` in `07` & `TEMPLATE` (`MAP-073, MAP-102`) with **`VARCHAR(20)`** width (another `30` vs `20` conflict!); (c) `service_assignments.assigned_at` is `NOT NULL` with no source mapping from `PM06`; (d) `ape_bi_reader` lacks `SELECT` on `engineer_reference` & `service_assignments`; (e) `PM11` is blocked absent `SCR`; and (f) WA `run_dryrun_pipeline.py` silently dropped inline `engineer_id` on `PM06` load!
4. **Evidence file and exact location:** `PM06_Service_Tickets_Specification.md:L36`, `Batch4_PM_Data_Request_Package.md:L80`, `Database_Schema.sql:L236-317`, `contracts.py:L45-47,L130`, `pii_scanner.py:L321-324`, `receipt_verifier.py:L305-330`, `02_Staging_and_RBAC_Extensions.sql:L1365-1392`, `TEMPLATE!MAP-073,102`, `07!ALN-10`, `run_dryrun_pipeline.py:L445-468`.
5. **Reproduction method:** Read-only `_scan_verified_bytes` on `PM06` with `ENG_0001` vs `EMP_101` (`FAIL_PII_REJECTED ANON-03`), CLI `gatekeep` on `PM11` (`EXIT=3`), and inspection of SQL DDL & WA ETL script.
6. **Expected behavior:** Clear, schema-backed, scope-authorized target destination and transformation rule for every requested inline column in `PM06`, or explicit staging-only/exclusion disposition.
7. **Actual behavior:** `PM06` requests inline `engineer_id`, Slice 3 validates its surrogate PII syntax, and Stage 3A DDL offers no target in `service_tickets` while routing into `service_assignments` collides with `PM11` exclusion, `assigned_at NOT NULL`, and `VARCHAR(20)`.
8. **Root cause:** Incomplete alignment between `PM06` optional inline fallback prose (`Stage 4` assumption), Gate 3's strict `PM11` exclusion, and `Database_Schema.sql` (`v2.0` normalized `service_assignments`).
9. **Affected components:** `PM06` Spec, `Batch4_PM_Data_Request_Package.md`, `service_tickets`, `engineer_reference`, `service_assignments`, `TEMPLATE_Source_to_Target_Mapping.xlsx`, Stage 4 ETL, BI RBAC grants.
10. **Data integrity impact:** High risk of silent data loss (`run_dryrun_pipeline.py` dropped `180/180` inline `engineer_id` values) OR `SQLSTATE 23502`/`22001` failures if routed without confirming `assigned_at` & `VARCHAR(20)`.
11. **Security impact:** None for `ANON-03` (Slice 3 properly rejects unmasked `engineer_id` values regardless of destination).
12. **Operational impact:** Creates ETL design ambiguity during Stage 3B profiling and Stage 4 build.
13. **Business impact:** If APE exports `engineer_id` inside `PM06`, engineer workload analytics & visit attribution are lost unless resolved via approved routing or `SCR`.
14. **Severity:** `HIGH`
15. **Classification:** `MAPPING GAP` *(secondary `SPECIFICATION CONFLICT`)*
16. **Recommended resolution:** Present the 4 evaluated governance options (`staging-only retention`, `explicit exclusion`, `governed Stage 3B/4 PM06->service_assignments route via SCR/MC-02`, or `column addition via SCR`) for formal Owner/Architecture decision (`05_Remediation_Options_and_Recommendations.md` Option C1–C4).
17. **Dependencies:** `MC-02` (ticketing/dispatch data reality), `MC-03`, real `PM06` sample profiling (`Gate 5`).
18. **Required approvals:** Architecture Owner + Management Sponsor `SCR` (if altering schema or authorizing `service_assignments` population) + Data Owner (`MC-02`/`MC-06`).
19. **Regression tests:** `REG-009`, `REG-010`, `REG-011`.
20. **Final verification status:** `VERIFIED & REPRODUCED`.

---

## `CF-06` — `PM04` Documentary Formats vs Gatekeeper Format Contract (`.docx` & Scanned PDF Limitation)

1. **Finding ID:** `CF-06`
2. **Original description:** "`PM04_Warranty_Document_Extraction_Checklist.md` ('DOCUMENTARY POLICY ARTIFACT ONLY — NOT CSV row request') | `scripts/ingestion/contracts.py` (`SUPPORTED_DATASET_FORMATS['PM04'] = {'pdf', 'txt', 'xlsx', 'csv'}`)"
3. **Verified description:** While allowing `csv`/`xlsx` on `PM04` in Slice 3 is a benign compatibility superset for approved warranty summary matrices (`ACCEPTED BEHAVIOR`), verifying actual `PM04` specs revealed the inverse defect/limitation: **`PM04` explicitly requests Word (`.docx`) documents and arbitrary customer quotation PDFs, whereas Slice 3 & Slice 2 reject `.docx` (`UNSUPPORTED_FILE_FORMAT`) and non-`FlateDecode`/image PDFs (`NO_EXTRACTABLE_PDF_TEXT_FAIL_CLOSED`).**
4. **Evidence file and exact location:** `PM04_Warranty_Document_Extraction_Checklist.md:L4,L12,L14,L40`, `Batch4_PM_Data_Request_Package.md:L128`, `contracts.py:L51,L70`, `pii_scanner.py:L1159-1274`, `02_Staging_and_RBAC_Extensions.sql:L1169`.
5. **Reproduction method:** Read-only `_scan_verified_bytes` check on `PM04` with `ext="docx"` (`FAIL_PII_REJECTED CP-02:UNSUPPORTED_FILE_FORMAT`), `ext="csv"` (`PASS_ZERO_PII`), and empty text `ext="pdf"` (`NO_EXTRACTABLE_PDF_TEXT_FAIL_CLOSED`).
6. **Expected behavior:** Formats advertised in approved `PM04` data request templates align with formats accepted by receipt/PII gatekeeper & SQL staging regexes.
7. **Actual behavior:** Real APE delivery of a `.docx` policy document or image-scanned PDF quotation is blocked by both `FILENAME_RE`/`chk_stg_batch_filename_fmt` and `pii_scanner.py`.
8. **Root cause:** Slice 3 & Slice 2 deliberately restricted parsers to deterministic pure-Python/bounded ZIP XML (`xlsx`) and `FlateDecode` PDF text streams without adding `docx` XML extraction or OCR.
9. **Affected components:** `PM04` Request Template E, `contracts.py`, `pii_scanner.py`, `receipt_verifier.py`, `02_Staging_and_RBAC_Extensions.sql` (`FILENAME_RE` / `chk_stg_batch_*`).
10. **Data integrity impact:** None (fail-closed prevents unscanned PII leakage).
11. **Security impact:** Intentionally preserves security (`fail-closed` prevents blind `.docx`/image PII bypass).
12. **Operational impact:** High likelihood of bounce-back during Stage 3B `PM04` collection if Sales/Service sends `.docx` or scanned PDFs unless converted to UTF-8 `.txt`/searchable `FlateDecode` `.pdf`/redacted `.xlsx` OR `.docx` bounded XML scanner + SQL constraint extension are added.
13. **Business impact:** Friction & rework for APE Data Owner submitting `PM04`.
14. **Severity:** `MEDIUM`
15. **Classification:** `DESIGN LIMITATION` *(with `SPECIFICATION CONFLICT` on `.docx`)*
16. **Recommended resolution:** Either require `.txt`/text-layer `.pdf`/`.xlsx` matrix in `Template E` / `PM04` checklist (`Docs-only`, zero OCR security exposure) OR add bounded `docx` XML scanner + widen `FILENAME_RE` & SQL CHECKs (`SCR` + Security review).
17. **Dependencies:** `MC-03` / Data Owner answer on actual `PM04` source file format.
18. **Required approvals:** Security Review & Architecture Approval (if adding `.docx` parser + DDL CHECK edit) OR Data Owner/Docs alignment (if restricting accepted exports to `.pdf`/`.txt`/`.xlsx`).
19. **Regression tests:** `REG-012`, `REG-013`.
20. **Final verification status:** `VERIFIED & REPRODUCED`.

---

## `CF-07` — Gatekeeper Fixture Directory Containment vs Stage 3B `data/raw/` Landing Architecture

1. **Finding ID:** `CF-07`
2. **Original description:** "`02_Staging_and_RBAC_Extensions.sql` (`raw_storage_relpath` MUST match `^data/raw/BATCH_...`) | `scripts/ingestion/contracts.py` & `receipt_verifier.py` (`PERMITTED_FIXTURES_DIR = scripts/ingestion/fixtures`; `PROHIBITED_DATA_DIRS = (data/raw, data/staging, data/processed)`)"
3. **Verified description:** `contracts.py` and `receipt_verifier.py` lock all CLI and public Python API file reads inside `scripts/ingestion/fixtures/`, mandate `data_classification == "SYNTHETIC_FIXTURE"`, and explicitly block reading from `data/raw`, `data/staging`, and `data/processed`, while simultaneously requiring manifest metadata string `raw_storage_relpath == "data/raw/<batch_id>/<filename>"` (`chk_stg_batch_rawpath_fmt`), and while `Stage_3B_Ingestion_Workflow.md` Steps 1 & 4 mandate physical storage inside `data/raw/<batch_id>/`.
4. **Evidence file and exact location:** `contracts.py:L26-32`, `receipt_verifier.py:L104-238,L291-302,L388-421`, `gatekeeper_cli.py:L51-60,L119-141`, `02_Staging_and_RBAC_Extensions.sql:L1182-1191`, `Stage_3B_Ingestion_Workflow.md:L17,L20`, `test_gatekeeper_cli.py:L44-47,L369-523`.
5. **Reproduction method:** Executed `python -B -m scripts.ingestion.gatekeeper_cli verify-receipt` against external `AureoleBI_Synthetic_Stage3B_DryRun` (`EXIT=3`, `PATH_SECURITY_REJECTED: manifest_path escapes permitted synthetic fixtures directory`) and `validate_permitted_base_dir('data/raw')` (`Access inside prohibited data directory 'raw' is forbidden`).
6. **Expected behavior:** During `Stage 3B = BLOCKED`, non-fixture/real data access MUST fail closed (`current security requirement`). Once `Stage 3B` is authorized, ingestion tooling must safely read authorized real landing files without bypassing symlink, TOCTOU, or size limits.
7. **Actual behavior:** Current `gatekeeper_cli.py` refuses ALL real exports and ALL paths outside `scripts/ingestion/fixtures/`, directly preventing live execution of `Stage_3B_Ingestion_Workflow.md` Steps 1, 2, 4, and 5 until upgraded.
8. **Root cause:** Intentional Batch 4 Slice 3 `AUD-01`/`AUD-04` security hardening designed strictly for pre-Stage-3B synthetic validation while `MC-01`–`MC-06 = PENDING`.
9. **Affected components:** `contracts.py`, `receipt_verifier.py`, `gatekeeper_cli.py`, `Stage_3B_Ingestion_Workflow.md`, Stage 4 runtime landing architecture.
10. **Data integrity impact:** Blocks ingestion rather than corrupting data (fail-closed).
11. **Security impact:** **Positive protection today** (`CRITICAL` security boundary preventing accidental real PII / external path / `data/raw` exposure inside repo!). Modifying it carelessly risks path traversal or committing PII into Git.
12. **Operational impact:** Complete blocker for live Stage 3B receipt & PII gatekeeping once management approves data release.
13. **Business impact:** Stage 3B cannot transition to live ingestion execution using `gatekeeper_cli.py` v1.1 without an approved Phase 2 landing configuration.
14. **Severity:** `CRITICAL` *(for live Stage 3B readiness; security defense itself is functioning intentionally)*
15. **Classification:** `SECURITY RESTRICTION` *(current mode intentional; imposes live-ingestion `DESIGN LIMITATION`)*
16. **Recommended resolution:** Preserve Slice 3 fixture lock **unchanged today** while Stage 3B is `BLOCKED`; authorize and design a separate governed production/Stage-3B landing profile (e.g. out-of-repo restricted service-account landing directory via explicit environment/policy allowlist + separate audit log + immutable read-only permissions + matching `raw_storage_relpath` contract update) under `05_Remediation_Options_and_Recommendations.md`.
17. **Dependencies:** `MC-06` transfer channel confirmation (`SharePoint`/`SFTP`/encrypted local landing), IT DBA / Infrastructure setup, `Stage 3B` gate clearance.
18. **Required approvals:** Security Review + Architecture Owner + Management Sponsor + Data Owner (`MC-06`).
19. **Regression tests:** `REG-014`–`REG-019`.
20. **Final verification status:** `VERIFIED & REPRODUCED`.

---

## `CF-08` — Case & Whitespace Identifier Normalization (`VR-EQP-01` vs DDL & Mapping Template)

1. **Finding ID:** `CF-08`
2. **Original description:** "`PM01` Spec (`VR-EQP-01`: duplicate check on `TRIM(UPPER(unit_id))`) | `Database_Schema.sql` (`equipment_master.unit_id` PK uses binary PostgreSQL equality) | Raw SQL `PRIMARY KEY` would accept `'eq_syn_0001'` alongside `'EQ_SYN_0001'` unless canonicalized in staging."
3. **Verified description:** `PM01` spec (`L24, L45`) explicitly mandates canonical `TRIM(UPPER(unit_id))` deduplication in staging, yet: (a) `Database_Schema.sql` PKs (`unit_id`, `amc_contract_id`, `ticket_id`, `warranty_policy_id`) use binary equality with only `LENGTH(TRIM(col)) > 0`; (b) `TEMPLATE_Source_to_Target_Mapping.xlsx!MAP-046` says `"TRIM whitespace"` ONLY (omitting `UPPER()`!); (c) Track 1 has no deployed staging ETL module implementing `TRIM(UPPER())` or collision detection; and (d) WA `run_dryrun_pipeline.py` hardcoded `TRIM(UPPER)` in valid loads and caught `DEF-005` via a defect-specific branch rather than generic intra-batch collision detection.
4. **Evidence file and exact location:** `PM01_Equipment_Master_Specification.md:L24,L45`, `Database_Schema.sql:L175,L192,L213,L256`, `TEMPLATE!MAP-046` (`R47`), `run_dryrun_pipeline.py:L389,L424,L457,L536`, `PM01_SYNTHETIC_DEF005_duplicate_pks.csv`.
5. **Reproduction method:** Static inspection + Python uniqueness check showing `{ "EQ_SYN_0002", " eq_syn_0002 ", "eq_syn_0002" }` yields `3` raw PG PK values vs `1` normalized canonical key; PG `chk_equip_text_nonblank` passes all `3`.
6. **Expected behavior:** Any source variant differing only by case or leading/trailing whitespace (`" eq_syn_0002 "`, `"eq_syn_0002"`, `"EQ_SYN_0002"`) is handled deterministically per an approved canonical rule (detect intra-batch & cross-batch collisions and apply an explicit quarantine vs normalize policy) across `PM01`, `PM05`, `PM06`.
7. **Actual behavior:** Mapping template misses `UPPER()`; DDL accepts distinct case/whitespace variants as separate units (`PM01`) OR fails FKs silently across `PM05`/`PM06` joins (`"eq_syn_0002"` != `"EQ_SYN_0002"`); no Track 1 staging normalizer exists yet.
8. **Root cause:** Incomplete specification-to-template carryover (`MAP-046` omitted `UPPER`) + deferred Stage 4 staging ETL implementation.
9. **Affected components:** `TEMPLATE_Source_to_Target_Mapping.xlsx`, `equipment_master`, `amc_contracts`, `service_tickets`, `warranty_reference`, Stage 3B/4 ETL pipeline.
10. **Data integrity impact:** **Severe** — inflates fleet denominator (`PM01`), drops `PM06 -> PM01` and `PM05 -> PM01` joins or orphans valid tickets (`VR-TKT-02`), and corrupts failure rate / AMC coverage KPIs.
11. **Security impact:** None directly.
12. **Operational impact:** Creates unpredictable manual quarantine reconciliation if Excel extracts contain trailing spaces or mixed casing.
13. **Business impact:** Distorts installed-base counts, AMC coverage %, and service incident KPIs.
14. **Severity:** `HIGH`
15. **Classification:** `CONFIRMED DEFECT`
16. **Recommended resolution:** Require Data Owner (`MC-06`) decision on canonical key rule (`rejection vs auto-TRIM(UPPER) normalization` + conflict precedence when two colliding source rows differ in other attributes!), update `MAP-046`/`052`/`062`/`063`/`079`/`080` in `TEMPLATE_Source_to_Target_Mapping.xlsx`, and optionally add DB `UNIQUE ((UPPER(TRIM(unit_id))))` constraint/index via `SCR` during Stage 3B finalization.
17. **Dependencies:** Stage 3B sample profiling (`PM01` / `PM06` / `PM05` real casing observed), `MC-06` Data Owner reconciliation rule.
18. **Required approvals:** Data Owner (`normalization vs quarantine rule`) + Architecture/Schema Owner (`if functional unique index added via SCR`).
19. **Regression tests:** `REG-020`, `REG-021`, `REG-022`, `REG-023`.
20. **Final verification status:** `VERIFIED (cross-batch collision reproduced in WA DEF-005; intra-batch collision & template fix PLANNED)`.

---

## `CF-09` — Governance & `MC-06` Syntactic Validation vs Pending Approvals (`Stage 3B = BLOCKED`)

1. **Finding ID:** `CF-09`
2. **Original description:** "`Stage 3B workflow / contracts.py` (`receipt_verifier.py` enforces `MC06_REF_RE` and `TARGET_ENTITY_CODE='APE'`) | `Live repo governance` (`MC-01`–`MC-06 = PENDING`; real `mc06_release_ref` does not exist yet)"
3. **Verified description:** `contracts.MC06_REF_RE` (`^[A-Z0-9][A-Z0-9_-]{3,119}$`) and PG `chk_stg_batch_mc06_fmt` check string syntax only (verified accepting `'SYNTH-DRYRUN-MC06-000'` and `'FAKE_REF_9999'`), whereas actual blocking enforcement rests on `receipt_verifier.py`'s `SYNTHETIC_FIXTURE` lock + governance (`MC-01`–`MC-06 = PENDING`, `Stage 3B = BLOCKED`).
4. **Evidence file and exact location:** `contracts.py:L73`, `receipt_verifier.py:L388-421,L465-466`, `02_Staging_and_RBAC_Extensions.sql:L1196-1199`, `Batch4_MC_Confirmation_Register.md`, `Stage_3B_Readiness_Checklist.md`.
5. **Reproduction method:** Verified regex match in Python and confirmed WA `Stage3B_Synthetic_Config.json` used `SYNTH-DRYRUN-MC06-000` purely inside isolated disposable testing while keeping Step 3 & Step 14 `BLOCKED`.
6. **Expected behavior:** Technical regex validates format without blocking synthetic QA; real-data runs remain strictly blocked until genuine management sign-offs & `MC-06` registry backing exist.
7. **Actual behavior:** Matches expected governance & technical design (`Stage 3B = BLOCKED`; WA did not alter any official gate status). For future live runs, regex alone will not prove an `MC-06` token is authentic without an approval registry check.
8. **Root cause:** Intentional separation of syntactic SQL/CLI checks from human governance gates during Workstream A.
9. **Affected components:** `receipt_verifier.py`, `staging.ingestion_batch_log`, Stage 3B Step 1 & Step 3 workflow.
10. **Data integrity impact:** None.
11. **Security impact:** Safe today (`SYNTHETIC_ONLY_GUARD` prevents live use); future live Stage 3B should pair `MC06_REF_RE` with an authorized release registry / signature verification (`Stage 3B / Gate 3`).
12. **Operational impact:** None in dry-run mode; clarifies why syntactic token acceptance does not equal governance approval.
13. **Business impact:** Preserves accountability (`CP-01`).
14. **Severity:** `INFORMATIONAL`
15. **Classification:** `ACCEPTED BEHAVIOR`
16. **Recommended resolution:** Keep syntactic regex & synthetic guard intact now; at live Stage 3B enablement, add an authorized `MC-06` release-ref lookup/allowlist bound to written Data Owner sign-off (`CP-01`).
17. **Dependencies:** Signed `MC-01`–`MC-06`.
18. **Required approvals:** Management Sponsor & Data Owner (`MC-05`/`MC-06`) when transitioning Stage 3B -> `READY`.
19. **Regression tests:** `REG-024`, `REG-025`.
20. **Final verification status:** `VERIFIED & REPRODUCED`.

---

## `CF-10` — `07` Workbook `ALN-17` Staging Status vs Standalone Slice 2 SQL (`02_Staging_and_RBAC_Extensions.sql`)

1. **Finding ID:** `CF-10`
2. **Original description:** "`07_Field_Level_Data_Requirements.xlsx` (`ALN-17`: `staging.*` flagged `PROPOSED_SCHEMA_EXTENSION`) | `03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql` (Slice 2 companion SQL) | `Database_Schema.sql` (`v2.0`) alone contains 14 `ape_service` tables; `staging.ingestion_batch_log`, `staging.dq_quarantine`, and 3 RBAC roles live in `02_Staging_and_RBAC_Extensions.sql`."
3. **Verified description:** Batch 3 frozen artifacts (`07!ALN-17`, `Data_Dictionary.xlsx`, `Database_ERD.mmd`) show `0` `staging.*` DDL objects because `Database_Schema.sql v2.0` holds only the `14` `ape_service` tables, while Slice 2 (`DEC-022`) later delivered `staging.ingestion_batch_log` (`21` cols), `staging.dq_quarantine` (`14` cols), triggers, and `3` RBAC roles in a separate SQL file (`02_Staging_and_RBAC_Extensions.sql`), keeping `promoted_to_base_ddl_v2: false` to protect Batch 3 & Stage 3A baseline hashes (`10/10`).
4. **Evidence file and exact location:** `07_Field_Level_Data_Requirements.xlsx!ALN-17` (`R22`), `Proposed_Schema_Extensions` (`EXT-01, EXT-02`), `Data_Dictionary.xlsx!Table_Summary`, `Database_ERD.mmd`, `02_Staging_and_RBAC_Extensions.sql`, `Remaining_Work_Register.md:L21`, `Decision_Log.md:DEC-020,022,024`, `validate_slice4_kpi_spec.py:L175-176`.
5. **Reproduction method:** Static inspection + WA PG execution logs confirming BOTH `Database_Schema.sql` AND `02_Staging_and_RBAC_Extensions.sql` are required in sequence (`14 + 2` tables, `3` roles, `IDENTICAL_RERUN`).
6. **Expected behavior:** Any operator or Stage 3B build doc clearly documents multi-script execution order (`Database_Schema.sql` then `02_Staging_and_RBAC_Extensions.sql`) or promotes `staging.*` + roles cleanly into `Updated_Database_Schema.sql v3.0` when Stage 3B unlocks.
7. **Actual behavior:** Frozen `07` workbook & `Data_Dictionary.xlsx` appear stale compared to Slice 2 (`DDL Cols = 0` vs `21+14` cols implemented in Slice 2), creating risk of partial DB deployment if only `Database_Schema.sql` is executed.
8. **Root cause:** Intentional Batch 4 freeze preservation (`DEC-020` item `(3)` & `(4)`: keep `07` and `Database_Schema.sql v2.0` SHA-256 hashes untouched).
9. **Affected components:** `Database_Schema.sql`, `02_Staging_and_RBAC_Extensions.sql`, `07_Field_Level_Data_Requirements.xlsx`, `Data_Dictionary.xlsx`, `Database_ERD.mmd`, `Stage_3B_Execution_Procedure.md` / deployment docs.
10. **Data integrity impact:** Zero when both scripts execute in order; if `02_Staging_and_RBAC_Extensions.sql` is omitted during provisioning, batch audit & quarantine logging fail outright (`relation staging.ingestion_batch_log does not exist`).
11. **Security impact:** **High if `02_Staging_and_RBAC_Extensions.sql` is skipped** during environment setup (no `ape_ddl_owner`, `ape_etl_writer`, `ape_bi_reader` least-privilege roles or `PUBLIC` revocations exist in `Database_Schema.sql v2.0` alone!).
12. **Operational impact:** Requires strict sequential SQL provisioning runbook (`1 -> 2`) and careful `DRIFT_ABORT` awareness (`02_Staging_and_RBAC_Extensions.sql` aborts if `ape_service` drifted before Slice 2 runs).
13. **Business impact:** Low immediately (dev DB validated), `MEDIUM` operationally upon Stage 3B environment handover.
14. **Severity:** `MEDIUM`
15. **Classification:** `DOCUMENTATION ISSUE` *(architecture split documented in `Remaining_Work_Register.md` & `DEC-024`, pending Stage 3B `Updated_*` consolidation)*
16. **Recommended resolution:** Maintain two-script runbook during Batch 4 freeze (`DEC-024`), then consolidate `Database_Schema.sql v2.0` + `02_Staging_and_RBAC_Extensions.sql` and sync `07!ALN-17`, `Data_Dictionary.xlsx`, and `Database_ERD.mmd` during Stage 3B `Updated_*` revision cycle via `SCR`.
17. **Dependencies:** Stage 3B unblocking & `Gate 8` DBA provisioning + `SCR`.
18. **Required approvals:** Architecture Owner + DBA (`Gate 8`) + Management Sponsor (`SCR` to unfreeze `v2.0` / `07`).
19. **Regression tests:** `REG-026`, `REG-027`, `REG-028`.
20. **Final verification status:** `VERIFIED & REPRODUCED`.
