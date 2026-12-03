# Batch 2 Minor Corrections and Final Revalidation Report

- **Project / Track:** Aureole Group BI & Data Science Initiative — **Track 1 Authoritative APE Pilot Scope Only (`ape_service`)**
- **Correction & Revalidation Date:** `2026-12-03`
- **Repository Baseline Commit:** `1b9e292490c1203f68a3bd60d6650d8e2ebd2d7e` (`main`)
- **Audit Baseline Addressed:** [Batch2_Independent_Audit_Report.md](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/Batch2_Independent_Audit_Report.md) (`PASS WITH MINOR CORRECTIONS` — `0` Critical, `0` Major, `4` Minor `M-01`–`M-04`)
- **Updated Deliverables:**
  1. [04_Business_Problem_and_Opportunity_Register.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/04_Business_Problem_and_Opportunity_Register.xlsx) (`61,468` bytes; `7` worksheets)
  2. [05_Comprehensive_Business_Requirements_Catalogue.xlsx](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/05_Comprehensive_Business_Requirements_Catalogue.xlsx) (`83,738` bytes; `11` worksheets)
  3. [Batch2_Final_Correction_Report.md](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/Batch2_Final_Correction_Report.md)
- **Governance Restrictions Upheld:** Batch 3 **NOT STARTED** | Batch 1 docs **UNTOUCHED** | Authoritative SQL/Data Dictionary **UNTOUCHED** | Track 2 (`AureoleBI_Project_Handover/` / `aureole_synth`) **UNTOUCHED & EXCLUDED** | Management approvals **`0` (`MC-01`–`MC-06` PENDING)** | Stage 3B **`BLOCKED`** | **`0` Git commits or pushes**

---

## 1. Final Readiness Verdict

### **`PASS`**

All four minor audit findings (**`M-01`**, **`M-02`**, **`M-03`**, **`M-04`**) are resolved and verified across both updated Excel workbooks via Excel 16.0 COM (`CalculateFullRebuild()` + reopen persistence test) and independent Python/OOXML regression checks (`0` formula errors across `965` formulas, `0` uncached formula values, `0` collapsed/missing column widths across all `18` worksheets, `0` clipped rows, `18/18` opportunities reconciled with `0` artificial mappings, and `100%` governance & schema compliance). Batch 2 is ready for final user sign-off before Batch 3.

---

## 2. Finding-by-Finding Corrections & Before-vs-After Evidence

### 2.1 `M-01` — Workbook Readability, Column Width Persistence & Wrapped Row Heights

- **Original Audit Finding:** Equal adjacent column widths caused OOXML `<col min="..." max="...">` range grouping across `10` sheets (`missing_openpyxl_col_keys` -> `13.0` fallback in column inspections), while `37.05pt` data rows (`53` rows on `Acceptance_Criteria`, `14` rows on `Requirement_Prioritisation`), `30pt` headers, `15pt` unwrapped summary headings, and tight narrative cells clipped wrapped text.
- **Exact Correction Performed:**
  - Cleared grouped OOXML column definitions across all `18` worksheets (`7` in [04](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/04_Business_Problem_and_Opportunity_Register.xlsx) + `11` in [05](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/05_Comprehensive_Business_Requirements_Catalogue.xlsx)) and assigned explicit content-proportioned widths per individual column (distinct widths on every adjacent pair so OOXML never groups columns).
  - Enforced `wrap_text = True` across all banners, headers, section titles, totals, and body cells; set clean `vertical = 'center'` on headers/banners/totals and `vertical = 'top'` on long body rows; enforced landscape print setup with `fitToPage = True`, `fitToWidth = 1`, `fitToHeight = 0`.
  - Computed conservative wrapped line heights + padding, then opened both workbooks in Excel 16.0 COM to run `AutoFit()` guards (`max(estimated_height, autofit_height + 6pt)`) on unmerged rows, saved, and **reopened in fresh Excel 16.0 COM + Python/OOXML sessions**.
- **Affected Worksheets & Evidence:** All `18` worksheets across `04` and `05`:
  - **Before:** `10` sheets had grouped OOXML `<col>` spans (`H:I`, `K:L`, `M:O`, `G:J`, `O:P`, `A:B`, `E:G`, `C:D`), `05!Acceptance_Criteria` had `width(E)=46` & `rh=37.05pt` (`53` clipped rows), `05!Requirement_Prioritisation` had `width(D)=34` & `rh=37.05pt` (`14` clipped rows), and summary headings lacked `wrap_text=True`.
  - **After (Verified Post-Reopen):** `missing_w = []` (`0` missing keys), `low_w = []` (`0` narrow cols), `collapsed_13 = []` (`0` grouped collapses), `no_wrap = 0`, `clips = 0` across all `18/18` sheets. Examples: `05!Acceptance_Criteria` widths `A=11, B=16, C=22, D=16, E=58, F=34, G=46, H=32, I=44`, row heights `[55.0..100.0]`; `05!Requirement_Prioritisation` widths `A=11..D=40..G=30..J=36, K=28`, row heights `[40.0..56.5]`; `04!Business_Problem_Register` widths `H=38, I=40, O=40, P=42`, row heights `[56.5..115.0]`. All freeze panes, AutoFilters, and `list` DataValidations preserved intact.

### 2.2 `M-02` — Acceptance Criteria Verification Evidence Precision (`05!Acceptance_Criteria`)

- **Original Audit Finding:** Seven requirements (`REQ-SIM-18`, `REQ-NFR-02`, `REQ-KPI-06`, `REQ-KPI-07`, `REQ-FUN-03`, `REQ-NFR-01`, `REQ-NFR-03`) stamped `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` over-claimed full AC testing (when only synthetic PG-16 DDL/view mechanics were verified) or fell back to generic `Stage 3B / 4 Validation Suite & DQ Rules` labels in `Col G`. Sibling rows using the same generic status also blurred synthetic PG-16 checks vs real APE data vs production ops.
- **Exact Correction Performed:**
  - Updated `Col F` (`Verification Method`), `Col G` (`Linked PG-16 Test / Validation Rule`), and `Col I` (`Current Verification Status`) for all `7` M-02 rows (and aligned all `11` sibling `DDL_MECHANISM_TESTED_PG16` rows, `18` total rows updated) against exact test IDs verified directly inside [PostgreSQL_Validation_Test_Suite.sql](file:///D:/AureoleBI/03_Database_Architecture/SQL/PostgreSQL_Validation_Test_Suite.sql), [PostgreSQL_Supplemental_Validation_Tests.sql](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_Supplemental_Validation_Tests.sql), and [PostgreSQL_16_Validation_Report.md](file:///D:/AureoleBI/03_Database_Architecture/Validation/PostgreSQL_16_Validation_Report.md).
  - Explicitly separated the 4 verification layers (`PG-16 synthetic DDL/view mechanics`, `missing direct PG test coverage`, `real APE Stage 3B profiling pending`, `production ETL/BI validation pending`).

| Sheet Row | Req ID | Before (`Col G` / `Col I`) | After (`Col G` / `Col I`) |
|---|---|---|---|
| `R10` (`#5`) | `REQ-SIM-18` | `PM04 Checklist #1-#9 / VR-WAR-01 & VR-WAR-02` / `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` | `PG-T02 (warranty_reference insert), PG-S03c (>120m CHECK); NO direct PG test ID for VR-WAR-02 effective date inversion or PM04 doc extraction (#1-#9)` / `PARTIAL_PG16_SYNTHETIC_DDL_ONLY (PM04 Doc Extraction, Real APE & Prod Pending)` |
| `R14` (`#9`) | `REQ-FUN-03` | `Stage 3B / 4 Validation Suite & DQ Rules` / `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` | `PG-T08 (travel/parts_cost_variance_inr synthetic), PG-T09 (has_overlapping_active_contracts synthetic) & PG-S06; NO direct PG test ID for automated Stage 3B/4 exception query batch` / `PARTIAL_PG16_SYNTHETIC_VIEW_ONLY (Stage 3B/4 Exception Batch, Real APE & Prod Pending)` |
| `R17` (`#12`) | `REQ-NFR-01` | `Stage 3B / 4 Validation Suite & DQ Rules` / `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` | `PG-T01 (15 idx_* indexes verified in pg_indexes DDL); NO direct PG test ID for EXPLAIN ANALYZE query plans or high-volume production join scans` / `PARTIAL_PG16_DDL_CATALOG_ONLY (Query Plans, Real APE Volume & Prod Ops Pending)` |
| `R18` (`#13`) | `REQ-NFR-02` | `Stage 3B / 4 Validation Suite & DQ Rules` / `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` | `PG-T08 & PG-S06 (NUMERIC currency math synthetic); DDL manual check = 0 FLOAT/DOUBLE; NO direct PG test ID for staging +05:30 IST conversion or data/raw immutability` / `PARTIAL_PG16_SYNTHETIC_DDL_ONLY (Staging IST, Real APE & Prod Storage Pending)` |
| `R19` (`#14`) | `REQ-NFR-03` | `Stage 3B / 4 Validation Suite & DQ Rules` / `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` | `IDEM_EXIT=0 (PG-16 Validation Sec 3 DDL re-run) & PG-S01 (37 seeds preserved synthetic); NO direct PG test ID for Stage 3B pre-load snapshot/restore drill` / `PARTIAL_PG16_SYNTHETIC_DDL_ONLY (Pre-Load Snapshot Drill, Real APE & Prod Pending)` |
| `R47` (`#42`) | `REQ-KPI-06` | `Stage 3B / 4 Validation Suite & DQ Rules` / `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` | `PG-T08 & PG-S06 (v_ticket_cost_summary synthetic SQL: HDR=6500, CHD=6600, 0-cost=2050); NO direct PG test ID for Power BI semantic model or Stage 5 card totals` / `PARTIAL_PG16_SYNTHETIC_VIEW_ONLY (Real APE Data & Prod BI Reconciliation Pending)` |
| `R48` (`#43`) | `REQ-KPI-07` | `Stage 3B / 4 Validation Suite & DQ Rules` / `DDL_MECHANISM_TESTED_PG16 (Pending Real Data)` | `PG-T09, PG-T10 & PG-S06 (v_equipment_amc_status 1:1 grain & date boundaries synthetic); NO direct PG test ID for AMC fee-vs-cost GST margin or Stage 5 BI cards` / `PARTIAL_PG16_SYNTHETIC_VIEW_ONLY (Real APE Data, MC-02/03 GST & Prod BI Pending)` |

- **Sibling `Acceptance_Criteria` Refinement:** Updated the remaining `11` `DDL_MECHANISM_TESTED_PG16` rows (`R06`, `R08`, `R09`, `R16`, `R30`, `R31`, `R33`, `R36`, `R37`, `R51`, `R53`) to `PG16_SYNTHETIC_*` / `PARTIAL_PG16_SYNTHETIC_*` (`0` ambiguous `DDL_MECHANISM_TESTED_PG16` strings remaining). Across all `52` rows: `25` `PENDING STAGE 3B PROFILING / DESIGN`, `9` `PENDING MANAGEMENT / GOVERNANCE SIGNOFF`, `15` `PARTIAL_PG16_*`, and `3` `PG16_SYNTHETIC_DDL/VIEW_TESTED`.

### 2.3 `M-03` — Summary Table Layout (`05!Requirements_Summary` & `04!Impact_and_Priority`)

- **Original Audit Finding:** Unrelated dimensional breakdowns sat side by side on identical rows (`05!Requirements_Summary` rows `15–21` and `23–31`; `04!Impact_and_Priority` rows `21–28`).
- **Exact Correction Performed & Before/After Map:**
  - **`04!Impact_and_Priority` (Trimmed cleanly to `54 x 4`, cols `A:D`):**
    - *Before:* Section 3 (`R21–R28`) placed BP Priority Tiers (`A22:B28`, ending at `R28`) next to Opportunity Pilot Scope Tiers (`C22:D27`, ending at `R27` with a guardrail text line in `C28:D28`), plus empty styled cols `E:G`.
    - *After:* Split vertically into **Section 3** (`R21–R28`: *Business Problem Priority Tier Breakdown*, `A:D`, `TOTAL=14`, `100.0%`), blank separator `R29`, **Section 4** (`R30–R36`: *Opportunity Pilot #1 Scope Tier Breakdown*, `A:D`, `TOTAL=18`, `100.0%`), **Section 5** (`R38–R46`: *Distribution by Pilot Business Domain*), and **Section 6** (`R48–R54`: *Opportunity-to-Problem Mapping Reconciliation `18/18`*). Deleted unused columns `E+`.
  - **`05!Requirements_Summary` (Cleanly stacked `55 x 7`, cols `A:G`):**
    - *Before:* `R15–R21` combined Priority Tiers (`A:C`) side by side with Schema Coverage (`D:G`); `R23–R31` combined Business Domains (`A:C`) with global Multi-Persona mentions (`D:E`, `SIM-P01`–`06`) and placed `TOTAL OPEN QUESTIONS` in `D31:E31`.
    - *After:* Separated into `6` vertically stacked single-purpose tables separated by blank `12pt` spacer rows (`R14, R22, R30, R40, R50`): **Sec 1** (`R5–R13`, `A:G`: Type Worksheet & Provenance = `52`), **Sec 2** (`R15–R21`, `A:D`: Priority Tier = `52`), **Sec 3** (`R23–R29`, `A:D`: Schema Coverage Status = `52`), **Sec 4** (`R31–R39`, `A:E`: Pilot Business Domain + Approved + Pending = `52`), **Sec 5** (`R41–R49`, `A:D`: Hypothetical Persona Mentions `74` non-exclusive across `52` reqs), and **Sec 6** (`R51–R54`, `A:D`: Register Integrity `52` AC / `22` OQ / `0` Approved).

### 2.4 `M-04` — Opportunity Mapping Completeness (`04!Problem_Opportunity_Mapping` & `04!Impact_and_Priority`)

- **Original Audit Finding:** Six opportunities (`OPP-04`, `OPP-07`, `OPP-08`, `OPP-10`, `OPP-11`, `OPP-14`) had no rows in `Problem_Opportunity_Mapping!A6:K27`.
- **Evaluation & Justification Across All 6 Opportunities:**
  1. **`OPP-04` (`Spare Parts Demand Forecasting — Stage 6 Conditional ML`):** **Genuine defensible relationship found -> Added `MAP-23` at `Problem_Opportunity_Mapping!R28` (`BP-09` -> `OPP-04`)**. Grounded directly in `Opportunity_Register!M12` (`REQ-SIM-10, REQ-SIM-16`): resolving flattened/text-locked service parts entries (`BP-09`) into normalised `spare_parts_usage` (`PM12` Tier 2) builds the validated `>=12`-month parts usage history prerequisite for Stage 6 forecasting (deferred behind Pilot #1). Expanded AutoFilter to `A5:K28`.
  2. **`OPP-07`, `OPP-08`, `OPP-10`, `OPP-11`, `OPP-14` (`5` Out-of-Pilot / Phase 2 Expansions):** **No defensible operational APE business problem exists in `BP-01`–`BP-14` (`0` artificial `MAP-*` rows created)**. Explicitly documented all `5` in a dedicated non-filtered Section 2 (`Problem_Opportunity_Mapping!A30:K36`, header `R31`, rows `R32`–`R36`) with live formulas linking Title, Entity, Priority, and Scope from `Opportunity_Register` plus explicit non-mapping rationale (`OPP-07` commercial sales margin `F01`/`F13` + APT; `OPP-08` export/FX trade `E01`–`E12`; `OPP-10` secondary `MAH` veterinary forecasting isolated under `CP-04`; `OPP-11` stores/procurement Roles `4–10` `I05`–`I14`; `OPP-14` Finance AR ledgers `F05`/`F07` deferred behind Pilot #1 despite `3.3/5` Priority 5 tie).
- **Mapping & 18-Opportunity Reconciliation (Verified via Formulas in `04!Impact_and_Priority`):**
  - Total `MAP` Rows (`B9` / `B50`): **`23`** (`MAP-01`–`MAP-22` preserved + `MAP-23`)
  - Distinct Mapped Opportunities (`B51`, `SUMPRODUCT`): **`13`** (`OPP-01, 02, 03, 04, 05, 06, 09, 12, 13, 15, 16, 17, 18`)
  - Explicitly Documented Unmapped Opportunities (`B52`): **`5`** (`OPP-07, OPP-08, OPP-10, OPP-11, OPP-14`)
  - Registered Opportunities Total (`B53`): **`18`** (`= 13 + 5`)
  - Unaccounted Variance (`B54`): **`0` (`18 / 18 RECONCILED`)**

---

## 3. Regression Validation Results

Verified after final Excel 16.0 COM save & reopen on `2026-12-03`:

| Verification Check | Observed Result | Status |
|---|---|---|
| Excel 16.0 COM `CalculateFullRebuild()` + Reopen | `04`: `183` formulas, `0` errors; `05`: `782` formulas, `0` errors (`965` total) | **PASS** |
| Cached Formula Values (`openpyxl data_only=True`) | `0` uncached formula cells (`0` `None` across `965` formulas) | **PASS** |
| OOXML Layout Persistence (`18/18` Worksheets) | `0` missing column keys, `0` `<=13.5` collapsed cols, `0` unwrapped long cells, `0` clipped rows, `0` hidden rows/cols | **PASS** |
| Workbook Controls | All freeze panes, AutoFilters (`04!MAP A5:K28`), `list` DataValidations, & landscape fit-to-1-page-wide preserved | **PASS** |
| Register IDs & Traceability (`04`) | `14/14` unique `BP-01`–`14`; `18/18` unique `OPP-01`–`18`; `22/22` original `MAP-01`–`22` + `MAP-23`; `18/18` reconciled (`variance = 0`) | **PASS** |
| Catalogue IDs & Traceability (`05`) | `52/52` unique reqs (`E3=20`, `E4=32`, `E1/E2=0`); `24/24` original `REQ-SIM-01`–`24` intact; `52/52` Priority & AC parity | **PASS** |
| `PG-*` Citation & Schema Reference Parity | `0` invalid `PG-*` IDs (`PostgreSQL_Validation_Test_Suite.sql` / `PostgreSQL_Supplemental_Validation_Tests.sql`); `0` invalid `table.column` refs | **PASS** |
| Governance & Track Separation | `MC-01`–`MC-06 = PENDING MANAGEMENT RESPONSE`; `0` Approved; `MTBF` (`REQ-KPI-03`) pending all 4 `MC-04` criteria (`NO FORMULA`); Stage 3B `BLOCKED`; `12` Track 2 mentions all inside exclusion rules (`0` leaks) | **PASS** |
| Repository Integrity (`git diff --stat` / `status`) | `0` modified tracked files; untracked folders only (`01_Requirements_and_Stakeholders/`, `02_Business_Problems_and_Requirements/`) | **PASS** |

---

## 4. Remaining Non-Technical Limitations (Unchanged from Audit)

1. **`MC-01`–`MC-06` Pending & Zero Real Company Data:** All management confirmations (`MC-01`–`MC-06`), anonymised `PM01`/`PM05`/`PM06` extracts, and `PM04` documentary warranty policies remain unreceived (**Stage 3B remains `BLOCKED`**).
2. **`MTBF` Definition Pending (`MC-04`):** Remains unconfirmed across all 4 mandatory criteria (`qualifying failure`, `operating window`, `repeat/repaired reset rule`, `operating hours vs calendar days`).
3. **Production RBAC & Staging DDL Deferred Pending Stage 3B:** Least-privilege DB roles (`REM-TECH-01`), `staging.dq_quarantine` / `staging.ingestion_batch_log` DDL, and Stage 4–5 BI query plans await Stage 3B execution.
4. **Historical Provenance (`O-01`–`O-04` Observations Retained):** Non-blocking cross-category concept notes (`O-01`), `REQ-SIM-08` Domain 6 alignment (`O-02`), upstream `PM01`/`PM06` spec `VARCHAR` width typos not propagated to Batch 2 (`O-03`), and `KPI_Requirements` displaying `0` direct `REQ-SIM-*` counts (`O-04`) remain unchanged as informational observations.

---

## 5. Gate Decision

Batch 2 (`04_Business_Problem_and_Opportunity_Register.xlsx`, `05_Comprehensive_Business_Requirements_Catalogue.xlsx`, [Batch2_QA_Report.md](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/Batch2_QA_Report.md), [Batch2_Independent_Audit_Report.md](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/Batch2_Independent_Audit_Report.md), and [Batch2_Final_Correction_Report.md](file:///D:/AureoleBI/02_Business_Problems_and_Requirements/Batch2_Final_Correction_Report.md)) achieves a final revalidation verdict of **`PASS`** and is ready for user review and approval prior to Batch 3.
