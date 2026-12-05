# AureoleBI Batch 4, Slice 3 — Final Independent Security Audit Report

- **Audit Date:** `2026-12-05`
- **Repository:** `D:\AureoleBI` (Branch: `main`, Anchor `HEAD`: `a8e39d2b92b265b7bde9b4d6719b4616656a8d25`)
- **Governance Mandate:** `DEC-020` / `DEC-022` (Batch 4 Workstream A Prep Only — Synthetic Fixtures Only)
- **Final Audit Verdict:** **`READY FOR FINAL COMMIT REVIEW`** *(Passed Final Independent Security Re-Audit and Final Commit Readiness Review with `91/91` Batch 3 QA, `149/149` PM consistency, `62/62` ingestion security tests, `17/17` CLI subprocess runs, and `10/10` protected baseline SHA-256 hashes unchanged)*

---

## 1. Audit Scope & Read-Only Methodology

The audit and subsequent final re-audit evaluated the Batch 4 Slice 3 **Pre-Ingestion Export Receipt & PII Gatekeeper CLI** (`scripts/ingestion/`) and synchronized `DEC-022` governance/QA updates against Workstream A requirements, `CP-01`–`CP-04`, `ANON-01`–`ANON-05`, and Track 1 scope restrictions:

- **Strict Read-Only Re-Audit Execution:** Final re-audit verification inspected exact source implementations, Git state, protected file digests, and diffs without mutating repository deliverables, generating `.pyc`/`.pytest_cache` caches (`python -B`, `pytest -p no:cacheprovider`), or accessing any non-synthetic data (`HAS_DATA_DIR=False`, `HAS_PYTEST_CACHE=False`).
- **Ephemeral Adversarial Sandboxing:** All adversarial payloads (malformed OOXML, ZIP shadows, JSON duplicate keys, NTFS junctions, giant merged ranges, custom relationship targets, and canary metadata manifests) were generated solely inside ephemeral `tempfile.TemporaryDirectory()` folders outside `D:\AureoleBI`.
- **Loader Instrumentation & Subprocess Budgets:** Security tests monkeypatched `openpyxl.load_workbook` and `zipfile.ZipFile.open` inside isolated processes to prove malformed/hostile OOXML packages reject **prior to `openpyxl` loading (`load_calls=0`)**, and timed critical DoS vectors under strict subprocess timeouts.

---

## 2. Vulnerability Remediation Lifecycle (`AUD-01`–`AUD-07` & `NEW-01`–`NEW-03`)

### 2.1 Initial Gatekeeper Security Audit Findings (`AUD-01`–`AUD-07`) — **`VERIFIED FIXED`**

| ID | Vulnerability Summary | Remediated Control & Verification Location | Status |
| :--- | :--- | :--- | :--- |
| **`AUD-01`** | Syntax-only `--approved-scr` bypass could authorize `PM11`/`PM12` without a governed SCR register | `SCR_AUTHORIZATION_ENABLED = False`; `validate_dataset_scope` unconditionally rejects `PM11`/`PM12` and any arbitrary `--approved-scr` token across CLI and Python APIs ([contracts.py](file:///D:/AureoleBI/scripts/ingestion/contracts.py), [receipt_verifier.py](file:///D:/AureoleBI/scripts/ingestion/receipt_verifier.py)). | **VERIFIED FIXED** |
| **`AUD-02`** | Fail-open / under-checked PDF & XLSX content paths (filters, hex/UTF-16BE encodings, macros, drawings, comments, hyperlinks, formulas, metadata) | `_extract_pdf_text_lines` enforces `/FlateDecode`-only streams, rejects `/Encrypt`, `/JavaScript`, `/XFA`, and undecodable binary streams; `_validate_xlsx_zip_package` + `_scan_xlsx_bytes` block macros/ActiveX/embeddings/drawings and scan all surfaces ([pii_scanner.py](file:///D:/AureoleBI/scripts/ingestion/pii_scanner.py)). | **VERIFIED FIXED** |
| **`AUD-03`** | Direct `scan_file_for_pii` public API exposed without scope / containment guard | Public `scan_file_for_pii` enforces `validate_dataset_scope` and `validate_contained_file` inside `PERMITTED_FIXTURES_DIR`; internal `_scan_verified_bytes` is unexported ([__init__.py](file:///D:/AureoleBI/scripts/ingestion/__init__.py), [pii_scanner.py](file:///D:/AureoleBI/scripts/ingestion/pii_scanner.py)). | **VERIFIED FIXED** |
| **`AUD-04`** | Path traversal, percent-encoding, UNC/drive prefixes, `data/raw|staging|processed`, and Windows NTFS junctions | `_assert_no_links_in_chain`, `validate_permitted_base_dir`, `validate_permitted_manifest_path`, and `validate_safe_relpath` inspect every ancestor and path node before `.resolve()`, block percent-encoding/UNC/ADS, and enforce synthetic containment ([receipt_verifier.py](file:///D:/AureoleBI/scripts/ingestion/receipt_verifier.py)). | **VERIFIED FIXED** |
| **`AUD-05`** | TOCTOU race between SHA-256 verification and PII scanning | `verify_receipt_manifest` performs a single bounded disk read (`read_bounded_bytes`) into immutable `verified_bytes`; `run_gatekeeper` passes that exact buffer to `_scan_verified_bytes` without reopening disk paths ([gatekeeper_cli.py](file:///D:/AureoleBI/scripts/ingestion/gatekeeper_cli.py)). | **VERIFIED FIXED** |
| **`AUD-06`** | Unbounded file, stream, archive decompression ratio, and extracted text memory exhaustion | Enforced byte/stream/ratio/text caps in `contracts.py` (`MAX_MANIFEST_BYTES=256KiB`, `MAX_INPUT_FILE_BYTES=10MiB`, `MAX_PDF_STREAM_BYTES=2MiB`, `MAX_PDF_TOTAL_DECOMPRESSED_BYTES=10MiB`, `MAX_XLSX_TOTAL_DECOMPRESSED_BYTES=20MiB`, `MAX_ARCHIVE_EXPANSION_RATIO=50`, `MAX_EXTRACTED_TEXT_BYTES=10MiB`). | **VERIFIED FIXED** |
| **`AUD-07`** | Untrusted column headers or raw tracebacks leaking PII into JSON outputs or `stderr` | `_safe_diagnostic_header` redacts non-allowlisted headers to `[REDACTED_COLUMN_HEADER]`, `sql_quarantine_payload` maps strictly to the 86 SQL-allowlisted field IDs, and CLI `main()` catches exceptions cleanly with empty `stderr` ([pii_scanner.py](file:///D:/AureoleBI/scripts/ingestion/pii_scanner.py), [gatekeeper_cli.py](file:///D:/AureoleBI/scripts/ingestion/gatekeeper_cli.py)). | **VERIFIED FIXED** |

### 2.2 Pre-Commit Audit & Post-Remediation Audit Findings (`NEW-01`–`NEW-03`) — **`VERIFIED FIXED`**

| ID | Vulnerability & Root Cause | Final Hardened Remediation | Status |
| :--- | :--- | :--- | :--- |
| **`NEW-01`** *(Part A)* | **Sparse `<dimension>` DoS (`ws.cell(r, c)` over `A1:XFD1048576`)** & later **Merged-Cell DoS (`<mergeCell ref="A5:XFD1048576"/>` materializing ~17.18B cells inside `openpyxl.load_workbook`)** | `_validate_xlsx_worksheet_xml` pre-validates `<dimension>`, `<row>`, `<c>`, `<mergeCells>`, and every `<mergeCell>` (`_parse_range_bounds`, `_assert_non_overlapping_ranges`) enforcing `MAX_XLSX_WORKSHEETS=32`, `50,000` rows, `256` cols, `250,000` dim area, `50,000`/`100,000` populated cells, `1,000` merge ranges, `50,000`/`100,000` merge cells, and non-overlap before `openpyxl.load_workbook`; `_scan_xlsx_bytes` iterates `ws._cells` keys only ([pii_scanner.py](file:///D:/AureoleBI/scripts/ingestion/pii_scanner.py#L402-L531)). | **VERIFIED FIXED** |
| **`NEW-01`** *(Part B)* | **Custom Worksheet Relationship Target Bypass (`Target="/xl/evil_sheet.xml"` bypassing `xl/worksheets/*.xml` pre-checks) & Non-Worksheet XML DTDs** | `_validate_xlsx_zip_package` checks `<!DOCTYPE`/`<!ENTITY` across every `.xml`/`.rels` ZIP member (`_assert_no_xml_doctype_or_entity`), safely parses `[Content_Types].xml`, `_rels/.rels`, resolved workbook XML, workbook `.rels`, and optional sheet `.rels` (`_parse_ooxml_content_types`, `_parse_ooxml_relationships`, `_resolve_ooxml_target`), validates every resolved worksheet XML pre-load, and blocks external/traversal/UNC/escaped/orphan/duplicate/wrong-ContentType targets ([pii_scanner.py](file:///D:/AureoleBI/scripts/ingestion/pii_scanner.py#L534-L853)). | **VERIFIED FIXED** |
| **`NEW-02`** | **Duplicate & Ambiguous XLSX ZIP Entries** shadowing earlier PII-bearing members during extraction | `_validate_xlsx_zip_package` enforces exact (`seen_exact`) and case-folded (`seen_casefold`) uniqueness, rejects backslash/dot/double-slash/leading-slash/trailing-slash/percent/colon entry names and POSIX symlink bits, and verifies decompression parity before parsing ([pii_scanner.py](file:///D:/AureoleBI/scripts/ingestion/pii_scanner.py#L676-L734)). | **VERIFIED FIXED** |
| **`NEW-03`** | **Manifest JSON Duplicate Keys, Strict `file_size_bytes` Typing (`bool` coercion), `dataset_id` Whitespace & Untrusted Error Reflection** | `object_pairs_hook=_reject_duplicate_json_keys` rejects duplicates incl. Unicode escapes (`\u0069`) and nested objects; `file_size_bytes` rejects `bool`, `str`, `NaN`/`Infinity`, `<=0`, and `>10MiB`; `sanitize_dataset_id` redacts arbitrary `dataset_id` strings to `[REDACTED_DATASET_ID]` across errors, `ReceiptValidationResult`, `build_receipt_register_row`, `scan_file_for_pii`, and CLI JSON ([receipt_verifier.py](file:///D:/AureoleBI/scripts/ingestion/receipt_verifier.py)). | **VERIFIED FIXED** |

---

## 3. Adversarial Test Results (Directly Executed Read-Only)

### 3.1 XLSX Merged-Cell & Dimension Security (`openpyxl.load_workbook` Spy Verification)
- **Worst-case overlap algorithm benchmark (`_assert_non_overlapping_ranges`):** `1,000` disjoint cells completed in **`0.007799s`**; `256` full-height active columns completed in **`0.002372s`**.
- **Giant merged range `A5:XFD1048576` (`sheet1.xml`):** `FAIL_PII_REJECTED` (`RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS`), **`load_calls=0`**, **`0.0198s`**.
- **Giant merged range inside custom target `/xl/evil_sheet.xml`:** `FAIL_PII_REJECTED` (`RESOURCE_LIMIT_EXCEEDED_XLSX_MERGE_CELLS`), **`load_calls=0`**, **`0.0163s`**.
- **Merge limit boundaries & syntax:** Over row (`A50000:B50001`), over col (`IV1:IW2`), `1,001` ranges, `count="99999"`, dual `<mergeCells>`, `3 x 40,000 = 120,000` aggregate merge cells, overlapping (`D2:F3` + `E3:G4`), duplicate (`D2:E2` x2), inverted (`E3:D2`), lowercase (`d2:e2`), `$D$2:$E$2`, single-cell (`D2`), and whitespace (` D2:E2 `): all rejected pre-load with **`load_calls=0`** in `0.0188s–0.0267s`.
- **Sparse dim, cell-count & sheet-count limits:** `A1:XFD1048576` dimension -> `RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION`; `55,000` populated cells -> `RESOURCE_LIMIT_EXCEEDED_XLSX_CELLS`; `34` sheets -> `RESOURCE_LIMIT_EXCEEDED_XLSX_SHEETS`.
- **Valid small merge baseline (`D2:E2`):** `PASS_ZERO_PII`, `load_calls=2`, `0.0254s`.

### 3.2 OOXML Relationship Resolution & Loader Instrumentation
- **Clean multi-sheet custom targets (`Target="/xl/custom/a.xml"` + relative `Target="custom_b.xml"`):** `PASS_ZERO_PII`, `load_calls=2`, `0.0262s`; `zipfile.ZipFile.open` instrumentation confirmed `openpyxl` accessed literally only `['xl/custom/a.xml', 'xl/custom_b.xml']`.
- **Redirected `_rels/.rels` `officeDocument` (`xl/evil_wb.xml` -> `/xl/evil_sheet.xml`):** Clean passed `PASS_ZERO_PII`; `A1:XFD1048576` dim rejected `FAIL_PII_REJECTED` (`RESOURCE_LIMIT_EXCEEDED_XLSX_DIMENSION`).
- **Blocked OOXML targets (all `FAIL_PII_REJECTED`, `load_calls=0`):** Missing `r:id`, duplicate `r:id`, two sheets referencing same target, orphan worksheet rel, external relationship (`TargetMode="External"`), `../` & `%2e%2e/` traversal, `/outside.xml` outside `xl/`, `//host/share/...` UNC path, `/XL/worksheets/sheet1.xml` case mismatch, relative `xl/evil.xml` OPC mismatch, `chartsheet+xml` override, and `<!DOCTYPE` in `xl/workbook.xml`, `xl/_rels/workbook.xml.rels`, `docProps/core.xml`, and `[Content_Types].xml`.

### 3.3 ZIP Integrity, Manifest Hardening, Paths & Secret Canary Matrix
- **ZIP (`NEW-02`):** Dual `xl/worksheets/sheet1.xml` + `xl\worksheets\sheet1.xml` -> `FAIL_PII_REJECTED` (`DUPLICATE_OR_AMBIGUOUS_ZIP_ENTRY`, `load_calls=0`); Local-Header vs Central-Directory mismatch -> `FAIL_PII_REJECTED` (`UNREADABLE_OR_MALFORMED_FILE`, `load_calls=0`).
- **Manifest (`NEW-03`):** `file_size_bytes=true` (bool) -> `INVALID_FILE_SIZE_TYPE`; invalid UTF-8 (`0xff`), trailing comma malformed JSON, and nested array duplicate key `[{"a":1,"a":2}]` -> `accepted=False`.
- **NTFS Junction (`AUD-04`):** `mklink /J` inside sandbox `base_dir` -> `rc=3` (`Symlink/junction path segment rejected: junc`).
- **8-Field Canary Disclosure Verification (`CANARY_SECRET_XYZ_771` & subprocess `SECRET_SUBPROC_CANARY_991`):**
  - `dataset_id`: Rejected (`accepted=False`, `rc=3`, `dataset_id="[REDACTED_DATASET_ID]"`), **`in_errors=False`, `in_receipt_meta=False`, `in_register_row=False`, `any_in_output=False`**; subprocess `scan-pii` returned `rc=3`, `stderr_len=0`, `leaked=False`.
  - Remaining 7 fields (`batch_id`, `original_filename`, `raw_storage_relpath`, `source_system_tag`, `mc06_release_ref`, `file_format`, `data_classification`): **`in_errors=False` across all 8 fields**; valid contract IDs (`source_system_tag`, `mc06_release_ref`) or rejected manifest header attributes are preserved deliberately in `receipt` / `receipt_register_row` metadata for failure triage without exposing payload bytes (`verified_bytes: None`) or cell PII.

---

## 4. Regression & Baseline Verification Summary

| Suite / Command | Observed Result |
| :--- | :--- |
| `python -B scripts/qa/validate_batch3_remediation.py` | **PASS** — `passed=91, failed=0` (exit `0`) |
| `python -B scripts/qa/validate_pm_consistency.py` | **PASS** — `passed=149, failed=0` (exit `0`, incl. Excel COM `v16.0` `B25:B30`) |
| `python -B -m pytest -p no:cacheprovider scripts/ingestion/tests/ -q` | **PASS** — `62 passed, 4 warnings` (exit `0`) |
| Complete CLI Subprocess Matrix (`python -B -m scripts.ingestion.gatekeeper_cli ...`) | **PASS (`17/17`)** — `rc=0` (`7` clean cases), `rc=2` (`4` negative cases), `rc=3` (`6` scope/`--approved-scr`/containment/`data/raw`/canary cases), **`stderr_len=0` across all `17/17`** |

### Protected Baseline SHA-256 Verification (`10/10` + Slice 2 & Onboarding Files Unchanged)

| Artifact | Verified SHA-256 |
| :--- | :--- |
| [01_Company_Research_and_Evidence_Report.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/01_Company_Research_and_Evidence_Report.md) | `B006F1595AC5147A5ADF1753EFD002749C7DFBA1FBC0927962AD35459A9F7407` |
| [02_Simulated_Stakeholder_Personas.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/02_Simulated_Stakeholder_Personas.md) | `1F14347DDB849D02DC2BF1B54AEB3E3CFA40E9596FCF3523456D0BBB7EC34711` |
| [03_Simulated_Stakeholder_Consultation_Records.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/03_Simulated_Stakeholder_Consultation_Records.md) | `09F55EE9752ED7805E172724DA09A472DE9050614351E0E21771874FB31D37D0` |
| [16_Executive_Requirements_Summary.md](file:///D:/AureoleBI/01_Requirements_and_Stakeholders/16_Executive_Requirements_Summary.md) | `6612FEF7976B46D07343B5188FD041B6C61313CF17EDAFEF78CF4B9533439644` |
| [04_Business_Problem_and_Opportunity_Register.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/04_Business_Problem_and_Opportunity_Register.xlsx) | `88AC864BE1A21E4CAED62390F7A6E1F7F3D7AD317E80164965019B7DA544E843` |
| [05_Comprehensive_Business_Requirements_Catalogue.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/05_Comprehensive_Business_Requirements_Catalogue.xlsx) | `DA2BF298A7FA136A72553FFB584892B0C8F2AF3CC03615F89AEDF268F26F3EFB` |
| [06_Enterprise_Data_Source_Inventory.xlsx](file:///D:/AureoleBI/03_Data_Requirements/06_Enterprise_Data_Source_Inventory.xlsx) | `E2EB1BEF76A45E1495AF0FE53120BE5593502F1A054B13E70CCB986C7C8984BB` |
| [07_Field_Level_Data_Requirements.xlsx](file:///D:/AureoleBI/03_Data_Requirements/07_Field_Level_Data_Requirements.xlsx) | `8F392AC577E91D39AD2E5090979920B29B96704FF0810B3C2462A5730DA9043D` |
| [Database_Schema.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/Database_Schema.sql) | `75F157612E691ED7628110B46ECC6573F39184F077B0804162C634C6F543BF82` |
| [Data_Dictionary.xlsx](file:///D:/AureoleBI/03_Database_Architecture/Data_Dictionary/Data_Dictionary.xlsx) | `C0F4F1350672560A3BFEEF67DC975D11F685EE407336BEAF84F1473275C73B66` |
| [02_Staging_and_RBAC_Extensions.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/02_Staging_and_RBAC_Extensions.sql) *(Slice 2)* | `798FCECCEC5F785A34023CD2A2D462F0B2BDE42275E7A9BDF3893866B5FEDD09` |
| [Batch4_PM_Data_Request_Package.md](file:///D:/AureoleBI/02_Data_Readiness/Batch4_PM_Data_Request_Package.md) | `7D2824DA249C0B73FB1A4535D73F6BF9AC3D26A66E3BB715E5E5A0AFC018ED7F` |
| [Batch4_MC_Confirmation_Register.md](file:///D:/AureoleBI/02_Data_Readiness/Batch4_MC_Confirmation_Register.md) | `139BAC99D3E4121DC04008EE8FBA7ED2FEBED705A087373A12F8650987ECC19B` |

---

## 5. Limitations & Unexecuted Stage 3B / Production Checks

- **Synthetic-Only Validation:** All gatekeeper tests ran exclusively against synthetic fixtures inside `D:\AureoleBI\scripts\ingestion\fixtures` or ephemeral `%TEMP%` test roots. Zero real company data files were processed (`0` received), `MC-01`–`MC-06` remain `PENDING MANAGEMENT RESPONSE`, and **`Stage 3B` remains `BLOCKED`**.
- **SCR Governance Disabled (`SCR_AUTHORIZATION_ENABLED = False`):** `PM11` and `PM12` remain blocked across every API and CLI path until a governed SCR approval register and separate governance decision are implemented.
- **No Shared/Production Database Execution:** Slice 3 makes zero database writes and performs no production deployment (`Gate 8` and Stage 3B database ingestion remain unexecuted/prohibited).
- **OOXML & Receipt Metadata Boundaries:** Leading-`/` package-root relationship targets under `xl/` (`/xl/...`) are supported because compliant XLSX generators (`openpyxl`) emit `Target="/xl/worksheets/sheet1.xml"`, whereas paths outside `xl/`, traversal, external URIs, and OS/UNC targets fail closed. In `receipt_verifier._build_rejected_result`, valid/non-`dataset_id` header metadata (`batch_id`, `original_filename`, `raw_storage_relpath`, etc.) is intentionally retained in the rejected `receipt` object for operator triage (`in_errors=False`, `verified_bytes: None`).
