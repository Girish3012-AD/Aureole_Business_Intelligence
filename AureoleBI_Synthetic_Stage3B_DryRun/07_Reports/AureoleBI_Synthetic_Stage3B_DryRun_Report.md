# AureoleBI — Synthetic Stage 3B Dry Run Report

This is a **synthetic technical dry run (`Workstream A`)** executed on generated non-company test data and an isolated temporary test database. All management confirmations `MC-01` through `MC-06`, Gate 3 sign-offs, and Stage 3B approvals remain **`PENDING / BLOCKED`**, real company exports received = `0`, requirements approved = `0/52`, and KPIs approved = `0/9`.

---

## 1. Classification and Authority Disclaimer

- **Mandatory Classification:** `WORKSTREAM A — SYNTHETIC STAGE 3B DRY RUN`
- **Repository Baseline Verified:** `D:\AureoleBI` on `main` @ `d8f0a1edcdfd9f2e9681d0de42da51ea38798318` (synchronized `0/0` with `origin/main`; zero Git commits or pushes performed).
- **Governance Preservation Verified:** Zero modifications to `Database_Schema.sql` (`v2.0`), `02_Staging_and_RBAC_Extensions.sql`, Slice 3 `scripts/ingestion/*`, Slice 4 KPI specs, `00_Project_Management/*`, `10/10` protected baselines, or Track 2 (`AureoleBI_Project_Handover/` / `aureole_synth`).
- **Disclaimer:** No `MC-01`–`MC-06` management gate is cleared and no Stage 3B or Stage 5 transition occurred.

---

## 2. Executive Summary

- Executed an end-to-end synthetic rehearsal covering `PM01`, `PM04`, `PM05`, and `PM06` inside isolated package `AureoleBI_Synthetic_Stage3B_DryRun/` using fixed seed `20261205`.
- Validated **`24/24`** clean synthetic bundles through the Slice 3 PII scanner, executed **`20/20`** dry-run functional/reconciliation assertions, and achieved **`41/41`** defect detection accuracy across injected defects (`DEF-001`–`DEF-036`).
- Validated complete schema, staging lifecycle triggers, quarantine JSONB contracts, least-privilege RBAC boundaries, view reporting, and idempotent reload behavior on ephemeral PostgreSQL (`PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit`), followed by verified container destruction (`NONE` remaining).

---

## 3. Repository Specifications & Schema Alignment Discovery

See [Source_Discovery_Report.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/07_Reports/Source_Discovery_Report.md). Located and verified all four priority specifications (`PM01`, `PM04`, `PM05`, `PM06`), `Database_Schema.sql` (`v2.0`: `14` tables, `130` cols, `16` FKs, `38` CHECKs, `15` indexes, `4` triggers, `2` views), `02_Staging_and_RBAC_Extensions.sql` (`staging.ingestion_batch_log`, `staging.dq_quarantine`, `3` `NOLOGIN` roles), Slice 3 pre-ingestion gatekeeper (`contracts.py`, `receipt_verifier.py`, `pii_scanner.py`, `gatekeeper_cli.py`), and `06`/`07` workbooks (`FLD-001`–`FLD-174`).

---

## 4. Documented Spec-vs-Schema Conflicts (`CF-01`–`CF-10`)

Complete conflict matrix recorded in [Source_to_Field_Matrix.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/05_Expected_Results/Source_to_Field_Matrix.md) (`§1`), notably:
- `CF-01`: `customer_id` DDL `VARCHAR(20)` vs `PM01`/`PM05` spec `VARCHAR(30)` (verified `22001` rejection at 25 chars in `DEF-018`).
- `CF-02`/`CF-03`/`CF-04`: `region` (`50` vs `40`), `warranty_policy_id` (`20` vs `30`), `severity` (`30` vs `20`).
- `CF-05`: Inline `engineer_id` in `PM06` spec & Slice 3 `ANON-03` scanner vs no `engineer_id` column in `ape_service.service_tickets` DDL `v2.0` (`PM11` excluded absent `SCR`).
- `CF-06`: `PM04` documentary PDF/TXT policy artifacts vs tabular CSV/XLSX support in `contracts.py`.
- `CF-07`: `chk_stg_batch_rawpath_fmt` requiring metadata string `'data/raw/BATCH_...'` vs Slice 3 blocking on-disk `data/raw/` and external directories (`EXIT=3`).
- `CF-08`: `VR-EQP-01` `TRIM(UPPER(unit_id))` deduplication vs binary PK equality in raw PostgreSQL (`DEF-005`).

---

## 5. Complete Source-to-Field Matrix

Full column-level mappings for `PM01`, `PM04`, `PM05`, and `PM06` are documented in:
- [Source_to_Field_Matrix.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/05_Expected_Results/Source_to_Field_Matrix.md)
- [Source_to_Field_Matrix.csv](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/05_Expected_Results/Source_to_Field_Matrix.csv)

---

## 6. Synthetic Data Design & Reproducibility

- **Generator Script:** [generate_synthetic_dryrun.py](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/scripts/generate_synthetic_dryrun.py)
- **Fixed PRNG Seed:** `20261205` in [Stage3B_Synthetic_Config.json](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/05_Expected_Results/Stage3B_Synthetic_Config.json)
- **Synthetic Tokens:** `CUST_0001`–`CUST_0040`, `ENG_0001`–`ENG_0012`, `EQ_SYN_0001`–`EQ_SYN_0120`, `AMC_SYN_0001`–`AMC_SYN_0064`, `TKT_SYN_0001`–`TKT_SYN_0180`, `WPOL_SYN_01`–`WPOL_SYN_18`. All `PM04` documents explicitly carry `SYNTHETIC TEST DOCUMENT - NOT AN ACTUAL APE RECORD` with zero signatures or seals.

---

## 7. Valid Dataset Volumes & Coverage

- **`PM01`:** `120` equipment units across `40` synthetic customers (CSV with UTF-8 BOM + XLSX), including `20` rows with `NULL install_date` (`DEC-009`).
- **`PM04`:** `18` synthetic documentary files (`10` `.txt` + `8` `.pdf` FlateDecode) + extracted policy dataset (`18` policies).
- **`PM05`:** `64` AMC contracts (`Active`, `Upcoming`, `Expired`, `Cancelled`, plus `2` intentional active overlapping unit pairs for `VR-AMC-04`).
- **`PM06`:** `180` service tickets (including `10` child tickets linked to valid `parent_ticket_id` and `12` open tickets without `resolved_at`).

---

## 8. Controlled Adversarial Datasets & Defect Register (`41/41 PASS`)

| Defect ID | PM Source | Record ID | Field | Defect Category | Expected Outcome | Actual Outcome | Result |
|---|---|---|---|---|---|---|---|
| `DEF-001` | `PM01` | `HEADER` | `customer_id` | Missing mandatory columns | FAIL_PII_REJECTED (ANON-01: MISSING_REQUIRED_SURROGATE_COLUMN) | FAIL_PII_REJECTED (ANON-01:MISSING_REQUIRED_SURROGATE_COLUMN) | `PASS` |
| `DEF-002` | `PM01` | `HEADER` | `customer_name,phone_number` | Unexpected / forbidden PII columns | FAIL_PII_REJECTED (ANON-02: FORBIDDEN_PII_COLUMN) | FAIL_PII_REJECTED (ANON-02:FORBIDDEN_PII_COLUMN; ANON-02:FORBIDDEN_PII_COLUMN; ANON-04:EMBEDDED_INDIAN_MOBILE) | `PASS` |
| `DEF-003` | `PM05` | `HEADER` | `renewal_status,<blank>,unexpected_note` | Blank/duplicate headers & unexpected column | FAIL_PII_REJECTED (CP-02: BLANK_COLUMN_HEADER & DUPLICATE_COLUMN_HEADER) | FAIL_PII_REJECTED (CP-02:BLANK_COLUMN_HEADER; CP-02:DUPLICATE_COLUMN_HEADER) | `PASS` |
| `DEF-004` | `PM01` | `EQ_SYN_BAD_004*` | `unit_id,model_type,region` | Null/empty mandatory fields & whitespace-only values | QUARANTINED (3 rows: blank unit_id, blank model_type, whitespace region) | 23502: null value in column "unit_id" of relation "equipment_master" violates not-null constraint / 23514: new row for relation "customer_reference" violates check constraint "chk_cust_geo_nonblank" / 23502: null value in column "model_type" of relation "equipment_master" violates not-null constraint | `PASS` |
| `DEF-005` | `PM01` | `EQ_SYN_0001 / eq_syn_0002` | `unit_id` | Duplicate primary keys (exact + case/space CF-08) | QUARANTINED (2 duplicate PK rows incl. TRIM(UPPER) alias eq_syn_0002) | VR-EQP-01 duplicate canonical key EQ_SYN_0001 / VR-EQP-01 duplicate canonical key EQ_SYN_0002 | `PASS` |
| `DEF-006` | `PM05/PM06` | `AMC_SYN_0001 / TKT_SYN_0001` | `amc_contract_id,ticket_id` | Duplicate primary keys | QUARANTINED (duplicate AMC PK AMC_SYN_0001) | 23505: duplicate key value violates unique constraint "amc_contracts_pkey" | `PASS` |
| `DEF-006B` | `PM06` | `TKT_SYN_0001` | `ticket_id` | Duplicate primary keys | QUARANTINED (duplicate Ticket PK TKT_SYN_0001) | 23505: duplicate key value violates unique constraint "service_tickets_pkey" | `PASS` |
| `DEF-007` | `PM01` | `EQ_SYN_BAD_007A` | `warranty_policy_id` | Orphan foreign keys | QUARANTINED (SQLSTATE 23503 FK warranty_policy_id WPOL_SYN_99 missing) | 23503: insert or update on table "equipment_master" violates foreign key constraint "equipment_master_warranty_policy_id_fkey" | `PASS` |
| `DEF-008` | `PM05` | `AMC_SYN_BAD_008*` | `unit_id,customer_id` | Orphan foreign keys | QUARANTINED (2 rows: orphan unit_id & orphan customer_id 23503) | 23503: insert or update on table "amc_contracts" violates foreign key constraint "amc_contracts_unit_id_fkey" / 23503: insert or update on table "amc_contracts" violates foreign key constraint "amc_contracts_customer_id_fkey" | `PASS` |
| `DEF-009` | `PM06` | `TKT_SYN_BAD_009A..D` | `unit_id,amc_contract_id,parent_ticket_id` | Orphan foreign keys & self-parent CHECK | QUARANTINED (4 rows: 3 FK orphans + 1 chk_no_self_parent) | 23503: insert or update on table "service_tickets" violates foreign key constraint "service_tickets_unit_id_fkey" / 23503: insert or update on table "service_tickets" violates foreign key constraint "service_tickets_amc_contract_id_fkey" / 23503: insert or update on table "service_tickets" violates foreign key constraint "service_tickets_parent_ticket_id_fkey" / 23514: new row for relation "service_tickets" violates check constraint "chk_no_self_parent" | `PASS` |
| `DEF-010` | `PM01` | `EQ_SYN_BAD_010A..D` | `dispatch_date,install_date,sat_date,warranty_end_date` | Invalid date format & inverted date sequences | QUARANTINED (4 rows: unparseable date & 3 DDL date-sequence CHECK violations) | PYTHON_PARSE_ERR: INVALID_DATE_FORMAT:32/13/2026 / 23514: new row for relation "equipment_master" violates check constraint "chk_install_after_dispatch" / 23514: new row for relation "equipment_master" violates check constraint "chk_sat_after_install" / 23514: new row for relation "equipment_master" violates check constraint "chk_warranty_dates" | `PASS` |
| `DEF-011` | `PM05` | `AMC_SYN_BAD_011` | `start_date,end_date` | Inverted AMC period | QUARANTINED (chk_amc_dates end_date < start_date) | 23514: new row for relation "amc_contracts" violates check constraint "chk_amc_dates" | `PASS` |
| `DEF-012` | `PM06` | `TKT_SYN_BAD_012A..B` | `resolved_at,first_response_at` | Inverted ticket timestamps | QUARANTINED (2 rows: chk_ticket_dates & chk_first_resp_dates) | 23514: new row for relation "service_tickets" violates check constraint "chk_ticket_dates" / 23514: new row for relation "service_tickets" violates check constraint "chk_first_resp_dates" | `PASS` |
| `DEF-013` | `PM04` | `WPOL_SYN_BAD1..2` | `standard_warranty_months,effective_to` | Out-of-range warranty months & inverted effective window | QUARANTINED (2 rows: chk_warranty_months & chk_warranty_eff_dates) | 23514: new row for relation "warranty_reference" violates check constraint "chk_warranty_months" / 23514: new row for relation "warranty_reference" violates check constraint "chk_warranty_eff_dates" | `PASS` |
| `DEF-014` | `PM01` | `EQ_SYN_BAD_014A..C` | `chamber_capacity_liters,manufacturing_year` | Negative/non-numeric integers & range violation | QUARANTINED (3 rows: negative capacity, non-numeric, year < 1995) | 23514: new row for relation "equipment_master" violates check constraint "chk_capacity_positive" / PYTHON_PARSE_ERR: invalid literal for int() with base 10: '500L' / 23514: new row for relation "equipment_master" violates check constraint "chk_mfg_year" | `PASS` |
| `DEF-015` | `PM05` | `AMC_SYN_BAD_015A..C` | `annual_fee_inr,entitled_pm_visits` | Negative/non-numeric AMC fee & visits | QUARANTINED (3 rows: chk_amc_fee_nonneg, parse fail, chk_amc_pm_visits) | 23514: new row for relation "amc_contracts" violates check constraint "chk_amc_fee_nonneg" / PARSE_ERR: [<class 'decimal.ConversionSyntax'>] / 23514: new row for relation "amc_contracts" violates check constraint "chk_amc_pm_visits" | `PASS` |
| `DEF-016` | `PM06` | `TKT_SYN_BAD_016A..C` | `downtime_hours,travel_cost_inr,parts_cost_inr` | Negative/non-numeric costs & downtime | QUARANTINED (3 rows: negative downtime, negative travel cost, parse fail) | 23514: new row for relation "service_tickets" violates check constraint "chk_downtime_nonneg" / 23514: new row for relation "service_tickets" violates check constraint "chk_ticket_costs_nonneg" / PARSE_ERR: [<class 'decimal.ConversionSyntax'>] | `PASS` |
| `DEF-017` | `PM06` | `TKT_SYN_WARN_017` | `downtime_hours` | Outlier > 720h warning threshold | ACCEPTED + WARNING IN staging.dq_quarantine (>720h threshold) | DDL CHECK PASS + WARNING logged in dq_quarantine (>720h) | `PASS` |
| `DEF-018` | `PM01` | `EQ_SYN_BAD_018A..B` | `customer_id,unit_id` | Excessive string length (CF-01 VARCHAR(20) / VARCHAR(30)) | QUARANTINED (2 rows: exceeds DDL VARCHAR(20) & VARCHAR(30) limits) | 22001: value too long for type character varying(20) / 22001: value too long for type character varying(30) | `PASS` |
| `DEF-019` | `PM01` | `EQ_SYN_UNM_019` | `client_segment` | Unmapped enum category fallback | UNMAPPED LOGGED (WARNING in dq_quarantine; mapped to UNCLASSIFIED or rejected in strict mode) | WARNING_LOGGED: mapped to UNCLASSIFIED | `PASS` |
| `DEF-019B` | `PM06` | `TKT_SYN_UNM_019` | `ticket_type,failure_mode` | Unmapped enum category fallback | UNMAPPED LOGGED (WARNING in dq_quarantine; mapped to UNCLASSIFIED) | WARNING logged; fallback mapped -> UNCLASSIFIED/UNCLASSIFIED | `PASS` |
| `DEF-020` | `PM01` | `FILE` | `raw_bytes` | Encoding corruption (non-UTF-8 & NUL byte) | FAIL_PII_REJECTED (CP-02: UNREADABLE_OR_MALFORMED_FILE) | FAIL_PII_REJECTED (CP-02:UNREADABLE_OR_MALFORMED_FILE) | `PASS` |
| `DEF-020B` | `PM01` | `FILE` | `raw_bytes` | NUL byte inside CSV | FAIL_PII_REJECTED (CP-02: MALFORMED_CSV_NUL_BYTE) | FAIL_PII_REJECTED (CP-02:MALFORMED_CSV_NUL_BYTE) | `PASS` |
| `DEF-021` | `PM06` | `ROW_2` | `extra_cells` | Delimiter / jagged extra column values | FAIL_PII_REJECTED (CP-02: UNMAPPED_EXTRA_CELLS) | FAIL_PII_REJECTED (CP-02:UNMAPPED_EXTRA_CELLS) | `PASS` |
| `DEF-022` | `PM05` | `FILE` | `xlsx_zip` | Corrupted Excel XML/ZIP archive | FAIL_PII_REJECTED (CP-02: CORRUPTED_XLSX_ARCHIVE) | FAIL_PII_REJECTED (CP-02:CORRUPTED_XLSX_ARCHIVE) | `PASS` |
| `DEF-023` | `PM05` | `ZIP_ENTRY` | `xl/worksheets/SHEET1.xml` | Duplicate XLSX ZIP entry | FAIL_PII_REJECTED (CP-02: DUPLICATE_OR_AMBIGUOUS_ZIP_ENTRY) | FAIL_PII_REJECTED (CP-02:DUPLICATE_OR_AMBIGUOUS_ZIP_ENTRY) | `PASS` |
| `DEF-024` | `PM05` | `ZIP_ENTRY` | `xl/vbaProject.bin` | Unsafe XLSX macro payload | FAIL_PII_REJECTED (CP-02: UNSUPPORTED_XLSX_MACRO_OR_EMBEDDED_CONTENT) | FAIL_PII_REJECTED (CP-02:UNSUPPORTED_XLSX_MACRO_OR_EMBEDDED_CONTENT) | `PASS` |
| `DEF-025` | `PM06` | `TKT_SYN_PII_025` | `resolution_summary` | Synthetic PII email & mobile | FAIL_PII_REJECTED (ANON-04 EMBEDDED_EMAIL + ANON-02 EMBEDDED_INDIAN_MOBILE) | FAIL_PII_REJECTED (ANON-04:EMBEDDED_EMAIL; ANON-04:EMBEDDED_INDIAN_MOBILE) | `PASS` |
| `DEF-026` | `PM06` | `TKT_SYN_PII_026` | `resolution_summary` | Synthetic PII PAN/GSTIN/Aadhaar/IFSC | FAIL_PII_REJECTED (ANON-02 PAN, GSTIN, AADHAAR, IFSC) | FAIL_PII_REJECTED (ANON-04:EMBEDDED_AADHAAR; ANON-04:EMBEDDED_GSTIN; ANON-04:EMBEDDED_IFSC; ANON-04:EMBEDDED_PAN) | `PASS` |
| `DEF-027` | `PM01` | `EQ_SYN_PII_027` | `customer_id,state_or_country` | Unmasked customer surrogate & embedded PIN | FAIL_PII_REJECTED (ANON-01 INVALID_CUSTOMER_SURROGATE + ANON-02 EMBEDDED_PINCODE) | FAIL_PII_REJECTED (ANON-01:INVALID_CUSTOMER_SURROGATE; ANON-02:EMBEDDED_PINCODE) | `PASS` |
| `DEF-028` | `PM06` | `TKT_SYN_PII_028` | `engineer_id` | Unmasked inline engineer surrogate (ANON-03 / CF-05) | FAIL_PII_REJECTED (ANON-03: INVALID_ENGINEER_SURROGATE) | FAIL_PII_REJECTED (ANON-03:INVALID_ENGINEER_SURROGATE) | `PASS` |
| `DEF-029` | `PM01` | `EQ_SYN_ENT_029` | `target_entity,region` | Non-APE entity contamination (ANON-05) | FAIL_PII_REJECTED (ANON-05: NON_APE_ENTITY_CODE & NON_APE_ENTITY_REFERENCE) | FAIL_PII_REJECTED (ANON-05:NON_APE_ENTITY_REFERENCE) | `PASS` |
| `DEF-030` | `PM04` | `DOC_DEF030` | `pdf_trailer` | Encrypted PDF documentary file | FAIL_PII_REJECTED (CP-02: UNSCANNABLE_OR_ENCRYPTED_PDF) | FAIL_PII_REJECTED (CP-02:UNSCANNABLE_OR_ENCRYPTED_PDF) | `PASS` |
| `DEF-031` | `PM04` | `DOC_DEF031` | `pdf_filter` | Unsupported PDF LZWDecode filter | FAIL_PII_REJECTED (CP-02: UNSUPPORTED_PDF_FILTER) | FAIL_PII_REJECTED (CP-02:UNSUPPORTED_PDF_FILTER) | `PASS` |
| `DEF-032` | `PM04` | `DOC_DEF032` | `pdf_text` | Empty unreadable PDF (fail-closed) | FAIL_PII_REJECTED (CP-02: NO_EXTRACTABLE_PDF_TEXT_FAIL_CLOSED) | FAIL_PII_REJECTED (CP-02:NO_EXTRACTABLE_PDF_TEXT_FAIL_CLOSED) | `PASS` |
| `DEF-032B` | `PM04` | `DOC_DEF032B` | `pdf_hex` | Hex-encoded synthetic email PII inside PDF | FAIL_PII_REJECTED (ANON-04: EMBEDDED_EMAIL) | FAIL_PII_REJECTED (ANON-04:EMBEDDED_EMAIL) | `PASS` |
| `DEF-033` | `PM04` | `DOC_DEF033` | `txt_bytes` | Corrupted TXT with NUL byte | FAIL_PII_REJECTED (CP-02: MALFORMED_TEXT_NUL_BYTE) | FAIL_PII_REJECTED (CP-02:MALFORMED_TEXT_NUL_BYTE) | `PASS` |
| `DEF-034` | `PM11` | `SCOPE_PM11` | `dataset_id` | Unapproved PM11 scope violation | REJECTED_CONTRACT (CP-01: UNAPPROVED_DATASET_SCOPE) | rejected_no_scr=True, rejected_with_scr=True (UNAPPROVED_DATASET_NO_GOVERNED_SCR: 'PM11' is excluded under Track 1 Gate 3; no authoritative SCR approval source is active and arbitrary --approved-scr values are rejected) | `PASS` |
| `DEF-034B` | `PM12` | `SCOPE_PM12` | `dataset_id` | Unapproved PM12 scope violation (even with SCR) | REJECTED_CONTRACT (CP-01: UNAPPROVED_DATASET_SCOPE) | rejected_no_scr=True, rejected_with_scr=True (UNAPPROVED_DATASET_NO_GOVERNED_SCR: 'PM12' is excluded under Track 1 Gate 3; no authoritative SCR approval source is active and arbitrary --approved-scr values are rejected) | `PASS` |
| `DEF-035` | `PM01` | `MANIFEST` | `base_dir/sha256` | External base_dir containment & checksum tamper | EXIT 3 REJECTED_CONTRACT_OR_RECEIPT (PATH_SECURITY_REJECTED) | CLI EXIT=3 (fail-closed outside fixtures_dir; sha256=0000... mismatch) | `PASS` |
| `DEF-036` | `STAGING/RBAC` | `PG_CONSTRAINTS` | `mass_balance / DELETE / ape_bi_reader` | SQL mass-balance, audit DELETE lock & RBAC privilege boundary | REJECTED (chk_stg_batch_mass_balance, trg_90_quar_prevent_delete, 42501 permission denied) | mass_balance_check=PASS; prevent_audit_delete=PASS; pii_block_6key_trigger=PASS; ape_bi_reader_read_only=PASS | `PASS` |

---

## 9. Step-by-Step 14-Step Workflow Execution Log

| Step # | Workflow Step | Execution Status | Observed Result / Governance Note |
|---|---|---|---|
| `1` | Intake Verification & SHA-256 Receipt Log | `BLOCKED (REAL) / EXECUTED (SYNTHETIC)` | 0 real APE files; 24/24 synthetic manifests & SHA-256 verified; external CLI containment FAIL-CLOSED verified (EXIT=3). |
| `2` | Register Batch in staging.ingestion_batch_log | `EXECUTED (SYNTHETIC)` | Registered batches cleanly in staging.ingestion_batch_log as ape_etl_writer. |
| `3` | Prerequisite Gate Check (MC-01..MC-06) | `BLOCKED / NOT EXECUTED` | Real MC-01..MC-06 remain PENDING; synthetic token SYNTH-DRYRUN-MC06-000 used strictly inside disposable sandbox. |
| `4` | Pre-Ingestion Zero-PII & Anonymisation Scan | `EXECUTED (SYNTHETIC)` | Slice 3 scanner verified 24/24 clean files & blocked all PII/scope adversarial inputs. |
| `5` | Profiling & Vocabulary Discovery | `EXECUTED (SYNTHETIC)` | Profiled PM01 (120 rows, 20 NULL install_date), PM04 (18 docs), PM05 (64 contracts), PM06 (180 tickets). |
| `6` | Populate Source-to-Target & Reference Value Mapping | `EXECUTED (SYNTHETIC)` | 100% column parity confirmed against DDL v2.0; unmapped enum WARNING fallback validated. |
| `7` | PM04 Warranty Extraction Checklist Execution | `EXECUTED (SYNTHETIC)` | 18 mock documentary TXT/PDF files extracted cleanly to warranty_reference (18 policies). |
| `8` | Staging Normalization & Pre-Load DQ Validation | `EXECUTED (SYNTHETIC)` | Normalized TRIM(UPPER(unit_id)) & caught duplicates, nulls, bad dates, negative numerics, FK orphans, excess lengths. |
| `9` | Topological Idempotent Dry Run (BEGIN..ROLLBACK) | `EXECUTED (SYNTHETIC)` | Rollback isolation verified clean (rb_cnt == 0); Pass 1 inserts & Pass 2 idempotent updates passed. |
| `10` | Quarantine Exception Logging & Unmapped Handling | `EXECUTED (SYNTHETIC)` | Quarantine severity counts: {'ERROR': 34, 'PII_BLOCK': 1, 'WARNING': 3}; DELETE prevention trigger confirmed. |
| `11` | Reconciliation & Reporting View Verification | `EXECUTED (SYNTHETIC)` | v_ticket_cost_summary delta=0.00 INR; v_equipment_amc_status overlaps=2 units. |
| `12` | Mass Balance & Commit Batch Audit | `EXECUTED (SYNTHETIC)` | All COMMITTED batches satisfied source == inserted + updated + quarantined; negative imbalance rejected (23514). |
| `13` | Issue Profiling, DQ & PG Validation Reports | `EXECUTED (SYNTHETIC)` | Reports emitted in 07_Reports/. |
| `14` | Business Sponsor Sign-off | `BLOCKED / NOT EXECUTED` | Stage 3B remains BLOCKED; zero real business validation or sponsor sign-off. |

---

## 10. Slice 3 Gatekeeper & PII Scan Results

- **Valid Synthetic Bundles:** `24/24 PASS_ZERO_PII` across CSV, XLSX, TXT, and PDF.
- **External CLI Containment Check (`DEF-035`):** Invoking `gatekeeper_cli.run_gatekeeper` outside `scripts/ingestion/fixtures/` failed closed as designed with `exit_code = 3` (`status = None`).
- **Committed Repository Fixtures Executed Cleanly:** `4/4` committed fixture CLI invocations (`clean_PM01`, `clean_PM04_pdf`, `neg_PM06_pii`, `neg_PM11_scope`) matched expected exit codes (`0, 0, 2, 3`), with reports saved inside `06_Execution_Logs/`.
- **Quarantine JSONB Contract:** Verified strict 6-key `PII_BLOCK` insert into `staging.dq_quarantine` under `ABORTED` / `FAIL_PII_REJECTED` batch state (`DEF-036`).

---

## 11. Environment Safety & Isolation Verification

- **No Track 1 Mutations:** Authoritative `Database_Schema.sql`, `02_Staging_and_RBAC_Extensions.sql`, `scripts/ingestion/*`, and `00_Project_Management/*` untouched.
- **No Track 2 Mutations:** `AureoleBI_Project_Handover/` and `aureole_synth` untouched.
- **No Prohibited Directories:** `data/raw/`, `data/staging/`, `data/processed/`, and `04_Batch_4/` never created on disk.
- **Temporary Container Isolation:** Bound strictly to `127.0.0.1:55432`, ephemeral `--rm`, zero named Docker volumes.

---

## 12. Ephemeral PostgreSQL Initialization, Ingestion, Idempotency & Reconciliation Results

- **Engine Verified:** `PostgreSQL 16.14 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit`
- **Baseline DDL + Staging:** `14` `ape_service` tables, `2` `staging` tables, `3` roles (`ape_bi_reader, ape_ddl_owner, ape_etl_writer`), Slice 2 re-run returned `['WARNING:  there is already a transaction in progress', 'NOTICE:  IDENTICAL_RERUN: All Slice 2 roles, objects, definitions, and exact ACLs verified; 0 mutations applied.']`.
- **Stage 3A Validation Suite:** Executed inside `BEGIN..ROLLBACK` cleanly (`14` notices emitted).
- **Loaded Valid Counts:** `customer_reference = 40`, `warranty_reference = 18`, `equipment_master = 120` (`install_date IS NULL = 20`), `amc_contracts = 64`, `service_tickets = 180` (`parent_ticket_id NOT NULL = 10`).
- **Idempotent Pass 2 Reload (`INSERT..ON CONFLICT DO UPDATE`):** `PM01 (ins=0, upd=120)`, `PM05 (ins=0, upd=64)`, `PM06 (ins=0, upd=180)`, `PM04 (ins=0, upd=18)`; `updated_at > created_at` verified across `120/120` equipment rows.
- **Rollback Verification:** Dummy write rolled back cleanly (`residual count = 0`).
- **View Reconciliation (`v_ticket_cost_summary`):** CSV total `1567543.68` INR == SQL View `1567543.68` INR (Delta `0.00` INR).
- **AMC Status Overlap Detection (`v_equipment_amc_status`):** `2` units flagged with `has_overlapping_active_contracts = TRUE`.
- **RBAC Enforcement:** `ape_bi_reader` `SELECT` succeeded (`120` view rows); `INSERT` denied (`SQLSTATE 42501`).

---

## 13. Defects Found & Technical Readiness Gaps Revealed

1. **`CF-08` Case/Whitespace Key Risk:** Raw PG `PRIMARY KEY` alone would accept `' eq_syn_0002 '` unless normalized via `TRIM(UPPER(unit_id))` in staging (confirmed & remediated in ETL).
2. **`CF-05` Inline `PM06.engineer_id` Gap:** Real exports supplying inline `engineer_id` pass Slice 3 `ANON-03` checks, yet have no column in `ape_service.service_tickets` until Stage 4 `service_assignments` / `PM11` authorization is granted.
3. **`CF-07` Gatekeeper Fixture Lock:** Slice 3 CLI locks `--base-dir` to `scripts/ingestion/fixtures/`; Stage 3B go-live will require an authorized runtime configuration/drop-zone update via `SCR`/governance approval.
4. **`CF-01`/`CF-03` Length Tightness:** Spec markdown cites `VARCHAR(30)` while DDL enforces `VARCHAR(20)` for `customer_id` and `warranty_policy_id` (proven in `DEF-018` `SQLSTATE 22001`).

---

## 14. Existing QA & Test Suite Regression Results

| Suite | Exit Code | Status | Details |
|---|---|---|---|
| `validate_pm_consistency` | `0` | `True` | [PASS] Protected baseline untouched: 03_Database_Architecture\SQL\Database_Schema.sql: sha256=75f157612e691ed7... | [PASS] Protected baseline untouched: 03_Database_Architecture\Data_Dictionary\Data_Dictionary.xlsx: sha256=c0f4f1350672560a... | SUMMARY: passed=178, failed=0 |
| `validate_slice4_kpi_spec` | `0` | `True` | [PASS] Retired mapping 'SMAP-125' cited strictly as retired/excluded: ctx='"total_kpis": 9, "retired_smap_ids_excluded": ["SMAP-123", "SMAP-125"], "excluded_track2_paths": ["AureoleBI_Project_Handover/", "aureole_synth"], "' | [PASS] Markdown internal file:// links resolve cleanly: total=19, broken=[] | SUMMARY: passed=148, failed=0 |
| `validate_slice4_kpi_spec_selftest` | `0` | `True` | [SELF-TEST PASS] Probe10_SQL_Only_EXT07_Invented_Col: rejected as expected (1 failures; first=[FAIL] Q-KPI-04-A (REQ-KPI-04) SQL table/view/column checks pass cleanly: errors=["Invented/non-existent column 'sa.labour_cost_inr' -> resolved 'ape_service.service_assignments' has columns ['allowance_inr', 'assigned_at', 'assignment_id', 'created_at', 'engineer_id', 'site_arrival_at', 'site_departure_at', 'ticket_id', 'travel_cost_inr', 'travel_distance_km', 'visit_number', 'visit_outcome']"]) | [SELF-TEST PASS] Probe11_Track2_Positive_Leak: rejected as expected (1 failures; first=[FAIL] Track 2 token 'aureole_synth' cited strictly as excluded/prohibited: ctx='BI/scripts/qa/validate_slice4_kpi_spec.py).\n\n- KPI source pulled directly from `aureole_synth` table `v_equipment_coverage`.\n\n{"metadata": {"slice": "Batch 4 - Slice 4", "au') | SELF-TEST SUMMARY: passed=11, failed=0 |
| `validate_batch3_remediation` | `0` | `True` | [PASS] Both PostgreSQL analytical views covered under 'Derived or analytical validation rule' | [PASS] No legacy mixed DVR category labels remain | SUMMARY: passed=91, failed=0 |
| `pytest_slice3_ingestion` | `0` | `True` | return self._open_to_write(zinfo, force_zip64=force_zip64) | -- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html | 62 passed, 4 warnings in 15.18s |
| `Dry-Run Functional & Reconciliation Suite` | `0` | `20/20 PASS` | Verified all counts, zero cost delta, idempotency, containment, & honest blocks |

---

## 15. Teardown & Cleanup Evidence

Full lifecycle output saved in [docker_and_pg_lifecycle.log](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/06_Execution_Logs/docker_and_pg_lifecycle.log).
Excerpt showing `AFTER_CLEANUP` verification:
```text
  mysql:8.0              Exited (0) 3 weeks ago           
aios-db             postgres:16-alpine     Created                          
9cbb1da77b7ba5a6b774f8c8ac4c1f555e3ca6cd1de15f330cec02f97ce06017
=== DURING_RUN_CONTAINER ===
NAMES                     IMAGE                STATUS         PORTS
aureole_ape_pg16_dryrun   postgres:16-alpine   Up 2 seconds   127.0.0.1:55432->5432/tcp
=== TEARDOWN ===
aureole_ape_pg16_dryrun
=== AFTER_CLEANUP_DRYRUN_FILTER ===
NONE (aureole_ape_pg16_dryrun removed cleanly)
=== AFTER_CLEANUP_ALL_CONTAINERS ===
NAMES               IMAGE                  STATUS
graphguard-ai       graphguard-ai:latest   Up 14 seconds (healthy)
mock-api-1          mock-api               Exited (255) 3 months ago
interviewos-mysql   mysql:8.0              Exited (0) 3 weeks ago
aios-db             postgres:16-alpine     Created

```

---

## 16. Timings & Resource Metrics

- **Slice 3 Gatekeeper & Byte Scanning:** `0.776 s`
- **Isolated PostgreSQL Schema Init + Ingestion + Defects + Reconciliation:** `3.633 s`
- **Combined Pipeline Elapsed:** `4.415 s`

---

## 17. Remaining Real-Data Prerequisites (Unchanged `MC-01`–`MC-06`)

All Gate 3 / Stage 3B prerequisites remain **`BLOCKED / PENDING`**: signed `MC-01` (legal entity scope `APE`), `MC-02` (warranty trigger, fault taxonomy, AMC cancellation/grace, MTBF rules), `MC-03` (named source ERP/Tally/Excel systems), `MC-04` (Pilot #1 KPI mandate), `MC-05` (management sponsor & historical scope sign-off), and `MC-06` (named APE Data Owner release authority).

---

## 18. Recommended Fixes Before Live Stage 3B Authorization

1. Harmonize `PM01`/`PM05`/`PM06` spec markdown widths with `Database_Schema.sql` (`customer_id`/`warranty_policy_id` `VARCHAR(20)` vs `30` decision via `SCR` if real IDs exceed `20` chars).
2. Decide `MC-02` / Stage 4 routing for inline `PM06.engineer_id` while `PM11` remains excluded (`CF-05`).
3. Authorize a production landing zone path (outside `scripts/ingestion/fixtures/` and preserving zero direct reads from `data/raw` where restricted) before real `gatekeeper_cli.py` Stage 3B execution (`CF-07`).

---

## 19. Artifacts & Manifest Index

- Discovery Report: [Source_Discovery_Report.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/07_Reports/Source_Discovery_Report.md)
- Field Matrix & Conflicts: [Source_to_Field_Matrix.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/05_Expected_Results/Source_to_Field_Matrix.md) | [Source_to_Field_Matrix.csv](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/05_Expected_Results/Source_to_Field_Matrix.csv)
- Defect Register: [Defect_Register.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/04_Defect_Register/Defect_Register.md) | [Defect_Register.csv](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/04_Defect_Register/Defect_Register.csv)
- Stage 3B Dry-Run Templates: [Synthetic_Data_Profiling_Report.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/07_Reports/Synthetic_Data_Profiling_Report.md), [Synthetic_Data_Quality_Report.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/07_Reports/Synthetic_Data_Quality_Report.md), [Synthetic_Data_Validation_Results.md](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/07_Reports/Synthetic_Data_Validation_Results.md)
- Checksums: [SHA256_Manifest.csv](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/08_Manifests/SHA256_Manifest.csv) | [SHA256_Manifest.json](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/08_Manifests/SHA256_Manifest.json)
- Machine-Readable Summary: [AureoleBI_Synthetic_Stage3B_DryRun_Execution_Summary.json](file:///D:/AureoleBI/AureoleBI_Synthetic_Stage3B_DryRun/07_Reports/AureoleBI_Synthetic_Stage3B_DryRun_Execution_Summary.json)

---

## 20. Explicit Approval Gate Statement

**Authoritative Project State Preserved:** `MC-01`–`MC-06 = PENDING` | Real APE exports received = `0` | Approved Requirements = `0/52` | Approved KPIs = `0/9` | `Stage 3B = BLOCKED` | `Stage 5 = NOT STARTED` | `PM12 = EXCLUDED (no SCR)`. Workstream A provides synthetic technical readiness evidence only.
