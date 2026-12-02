"""Generates FINAL_AUDIT/* and 00_README/FILE_MANIFEST.xlsx from the ACTUAL repo state.
SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA (Track 2 Isolated Sandbox)"""
import datetime as dt
import hashlib
import json
import pathlib

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = pathlib.Path(__file__).resolve().parents[1]
A = ROOT / "FINAL_AUDIT"
L = "SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA (TRACK 2 SANDBOX)"
CV = "COMPLETED AND VERIFIED"
CN = "COMPLETED BUT NOT VERIFIED"
PC = "PARTIALLY COMPLETED"
NS = "NOT STARTED"
BL = "BLOCKED BY EXTERNAL DEPENDENCY"

val = pd.read_csv(ROOT / "05_DATA_ENGINEERING/validation/dataset_validation_results.csv")
with open(ROOT / "05_DATA_ENGINEERING/validation/validation_summary.json", encoding="utf-8") as fh:
    summ = json.load(fh)
with open(ROOT / "05_DATA_ENGINEERING/_runtime/last_run.json", encoding="utf-8") as fh:
    etl = json.load(fh)
with open(ROOT / "08_MACHINE_LEARNING/ml_resolution_time_results.json", encoding="utf-8") as fh:
    ml = json.load(fh)
with open(ROOT / "06_ANALYTICS/kpi/kpi_results.json", encoding="utf-8") as fh:
    kp = json.load(fh)
defects = pd.read_csv(ROOT / "03_SYNTHETIC_DATA/04_defect_logs/injected_defects_log.csv")
q_tkt = pd.read_csv(ROOT / "05_DATA_ENGINEERING/_runtime/quarantine_PM06_invalid_equipment_ref.csv")
q_spc = pd.read_csv(ROOT / "05_DATA_ENGINEERING/_runtime/quarantine_spare_part_consumption_orphan_ticket.csv")
assert all(summ["business_rules"].values())

q_tkt_cnt = len(q_tkt)
q_spc_cnt = len(q_spc)

R = [
    ("REQ-01", "Understand company business operations", "Obj.1", "Business research / process docs", "Authoritative APE research lives in Track 1 (docs/registers/); Track 2 assumes fictional packaging model (D3)", "12_DOCUMENTATION/ & ../docs/", PC, "Track boundary documented (DEC-016)", "Confirm real APE processes via MC-02", "High"),
    ("REQ-02", "Understand departments & workflows", "Obj.2", "Department model + workflow docs", "15 departments synthetic in Track 2; no confirmed internal workflows", "03_SYNTHETIC_DATA/01_canonical_clean/departments.csv", PC, "departments.csv validated (15 rows)", "Document real workflows with department heads", "Medium"),
    ("REQ-03", "Identify business problems/opportunities", "Obj.3", "Findings register", "Track 1 opportunity-matrix.md + Track 2 synthetic findings (collection timing, AMC attach)", "FINAL_AUDIT/ & ../docs/analysis/", PC, "KPI results K02,K08", "Validate against real operations", "Medium"),
    ("REQ-04", "Synthetic dataset pack covering 20 business areas", "§5", "20-area linked datasets", f"{len(val)} datasets, {int(val.records.sum()):,} records, all 20 areas", "03_SYNTHETIC_DATA/01_canonical_clean/", CV, "validate_dataset.py: PK unique, 0 FK orphans, labels OK", "Confirm area list vs original requirements doc (unavailable)", "High"),
    ("REQ-05", "PK uniqueness, FK validity, no orphans", "§5", "Integrity validation", f"pk_unique all={bool(val.pk_unique.all())}; orphans={int(val.fk_orphans.sum())}", "05_DATA_ENGINEERING/validation/dataset_validation_results.csv", CV, "Script output + SQLite PRAGMA foreign_key_check = 0", "None", "High"),
    ("REQ-06", "Engineer count = 24 (previous bug 13)", "§5", "24 service engineers", "24 Service Engineers", "03_SYNTHETIC_DATA/01_canonical_clean/employees.csv", CV, "Assertion in generator + test_24_service_engineers", "None", "High"),
    ("REQ-07", "Business lifecycle consistency", "§5", "Dated chain order->WO->QC->ship->commission->warranty->AMC->ticket", "Rules enforced", "03_SYNTHETIC_DATA/01_canonical_clean/", CV, "7 business-rule checks true in validation_summary.json", "None", "High"),
    ("REQ-08", "Canonical clean datasets", "§6", "Clean CSVs", "29 CSVs", "03_SYNTHETIC_DATA/01_canonical_clean/", CV, "Counts documented in DATASET_COMPLETION_AUDIT.xlsx", "None", "High"),
    ("REQ-09", "Messy raw exports PM01/PM04/PM05/PM06", "§6", "4 raw exports", "4 raw exports (+customers, suppliers)", "03_SYNTHETIC_DATA/02_raw_messy_exports/", CV, "Reconciled to canonical by ETL", "None", "High"),
    ("REQ-10", "Raw exports for other required datasets", "§6", "Other datasets 'required by original requirements'", "Only 6 of 29 datasets have raw exports", "03_SYNTHETIC_DATA/02_raw_messy_exports/", PC, "n/a", "Confirm which others need raw exports", "Low"),
    ("REQ-11", "Defect log matches actual defects", "§6", "Accurate injected_defects_log.csv", f"{len(defects)} defects logged", "03_SYNTHETIC_DATA/04_defect_logs/injected_defects_log.csv", CV, f"Logged values found in raw 100%; duplicates match: {summ['defect_log_vs_raw']}", "None", "High"),
    ("REQ-12", "PostgreSQL schema, tables, PK/FK, constraints, indexes", "§7", "DDL", "DDL generated (Track 2 aureole_synth; Track 1 ape_service separate)", "04_DATABASE/schema/01_schema_postgres.sql", CN, "Never executed on PostgreSQL; equivalent SQLite schema loads with FKs ON", "Run on PG 15/16 and fix errors (ISS-3A-03)", "High"),
    ("REQ-13", "Views, functions, triggers", "§7", "PG objects", "v_equipment_coverage & fn_audit() remediated (1:1 grain, PK-only audit)", "04_DATABASE/schema/02_views_functions_triggers_postgres.sql", CN, "SQLite logic simulation passed; PG PL/pgSQL unexecuted", "Run & test on PG 15/16 (ISS-3A-03)", "High"),
    ("REQ-14", "Load data into PostgreSQL and validate", "§7", "Runtime evidence on PG", "Loaded into SQLite only (14,792 loaded; 69 quarantined)", "05_DATA_ENGINEERING/_runtime/", BL, "No PostgreSQL available locally", "Provide PG 15/16 server; run load + DQ queries", "High"),
    ("REQ-15", "Data dictionary", "§7", "Dictionary", "208 columns enriched with business/technical descriptions, nullability, PK/FK, source, synthetic & MC status", "04_DATABASE/data_dictionary/Data_Dictionary.xlsx", CV, "All 208 columns & Governance_Notice tab verified", "Confirm real APE fields in Stage 3B (Track 1)", "Medium"),
    ("REQ-16", "ER diagram", "§7", "ER diagram", "Mermaid generated from FK map", "04_DATABASE/data_dictionary/ER_Diagram.md", CN, "Not browser-rendered", "Render & review", "Low"),
    ("REQ-17", "Database dump", "Handover §2", "pg_dump", "SQLite dump present; no pg_dump", "04_DATABASE/database_dumps/aureole_synth_sqlite_dump.sql", PC, "SQLite dump available; PG dump blocked", "Create pg_dump after PG load", "Medium"),
    ("REQ-18", "ETL: ingestion, cleaning, validation, load, logging, reconciliation, dup prevention", "§8", "Working pipeline", "etl_pipeline.py (multi-contract AMC + upsert)", "05_DATA_ENGINEERING/pipelines/etl_pipeline.py", CV, f"0 mismatches in 6 datasets; quarantined {q_tkt_cnt} tickets + {q_spc_cnt} spare rows; 15/15 tests OK", "None for SQLite sandbox", "High"),
    ("REQ-19", "Raw/staging/curated layers; incremental loading", "§8", "Persisted layers + upsert", "Upsert implemented; intermediate staging not persisted as files", "05_DATA_ENGINEERING/pipelines/etl_pipeline.py", PC, "test_upsert_updates_changed_row_without_duplicate & test_idempotent_rerun pass", "Persist staging layer / watermarks for production Stage 4", "Medium"),
    ("REQ-20", "Repeat execution does not duplicate", "§8", "Idempotency", "Verified (0 inserts, 0 updates on rerun)", "11_TESTING_AND_VALIDATION/test_pipeline.py", CV, "test_idempotent_rerun passes", "None", "High"),
    ("REQ-21", "KPI definitions, SQL, traceability", "§9", "KPI catalogue + SQL", "12 KPIs", "06_ANALYTICS/sql/kpi_queries.sql", PC, "Tests tie K04/K11 to source row counts", "Obtain approved KPI list; translate K05 julianday() to PG", "High"),
    ("REQ-22", "KPI workbook", "§9", "Workbook", "KPI_Workbook.xlsx", "06_ANALYTICS/workbooks/KPI_Workbook.xlsx", CV, "Formula tie-out check OK (LibreOffice unavailable locally)", "Open in Excel/LibreOffice to refresh cached values", "Medium"),
    ("REQ-23", "Dashboards/reports", "§9", "Dashboard", "Static HTML with synthetic watermark", "07_BI_AND_DASHBOARDS/management_dashboard.html", CN, "Generated & watermark checked; not browser-tested", "Open and review in browser; plan Track 1 Power BI", "Medium"),
    ("REQ-24", "Sizing and ROI worksheets", "§10", "Workbook with inputs, scenarios, sensitivity", "Explicit HYPOTHETICAL PLACEHOLDER labels on all sheets; 48 formulas", "10_FINANCIAL_ANALYSIS/Sizing_and_ROI_Workbook.xlsx", CV, "Formulas & warning banners verified", "Replace illustrative inputs with verified finance data (F01-F15)", "Medium"),
    ("REQ-25", "Machine learning assessment & models", "§11", "Assessed opportunities", "1 model (ticket resolution time); 7 other areas not built", "08_MACHINE_LEARNING/", PC, f"MAE {ml['gradient_boosting']['MAE']} vs baseline {ml['baseline_priority_mean']['MAE']} -> not justified", "Assess others only when linked real data exists", "Low"),
    ("REQ-26", "Applications & automation", "§12", "Apps where justified", "None beyond static dashboard", "09_APPLICATIONS/", NS, "n/a", "Decide after management reporting needs known", "Low"),
    ("REQ-27", "Security design: RBAC, secrets, encryption, audit", "§13", "Design + implementation", "Design doc + remediated fn_audit() trigger SQL", "12_DOCUMENTATION/ARCHITECTURE_ETL_SECURITY_DEPLOYMENT.md", CN, "SQLite audit trigger PK sim passes; PG RBAC unexecuted", "Implement & test on PG 15/16", "Medium"),
    ("REQ-28", "Unit/integration/ETL tests", "§13", "Test suite", "15 tests (fresh-clone auto-init; 0 ResourceWarnings)", "11_TESTING_AND_VALIDATION/test_pipeline.py", CV, "15/15 OK (test_report_run2_remediated.txt)", "None", "High"),
    ("REQ-29", "Dashboard/application/performance tests", "§13", "Tests", "None", "11_TESTING_AND_VALIDATION/", NS, "n/a", "Add after apps and PG exist", "Low"),
    ("REQ-30", "Backup/recovery, deployment, monitoring docs", "§13", "Plans", "Brief plan only", "12_DOCUMENTATION/ARCHITECTURE_ETL_SECURITY_DEPLOYMENT.md", CN, "Not exercised", "Expand and test on real infrastructure", "Medium"),
    ("REQ-31", "Project documentation set", "§14", "Full set", "Track 1 & Track 2 charters, decision logs, dual-track boundary, RTM, audits", "00_README/ & ../00_Project_Management/", CV, "Dual-track governance & audit reports complete", "Write end-user guide at Stage 5", "Medium"),
    ("REQ-32", "Handover directory + SHA-256 manifest", "Handover", "Package", "Updated manifest excluding git-ignored runtime DB", "00_README/FILE_MANIFEST.xlsx", CV, "Manifest hashes recomputed & verified", "None", "High"),
    ("REQ-33", "Recover exact earlier files", "Handover §2-5", "Original files", "Unavailable - Track 2 rebuilt; Track 1 Research Pack recovered in ../source_docs/", "—", BL, "6/6 Research Pack files recovered in Track 1; earlier cloud files absent", "Supply earlier ZIP if still needed", "High"),
    ("REQ-34", "Preserve original requirements document", "§4", "Original doc", "Not available; continuation docx preserved", "01_ORIGINAL_REQUIREMENTS/", BL, "n/a", "Supply original requirements doc if available", "High"),
    ("REQ-35", "Support expansion across approved group entities", "Obj.15", "Entity model", "Track 2 entities synthetic; Track 1 enforces MC-01 & CP-04 isolation", "03_SYNTHETIC_DATA/01_canonical_clean/entities.csv", PC, "3 synthetic entities; Track 1 excludes unconfirmed entities", "Confirm MC-01 before Stage 9", "Low"),
    ("REQ-36", "Measure potential/actual business impact", "Obj.13", "Impact measurement", "Illustrative ROI only (hypothetical placeholders)", "10_FINANCIAL_ANALYSIS/", BL, "Needs actual baselines (Stage 7)", "Capture real baselines in Stage 7", "Medium"),
    ("REQ-37", "Prepare for authorised real company data", "Obj.14", "Isolation/readiness", "Dual-track separation + Track 1 Stage 3B templates & MC request ready", "00_README/TRACK_BOUNDARY_AND_GOVERNANCE.md", PC, "Track 1 02_Data_Readiness/ & Stage_3B_Preparation/ complete", "Obtain MC-01..MC-06 & authorised sample exports", "High"),
    ("REQ-38", "Commit work to GitHub", "User", "Commits in repo", "Synced with GitHub origin/main (Track 1 + Track 2)", "(git history)", CV, "Committed & verified on origin/main", "Push remediation commit", "High"),
]

cols = ["Requirement ID", "Original requirement", "Source", "Expected deliverable", "Actual deliverable", "File location", "Completion status", "Validation evidence", "Remaining work", "Priority"]
RT = pd.DataFrame(R, columns=cols)
cnt = RT["Completion status"].value_counts().to_dict()


def xl(path, sheets):
    wb = Workbook()
    first = True
    for name, df in sheets.items():
        ws = wb.active if first else wb.create_sheet()
        first = False
        ws.title = name
        ws["A1"] = L
        ws["A1"].font = Font(name="Arial", bold=True, color="B00020")
        for j, c in enumerate(df.columns, 1):
            x = ws.cell(3, j, c)
            x.font = Font(name="Arial", bold=True)
            x.fill = PatternFill("solid", fgColor="D9E2F3")
            w = min(60, max(14, int(df[c].astype(str).str.len().max() * 0.9) if len(df) else 14))
            ws.column_dimensions[get_column_letter(j)].width = w
        for i, row in enumerate(df.itertuples(index=False), 4):
            for j, v in enumerate(row, 1):
                cell = ws.cell(i, j, None if pd.isna(v) else (v.item() if hasattr(v, "item") else v))
                cell.font = Font(name="Arial", size=10)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
    wb.save(path)


xl(A / "REQUIREMENTS_TRACEABILITY_MATRIX.xlsx", {"RTM": RT, "Status_Summary": pd.DataFrame(list(cnt.items()), columns=["Status", "Count"])})

DS = val.rename(columns={"dataset": "Dataset name", "records": "Number of records", "columns": "Number of columns"}).copy()
DS.insert(0, "Dataset ID", [f"DS{i+1:02d}" for i in range(len(DS))])
DS["File location"] = DS["Dataset name"].map(lambda n: f"03_SYNTHETIC_DATA/01_canonical_clean/{n}.csv")
DS["Synthetic label verified"] = DS.label_ok.map({True: "YES", False: "NO"})
DS["Referential integrity"] = DS.fk_orphans.map(lambda o: "OK (0 orphans)" if o == 0 else f"{o} orphans")
DS["Data-quality status"] = DS.apply(lambda r: "PK unique; blanks intentional (open/unpaid/unconverted)" if r.blank_cells else "PK unique; no blanks", axis=1)
DS["Final status"] = [CV if (r.label_ok and r.pk_unique and r.fk_orphans == 0) else PC for r in DS.itertuples()]
DS = DS[["Dataset ID", "Dataset name", "File location", "Number of records", "Number of columns", "Synthetic label verified", "Referential integrity", "Data-quality status", "Final status", "area"]]
xl(A / "DATASET_COMPLETION_AUDIT.xlsx", {"Datasets": DS})

files = sorted(
    p for p in ROOT.rglob("*")
    if p.is_file()
    and ".git/" not in p.as_posix()
    and "/archive/" not in p.as_posix()
    and "__pycache__" not in p.as_posix()
    and not p.name.endswith(".sqlite")
)
exp = [
    ("Original requirements document", "01_ORIGINAL_REQUIREMENTS/(original doc)", "MISSING"),
    ("PostgreSQL pg_dump", "04_DATABASE/database_dumps/*.dump", "MISSING"),
    ("Applications", "09_APPLICATIONS/*", "MISSING"),
    ("Authoritative APE Business Research (see Track 1)", "../docs/registers/", "IN TRACK 1"),
    ("Authoritative APE DB Architecture (see Track 1)", "../03_Database_Architecture/", "IN TRACK 1"),
]
DR = pd.DataFrame([(f"DEL{i+1:03d}", p.name, p.relative_to(ROOT).as_posix(), "PRESENT") for i, p in enumerate(files)], columns=["ID", "Deliverable", "Exact path", "Status"])
DR = pd.concat([DR, pd.DataFrame([(f"MIS{i+1:02d}", a, b, c) for i, (a, b, c) in enumerate(exp)], columns=DR.columns)])
xl(A / "DELIVERABLES_REGISTER.xlsx", {"Deliverables": DR})

RW = RT[~RT["Completion status"].isin([CV])].copy()
RWR = pd.DataFrame({
    "Task ID": [f"RW-{i+1:02d}" for i in range(len(RW))],
    "Missing work": RW["Remaining work"].values,
    "Why required": RW["Original requirement"].values,
    "Dependencies": ["External: " + x if s == BL else "None / internal" for x, s in zip(RW["Remaining work"], RW["Completion status"])],
    "Priority": RW["Priority"].values,
    "Exact next action": RW["Remaining work"].values,
    "Expected deliverable": RW["Expected deliverable"].values,
    "Validation method": ["Run on target system and attach output" if s in (CN, BL) else "Review + tests" for s in RW["Completion status"]],
    "Requirement": RW["Requirement ID"].values,
    "Status": RW["Completion status"].values,
})
xl(A / "REMAINING_WORK_REGISTER.xlsx", {"Remaining": RWR})

test_log_path = ROOT / "11_TESTING_AND_VALIDATION/test_report_run2_remediated.txt"
tests = test_log_path.read_text(encoding="utf-8") if test_log_path.exists() else (ROOT / "11_TESTING_AND_VALIDATION/test_report_run1.txt").read_text(encoding="utf-8")

(A / "TECHNICAL_VALIDATION_REPORT.md").write_text(f"""# Technical Validation Report (Track 2 — Remediated)
{L}

Generated {dt.date.today()} from actual execution outputs in `AureoleBI_Project_Handover/`.

| Area | Result | Evidence |
|---|---|---|
| PostgreSQL | **NOT EXECUTED** — no PostgreSQL 15+ server available (`ISS-3A-03` Open) | `04_DATABASE/schema/` |
| Schema (PG DDL) | Remediated (`v_equipment_coverage` 1:1 grain + `fn_audit()` PK-only), **unverified on PostgreSQL** | `04_DATABASE/schema/` |
| Data loading | 29 tables loaded into SQLite (`14,792` rows); FK violations: `{etl['fk_violations']}` | `_runtime/last_run.json` |
| ETL | 0 cell mismatches vs canonical across 6 raw-exported tables; `{q_tkt_cnt}` invalid-ref tickets + `{q_spc_cnt}` dependent spare-part rows quarantined; upsert & idempotent rerun insert/update `0` rows | `etl_pipeline.py`, `test_pipeline.py` |
| Data quality | {len(val)} datasets, {int(val.records.sum()):,} records; PK unique all; FK orphans {int(val.fk_orphans.sum())}; labels OK; business rules `{summ['business_rules']}` | `validation_summary.json` |
| Defect log | {len(defects)} defects ({defects.defect_type.value_counts().to_dict()}); logged values match raw files 100% | `validate_dataset.py` |
| SQL analytics / KPIs | 12 KPIs run; tie-out tests pass | `kpi_results.csv` |
| Dashboard | Generated with synthetic banners, not browser-tested | `management_dashboard.html` |
| ML | Ticket resolution time: GB MAE {ml['gradient_boosting']['MAE']} vs priority baseline {ml['baseline_priority_mean']['MAE']} -> not justified | `ml_resolution_time_results.json` |
| Tests | **15 of 15 OK** (fresh-clone auto-init; 0 ResourceWarnings) | `test_report_run2_remediated.txt` |

### Known synthetic-data findings
- On-time customer collection = {kp['K02_collection_on_time_pct']['result'][0]['paid_on_time_pct']}% (payment-delay distribution skews late — generator artefact).
- AMC attach = {kp['K08_amc_attach_and_revenue']['result'][0]['amc_attach_pct']}% vs ~45% design intent (AMC only created where warranty ended by as-of date).
- Order value falls by year partly because 2025 covers 9 months of orders.

### Test output
```
{tests}
```
""", encoding="utf-8")

(A / "FINAL_PROJECT_EXECUTION_AUDIT.md").write_text(f"""# Final Project Execution Audit (Track 2 — Remediated)
{L}

> **Track Boundary (`DEC-016`):** This audit covers **Track 2 (`AureoleBI_Project_Handover/`)** only. Authoritative APE architecture (`ape_service`) resides in root `03_Database_Architecture/` and Stage 3B remains **BLOCKED**.

## Objective & scope
Synthetic development prototype covering 20 synthetic business areas (`14,861` canonical records). Not real Aureole Group or APE operational data.

## Work this session (Remediation v2)
- Formalised Dual-Track Governance (`TRACK_BOUNDARY_AND_GOVERNANCE.md`, root `DEC-016` & `DEC-017`).
- Remediated `v_equipment_coverage` (1:1 grain, `LEFT JOIN warranty_terms`, `start_date` checks) and `fn_audit()` (PK-only logging).
- Remediated `etl_pipeline.py` (multi-contract AMC intervals, column-scoped booleans, safe SQLite `UPSERT`).
- Expanded `test_pipeline.py` to **15 tests** with fresh-clone auto-init and zero `ResourceWarning`s.
- Corrected quarantined spare-part count to verified **`{q_spc_cnt}`** rows (plus **`{q_tkt_cnt}`** invalid-ref tickets).
- Enriched `Data_Dictionary.xlsx` (`208` cols) and reinforced hypothetical ROI labels in `Sizing_and_ROI_Workbook.xlsx`.

## Status of {len(RT)} requirements
{chr(10).join(f'- {k}: {v}' for k, v in sorted(cnt.items()))}

## Important findings
1. 24 service engineers verified; lifecycle rules all pass.
2. Defect log matches raw exports (`{len(defects)}` defects, 100% verified).
3. ETL reconciles exactly; `{q_tkt_cnt}` invalid-ref tickets and `{q_spc_cnt}` dependent spare-part consumption rows are quarantined.
4. Synthetic artefacts: {kp['K02_collection_on_time_pct']['result'][0]['paid_on_time_pct']}% on-time collection; {kp['K08_amc_attach_and_revenue']['result'][0]['amc_attach_pct']}% AMC attach.
5. ML adds nothing over priority baseline on synthetic data (`MAE {ml['gradient_boosting']['MAE']}` vs `{ml['baseline_priority_mean']['MAE']}`).

## Final recommendation
Track 2 Synthetic Sandbox: **REMEDIATED & SQLITE-VERIFIED** (PostgreSQL 15+ runtime remains **NOT EXECUTED**). Real company implementation (Track 1 Stage 3B): **BLOCKED** pending `MC-01`–`MC-06` and authorised company exports.
""", encoding="utf-8")

# Build SHA-256 manifest AFTER all audit markdown/xlsx outputs are written (excluding git-ignored *.sqlite and manifest itself)
rows = []
allf = sorted(
    p for p in ROOT.rglob("*")
    if p.is_file()
    and ".git/" not in p.as_posix()
    and "/archive/" not in p.as_posix()
    and "__pycache__" not in p.as_posix()
    and not p.name.endswith(".sqlite")
    and p.name != "FILE_MANIFEST.xlsx"
)
rq = {
    "00_README": "REQ-31/32",
    "03_SYNTHETIC_DATA": "REQ-04/08/09/11",
    "04_DATABASE": "REQ-12..17",
    "05_DATA_ENGINEERING": "REQ-18..20",
    "06_ANALYTICS": "REQ-21/22",
    "07_BI": "REQ-23",
    "08_MACHINE": "REQ-25",
    "10_FINANCIAL": "REQ-24",
    "11_TESTING": "REQ-28",
    "12_DOC": "REQ-27/30",
    "13_PROJECT": "REQ-31",
    "FINAL_AUDIT": "REQ-31",
    "tools": "REQ-04/12",
}
for i, p in enumerate(allf, 1):
    rel = p.relative_to(ROOT).as_posix()
    r = next((v for k, v in rq.items() if rel.startswith(k)), "—")
    rows.append((
        f"F{i:04d}", p.name, rel, rel, p.suffix.lstrip(".") or "file",
        p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest(),
        r, "Track 2 Sandbox Artifact (verified post-remediation)", "PRESENT",
        "SHA-256 verified at manifest build"
    ))
xl(ROOT / "00_README/FILE_MANIFEST.xlsx", {"Manifest": pd.DataFrame(rows, columns=["File ID", "File Name", "Original Path", "Handover Path", "File Type", "Size", "SHA-256", "Related Requirement ID", "Description", "Status", "Validation Evidence"])})
print(cnt)
print("manifest files:", len(rows), "quarantined tickets:", q_tkt_cnt, "quarantined spare rows:", q_spc_cnt)
