# Project State  (SYNTHETIC DEVELOPMENT DATA — NOT ACTUAL AUREOLE BUSINESS DATA)
**Before this session (evidence: screenshots only; files unavailable):** generator, SQL/dictionary builder and raw-export scripts existed; PostgreSQL 16 load reportedly tested; Sizing/ROI and reference workbooks built; known bug: 13 engineers instead of 24; "Validate and deliver" unfinished. None could be inspected or verified.
**This session:** full rebuild — see `FINAL_AUDIT/` for verified evidence.
**Tested & passing:** 29 datasets PK/FK/label checks; 24 service engineers; defect log == raw exports (869/869 logged values + duplicates); ETL reconciliation (0 cell mismatches in 6 cleaned datasets; 31 invalid-ref tickets + 33 dependent spare-part rows quarantined); idempotent rerun (0 new rows); 11 unit/integration tests.
**Untested/unverified:** PostgreSQL (DDL, views, triggers, load); dashboard rendering; Mermaid ER render; workbook opening in Excel.
**Partially done:** data dictionary (types/keys only, no business descriptions); ETL (no persisted raw/staging/curated files, no update-upsert); KPI catalogue (12 KPIs, original list unknown); ML (1 of 8 candidate areas).
**Not started:** applications/automation, role-based access implementation, performance testing, monitoring, backup execution.
**Blocked:** real company data, management validation, original requirements doc, PostgreSQL server, previous-session files.
**Known synthetic-data artefacts:** on-time collection 6.9% (payment delay distribution too late); AMC attach 23% vs 45% design target (warranty-end/as-of truncation); resolution hours depend only on priority.
