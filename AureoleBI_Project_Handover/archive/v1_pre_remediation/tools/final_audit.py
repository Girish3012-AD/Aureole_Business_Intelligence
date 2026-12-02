"""Generates FINAL_AUDIT/* and 00_README/FILE_MANIFEST.xlsx from the ACTUAL repo state. SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"""
import pathlib, json, hashlib, datetime as dt, pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
ROOT=pathlib.Path(__file__).resolve().parents[1]; A=ROOT/"FINAL_AUDIT"; L="SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA"
CV,CN,PC,IP,NS,BL,NA="COMPLETED AND VERIFIED","COMPLETED BUT NOT VERIFIED","PARTIALLY COMPLETED","IN PROGRESS","NOT STARTED","BLOCKED BY EXTERNAL DEPENDENCY","NOT APPLICABLE WITH JUSTIFICATION"
ex=lambda p:(ROOT/p).exists()
val=pd.read_csv(ROOT/"05_DATA_ENGINEERING/validation/dataset_validation_results.csv"); summ=json.load(open(ROOT/"05_DATA_ENGINEERING/validation/validation_summary.json")); etl=json.load(open(ROOT/"05_DATA_ENGINEERING/_runtime/last_run.json")); ml=json.load(open(ROOT/"08_MACHINE_LEARNING/ml_resolution_time_results.json")); kp=json.load(open(ROOT/"06_ANALYTICS/kpi/kpi_results.json"))
defects=pd.read_csv(ROOT/"03_SYNTHETIC_DATA/04_defect_logs/injected_defects_log.csv"); assert all(summ["business_rules"].values())
# (id, requirement, source, expected, actual, location, status, evidence, remaining, priority)
R=[
("REQ-01","Understand company business operations","Obj.1","Business research / process docs","Fictional equipment-manufacturer model assumed (Decision D3); no research docs","12_DOCUMENTATION/",PC,"None – assumption only","Obtain management briefing; document real processes","High"),
("REQ-02","Understand departments & workflows","Obj.2","Department model + workflow docs","15 departments synthetic; no workflow documentation","03_SYNTHETIC_DATA/01_canonical_clean/departments.csv",PC,"departments.csv validated (15 rows)","Document workflows with department heads","Medium"),
("REQ-03","Identify business problems/opportunities","Obj.3","Findings register","Only synthetic-data findings (collection timing, AMC attach)","FINAL_AUDIT/",PC,"KPI results K02,K08","Validate against real operations","Medium"),
("REQ-04","Synthetic dataset pack covering 20 business areas","§5","20-area linked datasets",f"{len(val)} datasets, {int(val.records.sum()):,} records, all 20 areas",  "03_SYNTHETIC_DATA/01_canonical_clean/",CV,"validate_dataset.py: PK unique, 0 FK orphans, labels OK","Confirm area list vs original requirements doc (unavailable)","High"),
("REQ-05","PK uniqueness, FK validity, no orphans","§5","Integrity validation",f"pk_unique all={bool(val.pk_unique.all())}; orphans={int(val.fk_orphans.sum())}","05_DATA_ENGINEERING/validation/dataset_validation_results.csv",CV,"Script output + SQLite PRAGMA foreign_key_check = 0","None","High"),
("REQ-06","Engineer count = 24 (previous bug 13)","§5","24 service engineers","24 Service Engineers","03_SYNTHETIC_DATA/01_canonical_clean/employees.csv",CV,"Assertion in generator + test_24_service_engineers","None","High"),
("REQ-07","Business lifecycle consistency","§5","Dated chain order→WO→QC→ship→commission→warranty→AMC→ticket","Rules enforced","03_SYNTHETIC_DATA/01_canonical_clean/",CV,"7 business-rule checks true in validation_summary.json","None","High"),
("REQ-08","Canonical clean datasets","§6","Clean CSVs","29 CSVs","03_SYNTHETIC_DATA/01_canonical_clean/",CV,"Counts documented in DATASET_COMPLETION_AUDIT.xlsx","None","High"),
("REQ-09","Messy raw exports PM01/PM04/PM05/PM06","§6","4 raw exports","4 raw exports (+customers, suppliers)","03_SYNTHETIC_DATA/02_raw_messy_exports/",CV,"Reconciled to canonical by ETL","None","High"),
("REQ-10","Raw exports for other required datasets","§6","Other datasets 'required by original requirements'","Only 6 of 29 datasets have raw exports","03_SYNTHETIC_DATA/02_raw_messy_exports/",PC,"n/a","Confirm which others need raw exports","Low"),
("REQ-11","Defect log matches actual defects",  "§6","Accurate injected_defects_log.csv",f"{len(defects)} defects logged","03_SYNTHETIC_DATA/04_defect_logs/injected_defects_log.csv",CV,f"Logged values found in raw 100%; duplicates match: {summ['defect_log_vs_raw']}","None","High"),
("REQ-12","PostgreSQL schema, tables, PK/FK, constraints, indexes","§7","DDL","DDL generated","04_DATABASE/schema/01_schema_postgres.sql",CN,"Never executed on PostgreSQL; equivalent SQLite schema loads with FKs ON","Run on PG 15/16 and fix errors","High"),
("REQ-13","Views, functions, triggers","§7","PG objects","Written","04_DATABASE/schema/02_views_functions_triggers_postgres.sql",CN,"Not executed","Run & test on PG","High"),
("REQ-14","Load data into PostgreSQL and validate","§7","Runtime evidence on PG","Loaded into SQLite only","05_DATA_ENGINEERING/_runtime/",BL,"No PostgreSQL available (no install, no network)","Provide PG server; run load + DQ queries","High"),
("REQ-15","Data dictionary","§7","Dictionary","208 columns: type/key/null/distinct; no business descriptions","04_DATABASE/data_dictionary/Data_Dictionary.xlsx",PC,"Generated from data","Add business definitions & owners","Medium"),
("REQ-16","ER diagram","§7","ER diagram","Mermaid generated from FK map","04_DATABASE/data_dictionary/ER_Diagram.md",CN,"Not rendered","Render & review","Low"),
("REQ-17","Database dump","Handover §2","pg_dump","SQLite dump restored in-memory OK; no pg_dump","04_DATABASE/database_dumps/aureole_synth_sqlite_dump.sql",PC,"Restore test: 2080 tickets","Create pg_dump after PG load","Medium"),
("REQ-18","ETL: ingestion, cleaning, validation, load, logging, reconciliation, dup prevention","§8","Working pipeline","etl_pipeline.py","05_DATA_ENGINEERING/pipelines/etl_pipeline.py",CV,f"0 mismatches in 6 datasets; quarantined {etl['clean_stats']['service_tickets']['quarantined_invalid_ref']} tickets; log in _runtime/etl.log","None for SQLite","High"),
("REQ-19","Raw/staging/curated layers; incremental loading","§8","Persisted layers + upsert","Layers are in-memory/DB only; insert-only load","05_DATA_ENGINEERING/pipelines/etl_pipeline.py",PC,"Rerun inserts 0 rows, but changed rows are not updated","Persist layers; implement upsert/watermarks","Medium"),
("REQ-20","Repeat execution does not duplicate","§8","Idempotency","Verified","11_TESTING_AND_VALIDATION/test_pipeline.py",CV,"test_idempotent_rerun passes","None","High"),
("REQ-21","KPI definitions, SQL, traceability","§9","KPI catalogue + SQL","12 KPIs","06_ANALYTICS/sql/kpi_queries.sql",PC,"Tests tie K04/K11 to source row counts","Obtain approved KPI list; add procurement/inventory depth; PG dialect","High"),
("REQ-22","KPI workbook","§9","Workbook","KPI_Workbook.xlsx","06_ANALYTICS/workbooks/KPI_Workbook.xlsx",CV,"LibreOffice recalc: 0 errors, check cell OK","None","Medium"),
("REQ-23","Dashboards/reports","§9","Dashboard","Static HTML","07_BI_AND_DASHBOARDS/management_dashboard.html",CN,"Generated; not browser-tested","Open and review; consider BI tool","Medium"),
("REQ-24","Sizing and ROI worksheets","§10","Workbook with inputs, scenarios, sensitivity","Built; 48 formulas","10_FINANCIAL_ANALYSIS/Sizing_and_ROI_Workbook.xlsx",CV,"Recalc 0 errors; sensitivity centre = base NPV","Replace illustrative inputs with verified costs","Medium"),
("REQ-25","Machine learning assessment & models","§11","Assessed opportunities","1 model (ticket resolution time); 7 other areas not built","08_MACHINE_LEARNING/",PC,f"MAE {ml['gradient_boosting']['MAE']} vs baseline {ml['baseline_priority_mean']['MAE']}; not justified","Assess others when real data exists","Low"),
("REQ-26","Applications & automation","§12","Apps where justified","None beyond static dashboard","09_APPLICATIONS/",NS,"n/a","Decide after management reporting needs known","Low"),
("REQ-27","Security design: RBAC, secrets, encryption, audit","§13","Design + implementation","Design doc + audit trigger SQL only","12_DOCUMENTATION/ARCHITECTURE_ETL_SECURITY_DEPLOYMENT.md",CN,"Not implemented/tested","Implement on PG","Medium"),
("REQ-28","Unit/integration/ETL tests","§13","Test suite","11 tests","11_TESTING_AND_VALIDATION/test_pipeline.py",CV,"11/11 OK (test_report_run1.txt)","None","High"),
("REQ-29","Dashboard/application/performance tests","§13","Tests","None","11_TESTING_AND_VALIDATION/",NS,"n/a","Add after apps and PG exist","Low"),
("REQ-30","Backup/recovery, deployment, monitoring docs","§13","Plans","Brief plan only","12_DOCUMENTATION/ARCHITECTURE_ETL_SECURITY_DEPLOYMENT.md",CN,"Not exercised","Expand and test on real infrastructure","Medium"),
("REQ-31","Project documentation set (charter, RTM, KPI catalogue, test reports, user docs…)","§14","Full set","State, decision log, RTM, audits; no charter/user docs","13_PROJECT_MANAGEMENT/",PC,"Files present","Write charter, user guide, analytics docs","Medium"),
("REQ-32","Handover directory + SHA-256 manifest","Handover","Package","Created","00_README/FILE_MANIFEST.xlsx",CV,"Manifest hashes recomputed","None","High"),
("REQ-33","Recover exact earlier files","Handover §2-5","Original files","Unavailable – rebuilt","—",BL,"Not in sandbox; GitHub unreachable","Supply original ZIP/repo; diff vs rebuild","High"),
("REQ-34","Preserve original requirements document","§4","Original doc","Not available; only prompts preserved","01_ORIGINAL_REQUIREMENTS/",BL,"n/a","Supply document; re-run traceability","High"),
("REQ-35","Support expansion across approved group entities","Obj.15","Entity model","entities table with approval flag","03_SYNTHETIC_DATA/01_canonical_clean/entities.csv",PC,"3 entities; not exercised","Define entity onboarding","Low"),
("REQ-36","Measure potential/actual business impact","Obj.13","Impact measurement","Illustrative ROI only","10_FINANCIAL_ANALYSIS/",BL,"Needs actual baselines","Capture real baselines","Medium"),
("REQ-37","Prepare for authorised real company data","Obj.14","Isolation/readiness","Separate-schema design documented","12_DOCUMENTATION/",PC,"Design only","Needs company data & approvals","High"),
("REQ-38","Commit work to GitHub","User","Commits in repo","Local commits made; push impossible","(git history)",BL,"No credentials/network","User pushes bundle","High")]
cols=["Requirement ID","Original requirement","Source","Expected deliverable","Actual deliverable","File location","Completion status","Validation evidence","Remaining work","Priority"]
RT=pd.DataFrame(R,columns=cols); cnt=RT["Completion status"].value_counts().to_dict()
def xl(path,sheets):
    wb=Workbook(); first=True
    for name,df in sheets.items():
        ws=wb.active if first else wb.create_sheet(); first=False; ws.title=name; ws["A1"]=L; ws["A1"].font=Font(name="Arial",bold=True,color="B00020")
        for j,c in enumerate(df.columns,1): x=ws.cell(3,j,c); x.font=Font(name="Arial",bold=True); x.fill=PatternFill("solid",fgColor="D9E2F3"); ws.column_dimensions[chr(65+j-1) if j<27 else "A"].width=min(60,max(14,int(df[c].astype(str).str.len().max()*0.9) if len(df) else 14))
        for i,row in enumerate(df.itertuples(index=False),4):
            for j,v in enumerate(row,1): ws.cell(i,j,None if pd.isna(v) else (v.item() if hasattr(v,"item") else v)).font=Font(name="Arial",size=10)
    wb.save(path)
xl(A/"REQUIREMENTS_TRACEABILITY_MATRIX.xlsx",{"RTM":RT,"Status_Summary":pd.DataFrame(list(cnt.items()),columns=["Status","Count"])})
DS=val.rename(columns={"dataset":"Dataset name","records":"Number of records","columns":"Number of columns"}).copy(); DS.insert(0,"Dataset ID",[f"DS{i+1:02d}" for i in range(len(DS))]); DS["File location"]=DS["Dataset name"].map(lambda n:f"03_SYNTHETIC_DATA/01_canonical_clean/{n}.csv")
DS["Synthetic label verified"]=DS.label_ok.map({True:"YES",False:"NO"}); DS["Referential integrity"]=DS.fk_orphans.map(lambda o:"OK (0 orphans)" if o==0 else f"{o} orphans")
DS["Data-quality status"]=DS.apply(lambda r:"PK unique; blanks are intentional (open tickets/unpaid/unconverted)" if r.blank_cells else "PK unique; no blanks",axis=1); DS["Final status"]=[CV if (r.label_ok and r.pk_unique and r.fk_orphans==0) else PC for r in DS.itertuples()]
DS=DS[["Dataset ID","Dataset name","File location","Number of records","Number of columns","Synthetic label verified","Referential integrity","Data-quality status","Final status","area"]]
xl(A/"DATASET_COMPLETION_AUDIT.xlsx",{"Datasets":DS})
# deliverables register
files=sorted(p for p in ROOT.rglob("*") if p.is_file() and ".git/" not in p.as_posix() and "__pycache__" not in p.as_posix() and not p.name.endswith(".sqlite"))
exp=[("Original requirements document","01_ORIGINAL_REQUIREMENTS/(original doc)","MISSING"),("PostgreSQL pg_dump","04_DATABASE/database_dumps/*.dump","MISSING"),("Applications","09_APPLICATIONS/*","MISSING"),("Business research documents","02_BUSINESS_RESEARCH/*","MISSING"),("Project charter / user documentation","13_PROJECT_MANAGEMENT/","MISSING"),("Earlier-session recovered files","(original workspace)","MISSING")]
DR=pd.DataFrame([(f"DEL{i+1:03d}",p.name,p.relative_to(ROOT).as_posix(),"PRESENT") for i,p in enumerate(files)],columns=["ID","Deliverable","Exact path","Status"])
DR=pd.concat([DR,pd.DataFrame([(f"MIS{i+1:02d}",a,b,c) for i,(a,b,c) in enumerate(exp)],columns=DR.columns)]); xl(A/"DELIVERABLES_REGISTER.xlsx",{"Deliverables":DR})
RW=RT[~RT["Completion status"].isin([CV])].copy()
RWR=pd.DataFrame({"Task ID":[f"RW-{i+1:02d}" for i in range(len(RW))],"Missing work":RW["Remaining work"].values,"Why required":RW["Original requirement"].values,"Dependencies":["External: "+x if s==BL else "None / internal" for x,s in zip(RW["Remaining work"],RW["Completion status"])],"Priority":RW["Priority"].values,"Exact next action":RW["Remaining work"].values,"Expected deliverable":RW["Expected deliverable"].values,"Validation method":["Run on target system and attach output" if s in (CN,BL) else "Review + tests" for s in RW["Completion status"]],"Requirement":RW["Requirement ID"].values,"Status":RW["Completion status"].values}); xl(A/"REMAINING_WORK_REGISTER.xlsx",{"Remaining":RWR})
tests=(ROOT/"11_TESTING_AND_VALIDATION/test_report_run1.txt").read_text()
(A/"TECHNICAL_VALIDATION_REPORT.md").write_text(f"""# Technical Validation Report
{L}

Generated {dt.date.today()} from actual outputs in this repo.

| Area | Result | Evidence |
|---|---|---|
| PostgreSQL | **NOT EXECUTED** — no server, no network | — |
| Schema (PG DDL) | Generated, unverified. Equivalent SQLite schema created with FKs enforced | `04_DATABASE/schema/` |
| Data loading | 29 tables loaded into SQLite; FK violations: {etl['fk_violations']} | `_runtime/last_run.json` |
| ETL | 0 cell mismatches vs canonical (customers, suppliers, equipment, warranty, AMC, tickets); {etl['clean_stats']['service_tickets']['quarantined_invalid_ref']} invalid-ref tickets quarantined; idempotent rerun inserts 0 | `etl_pipeline.py`, test_idempotent_rerun |
| Data quality | {len(val)} datasets, {int(val.records.sum()):,} records; PK unique all; FK orphans {int(val.fk_orphans.sum())}; labels OK; business rules {summ['business_rules']} | `validation_summary.json` |
| Defect log | {len(defects)} defects ({defects.defect_type.value_counts().to_dict()}) ; logged values match raw files | `validate_dataset.py` |
| SQL analytics / KPIs | 12 KPIs run; tie-out tests pass | `kpi_results.csv` |
| Dashboard | Generated, not browser-tested | `management_dashboard.html` |
| Applications | None built | — |
| ML | Ticket resolution time: GB MAE {ml['gradient_boosting']['MAE']} vs priority baseline {ml['baseline_priority_mean']['MAE']} → not justified | `ml_resolution_time_results.json` |
| Tests | 11 of 11 OK | below |

### Known synthetic-data findings
- On-time customer collection = {kp['K02_collection_on_time_pct']['result'][0]['paid_on_time_pct']}% (payment-delay distribution skews late — generator artefact).
- AMC attach = {kp['K08_amc_attach_and_revenue']['result'][0]['amc_attach_pct']}% vs ~45% design intent (AMC only created where warranty has ended by the as-of date).
- Order value falls by year partly because 2025 covers 9 months of orders.

### Test output
```
{tests}
```
""",encoding="utf-8")
(A/"BLOCKERS_AND_EXTERNAL_DEPENDENCIES.md").write_text(f"""# Blockers and External Dependencies
{L}

## Genuine blockers
| Item | Needed from | Impact |
|---|---|---|
| Original requirements document | You | Cannot confirm KPI list, 20-area definition, original REQ IDs |
| Earlier-session files (scripts, datasets, workbooks, PG dump) | You / GitHub repo ZIP | Rebuild differs from earlier work; no true recovery possible |
| GitHub push | You (credentials) | Commits exist locally only — see bundle |
| PostgreSQL 15/16 server | Infrastructure | DDL/views/triggers/load unverified |
| Real company data & management validation | Aureole management | Synthetic ≠ actual; no real KPIs |
| Approvals for production access, security, group-entity expansion | Management | Real implementation blocked |
| Verified cost/benefit inputs for ROI | Finance | ROI remains illustrative |

## Can still be done independently
Persisted raw/staging/curated layers and upsert logic; KPI catalogue expansion; business descriptions in the data dictionary; charter/user docs; ER render; more tests; fixing the two synthetic-data artefacts (collection timing, AMC attach); dashboard review.
""",encoding="utf-8")
(A/"FINAL_NEXT_ACTION_PLAN.md").write_text("""# Final Next-Action Plan (dependency-ordered)
1. **You:** supply the original requirements document and any earlier-session ZIP/repo → compare against this rebuild (REQ-33/34).
2. **You:** `git pull` the bundle, add your remote, push (see PROJECT_STATE). Commits are already per-task.
3. **You/Infra:** provide PostgreSQL 15/16; run `01_schema_postgres.sql`, `\\copy` the CSVs, run `02_views_functions_triggers_postgres.sql`, then re-run DQ queries and tests against PG (REQ-12,13,14,17).
4. Fix synthetic artefacts (payment delay distribution; AMC attach) and regenerate **only if** you accept new data versions; re-run ETL, validation, KPIs, tests.
5. Persist raw/staging/curated layers and implement upsert/incremental watermarks (REQ-19).
6. Reconcile KPI list with original requirements; add business definitions to dictionary (REQ-15, 21).
7. Review dashboard in a browser; decide on BI tool / applications (REQ-23, 26).
8. Implement security design on PG; add dashboard/perf tests (REQ-27, 29).
9. Management validation, real data under approval, replace ROI inputs (REQ-36, 37).
""",encoding="utf-8")
st=lambda s:cnt.get(s,0)
(A/"FINAL_PROJECT_EXECUTION_AUDIT.md").write_text(f"""# Final Project Execution Audit
{L}

## Objective & scope
Aureole Group BI & Data Science Initiative on synthetic data (15 objectives, §5–§14 of the continuation prompt). Original requirements document **unavailable**; scope taken from the continuation prompts.

## Work before this session
Only screenshots of an earlier session exist (generator, SQL builder, raw-export script, workbooks, a PG 16 load test; 13-vs-24 engineer bug). **No earlier files could be inspected, so nothing earlier is counted as verified.**

## Work this session
Full rebuild: {len(val)} datasets ({int(val.records.sum()):,} records), raw exports + {len(defects)}-item defect log, PG DDL, SQLite test DB, idempotent ETL, 12 KPIs, dashboard, KPI & Sizing/ROI workbooks, 1 ML experiment, 11 tests, documentation, this audit.

## Status of {len(RT)} requirements
{chr(10).join(f'- {k}: {v}' for k,v in sorted(cnt.items()))}

## Important findings
1. 24 service engineers restored; lifecycle rules all pass.
2. Defect injector initially double-corrupted cells so the log disagreed with raw files; fixed — log now matches 100%.
3. ETL reconciles exactly; unrecoverable rows (31 tickets, 33 dependent spare-part rows) are quarantined, not silently dropped.
4. Synthetic artefacts: 6.9% on-time collection; 23% AMC attach.
5. ML adds nothing over a priority baseline on synthetic data.

## Outstanding risks
No PostgreSQL evidence; rebuild may diverge from earlier work; scope assumed; illustrative ROI could be mistaken for fact; nothing pushed to GitHub.

## Final recommendation
Synthetic development scope: **SUBSTANTIALLY COMPLETE WITH DOCUMENTED GAPS** (not "complete and verified"). Real company implementation: **BLOCKED** by missing company data, approvals and PostgreSQL environment.
""",encoding="utf-8")
# manifest (last)
import mimetypes
rows=[]; allf=sorted(p for p in ROOT.rglob("*") if p.is_file() and ".git/" not in p.as_posix() and "__pycache__" not in p.as_posix() and p.name!="FILE_MANIFEST.xlsx")
rq={"03_SYNTHETIC_DATA":"REQ-04/08/09/11","04_DATABASE":"REQ-12..17","05_DATA_ENGINEERING":"REQ-18..20","06_ANALYTICS":"REQ-21/22","07_BI":"REQ-23","08_MACHINE":"REQ-25","10_FINANCIAL":"REQ-24","11_TESTING":"REQ-28","12_DOC":"REQ-27/30","FINAL_AUDIT":"REQ-31","tools":"REQ-04/12"}
for i,p in enumerate(allf,1):
    rel=p.relative_to(ROOT).as_posix(); r=next((v for k,v in rq.items() if rel.startswith(k)),"—")
    rows.append((f"F{i:04d}",p.name,rel,rel,p.suffix.lstrip(".") or "file",p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),r,"Generated this session (rebuild)","PRESENT","See FINAL_AUDIT/REQUIREMENTS_TRACEABILITY_MATRIX.xlsx"))
xl(ROOT/"00_README/FILE_MANIFEST.xlsx",{"Manifest":pd.DataFrame(rows,columns=["File ID","File Name","Original Path","Handover Path","File Type","Size","SHA-256","Related Requirement ID","Description","Status","Validation Evidence"])})
print(cnt); print("manifest files:",len(rows))
